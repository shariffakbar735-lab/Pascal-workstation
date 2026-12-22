"""kubectl adapter. No global context switches, executable authentication or raw Secret output."""

import json
import tempfile
from pathlib import Path
from urllib.parse import urlsplit

from . import dev_state as db
from .infra_core import digest, logs, match, pick, require, sensitive
from .infra_local import diff, yaml_docs

NAME = "Kubernetes"
FIELDS = {NAME: {"context": "Exact context", "namespace": "Namespace"}}
AUTH = {
    NAME: "Default kubeconfig with HTTPS, embedded CA and static authentication. No exec plugins."
}
KINDS = "pods deployments replicasets statefulsets daemonsets jobs cronjobs services ingresses configmaps secrets persistentvolumes persistentvolumeclaims namespaces nodes events".split()
GLOBAL = {"persistentvolumes", "namespaces", "nodes"}
READ = {
    NAME: {
        "Cluster": "",
        "Pod logs": "Pod|Optional container",
        "Rollout status": "Deployment",
        **{k: "Optional name to describe" for k in KINDS},
    }
}
WRITE = {
    NAME: {
        "Restart deployment": "Deployment",
        "Scale": "Workload name|deployments:3 or statefulsets:3",
        "Apply manifest": "||Project YAML or JSON",
        "Undo deployment": "Deployment|Revision number",
    }
}
IMPACT = {
    "Restart deployment": "Pods are replaced. Availability depends on the rollout strategy.",
    "Scale": "Replica changes can interrupt service or increase cost.",
    "Apply manifest": "Creates or updates one namespaced resource. May run code, publish services or incur cost.",
    "Undo deployment": "Restores a prior pod template only. External state and replica counts are not restored.",
}
DNS = r"[a-z0-9](?:[a-z0-9.-]{0,250}[a-z0-9])?"
NS = r"[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?"
TYPES = {
    "Deployment": ("apps/v1", "deployments"),
    "StatefulSet": ("apps/v1", "statefulsets"),
    "Service": ("v1", "services"),
    "ConfigMap": ("v1", "configmaps"),
    "Job": ("batch/v1", "jobs"),
}


def kubeconfig():
    file = Path.home() / ".kube" / "config"
    require(
        file.is_file() and file.stat().st_size <= 524288,
        "Use a default ~/.kube/config up to 512 KiB.",
    )
    raw = file.read_bytes()
    docs = yaml_docs(raw.decode("utf-8-sig"))
    require(len(docs) == 1 and isinstance(docs[0], dict), "Invalid kubeconfig.")
    return docs[0], db.digest(raw)


def contexts():
    doc, _ = kubeconfig()
    return dict(
        current=doc.get("current-context"),
        contexts=[
            dict(name=c["name"], **pick(c["context"], "cluster namespace"))
            for c in doc.get("contexts", [])
        ],
    )


def select(doc, group, name):
    values = [x[group[:-1]] for x in doc.get(group, []) if x["name"] == name]
    require(len(values) == 1, "Missing or ambiguous kubeconfig entry.")
    return values[0]


def config(kind, cfg):
    match(cfg["namespace"], NS)
    match(cfg["context"], r"[a-zA-Z0-9][\w.@:/-]{0,240}")


def manifest(b):
    text = b.source().decode("utf-8-sig")
    require(
        not sensitive(text),
        "Sensitive manifest withheld. Use external credential management.",
    )
    docs = yaml_docs(text)
    doc = docs[0]
    require(
        len(docs) == 1 and isinstance(doc, dict) and doc.get("kind") in TYPES,
        "Use one supported, namespaced workload, service or ConfigMap.",
    )
    api, kind = TYPES[doc["kind"]]
    meta = doc.get("metadata", {})
    require(
        doc.get("apiVersion") == api and meta.get("namespace") == b.cfg["namespace"],
        "API version or explicit namespace mismatch.",
    )
    require(
        set(meta) <= {"name", "namespace", "labels", "annotations"}
        and set(doc) <= {"apiVersion", "kind", "metadata", "spec", "data"},
        "Remove server-managed fields.",
    )
    name = match(meta.get("name", ""), DNS)
    if kind != "configmaps":
        require(isinstance(doc.get("spec"), dict), "Missing resource spec.")
    for x in walk(doc):
        require(
            not {
                "hostPath",
                "hostNetwork",
                "hostPID",
                "hostIPC",
                "privileged",
                "capabilities",
                "stringData",
                "nodeName",
                "serviceAccountName",
                "envFrom",
                "valueFrom",
                "volumeDevices",
            }.intersection(x),
            "Privileged or externally referenced manifests are unsupported.",
        )
        require("env" not in x, "Remove inline environment values from the deployment.")
    b.data["manifest"] = doc
    b.identity.update(kind=kind, name=name, desired=digest(doc))


def walk(x):
    if isinstance(x, dict):
        yield x
        for value in x.values():
            yield from walk(value)
    if isinstance(x, list):
        for value in x:
            yield from walk(value)


def bind(b):
    b.cli("kubectl")
    b.caps.update({"network.access", "file.read"})
    doc, sha = kubeconfig()
    ctx = select(doc, "contexts", b.cfg["context"])
    cluster = select(doc, "clusters", ctx["cluster"])
    user = select(doc, "users", ctx["user"])
    require(
        set(cluster) <= {"server", "certificate-authority-data"}
        and cluster.get("certificate-authority-data"),
        "Require a pinned CA and no proxy or insecure TLS options.",
    )
    url = urlsplit(cluster["server"])
    require(
        url.scheme == "https"
        and url.hostname
        and not (url.username or url.password or url.query or url.fragment),
        "Use an authenticated HTTPS API server.",
    )
    require(
        set(user) in ({"token"}, {"client-certificate-data", "client-key-data"})
        and all(user.values()),
        "Use a static token or embedded client certificate. Executable kubeconfig plugins are disabled.",
    )
    b.identity.update(server=cluster["server"], cluster=ctx["cluster"], kubeconfig=sha)
    a = b.action
    if b.resource:
        match(b.resource, DNS)
    if a == "Pod logs" and b.option:
        match(b.option, NS)
    if a == "Scale":
        match(b.option, r"(?:deployments|statefulsets):(?:0|[1-9][0-9]{0,2})")
        b.identity.update(kind=b.option.split(":")[0], name=b.resource)
    if a == "Undo deployment":
        match(b.option, r"[1-9]\d{0,8}")
    if a in {"Restart deployment", "Undo deployment"}:
        b.identity.update(kind="deployments", name=b.resource)
    if a == "Apply manifest":
        manifest(b)
    if a in WRITE[NAME]:
        b.caps.add("network.modify")


def call(b, *args):
    require(
        kubeconfig()[1] == b.identity["kubeconfig"],
        "Kubeconfig changed. Reconnect and review again.",
    )
    return b.command(
        "--kubeconfig",
        str(Path.home() / ".kube" / "config"),
        "--context",
        b.cfg["context"],
        "--namespace",
        b.cfg["namespace"],
        "--request-timeout=10s",
        *args,
    )


def summary(doc):
    meta = doc.get("metadata", {})
    spec = doc.get("spec", {})
    status = doc.get("status", {})
    row = pick(meta, "name namespace uid creationTimestamp generation resourceVersion")
    row.update(
        kind=doc.get("kind"),
        **pick(spec, "replicas nodeName clusterIP ports storageClassName capacity"),
        **pick(
            status,
            "phase replicas readyReplicas updatedReplicas availableReplicas succeeded failed active currentNumberScheduled numberReady",
        ),
    )
    row["conditions"] = [
        pick(x, "type status reason") for x in status.get("conditions", [])
    ]
    row["containers"] = [
        pick(x, "name image resources ports")
        for x in spec.get("template", {}).get("spec", spec).get("containers", [])
    ]
    if doc.get("kind") == "Event":
        row.update(
            **pick(doc, "reason type lastTimestamp count"),
            source=pick(doc.get("involvedObject", {}), "name kind"),
            message=logs(doc.get("message", "")),
        )
    if doc.get("kind") == "Ingress":
        row["hosts"] = [x.get("host") for x in spec.get("rules", [])]
    if doc.get("kind") == "Node":
        row["allocatable"] = status.get("allocatable")
    revision = meta.get("annotations", {}).get("deployment.kubernetes.io/revision")
    if revision:
        row.update(revision=revision)
    return row


def get(b, kind, name):
    args = ["get", kind] + ([name] if name else [])
    if kind in {"secrets", "configmaps"}:
        return dict(
            metadata=call(
                b,
                *args,
                "-o",
                "custom-columns=NAME:.metadata.name,NAMESPACE:.metadata.namespace,CREATED:.metadata.creationTimestamp,VERSION:.metadata.resourceVersion",
            ).splitlines()
        )
    doc = json.loads(call(b, *args, "-o", "json"))
    return dict(resources=[summary(x) for x in doc.get("items", [doc])])


def submit_manifest(b, current, *, dry):
    with tempfile.TemporaryDirectory() as temp:
        f = Path(temp) / "reviewed.json"
        manifest = b.data["manifest"]
        if current:
            manifest = {
                **manifest,
                "metadata": {
                    **manifest["metadata"],
                    "resourceVersion": current["resourceVersion"],
                },
            }
        f.write_text(json.dumps(manifest), encoding="utf8")
        call(
            b,
            "apply" if current else "create",
            "-f",
            str(f),
            "-o",
            "name",
            *(["--dry-run=server"] if dry else []),
        )


def review(b):
    kind, name = b.identity["kind"], b.identity["name"]
    data = call(b, "get", kind, name, "--ignore-not-found", "-o", "json")
    require(data or b.action == "Apply manifest", "Workload does not exist.")
    before = json.loads(data) if data else {}
    verb = "update" if b.action == "Scale" else "patch" if data else "create"
    target = kind + ("/" + name if data else "")
    require(
        call(
            b,
            "auth",
            "can-i",
            verb,
            target,
            *(["--subresource=scale"] if b.action == "Scale" else []),
        ).strip()
        == "yes",
        "Service account lacks the required permission.",
    )
    result = dict(
        current=summary(before) if data else {}, permission=verb + " " + target
    )
    if b.action == "Apply manifest":
        # Restrict live projections to operator-authored fields. Never echo env, annotations or data.
        desired = b.data["manifest"]
        submit_manifest(b, result["current"], dry=True)
        result["validation"] = "Server dry run accepted"

        def render(x):
            return json.dumps(x, indent=2, sort_keys=True)

        result.update(
            diff=diff(render(result["current"]), render(summary(desired))),
            desired=desired,
            comparison="Projected live fields versus reviewed input. Server defaults may differ.",
        )
    if b.action == "Undo deployment":
        call(b, "rollout", "history", "deployment/" + name, "--revision=" + b.option)
    return result


def run(b, phase):
    a, r = b.action, b.resource
    if a == "Cluster":
        return dict(
            server=b.identity["server"],
            version=json.loads(call(b, "get", "--raw=/version")).get("gitVersion"),
        )
    if a == "Pod logs":
        return dict(
            lines=logs(
                call(
                    b,
                    "logs",
                    r,
                    "--timestamps",
                    "--tail=150",
                    *(["-c", b.option] if b.option else []),
                )
            )
        )
    if a == "Rollout status":
        return dict(
            status=call(b, "rollout", "status", "deployment/" + r, "--watch=false")
        )
    if a in KINDS:
        return get(b, a, r)
    if phase == "plan":
        return review(b)
    kind, name = b.identity["kind"], b.identity["name"]
    current = b.data["observed"]["current"]
    if a == "Apply manifest":
        submit_manifest(b, current, dry=False)
    elif a == "Scale":
        call(
            b,
            "scale",
            kind + "/" + name,
            "--replicas=" + b.option.split(":")[1],
            "--resource-version=" + current["resourceVersion"],
        )
    elif a == "Restart deployment":
        call(b, "rollout", "restart", "deployment/" + name)
    else:
        call(b, "rollout", "undo", "deployment/" + name, "--to-revision=" + b.option)
    return get(b, kind, name)

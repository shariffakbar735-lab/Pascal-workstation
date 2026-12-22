"""Docker CLI adapter. Pin the local engine, artifact bytes and resource identity."""

import json
import os
import tempfile
from pathlib import Path

from . import dev_files, lifecycle
from . import dev_state as db
from .infra_core import digest, logs, match, pick, require, sensitive
from .infra_local import validate, yaml_docs

NAME = "Docker"
ENDPOINT = (
    "npipe:////./pipe/docker_engine"
    if os.name == "nt"
    else "unix:///var/run/docker.sock"
)
FIELDS = {NAME: {}}
AUTH = {NAME: "OS access to " + ENDPOINT + " and Docker CLI registry credentials"}
CONTAINER = "Container ID or name"
IMAGE = "Repository:tag"
COMPOSE = "Compose project|Optional service|Compose file"
READ = {
    NAME: {
        "Engine": "",
        "Containers": "",
        "Usage": "",
        "Container": CONTAINER,
        "Container logs": CONTAINER,
        "Images": "",
        "Image": IMAGE,
        "Layers": IMAGE,
        "Networks": "",
        "Network": "Network",
        "Volumes": "",
        "Volume": "Volume",
        "Compose projects": "",
        "Compose configuration": COMPOSE,
        "Compose status": COMPOSE,
        "Compose logs": COMPOSE,
    }
}
WRITE = {
    NAME: {
        **{
            k: CONTAINER
            for k in (
                "Start",
                "Stop",
                "Pause",
                "Unpause",
                "Restart",
                "Remove container",
            )
        },
        "Pull image": IMAGE,
        "Remove image": IMAGE,
        "Build image": IMAGE + "||Dedicated project build directory",
        "Create network": "Network",
        "Remove network": "Network",
        "Create volume": "Volume",
        "Remove volume": "Volume",
        **{
            "Compose " + a: COMPOSE
            for a in ("start", "stop", "restart", "up", "rebuild")
        },
    }
}
IMPACT = {
    "Remove volume": "Permanent data loss. Verify a separate backup. Only unused local volumes are eligible.",
    "Remove container": "Deletes the stopped container and its writable layer. Named volumes are retained.",
    "Remove image": "Removes the local image reference. No force or pruning.",
    "Remove network": "Disconnects future consumers. Empty user networks only.",
    "Pull image": "Downloads registry content and may move the local tag.",
    "Build image": "Executes Dockerfile instructions, sends the listed context to Docker and may replace a tag. Review trusted sources.",
    "Compose up": "Starts image code and can recreate services, expose ports and change persistent data.",
    "Compose rebuild": "Recreates selected services using newly built images. Review the entire build context.",
}
TEMPLATE = "{{json .}}"
LIST = {
    "Containers": ["ps", "-a"],
    "Images": ["image", "ls"],
    "Usage": ["stats", "--no-stream"],
    "Networks": ["network", "ls"],
    "Volumes": ["volume", "ls"],
    "Compose projects": ["compose", "ls", "--all"],
}
KINDS = {
    "container": "Containers",
    "image": "Images",
    "network": "Networks",
    "volume": "Volumes",
}


def config(kind, cfg):
    pass


def context(directory):
    root = db.path(directory)
    require(root.is_dir(), "Choose a dedicated project directory.")
    files = {}
    size = 0
    count = 0
    for folder, dirs, names in os.walk(root):
        lifecycle.checkpoint()
        count += 1
        require(count <= 100, "Use a smaller build directory.")
        for name in dirs + names:
            require(
                not name.startswith(".") or name == ".dockerignore",
                "Use a dedicated build directory without hidden files.",
            )
            if name == ".dockerignore":
                raise ValueError(
                    "Use a dedicated context containing only the files to send. Ignore files are not accepted."
                )
            p = db.path(Path(folder) / name)
            if p.is_dir():
                continue
            blob = dev_files.raw(p)
            size += len(blob)
            require(
                len(files) < 150 and size <= 4194304,
                "Use a build context under 4 MiB and 150 files.",
            )
            text = blob.decode("utf8")
            require(
                "\0" not in text and not sensitive(text),
                "Remove binary or sensitive build files.",
            )
            files[p.relative_to(root).as_posix()] = blob
    require("Dockerfile" in files, "A Dockerfile is required.")
    validate("Dockerfile", files["Dockerfile"].decode())
    return files


def compose(b):
    text = b.source().decode("utf-8-sig")
    require(
        "$" not in text and not sensitive(text),
        "Use self-contained Compose without interpolation or secrets.",
    )
    docs = yaml_docs(text)
    doc = docs[0]
    require(
        len(docs) == 1
        and isinstance(doc, dict)
        and set(doc) <= {"version", "name", "services"}
        and isinstance(doc.get("services"), dict)
        and doc["services"],
        "Use one self-contained Compose services document.",
    )
    require(
        doc.get("name", b.resource) == b.resource,
        "Compose project name does not match the file.",
    )
    allowed = set(
        "image build command entrypoint ports expose environment depends_on restart working_dir user read_only init healthcheck replicas mem_limit cpus".split()
    )
    for name, svc in doc["services"].items():
        match(name)
        require(
            isinstance(svc, dict)
            and set(svc) <= allowed
            and ("image" in svc or "build" in svc),
            "Unsupported Compose service. Host mounts, privileges, file references and external includes are blocked.",
        )
        if "build" in svc:
            require(svc["build"] == ".", "Use build: . in a dedicated directory.")
        if "image" in svc:
            match(svc["image"], r"[a-z0-9][\w.:/-]{0,220}")
        env = svc.get("environment", {})
        require(
            isinstance(env, dict)
            and all(isinstance(v, (str, int, float, bool)) for v in env.values()),
            "Use explicit, non-sensitive environment mappings only.",
        )
        for nested in ("command", "entrypoint"):
            if nested in svc:
                require(
                    isinstance(svc[nested], (list, str)),
                    "Use literal Compose commands only.",
                )
    require(
        not b.option or b.option in doc["services"], "Select a service in the file."
    )
    files = {}
    if b.action == "Compose rebuild":
        require(
            any("build" in s for s in doc["services"].values()),
            "No build service in this file.",
        )
        files = context(db.path(b.file).parent)
        require(
            files.get(Path(b.file).name) == text.encode()
            or db.digest(files[Path(b.file).name]) == b.identity["sha256"],
            "Compose source changed.",
        )
    b.data.update(compose=doc, files=files)


def bind(b):
    b.cli("docker")
    b.identity.update(endpoint=ENDPOINT)
    if b.action.startswith("Compose ") and b.file:
        match(b.resource, r"[a-z0-9][a-z0-9_-]{0,62}")
        if b.option:
            match(b.option)
        compose(b)
    elif b.resource:
        if "image" in b.action.lower() or b.action == "Layers":
            match(b.resource, r"[a-z0-9][\w.:/-]{0,220}")
            if b.action in {"Pull image", "Build image"}:
                require(
                    ":" in b.resource.split("/")[-1], "Choose an explicit image tag."
                )
        else:
            match(b.resource)
    if b.action == "Build image":
        b.data["files"] = context(b.file)
    if b.data.get("files"):
        b.caps.add("directory.read")
        b.identity["context"] = digest(
            {k: db.digest(v) for k, v in b.data["files"].items()}
        )
    if b.action in WRITE[NAME]:
        b.caps.add("container.manage")
        if b.action in {
            "Build image",
            "Pull image",
            "Compose up",
            "Compose rebuild",
            "Start",
            "Unpause",
            "Restart",
            "Compose start",
            "Compose restart",
        }:
            b.caps.add("network.access")


def rows(value):
    if value.startswith("["):
        return json.loads(value)
    return [json.loads(line) for line in value.splitlines() if line.strip()]


def call(b, *args, cwd=None):
    return b.command("--host", ENDPOINT, *args, cwd=cwd)


def listing(b, action):
    args = LIST[action]
    if action == "Compose projects":
        return [
            pick(row, "Name Status") for row in rows(call(b, *args, "--format", "json"))
        ]
    return [
        pick(
            x,
            "ID Name Names Image Status State Ports Networks Size Tag Repository Driver Scope Mountpoint CreatedAt CPUPerc MemUsage MemPerc NetIO BlockIO PIDs",
        )
        for x in rows(
            call(
                b,
                *args,
                *([] if action == "Volumes" else ["--no-trunc"]),
                "--format",
                TEMPLATE,
            )
        )
    ]


def details(b, kind):
    item = json.loads(call(b, kind, "inspect", b.resource))[0]
    info = pick(
        item,
        "Id Name Created CreatedAt Driver Scope IPAM Size RepoTags RepoDigests Architecture Os RootFS Image",
    )
    if kind == "container":
        info.update(
            state=pick(
                item.get("State", {}),
                "Status Running Paused ExitCode StartedAt FinishedAt",
            ),
            configuration=pick(item["Config"], "Image User WorkingDir ExposedPorts"),
            variables=[v.split("=", 1)[0] for v in item["Config"].get("Env") or []],
            ports=item["NetworkSettings"]["Ports"],
            networks=list(item["NetworkSettings"]["Networks"] or {}),
        )
    if kind == "network":
        info["members"] = [
            pick(v, "Name IPv4Address IPv6Address")
            for v in (item.get("Containers") or {}).values()
        ]
    if kind == "volume":
        info["containers"] = call(
            b,
            "ps",
            "--all",
            "--filter",
            "volume=" + b.resource,
            "--format",
            "{{.ID}} {{.Names}}",
        ).splitlines()
    return info


def staged(b, path):
    for name, blob in b.data.get("files", {}).items():
        p = path / name
        p.parent.mkdir(exist_ok=True, parents=True)
        p.write_bytes(blob)


def compose_run(b, phase):
    with tempfile.TemporaryDirectory() as folder:
        root = Path(folder)
        staged(b, root)
        (root / "pascal-compose.json").write_text(
            json.dumps(b.data["compose"]), encoding="utf8"
        )
        args = [
            "compose",
            "--project-name",
            b.resource,
            "--file",
            "pascal-compose.json",
        ]
        service = [b.option] if b.option else []

        def execute(*tail):
            return call(b, *args, *tail, cwd=folder)

        execute("config", "--quiet")
        if b.action == "Compose configuration":
            return dict(
                services={
                    k: pick(v, "image build ports expose depends_on restart")
                    for k, v in b.data["compose"]["services"].items()
                }
            )
        if b.action == "Compose logs":
            return dict(
                lines=logs(
                    execute(
                        "logs", "--no-color", "--timestamps", "--tail", "150", *service
                    )
                )
            )

        def status():
            return [
                pick(v, "ID Name Service State Image ExitCode Ports")
                for v in rows(execute("ps", "--all", "--format", "json", *service))
            ]

        if phase != "apply":
            return dict(
                services=status(),
                desired={
                    name: dict(
                        **pick(
                            svc,
                            "image build ports expose restart depends_on user read_only cpus mem_limit working_dir",
                        ),
                        variables=list(svc.get("environment", {})),
                    )
                    for name, svc in b.data["compose"]["services"].items()
                },
                files=sorted(b.data["files"]),
            )
        op = b.action.split()[-1]
        cmd = {
            "up": ["up", "-d", "--no-build"],
            "rebuild": ["up", "-d", "--build", "--force-recreate"],
        }.get(op, [op])
        execute(*cmd, *service)
        return dict(services=status())


def run(b, phase):
    a, r = b.action, b.resource
    if a in LIST:
        return dict(resources=listing(b, a))
    if a == "Engine":
        return pick(
            json.loads(call(b, "info", "--format", TEMPLATE)),
            "ID Name ServerVersion Containers ContainersRunning Images NCPU MemTotal OSType Architecture",
        )
    if a.lower() in KINDS:
        return details(b, a.lower())
    if a == "Container logs":
        return dict(lines=logs(call(b, "logs", "--tail", "150", "--timestamps", r)))
    if a == "Layers":
        return dict(
            layers=[
                pick(x, "ID CreatedAt Size")
                for x in rows(call(b, "image", "history", r, "--format", TEMPLATE))
            ]
        )
    engine = call(b, "info", "--format", "{{.ID}}")
    require(engine, "Cannot verify the Docker engine identity.")
    if a.startswith("Compose "):
        return dict(engine=engine, **compose_run(b, phase))
    kind = next((k for k in KINDS if a.endswith(k)), "container")
    op = a.split()[0].lower()
    if phase == "plan":
        if op in {"create", "pull", "build"}:
            existing = listing(b, KINDS[kind])
            matches = [
                x
                for x in existing
                if r
                in {x.get("Name"), str(x.get("Repository")) + ":" + str(x.get("Tag"))}
            ]
            require(op != "create" or not matches, "Resource already exists.")
            return dict(
                engine=engine, current=matches, files=sorted(b.data.get("files", {}))
            )
        current = details(b, kind)
        if kind == "container":
            state = current["state"]["Status"]
            if op == "remove":
                require(
                    state in {"created", "exited", "dead"},
                    "Stop the container before removal.",
                )
            if op in {"start", "stop", "pause", "unpause"}:
                allowed = {
                    "start": {"exited", "created"},
                    "stop": {"running"},
                    "pause": {"running"},
                    "unpause": {"paused"},
                }
                require(
                    state in allowed[op],
                    "Container state does not allow this transition.",
                )
        if kind == "volume":
            require(
                not current["containers"] and current.get("Driver") == "local",
                "Volume is in use or externally managed.",
            )
        if kind == "network":
            require(
                not current["members"]
                and current["Name"]
                not in {"bridge", "none", "host", "nat", "ingress", "docker_gwbridge"}
                and current["Scope"] == "local",
                "Protected or nonempty network.",
            )
        return dict(engine=engine, current=current)
    if op == "build":
        with tempfile.TemporaryDirectory() as directory:
            staged(b, Path(directory))
            call(b, "build", "--tag", r, ".", cwd=directory)
    else:
        target = b.data["observed"].get("current")
        if kind in {"container", "network"} and op != "create":
            r = target["Id"]
        call(b, kind, "rm" if op == "remove" else op, r)
    if op == "remove":
        return dict(removed=r, receipt="Docker CLI exited successfully")
    return dict(observed=details(b, kind))

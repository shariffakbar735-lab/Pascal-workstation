"""Durable v1 HTTP adapter. All workflow state and retries belong to the service."""

import http.client
import json
import re
import time
from uuid import UUID

from . import lifecycle, permissions, store, studio
from .agents import seal, unseal
from .engine import field, tool

TASKS = {
    "math.add": {"a": 1, "b": 2},
    "math.multiply": {"a": 2, "b": 3},
    "text.transform": {"mode": "upper"},
    "text.concatenate": {"suffix": "!"},
    "system.sleep": {"seconds": 1},
    "data.validate_json": {"required": ["text"]},
    "system.fail": {"permanent": True},
    "system.random_failure": {"probability": 1, "until_attempt": 1},
}


def definition(doc):
    steps = []
    ids = []
    if doc.get("variables"):
        raise ValueError("Supply native run input as JSON at submission.")
    for n in doc["nodes"]:
        k = n["kind"]
        i = n["id"]
        config = n.get("args", {})
        if (
            set(n)
            - {
                "id",
                "kind",
                "args",
                "depends",
                "x",
                "y",
                "timeout",
                "attempts",
                "delay",
            }
            or k not in TASKS
            or not re.fullmatch(studio.KEY, i)
            or i in ids
            or n.get("depends", []) != ids[-1:]
        ):
            raise ValueError(
                "Connect each native task to its immediate predecessor in order."
            )
        if (
            not isinstance(config, dict)
            or config.get("source") is not None
            and config["source"] not in ids
        ):
            raise ValueError("Select an earlier native source.")
        allowed = set(TASKS[k]) | {"source"}
        if k == "text.transform":
            allowed.add("text")
        if k == "text.concatenate":
            allowed.update(("prefix", "separator", "parts"))
        if set(config) - allowed:
            raise ValueError("Invalid native task arguments.")
        timeout, attempts, delay = (
            n.get("timeout", 30),
            n.get("attempts", 3),
            n.get("delay", 2),
        )
        if any(
            type(x) != int or not 1 <= x <= cap
            for x, cap in ((timeout, 600), (attempts, 20), (delay + 1, 3601))
        ):
            raise ValueError("Check timeout and retry limits.")
        steps.append(
            dict(
                key=i,
                name=i,
                task_type=k,
                config=config,
                retry=dict(
                    max_attempts=attempts, delay_seconds=delay, max_delay_seconds=300
                ),
                timeout_seconds=timeout,
            )
        )
        ids.append(i)
    result = dict(name=doc["name"].strip(), description="", steps=steps)
    studio.clean(json.dumps(result, allow_nan=False), 100000)
    return result


def request(port, path, body=None):
    if not re.fullmatch("[1-9][0-9]{3,4}", port) or not 1024 <= int(port) <= 65535:
        raise ValueError("Choose a trusted local service port (1024 to 65535).")
    con = http.client.HTTPConnection(
        "127.0.0.1", int(port), timeout=lifecycle.remaining(6)
    )
    try:
        con.request(
            "GET" if body is None else "POST",
            "/api/v1/" + path,
            None if body is None else json.dumps(body, allow_nan=False),
            {"Content-Type": "application/json"},
        )
        r = con.getresponse()
        if r.status not in (200, 201):
            raise ValueError(
                f"Durable HTTP {r.status}. Inspect the timeline before attempting another action."
            )
        data = r.read(2000001)
        if len(data) > 2000000:
            raise ValueError("Durable response too large.")
        return json.loads(data)
    except (OSError, http.client.HTTPException, json.JSONDecodeError):
        raise ConnectionError(
            "Durable unavailable or invalid response. Reconcile pending submissions before creating another run."
        ) from None
    finally:
        con.close()


@tool(
    "studio.health",
    "Durable health",
    "Automation Studio",
    "Check trusted loopback service compatibility.",
    [field("port", "Port", default="8001")],
    network=True,
)
def health(port):
    info = request(port, "system/health")
    types = {r["task_type"] for r in request(port, "tasks/registry")}
    return dict(
        service=info,
        compatible=info.get("version") == "0.1.0"
        and info.get("api") == "healthy"
        and info.get("postgres") == "healthy"
        and set(TASKS) <= types,
        tasks=sorted(types),
    )


def publish(port, flow, version, body):
    if request(port, "definitions/validate", body).get("valid") is not True:
        raise ValueError("Native validation failed.")
    slug = f"pascal_{flow}_v{version}"
    found = [
        r
        for r in request(port, "workflows?search=" + slug)["items"]
        if r["workflow_key"] == slug
    ]
    w = (
        found[0]
        if found
        else request(port, "workflows", dict(workflow_key=slug, **body))
    )
    if w["draft"] != body:
        raise PermissionError("Durable draft differs from reviewed version.")
    wid = str(UUID(w["id"]))
    path = "workflows/" + wid
    pub = (
        request(port, path + "/versions/1")
        if w["latest_version"]
        else request(port, path + "/publish", {})
    )
    if pub["version"] != 1 or pub["workflow_id"] != wid or pub["definition"] != body:
        raise PermissionError("Publication changed. Save a new Studio version.")
    return wid


def receipt(c, port, nonce):
    store.check_scope(c)
    row = c.execute(
        "SELECT * FROM studio_receipts WHERE "
        + studio.SCOPE
        + " AND nonce=? AND mode='Durable'",
        (*studio.scope(), nonce),
    ).fetchone()
    if not row:
        raise PermissionError("No matching submission here.")
    data = unseal(c, studio.key("request", nonce), row["receipt"])
    if data["port"] != port:
        raise PermissionError("Check the original service port.")
    return data


def verify_run(run, data):
    if (
        run["workflow_id"] != data["wid"]
        or run["idempotency_key"] != data["body"]["idempotency_key"]
        or run["version"] != 1
        or data.get("run", run["id"]) != run["id"]
    ):
        raise PermissionError("Unexpected run identity.")
    return str(UUID(run["id"]))


def read(port, data):
    if not data.get("run"):
        raise ValueError("Unknown outcome. Reconcile using the original submission.")
    path = "runs/" + data["run"]
    result = request(port, path + "/timeline")
    verify_run(result["run"], data)
    result["attempts"] = request(port, path + "/attempts")
    result["submission"] = data["execution"]
    return result


@tool(
    "studio.timeline",
    "Durable timeline",
    "Automation Studio",
    "Read one scoped native execution.",
    [
        field("port", "Port", default="8001"),
        field("nonce", "Submission", required=True),
    ],
    network=True,
)
def timeline(port, nonce):
    with store.db() as c:
        data = receipt(c, port, nonce)
    return read(port, data)


@tool(
    "studio.durable",
    "Durable workflow control",
    "Automation Studio",
    "Submit only non-secret data to a trusted local Durable instance. A stopped request may still take effect.",
    [
        field(
            "action",
            "Operation",
            choices=["submit", "reconcile", "pause", "resume", "cancel", "retry"],
            required=True,
        ),
        field("port", "Port", default="8001"),
        field("nonce", "Submission", required=True),
        field("flow", "Workflow"),
        field("version", "Version"),
        field("text", "JSON input", default="{}"),
    ],
    network=True,
    permission="review",
)
def control(action, port, nonce, flow, version, text):
    if not re.fullmatch("[a-f0-9]{32}", nonce):
        raise ValueError("Invalid request identity.")
    if action == "submit":
        with store.db() as c:
            doc = studio.load(c, flow, int(version))
        if doc.get("mode") != "Durable":
            raise PermissionError("Choose a native workflow.")
        body = definition(doc)
        inputs = json.loads(studio.clean(text))
        if not isinstance(inputs, dict):
            raise ValueError("Use a JSON object.")
        studio.clean(json.dumps(inputs, allow_nan=False), 20000)
        if not health(port)["compatible"]:
            raise ValueError("Incompatible Durable service or database unavailable.")
        wid = publish(port, flow, version, body)
        data = dict(
            port=port,
            wid=wid,
            execution=permissions.active_run.get(),
            body=dict(
                input_data=inputs,
                version=1,
                idempotency_key="pascal-" + flow + "-" + nonce,
            ),
        )
        with store.db() as c:
            c.execute("BEGIN IMMEDIATE")
            studio.load(c, flow, int(version))
            if c.execute(
                "SELECT 1 FROM studio_receipts WHERE " + studio.SCOPE + " AND nonce=?",
                (*studio.scope(), nonce),
            ).fetchone():
                raise ValueError("Submission exists. Use Reconcile.")
            c.execute(
                "INSERT INTO studio_receipts VALUES(?,?,?,?,?,?,?,?,?,?)",
                (
                    *studio.scope(),
                    nonce,
                    flow,
                    int(version),
                    time.time(),
                    "Durable",
                    "unknown",
                    seal(c, studio.key("request", nonce), data),
                ),
            )
    else:
        with store.db() as c:
            data = receipt(c, port, nonce)
        if not health(port)["compatible"]:
            raise ValueError("Durable is unavailable or incompatible.")
        if action != "reconcile":
            read(port, data)
            run = request(port, "runs/" + data["run"] + "/" + action, {})
            verify_run(run, data)
            return run
        if data.get("run"):
            return read(port, data)["run"]
    # Only this API guarantees duplicate suppression for an identical pinned request.
    run = request(port, "workflows/" + data["wid"] + "/runs", data["body"])
    data["run"] = verify_run(run, data)
    with store.db() as c:
        c.execute("BEGIN IMMEDIATE")
        receipt(c, port, nonce)
        c.execute(
            "UPDATE studio_receipts SET reference=?,receipt=? WHERE "
            + studio.SCOPE
            + " AND nonce=?",
            (
                data["run"],
                seal(c, studio.key("request", nonce), data),
                *studio.scope(),
                nonce,
            ),
        )
    return run

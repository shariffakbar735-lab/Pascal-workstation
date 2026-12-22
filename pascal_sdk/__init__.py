"""PASCAL SDK 1. Build data-only extension packages with Python."""

import base64
import copy
import hashlib
import json
import re
from urllib.parse import urlsplit

FORMAT = "pascal.plugin/1"
INDEX = "pascal.registry/1"
RUNTIME = "pascal.declarative/1"
CATEGORIES = (
    "AI",
    "Development",
    "Infrastructure",
    "Network",
    "Security",
    "Automation",
    "Interface",
    "General",
)
EVENTS = (
    "install",
    "configure",
    "enable",
    "disable",
    "update",
    "rollback",
    "uninstall",
    "repair",
    "execute",
    "error",
)
# This is a map of allowed host bindings, never an implementation of host tools.
BINDINGS = {
    "pipeline": set(),
    "system.info": {"system.read"},
    "files.hash": {"project.access", "file.read"},
    "files.copy": {"project.access", "file.read", "file.write"},
    "git.status": {"project.access", "file.read"},
    "dev.tree": {"project.access", "file.read"},
    "dev.diagnostics": {"project.access", "file.read"},
    "dev.tools": {"system.read"},
    "dev.query": {
        "project.access",
        "database.access",
        "credential.use",
        "network.access",
    },
    "infra.inspect": {
        "system.read",
        "project.access",
        "file.read",
        "credential.use",
        "network.access",
        "machine.access",
    },
    "lab.subnet": set(),
    "lab.interfaces": {"system.read"},
    "lab.dns": {"network.access"},
    "security.dependencies": {"project.access", "file.read"},
    "knowledge.search": {"knowledge.read"},
    "knowledge.sync": {"knowledge.sync", "file.read", "network.access"},
    "remote.run": {"machine.access", "network.access"},
    "api.get": {"network.access", "api.access"},
    "project.context": {"project.access"},
    "machine.context": {"machine.access"},
}
PERMISSIONS = sorted(
    set.union(*BINDINGS.values())
    | {
        "tool.register",
        "workflow.register",
        "agent.register",
        "provider.register",
        "ui.contribute",
        "event.subscribe",
        "storage.write",
        "admin.request",
    }
)
OPS = {
    "trim",
    "upper",
    "lower",
    "title",
    "lines",
    "sort",
    "unique",
    "reverse",
    "prefix",
    "suffix",
    "replace",
    "sha256",
    "slug",
    "json",
    "count",
}
ID = r"[a-z][a-z0-9-]{1,26}"
KEY = r"[a-z][a-z0-9_]{0,22}"
SECRET = re.compile(
    r"(?i)-----BEGIN.{0,32}PRIVATE KEY|(?:sk-|gh[pousr]_|github_pat_|glpat-|AKIA|AIza|xox[baprs]-)[\w.-]{9,}|(?:bearer|basic)\s+[a-z0-9._~+/=-]{6,}|\beyJ[\w-]{8,}\.[\w-]{6,}\.|(?:secret|token|password|api[_-]?key)\s*[:=]\s*\S+"
)


def require(ok, message):
    if not ok:
        raise ValueError(message)


def canonical(value):
    return json.dumps(
        value,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
        allow_nan=False,
    ).encode()


def digest(value):
    return hashlib.sha256(canonical(value)).hexdigest()


def loads(data, limit=1000000):
    def unique(items):
        result = dict(items)
        require(len(result) == len(items), "Duplicate JSON key.")
        return result

    require(
        type(data) in (bytes, str) and len(data) <= limit, "Package exceeds size limit."
    )
    try:
        obj = json.loads(
            data,
            object_pairs_hook=unique,
            parse_constant=lambda _: require(False, "Non-finite JSON."),
        )
        require(len(canonical(obj)) <= limit, "Package too large.")
        return obj
    except (UnicodeError, RecursionError, ValueError, OverflowError):
        raise ValueError(
            "Invalid, duplicate, oversized or deeply nested JSON."
        ) from None


def fields(obj, required, optional=""):
    require(
        type(obj) is dict
        and set(required.split())
        <= obj.keys()
        <= set((required + " " + optional).split()),
        "Missing or unknown fields. Check " + required + ".",
    )


def plain(s, limit=500):
    require(
        type(s) is str and len(s) <= limit and "\0" not in s and not SECRET.search(s),
        "Expected bounded non-secret text.",
    )
    return s


def key(s, pattern=KEY):
    require(re.fullmatch(pattern, plain(s)), "Use a valid lowercase identifier.")
    return s


def version(s):
    require(
        re.fullmatch(r"(?:0|[1-9]\d{0,4})(?:\.(?:0|[1-9]\d{0,4})){2}", plain(s)),
        "Use a numeric version like 1.0.0.",
    )
    return tuple(map(int, s.split(".")))


def compatible(v, requirement):
    return (
        version(requirement["min"])
        <= version(v)
        <= version(requirement.get("max", "99999.99999.99999"))
    )


def https(value):
    url = urlsplit(plain(value))
    require(
        re.fullmatch(r"https://[a-zA-Z0-9.-]+(?::443)?(?:/[\w./-]*)?", value)
        and url.hostname
        and ".." not in value,
        "Use a public HTTPS URL without credentials, queries or fragments.",
    )
    return value


def array(value, limit=32):
    require(type(value) is list and len(value) <= limit, "Expected a bounded list.")
    return value


def settings(data):
    require(
        type(data) is dict and len(data) <= 32, "Expected a small configuration object."
    )
    for k, v in data.items():
        key(k)
        require(
            not re.search(r"secret|password|token|key$|authorization|credential", k),
            "Use host-managed credential references.",
        )
        plain(v, 1000)
    return data


def package_id(m, name):
    return "ext." + m["id"] + "." + name + ".v" + str(version(m["version"])[0])


def tool_permissions(t):
    p = BINDINGS[t["handler"]] | {"tool.register"}
    if t.get("credential"):
        p.add("credential.use")
    if "node" in t:
        p.add("workflow.register")
    if t.get("remember"):
        p.add("storage.write")
    return p


def required(m):
    out = set()
    for t in m["tools"]:
        out.update(tool_permissions(t))
    if m["agents"]:
        out.add("agent.register")
    if m["panels"]:
        out.add("ui.contribute")
    if m["events"]:
        out.add("event.subscribe")
    if m["triggers"]:
        out.add("workflow.register")
    if m.get("provider"):
        out.update(
            ("provider.register", "credential.use", "network.access", "api.access")
        )
    return out


def verify(m):
    if "signature" not in m:
        return ""
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

    item = m["signature"]
    fields(item, "public value algorithm")
    require(item["algorithm"] == "Ed25519", "Unsupported signature algorithm.")
    try:
        raw = base64.b64decode(item["public"], validate=True)
        signature = base64.b64decode(item["value"], validate=True)
        Ed25519PublicKey.from_public_bytes(raw).verify(
            signature, canonical({k: v for k, v in m.items() if k != "signature"})
        )
        return hashlib.sha256(raw).hexdigest()
    except Exception:
        raise ValueError("Invalid publisher signature.") from None


def sign(m, private):
    obj = copy.deepcopy(m)
    obj.pop("signature", None)
    validate(obj)
    encode = lambda b: base64.b64encode(b).decode()
    obj["signature"] = {
        "public": encode(private.public_key().public_bytes_raw()),
        "value": encode(private.sign(canonical(obj))),
        "algorithm": "Ed25519",
    }
    return obj


def validate(m):
    fields(
        m,
        "format runtime id name description author publisher category license version pascal dependencies permissions tools agents events triggers panels config config_version",
        "signature repository homepage documentation changelog provider migrate",
    )
    require(len(canonical(m)) <= 64000, "Manifest exceeds 64 KB.")
    require(
        m["format"] == FORMAT and m["runtime"] == RUNTIME,
        "Unsupported manifest or runtime. Only declarative SDK v1 packages are accepted.",
    )
    key(m["id"], ID)
    for f in ("name", "description", "author", "publisher", "license"):
        require(plain(m[f], 100 if f != "description" else 500).strip(), "Missing " + f)
    for f in ("repository", "homepage"):
        if f in m:
            https(m[f])
    for f in ("documentation", "changelog"):
        plain(m.get(f, ""), 5000)
    version(m["version"])
    require(m["category"] in CATEGORIES, "Unknown category.")
    require(
        type(m["dependencies"]) is dict and len(m["dependencies"]) <= 16,
        "Invalid dependencies.",
    )
    for k in m["dependencies"]:
        key(k, ID)
    for r in [m["pascal"], *m["dependencies"].values()]:
        fields(r, "min", "max")
        require(compatible(r["min"], r), "Inverted version range.")
    p = array(m["permissions"])
    require(
        all(x in PERMISSIONS for x in p) and len(set(p)) == len(p),
        "Unknown or duplicate permission.",
    )
    settings(m["config"])
    require(
        type(m["config_version"]) is int and 1 <= m["config_version"] <= 999,
        "Invalid configuration version.",
    )
    for old, new in settings(m.get("migrate", {})).items():
        require(new in m["config"], "Migration destination missing.")
    names = {}
    for t in array(m["tools"]):
        fields(t, "id name handler", "steps node url credential remember agent")
        nid = key(t["id"])
        require(
            nid not in names and plain(t["name"], 80).strip(),
            "Duplicate or unnamed tool.",
        )
        names[nid] = t
        op = t["handler"]
        require(
            type(op) is str and op in BINDINGS, "Unregistered or unsafe host operation."
        )
        require(
            ("steps" in t) == (op == "pipeline") and ("url" in t) == (op == "api.get"),
            "Entry point arguments do not match handler.",
        )
        if "url" in t:
            https(t["url"])
        if "credential" in t:
            require(op == "api.get", "Credentials require a fixed API endpoint.")
            key(t["credential"])
        if "agent" in t or "node" in t or "remember" in t:
            require(
                op == "pipeline"
                and type(t.get("agent", False)) is bool
                and type(t.get("remember", False)) is bool,
                "Only bounded transforms can be delegated.",
            )
            require(
                not (t.get("remember") and (t.get("agent") or "node" in t)),
                "Stateful tools are interactive only.",
            )
        if "node" in t:
            require(t["node"] == node_contract(), "Unsupported workflow contract.")
        if op == "pipeline":
            require(array(t["steps"], 16), "Provide a transformation.")
            for step in t["steps"]:
                fields(step, "op", "value find setting")
                a = step["op"]
                require(type(a) is str and a in OPS, "Unsupported transform.")
                if a in ("prefix", "suffix", "replace"):
                    require(
                        ("setting" in step) != ("value" in step),
                        "Select a literal or a declared setting.",
                    )
                    if "setting" in step:
                        require(step["setting"] in m["config"], "Unknown setting.")
                    else:
                        plain(step["value"], 256)
                    if a == "replace":
                        require(
                            plain(step.get("find"), 128),
                            "Replacement needs search text.",
                        )
                    elif "find" in step:
                        raise ValueError("Unexpected search text.")
                else:
                    fields(step, "op")
    for a in array(m["agents"], 8):
        fields(a, "name instructions tools", "provider model")
        require(
            plain(a["name"], 70)
            and plain(a["instructions"], 2000)
            and array(a["tools"]),
            "Agent definition incomplete.",
        )
        require(
            all(k in names and names[k].get("agent") for k in a["tools"]),
            "Agents can request only their declared pure tools.",
        )
        require(
            ("provider" in a) == ("model" in a), "Declare provider and model together."
        )
        for k in ("provider", "model"):
            plain(a.get(k, ""), 100)
    for panel in array(m["panels"], 8):
        fields(panel, "name text tool", "workspace")
        require(
            plain(panel["name"], 50)
            and plain(panel["text"], 500)
            and panel["tool"] in names
            and panel.get("workspace", "Extensions")
            in (
                "Extensions",
                "Development",
                "Containers",
                "Knowledge",
                "Networking",
                "Cybersecurity",
            ),
            "Invalid panel contribution.",
        )
    for trigger in array(m["triggers"], 8):
        fields(trigger, "name seconds")
        require(
            plain(trigger["name"], 50)
            and type(trigger["seconds"]) is int
            and 60 <= trigger["seconds"] <= 31536000,
            "Invalid timer.",
        )
    for event, message in settings(m["events"]).items():
        require(event in EVENTS, "Unsupported lifecycle event.")
    require(
        len({p["name"] for p in m["panels"]}) == len(m["panels"]),
        "Duplicate panel title.",
    )
    if "provider" in m:
        a = m["provider"]
        fields(a, "endpoint models chat auth capabilities")
        https(a["endpoint"])
        for k in ("models", "chat"):
            require(
                re.fullmatch(r"/[A-Za-z0-9/_-]{1,90}", plain(a[k]))
                and "//" not in a[k],
                "Invalid provider route.",
            )
        require(
            a["auth"] in ("bearer", "x-api-key") and a["capabilities"] == ["text"],
            "Only text chat is supported.",
        )
    require(required(m) <= set(p), "Declare every capability's required permissions.")
    require(names or "provider" in m or m["triggers"], "No entry points.")
    verify(m)
    return m


def node_contract():
    return {
        "input": {"text": "string"},
        "output": "string",
        "execution": "local",
        "retry": "manual",
        "idempotent": True,
        "compatibility": 1,
        "permissions": ["tool.register", "workflow.register"],
    }


def transform(t, text, config, trace=None):
    require(
        type(text) is str and len(text) <= 64000, "Input exceeds 64,000 characters."
    )
    for step in t["steps"]:
        op = step["op"]
        arg = config[step["setting"]] if "setting" in step else step.get("value", "")
        if op == "upper":
            text = text.upper()
        elif op == "lower":
            text = text.lower()
        elif op == "trim":
            text = text.strip()
        elif op == "title":
            text = text.title()
        elif op == "slug":
            text = re.sub("[^a-z0-9]+", "-", text.lower()).strip("-")
        elif op == "reverse":
            text = text[::-1]
        elif op == "lines":
            text = str(len(text.splitlines()))
        elif op == "count":
            text = str(len(text))
        elif op == "prefix":
            text = arg + text
        elif op == "suffix":
            text += arg
        elif op == "sha256":
            text = hashlib.sha256(text.encode()).hexdigest()
        elif op == "sort":
            text = "\n".join(sorted(text.splitlines()))
        elif op == "unique":
            text = "\n".join(dict.fromkeys(text.splitlines()))
        elif op == "json":
            text = canonical(loads(text, 64000)).decode()
        elif op == "replace":
            require(
                len(text) + text.count(step["find"]) * (len(arg) - len(step["find"]))
                <= 64000,
                "Replacement exceeds limit.",
            )
            text = text.replace(step["find"], arg)
        else:
            raise ValueError("Unknown operation.")
        require(len(text) <= 64000, "Transform exceeds output limit.")
        if trace is not None:
            trace.append(
                dict(
                    step=len(trace) + 1,
                    operation=op,
                    characters=len(text),
                    preview=text[:400],
                )
            )
    return text


class Plugin:
    """Authoring helper. No in-process plugin code is loaded by PASCAL."""

    def __init__(self, identifier, name, category, publisher, **metadata):
        self.manifest = dict(
            format=FORMAT,
            runtime=RUNTIME,
            id=identifier,
            name=name,
            category=category,
            publisher=publisher,
            author=publisher,
            description=name,
            license="MIT",
            version="1.0.0",
            pascal={"min": "1.0.0"},
            dependencies={},
            permissions=[],
            tools=[],
            agents=[],
            triggers=[],
            events={},
            panels=[],
            config={},
            config_version=1,
        )
        self.manifest.update(metadata)

    def tool(self, identifier, name, handler="pipeline", **options):
        self.manifest["tools"].append(
            dict(id=identifier, name=name, handler=handler, **options)
        )
        return self

    def node(self, identifier, name, steps):
        return self.tool(identifier, name, steps=steps, node=node_contract())

    def on(self, event, message):
        self.manifest["events"][event] = message
        return self

    def provider(
        self, endpoint, models="/models", chat="/chat/completions", auth="bearer"
    ):
        self.manifest["provider"] = dict(
            endpoint=endpoint,
            models=models,
            chat=chat,
            auth=auth,
            capabilities=["text"],
        )
        return self

    def agent(self, name, instructions, tools, **options):
        self.manifest["agents"].append(
            dict(name=name, instructions=instructions, tools=tools, **options)
        )
        return self

    def panel(self, name, text, tool, workspace="Extensions"):
        self.manifest["panels"].append(
            dict(name=name, text=text, tool=tool, workspace=workspace)
        )
        return self

    def trigger(self, name, seconds):
        self.manifest["triggers"].append(dict(name=name, seconds=seconds))
        return self

    def request(self, *perms):
        self.manifest["permissions"].extend(perms)
        return self

    def build(self):
        m = copy.deepcopy(self.manifest)
        m["permissions"] = sorted(required(m) | set(m["permissions"]))
        return validate(m)

    def run(self, tool, text, config=None):
        m = self.build()
        return test(m, tool, text, config)


def test(m, tool, text, config=None, trace=None):
    validate(m)
    t = next((t for t in m["tools"] if t["id"] == tool), None)
    require(
        t and t["handler"] == "pipeline",
        "Only pure transforms run offline. Inspect other bindings before installation.",
    )
    supplied = settings(config or {})
    require(supplied.keys() <= m["config"].keys(), "Undeclared configuration.")
    return transform(t, text, {**m["config"], **supplied}, trace)


def registry(*packages):
    return {"format": INDEX, "packages": [validate(m) for m in packages]}

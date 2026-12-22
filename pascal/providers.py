"""Maintained provider metadata and discovery for the shared assistant."""

import hashlib
import http.client
import ipaddress
import json
import re
import socket
import time
from urllib.parse import urlsplit

import keyring

from . import permissions, projects, store

# Endpoint, official dashboard, guide, starting ID, terms. The catalogue always takes precedence.
CATALOG = {
    "OpenRouter": (
        "https://openrouter.ai/api/v1",
        "https://openrouter.ai/settings/keys",
        "https://openrouter.ai/docs",
        "openrouter/free",
        "Router with both limited free and paid models. Routing and availability vary.",
    ),
    "Groq": (
        "https://api.groq.com/openai/v1",
        "https://console.groq.com/keys",
        "https://console.groq.com/docs/models",
        "llama-3.3-70b-versatile",
        "Fast hosted inference. Free tier subject to account limits, paid options available.",
    ),
    "Gemini": (
        "https://generativelanguage.googleapis.com/v1beta",
        "https://aistudio.google.com/apikey",
        "https://ai.google.dev/gemini-api/docs/models",
        "gemini-2.5-flash",
        "Google AI Studio. Free tier for eligible models and regions. Billing and data terms vary.",
    ),
    "Cerebras": (
        "https://api.cerebras.ai/v1",
        "https://cloud.cerebras.ai/",
        "https://inference-docs.cerebras.ai/",
        "",
        "Hosted inference. Check current account tier, eligibility and limits.",
    ),
    "OpenAI": (
        "https://api.openai.com/v1",
        "https://platform.openai.com/api-keys",
        "https://developers.openai.com/api/docs/models",
        "gpt-4.1-mini",
        "Paid API access. A ChatGPT subscription does not cover API charges.",
    ),
    "Anthropic": (
        "https://api.anthropic.com/v1",
        "https://platform.claude.com/settings/keys",
        "https://platform.claude.com/docs/en/api/models/list",
        "",
        "Claude Messages. Paid API access. Check the dashboard for any trial credit.",
    ),
    "Ollama": (
        "http://127.0.0.1:11434/v1",
        "",
        "https://docs.ollama.com/api/openai-compatibility",
        "",
        "Start Ollama and install a local chat model. Check whether the chosen model uses a cloud backend.",
    ),
    "LM Studio": (
        "http://127.0.0.1:1234/v1",
        "",
        "https://lmstudio.ai/docs/developer/openai-compat",
        "",
        "Load a chat model and start the local server in Developer.",
    ),
    "Local": (
        "http://127.0.0.1:11434/v1",
        "",
        "",
        "",
        "For a trusted OpenAI-compatible chat server on this computer. No key sent.",
    ),
    "Compatible": (
        "",
        "",
        "",
        "",
        "Custom public HTTPS service. Only use a trusted provider and its own key. Pricing unknown.",
    ),
}
LOCAL = {"Local", "Ollama", "LM Studio"}
BASES = {k: v[0] for k, v in CATALOG.items()}


def targets(host, port):
    try:
        results = socket.getaddrinfo(host, port, type=socket.SOCK_STREAM)
    except OSError:
        raise ValueError(
            "Provider address unavailable. Check the host and connection."
        ) from None
    for _, _, _, _, address in results:
        ip = ipaddress.ip_address(address[0])
        if (
            not ip.is_global
            or ip.is_multicast
            or ip.version == 6
            and (
                ip.ipv4_mapped
                or ip.sixtofour
                or ip.teredo
                or ip in ipaddress.ip_network("64:ff9b::/96")
            )
        ):
            raise PermissionError("Custom providers require a public HTTPS address.")
    if not results:
        raise ValueError("No provider address.")
    return results[0][4][0]


def adapter(kind):
    from .extensions import provider

    return provider(kind)


def catalog():
    from .extensions import available_providers

    return {
        **CATALOG,
        **{
            k: (
                a["endpoint"],
                "",
                "",
                "",
                "Plugin text adapter. Review endpoint, publisher, permissions and billing before supplying a key.",
            )
            for k, a in available_providers().items()
        },
    }


def endpoint(kind, custom=""):
    if isinstance(kind, str) and kind.startswith("Plugin/"):
        url = adapter(kind)["endpoint"].rstrip("/")
        if custom and custom.rstrip("/") != url:
            raise PermissionError("Provider endpoint changed.")
        return endpoint("Compatible", url)
    if kind not in CATALOG:
        raise ValueError("Unknown provider.")
    url = (custom if kind in {"Local", "Compatible"} else BASES[kind]).rstrip("/")
    p = urlsplit(url)
    if (
        not p.hostname
        or p.username is not None
        or p.password is not None
        or p.query
        or p.fragment
        or not re.fullmatch(r"[A-Za-z0-9:/._\[\]-]+", url)
        or ".." in p.path
        or len(url) > 400
    ):
        raise ValueError("Enter a base URL without any key, query or credentials.")
    if kind in LOCAL:
        if (
            p.hostname not in {"localhost", "127.0.0.1", "::1"}
            or p.scheme not in {"http", "https"}
            or (p.port or 0) < 1024
        ):
            raise ValueError("Choose a loopback model server with a port above 1023.")
    elif p.scheme != "https" or p.port not in {None, 443}:
        raise ValueError("Use a public HTTPS provider on port 443.")
    elif kind == "Compatible":
        permissions.check_access({"network.access"})
        targets(p.hostname, 443)
    return url


def http_error(code):
    detail = {
        400: "Check the model and request format.",
        401: "Key rejected. Replace or reactivate it.",
        403: "Key or account lacks access.",
        404: "Endpoint or model unavailable. Check the base URL and model ID.",
        429: "Rate limit or quota reached. Wait or review your account.",
        402: "Check billing and remaining credit.",
    }
    return ValueError(
        f"Provider HTTP {code}. "
        + detail.get(code, "Check provider status and try again later.")
    )


def fetch(kind, base, path, headers, payload=None, timeout=15, *, stream=False):
    p = urlsplit(endpoint(kind, base))
    if kind in LOCAL:
        ip = "::1" if p.hostname == "::1" else "127.0.0.1"
    else:
        ip = targets(p.hostname, 443)
    cls = (
        http.client.HTTPSConnection
        if p.scheme == "https"
        else http.client.HTTPConnection
    )
    con = cls(p.hostname, p.port, timeout=timeout)
    # Pin the validated address on this connection, retaining the original TLS name.
    con._create_connection = lambda addr, timeout, source: socket.create_connection(
        (ip, addr[1]), timeout, source
    )
    try:
        con.request(
            "GET" if payload is None else "POST",
            p.path + path,
            None if payload is None else json.dumps(payload).encode(),
            headers,
        )
        r = con.getresponse()
        if r.status != 200:
            raise http_error(r.status)
        if stream:
            from .ai_lab import receive_stream

            return receive_stream(r), {}
        raw = r.read(6000001)
        if len(raw) > 6000000:
            raise ValueError("Catalogue too large. Enter an ID manually.")
        data = json.loads(raw)
        if not isinstance(data, dict):
            raise ValueError("Unexpected provider response format.")
        limits = {
            k.lower(): v[:80]
            for k, v in r.getheaders()
            if re.fullmatch(
                r"(?i)(?:x-|anthropic-)?ratelimit-(?:limit|remaining|reset)-(?:requests|tokens)|retry-after",
                k,
            )
            and re.fullmatch(r"[\d .:TZmsdh+-]+", v)
        }
        return data, limits
    except (OSError, http.client.HTTPException, json.JSONDecodeError):
        raise ValueError(
            "Provider unavailable. Check your connection, server, URL and certificate."
        ) from None
    finally:
        con.close()


def model_id(value):
    from . import documents

    if (
        not isinstance(value, str)
        or documents.SENSITIVE.search(value)
        or len(value) > 200
        or not re.fullmatch(r"[\w.:-]+(?:/[\w.:-]+)*", value)
    ):
        raise ValueError("Use a valid model identifier.")
    return value


def describe(kind, row):
    name = model_id(row.get("id") or row.get("name", "").removeprefix("models/"))
    features = set()
    methods = row.get("supportedGenerationMethods", [])
    modes = row.get("architecture", {}).get("input_modalities", [])
    params = row.get("supported_parameters") or []
    if (
        "generateContent" in methods
        or "text" in row.get("architecture", {}).get("output_modalities", [])
        or kind == "Anthropic"
    ):
        features.add("Text")
    if "embedContent" in methods or "embedding" in name.lower():
        features.add("Embeddings")
    if "image" in modes:
        features.add("Vision")
    for symbol, label in (
        ("tools", "Tools"),
        ("reasoning", "Reasoning"),
        ("structured_outputs", "Structured output"),
        ("stream", "Streaming"),
    ):
        if symbol in params:
            features.add(label)
    context = (
        row.get("context_length")
        or row.get("inputTokenLimit")
        or row.get("max_input_tokens")
    )
    if type(context) == int and context > 0:
        features.add(f"{context:,} context")
    price = "Unknown / verify account"
    if kind == "OpenRouter":
        rates = row.get("pricing", {})
        try:
            x, y = (float(rates[k]) for k in ("prompt", "completion"))
            if x == y == 0:
                price = "Free with limits / listed text tokens only"
            elif min(x, y) >= 0:
                price = (
                    f"Paid · USD {x * 1e6:g} in / {y * 1e6:g} out per million tokens"
                )
        except (KeyError, TypeError, ValueError):
            pass
    return dict(
        id=name,
        features=sorted(features),
        price=price,
        chat=not (
            methods
            and "generateContent" not in methods
            or "Embeddings" in features
            and "Text" not in features
        ),
    )


def identity(kind, base):
    return hashlib.sha256((kind + base).encode()).hexdigest()


def secret(cfg):
    if cfg["kind"].startswith("Plugin/"):
        endpoint(cfg["kind"], cfg["endpoint"])
    if cfg["kind"] in LOCAL:
        return ""
    if cfg["credential"] != identity(cfg["kind"], cfg["endpoint"]):
        raise PermissionError("Provider identity mismatch.")
    value = keyring.get_password(projects.credential_service(), cfg["credential"])
    if not value:
        raise ValueError("Save an API key for this provider in this scope.")
    return value


def accounts():
    rows = store.items("ai_connections")
    active = store.items("ai").get("provider")
    if active:
        rows[active["kind"]] = {
            **rows.get(active["kind"], {}),
            **active,
            "enabled": True,
        }
    for kind, cfg in rows.items():
        if kind.startswith("Plugin/") and kind not in catalog():
            cfg["enabled"] = False
    return rows


def enabled():
    return {k: cfg for k, cfg in accounts().items() if cfg.get("enabled")}


def selected(task):
    cfg = store.items("ai").get(task)
    if not cfg:
        return store.items("ai").get("provider")
    entry = accounts().get(cfg["kind"])
    if (
        not entry
        or not entry.get("enabled")
        or entry["credential"] != cfg["credential"]
    ):
        return None
    return cfg


def discover(kind, base, key):
    if kind not in LOCAL or store.scope.get():
        permissions.check_access({"network.access"})
    if kind not in LOCAL and not key:
        key = secret(dict(kind=kind, endpoint=base, credential=identity(kind, base)))
    if kind in LOCAL:
        key = ""
    if not isinstance(key, str) or key and not re.fullmatch(r"[!-~]{1,4096}", key):
        raise ValueError("Paste the API key without spaces or line breaks.")
    headers = {"Authorization": "Bearer " + key} if key else {}
    if kind == "Anthropic":
        headers = {"x-api-key": key, "anthropic-version": "2023-06-01"}
    elif kind == "Gemini":
        headers = {"x-goog-api-key": key}
    usage = {}
    if kind == "OpenRouter":
        info = fetch(kind, base, "/key", headers)[0]["data"]
        usage = {
            k: info[k]
            for k in ("usage", "limit", "limit_remaining", "is_free_tier")
            if type(info.get(k)) in {int, float, bool}
        }
    route = "/models"
    if kind.startswith("Plugin/"):
        a = adapter(kind)
        route = a["models"]
        if a["auth"] == "x-api-key":
            headers = {"x-api-key": key}
    response, limits = fetch(kind, base, route, headers)
    rows = response.get("data", response.get("models"))
    if not isinstance(rows, list):
        raise ValueError("Model listing unsupported. Use a verified manual model ID.")
    models = []
    for row in rows[:1500]:
        try:
            if isinstance(row, dict) and not (key and key in json.dumps(row)):
                models.append(describe(kind, row))
        except (ValueError, TypeError, AttributeError):
            continue
    return dict(models=models, usage=usage, limits=limits, checked=time.time())


def remove(kind):
    cfg = accounts().get(kind)
    if not cfg:
        return
    if kind not in LOCAL:
        service = projects.credential_service()
        cred = cfg["credential"]
        if keyring.get_password(service, cred) is not None:
            keyring.delete_password(service, cred)
        if store.scope.get():
            store.remove("credentials", cred)
    for k in ("provider", "workflow", "fallback"):
        if store.items("ai").get(k, {}).get("kind") == kind:
            store.remove("ai", k)
    store.remove("ai_connections", kind)


def manage(d):
    projects.operator()
    from . import assistant

    action = d["action"]
    rows = accounts()
    if action == "list":
        options = catalog()
        for k, r in rows.items():
            if k.startswith("Plugin/") and k not in options:
                options[k] = (
                    r["endpoint"],
                    "",
                    "",
                    "",
                    "Plugin disabled or updated. Remove this connection or restore that exact plugin version.",
                )
        return dict(catalog=options, connections=rows, preferences=store.items("ai"))
    kind = d["kind"]
    cfg = rows.get(kind, {})
    if action == "remove":
        remove(kind)
        return True
    if kind.startswith("Plugin/"):
        adapter(kind)
    if action in {"test", "connect"}:
        base = endpoint(kind, d.get("endpoint", cfg.get("endpoint", "")))
        key = d.get("key", "")
        if cfg and cfg["endpoint"] != base and action == "connect":
            raise ValueError("Remove the old connection before changing its address.")
        if action == "connect" and d.get("manual") and kind in {"Compatible", "Local"}:
            if not key and not cfg and kind == "Compatible":
                raise ValueError("Enter a key.")
            info = dict(models=[], checked=None)
        else:
            info = discover(kind, base, key)
        if action == "test":
            return info
        model = model_id(d["model"].strip())
        if key and key in model:
            raise ValueError("Never use a key as a model ID.")
        match = next((m for m in info["models"] if m["id"] == model), None)
        if (
            match
            and not match["chat"]
            or not match
            and info["models"]
            and not d.get("manual")
        ):
            raise ValueError(
                "Choose an available text chat model. Embeddings cannot answer chat requests."
            )
        assistant.configure(kind, model, base, key)
        store.save(
            "ai_connections",
            kind,
            dict(**store.items("ai")["provider"], enabled=True, **info),
        )
        return True
    if not cfg:
        raise ValueError("Connect this provider first.")
    if action in {"enable", "disable"}:
        store.save("ai_connections", kind, {**cfg, "enabled": action == "enable"})
        if (
            action == "disable"
            and store.items("ai").get("provider", {}).get("kind") == kind
        ):
            store.remove("ai", "provider")
        return True
    if action in {"provider", "workflow", "fallback"} and cfg.get("enabled"):
        chosen = {k: cfg[k] for k in ("kind", "endpoint", "credential", "model")}
        if d.get("model"):
            chosen["model"] = model_id(d["model"])
            if (
                not any(
                    m["id"] == chosen["model"] and m["chat"]
                    for m in cfg.get("models", [])
                )
                and chosen["model"] != cfg["model"]
            ):
                raise ValueError("Select a saved chat model.")
        store.save("ai", action, chosen)
        return chosen
    raise ValueError("Enable the connection before use.")

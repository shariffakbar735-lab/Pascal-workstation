import json
from urllib.error import HTTPError
from urllib.parse import quote
from urllib.request import Request, build_opener

import keyring

from . import permissions, projects, providers, store
from .automation import validate_steps
from .engine import REGISTRY
from .toolkit import NoRedirect

PROVIDERS = providers.BASES


def configure(kind, model, endpoint, key):
    model = providers.model_id(model.strip())
    base = providers.endpoint(kind, endpoint)
    if kind in providers.LOCAL:
        key = ""
    if key and (
        key in model or key in base or not key.isprintable() or len(key) > 4096
    ):
        raise ValueError("Check the API key, model and endpoint.")
    identity = providers.identity(kind, base)
    existing = providers.accounts().get(kind)
    if existing and existing["endpoint"] != base and kind not in providers.LOCAL:
        raise ValueError("Remove the previous connection before changing its URL.")
    if key:
        if store.scope.get():
            store.save("credentials", identity, True)
        keyring.set_password(projects.credential_service(), identity, key)
    cfg = dict(kind=kind, model=model, endpoint=base, credential=identity)
    store.save("ai_connections", kind, dict(**cfg, enabled=True))
    store.save("ai", "provider", cfg)
    return {"configured": True}


def disconnect():
    providers.remove(store.items("ai").get("provider", {}).get("kind"))


def respond(message, operator=False):
    conf = store.items("ai").get("provider")
    if not conf:
        raise ValueError("Configure a provider and model in AI Providers first.")
    if not message.strip() or len(message) > 32000:
        raise ValueError("Enter a message of 1–32,000 characters.")
    kind, model, base = conf["kind"], conf["model"], conf["endpoint"]
    if kind not in providers.LOCAL or store.scope.get():
        permissions.check_access({"network.access"})
    key = providers.secret(conf)
    instruction = "You are PASCAL, a technical workstation assistant. Explain clearly. You have no direct access to the user's machine."
    grants = None
    if store.scope.get():
        project = projects.get(store.scope.get())
        grants = project["profile"]["agents"].get("operator", [])
        if operator and not grants:
            raise PermissionError("Grant eligible tools to the project operator first.")
        instruction += (
            "\nUser-provided project context:\n" + project["profile"]["ai_context"]
        )
    if operator:
        specs = [
            {"id": t.id, "fields": t.fields}
            for t in REGISTRY.values()
            if (t.automated or t.id == "workflow.run")
            and (grants is None or t.id in grants)
        ]
        instruction += (
            ' Propose a sequence using only these tools. Return JSON {"steps":[{"tool":"id","args":{}}]} without Markdown. "$previous" references the previous result. Use no more than 8 steps. Tools: '
            + json.dumps(specs)
        )
    reply = complete(kind, model, base, key, instruction, message)
    return _reply(reply, operator)


def complete(
    kind, model, base, key, instruction, message, *, timeout=60, experiment=None
):
    headers = {"Content-Type": "application/json"}
    if kind == "Anthropic":
        url = base + "/messages"
        headers.update({"x-api-key": key, "anthropic-version": "2023-06-01"})
        payload = {
            "model": model,
            "max_tokens": 2048,
            "system": instruction,
            "messages": [{"role": "user", "content": message}],
        }
    elif kind == "Gemini":
        url = base + "/models/" + quote(model, safe="") + ":generateContent"
        headers["x-goog-api-key"] = key
        payload = {
            "systemInstruction": {"parts": [{"text": instruction}]},
            "contents": [{"role": "user", "parts": [{"text": message}]}],
        }
    else:
        url = base + "/chat/completions"
        if key:
            headers["Authorization"] = "Bearer " + key
        payload = {
            "model": model,
            "messages": [
                {"role": "system", "content": instruction},
                {"role": "user", "content": message},
            ],
        }
    if experiment is not None:
        from .ai_lab import exchange

        return exchange(experiment, kind, base, key, headers, payload, url, timeout)
    if kind.startswith("Plugin/"):
        a = providers.adapter(kind)
        providers.endpoint(kind, base)
        if a["auth"] == "x-api-key":
            headers = {"Content-Type": "application/json", "x-api-key": key}
        response = providers.fetch(kind, base, a["chat"], headers, payload, timeout)[0]
        try:
            reply = response["choices"][0]["message"]["content"]
        except (TypeError, KeyError, IndexError):
            raise ValueError(
                "Plugin provider returned an invalid chat response."
            ) from None
        if not isinstance(reply, str):
            raise ValueError("Use a text chat model.")
        return reply.replace(key, "[redacted]") if key else reply
    if kind in providers.LOCAL or kind == "Compatible":
        response = providers.fetch(
            kind, base, "/chat/completions", headers, payload, timeout
        )[0]
    else:
        if base != PROVIDERS[kind]:
            raise PermissionError("Provider URL does not match its official address.")
        try:
            with build_opener(NoRedirect()).open(
                Request(url, data=json.dumps(payload).encode(), headers=headers),
                timeout=timeout,
            ) as r:
                response = json.loads(r.read(2000000))
        except HTTPError as exc:
            raise providers.http_error(exc.code) from None
        except (OSError, json.JSONDecodeError):
            raise ValueError(
                "The provider could not be reached or returned an invalid response."
            ) from None
    if kind == "Anthropic":
        reply = "\n".join(v["text"] for v in response["content"] if v["type"] == "text")
    elif kind == "Gemini":
        reply = "\n".join(
            v["text"]
            for v in response["candidates"][0]["content"]["parts"]
            if "text" in v
        )
    else:
        reply = response["choices"][0]["message"]["content"]
    if not isinstance(reply, str):
        raise ValueError("Use a text chat model.")
    return reply.replace(key, "[redacted]") if key else reply


def _reply(reply, operator):
    if operator:
        plan = json.loads(
            reply.strip()
            .removeprefix("\x60\x60\x60json")
            .removesuffix("\x60\x60\x60")
            .strip()
        )["steps"]
        if len(plan) > 8:
            raise ValueError("Operator plans support up to eight steps.")
        return {"steps": validate_steps(plan, allow_saved_workflow=True)}
    return {"reply": reply}

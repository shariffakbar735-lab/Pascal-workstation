"""Versioned project experiments through PASCAL's provider and retrieval adapters."""

import difflib
import hashlib
import json
import math
import re
import time

import psutil

from . import (
    agents,
    assistant,
    dev_state,
    embeddings,
    knowledge,
    lifecycle,
    operations,
    permissions,
    providers,
    retrieval,
    store,
)
from .dev_state import scope
from .engine import field as f
from .engine import tool

GROUP = "AI Engineering"
WHERE = operations.WHERE
MODES = ("Text", "JSON", "Tool", "Stream", "Keyword", "Semantic", "Hybrid")
RAG = MODES[4:]
NAME = f("name", "Experiment", required=True)
VERSION = f("version", "Version", required=True)
CASE = f("case", "Case number", default="1")
FIELDS = [NAME, VERSION, CASE]
VARS = re.compile(r"\{\{([A-Za-z_]\w*)\}\}")


def binding(*parts):
    return json.dumps(["ai-studio", *scope(), *parts])


def require(cond, message):
    if not cond:
        raise ValueError(message)


def canonical(v):
    return json.dumps(v, sort_keys=True, ensure_ascii=False, allow_nan=False)


def parse(s):
    def obj(pairs):
        require(len(dict(pairs)) == len(pairs), "Duplicate JSON fields.")
        return dict(pairs)

    v = json.loads(s, object_pairs_hook=obj)
    canonical(v)
    return v


def get(c, name, version):
    row = c.execute(
        "SELECT sealed FROM ai_versions WHERE " + WHERE + " AND name=? AND version=?",
        (*scope(), name, int(version)),
    ).fetchone()
    require(row, "Experiment version unavailable in this project.")
    return agents.unseal(c, binding(name, int(version)), row[0])


def model(kind, model):
    cfg = providers.enabled().get(kind)
    require(cfg, "Select an enabled provider in this project.")
    known = [r["id"] for r in cfg.get("models", []) if r["chat"]] + [cfg["model"]]
    require(providers.model_id(model) in known, "Select a configured chat model.")
    return cfg


def validate(data):
    require(
        isinstance(data, dict) and data.get("mode") in MODES,
        "Choose an experiment mode.",
    )
    require(len(canonical(data)) <= 64000, "Maximum dataset size is 64,000 characters.")
    dev_state.safe(canonical(data))
    require(
        not re.search(
            r'(?i)"(?:api[_-]?key|password|secret|authorization|credential|access_token|token)"\s*:',
            canonical(data),
        ),
        "Do not include secrets in experiment configurations.",
    )
    mode = data["mode"]
    cases = data.get("cases")
    require(isinstance(cases, list) and 1 <= len(cases) <= 50, "Provide 1 to 50 cases.")
    for item in cases:
        require(
            isinstance(item, dict) and isinstance(item.get("vars", {}), dict),
            "Use case objects with a vars object.",
        )
        for key in ("sources", "citations", "facts", "required"):
            require(
                isinstance(item.get(key, []), list)
                and all(isinstance(x, str) and x.strip() for x in item.get(key, [])),
                "Use lists of non-empty strings for " + key,
            )
        require(isinstance(item.get("answer", ""), str), "Use a text answer.")
        if mode in RAG:
            require(
                isinstance(item.get("query"), str) and 1 <= len(item["query"]) <= 512,
                "Provide a retrieval query.",
            )
        else:
            render(data, item)
    if mode in RAG:
        filters = data.get("filters", {})
        require(
            isinstance(filters, dict)
            and not set(filters)
            - {r["key"] for r in retrieval.FIELDS if r["key"] != "text"}
            and all(isinstance(v, str) for v in filters.values()),
            "Use Knowledge Search filters.",
        )
        with store.db() as c:
            retrieval.allowed(c, filters)
            if filters.get("source"):
                src = knowledge._source(c, filters["source"])
                data["loader"] = dict(
                    options=src["options"], kind=src["kind"], revision=src["revision"]
                )
            if mode != "Keyword":
                data["index"] = embeddings.current(c, False)["id"]
    else:
        cfg = model(data.get("provider"), data.get("model"))
        data["connection"] = providers.identity(cfg["kind"], cfg["endpoint"])
        require(
            mode not in {"Stream", "Tool"}
            or cfg["kind"] not in {"Anthropic", "Gemini"},
            "This adapter only exposes text and JSON checks here.",
        )
        require(
            type(data.get("temperature", 0)) in (float, int)
            and 0 <= data.get("temperature", 0) <= 2,
            "Temperature must be 0 to 2.",
        )
        require(
            type(data.get("maxTokens", 512)) is int
            and 1 <= data.get("maxTokens", 512) <= 4096,
            "Choose 1 to 4096 output tokens.",
        )
    return data


def render(data, case):
    values = case.get("vars", {})

    def insert(m):
        require(m[1] in values, "Missing template variable " + m[1])
        v = values[m[1]]
        return v if isinstance(v, str) else canonical(v)

    require(
        isinstance(data.get("template"), str)
        and data["template"].strip()
        and isinstance(data.get("system", ""), str),
        "Enter a prompt template.",
    )
    result = [VARS.sub(insert, data.get(k, "")) for k in ("system", "template")]
    require(sum(map(len, result)) <= 32000, "Limit prompt input to 32000 characters.")
    return result


def prepare(v):
    with store.db() as c:
        store.check_scope(c)
        data = get(c, v["name"], v["version"])
    number = int(v["case"])
    require(1 <= number <= len(data["cases"]), "Select a saved case.")
    return data, data["cases"][number - 1]


def target(tool, values):
    if tool not in {"experiment.run", "experiment.search"}:
        return "Scoped experiment library", set()
    data, case = prepare(values)
    mode = data["mode"]
    if tool == "experiment.search":
        require(
            mode == "Keyword", "Use reviewed execution for model or semantic requests."
        )
        return "Authorized local retrieval", set()
    if mode in RAG:
        require(mode != "Keyword", "Use experiment.search for keyword queries.")
        return embeddings.policy("knowledge.semantic", {"text": case["query"]}), {
            "network.access"
        }
    cfg = model(data["provider"], data["model"])
    require(
        providers.identity(cfg["kind"], cfg["endpoint"]) == data["connection"],
        "Connection changed. Save a new version.",
    )
    return (
        f"{mode} / {cfg['kind']} / {data['model']} / case {values['case']} / {cfg['endpoint']} / May incur charges. No fallback.",
        {"network.access"},
    )


@tool(
    "experiment.save",
    "Save experiment",
    GROUP,
    "Version a prompt or retrieval pipeline together with its evaluation dataset.",
    [
        NAME,
        f("previous", "Latest revision", default="0"),
        f("definition", "Experiment JSON", "area", required=True),
    ],
    permission="modify",
)
def save(name, previous, definition):
    require(re.fullmatch(r"[\w .-]{1,80}", name), "Use a short experiment name.")
    dev_state.safe(name)
    data = validate(parse(definition))
    with store.db() as c:
        c.execute("BEGIN IMMEDIATE")
        store.check_scope(c)
        v = c.execute(
            "SELECT coalesce(max(version),0) FROM ai_versions WHERE "
            + WHERE
            + " AND name=?",
            (*scope(), name),
        ).fetchone()[0]
        require(
            int(previous) == v, "Experiment changed. Load the latest version first."
        )
        v += 1
        c.execute(
            "INSERT INTO ai_versions VALUES(?,?,?,?,?,?,?)",
            (*scope(), name, v, time.time(), agents.seal(c, binding(name, v), data)),
        )
    return dict(name=name, version=v)


@tool(
    "experiment.library",
    "AI project library",
    GROUP,
    "List saved versions, models and recent measurements.",
)
def library():
    configs = providers.enabled()
    with store.db() as c:
        store.check_scope(c)
        versions = [
            dict(r)
            for r in c.execute(
                "SELECT name,version,stamp FROM ai_versions WHERE "
                + WHERE
                + " ORDER BY stamp DESC LIMIT 500",
                scope(),
            )
        ]
        history = []
        for rid, sealed in c.execute(
            "SELECT run,sealed FROM ai_trials WHERE "
            + WHERE
            + " ORDER BY stamp DESC LIMIT 500",
            scope(),
        ):
            row = agents.unseal(c, binding(rid), sealed)
            history.append(
                {
                    k: v
                    for k, v in row.items()
                    if k not in {"actual", "expected", "input", "references"}
                }
            )
    models = []
    for k, cfg in configs.items():
        entries = [r for r in cfg.get("models", []) if r.get("chat")]
        if cfg["model"] not in [m["id"] for m in entries]:
            entries.append(dict(id=cfg["model"], features=[], price="Unknown"))
        for m in entries:
            models.append(
                dict(
                    provider=k,
                    model=m["id"],
                    features=m["features"],
                    price=m["price"],
                    checked=cfg.get("checked"),
                    local=k in providers.LOCAL,
                )
            )
    return dict(
        models=models,
        history=history,
        versions=versions,
        hardware=dict(
            logicalCPUs=psutil.cpu_count(),
            availableGiB=round(psutil.virtual_memory().available / 2**30, 1),
        ),
    )


@tool(
    "experiment.open",
    "Inspect experiment",
    GROUP,
    "Inspect a version and its differences from the preceding version.",
    [NAME, VERSION],
)
def open_version(name, version):
    with store.db() as c:
        store.check_scope(c)
        v = int(version)
        current = get(c, name, v)
        prior = get(c, name, v - 1) if v > 1 else {}

    def lines(data):
        return json.dumps(
            data, indent=2, ensure_ascii=False, sort_keys=True
        ).splitlines()

    return dict(
        definition=current,
        diff="\n".join(difflib.unified_diff(lines(prior), lines(current), lineterm="")),
    )


@tool(
    "experiment.result",
    "Inspect trial",
    GROUP,
    "Inspect private evaluation evidence in the originating project.",
    [f("run", "Execution ID", required=True)],
)
def result(run):
    with store.db() as c:
        store.check_scope(c)
        r = c.execute(
            "SELECT sealed FROM ai_trials WHERE " + WHERE + " AND run=?",
            (*scope(), run),
        ).fetchone()
        require(r, "Trial unavailable.")
        row = agents.unseal(c, binding(run), r[0])
        retrieval.verify(c, row.get("references", []))
        return row


def receive_stream(response):
    parts = []
    size = 0
    usage = {}
    started = time.monotonic()
    first = None
    while True:
        lifecycle.checkpoint()
        line = response.readline(65537)
        size += len(line)
        require(
            line and len(line) <= 65536 and size <= 2000000,
            "Missing stream terminator or excessive output.",
        )
        if not line.startswith(b"data:"):
            continue
        raw = line[5:].strip()
        if raw == b"[DONE]":
            break
        event = parse(raw)
        usage = event.get("usage") or usage
        for choice in event.get("choices", []):
            text = choice["delta"].get("content")
            if text:
                if first is None:
                    first = round(1000 * (time.monotonic() - started))
                parts.append(text)
    require(parts, "No text in stream.")
    return dict(
        choices=[dict(message=dict(content="".join(parts)))],
        usage=usage,
        chunks=len(parts),
        firstBodyMs=first,
    )


def exchange(opts, kind, base, key, headers, payload, url, timeout):
    cfg = opts["config"]
    mode = cfg["mode"]
    path = url[len(base) :]
    if kind.startswith("Plugin/"):
        a = providers.adapter(kind)
        path = a["chat"]
        if a["auth"] == "x-api-key":
            headers = {"Content-Type": "application/json", "x-api-key": key}
    temp, limit = cfg.get("temperature", 0), cfg.get("maxTokens", 512)
    if kind == "Gemini":
        payload["generationConfig"] = dict(temperature=temp, maxOutputTokens=limit)
    else:
        payload.update(temperature=temp, max_tokens=limit)
    if mode == "Tool":
        payload.update(
            tools=[
                dict(
                    type="function",
                    function=dict(
                        name="echo",
                        description="Return the requested text without side effects.",
                        parameters=dict(
                            type="object",
                            properties=dict(text=dict(type="string")),
                            required=["text"],
                            additionalProperties=False,
                        ),
                    ),
                )
            ],
            tool_choice="required",
        )
    if mode == "Stream":
        payload["stream"] = True
    if mode == "JSON" and cfg.get("nativeJSON") is True:
        require(
            kind not in ("Gemini", "Anthropic"),
            "Select plain JSON validation for this adapter.",
        )
        payload["response_format"] = {"type": "json_object"}
    response = providers.fetch(
        kind, base, path, headers, payload, timeout, stream=mode == "Stream"
    )[0]
    usage = response.get("usage") or response.get("usageMetadata") or {}
    for k, v in {
        **usage,
        **{k: response.get(k) for k in ("chunks", "firstBodyMs")},
    }.items():
        if (
            k
            in {
                "input_tokens",
                "output_tokens",
                "total_tokens",
                "prompt_tokens",
                "completion_tokens",
                "promptTokenCount",
                "candidatesTokenCount",
                "totalTokenCount",
                "cost",
                "chunks",
                "firstBodyMs",
            }
            and type(v) in (int, float)
            and 0 <= v <= 1e12
            and math.isfinite(v)
        ):
            opts["usage"][k] = v
    if kind == "Gemini":
        reply = "".join(
            p.get("text", "") for p in response["candidates"][0]["content"]["parts"]
        )
    elif kind == "Anthropic":
        reply = "".join(p["text"] for p in response["content"] if p["type"] == "text")
    else:
        message = response["choices"][0]["message"]
        reply = (
            canonical(message.get("tool_calls", []))
            if mode == "Tool"
            else message["content"]
        )
    require(
        isinstance(reply, str) and len(reply) <= 64000, "Expected a bounded text reply."
    )
    return dev_state.redact(reply.replace(key, "[redacted]") if key else reply)


def check(mode, case, actual):
    try:
        value = actual
        if mode == "JSON":
            value = parse(actual)
            if (
                not isinstance(value, dict)
                or not set(case.get("required", [])) <= value.keys()
            ):
                return "Fail"
        if mode == "Tool":
            calls = parse(actual)
            if (
                len(calls) != 1
                or calls[0]["type"] != "function"
                or calls[0]["function"]["name"] != "echo"
            ):
                return "Fail"
            value = parse(calls[0]["function"]["arguments"])
            if (
                not isinstance(value, dict)
                or set(value) != {"text"}
                or not isinstance(value["text"], str)
            ):
                return "Fail"
        if "expected" in case:
            return "Pass" if canonical(value) == canonical(case["expected"]) else "Fail"
        return "Pass" if mode in ("JSON", "Tool") else "Diagnostic"
    except (ValueError, KeyError, IndexError, TypeError):
        return "Fail"


def search(data, case):
    filters = {
        **{k["key"]: k["default"] for k in retrieval.FIELDS},
        **data.get("filters", {}),
        "text": case["query"],
    }
    if filters["source"]:
        with store.db() as c:
            require(
                data["loader"]["revision"]
                == knowledge._source(c, filters["source"])["revision"],
                "Source configuration changed. Save a new version.",
            )
    if data["mode"] == "Keyword":
        response = retrieval.search(filters)
    else:
        with store.db() as c:
            require(
                data["index"] == embeddings.current(c, False)["id"],
                "Embedding index changed. Save a new version.",
            )
        response = embeddings.semantic(data["mode"], **filters)
    hits = response["results"]
    refs = [r["reference"] for r in hits]
    docs = {r["path"] or r["source"] or r["memory"] for r in refs}
    expected = set(case.get("sources", []))
    found = expected & docs
    scores = dict(documents=len(docs), chunks=len(refs))
    if expected:
        scores.update(
            precision=len(found) / len(docs) if docs else 0,
            recall=len(found) / len(expected),
        )
    cited = set(case.get("citations", []))
    if cited:
        scores["citationSupport"] = len(docs & cited) / len(cited)
    context = " ".join(h["excerpt"] for h in hits).casefold()
    facts = case.get("facts", [])
    if facts:
        scores["contextCoverage"] = sum(x.casefold() in context for x in facts) / len(
            facts
        )
    answer = case.get("answer")
    if answer:
        tokens = set(re.findall(r"\w+", answer.casefold()))
        if tokens:
            scores["answerWordOverlap"] = len(
                tokens & set(re.findall(r"\w+", context))
            ) / len(tokens)
    outcome = (
        ("Pass" if docs == expected and not cited - docs else "Fail")
        if expected
        else "Diagnostic"
    )
    return dict(
        input=case["query"],
        expected=case,
        actual=hits,
        references=refs,
        measurements=scores,
        status=outcome,
    )


def evaluate(name, version, case, local):
    params = dict(name=name, version=version, case=case)
    target("experiment.search" if local else "experiment.run", params)
    data, item = prepare(params)
    mode = data["mode"]
    rid = permissions.active_run.get()
    start = time.monotonic()
    row = dict(
        run=rid,
        stamp=time.time(),
        name=name,
        version=int(version),
        case=int(case),
        mode=mode,
        dataset=hashlib.sha256(canonical(data["cases"]).encode()).hexdigest(),
        usage={},
    )
    if mode not in RAG:
        kind = data["provider"]
        cfg = model(kind, data["model"])
        system, message = render(data, item)
        row.update(
            provider=kind,
            model=data["model"],
            temperature=data.get("temperature", 0),
            maxTokens=data.get("maxTokens", 512),
            input=[system, message],
            expected=item,
        )
    try:
        if mode in RAG:
            row.update(search(data, item))
        else:
            answer = assistant.complete(
                kind,
                data["model"],
                cfg["endpoint"],
                providers.secret(cfg),
                system,
                message,
                timeout=lifecycle.remaining(45),
                experiment=dict(config=data, usage=row["usage"]),
            )
            row.update(actual=answer, status=check(mode, item, answer))
        if row["status"] == "Fail":
            row["error"] = "validation"
    except (ValueError, KeyError, TypeError, IndexError, OSError) as exc:
        row.update(
            status="Error",
            error="retrieval_error" if mode in RAG else operations.category(exc),
        )
    row["durationMs"] = round((time.monotonic() - start) * 1000, 2)
    with store.db() as c:
        c.execute("BEGIN IMMEDIATE")
        store.check_scope(c)
        retrieval.verify(c, row.get("references", []))
        c.execute(
            "INSERT INTO ai_trials VALUES(?,?,?,?,?,?)",
            (rid, *scope(), row["stamp"], agents.seal(c, binding(rid), row)),
        )
        operations.prune(c, "ai_trials", operations.config(c)[1]["trials"])
    import hmac

    with store.db() as c:
        digest = hmac.digest(
            permissions._key(c),
            permissions._canonical([*scope(), name, version, case]),
            "sha256",
        ).hex()[:20]
    operations.evidence(
        binding=digest,
        **{
            k: v
            for k, v in row.items()
            if k
            in {
                "provider",
                "model",
                "version",
                "mode",
                "usage",
                "durationMs",
                "error",
                "measurements",
                "status",
                "case",
            }
        },
    )
    if row["status"] == "Error":
        raise ValueError(
            "Experiment failed. Inspect trial " + rid + " (" + row["error"] + ")."
        )
    return row


@tool(
    "experiment.search",
    "Evaluate retrieval",
    GROUP,
    "Run a saved keyword retrieval case against authorized content.",
    FIELDS,
)
def local_search(name, version, case):
    return evaluate(name, version, case, True)


@tool(
    "experiment.run",
    "Evaluate model or embedding",
    GROUP,
    "Send one saved case to its fixed endpoint. Charges may apply.",
    FIELDS,
    permission="review",
    network=True,
)
def run(name, version, case):
    return evaluate(name, version, case, False)

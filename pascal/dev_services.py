"""Reviewed project API templates, credential-bound SQL connections and Git operations."""

import json
import re
import ssl
import time
from urllib.parse import urlsplit

import keyring
import yaml

from . import dev_files, host, lifecycle, netprobe, projects, store, toolkit
from . import dev_state as db

METHODS = ["GET", "HEAD", "POST", "PUT", "PATCH", "DELETE"]
ENGINES = ["SQLite", "PostgreSQL", "MySQL"]
GITHUB = [
    "Issues",
    "Pull requests",
    "CI runs",
    "Issue comments",
    "Pull request reviews",
    "Pull request files",
]
GIT = [
    "Merge fast-forward",
    "Stash",
    "Apply stash",
    "Conflicts",
    "Remotes",
    "Add GitHub remote",
    "Rebase on local branch",
    "Abort rebase",
]
PRIVATE = re.compile(
    r"(?i)password|passwd|auth|cookie|session|private|secret|token|api[-_]?key|credential|bearer|signature"
)
ALIAS = r"[a-zA-Z0-9_-]{1,48}"


def json_object(text):
    obj = json.loads(text or "{}")
    if not isinstance(obj, dict) or not all(
        isinstance(x, str) and isinstance(y, str) for x, y in obj.items()
    ):
        raise ValueError("Expected a JSON object with text values.")
    return obj


def scrub(value):
    if isinstance(value, dict):
        return {
            k: "[redacted]" if PRIVATE.search(k) else scrub(v) for k, v in value.items()
        }
    if isinstance(value, list):
        return [scrub(x) for x in value]
    if isinstance(value, str):
        return db.redact(value)
    return value


def api_input(v):
    fields = {"method", "url", "headers", "query", "body", "variables", "token"}
    if set(v) - fields or v.get("method") not in METHODS or not v.get("url"):
        raise ValueError("Choose a method and URL.")
    args = {k: v.get(k, "") for k in fields}
    variables = json_object(args.pop("variables"))
    if len(variables) > 40 or any(
        not re.fullmatch(r"\w{1,50}", k) or PRIVATE.search(k) for k in variables
    ):
        raise ValueError("Only non-secret named environment values are allowed.")
    for k in ("url", "query", "headers", "body"):

        def substitute(m):
            if m[1] not in variables:
                raise ValueError("Missing request environment value.")
            return variables[m[1]]

        args[k] = re.sub(r"\{\{(\w+)\}\}", substitute, args[k])
    if args["token"] and not re.fullmatch("@project:" + ALIAS, args["token"]):
        raise PermissionError("Select a project vault reference, never a raw token.")
    origin = netprobe.origin(args["url"])
    if urlsplit(args["url"]).query or "?" in args["url"]:
        raise ValueError("Use the separate query field.")
    if args["token"] and not origin.startswith("https://"):
        raise PermissionError("Use HTTPS for project credentials.")
    for k in ("headers", "query"):
        for row in args[k].splitlines():
            if not row.strip():
                continue
            name, sep, value = row.partition(":" if k == "headers" else "=")
            if (
                not sep
                or PRIVATE.search(name)
                or not re.fullmatch(r"[A-Za-z0-9_.-]+", name.strip())
                or name.lower().strip()
                in {
                    "host",
                    "connection",
                    "transfer-encoding",
                    "content-length",
                    "upgrade",
                    "proxy-connection",
                    "te",
                    "trailer",
                }
            ):
                raise ValueError("Remove sensitive or routing headers and query keys.")
    if len(args["body"].encode()) > 131072:
        raise ValueError("Body exceeds 128 KiB.")
    for k in ("url", "query", "body", "headers"):
        db.safe(args[k])
    return origin, args


def template(v):
    api_input(v)
    for k, s in v.items():
        if k == "token":
            continue
        db.safe(s)
        if PRIVATE.search(s):
            raise ValueError(
                "Use only non-secret request templates. Keep credentials in the vault."
            )
    return v


def request(**v):
    origin, args = api_input(v)
    req = toolkit.http_request(**args)
    reply = toolkit.send_request(req)
    body = reply["body"]
    try:
        body = json.dumps(
            scrub(json.loads(body)), indent=2, ensure_ascii=False, allow_nan=False
        )
    except (RecursionError, ValueError):
        body = db.redact(body)
    reply["body"] = body
    reply["reason"] = db.redact(str(reply.get("reason", "")))
    reply["headers"] = [
        (
            k,
            v
            if k.lower()
            in {
                "content-type",
                "content-length",
                "date",
                "cache-control",
                "last-modified",
            }
            else "[redacted]",
        )
        for k, v in reply["headers"]
    ]
    if args["token"]:
        secret = req.get_header("Authorization")[7:]
        reply["body"] = reply["body"].replace(secret, "[redacted]")
        reply["headers"] = [
            (k, val.replace(secret, "[redacted]")) for k, val in reply["headers"]
        ]
        reply["reason"] = ""
    db.record(
        "request",
        dict(
            target=origin,
            action=args["method"],
            outcome=str(reply["status"]),
            elapsed=reply["elapsed_ms"] / 1000,
        ),
    )
    return reply


def openapi(path):
    text = dev_files.raw(db.path(path)).decode("utf-8-sig")
    if len(text) > 262144:
        raise ValueError("OpenAPI document exceeds 256 KiB.")
    if any(
        isinstance(
            t, (yaml.tokens.AnchorToken, yaml.tokens.AliasToken, yaml.tokens.TagToken)
        )
        for t in yaml.scan(text)
    ):
        raise ValueError("Expand YAML anchors and remove custom tags first.")
    doc = yaml.safe_load(text)
    if (
        not isinstance(doc, dict)
        or not str(doc.get("openapi", "")).startswith("3.")
        or not isinstance(doc.get("paths"), dict)
    ):
        raise ValueError("Select an OpenAPI 3 JSON or YAML document.")
    rows = []
    for route, methods in doc["paths"].items():
        if not isinstance(methods, dict):
            continue
        for method, item in methods.items():
            if str(method).upper() in METHODS and isinstance(item, dict):
                rows.append(
                    dict(
                        method=method.upper(),
                        path=str(route)[:512],
                        summary=db.redact(str(item.get("summary", "")))[:300],
                        parameters=[
                            x.get("name")
                            for x in item.get("parameters", [])[:30]
                            if isinstance(x, dict)
                        ],
                    )
                )
    return dict(version=str(doc["openapi"]), paths=rows[:250], limited=len(rows) > 250)


def database(v):
    if (
        v.get("driver") not in ENGINES
        or set(v) - {"driver", "path", "host", "port", "database", "user", "access"}
        or v.get("access") not in {"Read only", "Read and write"}
    ):
        raise ValueError("Choose a supported database profile and access level.")
    if v["driver"] == "SQLite":
        if not v.get("path"):
            raise ValueError("Enter a SQLite path.")
        p = db.path(v["path"], database=True)
        if p.is_dir() or not p.parent.is_dir():
            raise ValueError("Choose a database filename.")
        for suffix in ("-wal", "-shm", "-journal"):
            db.path(str(p) + suffix)
        return dict(driver="SQLite", path=db.relative(p), access=v["access"])
    if not all(v.get(k) for k in ("host", "port", "database", "user")):
        raise ValueError("Enter a hostname, port, database and user.")
    netprobe.hostname(v["host"])
    if (
        not v["port"].isdigit()
        or not 1 <= int(v["port"]) <= 65535
        or any(not re.fullmatch(r"[\w@.-]{1,90}", v[k]) for k in ("database", "user"))
    ):
        raise ValueError("Enter a hostname, port, database and user.")
    return {k: v[k] for k in ("driver", "host", "port", "database", "user", "access")}


def connection(name):
    profile = db.get("Database", name)
    if not profile:
        raise PermissionError("Select a database profile in this project.")
    return database(profile)


def password_name(profile):
    return "database." + db.digest(json.dumps(profile, sort_keys=True).encode())


def credential(profile, password, action):
    cfg = connection(profile)
    if cfg["driver"] == "SQLite":
        raise ValueError("SQLite does not need a password.")
    entry = password_name(cfg)
    service = projects.credential_service()
    if action == "Store":
        if not password:
            raise ValueError("Supply a password.")
        store.save("credentials", entry, dict(purpose="database"))
        keyring.set_password(service, entry, password)
    else:
        if keyring.get_password(service, entry) is not None:
            keyring.delete_password(service, entry)
        store.remove("credentials", entry)
    return dict(profile=profile, action=action)


def remote_sql(cfg, sql, write):
    seconds = max(1, int(lifecycle.remaining(8)))
    kwargs = dict(
        user=cfg["user"],
        host=cfg["host"],
        port=int(cfg["port"]),
        database=cfg["database"],
        password=keyring.get_password(
            projects.credential_service(), password_name(cfg)
        ),
    )
    if not kwargs["password"]:
        raise PermissionError("Store the password for this exact profile first.")
    cx = None
    try:
        if cfg["driver"] == "PostgreSQL":
            import pg8000.dbapi

            cx = pg8000.dbapi.connect(
                **kwargs,
                ssl_context=ssl.create_default_context(),
                timeout=seconds,
                startup_params={"statement_timeout": "8000"},
            )
            cur = cx.cursor()
            if not write:
                cur.execute("SET TRANSACTION READ ONLY")
        else:
            import pymysql

            cx = pymysql.connect(
                **kwargs,
                connect_timeout=seconds,
                read_timeout=seconds,
                write_timeout=seconds,
                ssl_verify_identity=True,
                ssl_verify_cert=True,
                ssl_disabled=False,
                local_infile=False,
                cursorclass=pymysql.cursors.SSCursor,
            )
            cur = cx.cursor()
            cur.execute("START TRANSACTION" + ("" if write else " READ ONLY"))
        cur.execute(sql)
        cols = [c[0] for c in cur.description or ()]
        rows = []
        size = 0
        truncated = False
        while cols:
            lifecycle.checkpoint()
            row = cur.fetchone()
            if row is None:
                break
            values = [None if v is None else str(v) for v in row]
            size += len(json.dumps(values))
            if size > 1000000 or len(rows) >= 500:
                truncated = True
                break
            rows.append(values)
        lifecycle.checkpoint()
        if write:
            cx.commit()
        else:
            cx.rollback()
        return dict(
            columns=cols,
            rows=rows,
            changed=cur.rowcount if write else 0,
            truncated=truncated,
        )
    except (lifecycle.Cancelled, lifecycle.DeadlineExceeded):
        raise
    except Exception:
        raise RuntimeError(
            "Database connection or statement failed. Check TLS, local vault, service, privileges and syntax. Inspect server state before repeating a write."
        ) from None
    finally:
        if cx:
            try:
                cx.close()
            except Exception:
                pass


def statement(profile, view, sql, table, write):
    cfg = connection(profile)
    driver = cfg["driver"]
    if write and cfg["access"] != "Read and write":
        raise PermissionError("Profile is read-only.")
    if view == "Tables":
        sql = {
            "SQLite": "SELECT name,type,sql FROM sqlite_schema WHERE type IN ('table','view','index') ORDER BY name",
            "PostgreSQL": "SELECT table_schema,table_name FROM information_schema.tables WHERE table_schema=current_schema()",
            "MySQL": "SELECT table_name FROM information_schema.tables WHERE table_schema=DATABASE()",
        }[driver]
    elif view != "SQL":
        if not re.fullmatch(r"[a-zA-Z_]\w{0,90}", table):
            raise ValueError("Choose a simple table name.")
        if view == "Rows":
            sql = f"SELECT * FROM {table} LIMIT 100"
        elif driver == "SQLite":
            sql = f"SELECT * FROM pragma_{'table_info' if view == 'Columns' else 'index_list'}('{table}')"
        elif view == "Columns":
            sql = (
                f"SELECT column_name,data_type,is_nullable FROM information_schema.columns WHERE table_name='{table}' AND table_schema="
                + ("current_schema()" if driver == "PostgreSQL" else "DATABASE()")
            )
        elif driver == "MySQL":
            sql = f"SHOW INDEX FROM {table}"
        else:
            sql = f"SELECT indexname,indexdef FROM pg_indexes WHERE schemaname=current_schema() AND tablename='{table}'"
    else:
        sql = sql.strip().removesuffix(";")
        db.safe(sql)
        if not sql or ";" in sql or PRIVATE.search(sql) or len(sql) > 64000:
            raise ValueError("Use one statement without credentials or secrets.")
        allowed = (
            "INSERT|UPDATE|DELETE|CREATE|ALTER|DROP|REPLACE"
            if write
            else "SELECT|WITH|EXPLAIN"
        )
        if not re.match(r"(?i)^(?:" + allowed + r")\b", sql):
            raise ValueError("Choose the matching read or write operation.")
        if driver != "SQLite" and re.search(
            r"(?i)\b(COPY|OUTFILE|DUMPFILE|LOAD_FILE|PROCEDURE|FUNCTION|TRIGGER|EXTENSION|ROLE|USER|SERVER|PROGRAM|LANGUAGE)\b",
            sql,
        ):
            raise PermissionError(
                "Administrative and external operations are unavailable."
            )
    return cfg, sql


def query(write, profile, sql, table="", view="SQL"):
    cfg, statement_text = statement(profile, view, sql, table, write)
    start = time.monotonic()
    if cfg["driver"] == "SQLite":
        result = host.query_database(
            db.path(cfg["path"], database=True),
            statement_text,
            write,
            metadata=view in {"Columns", "Indexes"},
        )
    else:
        result = remote_sql(cfg, statement_text, write)
    for row in result["rows"]:
        for i, name in enumerate(result["columns"]):
            row[i] = "[redacted]" if PRIVATE.search(name) else scrub(row[i])
    elapsed = round(time.monotonic() - start, 3)
    db.record(
        "write" if write else "query",
        dict(
            target=profile,
            action=statement_text.split()[0].upper(),
            outcome="completed",
            elapsed=elapsed,
            fingerprint=db.digest(statement_text.encode()),
        ),
    )
    return {
        **result,
        "profile": profile,
        "driver": cfg["driver"],
        "elapsed": elapsed,
        "connection": "Completed and closed",
    }


def repo():
    p = db.project()
    root = db.path(p["profile"]["repository"])
    projects.git_boundary(root, p, {})
    return root


def association():
    name = db.project()["profile"]["github"]
    if not re.fullmatch(r"[\w-]+/[\w.-]+", name) or name.split("/")[1] in {".", ".."}:
        raise ValueError("Associate owner/repository in Project settings first.")
    return name


def reference(value):
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_./-]{0,119}", value) or ".." in value:
        raise ValueError("Choose a simple branch or remote name.")
    return value


def git_args(action, value):
    if action in {"Merge fast-forward", "Rebase on local branch"}:
        branch = "refs/heads/" + reference(value)
        return (
            ["merge", "--ff-only", branch]
            if action == "Merge fast-forward"
            else ["rebase", branch]
        )
    if action == "Add GitHub remote":
        return [
            "remote",
            "add",
            reference(value),
            "https://github.com/" + association() + ".git",
        ]
    return {
        "Stash": ["stash", "push"],
        "Apply stash": ["stash", "apply"],
        "Conflicts": ["diff", "--name-only", "--diff-filter=U", "--no-ext-diff"],
        "Remotes": ["remote"],
        "Abort rebase": ["rebase", "--abort"],
    }[action]


def git(action, value):
    return dict(
        output=db.redact(host.git(repo(), git_args(action, value))) or "Git completed.",
        action=action,
    )


def sync(action, branch, account):
    url = "https://github.com/" + association() + ".git"
    ref = "refs/heads/" + reference(branch)
    argv = {
        "Fetch": ["fetch", "--no-tags", url, ref],
        "Pull fast-forward": ["pull", "--ff-only", "--no-rebase", url, ref],
        "Push": ["push", url, "HEAD:" + ref],
    }[action]
    tok = projects.token_for("@project:" + account, url) if account else ""
    try:
        out = host.git(repo(), argv, https=(url, tok))
        return dict(
            output=db.redact(out.replace(tok, "[redacted]") if tok else out),
            action=action,
        )
    except (OSError, ValueError):
        raise ValueError(
            "Git transfer failed. Verify account, branch and repository state before retrying."
        ) from None


def github(action, number, account, message=""):
    name = association()
    if action in {
        "Issue comments",
        "Pull request reviews",
        "Pull request files",
        "Comment",
        "Review",
    } and not re.fullmatch("[1-9][0-9]{0,9}", number):
        raise ValueError("Enter an issue or pull request number.")
    route = {
        "Issues": "issues",
        "Pull requests": "pulls",
        "CI runs": "actions/runs",
        "Issue comments": f"issues/{number}/comments",
        "Pull request reviews": f"pulls/{number}/reviews",
        "Pull request files": f"pulls/{number}/files",
        "Comment": f"issues/{number}/comments",
        "Review": f"pulls/{number}/reviews",
    }[action]
    url = "https://api.github.com/repos/" + name + "/" + route
    token = "@project:" + account if account else ""
    data = ""
    if action in {"Comment", "Review"}:
        if not token or not message.strip():
            raise ValueError(
                "Select the authorized GitHub account and supply a comment."
            )
        data = json.dumps(
            {
                "body": db.safe(message),
                **({"event": "COMMENT"} if action == "Review" else {}),
            }
        )
    req = toolkit.http_request(
        "POST" if data else "GET",
        url,
        "",
        "Accept: application/vnd.github+json\nContent-Type: application/json",
        token,
        data,
    )
    response = toolkit.send_request(req)
    if response["status"] not in {200, 201}:
        raise ValueError(
            "GitHub returned HTTP "
            + str(response["status"])
            + ". Verify repository, account and authorization."
        )
    if response["truncated"]:
        raise ValueError("Response exceeds the safe limit. Inspect GitHub directly.")
    body = response["body"]
    if token:
        body = body.replace(req.get_header("Authorization")[7:], "[redacted]")
    rows = json.loads(body)
    if isinstance(rows, dict):
        rows = rows.get("workflow_runs", [rows])
    allowed = {
        "number",
        "title",
        "body",
        "html_url",
        "status",
        "conclusion",
        "state",
        "filename",
        "additions",
        "deletions",
        "name",
        "head_branch",
        "created_at",
    }
    return dict(
        repository=name,
        action=action,
        results=[
            scrub({k: v for k, v in r.items() if k in allowed}) for r in rows[:30]
        ],
        coverage="First response page, up to 30 records.",
    )

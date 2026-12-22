"""Scoped security assessments, evidence and operator decisions on the standard engine."""

import hashlib
import json
import socket
import time
from uuid import uuid4

from . import VERSION, agents, documents, knowledge, lab, lifecycle, permissions, store
from . import security_checks as checks
from . import security_crypto as crypto
from . import security_dependencies as deps
from . import security_files as files
from .engine import field as f
from .engine import tool
from .toolkit import choice

GROUP = "Security Laboratory"
RULESET = "8.1"
LEVELS = ["Critical", "High", "Medium", "Low", "Informational"]
STATES = [
    "Open",
    "Acknowledged",
    "In progress",
    "Resolved",
    "Accepted risk",
    "False positive",
    "Fixed",
    "Reassessment required",
    "Verified",
]
VERIFICATION = [
    "Needs Manual Review",
    "Potential",
    "Probable",
    "Confirmed",
    "False Positive",
]
VERIFY_PREFIX = "Verification / "
REPORT = f("report", "Assessment ID", required=True)
PATH = f(
    "path",
    "Local file or directory",
    required=True,
    hint="One file or a single directory level. Relative paths use the selected project.",
)
PACKAGE = [
    choice("ecosystem", "Ecosystem", deps.ECOSYSTEMS),
    f("package", "Public package name", required=True),
    f("version", "Numeric version", required=True),
]
EXPECTED = f("expected", "Expected SHA-256 for one file (optional)")
PEM = f("public_key", "Public PEM or SSH key (never a private key)", "area")
MODULES = {
    "assess": (
        "Vulnerability Assessment",
        "Check one inventory item against the offline advisory subset. Add a vendor baseline to flag older releases.",
        PACKAGE + [f("latest", "Known current release (optional)")],
        deps.assess,
    ),
    "osv": (
        "OSV advisory lookup",
        "Send just this public package, ecosystem and version to api.osv.dev once. Do not submit private package names.",
        [choice("ecosystem", "Ecosystem", deps.ECOSYSTEMS[:-1]), *PACKAGE[1:]],
        deps.osv,
    ),
    "web": (
        "Web Application Security",
        "One authorized HEAD request, six-second socket timeout, no credentials or redirects. Enter only public, non-secret paths.",
        [f("url", "Authorized public HTTP(S) page", required=True)],
        checks.web,
    ),
    "network": (
        "Network Security Assessment",
        "Read selected local Network Laboratory evidence only. No new probes.",
        [f("reports", "Diagnostic run IDs separated by spaces", "area", required=True)],
        checks.network,
    ),
    "files": (
        "File and Malware Analysis",
        "Static inspection only, up to 32 files. Never uploads or executes a sample.",
        [
            PATH,
            EXPECTED,
            f(
                "indicators",
                "Local threat intelligence SHA-256 values, one per line",
                "area",
            ),
        ],
        files.analyze,
    ),
    "jwt": (
        "Authentication and JWT",
        "Local inspection only. No token or claim values saved. Verification needs a trusted public key.",
        [
            f("token", "Compact JWT", "password", required=True),
            choice("mode", "Expected algorithm", ["Decode only", "RS256", "EdDSA"]),
            PEM,
        ],
        crypto.jwt,
    ),
    "auth": (
        "Authentication configuration",
        "Review declared settings without entering credentials.",
        [
            f("application", "Application label", required=True),
            choice(
                "storage",
                "Password storage",
                [
                    "Unknown",
                    "Argon2id",
                    "scrypt",
                    "bcrypt",
                    "PBKDF2",
                    "Fast hash",
                    "Reversible",
                    "Plaintext",
                ],
            ),
            choice(
                "mfa", "Multi-factor authentication", ["Unknown", "Enabled", "Absent"]
            ),
            choice(
                "session", "Session controls", ["Unknown", "Protected", "Unprotected"]
            ),
            choice(
                "rotation", "Session rotation after sign-in", ["Unknown", "Yes", "No"]
            ),
        ],
        crypto.authentication,
    ),
    "crypto": (
        "Cryptography Workbench",
        "UTF-8 text. Verification expects a hexadecimal MAC or a Base64 signature. Outputs and input material are transient.",
        [
            choice("action", "Operation", crypto.ACTIONS),
            f("text", "Message or encoded data", "area"),
            f("key", "HMAC secret", "password"),
            PEM,
            f("expected", "Expected MAC or signature"),
            f("length", "Random bytes", default="32"),
            choice("algorithm", "Algorithm to review", crypto.ALGORITHMS),
        ],
        crypto.crypto,
    ),
    "forensics": (
        "Digital Forensics",
        "Acquire read-only evidence hashes and metadata. Extract timestamps and event classes from supported text logs.",
        [PATH, EXPECTED],
        files.analyze,
    ),
    "audit": (
        "Security Auditing",
        "Global mode • Review accessible Windows security settings on this computer. No elevation or writes.",
        [],
        checks.audit,
    ),
    "dependencies": (
        "Dependency Security",
        "Check a selected manifest or project directory offline. Static inspection only. No package commands.",
        [
            PATH,
            f(
                "baseline",
                "Optional approved release baselines",
                "area",
                hint="One per line, e.g. PyPI requests 2.32.3 or npm lodash 4.17.21",
            ),
        ],
        deps.dependencies,
    ),
}
REVIEW = {"web", "network", "files", "forensics", "dependencies", "audit", "osv"}
FILE_OPS = {"files", "forensics", "dependencies"}


def scope():
    return permissions.local_identity(), store.scope.get(), socket.gethostname()


def envelope(rid):
    return json.dumps(["security", rid, *scope()])


def read(c, rid):
    store.check_scope(c)
    row = c.execute(
        "SELECT sealed FROM security_assessments WHERE run=? AND owner=? AND project=? AND machine=?",
        (rid, *scope()),
    ).fetchone()
    if not row:
        raise PermissionError(
            "Assessment unavailable for this operator, project and machine."
        )
    report = agents.unseal(c, envelope(rid), row[0])
    states = {
        x["id"]: dict(x)
        for x in c.execute(
            "SELECT id,status,revision FROM security_findings WHERE assessment=?",
            (rid,),
        )
    }
    for item in report["findings"]:
        item.update(states[item["id"]])
    report["decisions"] = [
        dict(x)
        for x in c.execute(
            "SELECT * FROM security_changes WHERE finding IN (SELECT id FROM security_findings WHERE assessment=?) ORDER BY stamp,rowid",
            (rid,),
        )
    ]
    by_id = {item["id"]: item for item in report["findings"]}
    for item in by_id.values():
        item["verification"] = VERIFICATION[0]
    for change in report["decisions"]:
        item = by_id[change["finding"]]
        value = change["status"]
        if value.startswith(VERIFY_PREFIX):
            item["verification"] = value[len(VERIFY_PREFIX) :]
        elif value == "False positive":
            item["verification"] = "False Positive"
        elif change["previous"] == "False positive":
            item["verification"] = VERIFICATION[0]
    return report


def decision(c, v):
    r = read(c, v["report"])
    if "collection" in v:
        k = knowledge._collection(c, v["collection"])
        return f"{r['run']} v{len(r['decisions'])} → {k['name']} · {k['id']} r{k['revision']}"
    item = next((i for i in r["findings"] if i["id"] == v["finding"]), None)
    field = "verification" if "verification" in v else "status"
    if not item or str(item["revision"]) != v["revision"] or v[field] == item[field]:
        raise ValueError("Refresh the finding, then select a different status.")
    if field == "verification" and item["status"] == "False positive":
        raise ValueError(
            "Reopen the legacy false-positive disposition before reassessing."
        )
    if (
        field == "status"
        and item["verification"] == "False Positive"
        and v[field] in {"Fixed", "Verified", "Resolved"}
    ):
        raise ValueError("Review the false-positive decision first.")
    return f"{r['run']} · {item['title']} · {item['id']} r{item['revision']} · {field} · {item[field]} → {v[field]}"


def approved(c, target):
    store.check_scope(c)
    rid = permissions.active_run.get()
    run = lifecycle._get(c, rid)
    lifecycle._stop(run)
    signed = permissions._load(c, permissions._key(c), run["approval_id"])
    if signed["execution_run_id"] != rid or target != signed["target"]:
        raise PermissionError("Target changed. Request a fresh review.")
    return run


def selected(key, path):
    return files.selection(path, deps.MANIFESTS if key == "dependencies" else None)


def prefix():
    return socket.gethostname() + " · "


def policy(op, v, caller):
    key = op.split(".")[1]
    if caller.kind not in permissions.DIRECT and not (
        caller.kind == "Agent" and op in agents.SECURITY
    ):
        raise PermissionError(
            "Use an authorized operator or supervised security assignment."
        )
    if key in {"jwt", "crypto"} and caller.kind not in {"CLI", "GUI"}:
        raise PermissionError("Use the desktop or standalone CLI with standard input.")
    for name, value in v.items():
        if len(value) > (
            65536
            if name in {"token", "text", "indicators"}
            else 16384
            if name in {"key", "public_key", "expected"}
            else 1024
        ):
            raise ValueError("Security input exceeds its field limit.")
        if name not in {"token", "key", "text", "expected"}:
            documents.clean(value, 65536)
    extra = set()
    target = key
    if key in FILE_OPS:
        if key == "dependencies":
            deps.baselines(v["baseline"])
        path = files.local(v["path"])
        v["path"] = str(path)
        rows = selected(key, path)
        extra.add("file.read")
        if path.is_dir():
            extra.add("directory.read")
        target = f"{path} · {len(rows)} files · {files.snapshot(rows)}"
    elif key in {"assess", "osv"}:
        deps.validate(v)
        if key == "osv" and v["ecosystem"] == "ConanCenter":
            raise ValueError("Use a supported OSV ecosystem.")
        target = ("api.osv.dev · " if key == "osv" else "") + " ".join(
            v[k] for k in ("ecosystem", "package", "version")
        )
    elif key == "web":
        target = (
            "HEAD "
            + checks.site(v["url"])
            + " · page "
            + hashlib.sha256(v["url"].encode()).hexdigest()[:16]
        )
        extra.add("network.access")
    elif key == "network":
        target = "Local snapshots · " + " ".join(
            r["run"] for r in checks.sources(v["reports"])
        )
    elif key == "audit":
        if store.scope.get():
            raise PermissionError("Open Global mode to review Windows.")
        extra.update({"application.execute", "process.read"})
        target = "Windows read-only security inventory"
    elif key == "brief":
        from . import security_reports

        if caller.kind not in {"CLI", "GUI"}:
            raise PermissionError(
                "Use the local desktop or standalone CLI for report export."
            )
        security_reports.validate(v)
        target = f"{v['report']} revision {v['revision']} / {v['severity']} / redacted {v['format']}"
    elif key in {"status", "verify", "publish", "report", "compare"}:
        with store.db() as c:
            if key in {"status", "verify", "publish"}:
                target = decision(c, v)
            else:
                target = " · ".join(read(c, r)["run"] for r in v.values())
    elif key == "auth":
        target = documents.clean(v["application"], 80, True)
    elif key == "history":
        if not v["page"].isdigit() or len(v["page"]) > 6:
            raise ValueError("Choose a valid page number.")
    return prefix() + target, extra


def save(report):
    if not report["saved"]:
        return
    rid = report["run"]
    encoded = permissions._canonical(report)
    if len(encoded) > 1048576 or documents.SENSITIVE.search(encoded.decode()):
        raise ValueError(
            "Report too large or possible sensitive evidence. Select a smaller, sanitized scope."
        )
    with store.db() as c:
        c.execute("BEGIN IMMEDIATE")
        store.check_scope(c)
        lifecycle._stop(lifecycle._get(c, rid))
        if scope() != (report["operator"], report["project"], report["machine"]):
            raise PermissionError("Assessment scope changed.")
        c.execute(
            "INSERT INTO security_assessments VALUES(?,?,?,?,?,?,?)",
            (
                rid,
                *scope(),
                report["time"],
                report["operation"],
                agents.seal(c, envelope(rid), report),
            ),
        )
        c.executemany(
            "INSERT INTO security_findings(id,assessment,status) VALUES(?,?,'Open')",
            [(i["id"], rid) for i in report["findings"]],
        )
        lifecycle._event(
            c, rid, "assessment", str(len(report["findings"])) + " observations"
        )


def perform(key, handler, v):
    op = "security." + key
    caller = permissions.active_caller.get()
    rid = permissions.active_run.get()
    claim = permissions.agent_claim.get()
    action, extra = policy(op, v, caller)
    owner, pid, machine = scope()
    target = action[len(prefix()) :]
    if key in FILE_OPS:
        target = v.pop("path")
        rows = selected(key, target)
        if not action.endswith(files.snapshot(rows)):
            raise PermissionError("Selection changed during review.")
        v["rows"] = rows
        if key == "forensics":
            v["forensic"] = True
    if key == "auth":
        v.pop("application")
    if key == "web":
        target = (
            checks.site(v["url"])
            + " · page "
            + hashlib.sha256(v["url"].encode()).hexdigest()[:16]
        )
    if key == "network":
        target = "Local network · " + checks.network_scope(v["reports"])
    if key in {"assess", "osv"}:
        target = v["ecosystem"] + " / " + v["package"]
    with store.db() as c:
        run = approved(c, action) if key in REVIEW or claim else lifecycle._get(c, rid)
    stamp = time.time()
    report = dict(
        run=rid,
        time=stamp,
        operation=op,
        tool_version=VERSION,
        rules=RULESET,
        operator=owner,
        project=pid,
        machine=machine,
        target=target,
        caller=caller.kind,
        agent=claim.aid if claim else None,
        task=claim.task if claim else None,
        approval=run["approval_id"],
        findings=[],
        decisions=[],
        saved=bool(store.prefs().get("history", True)),
        interpretation=None,
        changes_applied=False,
    )
    live = {}

    def find(
        rule,
        title,
        severity,
        evidence,
        advice,
        component=None,
        *,
        potential=False,
        advisories=None,
        reference=None,
    ):
        if severity not in LEVELS:
            raise ValueError("Unknown severity.")
        if len(report["findings"]) >= 128:
            report["limited"] = True
            return
        report["findings"].append(
            dict(
                id=uuid4().hex,
                assessment=rid,
                category=MODULES[key][0],
                title=title,
                description=title
                + " · "
                + (
                    "Verify applicability before acting."
                    if potential
                    else "Based on the recorded observation only."
                ),
                severity=severity,
                confidence="Moderate" if potential or key == "auth" else "High",
                classification="Potential exposure"
                if potential
                else "Informational"
                if severity == "Informational"
                else "Observed condition",
                component=component or target,
                project=pid,
                machine=machine,
                evidence=evidence,
                source=reference or rid,
                advisories=advisories or [],
                method=op,
                rule=rule,
                rule_version=RULESET,
                tool_version=VERSION,
                time=stamp,
                remediation=advice,
                status="Open",
                verification=VERIFICATION[0],
                revision=0,
            )
        )

    lifecycle.checkpoint()
    report["evidence"] = handler(find, live, **v)
    lifecycle.checkpoint()
    if not report["findings"]:
        find(
            "coverage",
            "Review completed without a rule match",
            "Informational",
            "See scope and coverage in assessment evidence.",
            "Review coverage and missing evidence. This is not a security clearance.",
        )
    report["findings"].sort(key=lambda x: LEVELS.index(x["severity"]))
    report["completed"] = time.time()
    save(report)
    return {"report": report, "live": live}


def register(key, spec):
    name, description, fields, handler = spec

    @tool(
        "security." + key,
        name,
        GROUP,
        description,
        fields,
        permission="review" if key in REVIEW else "local",
        network=key in {"web", "osv"},
    )
    def inspect(**values):
        return perform(key, handler, values)


for name, spec in MODULES.items():
    register(name, spec)


@tool(
    "security.history",
    "Assessment history",
    GROUP,
    "Scoped assessments and triage.",
    [f("page", "Page", default="0")],
)
def history(page):
    rows = []
    findings = []
    with store.db() as c:
        store.check_scope(c)
        ids = c.execute(
            "SELECT run FROM security_assessments WHERE owner=? AND project=? AND machine=? ORDER BY stamp DESC,run DESC LIMIT 21 OFFSET ?",
            (*scope(), int(page) * 20),
        ).fetchall()
        for row in ids[:20]:
            lifecycle.checkpoint()
            r = read(c, row[0])
            rows.append({k: r[k] for k in ("run", "time", "target", "operation")})
            findings.extend(
                {
                    k: i[k]
                    for k in (
                        "id",
                        "assessment",
                        "severity",
                        "title",
                        "component",
                        "category",
                        "status",
                        "verification",
                        "advisories",
                    )
                }
                for i in r["findings"]
            )
        total = c.execute(
            "SELECT count(*) FROM security_assessments WHERE owner=? AND project=? AND machine=?",
            scope(),
        ).fetchone()[0]
    return dict(
        rows=rows,
        findings=findings,
        total=total,
        verification=VERIFICATION,
        more=len(ids) > 20,
        levels=LEVELS,
        states=STATES,
        machine=socket.gethostname(),
    )


@tool(
    "security.report",
    "Inspect assessment",
    GROUP,
    "Read scoped evidence and status history.",
    [REPORT],
)
def report(report):
    with store.db() as c:
        return read(c, report)


@tool(
    "security.status",
    "Track remediation",
    GROUP,
    "Record a reviewed triage decision without applying changes.",
    [
        REPORT,
        f("finding", "Finding ID", required=True),
        f("revision", "Current revision", required=True),
        choice("status", "New status", STATES),
    ],
    permission="review",
)
def status(**v):
    return record_decision(v)


@tool(
    "security.verify",
    "Review finding evidence",
    GROUP,
    "Record the operator's assessment of existing evidence. No testing is performed.",
    [
        REPORT,
        f("finding", "Finding ID", required=True),
        f("revision", "Current revision", required=True),
        choice("verification", "Evidence decision", VERIFICATION),
    ],
    permission="review",
)
def verify(**v):
    return record_decision(v)


def record_decision(v):
    with store.db() as c:
        c.execute("BEGIN IMMEDIATE")
        run = approved(c, prefix() + decision(c, v))
        rid = permissions.active_run.get()
        current = next(
            x for x in read(c, v["report"])["findings"] if x["id"] == v["finding"]
        )
        before = current["status"]
        if "verification" in v:
            before = VERIFY_PREFIX + current["verification"]
            after = VERIFY_PREFIX + v["verification"]
        else:
            after = v["status"]
        changed = c.execute(
            "UPDATE security_findings SET status=?,revision=revision+1 WHERE id=? AND revision=?",
            (v.get("status", current["status"]), v["finding"], v["revision"]),
        )
        if changed.rowcount != 1:
            raise ValueError("Finding changed. Refresh the assessment.")
        c.execute(
            "INSERT INTO security_changes VALUES(?,?,?,?,?,?,?)",
            (
                rid,
                v["finding"],
                time.time(),
                permissions.local_identity(),
                run["approval_id"],
                before,
                after,
            ),
        )
        lifecycle._event(c, rid, "triage", before + " → " + after)
        return read(c, v["report"])


@tool(
    "security.publish",
    "Add security evidence to knowledge",
    GROUP,
    "Review a snapshot before publication.",
    [REPORT, f("collection", "Collection ID", required=True)],
    permission="review",
)
def publish(**v):
    with store.db() as c:
        c.execute("BEGIN IMMEDIATE")
        run = approved(c, prefix() + decision(c, v))
        value = read(c, v["report"])
        return lab.index_snapshot(
            c,
            run,
            v["report"],
            v["collection"],
            value,
            permissions.security_namespace(),
        )


def changes(r):
    evidence = r["evidence"]
    if "manifest" in evidence:
        return {x["file"]: x["sha256"] for x in evidence["manifest"]}
    if "dependencies" in evidence:
        return {x["file"]: x["sha256"] for x in evidence["manifests"]} | {
            f"{x['source']} / {x['parent']} / {x['name']} / {x['requirement']}": x[
                "license"
            ]
            or "unknown"
            for x in evidence["dependencies"]
        }
    if "sources" in evidence:
        return {
            str(i) + " " + row["operation"]: {
                k: v for k, v in row.items() if k not in {"time", "source"}
            }
            for i, row in enumerate(evidence["sources"])
        }
    return evidence.get("settings", evidence)


@tool(
    "security.compare",
    "System Hardening and Remediation",
    GROUP,
    "Select earlier and later assessments of the same target. No settings will be changed.",
    [
        f("before", "Before assessment ID", required=True),
        f("after", "After assessment ID", required=True),
    ],
)
def compare(before, after):
    with store.db() as c:
        a, b = read(c, before), read(c, after)
    if (
        a["operation"] != b["operation"]
        or a["target"] != b["target"]
        or a["time"] >= b["time"]
        or a["operation"] in {"security.jwt", "security.crypto"}
    ):
        raise ValueError(
            "Select distinct comparable assessments in chronological order for one target."
        )
    old, new = changes(a), changes(b)

    def rules(r):
        return {i["rule"] for i in r["findings"] if i["rule"] != "coverage"}

    return dict(
        operation=b["operation"],
        target=b["target"],
        before=before,
        after=after,
        before_coverage=a["evidence"].get("unavailable", []),
        after_coverage=b["evidence"].get("unavailable", []),
        differences=[
            dict(item=k, before=old.get(k), after=new.get(k))
            for k in sorted(old.keys() | new.keys())
            if old.get(k) != new.get(k)
        ],
        no_longer_observed=sorted(rules(a) - rules(b)),
        newly_observed=sorted(rules(b) - rules(a)),
        priorities=[
            dict(
                finding=i["id"],
                severity=i["severity"],
                status=i["status"],
                recommendation=i["remediation"],
            )
            for i in b["findings"]
        ],
        changes_applied=False,
        verification="Review source filters, timestamps and coverage before marking resolved. Absence of a rule is not proof of remediation.",
        rollback="Keep a verified prior configuration or lockfile and recovery access. Revert through the owning administrator or Git workflow if validation fails.",
    )


@tool(
    "security.brief",
    "Export reviewed security report",
    GROUP,
    "Approve a redacted snapshot of one saved assessment. PDF output uses Base64.",
    [
        REPORT,
        f("revision", "Decision count", required=True),
        choice("format", "Report format", ["JSON", "PDF"]),
        choice("severity", "Severity filter", ["All", *LEVELS]),
    ],
    permission="review",
)
def brief(**v):
    from . import security_reports

    return security_reports.download(v)

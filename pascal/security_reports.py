"""Local, operator-approved reports over existing authenticated laboratory evidence."""

import base64
import hashlib
import io
import json
import re
from datetime import datetime, timezone
from pathlib import Path

from . import documents, lifecycle, permissions, security, store

LIMIT = "Only stored observations are included. Absence of a finding does not establish security."
BOUNDARY = "No sandbox, active testing, network access or model inference during report generation."
OMITTED = "Target labels, paths, free-form evidence, operator names, request data and credentials are excluded."
ID = re.compile(r"[0-9a-f]{32}")
REF = re.compile(r"(?:CVE-\d{4}-\d{4,9}|GHSA-[a-z0-9]{4}-[a-z0-9]{4}-[a-z0-9]{4})")
IMPACT = {
    "auth": "Account and session protections may need changes. Validate the declared settings with the application owner.",
    "dependencies": "Release approval may depend on verifying the installed version and vendor guidance.",
    "assess": "The affected range may apply to a deployed release. Check the exact inventory before prioritizing work.",
    "osv": "Check whether the advisory applies to deployed components and their use.",
    "audit": "The recorded local policy may affect device protection. Confirm the effective setting.",
    "network": "Review the recorded network conditions with the service owner before changing connectivity.",
    "web": "Review browser protections and data exposure for the recorded service with its owner.",
    "files": "Check the provenance and integrity of the recorded artifact before relying on it.",
    "forensics": "Check chain of custody and integrity before relying on the recorded evidence.",
    "jwt": "Review token acceptance rules and the identity provider configuration with the application owner.",
    "crypto": "Review the recorded protection settings with the responsible maintainer.",
}


def utc(stamp):
    return datetime.fromtimestamp(stamp, timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")


def fingerprint(value):
    return hashlib.sha256(permissions._canonical(value)).hexdigest()


def validate(values):
    if (
        values.get("format") not in ("JSON", "PDF")
        or values.get("severity") not in ("All", *security.LEVELS)
        or not ID.fullmatch(values.get("report", ""))
        or not re.fullmatch(r"0|[1-9]\d{0,8}", values.get("revision", ""))
    ):
        raise ValueError("Choose an assessment, revision, severity and report format.")
    with store.db() as c:
        c.execute("BEGIN")
        r = security.read(c, values["report"])
        if str(len(r["decisions"])) != values["revision"]:
            raise ValueError("Report changed. Reopen it before requesting export.")
        return r


def safe_label(value):
    # Only operator-independent rule titles and remediation text from the signed
    # laboratory snapshot reach this function. Never pass a component or path.
    if (
        not isinstance(value, str)
        or len(value) > 500
        or documents.SENSITIVE.search(value)
        or re.search(
            r"(?i)(?:bearer\s|cookie:|token\s*[:=]|password\s*[:=]|sk-[\w-]{16,}|[A-Za-z0-9_]{36,})",
            value,
        )
    ):
        return "See the original local assessment."
    return " ".join(value.split())


def snapshot(r, severity):
    op = r["operation"].removeprefix("security.")
    if op not in security.MODULES or not ID.fullmatch(r["run"]):
        raise ValueError("Unsupported stored assessment.")
    items = []
    for i in r["findings"]:
        if (
            i["severity"] not in security.LEVELS
            or i["status"] not in security.STATES
            or i["verification"] not in security.VERIFICATION
            or not ID.fullmatch(i["id"])
        ):
            raise ValueError("Invalid stored finding.")
        if severity != "All" and i["severity"] != severity:
            continue
        refs = sorted(
            set(v for v in i["advisories"] if isinstance(v, str) and REF.fullmatch(v))
        )
        items.append(
            dict(
                id=i["id"],
                title=safe_label(i["title"]),
                severity=i["severity"],
                confidence=i["confidence"]
                if i["confidence"] in ("Moderate", "High")
                else "Unrated",
                verification=i["verification"],
                remediation_status=i["status"],
                revision=i["revision"],
                classification=i["classification"]
                if i["classification"]
                in ("Potential exposure", "Observed condition", "Informational")
                else "Observation",
                evidence_sha256=fingerprint(i["evidence"]),
                component_id=fingerprint([r["project"], i["component"]])[:16],
                potential_impact=IMPACT.get(op, "Review with the system owner.")
                if i["severity"] != "Informational"
                else "No impact inferred.",
                recommendation=safe_label(i["remediation"]),
                advisories=refs,
            )
        )
    count = {k: sum(row["severity"] == k for row in items) for k in security.LEVELS}
    selected = {row["id"] for row in items}
    allowed = set(security.STATES) | {
        security.VERIFY_PREFIX + k for k in security.VERIFICATION
    }
    decisions = [
        dict(
            finding=row["finding"],
            time=utc(row["stamp"]),
            decision=row["status"],
            execution=row["run"],
        )
        for row in r["decisions"]
        if row["finding"] in selected
        and row["status"] in allowed
        and ID.fullmatch(row["run"])
    ]
    return dict(
        schema="pascal.review/1",
        assessment_id=r["run"],
        source_method=r["operation"],
        category=security.MODULES[op][0],
        target_id=fingerprint([r["project"], r["target"]])[:16],
        scope="Project " + fingerprint(r["project"])[:12] if r["project"] else "Global",
        acquired=utc(r["time"]),
        completed=utc(r["completed"]),
        generated=utc(datetime.now(timezone.utc).timestamp()),
        rule_version=r["rules"],
        tool_version=r["tool_version"],
        revision=len(r["decisions"]),
        scope_limit=severity,
        observations=len(r["findings"]),
        included=len(items),
        severity_counts=count,
        findings=items,
        decisions=decisions,
        limitations=[
            LIMIT,
            BOUNDARY,
            OMITTED,
            "Verification and remediation decisions are manual operator judgments.",
            "Match the assessment and finding IDs in Security Laboratory to inspect the original evidence.",
        ]
        + (
            ["Source results were capped. Review the original collection limits."]
            if r.get("limited")
            else []
        )
        + (
            ["Some source checks were unavailable. Review the original coverage."]
            if r.get("evidence", {}).get("unavailable")
            else []
        ),
    )


def pdf(data):
    from reportlab.lib.colors import HexColor
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.utils import simpleSplit
    from reportlab.pdfgen.canvas import Canvas

    buf = io.BytesIO()
    w, h = A4
    doc = Canvas(buf, pagesize=A4, pageCompression=1)
    doc.setTitle("PASCAL security review")
    doc.setAuthor("PASCAL Workstation")
    navy = "#19375B"
    blue = "#205D93"
    muted = "#425976"
    y = 0

    def text(x, yy, value, size=10, color=navy, bold=False):
        doc.setFillColor(HexColor(color))
        doc.setFont("Helvetica-Bold" if bold else "Helvetica", size)
        doc.drawString(x, yy, value)

    def start():
        nonlocal y
        if y:
            doc.showPage()
        doc.setFillColor(HexColor(navy))
        doc.rect(0, h - 58, w, 58, stroke=0, fill=1)
        text(42, h - 35, "PASCAL    /    SECURITY REVIEW", 12, "#FFFFFF", True)
        text(w - 183, h - 35, "REDACTED   /   INTERNAL", 9, "#D7E9FF", True)
        doc.setStrokeColor(HexColor("#C2CFDC"))
        doc.line(42, 46, w - 42, 46)
        text(42, 30, data["assessment_id"] + "   /   " + data["generated"], 8, muted)
        text(w - 90, 30, "Page " + str(doc.getPageNumber()), 8, muted)
        y = h - 88

    def line(value, size=10, color=navy, bold=False, space=5):
        nonlocal y
        value = value.encode("cp1252", "replace").decode("cp1252")
        for row in simpleSplit(
            value, "Helvetica-Bold" if bold else "Helvetica", size, w - 84
        ):
            if y < 68:
                start()
            text(42, y, row, size, color, bold)
            y -= size + 4
        y -= space

    start()
    line("Security assessment review", 22, navy, True, 10)
    line(data["category"], 14, blue, True)
    line(
        f"{data['scope']}    /    Target {data['target_id']}    /    Revision {data['revision']}",
        10,
        muted,
    )
    line(
        f"Acquired {data['acquired']}     Completed {data['completed']}",
        9,
        muted,
        space=14,
    )
    line("Executive summary", 14, navy, True)
    line(
        f"Observations included    {data['included']} of {data['observations']}      /      Severity filter    {data['scope_limit']}",
        space=14,
    )
    for pos, (level, count) in enumerate(data["severity_counts"].items()):
        x = 42 + pos * 103
        doc.setFillColor(HexColor("#EFF4FA"))
        doc.rect(x, y - 39, 98, 46, stroke=0, fill=1)
        text(x + 10, y - 8, level, 9, muted, True)
        text(x + 10, y - 29, str(count), 15, navy, True)
    y -= 68
    if data["findings"]:
        pending = sum(
            i["verification"] == "Needs Manual Review" for i in data["findings"]
        )
        highest = next(
            level for level, count in data["severity_counts"].items() if count
        )
        line(
            f"Highest recorded severity    {highest}      /      Awaiting manual review    {pending}",
            10,
            blue,
            True,
            12,
        )
    else:
        line(
            "No observations match the selected filter. Check the unfiltered assessment.",
            10,
            blue,
            True,
            12,
        )
    if data["source_method"] == "security.auth":
        line(
            "The operator supplied these settings. No application or test account was accessed.",
            space=12,
        )
    line("Method and evidence", 14, navy, True)
    line(
        f"Stored {data['source_method']} result   /   PASCAL {data['tool_version']}   /   Rules {data['rule_version']}"
    )
    line(
        "Evidence hashes refer to the original finding evidence in canonical JSON. Target and component fingerprints support local comparison. Treat these identifiers as sensitive."
    )
    line("Scope and limitations", 14, navy, True)
    for limitation in data["limitations"]:
        line(limitation, 10, muted)
    line("Decision record", 14, navy, True)
    line(
        f"Recorded decisions in this selection    {len(data['decisions'])}",
        10,
        blue,
        True,
    )
    for entry in data["decisions"][-3:]:
        line(
            f"{entry['time']}   /   {entry['finding'][:12]}   /   {entry['decision']}",
            9,
            muted,
        )
    line(
        "The JSON report includes the complete decision timeline for this selection.",
        9,
        muted,
    )
    if data["findings"]:
        start()
        line("Findings and recommended action", 18, navy, True, 14)
    for n, item in enumerate(data["findings"], 1):
        lifecycle.checkpoint()
        if y < 310:
            start()
        line(
            f"{n:02d}    {item['severity'].upper()}    /    {item['classification']}",
            10,
            blue,
            True,
        )
        line(item["title"], 13, navy, True)
        line(
            f"Confidence {item['confidence']}    /    {item['verification']}    /    {item['remediation_status']}",
            10,
            muted,
        )
        line(f"Finding {item['id']}    /    Component {item['component_id']}", 9, muted)
        line("Evidence SHA-256    " + item["evidence_sha256"], 8, muted)
        line("Potential impact", 10, blue, True, 1)
        line(item["potential_impact"])
        line("Recommendation", 10, blue, True, 1)
        line(item["recommendation"])
        if item["advisories"]:
            line("Recorded references    " + ", ".join(item["advisories"]), 9, muted)
        y -= 10
    doc.save()
    return buf.getvalue()


def render(values):
    record = validate(values)
    body = snapshot(record, values["severity"])
    blob = (
        pdf(body)
        if values["format"] == "PDF"
        else json.dumps(body, indent=2, ensure_ascii=False).encode()
    )
    if len(blob) > 2_000_000:
        raise ValueError("Report too large. Narrow the severity filter.")
    return blob


def download(values):
    raw = render(values)
    return {"format": values["format"], "base64": base64.b64encode(raw).decode("ascii")}


def save_new(destination, **values):
    path = Path(destination)
    raw = render(values)
    lifecycle.checkpoint()
    if path.suffix.lower() != "." + values["format"].lower():
        raise ValueError("Report extension changed.")
    with path.open("xb") as f:
        f.write(raw)
    return dict(saved=True, bytes=len(raw))

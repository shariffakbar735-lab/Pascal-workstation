"""Open a previous application record and verify approved reports in the actual portable CLI."""

import argparse
import base64
import io
import json
import os
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

from pypdf import PdfReader

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
DIST = Path(os.environ.get("PASCAL_DIST_DIR", ROOT / "dist"))


def verify(tmp, out):
    os.environ.update(
        PASCAL_DATA_DIR=str(tmp / "fixture"), HOME=str(tmp), USERPROFILE=str(tmp)
    )
    from pascal import permissions, store

    exe = ROOT / "dist/Phase-13/PASCAL/pascal.exe"

    def run(*args, code=0):
        r = subprocess.run(
            [exe, *args], cwd=tmp, timeout=90, text=True, capture_output=True
        )
        assert r.returncode == code, (args[0], r.returncode, r.stderr[:180])
        return json.loads(r.stderr if code else r.stdout)

    def approved(*args):
        aid = run(*args, code=3)["approval_id"]
        reviewer = permissions.Reviewer("CLI")
        view = reviewer.inspect(aid)
        assert view["tool_id"] == args[0]
        reviewer.decide(aid, "approved", view["review_token"])
        return run(*args, "--approval-id", aid)

    previous = run(
        "security.auth",
        "--application",
        "Private-test-label",
        "--storage",
        "Plaintext",
        "--mfa",
        "Absent",
        "--session",
        "Unprotected",
        "--rotation",
        "No",
    )["report"]
    rid = previous["run"]
    first = previous["findings"][0]["id"]
    with store.db() as c:
        initial = c.execute(
            "SELECT sealed FROM security_assessments WHERE run=?", (rid,)
        ).fetchone()[0]
    with zipfile.ZipFile(DIST / "PASCAL-Windows-x64.zip") as archive:
        archive.extractall(tmp)
    exe = tmp / "PASCAL/pascal.exe"
    record = run("security.report", "--report", rid)
    assert all(i["verification"] == "Needs Manual Review" for i in record["findings"])
    assert record["target"] == previous["target"]
    review = approved(
        "security.verify",
        "--report",
        rid,
        "--finding",
        first,
        "--revision",
        "0",
        "--verification",
        "Probable",
    )
    assert review["findings"][0]["revision"] == 1
    for fmt in ("JSON", "PDF"):
        result = approved(
            "security.brief",
            "--report",
            rid,
            "--revision",
            "1",
            "--format",
            fmt,
            "--severity",
            "All",
        )
        data = base64.b64decode(result["base64"], validate=True)
        if fmt == "PDF":
            pdf = PdfReader(io.BytesIO(data))
            text = "\n".join(p.extract_text() for p in pdf.pages)
            assert (
                "Executive summary" in text
                and "Probable" in text
                and "No sandbox" in text
            )
            assert all(i["id"] in text for i in previous["findings"])
            print(
                "PASS extracted PDF, pages",
                len(pdf.pages),
                "observations",
                len(previous["findings"]),
            )
        else:
            text = data.decode("utf8")
            rows = json.loads(text)
            assert (
                rows["assessment_id"] == rid
                and rows["revision"] == 1
                and len(rows["decisions"]) == 1
            )
            print("PASS extracted JSON and reviewed decision timeline")
        assert previous["target"] not in text
        if out:
            out.mkdir(parents=True, exist_ok=True)
            (out / ("review." + fmt.lower())).write_bytes(data)
    with store.db() as c:
        assert (
            initial
            == c.execute(
                "SELECT sealed FROM security_assessments WHERE run=?", (rid,)
            ).fetchone()[0]
        )
        assert c.execute("PRAGMA user_version").fetchone()[0] == 12
        assert c.execute("SELECT version FROM extension_schema").fetchone()[0] == 1
        assert c.execute("PRAGMA integrity_check").fetchone()[0] == "ok"
        assert not c.execute("PRAGMA foreign_key_check").fetchall()
    print(
        "PASS Phase 13 evidence bytes unchanged, verification persisted, schema 12, extension schema 1, integrity and foreign keys."
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path)
    with tempfile.TemporaryDirectory() as temp:
        verify(Path(temp), parser.parse_args().out)

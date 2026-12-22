"""Qualify the public SDK, declarative examples and the packaged execution bridge."""

import hashlib
import json
import os
import secrets
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from test_extensions import Extensions

import pascal_sdk as sdk
from pascal import engine, extensions
from pascal_sdk.__main__ import main
from pascal_sdk.starters import starters

DIST = Path(os.environ.get("PASCAL_DIST_DIR", ROOT / "dist"))


def check(case):
    packages = starters()
    for template, tid, text, expected in (
        ("Workspace panel", "lines", "one\ntwo", "2"),
        (
            "Security tool",
            "fingerprint",
            "abc",
            "sha256:" + hashlib.sha256(b"abc").hexdigest(),
        ),
    ):
        m = packages[template]
        case.install(m)
        assert engine.execute(sdk.package_id(m, tid), {"text": text}) == expected
    assert any(
        p["name"] == "Line count"
        for p in extensions.catalog(extensions.read())["panels"]
    )
    m = packages["Network diagnostic"]
    case.install(m)
    subnet = case.approved(sdk.package_id(m, "calculate"), {"address": "192.0.2.99/24"})
    assert "192.0.2.0" in json.dumps(subnet)
    print("PASS installed document statistics, digest and subnet examples.")

    folder = case.root / "author"
    folder.mkdir()
    shutil.copytree(DIST / "PASCAL/pascal_sdk", folder / "pascal_sdk")

    def command(*args):
        result = subprocess.run(
            [sys.executable, "-m", *args],
            cwd=folder,
            text=True,
            capture_output=True,
            timeout=90,
        )
        assert result.returncode == 0, result.stderr[-380:]
        return result.stdout.strip()

    command("pascal_sdk.author_example")
    path = folder / "release-helper.pascal.json"
    m = sdk.loads(path.read_bytes())
    case.install(m)
    assert (
        command(
            "pascal_sdk",
            "run",
            path,
            DIST.resolve() / "PASCAL/pascal.exe",
            "branch",
            "Patch One",
        )
        == "release/patch-one"
    )
    key = folder / "test.key"
    signed = folder / "signed.pascal.json"
    with patch("getpass.getpass", return_value=secrets.token_urlsafe(30)):
        for args in (("keygen", key), ("sign", path, key, signed)):
            with patch.object(sys, "argv", ["pascal_sdk", *map(str, args)]):
                main()
    assert b"ENCRYPTED PRIVATE KEY" in key.read_bytes()
    fingerprint = sdk.verify(sdk.loads(signed.read_bytes()))
    assert len(fingerprint) == 64
    assert fingerprint in command("pascal_sdk", "check", signed)
    print(
        "PASS packaged SDK author API, approved installation, SDK to packaged CLI, encrypted Ed25519 key generation, signing and verification. Test password supplied in memory."
    )

    if "--live" in sys.argv:
        m = packages["API integration"]
        case.install(m)
        row = case.approved(sdk.package_id(m, "status"), {})
        assert "indicator" in row["status"]
        print("PASS reviewed public HTTPS GitHub status example. No credentials.")


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as temp:
        os.environ["PASCAL_DATA_DIR"] = temp
        case = Extensions()
        try:
            case.setUp()
            check(case)
        finally:
            case.doCleanups()

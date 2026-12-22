"""Package the verified portable payload without modifying it."""

import hashlib
import json
import os
import subprocess
import tempfile
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
TARGET = ROOT / "dist/Phase-15-16"
ARCHIVE = TARGET / "PASCAL-Windows-x64.zip"
SETUP = "PASCAL-Setup-Windows-x64.exe"
VERSION = "1.0.0"
EXPECTED = "222e1e1c6998a1bdcc9355390383299e04437c4bccee125d8ea10fa0cd47a752"
COMPILER = os.getenv("ISCC", str(ROOT / "build/installer-tools/inno/ISCC.exe"))


def digest(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def build(destination=TARGET, version=VERSION):
    if digest(ARCHIVE) != EXPECTED:
        raise ValueError("Portable release changed. Verify before updating the pin.")
    with tempfile.TemporaryDirectory() as temp:
        with zipfile.ZipFile(ARCHIVE) as bundle:
            bundle.extractall(temp)
        payload = Path(temp) / "PASCAL"
        if not (payload / "PASCAL Workstation.exe").is_file():
            raise ValueError("Missing desktop executable")
        subprocess.run(
            [
                COMPILER,
                "/Qp",
                f"/DRelease={version}",
                f"/DPayload={payload}",
                f"/DDestination={destination}",
                HERE / "workstation.iss",
            ],
            check=True,
        )
    exe = destination / SETUP
    print(
        json.dumps(
            {"file": exe.name, "bytes": exe.stat().st_size, "sha256": digest(exe)}
        )
    )
    return exe


if __name__ == "__main__":
    build()

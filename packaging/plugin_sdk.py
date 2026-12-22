"""Build the standalone developer kit, including only approved example sources."""

import hashlib
import os
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from pascal_sdk import loads, registry
from pascal_sdk.starters import starters


def main():
    dist = Path(os.environ.get("PASCAL_DIST_DIR", ROOT / "dist"))
    dist.mkdir(parents=True, exist_ok=True)
    target = dist / "PASCAL-Plugin-SDK.zip"
    files = {"LICENSE": ROOT / "LICENSE", "PLUGIN-SDK.md": ROOT / "docs/PLUGIN-SDK.md"}
    for name in (
        "__init__.py",
        "__main__.py",
        "starters.py",
        "author_example.py",
        "pyproject.toml",
    ):
        files["pascal_sdk/" + name] = ROOT / "pascal_sdk" / name
    packages = list(starters().values())
    examples = {p["id"] + ".pascal.json": p for p in packages}
    examples["index.json"] = registry(*packages)
    for name, expected in examples.items():
        path = ROOT / "pascal_sdk/examples" / name
        if loads(path.read_bytes()) != expected:
            raise ValueError(f"Out-of-date SDK example: {name}")
        files["pascal_sdk/examples/" + name] = path
    prefix = "PASCAL-Plugin-SDK/"
    with zipfile.ZipFile(target, "w", compression=zipfile.ZIP_DEFLATED) as out:
        for name, path in sorted(files.items()):
            out.write(path, prefix + name)
    with zipfile.ZipFile(target) as archive:
        assert archive.testzip() is None
        assert sorted(archive.namelist()) == sorted(prefix + name for name in files)
        for name, path in files.items():
            assert archive.read(prefix + name) == path.read_bytes()
    print(
        "SDK archive CRC and source comparison passed",
        len(files),
        "files",
        len(packages),
        "examples",
    )
    print(
        target.name,
        target.stat().st_size,
        hashlib.sha256(target.read_bytes()).hexdigest().upper(),
    )


if __name__ == "__main__":
    main()

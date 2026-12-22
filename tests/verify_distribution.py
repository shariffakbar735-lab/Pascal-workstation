"""Check the portable Windows distribution against its ZIP, UI and Python sources."""

import hashlib
import os
import sys
import zipfile
from pathlib import Path

from PyInstaller.archive.readers import CArchiveReader

ROOT = Path(__file__).resolve().parents[1]
DIST = Path(os.environ.get("PASCAL_DIST_DIR", ROOT / "dist"))
BUNDLE = DIST / "PASCAL"
ARCHIVE = DIST / "PASCAL-Windows-x64.zip"


def verify(previous=False):
    paths = {
        f.relative_to(DIST).as_posix(): f for f in BUNDLE.rglob("*") if f.is_file()
    }
    with zipfile.ZipFile(ARCHIVE) as z:
        assert z.testzip() is None
        assert sorted(paths) == sorted(z.namelist())
        for name, path in paths.items():
            assert z.read(name) == path.read_bytes(), name
        print("ZIP CRC, file list and bytes match", len(paths), "files")
    ui = ROOT / "pascal/ui"
    assets = BUNDLE / "_internal/pascal/ui"
    if previous:
        for name in ("icons.js", "mark.svg", "workstation.svg", "workstation.css"):
            assert (assets / name).read_bytes() == (ui / name).read_bytes(), name

        def center(folder):
            js = (folder / "app.js").read_text(encoding="utf-8")
            return js[js.index("function home(p)") : js.index("function activityPage(")]

        assert center(assets) == center(ui)
        print(
            "Command Center render, stylesheet, icons and both SVGs match prior build"
        )
        return
    for f in ("python_debug.py", "node_debug.cjs"):
        assert (ROOT / "pascal/adapters" / f).read_bytes() == (
            assets.parent / "adapters" / f
        ).read_bytes()
    print("Both debugger adapters match source")
    sdk = BUNDLE / "pascal_sdk"
    for path in sdk.rglob("*"):
        if path.is_file():
            assert (
                path.read_bytes()
                == (ROOT / "pascal_sdk" / path.relative_to(sdk)).read_bytes()
            )
    sys.path.insert(0, str(ROOT))
    from pascal_sdk import loads, registry
    from pascal_sdk.starters import starters

    examples = starters()
    assert loads((sdk / "examples/index.json").read_bytes()) == registry(
        *examples.values()
    )
    for m in examples.values():
        assert loads((sdk / "examples" / (m["id"] + ".pascal.json")).read_bytes()) == m
    print("SDK and official example packages match", len(examples))
    files = [f for f in ui.rglob("*") if f.is_file()]
    for path in files:
        assert path.read_bytes() == (assets / path.relative_to(ui)).read_bytes(), path
    print("UI source assets match", len(files))
    for name in ("PASCAL Workstation.exe", "pascal.exe"):
        app = CArchiveReader(str(BUNDLE / name))
        pyz = app.open_embedded_archive(next(k for k in app.toc if k.endswith(".pyz")))
        checked = 0
        for path in (ROOT / "pascal").glob("*.py"):
            if path.stem == "__main__":
                continue
            module = "pascal" if path.stem == "__init__" else "pascal." + path.stem
            code = pyz.extract(module)
            assert code == compile(
                path.read_bytes(), code.co_filename, "exec", dont_inherit=True
            ), module
            checked += 1
        for module, filename in [
            ("pascal_sdk", "__init__.py"),
            ("pascal_sdk.starters", "starters.py"),
        ]:
            code = pyz.extract(module)
            assert code == compile(
                (sdk / filename).read_bytes(),
                code.co_filename,
                "exec",
                dont_inherit=True,
            )
            checked += 1
        print(name, "compiled module matches", checked)
    for path in (BUNDLE / "PASCAL Workstation.exe", BUNDLE / "pascal.exe", ARCHIVE):
        print(
            path.name,
            path.stat().st_size,
            hashlib.sha256(path.read_bytes()).hexdigest().upper(),
        )


if __name__ == "__main__":
    verify("--previous" in sys.argv)

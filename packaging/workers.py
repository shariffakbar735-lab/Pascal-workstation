"""Build and verify the separate source and native headless worker archives."""

import hashlib
import shutil
import tarfile
import tempfile
import zipfile
from pathlib import Path

from portable import BUNDLE, license_files

ROOT = Path(__file__).resolve().parents[1]
DIST = BUNDLE.parent
WINDOWS = DIST / "PASCAL-Worker"
DOC = ROOT / "docs/WORKER-SETUP.md"
EXCLUDE = {
    "desktop.py",
    "ai_lab.py",
    "operations.py",
    "presentation.py",
    "extensions.py",
    "market.py",
    "studio.py",
    "durable.py",
    "cli.py",
    "native.py",
    "__main__.py",
    "lab.py",
    "netobserve.py",
    "netprobe.py",
    "infrastructure.py",
    *(f.name for f in (ROOT / "pascal").glob("infra_*.py")),
    "development.py",
    "dev_files.py",
    "dev_process.py",
    "dev_debug.py",
    "dev_services.py",
    "dev_state.py",
    "security.py",
    "security_reports.py",
    "security_checks.py",
    "security_files.py",
    "security_dependencies.py",
    "security_crypto.py",
    "packets.py",
}


def sources():
    return [f for f in (ROOT / "pascal").glob("*.py") if f.name not in EXCLUDE]


def linux():
    target = DIST / "PASCAL-Worker-Linux-source.tar.gz"
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp) / "PASCAL-Worker"
        (folder / "pascal").mkdir(parents=True)
        for src in sources():
            shutil.copy2(src, folder / "pascal" / src.name)
        shutil.copy2(DOC, folder)
        shutil.copy2(ROOT / "LICENSE", folder)
        unit = ROOT / "packaging/pascal-worker.service"
        (folder / unit.name).write_bytes(unit.read_bytes().replace(b"\r\n", b"\n"))
        deps = [
            r
            for r in (ROOT / "requirements.txt").read_text().splitlines()
            if not r.startswith(
                (
                    "reportlab",
                    "pywebview",
                    "pywinpty",
                    "ptyprocess",
                    "pg8000",
                    "PyMySQL",
                    "PyYAML",
                    "paramiko",
                    "boto3",
                )
            )
        ]
        (folder / "requirements.txt").write_text(
            "\n".join(deps) + "\n", encoding="utf8"
        )
        with tarfile.open(target, "w:gz") as archive:
            archive.add(folder, arcname=folder.name)
        files = {
            p.relative_to(tmp).as_posix(): p for p in folder.rglob("*") if p.is_file()
        }
        with tarfile.open(target, "r:gz") as archive:
            assert sorted(files) == sorted(x.name for x in archive if x.isfile())
            for name, path in files.items():
                assert archive.extractfile(name).read() == path.read_bytes()
    print("Linux source archive contents verified", len(files), "files")
    return target


def windows():
    from PyInstaller.archive.readers import CArchiveReader

    exe = WINDOWS / "pascal-worker.exe"
    a = CArchiveReader(str(exe))
    pyz = a.open_embedded_archive(next(k for k in a.toc if k.endswith(".pyz")))
    assert "pascal.desktop" not in pyz.toc and "webview" not in pyz.toc
    assert not {
        "pascal.presentation",
        "pascal.extensions",
        "pascal.market",
        "pascal_sdk",
        "pascal.lab",
        "pascal.netprobe",
        "pascal.netobserve",
        "pascal.infrastructure",
        "boto3",
        "paramiko",
        "pascal.development",
        "pascal.dev_files",
        "pascal.dev_process",
        "pascal.dev_debug",
        "pascal.dev_services",
        "pascal.dev_state",
        "pascal.security",
        "pascal.security_reports",
        "pascal.security_checks",
        "pascal.security_files",
        "pascal.security_dependencies",
        "pascal.security_crypto",
        "pascal.packets",
    }.intersection(pyz.toc)
    checked = 0
    for src in sources():
        module = "pascal" if src.stem == "__init__" else "pascal." + src.stem
        if module not in pyz.toc:
            assert src.stem in {
                "engineering",
                "jobs",
                "agent_runtime",
                "embeddings",
                "memory",
                "retrieval",
            }
            continue
        code = pyz.extract(module)
        assert code == compile(
            src.read_bytes(), code.co_filename, "exec", dont_inherit=True
        ), module
        checked += 1
    shutil.copy2(DOC, WINDOWS)
    license_files(WINDOWS, worker=True)
    archive = DIST / "PASCAL-Worker-Windows-x64.zip"
    files = {
        f.relative_to(DIST).as_posix(): f for f in WINDOWS.rglob("*") if f.is_file()
    }
    with zipfile.ZipFile(
        archive, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6
    ) as z:
        for name, path in files.items():
            z.write(path, name)
    with zipfile.ZipFile(archive) as z:
        assert z.testzip() is None and sorted(files) == sorted(z.namelist())
        for name, path in files.items():
            assert z.read(name) == path.read_bytes()
    print(
        "Windows worker sources verified",
        checked,
        "modules and",
        len(files),
        "archive members",
    )
    return archive


if __name__ == "__main__":
    for path in [linux(), windows(), WINDOWS / "pascal-worker.exe"]:
        print(
            path.name,
            path.stat().st_size,
            hashlib.sha256(path.read_bytes()).hexdigest().upper(),
        )

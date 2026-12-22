"""Assemble and integrity-check the Windows portable distribution."""

import os
import shutil
import sys
import zipfile
from importlib.metadata import distribution
from pathlib import Path

from packaging.requirements import Requirement
from packaging.utils import canonicalize_name

ROOT = Path(__file__).resolve().parents[1]
BUNDLE = Path(os.environ.get("PASCAL_DIST_DIR", ROOT / "dist")) / "PASCAL"


def license_files(bundle=BUNDLE, *, worker=False):
    folder = bundle / "Licenses"
    folder.mkdir(exist_ok=True)
    shutil.copy2(ROOT / "LICENSE", folder / "PASCAL.txt")
    if not worker:
        shutil.copy2(ROOT / "pascal/ui/vendor/EDITOR-LICENSES", folder / "editor.txt")
        shutil.copy2(ROOT / "pascal/ui/vendor/XTERM-LICENSE", folder / "xterm.txt")
    shutil.copy2(Path(sys.base_prefix) / "LICENSE.txt", folder / "Python.txt")
    requirements = (ROOT / "requirements.txt").read_text(encoding="utf-8").splitlines()
    if worker:
        requirements = [
            r
            for r in requirements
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
    pending = [Requirement(r) for r in requirements if r.strip()]
    seen = set()
    while pending:
        req = pending.pop()
        if req.marker and not req.marker.evaluate():
            continue
        name = canonicalize_name(req.name)
        if name in seen:
            continue
        seen.add(name)
        dist = distribution(name)
        pending.extend(Requirement(r) for r in dist.requires or [])
        for record in dist.files or []:
            if record.name.lower().startswith(("license", "copying", "notice")):
                dest = folder / name
                dest.mkdir(exist_ok=True)
                shutil.copy2(dist.locate_file(record), dest / record.name)


def main():
    if not all(
        (BUNDLE / file).is_file() for file in ["pascal.exe", "PASCAL Workstation.exe"]
    ):
        raise SystemExit("Build PASCAL.spec on Windows first.")
    license_files()
    shutil.copy2(ROOT / "docs/AUTOMATION-STUDIO.md", BUNDLE)
    shutil.copy2(ROOT / "docs/PLUGIN-SDK.md", BUNDLE)
    shutil.copy2(ROOT / "docs/WORKSTATION-INTERFACES.md", BUNDLE)
    shutil.copy2(ROOT / "docs/SECURITY-REVIEW.md", BUNDLE)
    shutil.copy2(ROOT / "docs/OPERATIONS-AND-AI.md", BUNDLE)
    shutil.copytree(
        ROOT / "examples/ai_project",
        BUNDLE / "examples/ai_project",
        dirs_exist_ok=True,
        ignore=shutil.ignore_patterns("__pycache__", "*.pyc"),
    )
    sdk = ROOT / "pascal_sdk"
    for name in (
        "__init__.py",
        "__main__.py",
        "starters.py",
        "pyproject.toml",
        "author_example.py",
    ):
        (BUNDLE / "pascal_sdk").mkdir(exist_ok=True)
        shutil.copy2(sdk / name, BUNDLE / "pascal_sdk" / name)
    shutil.copytree(
        sdk / "examples", BUNDLE / "pascal_sdk" / "examples", dirs_exist_ok=True
    )
    shutil.copy2(ROOT / "docs/WORKER-SETUP.md", BUNDLE)
    shutil.copy2(ROOT / "docs/NETWORK-LABORATORY.md", BUNDLE)
    shutil.copy2(ROOT / "docs/INFRASTRUCTURE-WORKSPACE.md", BUNDLE)
    shutil.copy2(ROOT / "docs/DEVELOPMENT-WORKBENCH.md", BUNDLE)
    shutil.copy2(ROOT / "docs/SECURITY-LABORATORY.md", BUNDLE)
    (BUNDLE / "Read me.txt").write_text(
        "PASCAL Workstation for Windows x64 / Phase 15-16 / Operations and AI Engineering\n\n"
        "See OPERATIONS-AND-AI.md for backups, project experiments and limitations.\n"
        "See SECURITY-REVIEW.md for scoped evidence review and PDF/JSON export. No Apex or sandbox runtime.\n"
        "Read WORKSTATION-INTERFACES.md for Settings > Appearance, experience modes and shortcuts.\n"
        "Read PLUGIN-SDK.md for Plugin Manager, local packages and permission limits. Back up all data first.\n"
        "Extract the entire PASCAL folder. Open PASCAL Workstation.exe to launch the desktop.\n"
        "The desktop requires Microsoft Edge WebView2 Runtime.\n"
        "In PowerShell, run .\\pascal.exe --help to use the independent command-line interface.\n"
        "Use Ctrl K to find a tool. Open Settings > Storage to locate your local data.\n"
        "Keep the _internal directory beside both executables.\n"
        "Close previous versions and back up your entire data folder before upgrading.\n"
        "Read AUTOMATION-STUDIO.md before upgrading to schema 12. Open Home > Getting started for the offline tour.\n"
        "Open Systems > Infrastructure Workspace. See INFRASTRUCTURE-WORKSPACE.md for limits and approvals.\n"
        "Open Development > Development Workbench. See DEVELOPMENT-WORKBENCH.md for supported tools.\n"
        "Open Cybersecurity > Security Laboratory. See SECURITY-LABORATORY.md for usage and coverage.\n"
        "Open Systems > Network Laboratory. See NETWORK-LABORATORY.md for setup, limits and permissions.\n"
        "See WORKER-SETUP.md for optional worker enrollment and deployment.\n",
        encoding="utf-8",
    )
    archive = BUNDLE.parent / "PASCAL-Windows-x64.zip"
    with zipfile.ZipFile(
        archive, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6
    ) as out:
        for path in sorted(BUNDLE.rglob("*")):
            if path.is_file():
                out.write(path, path.relative_to(BUNDLE.parent))
    with zipfile.ZipFile(archive) as out:
        bad = out.testzip()
        if bad:
            raise RuntimeError("Archive verification failed for " + bad)
        print(
            f"{archive.name}: {len(out.namelist())} files, {archive.stat().st_size / 1048576:.1f} MiB, CRC verification passed."
        )


if __name__ == "__main__":
    main()

"""Exercise a real clean per-user installation. Refuse existing installs and shortcuts."""

import hashlib
import json
import os
import socket
import subprocess
import sys
import tempfile
import time
import winreg
import zipfile
from pathlib import Path
from urllib.request import urlopen

import psutil
from playwright.sync_api import sync_playwright

from build import ARCHIVE, EXPECTED, ROOT, SETUP, TARGET, VERSION, build, digest

sys.path.insert(0, str(ROOT / "tests"))
sys.path.insert(0, str(ROOT))
from windows_package_smoke import close_window

KEY = r"Software\Microsoft\Windows\CurrentVersion\Uninstall\PascalWorkstation.Windows.x64_is1"
DIR = Path(os.environ["LOCALAPPDATA"]) / "Programs/PASCAL Workstation"
APP = DIR / "PASCAL Workstation.exe"
SILENT = ["/VERYSILENT", "/NORESTART", "/SUPPRESSMSGBOXES", "/SP-"]


def powershell(code):
    return subprocess.check_output(
        [
            "powershell.exe",
            "-NoProfile",
            "-NonInteractive",
            "-Command",
            "[Console]::OutputEncoding=[Text.Encoding]::UTF8; $ErrorActionPreference='Stop';"
            + code,
        ],
        encoding="utf-8-sig",
    ).strip()


def link(kind):
    return (
        Path(powershell(f"[Environment]::GetFolderPath('{kind}')"))
        / "PASCAL Workstation.lnk"
    )


START, DESKTOP = link("Programs"), link("DesktopDirectory")


def registration():
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, KEY) as k:
            return {
                name: winreg.QueryValueEx(k, name)[0]
                for name in ("InstallLocation", "DisplayVersion", "UninstallString")
            }
    except FileNotFoundError:
        return None


def setup(file, *extra, success=True):
    r = subprocess.run([file, *SILENT, *extra], timeout=180, check=False)
    assert (r.returncode == 0) == success, r.returncode


def verify(version, desktop):
    r = registration()
    assert Path(r["InstallLocation"]) == DIR and r["DisplayVersion"] == version, r
    assert DESKTOP.exists() == desktop
    for path in [START] + ([DESKTOP] if desktop else []):
        assert path.is_file()
        target, wd = powershell(
            "$s=(New-Object -ComObject WScript.Shell).CreateShortcut('"
            + str(path).replace("'", "''")
            + "');$s.TargetPath;$s.WorkingDirectory"
        ).splitlines()
        assert Path(target) == APP and Path(wd) == DIR, (target, wd)
    with zipfile.ZipFile(ARCHIVE) as z:
        files = [i for i in z.infolist() if not i.is_dir()]
        for i in files:
            dest = DIR / Path(i.filename).relative_to("PASCAL")
            assert digest(dest) == hashlib.sha256(z.read(i)).hexdigest(), i.filename
    print(
        "PASS",
        version,
        len(files),
        "files match ZIP, Windows registration, Start link, desktop link =",
        desktop,
        flush=True,
    )


def uninstall():
    r = registration()
    if not r:
        return
    binary = Path(r["UninstallString"].strip('"'))
    if (
        Path(r["InstallLocation"]) != DIR
        or binary.parent != DIR
        or not binary.match("unins*.exe")
    ):
        raise RuntimeError("Unexpected uninstaller path")
    setup(binary)
    for _ in range(60):
        if not DIR.exists():
            break
        time.sleep(0.25)
    assert (
        not registration()
        and not START.exists()
        and not DESKTOP.exists()
        and not DIR.exists()
    )
    print(
        "PASS uninstall removed install folder, shortcuts and Windows registration",
        flush=True,
    )


def launch(shortcut, profile, first):
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        port = sock.getsockname()[1]
    endpoint = f"http://127.0.0.1:{port}"
    os.environ["WEBVIEW2_ADDITIONAL_BROWSER_ARGUMENTS"] = (
        f"--remote-debugging-port={port} --remote-debugging-address=127.0.0.1"
    )
    os.startfile(str(shortcut))
    proc = None
    try:
        for _ in range(200):
            if proc is None:
                proc = next(
                    (
                        p
                        for p in psutil.process_iter(["exe"])
                        if p.info["exe"] and Path(p.info["exe"]) == APP
                    ),
                    None,
                )
            try:
                with urlopen(endpoint + "/json/list", timeout=0.3) as r:
                    if proc and any(
                        t["url"].startswith("http://127.0.0.1:") for t in json.load(r)
                    ):
                        break
            except OSError:
                pass
            time.sleep(0.2)
        else:
            raise RuntimeError("WebView2 did not start")
        with sync_playwright() as pw:
            browser = pw.chromium.connect_over_cdp(endpoint)
            page = next(
                p
                for c in browser.contexts
                for p in c.pages
                if p.url.startswith("http://127.0.0.1:")
            )
            page.get_by_role("heading", name="Command Center", exact=True).wait_for(
                timeout=20000
            )
            if first:
                page.get_by_role("button", name="Use defaults", exact=True).click()
            page.locator("#dialog").wait_for(state="hidden", timeout=12000)
            page.locator(".ops-counts button").first.wait_for()
            assert list(profile.glob("*.db*")) or list(profile.glob("*.sqlite*"))
            print(
                "PASS opened native Command Center via",
                "Start" if shortcut == START else "Desktop",
                "first run =",
                first,
                flush=True,
            )
    finally:
        if proc is not None and proc.is_running():
            close_window(proc.pid)
            proc.wait(25)


def main():
    if (
        not __debug__
        or registration()
        or any(p.exists() or p.is_symlink() for p in (DIR, START, DESKTOP))
    ):
        raise RuntimeError(
            "Need an unused install location, registration and shortcut names"
        )
    assert digest(ARCHIVE) == EXPECTED
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        old = build(root, "0.9.99")
        release = TARGET / SETUP
        print("Testing setup", digest(release), flush=True)
        profile = root / "private"
        os.environ["PASCAL_DATA_DIR"] = str(profile)
        try:
            setup(release)
            verify(VERSION, False)
            launch(START, profile, True)
            marker = profile / "retention.txt"
            marker.write_text("retained")
            uninstall()
            assert marker.read_text() == "retained"
            setup(old, "/TASKS=desktopicon")
            verify("0.9.99", True)
            # Simulate an outdated program file in the test install.
            with (DIR / "AUTOMATION-STUDIO.md").open("ab") as f:
                f.write(b"old content")
            setup(release)
            verify(VERSION, True)
            launch(DESKTOP, profile, False)
            assert (
                subprocess.check_output(
                    [DIR / "pascal.exe", "run", "hash.text", "--text", "PASCAL"],
                    text=True,
                ).strip()
                == hashlib.sha256(b"PASCAL").hexdigest()
            )
            print(
                "PASS packaged CLI and upgrade with file replacement and profile reuse"
            )
            setup(old, success=False)
            verify(VERSION, True)
            print("PASS downgrade rejected")
            setup(release)
            verify(VERSION, True)
            print("PASS same version reinstall")
        finally:
            uninstall()
        assert marker.read_text() == "retained" and digest(ARCHIVE) == EXPECTED
        print("PASS disposable profile retained and original portable ZIP unchanged")


if __name__ == "__main__":
    main()

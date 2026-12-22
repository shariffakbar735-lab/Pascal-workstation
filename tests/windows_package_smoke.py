"""Verify the packaged Windows CLI, native WebView2 window and interactive PTY."""

import argparse
import ctypes
import hashlib
import json
import os
import socket
import subprocess
import tempfile
import time
from pathlib import Path
from urllib.request import urlopen

from agent_smoke import agent_checks, project_agent_review
from development_smoke import development_checks
from extension_smoke import extension_checks
from infrastructure_smoke import infrastructure_checks
from interface_smoke import choose_interface, exercise
from knowledge_smoke import knowledge_checks, packaged_vault
from laboratory_smoke import laboratory_checks
from machine_smoke import machine_checks
from playwright.sync_api import expect, sync_playwright
from security_smoke import security_checks
from studio_smoke import studio_checks


def close_window(pid):
    user = ctypes.windll.user32
    callback = ctypes.WINFUNCTYPE(ctypes.c_bool, ctypes.c_void_p, ctypes.c_void_p)

    @callback
    def visit(hwnd, _):
        owner = ctypes.c_ulong()
        user.GetWindowThreadProcessId(hwnd, ctypes.byref(owner))
        if owner.value == pid:
            user.PostMessageW(hwnd, 0x0010, 0, 0)
        return True

    user.EnumWindows(visit, 0)


def durable_check(page, cli_run, python):
    from studio_durable_smoke import ROOT, runtime, template_check, wait_for

    from pascal import durable

    with (
        tempfile.TemporaryDirectory() as tmp,
        runtime(Path(tmp), python, ROOT / "build/durable11/backend", False) as services,
    ):
        port = services[0]
        wait_for(
            lambda: durable.health(port),
            lambda h: h["compatible"] and h["service"]["workers"] == "healthy",
        )
        entry = template_check(page, port)
        # A fresh packaged CLI must resolve the desktop's persisted receipt.
        result = cli_run("studio.timeline", "--port", port, "--nonce", entry["nonce"])
        assert result.returncode == 0, result.stderr
        run = json.loads(result.stdout)["run"]
        assert run["id"] == entry["reference"] and run["status"] == "COMPLETED"
        assert run["output_data"] == {"text": run["input_data"]["text"].upper() + "!"}
        measurement = cli_run("studio.health", "--port", port)
        assert measurement.returncode == 0, measurement.stderr
        seen = cli_run("ops.inspect")
        assert seen.returncode == 0, seen.stderr
        check = next(
            row
            for row in json.loads(seen.stdout)["health"]
            if row["component"] == "Durable"
        )
        assert (
            check["state"] == "Healthy" and check["current"]["workers"] == "healthy"
        ), check
        print(
            "Native WebView2 to fresh packaged CLI timeline and Operations worker status verified",
            run["id"],
        )


def run(durable_python=None, *, check_switching=False):
    dist = Path(__file__).resolve().parents[1] / "dist"
    root = Path(os.environ.get("PASCAL_DIST_DIR", dist)) / "PASCAL"
    with tempfile.TemporaryDirectory() as folder:
        env = {**os.environ, "PASCAL_DATA_DIR": folder}
        result = subprocess.run(
            [root / "pascal.exe", "run", "hash.text", "--text", "PASCAL"],
            env=env,
            capture_output=True,
            text=True,
            check=True,
        )
        assert result.stdout.strip() == hashlib.sha256(b"PASCAL").hexdigest()
        with socket.socket() as s:
            s.bind(("127.0.0.1", 0))
            port = s.getsockname()[1]
        env["WEBVIEW2_ADDITIONAL_BROWSER_ARGUMENTS"] = (
            f"--remote-debugging-port={port} --remote-debugging-address=127.0.0.1"
        )
        endpoint = f"http://127.0.0.1:{port}"
        proc = subprocess.Popen([root / "PASCAL Workstation.exe"], env=env)
        try:
            for _ in range(120):
                if proc.poll() is not None:
                    raise RuntimeError(
                        f"Desktop exited during startup ({proc.returncode})."
                    )
                try:
                    with urlopen(endpoint + "/json/list", timeout=0.3) as r:
                        if any(
                            t.get("url", "").startswith("http://127.0.0.1:")
                            for t in json.load(r)
                        ):
                            break
                except OSError:
                    pass
                time.sleep(0.25)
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
                page.get_by_role("button", name="Use defaults", exact=True).click()
                if check_switching:
                    errors = []
                    page.on("pageerror", lambda err: errors.append(str(err)))
                    # Work trees must live outside the protected controller profile.
                    with tempfile.TemporaryDirectory() as workspace:
                        exercise(page, Path(workspace))
                    assert not errors, errors
                    print("PASS packaged WebView2 live interface and mode changes.")
                    return
                choose_interface(
                    page, os.environ.get("PASCAL_TEST_INTERFACE") == "Modern"
                )
                page.get_by_role("button", name="Hash generator", exact=True).click()
                page.get_by_label("Input text", exact=True).fill("PASCAL")
                page.get_by_role("button", name="Run tool", exact=True).click()
                expect(page.locator("[data-output]")).to_contain_text(
                    result.stdout.strip()
                )
                source = Path(folder) / "fixture.txt"
                destination = Path(folder) / "copy.txt"
                source.write_text("reviewed copy", encoding="utf-8")

                def copy(*args):
                    return subprocess.run(
                        [
                            root / "pascal.exe",
                            "run",
                            "files.copy",
                            "--path",
                            source,
                            "--destination",
                            destination,
                            *args,
                        ],
                        env=env,
                        capture_output=True,
                        input="",
                        text=True,
                        timeout=30,
                    )

                pending = copy("--approve")
                assert pending.returncode == 3, pending.stderr
                identifier = json.loads(pending.stderr)["approval_id"]
                assert not destination.exists()
                page.keyboard.press("Control+k")
                palette = page.get_by_label("Find a tool or workspace")
                palette.fill("Permissions")
                palette.press("Enter")
                queue = page.locator("[data-approvals]")
                queue.get_by_role("button", name="Review…").click(timeout=15000)
                dialog = page.get_by_role("dialog")
                expect(dialog).to_contain_text(str(destination.resolve()))
                dialog.get_by_role("button", name="Approve once").click()
                expect(queue).to_contain_text("approved", timeout=15000)
                assert not destination.exists()
                completed = copy("--approval-id", identifier)
                assert completed.returncode == 0, completed.stderr
                assert destination.read_text(encoding="utf-8") == "reviewed copy"
                replay = copy("--approval-id", identifier)
                assert replay.returncode == 1 and "consumed" in replay.stderr, (
                    replay.stderr
                )
                queue.get_by_role("button", name="Refresh").click()
                expect(queue).to_contain_text("succeeded", timeout=15000)
                recorded = subprocess.run(
                    [root / "pascal.exe", "runs", "list"],
                    env=env,
                    check=True,
                    capture_output=True,
                    text=True,
                    timeout=30,
                )
                runs = json.loads(recorded.stdout)
                successful = next(
                    r
                    for r in runs
                    if r["approval_id"] == identifier and r["result"] == "object"
                )
                assert successful["state"] == "completed"
                assert successful["progress"] == destination.stat().st_size
                page.keyboard.press("Control+k")
                palette.fill("Execution History")
                palette.press("Enter")
                monitor = page.locator("[data-live]")
                expect(monitor).to_contain_text("files.copy", timeout=15000)
                expect(monitor).to_contain_text(
                    str(destination.stat().st_size) + " bytes"
                )
                with tempfile.TemporaryDirectory() as project_folder:
                    test_file = Path(project_folder) / "sample.txt"
                    test_file.write_text("project", encoding="utf-8")

                    def cli_run(*args):
                        return subprocess.run(
                            [root / "pascal.exe", *args],
                            env=env,
                            capture_output=True,
                            text=True,
                            timeout=30,
                        )

                    entry = cli_run(
                        "projects", "create", "Windows fixture", project_folder
                    )
                    assert entry.returncode == 0, entry.stderr
                    pid = json.loads(entry.stdout)["id"]
                    read = cli_run("--project", pid, "files.hash", "sample.txt")
                    assert (
                        read.stdout.strip() == hashlib.sha256(b"project").hexdigest()
                    ), read.stderr
                    denied = cli_run("--project", pid, "files.hash", str(source))
                    assert denied.returncode == 1 and "outside" in denied.stderr, (
                        denied.stderr
                    )
                    page.locator("#toolbar").get_by_role(
                        "button", name="Projects", exact=True
                    ).click()
                    page.locator("[data-recent]").get_by_role(
                        "button", name="Open", exact=True
                    ).click(timeout=15000)
                    expect(page.locator("article h1")).to_contain_text(
                        "Windows fixture", timeout=20000
                    )
                    expect(page.locator("#nativeMode")).to_be_disabled()
                    project_agent_review(page, "sample.txt")
                    packaged_vault(page, pid, folder)
                    # Direct vault calls increment the project revision outside the UI.
                    page.evaluate("refresh()")
                    from operations_smoke import checks as operations_checks

                    development_checks(page, project_folder)
                    operations_checks(page)
                    infrastructure_checks(page, project_folder)
                    page.locator("[data-global]").click()
                    expect(page.locator("[data-recent]")).to_contain_text(
                        "Windows fixture", timeout=20000
                    )
                agent_checks(page)
                knowledge_checks(page, cli_run)
                security_checks(page)
                laboratory_checks(page)
                machine_checks(page, packaged=True)
                catalog = cli_run("agents", "list")
                assert (
                    catalog.returncode == 0 and len(json.loads(catalog.stdout)) == 8
                ), catalog.stderr
                results = cli_run("objectives")
                assert [x["state"] for x in json.loads(results.stdout)] == [
                    "completed",
                    "completed",
                ]
                studio_checks(page)
                extension_checks(page)
                if durable_python:
                    durable_check(page, cli_run, durable_python)
                page.get_by_role("button", name="Terminal", exact=True).click()
                page.get_by_role("button", name="Native shell", exact=True).click()
                page.get_by_role("button", name="Open shell", exact=True).click()
                page.locator(".xterm-helper-textarea").wait_for(
                    state="attached", timeout=15000
                )
                # Output differs from the literal command, so shell echo alone cannot pass.
                page.locator(".xterm-helper-textarea").press_sequentially(
                    "Write-Output (211 * 14)", delay=15
                )
                page.locator(".xterm-helper-textarea").press("Enter")
                for _ in range(80):
                    text = page.evaluate(
                        "() => Array.from({length:nativeTerm.buffer.active.length},(_,i)=>nativeTerm.buffer.active.getLine(i)?.translateToString(true)).join('\\n')"
                    )
                    if "2954" in text:
                        break
                    time.sleep(0.2)
                else:
                    raise AssertionError(
                        "Native PTY did not return the expected calculation."
                    )
        finally:
            close_window(proc.pid)
            try:
                proc.wait(timeout=12)
            except subprocess.TimeoutExpired:
                proc.terminate()
                proc.wait(timeout=10)
    print(
        "Packaged CLI and native Windows desktop returned identical digests. "
        "CLI copy required desktop approval, ran once and rejected replay. CLI and monitor verified byte progress. "
        "Scoped CLI file access, outside-root refusal, native project opening and Global return passed. Embedded PowerShell returned 2954."
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--durable-python",
        type=Path,
        help="Isolated Durable test environment with pgserver",
    )
    parser.add_argument(
        "--check-switching",
        action="store_true",
        help="Run the additional live interface suite",
    )
    args = parser.parse_args()
    run(args.durable_python, check_switching=args.check_switching)

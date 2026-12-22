"""Real outbound worker controlled from the workstation browser or WebView2."""

import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

from playwright.sync_api import expect


def machine_checks(page, packaged=False):
    root = Path(__file__).resolve().parents[1]
    dist = Path(os.environ.get("PASCAL_DIST_DIR", root / "dist"))
    cmd = (
        [dist / "PASCAL-Worker/pascal-worker.exe"]
        if packaged
        else [sys.executable, "-m", "pascal.worker"]
    )
    with tempfile.TemporaryDirectory() as folder:
        env = {**os.environ, "PASCAL_WORKER_HOME": folder}

        def call(*args, data=""):
            proc = subprocess.run(
                [*cmd, *args],
                cwd=root,
                input=data,
                capture_output=True,
                text=True,
                env=env,
                timeout=40,
            )
            assert proc.returncode == 0, proc.stderr
            return json.loads(proc.stdout)

        def click(name, root="article"):
            page.locator(root).get_by_role("button", name=name, exact=True).click(
                timeout=20000
            )

        modal = page.locator("#dialogBody")
        page.evaluate("openPage('Machine Manager')")
        click("Start listener…")
        modal.locator('[name="port"]').fill("0")
        click("Start listener", "#dialogBody")
        click("Generate invitation…")
        invitation = modal.locator('[name="invitation"]').input_value()
        page.keyboard.press("Escape")
        pending = call("enroll", "--name", "Fixture worker", data=invitation)
        click("Refresh")
        click("Verify identity…")
        modal.locator('[name="fingerprint"]').fill(pending["fingerprint"])
        click("Approve worker", "#dialogBody")
        expect(page.locator("[data-machine-list]")).to_contain_text("Fixture worker")
        identity = call("finish")
        call("allow", "hash.text")
        click("Permissions…")
        modal.locator('input[value="hash.text"]').check()
        click("Save permissions", "#dialogBody")
        expect(page.locator("#dialog")).not_to_be_visible()
        # On Windows the venv launcher creates a second process. Own the actual
        # interpreter so terminate/wait also releases the disposable worker lock.
        if os.name == "nt" and not packaged and sys.prefix != sys.base_prefix:
            cmd[0] = sys._base_executable
            env["__PYVENV_LAUNCHER__"] = sys.executable
        proc = subprocess.Popen(
            [*cmd, "run"], cwd=root, env=env, stdout=subprocess.DEVNULL
        )
        try:
            page.evaluate("openPage('Remote Worker Monitor')")
            click("Run remotely…")
            modal.locator('[name="resource"]').fill("PASCAL")
            click("Request review", "#dialogBody")
            expect(modal).to_contain_text(identity["machine"], timeout=20000)
            click("Approve and run", "#dialogBody")
            import hashlib

            expect(modal).to_contain_text(
                hashlib.sha256(b"PASCAL").hexdigest(), timeout=40000
            )
            page.keyboard.press("Escape")
            expect(page.locator("[data-remote-runs]")).to_contain_text(
                "completed", timeout=15000
            )
            page.evaluate("openPage('Machine Manager')")
            click("Revoke trust…")
            click("Continue", "#dialogBody")
            expect(page.locator("[data-machine-list]")).to_contain_text("revoked")
            click("Stop listener")
            click("Continue", "#dialogBody")
            expect(page.locator("article")).to_contain_text("Stopped in this window")
        finally:
            if proc.poll() is None:
                proc.terminate()
            proc.wait(timeout=15)
        print(
            "Machine Manager, TLS worker enrollment, separate grants, action review, loopback SHA-256, monitor, revocation and listener shutdown passed."
        )

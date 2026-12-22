"""Exercise the real desktop frontend using an installed Chromium browser."""

import argparse
import hashlib
import os
import sys
import tempfile
import time
from pathlib import Path
from unittest.mock import patch

from agent_smoke import agent_checks, project_agent_review
from development_smoke import development_checks
from extension_smoke import extension_checks
from infrastructure_smoke import infrastructure_checks
from interface_smoke import choose_interface
from knowledge_smoke import knowledge_checks
from laboratory_smoke import laboratory_checks
from machine_smoke import machine_checks
from playwright.sync_api import expect, sync_playwright
from security_smoke import security_checks
from studio_smoke import studio_checks

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from pascal import cli, lifecycle, permissions, store
from pascal.desktop import Desktop, serve
from pascal.engine import HANDLERS


def run(browser_path, screenshot=None):
    with tempfile.TemporaryDirectory() as folder:
        os.environ["PASCAL_DATA_DIR"] = folder
        app = Desktop()
        store.record("session.open", "Desktop", True, 0)
        server, url = serve(app)
        errors = []
        try:
            with sync_playwright() as pw:
                browser = pw.chromium.launch(
                    executable_path=browser_path, headless=True, args=["--disable-gpu"]
                )
                page = browser.new_page(viewport={"width": 1300, "height": 850})
                page.on("pageerror", lambda err: errors.append(str(err)))
                page.goto(url)
                page.get_by_role(
                    "heading", name="Command Center", exact=True
                ).wait_for()
                page.get_by_role("button", name="Use defaults", exact=True).click()
                choose_interface(
                    page, os.environ.get("PASCAL_TEST_INTERFACE") == "Modern"
                )
                expect(page.get_by_role("dialog")).to_have_count(0)
                if screenshot:
                    page.screenshot(path=screenshot)
                page.get_by_role("button", name="Hash generator", exact=True).click()
                page.get_by_label("Input text", exact=True).fill("PASCAL")
                page.get_by_role("button", name="Run tool", exact=True).click()
                page.get_by_text(
                    hashlib.sha256(b"PASCAL").hexdigest(), exact=True
                ).wait_for()
                page.get_by_role("button", name="Terminal", exact=True).click()
                terminal = page.get_by_role("textbox", name="PASCAL command")
                terminal.fill("hash.text --text PASCAL")
                terminal.press("Enter")
                expect(page.locator("#termOut")).to_contain_text("541c11e447ad")
                page.get_by_role("button", name="Close terminal", exact=True).click()
                page.get_by_role("button", name="Workflows", exact=True).click()
                page.get_by_role("button", name="Save and run", exact=True).click()
                page.locator("[data-output]").get_by_text(
                    '"status"', exact=False
                ).first.wait_for()
                page.keyboard.press("Control+k")
                page.get_by_label("Find a tool or workspace").fill("IP calculator")
                page.get_by_label("Find a tool or workspace").press("Enter")
                page.get_by_role("button", name="Run tool", exact=True).click()
                page.locator("[data-output]").get_by_text(
                    "192.168.1.0/24", exact=False
                ).wait_for()
                page.get_by_role("button", name="Home", exact=True).first.click()
                page.get_by_role("button", name="File", exact=True).click()
                page.get_by_role("button", name="First-launch setup…").click()
                for _ in range(5):
                    page.get_by_role("button", name="Next ›").click()
                page.get_by_role("button", name="Finish", exact=True).click()
                expect(page.locator("#statusText")).to_have_text(
                    "Workstation setup complete"
                )
                expect(page.get_by_role("button", name="Start setup…")).to_have_count(0)
                # Use an actual local file operation to exercise the server decision,
                # inline review, rejection and retry through the existing form.
                source = Path(folder) / "fixture.txt"
                target = Path(folder) / "copy.txt"
                source.write_text("desktop review", encoding="utf-8")
                page.keyboard.press("Control+k")
                page.get_by_label("Find a tool or workspace").fill("Copy file")
                page.get_by_label("Find a tool or workspace").press("Enter")
                page.get_by_label("File path", exact=True).fill(str(source))
                page.get_by_label("Destination file", exact=True).fill(str(target))
                run_tool = page.get_by_role("button", name="Run tool", exact=True)
                run_tool.click()
                review = page.get_by_role("dialog")
                expect(review).to_contain_text("files.copy")
                expect(review).to_contain_text(str(target.resolve()))
                assert not target.exists()
                review.get_by_role("button", name="Reject", exact=True).click()
                expect(page.locator("[data-output]")).to_contain_text("rejected")
                assert not target.exists()
                run_tool.click()
                review.get_by_role("button", name="Approve and run", exact=True).click()
                expect(page.locator("[data-output]")).to_contain_text("saved")
                assert target.read_text(encoding="utf-8") == "desktop review"

                cli_target = Path(folder) / "cli-copy.txt"
                command = [
                    "files.copy",
                    "--path",
                    str(source),
                    "--destination",
                    str(cli_target),
                ]
                try:
                    cli.invoke(command)
                except permissions.PendingApproval as pending:
                    approval_id = pending.approval_id
                else:
                    raise AssertionError("Unapproved CLI file write")
                page.keyboard.press("Control+k")
                page.get_by_label("Find a tool or workspace").fill("Permissions")
                page.get_by_label("Find a tool or workspace").press("Enter")
                queue = page.locator("[data-approvals]")
                expect(queue).to_contain_text("rejected")
                expect(queue).to_contain_text("succeeded")
                queue.get_by_role("button", name="Review…").click()
                expect(review).to_contain_text("CLI")
                review.get_by_role("button", name="Approve once").click()
                expect(queue).to_contain_text("approved")
                assert not cli_target.exists()
                cli.invoke([*command, "--approval-id", approval_id])
                assert cli_target.read_text(encoding="utf-8") == "desktop review"
                queue.get_by_role("button", name="Refresh").click()
                expect(queue.get_by_text("succeeded", exact=True)).to_have_count(2)

                def slow(**_):
                    lifecycle.progress(1, 3)
                    for _ in range(600):
                        lifecycle.checkpoint()
                        time.sleep(0.05)
                    return "finished"

                with patch.dict(HANDLERS, {"hash.text": slow}):
                    page.evaluate("""() => {
                      window.testResult = api('run', {id:'hash.text', args:{text:'fixture'}})
                        .catch(error => error.message);
                      openPage('Execution History');
                    }""")
                    monitor = page.locator("[data-live]")
                    expect(monitor).to_contain_text("1 / 3 items", timeout=15000)
                    monitor.locator("tr").filter(has_text="1 / 3 items").get_by_role(
                        "button"
                    ).click()
                    expect(review).to_contain_text("progress")
                    review.get_by_role("button", name="Cancel execution").click()
                    expect(monitor).to_contain_text("cancelled", timeout=15000)
                    assert "cancelled" in page.evaluate("window.testResult")
                page.get_by_role("button", name="Execution limits…").click()
                review.locator('[name="workers"]').fill("2")
                review.get_by_role("button", name="Apply limits").click()
                expect(review).to_have_count(0)
                assert lifecycle.limits()["workers"] == 2
                with tempfile.TemporaryDirectory() as sample:
                    repo = Path(sample) / "Sample"
                    repo.mkdir()
                    (repo / "pyproject.toml").write_text('[project]\nname="demo"')
                    page.locator("#toolbar").get_by_role(
                        "button", name="Projects", exact=True
                    ).click()
                    page.locator("[data-register] [name=root]").fill(sample)
                    page.locator("[data-discover]").click()
                    expect(page.locator("[data-found]")).to_contain_text(
                        "pyproject.toml"
                    )
                    expect(page.locator("[data-recent]")).to_contain_text(
                        "No registered projects"
                    )
                    page.locator("[data-found-id]").click()
                    expect(page.locator("article h1")).to_contain_text(
                        "Engineering · Sample", timeout=15000
                    )
                    page.locator("[data-config]").click()
                    review.locator('[name="environment"]').fill("Python 3.11")
                    review.locator('[name="references"]').fill("pyproject.toml")
                    review.get_by_role("button", name="Save project").click()
                    expect(page.locator("[data-pins]")).to_contain_text(
                        "pyproject.toml"
                    )
                    page.locator("[data-pin]").click()
                    expect(page.locator("article form [name=path]")).to_have_value(
                        "pyproject.toml"
                    )
                    page.get_by_role("button", name="Run tool", exact=True).click()
                    expect(page.locator("[data-output]")).to_contain_text(
                        "pyproject.toml"
                    )
                    page.locator("#toolbar").get_by_role(
                        "button", name="Projects", exact=True
                    ).click()
                    project_agent_review(page, "pyproject.toml")
                    development_checks(page, repo)
                    infrastructure_checks(page, repo)
                    page.locator("[data-global]").click()
                    expect(page.locator("[data-recent]")).to_contain_text(
                        "Sample", timeout=15000
                    )
                    assert page.evaluate("state.project") is None
                agent_checks(page)
                knowledge_checks(page)
                security_checks(page)
                laboratory_checks(page)
                machine_checks(page)
                studio_checks(page)
                extension_checks(page)
                for screen in page.evaluate("Object.values(NAV).flat()"):
                    page.evaluate("n => openPage(n)", screen)
                    assert page.locator("article").inner_text().strip(), screen
                page.set_viewport_size({"width": 800, "height": 600})
                page.evaluate("openPage('Command Center')")
                assert page.evaluate(
                    "document.documentElement.scrollWidth <= innerWidth"
                )
                browser.close()
            assert not errors, errors
        finally:
            app.close()
            server.shutdown()
            server.server_close()
    print(
        "Passed desktop launch, tool and terminal parity, workflow, palette, setup, inline reject/approve, CLI review, audit outcomes, live progress, cancellation, limits, project discovery, import, settings, scoped file access, Global return, all workspaces and compact layout."
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--browser", required=True)
    parser.add_argument("--screenshot")
    args = parser.parse_args()
    run(args.browser, args.screenshot)

"""Browser and packaged WebView2 checks against an isolated live project."""

import argparse
import os
import sys
import tempfile
from pathlib import Path

from interface_smoke import choose_interface, palette, settings
from playwright.sync_api import expect, sync_playwright

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))


def checks(page):
    palette(page, "Operations")
    root = page.locator("article[data-page=Operations]")
    root.locator("[data-sections] button").get_by_text("Overview", exact=True).click()
    expect(root).to_contain_text("Workstation status", timeout=25000)
    root.locator('[data-unit="report"]').click()
    expect(root.locator("[data-report]")).to_contain_text("measurements")
    for tab, sign in [
        ("Platform Health", "SQLite"),
        ("Live Activity", "Most recent"),
        ("Logs", "matching records"),
        ("Execution Traces", "matching records"),
        ("Diagnostics", "Diagnostic evidence"),
        ("Incidents", "matching records"),
        ("Dependencies", "Service dependencies"),
        ("Performance", "Host samples"),
        ("Recovery", "Recovery and retention"),
        ("Environment Checks", "Preview diagnostic bundle"),
    ]:
        root.locator("[data-sections] button").get_by_text(tab, exact=True).click()
        expect(root.locator("[data-display]")).to_contain_text(sign, timeout=20000)
    palette(page, "AI Engineering")
    lab = page.locator('article[data-page="AI Engineering"]')
    lab.locator("[data-sections] button").get_by_text("Model Lab", exact=True).click()
    expect(lab).to_contain_text("Local inference")
    for tab, sign in [
        ("Prompt Studio", "Prompt template"),
        ("Agent Engineering", "Agent configurations"),
        ("Starters", "Project starters"),
        ("RAG Studio", "Retrieval pipeline"),
    ]:
        lab.locator("[data-sections] button").get_by_text(tab, exact=True).click()
        expect(lab.locator("[data-display]")).to_contain_text(sign, timeout=20000)
    lab.locator('input[name="name"]').fill(
        "Desktop retrieval " + ("Modern" if page.evaluate("modern()") else "Classic")
    )
    lab.locator('[data-unit="save"]').click()
    page.locator("#dialogBody").get_by_role(
        "button", name="Approve and run", exact=True
    ).click(timeout=15000)
    lab.locator('[data-unit="evaluate"]').click(timeout=20000)
    lab.locator('[data-unit="one"]').click(timeout=20000)
    expect(lab.locator("[data-trials]")).to_contain_text("Diagnostic", timeout=20000)
    lab.locator("[data-trials] [data-unit=trace]").click()
    expect(root.locator("[data-matches]")).to_contain_text(
        "experiment.search", timeout=20000
    )
    print(
        "PASS Operations, agent evidence, AI Engineering, reviewed RAG save, diagnostic trial, linked trace.",
        flush=True,
    )
    palette(page, "Projects")


def main(binary):
    from pascal import projects
    from pascal.desktop import Desktop, serve

    with tempfile.TemporaryDirectory() as tmp:
        os.environ["PASCAL_DATA_DIR"] = str(Path(tmp) / "state")
        app = Desktop()
        d = Path(tmp) / "demo"
        d.mkdir()
        pid = projects.register("Example", str(d), dict(modifications=True))["id"]
        server, url = serve(app)
        try:
            with sync_playwright() as pw:
                browser = pw.chromium.launch(
                    executable_path=binary, headless=True, args=["--disable-gpu"]
                )
                page = browser.new_page(viewport={"width": 1280, "height": 800})
                errors = []
                page.on("pageerror", lambda e: errors.append(str(e)))
                page.set_default_timeout(15000)
                page.goto(url)
                page.get_by_role("button", name="Use defaults", exact=True).click()
                try:
                    for modern in (False, True):
                        if modern:
                            palette(page, "Command Center")
                        choose_interface(page, modern)
                        if not modern:
                            palette(page, "Projects")
                            page.locator("[data-recent]").get_by_role(
                                "button", name="Open", exact=True
                            ).first.click()
                            expect(page.locator("article h1")).to_contain_text(
                                "Example"
                            )
                        assert page.evaluate("state.project.id") == pid
                        if modern:
                            settings(page, "Experience", experience="Advanced")
                        checks(page)
                        palette(page, "Operations")
                        target = page.locator('article[data-page="Operations"]')
                        target.locator("[data-sections]").get_by_text(
                            "Logs", exact=True
                        ).click()
                        target.locator("[name=needle]").fill("experiment.search")
                        expect(target.locator("[data-matches]")).to_contain_text(
                            "experiment.search"
                        )
                        with page.expect_download() as event:
                            target.locator("[data-unit=export]").click()
                        import json

                        rows = json.loads(event.value.path().read_text(encoding="utf8"))
                        assert rows and all(
                            r["tool"] == "experiment.search" for r in rows
                        )
                        assert all(
                            "input" not in r and "arguments" not in r for r in rows
                        )
                        print("PASS scoped log filtering and redacted download")
                        palette(page, "Operations")
                        page.locator("[data-sections] button").get_by_text(
                            "Overview", exact=True
                        ).click()
                        expect(page.locator("article")).to_contain_text(
                            "Workstation status"
                        )
                        page.screenshot(
                            path=str(ROOT / "build" / f"phase16-{modern}.png")
                        )
                        assert not errors, errors
                except Exception:
                    page.screenshot(path=str(ROOT / "build" / "phase16-error.png"))
                    print("Page errors", errors)
                    print(page.locator("article").inner_text()[:820])
                    raise
                finally:
                    browser.close()
        finally:
            app.close()
            server.shutdown()
            server.server_close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--browser", required=True)
    main(parser.parse_args().browser)

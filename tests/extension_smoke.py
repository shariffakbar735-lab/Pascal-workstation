"""Exercise the data-only plugin UI and signed approvals in a disposable profile."""

import os
import sys
import tempfile
from pathlib import Path

from playwright.sync_api import expect, sync_playwright


def extension_checks(page, screenshot=None):
    def go(name):
        page.evaluate("n=>openPage(n)", name)

    def click(name):
        page.locator("article").get_by_role(
            "button", name=name, exact=True
        ).first.click(timeout=12000)

    def approve():
        page.get_by_role("dialog").get_by_role("button", name="Approve and run").click(
            timeout=12000
        )
        expect(page.get_by_role("dialog")).to_have_count(0)

    def pick(title):
        page.locator(".px-list button").filter(has_text=title).first.click(
            timeout=12000
        )

    article = page.locator("article")
    go("Plugin Marketplace")
    pick("Clean lines")
    expect(article).to_contain_text("Remove duplicates")
    if screenshot:
        page.screenshot(path=screenshot)
    click("Review installation")
    approve()
    expect(article.locator("[data-grant]")).to_have_count(2)
    assert not article.locator("[data-grant]:checked").count()
    for el in article.locator("[data-grant]").all():
        el.check()
    article.locator("[name=ack]").check()
    click("Review and enable")
    approve()
    click("Remove duplicates")
    article.locator("[name=text]").fill("alpha\nalpha\nbeta")
    click("Run tool")
    expect(article.locator("[data-output]")).to_contain_text("alpha")
    expect(article.locator("[data-output]")).to_contain_text("beta")
    go("Plugin Manager")
    pick("Clean lines")
    click("Disable")
    approve()
    expect(article.locator(".px-list")).to_contain_text("Disabled")
    click("Uninstall")
    approve()
    expect(article.locator(".px-list")).to_contain_text("No matching plugins")
    go("Plugin Workbench")
    click("Create project")
    click("Validate and verify")
    expect(article.locator("[data-console]")).to_contain_text("validated")
    article.locator("[name=sample]").fill("same\nsame")
    click("Run local test")
    expect(article.locator("[data-console]")).to_have_text("same")
    go("Community Plugins")
    expect(article.locator("[data-save]")).to_be_visible()
    print(
        "Marketplace, reviewed install without grants, explicit activation, tool execution, disable, removal, developer validation, local test and legacy page passed."
    )


def standalone(binary):
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    from pascal.desktop import Desktop, serve

    with tempfile.TemporaryDirectory() as tmp:
        os.environ["PASCAL_DATA_DIR"] = tmp
        app = Desktop()
        server, url = serve(app)
        try:
            with sync_playwright() as pw:
                browser = pw.chromium.launch(
                    executable_path=binary, headless=True, args=["--disable-gpu"]
                )
                page = browser.new_page(viewport={"width": 1340, "height": 910})
                page.set_default_timeout(12500)
                page.on("pageerror", lambda e: print("Page error", str(e)[:200]))
                page.goto(url)
                page.get_by_role("button", name="Use defaults", exact=True).click()
                expect(page.get_by_role("dialog")).to_have_count(0)
                try:
                    extension_checks(page, "build/phase12-market.png")
                except Exception:
                    print("UI state", page.locator("article").inner_text()[:780])
                    page.screenshot(path="build/phase12-error.png")
                    raise
                browser.close()
        finally:
            app.close()
            server.shutdown()
            server.server_close()


if __name__ == "__main__":
    standalone(sys.argv[1])

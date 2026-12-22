"""Shared real Chromium and native WebView2 project editing checks."""

from pathlib import Path

from playwright.sync_api import expect


def development_checks(page, folder):
    root = Path(folder)
    source = root / "workbench.py"
    source.write_bytes(b"x = 21\r\nprint(x)\r\n")
    (root / "workbench.js").write_text("const value = 3;\n")
    dialog = page.get_by_role("dialog")
    page.locator("[data-config]").click()
    for field in ["modifications", "network"]:
        dialog.locator("[name=" + field + "]").select_option("Enabled")
    dialog.get_by_role("button", name="Save project").click()
    expect(dialog).to_have_count(0)
    page.get_by_role("button", name="Open workbench", exact=True).click()
    dev = page.locator("article.dev")

    def click(key, value=None):
        sel = '[data-dev="' + key + '"]'
        if value:
            sel += '[data-v="' + value + '"]'
        dev.locator(sel).first.click(timeout=15000)

    def approve():
        dialog.get_by_role("button", name="Approve and run").click(timeout=15000)

    try:
        click("open", "workbench.py")
        cm = dev.locator("[aria-label='Python source']")
        expect(cm).to_be_visible()
        expect(dev.locator(".cm-lineNumbers")).to_be_visible()
        assert cm.locator("span").count() >= 1
        cm.click()
        page.keyboard.press("Control+Home")
        page.keyboard.type("# saved via PASCAL")
        page.keyboard.press("Enter")
        expect(dev.locator("[data-line]")).to_contain_text("Modified")
        click("open", "workbench.js")
        expect(dev.locator("[data-tabs] button")).to_have_count(2)
        click("tab", "workbench.py")
        click("find")
        expect(dev.locator(".cm-search")).to_be_visible()
        page.keyboard.press("Escape")
        click("diff")
        expect(dev.locator("[data-result]")).to_contain_text("+# saved")
        click("dismiss")
        click("save")
        approve()
        expect(dev.locator("[data-line]")).to_contain_text("Saved", timeout=15000)
        assert source.read_bytes() == b"# saved via PASCAL\r\nx = 21\r\nprint(x)\r\n"
        page.screenshot(
            path="build/phase9-"
            + ("native" if page.evaluate("state.native") else "browser")
            + ".png"
        )
        click("show", "Build & Test")
        dev.locator('[data-tool="run"] [name=recipe]').select_option("Python run")
        dev.locator('[data-tool="run"] button.primary').click()
        approve()
        expect(dev.locator("[data-result]")).to_contain_text("succeeded", timeout=25000)
        expect(dev.locator("[data-result]")).to_contain_text("21")
        click("show", "Debug")
        dev.locator('[data-tool="debug"] [name=breakpoints]').fill("2")
        dev.locator('[data-tool="debug"] button.primary').click()
        approve()
        expect(dev.locator("[data-live]")).to_contain_text("paused", timeout=20000)
        click("debug-control", "over")
        expect(dev.locator("[data-live]")).to_contain_text("line 3", timeout=8000)
        click("debug-control", "continue")
        expect(dev.locator("[data-result]")).to_contain_text("stops", timeout=15000)
        for name in [
            "Toolchains",
            "Packages",
            "Git & GitHub",
            "API",
            "Database",
            "Diagnostics",
            "Assistant",
            "Machines",
            "Reports",
            "Editor",
        ]:
            click("show", name)
            expect(
                dev.locator(
                    "[data-body] .panel"
                    if name != "Editor"
                    else "[data-editor-actions]"
                ).first
            ).to_be_visible(timeout=10000)
            expect(dev.locator("[data-notice]")).to_be_empty()
            if name == "API":
                dev.locator('[data-library="API"] [name=name]').fill(
                    "Loopback template"
                )
                dev.locator('[data-tool="request"] [name=url]').fill(
                    "http://127.0.0.1:12345/demo"
                )
                click("store", "API")
                approve()
                expect(dev.locator('[data-library="API"] select')).to_have_value(
                    "Loopback template", timeout=15000
                )
            if name == "Database":
                dev.locator('[data-library="Database"] [name=name]').fill("fixture")
                dev.locator("[data-db] [name=access]").select_option("Read and write")
                click("store", "Database")
                approve()
                expect(dev.locator("[data-sql] [name=profile]")).to_have_value(
                    "fixture", timeout=15000
                )
                editor = dev.locator('[aria-label="SQL source"]')
                editor.click()
                page.keyboard.press("Control+a")
                page.keyboard.type("CREATE TABLE sample (n INTEGER)")
                click("write")
                approve()
                expect(dev.locator("[data-result]")).to_contain_text(
                    "Completed and closed", timeout=15000
                )
                click("query")
                approve()
                expect(dev.locator("[data-result]")).to_contain_text(
                    "sample", timeout=15000
                )
        expect(cm).to_contain_text("saved via PASCAL")
        assert page.evaluate("PascalEditor.languages.length") >= 17
        print(
            "Development workbench editing, tabs, review, CRLF save, Python execution, debugger step, API profile, SQLite write/read and integrated views passed.",
            flush=True,
        )
    except Exception:
        print(dev.inner_text()[:2600], flush=True)
        raise
    page.locator("#toolbar").get_by_role("button", name="Projects", exact=True).click()

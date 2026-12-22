"""Exercise interface changes in a disposable desktop through its visible controls."""

import argparse
import os
import sys
import tempfile
from pathlib import Path

from playwright.sync_api import expect, sync_playwright

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

CLASSIC = "Classic Workstation"
MODERN = "Modern Workstation"


def settings(page, tab="Appearance", **values):
    page.locator("#toolbar [data-act=settings]").click()
    dialog = page.locator("#dialog")
    if tab != "Appearance":
        dialog.locator(f'[data-pref="{tab}"]').click()
    for key, value in values.items():
        dialog.locator(f'[name="{key}"]').select_option(value)
    dialog.get_by_role("button", name="Apply settings", exact=True).click()
    expect(dialog.locator("[data-confirm]")).to_have_text(
        "Preferences saved", timeout=15000
    )
    page.keyboard.press("Escape")
    expect(dialog).not_to_be_visible()


def choose_interface(page, modern):
    # The wizard saves asynchronously and remounts Home after the first paint.
    page.locator("#dialog").wait_for(state="hidden")
    page.locator(".ops-counts button").first.wait_for()
    if modern:
        settings(page, interface=MODERN)
    expect(page.locator("#experienceState")).to_have_text("Simple mode")
    assert page.evaluate("modern()") == modern
    assert page.locator("#tree [data-group]").count() == 7
    print("Desktop interface:", MODERN if modern else CLASSIC, flush=True)


def palette(page, term, shortcut="Control+k"):
    page.keyboard.press(shortcut)
    field = page.locator("#paletteInput")
    expect(field).to_be_focused()
    field.fill(term)
    field.press("Enter")


def dimensions(page):
    for width, height in [
        (1440, 900),
        (1024, 768),
        (800, 600),
        (600, 730),
        (1280, 800),
    ]:
        page.set_viewport_size({"width": width, "height": height})
        page.wait_for_function(
            "document.documentElement.scrollWidth<=innerWidth", timeout=4000
        )
        clipped = page.evaluate(
            """() => Array.from(document.querySelectorAll('#tree button')).filter(b=>b.offsetWidth && b.scrollWidth>b.clientWidth+2).map(b=>b.textContent)"""
        )
        assert not clipped, (width, clipped)
        assert page.locator("#toolbar [data-act=settings]").is_visible()
        if width == 600:
            page.locator("#navToggle").click()
            expect(page.locator("#sidebar")).to_be_visible()
            page.keyboard.press("Escape")
            expect(page.locator("#sidebar")).not_to_be_visible()


def exercise(page, folder):
    choose_interface(page, False)
    page.locator(".ops-counts").wait_for()
    expect(page.locator("[data-pinned] [data-id='hash.text']")).to_have_count(1)
    expect(page.locator("[data-used] [data-id='hash.text']")).to_have_count(0)
    page.locator("[data-pinned] [data-pin-tool='hash.text']").click()
    expect(page.locator("[data-used] [data-id='hash.text']")).to_have_count(1)
    print("PASS recent tools omit pins and reappear on unpin.")
    assert page.evaluate("Object.keys(groupMap)") == [
        "Home",
        "AI",
        "Development",
        "Cybersecurity",
        "Automation",
        "Systems",
        "Extensions",
    ]
    for style in (CLASSIC, MODERN):
        settings(page, interface=style)
        for mode in ("Simple", "Advanced"):
            settings(page, "Experience", experience=mode)
            expect(page.locator("#experienceState")).to_have_text(mode + " mode")
            assert page.evaluate("modern()") == (style == MODERN)
            assert page.locator(".pin-line .advanced-only").first.is_visible() == (
                mode == "Advanced"
            )
            dimensions(page)
    print("PASS four layout and experience pairings at five resolutions.")
    settings(page, "Experience", experience="Simple", paletteKey="Ctrl+Shift+P")
    page.locator('#menubar [data-name="Tools"]').click()
    expect(page.locator('#menu [data-act="palette"] kbd')).to_have_text("Ctrl+Shift+P")
    page.keyboard.press("Escape")
    page.keyboard.press("Control+Shift+P")
    field = page.locator("#paletteInput")
    expect(field).to_be_focused()
    field.fill("hash")
    first = field.get_attribute("aria-activedescendant")
    field.press("ArrowDown")
    assert field.get_attribute("aria-activedescendant") != first
    field.press("ArrowUp")
    assert field.get_attribute("aria-activedescendant") == first
    page.keyboard.press("Escape")
    settings(page, "Experience", paletteKey="Ctrl+K")
    page.keyboard.press("Control+k")
    field.fill("dev.run")
    expect(page.locator("#paletteResults [disabled]").first).to_be_visible()
    expect(page.locator("#paletteResults")).to_contain_text("Open a project first")
    field.press("Enter")
    expect(field).to_be_focused()
    page.keyboard.press("Escape")
    page.keyboard.press("Control+k")
    field.fill("IP calculator")
    field.press("Enter")
    expect(page.locator("article")).to_contain_text("IP calculator")
    page.locator("article [data-pin-tool='ip.calculate']").click()
    expect(page.locator("article [data-pin-tool='ip.calculate']")).to_have_attribute(
        "aria-pressed", "true"
    )
    print(
        "PASS palette keyboard selection, alternate shortcut, scope restrictions and pinning."
    )
    palette(page, "Hash generator")
    editor = page.get_by_label("Input text", exact=True)
    editor.fill("preserved text")
    page.locator("#toolbar [data-act=terminal]").click()
    page.locator("#command").fill("help")
    settings(
        page,
        "Workspace",
        terminalPlacement="Right",
        panelLayout="Activity first",
        editorSize="16",
    )
    settings(
        page, interface=CLASSIC, theme="Classic dark", fontSize="15", motion="Reduced"
    )
    expect(editor).to_have_value("preserved text")
    expect(page.locator("#command")).to_have_value("help")
    assert page.evaluate(
        "rightDock() && !modern() && document.documentElement.classList.contains('dark')"
    )
    assert page.locator("#termSplit").get_attribute("aria-orientation") == "vertical"
    assert (
        page.evaluate(
            "getComputedStyle(document.querySelector('#toolbar button')).transitionDuration"
        )
        == "0s"
    )
    page.locator("#command").press("Enter")
    expect(page.locator("#termOut")).to_contain_text("pascal> help")
    page.locator("#termClose").click()
    settings(page, interface=MODERN, theme="Classic light", motion="System")
    expect(editor).to_have_value("preserved text")
    page.emulate_media(reduced_motion="reduce")
    assert (
        page.evaluate(
            "getComputedStyle(document.querySelector('#toolbar button')).transitionDuration"
        )
        == "0s"
    )
    print(
        "PASS live form, terminal input, right dock, light/dark and both reduced-motion settings."
    )
    palette(page, "Automation Studio")
    prompt = page.locator("article [name=prompt]")
    prompt.fill("draft workflow")
    settings(page, interface=CLASSIC)
    expect(prompt).to_have_value("draft workflow")
    settings(page, interface=MODERN)
    expect(prompt).to_have_value("draft workflow")
    page.reload()
    page.locator("[data-pinned]").wait_for()
    assert page.evaluate(
        "modern() && state.prefs.editorSize==='16' && state.prefs.fontSize==='15'"
    )
    expect(page.locator("[data-pinned] [data-id='ip.calculate']")).to_be_visible()
    page.locator("[data-pinned] [data-pin-tool='ip.calculate']").click()
    expect(page.locator("[data-pinned] [data-id='ip.calculate']")).to_have_count(0)
    palette(page, "AI")
    page.locator('article [data-name="Agent Builder"]').click(button="right")
    page.locator("#menu button").first.click()
    expect(page.locator("article [data-builder]")).to_contain_text("Agent Builder")
    print("PASS destination search, context menu routing and alternate shortcut hint.")
    palette(page, "SDK Documentation")
    expect(page.locator("[data-manual]")).to_contain_text("pascal.plugin/1")
    palette(page, "Durable Engine")
    expect(page.locator("article")).to_contain_text(
        "Durable Engine Integration Manager"
    )
    print(
        "PASS workflow draft continuity, reload, unpin, SDK guide and Durable navigation."
    )
    project = folder / "project"
    project.mkdir()
    (project / "sample.py").write_text("print(123)\n")
    palette(page, "Projects")
    page.locator("[data-register] [name=name]").fill("Switch fixture")
    page.locator("[data-register] [name=root]").fill(str(project))
    page.locator("[data-register] button.primary").click()
    expect(page.locator("article h1")).to_contain_text("Switch fixture", timeout=18000)
    assert page.evaluate("!state.project.profile.modifications")
    page.locator("[data-config]").click()
    page.locator("#dialog [name=modifications]").select_option("Enabled")
    page.get_by_role("button", name="Save project", exact=True).click()
    expect(page.locator("#dialog")).not_to_be_visible()
    assert page.evaluate("state.project.profile.modifications")
    prior = page.evaluate("[state.project.id, state.epoch]")
    palette(page, "Code Editor")
    page.locator("[data-tree]").get_by_text("sample.py", exact=False).first.click()
    code = page.locator("[data-editors] .cm-content").first
    expect(code).to_contain_text("print")
    expect(code).to_have_attribute("contenteditable", "true")
    code.click()
    page.keyboard.press("Control+End")
    page.keyboard.insert_text("# unsaved")
    settings(page, interface=CLASSIC)
    settings(page, "Experience", experience="Advanced")
    expect(code).to_contain_text("# unsaved")
    assert page.evaluate("[state.project.id, state.epoch]") == prior
    assert (project / "sample.py").read_text() == "print(123)\n"
    print(
        "PASS same project ID and epoch, unsaved editor buffer retained, source file unchanged."
    )


def main(binary):
    from pascal.desktop import Desktop, serve

    with tempfile.TemporaryDirectory() as tmp:
        os.environ["PASCAL_DATA_DIR"] = str(Path(tmp) / "profile")
        app = Desktop()
        app.dispatch("run", {"id": "hash.text", "args": {"text": "prior activity"}})
        server, url = serve(app)
        errors = []
        try:
            with sync_playwright() as pw:
                browser = pw.chromium.launch(
                    executable_path=binary, headless=True, args=["--disable-gpu"]
                )
                page = browser.new_page(viewport={"width": 1280, "height": 800})
                page.set_default_timeout(14000)
                page.on("pageerror", lambda err: errors.append(str(err)))
                page.goto(url)
                page.get_by_role("button", name="Use defaults", exact=True).click()
                try:
                    exercise(page, Path(tmp))
                    assert not errors, errors
                except Exception:
                    print("Page errors:", errors)
                    page.screenshot(path="build/phase13-interface-error.png")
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

"""Review a declared configuration, record a decision and export without probing a target."""

import argparse
import json
import os
import sys
import tempfile
from pathlib import Path

from interface_smoke import choose_interface, palette, settings
from playwright.sync_api import expect, sync_playwright
from pypdf import PdfReader

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))


def review_checks(page, folder=None):
    palette(page, "Security Overview")
    expect(page.locator("[data-review-overview]")).to_be_visible(timeout=20000)
    page.locator('[data-sec="go:auth"]').first.click()
    f = page.locator("[data-sec-form]")
    f.locator("[name=application]").fill("Review fixture marker")
    for key, value in dict(
        storage="Plaintext", mfa="Absent", session="Unprotected", rotation="No"
    ).items():
        f.locator(f"[name={key}]").select_option(value)
    f.locator("[data-sec-run]").click()
    result = page.locator("[data-sec-result]")
    expect(result).to_contain_text("Unsafe password storage design", timeout=20000)
    result.locator("[name=evidenceDecision]").first.select_option("Probable")
    result.locator('[data-sec^="verify:"]').first.click()
    approve = page.locator("#dialogBody").get_by_role(
        "button", name="Approve and run", exact=True
    )
    approve.click(timeout=20000)
    expect(result).to_contain_text("Decision history", timeout=20000)
    palette(page, "Assessment History")
    page.locator("article [name=verification]").select_option("Confirmed")
    expect(page.locator("[data-sec-list]")).to_contain_text("No matching")
    page.locator("article [name=verification]").select_option("Probable")
    expect(page.locator("[data-sec-list]")).to_contain_text(
        "Unsafe password storage design"
    )
    palette(page, "Security Reports")
    page.locator("[data-review-records] button").first.click()
    expect(result).to_contain_text("Review fixture marker", timeout=20000)
    if folder:
        result.locator("[name=exportSeverity]").select_option("High")
        for fmt in ("PDF", "JSON"):
            with page.expect_download(timeout=30000) as file:
                result.locator(f'[data-sec="brief:{fmt}"]').click()
                approve.click(timeout=20000)
            path = folder / ("review." + fmt.lower())
            file.value.save_as(path)
            if fmt == "PDF":
                text = " ".join(p.extract_text() for p in PdfReader(path).pages)
                assert "Executive summary" in text and "Probable" in text
            else:
                text = path.read_text(encoding="utf8")
                parsed = json.loads(text)
                assert (
                    parsed["included"] == 1
                    and parsed["findings"][0]["verification"] == "Probable"
                )
            assert "Review fixture marker" not in text
        print("PASS approved PDF and JSON browser downloads, severity and redaction.")
    palette(page, "Security Configuration")
    expect(page.locator("article")).to_contain_text("Not integrated")
    expect(page.locator("article")).to_contain_text("Sandbox execution")
    palette(page, "Security Overview")
    expect(page.locator("[data-review-records]")).to_contain_text(
        "Review fixture marker"
    )
    print(
        "PASS saved evidence, operator review, history filtering, reports and disabled execution state."
    )


def main(binary):
    from pascal.desktop import Desktop, serve

    with tempfile.TemporaryDirectory() as temp:
        tmp = Path(temp)
        os.environ["PASCAL_DATA_DIR"] = str(tmp / "controller")
        app = Desktop()
        server, url = serve(app)
        try:
            with sync_playwright() as pw:
                browser = pw.chromium.launch(
                    executable_path=binary, headless=True, args=["--disable-gpu"]
                )
                page = browser.new_page(viewport={"width": 1300, "height": 840})
                errors = []
                page.on("pageerror", lambda err: errors.append(str(err)))
                page.set_default_timeout(20000)
                page.goto(url)
                page.get_by_role("button", name="Use defaults", exact=True).click()
                try:
                    for modern in (False, True):
                        if modern:
                            palette(page, "Command Center")
                        choose_interface(page, modern)
                        review_checks(page, tmp)
                        page.screenshot(
                            path=str(ROOT / "build" / f"phase14-review-{modern}.png")
                        )
                    settings(page, "Experience", experience="Advanced")
                    palette(page, "Security Reports")
                    expect(page.locator("[data-review-records] button")).to_have_count(
                        2
                    )
                    assert not errors, errors
                except Exception:
                    page.screenshot(path=str(ROOT / "build/phase14-review-error.png"))
                    print("Page errors", errors)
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

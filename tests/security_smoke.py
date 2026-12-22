"""Same Security Laboratory controls in Chrome and packaged Windows WebView2."""

from playwright.sync_api import expect
from security_review_smoke import review_checks


def security_checks(page):
    page.evaluate("openPage('Security Laboratory')")
    lab = page.locator('article[data-page="Security Laboratory"]')
    expect(lab.locator("[data-sec-home] button")).to_have_count(10, timeout=20000)

    def click(key):
        target = lab.locator('[data-sec="' + key + '"]')
        if target.count() > 1:
            target = lab.locator('.switches [data-sec="' + key + '"]')
        target.click()

    def run():
        lab.locator("[data-sec-run]").click()

    def approve():
        dialog = page.locator("#dialogBody")
        dialog.get_by_role("button", name="Approve and run", exact=True).click(
            timeout=20000
        )

    output = lab.locator("[data-sec-result]")
    click("go:assess")
    lab.locator("[name=package]").fill("requests")
    lab.locator("[name=version]").fill("2.31.0")
    run()
    expect(output).to_contain_text("CVE-2024-35195", timeout=20000)
    output.locator('[name="triage"]').first.select_option("Acknowledged")
    output.locator('[data-sec^="status:"]').first.click()
    approve()
    expect(output).to_contain_text("Decision history", timeout=20000)
    click("go:history")
    lab.locator("[name=severity]").select_option("High")
    expect(lab.locator("[data-sec-list]")).to_contain_text("No matching findings")
    lab.locator("[name=severity]").select_option("Medium")
    lab.locator("[name=filter]").fill("35195")
    expect(lab.locator("[data-sec-list]")).to_contain_text("Acknowledged")
    lab.locator("[data-sec-list] button").first.click()
    expect(output).to_contain_text("Decision history")
    click("go:crypto")
    lab.locator("[name=text]").fill("abc")
    run()
    expect(output).to_contain_text("ba7816bf8f01cfea")
    expect(lab.locator("[name=text]")).to_have_value("")
    click("clear")
    expect(output).not_to_contain_text("ba7816bf8f01cfea")
    for key in (
        "web",
        "network",
        "files",
        "jwt",
        "auth",
        "forensics",
        "dependencies",
        "compare",
        "assess",
        "osv",
        "audit",
    ):
        click("go:" + key)
        expect(lab.locator("[data-sec-run]")).to_be_visible()
    run()
    approve()
    expect(output).to_contain_text("Windows read-only", timeout=40000)
    print(
        "Security Laboratory navigation, offline advisory, reviewed triage, search, severity, transient digest, Windows audit and scoped report passed."
    )
    review_checks(page)

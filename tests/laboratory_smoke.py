"""Exercise the real lab tab using either Chrome or packaged WebView2."""

from playwright.sync_api import expect


def laboratory_checks(page):
    page.evaluate("openPage('Network Laboratory')")
    lab = page.locator('article[data-page="Network Laboratory"]')
    expect(lab.locator("[data-lab-home] button")).to_have_count(12, timeout=20000)

    def select(key):
        lab.locator('[data-module="lab.' + key + '"]').click()

    def submit():
        lab.locator("[data-diagnose]").click()

    output = lab.locator("[data-evidence]")
    select("subnet")
    lab.locator('[name="address"]').fill("2001:db8::1/126")
    submit()
    expect(output).to_contain_text("2001:db8::3", timeout=20000)
    select("interfaces")
    submit()
    expect(output).to_contain_text("received", timeout=25000)
    select("routes")
    submit()
    expect(output).to_contain_text("lab.routes", timeout=25000)
    select("ping")
    lab.locator('[name="host"]').fill("127.0.0.1")
    lab.locator('[name="count"]').fill("1")
    submit()
    dialog = page.locator("#dialogBody")
    expect(dialog).to_contain_text("127.0.0.1", timeout=20000)
    dialog.get_by_role("button", name="Approve and run", exact=True).click()
    expect(output).to_contain_text("loss_percent", timeout=30000)
    select("history")
    lab.locator('[name="labFilter"]').fill("lab.subnet")
    lab.locator("[data-reports] button:visible").first.click()
    expect(output).to_contain_text("2001:db8::3")
    lab.locator('[name="labFilter"]').fill("")
    for key in (
        "dns",
        "sockets",
        "capture",
        "http",
        "tls",
        "discovery",
        "wifi",
        "topology",
    ):
        select(key)
        expect(lab.locator("[data-diagnose]")).to_be_visible()
    select("ping")
    lab.locator('[data-lab="speed"]').click()
    expect(lab.locator('[name="url"]')).to_be_visible()
    print(
        "Network Laboratory navigation, IPv6, Windows adapters, routes, reviewed loopback ping and scoped history passed."
    )

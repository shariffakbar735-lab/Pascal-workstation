"""Shared Chrome and native WebView2 checks against isolated project data."""

from pathlib import Path

from playwright.sync_api import expect


def infrastructure_checks(page, folder):
    file = Path(folder) / "switch.yaml"
    file.write_bytes(b"count: 1\r\n")
    page.locator("article").get_by_role(
        "button", name="Infrastructure Workspace", exact=True
    ).click()
    app = page.locator("article.infra")

    def click(op, value=""):
        sel = f'[data-infra="{op}"]'
        if value:
            sel += f'[data-value="{value}"]'
        app.locator(sel).first.click(timeout=15000)

    def approve():
        page.get_by_role("dialog").get_by_role("button", name="Approve and run").click(
            timeout=15000
        )

    try:
        expect(app.locator("[data-infra-nav] button")).to_have_count(10, timeout=15000)
        click("sample")
        approve()
        expect(app.locator("[data-output]")).to_contain_text(
            "cpu_percent", timeout=15000
        )
        for zone in (
            "Kubernetes",
            "AWS",
            "Servers",
            "SSH",
            "Database",
            "Deployments",
            "Monitoring",
            "Docker",
        ):
            click("zone", zone)
            expect(
                app.locator(
                    f'[data-infra-nav] [data-infra="zone"][data-value="{zone}"]'
                )
            ).to_have_class("primary", timeout=15000)
        app.locator('[name="newName"]').fill("fixture")
        app.locator('[name="envName"]').fill("Test")
        click("register")
        approve()
        expect(app.locator('[name="profile"]')).to_have_value("fixture", timeout=15000)
        click("zone", "Configuration")
        app.locator('[name="file"]').fill(file.name)
        click("execute")
        approve()
        editor = app.locator('[aria-label="YAML source"]')
        editor.click(timeout=15000)
        page.keyboard.press("Control+a")
        page.keyboard.type("count: 2")
        page.keyboard.press("Enter")
        click("preview")
        approve()
        expect(app.locator("[data-infra-result]")).to_contain_text(
            "+count: 2", timeout=15000
        )
        assert file.read_bytes() == b"count: 1\r\n"
        app.locator('[name="confirm"]').fill(
            "APPLY Save configuration switch.yaml @ Local / Local"
        )
        click("apply")
        approve()
        expect(app.locator("[data-output]")).to_contain_text("sha256", timeout=15000)
        assert file.read_bytes() == b"count: 2\r\n"
        click("zone", "Monitoring")
        expect(app.locator("[data-records]")).to_contain_text(
            "Save configuration", timeout=15000
        )
        app.locator('[name="search"]').fill("switch.yaml")
        expect(app.locator("[data-records]")).not_to_contain_text("Health")
        click("zone", "Dashboard")
        expect(app.locator("[data-resources]")).to_contain_text(
            "fixture", timeout=15000
        )
        page.screenshot(
            path=str(
                Path(__file__).resolve().parents[1] / "build" / "phase10-dashboard.png"
            )
        )
        print(
            "Infrastructure modules, health sample, registration, YAML diff and exact apply, CRLF, history and filtering passed.",
            flush=True,
        )
    except Exception:
        print(app.inner_text()[:2600], flush=True)
        raise
    page.locator("#toolbar").get_by_role("button", name="Projects", exact=True).click()

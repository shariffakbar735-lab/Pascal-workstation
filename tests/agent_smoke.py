"""Shared source-browser and native WebView2 agent checks, on disposable data."""

import hashlib

from playwright.sync_api import expect


def project_agent_review(page, filename):
    page.keyboard.press("Control+k")
    field = page.get_by_label("Find a tool or workspace")
    field.fill("Agent Manager")
    field.press("Enter")
    manager = page.locator("[data-manager]")
    manager.locator("[name=agent_id]").select_option(label="Research Agent · v1")
    expect(manager.locator(".facts")).to_contain_text("Research · ")
    manager.locator('[value="files.inspect"]').check()
    manager.get_by_role("button", name="Apply grants").click()
    expect(manager).to_contain_text("Available here · files.inspect")
    manager.get_by_role("button", name="Agent Monitor…").click()
    page.locator("[data-plan] [name=title]").fill("Read project document")
    page.locator("[data-plan] [name=path]").fill(filename)
    page.get_by_role("button", name="Plan objective").click()
    page.get_by_role("button", name="Start objective").click()
    page.locator("[data-graph]").get_by_role("button", name="Review…").click(
        timeout=20000
    )
    dialog = page.get_by_role("dialog")
    expect(dialog).to_contain_text("Research Agent")
    expect(dialog).to_contain_text(filename)
    expect(dialog).to_contain_text("Objective")
    dialog.get_by_role("button", name="Approve once").click()
    expect(page.locator("[data-graph]")).to_contain_text(
        "1 of 1 tasks completed", timeout=20000
    )
    page.locator("#toolbar").get_by_role("button", name="Projects", exact=True).click()
    print("Scoped Research Agent reviewed file inspection passed.")


def agent_checks(page):
    def button(text):
        return page.get_by_role("button", name=text, exact=True)

    def open_workspace(name):
        page.keyboard.press("Control+k")
        field = page.get_by_label("Find a tool or workspace")
        field.fill(name)
        field.press("Enter")
        expect(page.locator("article h1")).to_contain_text(name, timeout=15000)

    open_workspace("Agent Manager")
    button("New agent…").click()
    form = page.locator("[data-builder] form")
    form.locator("[name=name]").fill("Digest verifier")
    button("Validate and preview").click()
    expect(form.locator("[data-validation]")).to_contain_text("Digest verifier")
    button("Save agent").click()
    manager = page.locator("[data-manager]")
    expect(manager.locator("[name=agent_id] option:checked")).to_contain_text(
        "Digest verifier"
    )
    manager.locator('[value="hash.text"]').check()
    button("Apply grants").click()
    expect(manager).to_contain_text("Available here · hash.text")
    button("Limited test…").click()
    page.locator("dialog [name=text]").fill("Sample hash")
    button("Run limited test").click()
    expect(page.locator("[data-graph]")).to_contain_text(
        hashlib.sha256(b"Sample hash").hexdigest(), timeout=20000
    )
    button("Agent Manager…").click()
    for name, tool in [("System", "system.info"), ("Network", "network.interfaces")]:
        picker = manager.locator("[name=agent_id]")
        picker.select_option(label=name + " Agent · v1")
        expect(manager.locator(".facts")).to_contain_text(name + " · ")
        manager.locator('[value="' + tool + '"]').check()
        button("Apply grants").click()
        expect(manager).to_contain_text("Available here · " + tool)
    button("Agent Monitor…").click()
    page.locator("[data-plan] [name=title]").fill("Diagnose system and network")
    button("Plan objective").click()
    graph = page.locator("[data-graph]")
    expect(graph.locator("[data-assignment]")).to_have_count(2)
    button("Start objective").click()
    expect(graph).to_contain_text("2 of 2 tasks completed", timeout=20000)
    graph.locator("[data-assignment]").first.get_by_role(
        "button", name="Inspect", exact=True
    ).click()
    expect(page.locator("dialog")).to_contain_text("parent_run_id")
    page.locator('dialog [aria-label="Close dialog"]').click()
    print(
        "Custom Agent Builder, limited hash, System and Network grants, two-agent objective and linked results passed."
    )

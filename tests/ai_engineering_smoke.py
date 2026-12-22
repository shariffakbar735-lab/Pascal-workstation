"""Drive the actual UI with a synthetic loopback model. No paid requests."""

import argparse
import json
import os
import sys
import tempfile
import threading
from http.server import ThreadingHTTPServer
from pathlib import Path

from interface_smoke import choose_interface, palette
from playwright.sync_api import expect, sync_playwright

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))


def main(binary):
    from test_operations import Fixture

    from pascal import agents, assistant, projects
    from pascal.desktop import Desktop, serve

    with (
        tempfile.TemporaryDirectory() as tmp,
        ThreadingHTTPServer(("127.0.0.1", 0), Fixture) as model,
    ):
        model.requests = []
        threading.Thread(target=model.serve_forever, daemon=True).start()
        os.environ["PASCAL_DATA_DIR"] = str(Path(tmp) / "disposable")
        app = Desktop()
        root = Path(tmp) / "demo"
        root.mkdir()
        pid = projects.register(
            "Lab", str(root), dict(modifications=True, network=True)
        )["id"]
        with projects.use(pid):
            assistant.configure(
                "Local", "fixture", "http://127.0.0.1:%d/v1" % model.server_port, ""
            )
            for i in range(2):
                config = dict(agents.template(), name="Analyst " + str(i))
                tools = ["hash.text"]
                if i:
                    config.update(provider="Local", model="fixture")
                    tools.append("agent.model")
                agent = agents.manage("create", dict(config=config))
                agents.manage(
                    "grant", dict(id=agent["id"], version=agent["version"], tools=tools)
                )
        server, url = serve(app)
        try:
            with sync_playwright() as pw:
                browser = pw.chromium.launch(
                    executable_path=binary, headless=True, args=["--disable-gpu"]
                )
                page = browser.new_page(viewport={"width": 1280, "height": 860})
                page.set_default_timeout(17000)
                errors = []
                page.on("pageerror", lambda e: errors.append(str(e)))
                page.goto(url)
                page.get_by_role("button", name="Use defaults", exact=True).click()
                choose_interface(page, True)
                lab = page.locator('article[data-page="AI Engineering"]')

                def press(name, where=lab):
                    where.locator("[data-unit=" + name + "]").first.click()

                def approve():
                    page.locator("#dialogBody").get_by_role(
                        "button", name="Approve and run", exact=True
                    ).click()

                def tab(title):
                    lab.locator("[data-sections] button").get_by_text(
                        title, exact=True
                    ).click()

                try:
                    palette(page, "Operations")
                    ops = page.locator('article[data-page="Operations"]')
                    ops.locator("[data-sections] button").get_by_text(
                        "Backup and Restore", exact=True
                    ).click()
                    press("create", ops)
                    approve()
                    press("preview", ops)
                    approve()
                    expect(ops.locator("[data-preview]")).to_contain_text(
                        "verified", timeout=15000
                    )
                    ops.locator('[data-unit="restore"][data-value="Full"]').click()
                    approve()
                    expect(ops.locator("[data-feedback]")).to_contain_text(
                        "restored-", timeout=15000
                    )
                    print(
                        "PASS reviewed backup, preview and isolated staged restore",
                        flush=True,
                    )
                    palette(page, "Projects")
                    page.locator("[data-recent]").get_by_role(
                        "button", name="Open", exact=True
                    ).first.click()
                    expect(page.locator("article h1")).to_contain_text("Lab")
                    palette(page, "AI Engineering")
                    expect(lab).to_contain_text("fixture")
                    for i in (0, 1, 6, 5):
                        tab("Starters")
                        lab.locator(
                            '[data-unit="starter"][data-value="' + str(i) + '"]'
                        ).click()
                        expect(lab.locator("[name=name]")).to_have_value(
                            {
                                0: "Summary",
                                1: "Retrieval",
                                6: "Local summary",
                                5: "Colour extraction",
                            }[i]
                        )
                    lab.locator("[name=system]").fill(
                        "Respond with a JSON number object."
                    )
                    lab.locator("[name=cases]").fill(
                        json.dumps(
                            [
                                dict(vars={"input": "Two"}, expected={"n": 2}),
                                dict(vars={"input": "Again"}, expected={"n": 2}),
                            ]
                        )
                    )
                    press("save")
                    approve()
                    press("evaluate")
                    press("all")
                    approve()
                    approve()
                    expect(lab.locator("[data-trials] h2")).to_have_count(
                        2, timeout=18000
                    )
                    expect(lab.locator("[data-trials]")).to_contain_text("Pass")
                    assert len(model.requests) == 2
                    press("compare")
                    expect(lab.locator("[data-comparison]")).to_contain_text(
                        "Same dataset"
                    )
                    print(
                        "PASS four experiment starters, loopback fixture, two separately approved model requests and trial comparison",
                        flush=True,
                    )
                    for i in (4, 2, 3):
                        palette(page, "AI Engineering")
                        tab("Starters")
                        lab.locator(
                            '[data-unit="starter"][data-value="' + str(i) + '"]'
                        ).click()
                        if i == 4:
                            expect(lab.locator("[data-starter]")).to_contain_text(
                                "Open saved workflow"
                            )
                        else:
                            expect(page.locator("article h1")).to_contain_text(
                                "Agent Monitor"
                            )
                            expect(page.locator("[data-objectives]")).to_contain_text(
                                "Inspect a checksum"
                            )
                    assert len(model.requests) == 2
                    print(
                        "PASS supervised workflow starter save, single-agent and multi-agent starter plans without implicit model requests",
                        flush=True,
                    )
                    palette(page, "Operations")
                    press("agent", ops)
                    expect(page.locator("article")).to_contain_text(
                        "Operational Intelligence Agent"
                    )
                    print("PASS opt-in agent creation", flush=True)
                    assert not errors, errors
                except Exception:
                    print("Unexpected page errors", errors)
                    print(page.locator("article").inner_text()[:790])
                    page.screenshot(
                        path=str(ROOT / "build" / "phase16-model-error.png")
                    )
                    raise
                finally:
                    browser.close()
        finally:
            app.close()
            server.shutdown()
            server.server_close()
            model.shutdown()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--browser", required=True)
    main(parser.parse_args().browser)

"""Browser and packaged WebView2 checks using a loopback model fixture."""

import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from threading import Thread

from playwright.sync_api import expect


class Fixture(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def send(self, data):
        raw = json.dumps(data).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def do_GET(self):
        assert self.path == "/v1/models"
        self.send(dict(data=[dict(id="fixture-chat"), dict(id="fixture-embedding")]))

    def do_POST(self):
        assert self.path == "/v1/chat/completions"
        payload = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        assert payload["model"] == "fixture-chat"
        reply = json.dumps(
            dict(
                name="Generated draft",
                nodes=[
                    dict(
                        id="gate",
                        kind="approval",
                        args={"message": "Proceed with fixture?"},
                    ),
                    dict(
                        id="digest",
                        kind="hash.text",
                        args={"text": "$input"},
                        depends=["gate"],
                    ),
                ],
            )
        )
        self.send(dict(choices=[dict(message=dict(content=reply))]))


def studio_checks(page, screenshot=None):
    def click(name, scope=page):
        scope.get_by_role("button", name=name, exact=True).first.click(timeout=10000)

    def go(name):
        page.evaluate("n=>openPage(n)", name)

    article = page.locator("article")
    go("Getting Started Center")
    page.locator("article [name=search]").fill("vulnerability")
    expect(article).to_contain_text("Severity helps prioritize")
    go("Automation Studio")
    click("Help", article)
    expect(article).to_contain_text("Check Run after")
    go("Automation Studio")
    click("Templates", article)
    click("Use template", article)
    expect(article.locator(".st-node")).to_have_count(3)
    article.locator(".st-node").first.drag_to(
        article.locator(".st-canvas"), target_position={"x": 120, "y": 170}
    )
    assert (
        138
        <= article.locator(".st-node").first.evaluate("e=>parseInt(e.style.top)")
        <= 142
    )
    click("Save workflow", article)
    expect(article).to_contain_text("Saved version 1")
    if screenshot:
        page.screenshot(path=screenshot)
    click("Run workflow", article)
    click("Continue", page.get_by_role("dialog"))
    expect(article.locator("[data-timeline]")).to_contain_text(
        "completed · 3/3", timeout=25000
    )
    click("Versions", article)
    click("Duplicate", article)
    expect(article).to_contain_text("Save workflow")
    click("Workflow Home", article)
    go("AI Provider Setup Center")
    assert page.locator("article [name=key]").get_attribute("type") == "password"
    server = ThreadingHTTPServer(("127.0.0.1", 0), Fixture)
    Thread(target=server.serve_forever, daemon=True).start()
    try:
        article.locator("[name=kind]").select_option("Local")
        article.locator("[name=endpoint]").fill(
            f"http://127.0.0.1:{server.server_port}/v1"
        )
        click("Test connection & find models", article)
        expect(article).to_contain_text("Connection succeeded")
        article.locator("[name=available]").select_option("fixture-chat")
        click("Save & use for chat", article)
        expect(article).to_contain_text("Saved for")
        go("Automation Studio")
        click("Workflow Home", article)
        expect(article.locator("[data-studio=generate]")).to_be_visible()
        article.locator("[name=prompt]").fill("Calculate a digest after review")
        click("Generate draft", article)
        dialog = page.get_by_role("dialog")
        click("Discard", dialog)
        click("Approve and run", dialog)
        expect(article).to_contain_text("Validated draft", timeout=15000)
        click("Save workflow", article)
        expect(article).to_contain_text("Saved version 1")
        click("Run workflow", article)
        click("Continue", dialog)
        click("Review request", article)
        expect(dialog).to_contain_text("Proceed with fixture?")
        click("Approve once", dialog)
        expect(article.locator("[data-timeline]")).to_contain_text(
            "completed · 2/2", timeout=25000
        )
    finally:
        server.shutdown()
        server.server_close()
    print(
        "Studio drag, versions, execution, offline help, loopback model fixture, generated draft and signed reviews passed."
    )

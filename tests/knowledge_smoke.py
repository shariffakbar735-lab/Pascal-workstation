"""Shared checks for the source browser and packaged WebView2."""

import secrets
import tempfile
from pathlib import Path

import keyring
from playwright.sync_api import expect


def knowledge_checks(page, cli_run=None):
    box = page.locator("article")
    dialog = page.locator("#dialogBody")

    def press(text, root=box):
        root.get_by_role("button", name=text, exact=True).click(timeout=15000)

    def fill(key, text, root=dialog):
        root.locator("[name=" + key + "]").fill(text)

    with tempfile.TemporaryDirectory() as source:
        file = Path(source) / "guide.md"
        file.write_text("# Layout\ncobalt handbook <script>invalid()</script>")
        page.evaluate("openPage('Knowledge Home')")
        press("Collections")
        press("New collection…")
        fill("name", "Engineering notes")
        press("Save collection", dialog)
        expect(box).to_contain_text("Engineering notes")
        press("Knowledge Sources")
        press("Add source…")
        fill("location", str(file))
        press("Register source", dialog)
        press("Synchronize")
        expect(box).to_contain_text("1 files", timeout=20000)
        press("Inspect")
        expect(dialog).to_contain_text("guide.md")
        page.keyboard.press("Escape")
        press("Memory Manager")
        press("New memory…")
        fill("subject", "Visual convention")
        fill("content", "cobalt is the selected label")
        press("Save memory", dialog)
        expect(box).to_contain_text("Visual convention")
        press("Knowledge Search")
        fill("text", "cobalt", box)
        press("Search")
        hits = box.locator("[data-hits]")
        expect(hits).to_contain_text("handbook")
        expect(hits).to_contain_text("selected label")
        expect(hits.locator("script")).to_have_count(0)
        if cli_run:
            import json

            query = cli_run("knowledge.search", "--text", "cobalt")
            assert query.returncode == 0, query.stderr
            matches = json.loads(query.stdout)
            assert matches["count"] == 2 and "guide.md" in str(matches)
            check = cli_run("knowledge", "check")
            assert json.loads(check.stdout)["consistent"]
            print(
                "Packaged CLI retrieved the desktop document and memory and verified the FTS index."
            )
        expect(box).to_contain_text("Semantic and hybrid search unavailable")
        press("Memory Manager")
        press("Disable")
        expect(box).to_contain_text("disabled")
        press("Delete")
        press("Delete memory", dialog)
        expect(box).to_contain_text("No saved memories")
        press("Knowledge Sources")
        press("Remove")
        press("Remove source", dialog)
        expect(box).to_contain_text("No registered sources")
        assert file.read_text().startswith("# Layout")
    print(
        "Knowledge workspace passed for registration, indexing, citations, offline memory, escaped results, disable, deletion and original file preservation."
    )


def packaged_vault(page, pid, folder):
    service = "PASCAL/" + pid
    ref = "api.qualification"
    value = secrets.token_urlsafe(32)
    assert keyring.get_password(service, ref) is None
    try:
        page.evaluate(
            """v=>api("project_secret",{action:"store",name:"qualification",origin:"https://example.invalid",value:v})""",
            value,
        )
        assert keyring.get_password(service, ref) == value
        listing = page.evaluate('api("project_tokens")')
        assert value not in str(listing) and "qualification" in listing
        page.evaluate('api("project_secret",{action:"forget",name:"qualification"})')
        assert keyring.get_password(service, ref) is None
        for path in Path(folder).glob("workstation.sqlite3*"):
            assert value.encode() not in path.read_bytes()
    finally:
        if keyring.get_password(service, ref) is not None:
            keyring.delete_password(service, ref)
    print(
        "Packaged WinVault store, independent retrieval, reference list, deletion and SQLite scan passed."
    )

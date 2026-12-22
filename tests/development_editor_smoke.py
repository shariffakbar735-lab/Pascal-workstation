"""Load the staged offline editor, exercise the language extensions and document operations."""

import argparse
from pathlib import Path

from playwright.sync_api import sync_playwright


def check(browser, assets):
    samples = {
        "Python": "def answer():\n    return 42\n",
        "JavaScript": "const n = 42;",
        "TypeScript": "let n: number = 42;",
        "TSX": "const a = <div>ok</div>;",
        "C": "int main(void) { return 0; }",
        "C++": "int main() { return 0; }",
        "Rust": "fn main() { let n = 42; }",
        "Java": "class Answer { int x = 42; }",
        "C#": "class Answer { int x = 42; }",
        "Go": "package main\nfunc main(){var n int = 42}",
        "HTML": "<article>hi</article>",
        "CSS": "h1 { color: red }",
        "SQL": "SELECT 42 AS answer;",
        "JSON": '{"value":42}',
        "YAML": "value: 42",
        "Markdown": "# Hello\n\n**world**",
        "PowerShell": "$value = 42\nWrite-Output $value",
        "Bash": "#!/bin/bash\necho 'hello'",
    }
    with sync_playwright() as pw:
        session = pw.chromium.launch(
            executable_path=browser, headless=True, args=["--disable-gpu"]
        )
        page = session.new_page()
        errors = []
        page.on("pageerror", lambda err: errors.append(str(err)))
        page.set_content("<main></main>")
        page.add_script_tag(path=str(assets / "vendor/editor.js"))
        rows = page.evaluate(
            """samples=>{
          const parent=document.querySelector('main');
          const rows={};
          for(const language of PascalEditor.languages){
            const cm=PascalEditor.create(parent,samples[language],language);
            rows[language]=parent.querySelectorAll('.cm-line span').length;
            cm.destroy();
          }
          window.cm=PascalEditor.create(parent,samples.Python,'Python');
          return rows;
        }""",
            samples,
        )
        assert set(rows) == set(samples) and all(rows.values()), rows
        print(
            "Staged language modes with highlighted tokens",
            len(rows),
            ", ".join(rows),
            flush=True,
        )
        page.evaluate("cm.fold()")
        page.locator(".cm-foldPlaceholder").wait_for(timeout=5000)
        page.evaluate(
            "cm.unfold();cm.jump(2);cm.options({tab:'2',wrap:'On',size:'18'})"
        )
        assert page.evaluate("cm.selection().start") == 2
        assert page.evaluate("cm.view.state.tabSize") == 2
        page.evaluate("cm.replace('x=1\\ny=2');cm.focus()")
        assert page.evaluate("cm.text()") == "x=1\ny=2"
        page.keyboard.press("Control+z")
        assert page.evaluate("cm.text()") == samples["Python"]
        page.evaluate(
            """cm.destroy();window.cm=PascalEditor.create(document.querySelector('main'),'{}','JSON',{},undefined,undefined,true);cm.replace('changed');cm.focus()"""
        )
        page.keyboard.type("ignored")
        assert page.evaluate("cm.text()") == "{}"
        page.evaluate(
            """cm.destroy();window.cm=PascalEditor.create(document.querySelector('main'),'{','JSON')"""
        )
        page.locator(".cm-lintPoint-error, .cm-lintRange-error").first.wait_for(
            state="attached", timeout=5000
        )
        page.locator(".cm-lint-marker-error").first.wait_for(timeout=5000)
        assert not errors, errors
        session.close()
        print(
            "Folding, unfold, navigation, indent configuration, multiline editing, undo, read-only protection and JSON error markers passed."
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--browser", required=True)
    parser.add_argument("--assets", type=Path, required=True)
    args = parser.parse_args()
    check(args.browser, args.assets.resolve())

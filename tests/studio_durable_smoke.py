"""Test harness for a disposable PostgreSQL cluster and the real Durable checkout."""

import json
import os
import secrets
import socket
import subprocess
import sys
import tempfile
import time
from contextlib import contextmanager
from pathlib import Path
from uuid import uuid4

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))


def port():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def wait_for(read, match, limit=45):
    end = time.time() + limit
    last = None
    while time.time() < end:
        try:
            last = read()
            if match(last):
                return last
        except ConnectionError:
            pass
        time.sleep(0.25)
    raise AssertionError(str(last)[:1000])


@contextmanager
def runtime(folder, py, backend, upstream):
    user = "pascal_test"
    pwd = secrets.token_hex(20)
    secret = folder / "password"
    secret.write_text(pwd)
    pg = next(py.parents[1].rglob("pg_ctl.exe")).parent
    db, api, redis = port(), port(), port()
    env = dict(
        os.environ,
        ENABLE_LEGACY="0",
        TEMP=str(folder),
        TMP=str(folder),
        DATABASE_URL=f"postgresql+asyncpg://{user}:{pwd}@127.0.0.1:{db}/postgres",
        REDIS_URL=f"redis://127.0.0.1:{redis}/0",
        LEASE_SECONDS="4",
        POLL_SECONDS="0.2",
        HEARTBEAT_SECONDS="0.4",
    )
    args = dict(
        env=env,
        cwd=backend,
        stdin=subprocess.DEVNULL,
        creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
    )

    def run(*cmd):
        subprocess.run(cmd, **args, check=True, timeout=180)

    data = folder / "pgdata"
    run(
        pg / "initdb.exe",
        "-D",
        data,
        "-U",
        user,
        "--pwfile",
        secret,
        "--auth=scram-sha-256",
        "-E",
        "UTF8",
        "--locale=C",
    )
    secret.unlink()
    ctl = [pg / "pg_ctl.exe", "-D", data, "-w"]
    processes = {}
    with (folder / "services.log").open("wb") as log:

        def launch(name):
            cmd = {
                "worker": ["app.worker"],
                "api": [
                    "uvicorn",
                    "app.main:app",
                    "--host",
                    "127.0.0.1",
                    "--port",
                    str(api),
                ],
            }[name]
            processes[name] = subprocess.Popen(
                [py, "-m", *cmd], **args, stdout=log, stderr=log
            )

        def stop(name):
            p = processes.pop(name)
            p.kill()
            p.wait(10)

        run(*ctl, "-l", folder / "postgres.log", "-o", f"-h 127.0.0.1 -p {db}", "start")
        try:
            if upstream:
                # Upstream exercises its legacy routes in-process. Keep the
                # actual PASCAL integration server restricted to v1.
                env["ENABLE_LEGACY"] = "1"
                run(py, "-m", "tests.run")
                env["ENABLE_LEGACY"] = "0"
            run(py, "-m", "alembic", "upgrade", "head")
            launch("api")
            launch("worker")
            yield str(api), launch, stop
        except Exception:
            print(
                (folder / "services.log")
                .read_text(errors="replace")[-1800:]
                .replace(pwd, "[redacted]")
            )
            raise
        finally:
            for name in list(processes):
                stop(name)
            run(*ctl, "stop", "-m", "fast")


def verify(port, launch, stop):
    from unittest.mock import patch

    from pascal import durable, permissions, store, studio
    from pascal.desktop import Desktop

    app = Desktop()

    def execute(tool, **kw):
        data = dict(id="studio." + tool, args=dict(port=port, **kw))
        try:
            return app.dispatch("run", data)
        except permissions.PendingApproval as pending:
            ident = pending.approval_id
        view = app.dispatch("approval_inspect", dict(approval_id=ident))
        app.dispatch(
            "approval_decide",
            dict(
                approval_id=ident,
                decision="approved",
                review_token=view["review_token"],
            ),
        )
        return app.dispatch("run", dict(data, approval_id=ident))

    def submit(nodes, nonce, inputs=None):
        meta = studio.save(dict(name="Pascal test", mode="Durable", nodes=nodes))
        return execute(
            "durable",
            action="submit",
            flow=meta["flow"],
            version="1",
            text=json.dumps({"text": "study"} if inputs is None else inputs),
            nonce=nonce,
        )

    try:

        def ready():
            return wait_for(
                lambda: execute("health"),
                lambda h: h["compatible"] and h["service"]["workers"] == "healthy",
            )

        print("Ready", ready()["service"])
        nonce = uuid4().hex
        nodes = [
            dict(id="wait", kind="system.sleep", args={"seconds": 3}, delay=0),
            dict(
                id="upper",
                kind="text.transform",
                depends=["wait"],
                args={"mode": "upper"},
            ),
        ]
        real = durable.request
        dropped = []

        def lose_response(port, path, body=None):
            value = real(port, path, body)
            if path.endswith("/runs"):
                dropped.append(value["id"])
                raise ConnectionError("simulated lost response")
            return value

        try:
            with patch.object(durable, "request", lose_response):
                submit(nodes, nonce)
        except ConnectionError:
            assert dropped
        else:
            raise AssertionError("Fault not injected.")

        def act(action):
            return execute("durable", nonce=nonce, action=action)

        def check(status):
            return wait_for(
                lambda: execute("timeline", nonce=nonce),
                lambda t: t["run"]["status"] == status,
            )

        assert act("reconcile")["id"] == dropped[0]
        check("RUNNING")
        stop("worker")
        stop("api")
        try:
            execute("health")
        except ConnectionError:
            pass
        else:
            raise AssertionError("Service unexpectedly running.")
        assert studio.save(dict(name="Offline", nodes=[dict(id="local", kind="input")]))
        print(
            "Lost response reconciled to same run. Outage verified and local save succeeded."
        )
        launch("api")
        launch("worker")
        ready()
        final = check("COMPLETED")
        assert final["run"]["output_data"] == {"text": "STUDY"}, final
        assert final["attempts"]["total"] >= 3
        with store.db() as c:
            r = durable.receipt(c, port, nonce)
        path = "workflows/" + r["wid"] + "/runs"
        assert real(port, path, r["body"])["id"] == dropped[0]
        try:
            real(port, path, dict(r["body"], input_data={}))
        except ValueError as e:
            assert "409" in str(e)
        else:
            raise AssertionError("Conflicting key accepted.")
        print(
            "API and worker hard restart, lease recovery, timeline, output, duplicate suppression and conflicting key verified."
        )
        nonce = uuid4().hex
        submit(
            [
                dict(
                    id="fail",
                    kind="system.random_failure",
                    args={"probability": 1, "until_attempt": 1},
                    attempts=1,
                    delay=0,
                )
            ],
            nonce,
        )
        check("FAILED")
        act("retry")
        check("COMPLETED")
        print("Failed task and reviewed retry succeeded.")
        nonce = uuid4().hex
        # Keep the job active until the reviewed controls arrive, even on a busy host.
        submit(
            [dict(id="hold", kind="system.sleep", args={"seconds": 45}, timeout=90)],
            nonce,
        )
        act("pause")
        check("PAUSED")
        act("resume")
        act("cancel")
        check("CANCELLED")
        print("Reviewed pause, resume and cancel verified.")
        # Exercise explicit chaining, intentional original input, and a failed
        # producer against the real worker. A dependency alone selects no data.
        chain = [
            {"id": "trim", "kind": "text.transform", "args": {"mode": "strip"}},
            {
                "id": "caps",
                "kind": "text.transform",
                "args": {"mode": "upper", "source": "trim"},
                "depends": ["trim"],
            },
            {
                "id": "wrap",
                "kind": "text.concatenate",
                "args": {"prefix": "[", "suffix": "]", "source": "caps"},
                "depends": ["caps"],
            },
        ]
        raw = {"text": "  sTuDy  "}
        nonce = uuid4().hex
        submit(chain, nonce, raw)
        result = check("COMPLETED")
        outputs = [{"text": "sTuDy"}, {"text": "STUDY"}, {"text": "[STUDY]"}]
        assert [s["output_data"] for s in result["steps"]] == outputs
        assert result["steps"][2]["input_data"]["previous_outputs"] == {
            "trim": outputs[0],
            "caps": outputs[1],
        }
        assert result["run"]["output_data"] == outputs[-1]
        legacy = [
            chain[0],
            {
                "id": "wrap",
                "kind": "text.concatenate",
                "args": {"suffix": "!"},
                "depends": ["trim"],
            },
        ]
        nonce = uuid4().hex
        submit(legacy, nonce, raw)
        assert check("COMPLETED")["run"]["output_data"] == {"text": raw["text"] + "!"}
        nonce = uuid4().hex
        submit(chain, nonce, {"text": 17})
        failed = check("FAILED")
        assert failed["run"]["output_data"] is None
        assert failed["steps"][0]["status"] == "FAILED"
        assert all(
            s["attempt_count"] == 0 and s["output_data"] is None
            for s in failed["steps"][1:]
        )
        print(
            "Three-step propagation, legacy workflow input and failed producer blocking downstream steps passed."
        )
        if "--browser" in sys.argv:
            browser_check(app, port, sys.argv[sys.argv.index("--browser") + 1])
    finally:
        app.close()


def template_check(page, port):
    """Run the bundled template through the real Studio UI in Chrome or WebView2."""
    from playwright.sync_api import expect

    def click(name):
        page.get_by_role("button", name=name, exact=True).first.click(timeout=15000)

    def studio(action, **data):
        return page.evaluate("d => api('studio', d)", dict(action=action, **data))

    page.evaluate("openPage('Automation Studio')")
    click("Durable Engine")
    page.locator("article [name=port]").fill(port)
    click("Check connection")
    expect(page.locator("[data-health]")).to_contain_text("0.1.0", timeout=20000)
    click("Templates")
    page.locator(".st-row").filter(has_text="Durable text processing").locator(
        "button"
    ).click()
    # Uppercase input would also pass if the last step reused workflow_input.
    original = {"text": "pAsCaL"}
    page.locator("article [name=text]").fill(json.dumps(original))
    click("Save workflow")
    expect(page.locator(".st-msg")).to_contain_text("Saved version 1")
    click("Submit to Durable")
    click("Continue")
    click("Approve and run")
    expect(page.locator("[data-timeline] h3")).to_have_text("COMPLETED", timeout=45000)
    entry = studio("list")["history"][0]
    timeline = page.evaluate(
        "args => api('run', {id:'studio.timeline',args})",
        {"port": port, "nonce": entry["nonce"]},
    )
    run = timeline["run"]
    assert run["id"] == entry["reference"] and run["input_data"] == original
    transformed = {"text": original["text"].upper()}
    expected = {"text": transformed["text"] + "!"}
    assert run["output_data"] == expected, (run["output_data"], expected)
    expect(page.locator("[data-timeline]")).to_contain_text("PASCAL!")
    first, second = timeline["steps"]
    assert [first["key"], second["key"]] == ["format", "report"]
    assert first["input_data"] == {"workflow_input": original, "previous_outputs": {}}
    assert first["output_data"] == transformed
    assert second["input_data"]["previous_outputs"] == {"format": transformed}
    assert second["output_data"] == expected
    saved = studio("load", flow=entry["flow"], version=entry["version"])
    example = json.loads(
        (ROOT / "docs/PHASE-11-DURABLE-EXAMPLE.json").read_text(encoding="utf-8")
    )
    assert studio("validate", doc=saved) == studio("validate", doc=example)
    page.locator("article [data-studio=tab]").filter(has_text="History").first.click()
    # The previous monitor already contains this ID. Wait for the History
    # row before switching tabs so Studio has finished refreshing the list.
    expect(page.locator("article .st-row").filter(has_text=run["id"])).to_have_count(1)
    click("Workflow Home")
    # Round-trip the saved template (including layout), not a hand-built fixture.
    content = json.dumps(saved)
    page.locator("[data-importfile]").set_input_files(
        {
            "name": "workflow.json",
            "mimeType": "application/json",
            "buffer": content.encode(),
        }
    )
    expect(page.locator("article [name=import]")).to_have_value(content)
    click("Validate & open")
    expect(page.locator(".st-msg")).to_contain_text("Validated draft")
    click("Save workflow")
    expect(page.locator(".st-msg")).to_contain_text("Saved version 1")
    imported = studio("list")["versions"][0]
    assert imported["flow"] != entry["flow"]
    assert studio("load", flow=imported["flow"], version=imported["version"]) == saved
    print(
        "Bundled template, signed execution, history, validated example and reimport passed:",
        run["id"],
        original,
        transformed,
        expected,
    )
    return entry


def browser_check(app, port, binary):
    from playwright.sync_api import expect, sync_playwright

    from pascal.desktop import serve

    server, url = serve(app)
    try:
        with sync_playwright() as pw:
            browser = pw.chromium.launch(
                executable_path=binary, headless=True, args=["--disable-gpu"]
            )
            page = browser.new_page(viewport={"width": 1300, "height": 850})
            errors = []
            page.on("pageerror", lambda e: errors.append(str(e)))

            page.goto(url)
            page.get_by_role("button", name="Use defaults", exact=True).click()
            expect(page.get_by_role("dialog")).to_have_count(0)
            template_check(page, port)
            assert not errors, errors
            browser.close()
            print(
                "Chrome -> signed Studio submission -> Durable API -> PostgreSQL worker -> completed live timeline passed."
            )
    finally:
        server.shutdown()
        server.server_close()


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        os.environ["PASCAL_DATA_DIR"] = str(root / "pascal")
        with runtime(
            root,
            Path(sys.argv[1]),
            ROOT / "build/durable11/backend",
            "--upstream" in sys.argv,
        ) as services:
            if "--prepare" not in sys.argv:
                verify(*services)

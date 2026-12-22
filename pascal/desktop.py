import hmac
import json
import mimetypes
import secrets
import threading
import time
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from . import (
    VERSION,
    agents,
    assistant,
    automation,
    cli,
    host,
    jobs,
    lifecycle,
    orchestration,
    permissions,
    presentation,
    projects,
    store,
)
from .engine import ExecutionRequest, catalog, execute, execute_interactive
from .native import NativeSession

ASSETS = Path(__file__).parent / "ui"
DOC_KINDS = {
    "workflow",
    "script",
    "snippet",
    "request",
    "plugin",
    "repository",
    "database",
}


class Desktop:
    def __init__(self):
        startup = time.perf_counter()
        store.initialize()
        self.token = secrets.token_urlsafe(32)
        self.session_id = secrets.token_hex(12)
        self.jobs = jobs.Jobs(self.session_id)
        self.scheduler = None
        self.reviewer = permissions.Reviewer("GUI")
        self.window = None
        self.shell = None
        self.shell_lock = threading.Lock()
        self.stop = threading.Event()
        self.coordinator = orchestration.Coordinator(self.jobs, self.stop)
        self.plans = {}
        self.plan_lock = threading.Lock()
        self.selection_lock = threading.RLock()
        self.project_id = ""
        self.epoch = 0
        from .transport import Controller

        self.listener = Controller()
        cli.operations.RUNTIME["startup"] = round(
            (time.perf_counter() - startup) * 1000, 2
        )

    def state(self):
        tools = catalog()
        deps = host.dependencies()
        return {
            "project": projects.get(store.scope.get()) if store.scope.get() else None,
            "epoch": self.epoch,
            "version": VERSION,
            "tools": tools,
            "unavailable": presentation.unavailable(tools, deps),
            "pins": presentation.pins(),
            "projects": projects.recent(),
            "extensionPanels": cli.extensions.catalog(cli.extensions.read())["panels"],
            "prefs": presentation.preferences(store.prefs()),
            "system": host.system_info(),
            "deps": deps,
            "history": store.history(),
            "provider": store.items("ai").get("provider"),
            "docs": {k: store.items(k) for k in DOC_KINDS},
            "schedules": automation.schedules(),
            "storage": str(store.data_dir()),
            "native": bool(self.window),
            "interfaces": host.interfaces(),
        }

    def dispatch(self, op, d, *, epoch=None):
        start = time.perf_counter()
        token = lifecycle.owner_session.set(self.session_id)
        stopping = lifecycle.owner_stop.set(self.stop)
        try:
            if self.stop.is_set():
                raise RuntimeError("Workstation is closing.")
            with self.selection_lock:
                if (
                    epoch is not None
                    and epoch != self.epoch
                    and not (op == "state" and epoch == -1)
                ):
                    raise PermissionError(
                        "Project selection changed. Reload the workstation."
                    )
                if op == "project_switch":
                    projects.operator()
                    pid = d["id"]
                    if not isinstance(pid, str):
                        raise ValueError("Choose a project or Global mode.")
                    with self.shell_lock:
                        if self.shell and not self.shell.closed:
                            raise PermissionError(
                                "Close the native shell before switching projects."
                            )
                        if pid:
                            projects.opened(pid)
                        self.project_id = pid
                        self.epoch += 1
                    with self.plan_lock:
                        self.plans.clear()
                    return {"epoch": self.epoch}
                pid = self.project_id
                if op == "state":
                    if pid:
                        try:
                            projects.get(pid)
                        except PermissionError:
                            self.project_id = ""
                            self.epoch += 1
                    with projects.use(self.project_id):
                        return self.state()
            with projects.use(pid):
                return self._dispatch(op, d)
        finally:
            cli.operations.RUNTIME.update(
                native=bool(self.window),
                thread=self.scheduler,
                duration=round((time.perf_counter() - start) * 1000, 2),
            )
            lifecycle.owner_stop.reset(stopping)
            lifecycle.owner_session.reset(token)

    def _dispatch(self, op, d):
        # Caller, session and reviewer authority come from this authenticated
        # transport. No caller identity or granted status comes from the payload.
        def interactive(tool, values, handler):
            request = ExecutionRequest(
                tool,
                values,
                "GUI",
                approval_id=d.get("approval_id"),
                session=self.session_id,
            )
            return execute_interactive(request, handler)

        if op == "debug_control":
            from . import dev_debug

            return dev_debug.control(self.session_id, d["run_id"], d["command"])
        if op == "capture_control":
            from . import packets

            return packets.control(self.session_id, d["run_id"], d["command"])
        if op == "machines":
            from . import machines

            projects.operator()
            action = d["action"]
            if action == "start":
                return self.listener.start(d["host"], int(d["port"]), d.get("bind"))
            if action == "stop" and not store.scope.get():
                self.listener.close()
                return True
            result = machines.manage(action, d)
            if action == "home":
                result.update(self.listener.describe())
            return result
        if op == "knowledge":
            from . import knowledge

            return knowledge.manage(d["action"], d)
        if op == "studio":
            from . import studio

            return studio.manage(self.coordinator, d)
        if op == "extensions":
            from . import extensions

            return extensions.inspect(d)
        if op == "providers":
            from . import providers

            return providers.manage(d)
        if op == "agents":
            return agents.manage(d["action"], d)
        if op == "objectives":
            return self.coordinator.handle(d)
        if op == "project":
            return projects.management(d["action"], d)
        if op == "project_list":
            return projects.recent()
        if op == "project_secret":
            return projects.secret(
                d["action"], d["name"], d.get("origin", ""), d.get("value", "")
            )
        if op == "project_tokens" and store.scope.get():
            return {
                k[4:]: v["origin"]
                for k, v in store.items("credentials").items()
                if k.startswith("api.")
            }
        if op == "project_reference" and store.scope.get():
            p = projects.get(store.scope.get())
            if d["path"] not in p["profile"]["references"]:
                raise PermissionError("Choose a pinned project path.")
            return (
                "files.list"
                if projects.resolve(d["path"], p).is_dir()
                else "files.inspect"
            )
        if op == "submit_run":
            req = ExecutionRequest(
                d["id"],
                d.get("args", {}),
                "GUI",
                session=self.session_id,
                approval_id=d.get("approval_id"),
                timeout=d.get("timeout"),
                idempotency_key=d.get("idempotency_key"),
            )
            return self.jobs.submit(req)
        if op == "run_result":
            return self.jobs.result(d["run_id"])
        if op == "runs":
            rows = lifecycle.runs()
            with self.jobs.lock:
                for row in rows:
                    row["can_retry"] = row["run_id"] in self.jobs.retries
            return rows
        if op == "run_events":
            return lifecycle.events(d["run_id"], d.get("after", 0))
        if op == "run_show":
            return lifecycle.runs(d["run_id"])
        if op == "run_cancel":
            return lifecycle.cancel(d["run_id"])
        if op == "run_retry":
            return self.jobs.retry(d["run_id"])
        if op == "run_reconcile":
            return lifecycle.reconcile(d["run_id"], d["outcome"])
        if op == "execution_limits":
            if d:
                if store.scope.get():
                    raise PermissionError("Change shared worker limits in Global mode.")
                store.update_profile({"execution": lifecycle.validate_limits(d)})
            return lifecycle.limits()
        if op == "approvals":
            return self.reviewer.history()
        if op == "approval_inspect":
            return self.reviewer.inspect(d["approval_id"])
        if op == "approval_decide":
            return self.reviewer.decide(
                d["approval_id"], d["decision"], d.get("review_token")
            )
        if op == "overview":
            return presentation.overview(self.reviewer)
        if op == "pin_tool":
            return presentation.pins(d)
        if op == "sdk_manual":
            return presentation.sdk_manual()
        if op == "metrics":
            return host.metrics()
        if op == "history":
            return store.history()
        if op == "run":
            return execute(
                d["id"],
                d.get("args", {}),
                "GUI",
                approval_id=d.get("approval_id"),
                session=self.session_id,
            )
        if op == "terminal":
            return cli.console_line(d["line"], session=self.session_id)
        if op == "prefs":
            if store.scope.get() and {"modifications", "network", "history"} & set(d):
                raise PermissionError(
                    "Use project settings for access. Global preferences require Global mode."
                )
            allowed = {
                "theme",
                "accent",
                "font",
                "mode",
                "level",
                "setup",
                "history",
                "network",
                "modifications",
                "sidebar",
                "terminalSize",
                "terminalFont",
                "density",
                "shortcuts",
            }
            if (
                not isinstance(d, dict)
                or set(d) - allowed - presentation.CHOICES.keys()
            ):
                raise ValueError("Unknown preference.")
            return presentation.update(d)
        if op == "clear_history":

            def clear():
                with store.db() as c:
                    c.execute(
                        "DELETE FROM activity WHERE project_id=?", (store.scope.get(),)
                    )
                    from . import security

                    c.execute(
                        "DELETE FROM infra_reports WHERE owner=? AND project=? AND machine=?",
                        security.scope(),
                    )
                    c.execute(
                        "DELETE FROM dev_reports WHERE owner=? AND project=? AND machine=?",
                        security.scope(),
                    )

                    c.execute(
                        "DELETE FROM security_assessments WHERE owner=? AND project=? AND machine=?",
                        security.scope(),
                    )
                    c.execute(
                        "DELETE FROM network_reports WHERE project=? AND owner=?",
                        (store.scope.get(), permissions.local_identity()),
                    )
                return {}

            interactive("history.clear", {}, clear)
            return []
        if op in ("save", "remove"):
            kind, name = d["kind"], d["name"]
            if kind not in DOC_KINDS:
                raise ValueError("Unsupported document type.")
            if op == "remove":
                store.remove(kind, name)
            else:
                value = d["value"]
                if store.scope.get() and kind in {"repository", "database"}:
                    value = str(projects.resolve(value))
                if kind == "workflow":
                    automation.validate_steps(value)
                elif kind == "script":
                    automation.script_steps(value)
                elif kind == "plugin":
                    automation.validate_plugin(value)
                    name = value["id"]
                elif kind == "request":
                    value = dict(value)
                    value.pop("token", None)
                    value["headers"] = "\n".join(
                        line
                        for line in value.get("headers", "").splitlines()
                        if line.partition(":")[0].strip().lower()
                        not in (
                            "authorization",
                            "proxy-authorization",
                            "cookie",
                            "x-api-key",
                        )
                    )
                store.save(kind, name, value)
            return store.items(kind)
        if op == "schedule":
            automation.schedule(d["name"], d["recipe"], d["seconds"], d.get("text", ""))
            return automation.schedules()
        if op == "schedule_edit":
            with store.db() as c:
                if d.get("delete"):
                    c.execute(
                        "DELETE FROM schedules WHERE name=? AND project_id=?",
                        (d["name"], store.scope.get()),
                    )
                else:
                    c.execute(
                        "UPDATE schedules SET enabled=?,due=?+seconds WHERE name=? AND project_id=?",
                        (
                            int(bool(d["enabled"])),
                            time.time(),
                            d["name"],
                            store.scope.get(),
                        ),
                    )
            return automation.schedules()
        if op == "provider":
            return assistant.configure(
                d["kind"], d["model"], d.get("endpoint", ""), d.get("key", "")
            )
        if op == "disconnect":
            assistant.disconnect()
            return {}
        if op == "ai":
            response = assistant.respond(d["message"], d.get("operator", False))
            if "steps" in response:
                ticket = secrets.token_urlsafe(20)
                with self.plan_lock:
                    key = (store.scope.get(), ticket) if store.scope.get() else ticket
                    self.plans = {key: response["steps"]}
                response["ticket"] = ticket
            return response
        if op == "ai_run":
            with self.plan_lock:
                ticket = d.get("ticket", "")
                key = (store.scope.get(), ticket) if store.scope.get() else ticket
                steps = self.plans.get(key)
            if not steps:
                raise ValueError("Generate a new plan before running it.")

            def run(plan):
                with self.plan_lock:
                    if self.plans.pop(key, None) is not steps:
                        raise PermissionError("This plan is no longer current.")
                return automation.run_snapshot(plan, self.session_id)

            snapshot = automation.snapshot_plan(steps)
            snapshot["ticket"] = d["ticket"]
            return interactive(
                "ai.plan", {"plan": json.dumps(snapshot, sort_keys=True)}, run
            )
        if op == "shell_open":

            def open_shell():
                with self.shell_lock:
                    if self.project_id:
                        raise PermissionError(
                            "Native shells are available only in Global mode."
                        )
                    if self.shell and self.shell.closed:
                        self.shell.close()
                        self.shell = None
                    if not self.shell:
                        self.shell = NativeSession()
                return {}

            return interactive("shell.open", {}, open_shell)
        if op.startswith("shell_"):
            if store.scope.get():
                raise PermissionError("Use the scoped PASCAL terminal in a project.")
            with self.shell_lock:
                if not self.shell:
                    raise ValueError("Open a native shell first.")
                if op == "shell_poll":
                    return self.shell.poll()
                if op == "shell_write":
                    permissions.check_access({"system.modify"})
                    self.shell.write(d["text"])
                elif op == "shell_resize":
                    self.shell.resize(d["rows"], d["cols"])
                elif op == "shell_close":
                    self.shell.close()
                    self.shell = None
                else:
                    raise ValueError("Unknown terminal operation.")
                return {}
        if op in {"install_guide", "provider_guide"}:
            from . import providers

            if op == "provider_guide":
                url = providers.CATALOG[d["kind"]][1 if d.get("keys") else 2]
                if not url:
                    raise ValueError("This provider has no predefined dashboard.")
            else:
                url = host.DEPS[d["binary"]][2]

            def open_guide(url):
                webbrowser.open(url)
                return {}

            return interactive("environment.guide", {"url": url}, open_guide)
        if op == "browse" and self.window:
            import webview

            mode = {
                "folder": webview.FileDialog.FOLDER,
                "file": webview.FileDialog.OPEN,
            }[d["mode"]]
            paths = self.window.create_file_dialog(mode, allow_multiple=False)
            if paths and store.scope.get():
                return str(projects.resolve(paths[0]))
            return paths[0] if paths else ""
        if op == "export" and self.window:
            packet = d.get("capture")
            brief = d.get("brief")
            if brief is not None:
                if (
                    packet
                    or not isinstance(brief, dict)
                    or set(brief) != {"report", "revision", "format", "severity"}
                ):
                    raise ValueError("Invalid security report selection.")
                export_tool = "files.brief"
            else:
                export_tool = "files.pcap" if packet else "files.export"
            if d.get("approval_id") is None:
                import webview

                paths = self.window.create_file_dialog(
                    webview.FileDialog.SAVE, save_filename=Path(d["name"]).name
                )
                if not paths:
                    return {"saved": False}
                p = paths if isinstance(paths, str) else paths[0]
            else:
                # Retry only the original selection. Never accept a client path.
                view = self.reviewer.inspect(d["approval_id"])
                if view["tool_id"] != export_tool:
                    raise PermissionError("This approval is for another operation.")
                p = view["target"]

            if brief is not None:
                from . import security_reports

                return interactive(
                    export_tool, {"destination": p, **brief}, security_reports.save_new
                )

            def export(destination, text):
                if packet:
                    from . import lab, packets

                    if Path(destination).suffix.lower() != ".pcap":
                        raise ValueError("Choose a .pcap destination.")
                    with store.db() as c:
                        report = lab.read(c, text)
                    if report["operation"] != "lab.capture":
                        raise PermissionError("Choose a packet capture.")
                    Path(destination).write_bytes(
                        packets.pcap(report["measurements"]["rows"])
                    )
                else:
                    Path(destination).write_text(text, encoding="utf-8")
                return {"saved": True}

            return interactive(
                export_tool, {"destination": p, "text": packet or d["text"]}, export
            )
        raise ValueError("Unknown workstation operation.")

    def close(self):
        self.stop.set()
        pending = self.coordinator.shutdown()
        self.jobs.close()
        self.coordinator.drain(pending)
        self.listener.close()
        if self.scheduler:
            self.scheduler.join(timeout=2)
        if self.shell:
            self.shell.close()


def serve(desktop):
    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass

        def send_data(self, code, data, content_type):
            self.send_response(code)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(data)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header("Referrer-Policy", "no-referrer")
            self.send_header(
                "Content-Security-Policy",
                "default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; connect-src 'self'; object-src 'none'; base-uri 'none'; frame-ancestors 'none'",
            )
            self.end_headers()
            try:
                self.wfile.write(data)
            except (BrokenPipeError, ConnectionError):
                pass

        def valid_host(self):
            return self.headers.get("Host") == f"127.0.0.1:{self.server.server_port}"

        def do_GET(self):
            if not self.valid_host():
                self.send_error(403)
                return
            path = self.path.partition("?")[0].strip("/") or "index.html"
            p = (ASSETS / path).resolve()
            if not p.is_relative_to(ASSETS.resolve()) or not p.is_file():
                self.send_error(404)
                return
            self.send_data(
                200,
                p.read_bytes(),
                mimetypes.guess_type(p.name)[0] or "application/octet-stream",
            )

        def do_POST(self):
            origin = self.headers.get("Origin")
            if (
                not self.valid_host()
                or (origin and origin != "http://" + self.headers["Host"])
                or not hmac.compare_digest(
                    self.headers.get("X-Pascal-Session", ""), desktop.token
                )
                or self.path != "/api"
            ):
                self.send_error(403)
                return
            try:
                size = int(self.headers.get("Content-Length", "0"))
                if not 0 < size <= 2000000:
                    raise ValueError("Request exceeds the workstation limit.")
                payload = json.loads(self.rfile.read(size))
                value = desktop.dispatch(
                    payload["op"],
                    payload.get("data", {}),
                    epoch=payload.get("epoch", -1 if payload["op"] == "state" else 0),
                )
                response = {"ok": True, "result": value}
            except permissions.PendingApproval as pending:
                response = {"ok": False, **pending.response()}
            except Exception as exc:
                from .dev_process import CommandFailure

                response = {"ok": False, "error": str(exc) or type(exc).__name__}
                if isinstance(exc, CommandFailure):
                    response["result"] = exc.result
            self.send_data(
                200,
                json.dumps(response, ensure_ascii=True, allow_nan=False).encode(),
                "application/json",
            )

    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    desktop.scheduler = threading.Thread(
        target=automation.scheduler,
        args=(
            desktop.stop,
            desktop.session_id,
            desktop.jobs.clean,
            desktop.coordinator,
        ),
        daemon=True,
    )
    desktop.scheduler.start()
    return server, f"http://127.0.0.1:{server.server_port}/#{desktop.token}"


def launch(browser=False):
    try:
        return _launch(browser)
    except Exception:
        try:
            store.record(
                "session.startup", "Desktop", False, 0, error_code="startup_failure"
            )
        except Exception:
            pass
        raise


def _launch(browser):
    app = Desktop()
    server, url = serve(app)
    store.record("session.open", "Desktop", True, 0)
    try:
        if browser:
            webbrowser.open(url)
            app.stop.wait()
        else:
            import webview

            app.window = webview.create_window(
                "PASCAL Workstation",
                url,
                width=1350,
                height=880,
                min_size=(780, 560),
                background_color="#d4d0c8",
            )
            webview.start(private_mode=True)
    except KeyboardInterrupt:
        pass
    finally:
        app.close()
        server.shutdown()
        server.server_close()

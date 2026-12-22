# 32 API and Component Reference

[Handbook](README.md) · [Previous](31-SOURCE-FILE-INDEX.md) · [Next](33-VERIFICATION-AND-LIMITATIONS.md)

[SOURCE VERIFIED] The desktop exposes static GET assets and a single POST /api endpoint. See [pascal/desktop.py L588](../../pascal/desktop.py#L588) and [pascal/desktop.py L603](../../pascal/desktop.py#L603). A JSON request contains op, data and epoch. The session header is mandatory. Initial state carries epoch -1. The server compares Host and any supplied Origin. A bad transport credential returns HTTP 403. Application success is HTTP 200 with ok true and result. A caught failure returns ok false with error or structured approval metadata. A failed command can attach result. The first request below is representative after boot in epoch zero. Use the authenticated UI, never copy the session into a script.


```json
{"op":"submit_run","data":{"id":"hash.text","args":{"text":"sample"}},"epoch":0}
```

[I Tool Catalogue](appendices/I-TOOL-CATALOGUE.md) · [H Symbols](appendices/H-SYMBOLS.md) · [J Ui Bindings](appendices/J-UI-BINDINGS.md) · [K Service Contracts](appendices/K-SERVICE-CONTRACTS.md)


## agents

[SOURCE VERIFIED] [pascal/desktop.py L196-L197](../../pascal/desktop.py#L196-L197) · Manager-specific action and scope. Delegated runs have additional engine checks.

Data fields read here — action. Complete forwarded objects are validated in the called service. UI references — [agents.js](../../pascal/ui/agents.js), [knowledge.js](../../pascal/ui/knowledge.js), [projects.js](../../pascal/ui/projects.js). Test string matches — [operations_upgrade.py](../../tests/operations_upgrade.py), [presentation_distribution_smoke.py](../../tests/presentation_distribution_smoke.py), [test_agents.py](../../tests/test_agents.py), [test_extensions.py](../../tests/test_extensions.py), [test_lifecycle.py](../../tests/test_lifecycle.py), [test_projects.py](../../tests/test_projects.py), [windows_package_smoke.py](../../tests/windows_package_smoke.py).

```python
return agents.manage(d["action"], d)
```


## ai

[SOURCE VERIFIED] [pascal/desktop.py L404-L412](../../pascal/desktop.py#L404-L412) · Session and epoch plus branch checks below. Do not assume a tool approval.

Data fields read here — message, operator. Complete forwarded objects are validated in the called service. UI references — [agents.js](../../pascal/ui/agents.js), [app.js](../../pascal/ui/app.js), [development.js](../../pascal/ui/development.js), [providers.js](../../pascal/ui/providers.js), [studio.js](../../pascal/ui/studio.js), [workspaces.js](../../pascal/ui/workspaces.js). Test string matches — [test_permissions.py](../../tests/test_permissions.py), [test_workstation.py](../../tests/test_workstation.py).

```python
response = assistant.respond(d["message"], d.get("operator", False))
if "steps" in response:
    ticket = secrets.token_urlsafe(20)
    with self.plan_lock:
        key = (store.scope.get(), ticket) if store.scope.get() else ticket
        self.plans = {key: response["steps"]}
    response["ticket"] = ticket
return response
```


## ai_run

[SOURCE VERIFIED] [pascal/desktop.py L413-L431](../../pascal/desktop.py#L413-L431) · Execution or interactive review path. Inspect supplied approval and handler.

Data fields read here — ticket. Complete forwarded objects are validated in the called service. UI references — [app.js](../../pascal/ui/app.js), [workspaces.js](../../pascal/ui/workspaces.js). Test string matches — [test_permissions.py](../../tests/test_permissions.py), [test_workstation.py](../../tests/test_workstation.py).

```python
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
```


## approval_decide

[SOURCE VERIFIED] [pascal/desktop.py L262-L265](../../pascal/desktop.py#L262-L265) · Reviewer authority and current scope. Decisions require matching review data.

Data fields read here — approval_id, decision, review_token. Complete forwarded objects are validated in the called service. UI references — [workspaces.js](../../pascal/ui/workspaces.js). Test string matches — [studio_durable_smoke.py](../../tests/studio_durable_smoke.py), [test_agents.py](../../tests/test_agents.py), [test_development.py](../../tests/test_development.py), [test_knowledge.py](../../tests/test_knowledge.py), [test_permissions.py](../../tests/test_permissions.py), [test_remote.py](../../tests/test_remote.py), [test_security.py](../../tests/test_security.py), [test_security_review.py](../../tests/test_security_review.py).

```python
return self.reviewer.decide(
    d["approval_id"], d["decision"], d.get("review_token")
)
```


## approval_inspect

[SOURCE VERIFIED] [pascal/desktop.py L260-L261](../../pascal/desktop.py#L260-L261) · Reviewer authority and current scope. Decisions require matching review data.

Data fields read here — approval_id. Complete forwarded objects are validated in the called service. UI references — [workspaces.js](../../pascal/ui/workspaces.js). Test string matches — [studio_durable_smoke.py](../../tests/studio_durable_smoke.py), [test_agents.py](../../tests/test_agents.py), [test_development.py](../../tests/test_development.py), [test_knowledge.py](../../tests/test_knowledge.py), [test_projects.py](../../tests/test_projects.py), [test_remote.py](../../tests/test_remote.py), [test_security.py](../../tests/test_security.py), [test_security_review.py](../../tests/test_security_review.py).

```python
return self.reviewer.inspect(d["approval_id"])
```


## approvals

[SOURCE VERIFIED] [pascal/desktop.py L258-L259](../../pascal/desktop.py#L258-L259) · Reviewer authority and current scope. Decisions require matching review data.

Data fields read here — —. Complete forwarded objects are validated in the called service. UI references — [workspaces.js](../../pascal/ui/workspaces.js). Test string matches — [test_agents.py](../../tests/test_agents.py), [test_lifecycle.py](../../tests/test_lifecycle.py), [test_permissions.py](../../tests/test_permissions.py), [test_projects.py](../../tests/test_projects.py).

```python
return self.reviewer.history()
```


## browse

[SOURCE VERIFIED] [pascal/desktop.py L482-L492](../../pascal/desktop.py#L482-L492) · Session and epoch plus branch checks below. Do not assume a tool approval.

Data fields read here — mode. Complete forwarded objects are validated in the called service. UI references — [development.js](../../pascal/ui/development.js), [extensions.js](../../pascal/ui/extensions.js), [knowledge.js](../../pascal/ui/knowledge.js), [projects.js](../../pascal/ui/projects.js), [security.js](../../pascal/ui/security.js), [workspaces.js](../../pascal/ui/workspaces.js). Test string matches — —.

```python
import webview
mode = {
    "folder": webview.FileDialog.FOLDER,
    "file": webview.FileDialog.OPEN,
}[d["mode"]]
paths = self.window.create_file_dialog(mode, allow_multiple=False)
if paths and store.scope.get():
    return str(projects.resolve(paths[0]))
return paths[0] if paths else ""
```


## capture_control

[SOURCE VERIFIED] [pascal/desktop.py L162-L165](../../pascal/desktop.py#L162-L165) · Session and epoch plus branch checks below. Do not assume a tool approval.

Data fields read here — run_id, command. Complete forwarded objects are validated in the called service. UI references — [laboratory.js](../../pascal/ui/laboratory.js). Test string matches — [test_laboratory.py](../../tests/test_laboratory.py).

```python
from . import packets
return packets.control(self.session_id, d["run_id"], d["command"])
```


## clear_history

[SOURCE VERIFIED] [pascal/desktop.py L313-L342](../../pascal/desktop.py#L313-L342) · Execution or interactive review path. Inspect supplied approval and handler.

Data fields read here — —. Complete forwarded objects are validated in the called service. UI references — [app.js](../../pascal/ui/app.js), [workspaces.js](../../pascal/ui/workspaces.js). Test string matches — [test_permissions.py](../../tests/test_permissions.py), [test_projects.py](../../tests/test_projects.py), [test_security.py](../../tests/test_security.py), [test_workstation.py](../../tests/test_workstation.py).

```python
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
```


## debug_control

[SOURCE VERIFIED] [pascal/desktop.py L158-L161](../../pascal/desktop.py#L158-L161) · Session and epoch plus branch checks below. Do not assume a tool approval.

Data fields read here — run_id, command. Complete forwarded objects are validated in the called service. UI references — [development.js](../../pascal/ui/development.js). Test string matches — [test_development.py](../../tests/test_development.py).

```python
from . import dev_debug
return dev_debug.control(self.session_id, d["run_id"], d["command"])
```


## disconnect

[SOURCE VERIFIED] [pascal/desktop.py L401-L403](../../pascal/desktop.py#L401-L403) · Session and epoch plus branch checks below. Do not assume a tool approval.

Data fields read here — —. Complete forwarded objects are validated in the called service. UI references — [knowledge.js](../../pascal/ui/knowledge.js), [machines.js](../../pascal/ui/machines.js). Test string matches — [test_knowledge.py](../../tests/test_knowledge.py), [test_remote.py](../../tests/test_remote.py).

```python
assistant.disconnect()
return {}
```


## execution_limits

[SOURCE VERIFIED] [pascal/desktop.py L252-L257](../../pascal/desktop.py#L252-L257) · Session and epoch plus branch checks below. Do not assume a tool approval.

Data fields read here — —. Complete forwarded objects are validated in the called service. UI references — [workspaces.js](../../pascal/ui/workspaces.js). Test string matches — [test_lifecycle.py](../../tests/test_lifecycle.py).

```python
if d:
    if store.scope.get():
        raise PermissionError("Change shared worker limits in Global mode.")
    store.update_profile({"execution": lifecycle.validate_limits(d)})
return lifecycle.limits()
```


## export

[SOURCE VERIFIED] [pascal/desktop.py L493-L548](../../pascal/desktop.py#L493-L548) · Execution or interactive review path. Inspect supplied approval and handler.

Data fields read here — capture, brief, approval_id, name, text. Complete forwarded objects are validated in the called service. UI references — [agents.js](../../pascal/ui/agents.js), [app.js](../../pascal/ui/app.js), [extensions.js](../../pascal/ui/extensions.js), [infrastructure.js](../../pascal/ui/infrastructure.js), [intelligence.js](../../pascal/ui/intelligence.js), [knowledge.js](../../pascal/ui/knowledge.js), [laboratory.js](../../pascal/ui/laboratory.js), [projects.js](../../pascal/ui/projects.js), [security.js](../../pascal/ui/security.js), [studio.js](../../pascal/ui/studio.js). Test string matches — [test_agents.py](../../tests/test_agents.py), [test_knowledge.py](../../tests/test_knowledge.py), [test_permissions.py](../../tests/test_permissions.py), [test_projects.py](../../tests/test_projects.py), [test_security_review.py](../../tests/test_security_review.py).

```python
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
```


## extensions

[SOURCE VERIFIED] [pascal/desktop.py L188-L191](../../pascal/desktop.py#L188-L191) · Manager-specific action and scope. Delegated runs have additional engine checks.

Data fields read here — —. Complete forwarded objects are validated in the called service. UI references — [extensions.js](../../pascal/ui/extensions.js), [knowledge.js](../../pascal/ui/knowledge.js). Test string matches — [test_extensions.py](../../tests/test_extensions.py), [test_knowledge.py](../../tests/test_knowledge.py).

```python
from . import extensions
return extensions.inspect(d)
```


## history

[SOURCE VERIFIED] [pascal/desktop.py L274-L275](../../pascal/desktop.py#L274-L275) · Session and epoch plus branch checks below. Do not assume a tool approval.

Data fields read here — —. Complete forwarded objects are validated in the called service. UI references — [agents.js](../../pascal/ui/agents.js), [app.js](../../pascal/ui/app.js), [development.js](../../pascal/ui/development.js), [intelligence.js](../../pascal/ui/intelligence.js), [security.js](../../pascal/ui/security.js), [workspaces.js](../../pascal/ui/workspaces.js). Test string matches — [ai_project_smoke.py](../../tests/ai_project_smoke.py), [infrastructure_distribution_smoke.py](../../tests/infrastructure_distribution_smoke.py), [laboratory_smoke.py](../../tests/laboratory_smoke.py), [studio_durable_smoke.py](../../tests/studio_durable_smoke.py), [test_agents.py](../../tests/test_agents.py), [test_development.py](../../tests/test_development.py), [test_infrastructure.py](../../tests/test_infrastructure.py), [test_knowledge.py](../../tests/test_knowledge.py), [test_laboratory.py](../../tests/test_laboratory.py), [test_operations.py](../../tests/test_operations.py), [test_permissions.py](../../tests/test_permissions.py), [test_presentation.py](../../tests/test_presentation.py), [test_projects.py](../../tests/test_projects.py), [test_security.py](../../tests/test_security.py), [test_security_review.py](../../tests/test_security_review.py), [test_studio.py](../../tests/test_studio.py), [test_workstation.py](../../tests/test_workstation.py).

```python
return store.history()
```


## install_guide

[SOURCE VERIFIED] [pascal/desktop.py L467-L481](../../pascal/desktop.py#L467-L481) · Session and epoch plus branch checks below. Do not assume a tool approval.

Data fields read here — kind, keys, binary. Complete forwarded objects are validated in the called service. UI references — [app.js](../../pascal/ui/app.js). Test string matches — [test_permissions.py](../../tests/test_permissions.py).

```python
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
```


## knowledge

[SOURCE VERIFIED] [pascal/desktop.py L180-L183](../../pascal/desktop.py#L180-L183) · Manager-specific action and scope. Delegated runs have additional engine checks.

Data fields read here — action. Complete forwarded objects are validated in the called service. UI references — [knowledge.js](../../pascal/ui/knowledge.js). Test string matches — [knowledge_recovery_smoke.py](../../tests/knowledge_recovery_smoke.py), [knowledge_smoke.py](../../tests/knowledge_smoke.py), [test_knowledge.py](../../tests/test_knowledge.py), [test_operations.py](../../tests/test_operations.py), [test_remote.py](../../tests/test_remote.py).

```python
from . import knowledge
return knowledge.manage(d["action"], d)
```


## machines

[SOURCE VERIFIED] [pascal/desktop.py L166-L179](../../pascal/desktop.py#L166-L179) · Manager-specific action and scope. Delegated runs have additional engine checks.

Data fields read here — action, host, port, bind. Complete forwarded objects are validated in the called service. UI references — [machines.js](../../pascal/ui/machines.js). Test string matches — [lab_upgrade_smoke.py](../../tests/lab_upgrade_smoke.py), [test_infrastructure.py](../../tests/test_infrastructure.py), [test_presentation.py](../../tests/test_presentation.py), [test_remote.py](../../tests/test_remote.py), [worker_distribution_smoke.py](../../tests/worker_distribution_smoke.py).

```python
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
```


## metrics

[SOURCE VERIFIED] [pascal/desktop.py L272-L273](../../pascal/desktop.py#L272-L273) · Session and epoch plus branch checks below. Do not assume a tool approval.

Data fields read here — —. Complete forwarded objects are validated in the called service. UI references — [app.js](../../pascal/ui/app.js). Test string matches — —.

```python
return host.metrics()
```


## objectives

[SOURCE VERIFIED] [pascal/desktop.py L198-L199](../../pascal/desktop.py#L198-L199) · Manager-specific action and scope. Delegated runs have additional engine checks.

Data fields read here — —. Complete forwarded objects are validated in the called service. UI references — [agents.js](../../pascal/ui/agents.js). Test string matches — [test_agents.py](../../tests/test_agents.py), [test_lifecycle.py](../../tests/test_lifecycle.py), [test_projects.py](../../tests/test_projects.py), [windows_package_smoke.py](../../tests/windows_package_smoke.py).

```python
return self.coordinator.handle(d)
```


## overview

[SOURCE VERIFIED] [pascal/desktop.py L266-L267](../../pascal/desktop.py#L266-L267) · Session and epoch plus branch checks below. Do not assume a tool approval.

Data fields read here — —. Complete forwarded objects are validated in the called service. UI references — [overview.js](../../pascal/ui/overview.js), [security.js](../../pascal/ui/security.js). Test string matches — [test_presentation.py](../../tests/test_presentation.py).

```python
return presentation.overview(self.reviewer)
```


## pin_tool

[SOURCE VERIFIED] [pascal/desktop.py L268-L269](../../pascal/desktop.py#L268-L269) · Session and epoch plus branch checks below. Do not assume a tool approval.

Data fields read here — —. Complete forwarded objects are validated in the called service. UI references — [interface.js](../../pascal/ui/interface.js). Test string matches — [presentation_distribution_smoke.py](../../tests/presentation_distribution_smoke.py), [test_presentation.py](../../tests/test_presentation.py).

```python
return presentation.pins(d)
```


## prefs

[SOURCE VERIFIED] [pascal/desktop.py L286-L312](../../pascal/desktop.py#L286-L312) · Session and epoch plus branch checks below. Do not assume a tool approval.

Data fields read here — —. Complete forwarded objects are validated in the called service. UI references — [app.js](../../pascal/ui/app.js). Test string matches — [presentation_distribution_smoke.py](../../tests/presentation_distribution_smoke.py), [test_permissions.py](../../tests/test_permissions.py), [test_presentation.py](../../tests/test_presentation.py), [test_security_review.py](../../tests/test_security_review.py), [test_workstation.py](../../tests/test_workstation.py).

```python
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
```


## project

[SOURCE VERIFIED] [pascal/desktop.py L200-L201](../../pascal/desktop.py#L200-L201) · Project identity or operator scope. Validate root and current selection.

Data fields read here — action. Complete forwarded objects are validated in the called service. UI references — [development.js](../../pascal/ui/development.js), [intelligence.js](../../pascal/ui/intelligence.js), [machines.js](../../pascal/ui/machines.js), [projects.js](../../pascal/ui/projects.js), [workspaces.js](../../pascal/ui/workspaces.js). Test string matches — [ai_project_smoke.py](../../tests/ai_project_smoke.py), [interface_smoke.py](../../tests/interface_smoke.py), [operations_upgrade.py](../../tests/operations_upgrade.py), [test_infrastructure.py](../../tests/test_infrastructure.py), [test_laboratory.py](../../tests/test_laboratory.py), [test_projects.py](../../tests/test_projects.py), [test_security.py](../../tests/test_security.py), [windows_package_smoke.py](../../tests/windows_package_smoke.py).

```python
return projects.management(d["action"], d)
```


## project_list

[SOURCE VERIFIED] [pascal/desktop.py L202-L203](../../pascal/desktop.py#L202-L203) · Project identity or operator scope. Validate root and current selection.

Data fields read here — —. Complete forwarded objects are validated in the called service. UI references — [knowledge.js](../../pascal/ui/knowledge.js), [machines.js](../../pascal/ui/machines.js), [projects.js](../../pascal/ui/projects.js). Test string matches — —.

```python
return projects.recent()
```


## project_reference

[SOURCE VERIFIED] [pascal/desktop.py L214-L222](../../pascal/desktop.py#L214-L222) · Project identity or operator scope. Validate root and current selection.

Data fields read here — path. Complete forwarded objects are validated in the called service. UI references — [projects.js](../../pascal/ui/projects.js). Test string matches — —.

```python
p = projects.get(store.scope.get())
if d["path"] not in p["profile"]["references"]:
    raise PermissionError("Choose a pinned project path.")
return (
    "files.list"
    if projects.resolve(d["path"], p).is_dir()
    else "files.inspect"
)
```


## project_secret

[SOURCE VERIFIED] [pascal/desktop.py L204-L207](../../pascal/desktop.py#L204-L207) · Project identity or operator scope. Validate root and current selection.

Data fields read here — action, name, origin, value. Complete forwarded objects are validated in the called service. UI references — [projects.js](../../pascal/ui/projects.js), [studio.js](../../pascal/ui/studio.js). Test string matches — [knowledge_smoke.py](../../tests/knowledge_smoke.py).

```python
return projects.secret(
    d["action"], d["name"], d.get("origin", ""), d.get("value", "")
)
```


## project_switch

[SOURCE VERIFIED] [pascal/desktop.py L107-L123](../../pascal/desktop.py#L107-L123) · Project identity or operator scope. Validate root and current selection.

Data fields read here — id. Complete forwarded objects are validated in the called service. UI references — [projects.js](../../pascal/ui/projects.js). Test string matches — [knowledge_recovery_smoke.py](../../tests/knowledge_recovery_smoke.py), [test_agents.py](../../tests/test_agents.py), [test_presentation.py](../../tests/test_presentation.py), [test_projects.py](../../tests/test_projects.py).

```python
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
```


## project_tokens

[SOURCE VERIFIED] [pascal/desktop.py L208-L213](../../pascal/desktop.py#L208-L213) · Project identity or operator scope. Validate root and current selection.

Data fields read here — —. Complete forwarded objects are validated in the called service. UI references — [projects.js](../../pascal/ui/projects.js). Test string matches — [knowledge_smoke.py](../../tests/knowledge_smoke.py).

```python
return {
    k[4:]: v["origin"]
    for k, v in store.items("credentials").items()
    if k.startswith("api.")
}
```


## provider

[SOURCE VERIFIED] [pascal/desktop.py L397-L400](../../pascal/desktop.py#L397-L400) · Session and epoch plus branch checks below. Do not assume a tool approval.

Data fields read here — kind, model, endpoint, key. Complete forwarded objects are validated in the called service. UI references — [agents.js](../../pascal/ui/agents.js), [intelligence.js](../../pascal/ui/intelligence.js), [knowledge.js](../../pascal/ui/knowledge.js), [providers.js](../../pascal/ui/providers.js). Test string matches — [test_agents.py](../../tests/test_agents.py), [test_knowledge.py](../../tests/test_knowledge.py), [test_operations.py](../../tests/test_operations.py), [test_studio.py](../../tests/test_studio.py), [vault_smoke.py](../../tests/vault_smoke.py).

```python
return assistant.configure(
    d["kind"], d["model"], d.get("endpoint", ""), d.get("key", "")
)
```


## provider_guide

[SOURCE VERIFIED] [pascal/desktop.py L467-L481](../../pascal/desktop.py#L467-L481) · Execution or interactive review path. Inspect supplied approval and handler.

Data fields read here — kind, keys, binary. Complete forwarded objects are validated in the called service. UI references — [app.js](../../pascal/ui/app.js), [providers.js](../../pascal/ui/providers.js). Test string matches — —.

```python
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
```


## providers

[SOURCE VERIFIED] [pascal/desktop.py L192-L195](../../pascal/desktop.py#L192-L195) · Manager-specific action and scope. Delegated runs have additional engine checks.

Data fields read here — —. Complete forwarded objects are validated in the called service. UI references — [providers.js](../../pascal/ui/providers.js). Test string matches — [infrastructure_distribution_smoke.py](../../tests/infrastructure_distribution_smoke.py), [test_studio.py](../../tests/test_studio.py).

```python
from . import providers
return providers.manage(d)
```


## remove

[SOURCE VERIFIED] [pascal/desktop.py L343-L375](../../pascal/desktop.py#L343-L375) · Session and epoch plus branch checks below. Do not assume a tool approval.

Data fields read here — kind, name, value. Complete forwarded objects are validated in the called service. UI references — [development.js](../../pascal/ui/development.js), [extensions.js](../../pascal/ui/extensions.js), [knowledge.js](../../pascal/ui/knowledge.js), [machines.js](../../pascal/ui/machines.js), [projects.js](../../pascal/ui/projects.js), [providers.js](../../pascal/ui/providers.js), [studio.js](../../pascal/ui/studio.js), [workspaces.js](../../pascal/ui/workspaces.js). Test string matches — [test_knowledge.py](../../tests/test_knowledge.py), [test_projects.py](../../tests/test_projects.py), [test_remote.py](../../tests/test_remote.py), [test_security.py](../../tests/test_security.py), [test_studio.py](../../tests/test_studio.py).

```python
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
```


## run

[SOURCE VERIFIED] [pascal/desktop.py L276-L283](../../pascal/desktop.py#L276-L283) · Execution or interactive review path. Inspect supplied approval and handler.

Data fields read here — id, args, approval_id. Complete forwarded objects are validated in the called service. UI references — [app.js](../../pascal/ui/app.js), [development.js](../../pascal/ui/development.js), [extensions.js](../../pascal/ui/extensions.js), [infrastructure.js](../../pascal/ui/infrastructure.js), [intelligence.js](../../pascal/ui/intelligence.js), [knowledge.js](../../pascal/ui/knowledge.js), [laboratory.js](../../pascal/ui/laboratory.js), [machines.js](../../pascal/ui/machines.js), [security.js](../../pascal/ui/security.js), [studio.js](../../pascal/ui/studio.js), [workspaces.js](../../pascal/ui/workspaces.js). Test string matches — [ai_project_smoke.py](../../tests/ai_project_smoke.py), [desktop_smoke.py](../../tests/desktop_smoke.py), [development_distribution_smoke.py](../../tests/development_distribution_smoke.py), [development_smoke.py](../../tests/development_smoke.py), [development_toolchain_smoke.py](../../tests/development_toolchain_smoke.py), [extension_sdk_smoke.py](../../tests/extension_sdk_smoke.py), [infrastructure_distribution_smoke.py](../../tests/infrastructure_distribution_smoke.py), [interface_smoke.py](../../tests/interface_smoke.py), [knowledge_recovery_smoke.py](../../tests/knowledge_recovery_smoke.py), [lab_upgrade_smoke.py](../../tests/lab_upgrade_smoke.py), [machine_smoke.py](../../tests/machine_smoke.py), [security_distribution_smoke.py](../../tests/security_distribution_smoke.py), [security_review_distribution_smoke.py](../../tests/security_review_distribution_smoke.py), [studio_durable_smoke.py](../../tests/studio_durable_smoke.py), [test_agents.py](../../tests/test_agents.py), [test_development.py](../../tests/test_development.py), [test_execution_contract.py](../../tests/test_execution_contract.py), [test_extensions.py](../../tests/test_extensions.py), [test_infrastructure.py](../../tests/test_infrastructure.py), [test_knowledge.py](../../tests/test_knowledge.py), [test_laboratory.py](../../tests/test_laboratory.py), [test_lifecycle.py](../../tests/test_lifecycle.py), [test_operations.py](../../tests/test_operations.py), [test_permissions.py](../../tests/test_permissions.py), [test_presentation.py](../../tests/test_presentation.py), [test_projects.py](../../tests/test_projects.py), [test_remote.py](../../tests/test_remote.py), [test_security.py](../../tests/test_security.py), [test_security_review.py](../../tests/test_security_review.py), [test_workstation.py](../../tests/test_workstation.py), [windows_package_smoke.py](../../tests/windows_package_smoke.py), [worker_distribution_smoke.py](../../tests/worker_distribution_smoke.py).

```python
return execute(
    d["id"],
    d.get("args", {}),
    "GUI",
    approval_id=d.get("approval_id"),
    session=self.session_id,
)
```


## run_cancel

[SOURCE VERIFIED] [pascal/desktop.py L246-L247](../../pascal/desktop.py#L246-L247) · Run scope, job ownership or lifecycle eligibility.

Data fields read here — run_id. Complete forwarded objects are validated in the called service. UI references — [development.js](../../pascal/ui/development.js), [infrastructure.js](../../pascal/ui/infrastructure.js), [laboratory.js](../../pascal/ui/laboratory.js), [security.js](../../pascal/ui/security.js), [workspaces.js](../../pascal/ui/workspaces.js). Test string matches — [test_development.py](../../tests/test_development.py), [test_knowledge.py](../../tests/test_knowledge.py), [test_laboratory.py](../../tests/test_laboratory.py), [test_lifecycle.py](../../tests/test_lifecycle.py), [test_security.py](../../tests/test_security.py).

```python
return lifecycle.cancel(d["run_id"])
```


## run_events

[SOURCE VERIFIED] [pascal/desktop.py L242-L243](../../pascal/desktop.py#L242-L243) · Run scope, job ownership or lifecycle eligibility.

Data fields read here — run_id, after. Complete forwarded objects are validated in the called service. UI references — [workspaces.js](../../pascal/ui/workspaces.js). Test string matches — [test_lifecycle.py](../../tests/test_lifecycle.py).

```python
return lifecycle.events(d["run_id"], d.get("after", 0))
```


## run_reconcile

[SOURCE VERIFIED] [pascal/desktop.py L250-L251](../../pascal/desktop.py#L250-L251) · Run scope, job ownership or lifecycle eligibility.

Data fields read here — run_id, outcome. Complete forwarded objects are validated in the called service. UI references — [workspaces.js](../../pascal/ui/workspaces.js). Test string matches — [test_development.py](../../tests/test_development.py), [test_lifecycle.py](../../tests/test_lifecycle.py).

```python
return lifecycle.reconcile(d["run_id"], d["outcome"])
```


## run_result

[SOURCE VERIFIED] [pascal/desktop.py L234-L235](../../pascal/desktop.py#L234-L235) · Run scope, job ownership or lifecycle eligibility.

Data fields read here — run_id. Complete forwarded objects are validated in the called service. UI references — [app.js](../../pascal/ui/app.js). Test string matches — [test_development.py](../../tests/test_development.py), [test_knowledge.py](../../tests/test_knowledge.py), [test_laboratory.py](../../tests/test_laboratory.py), [test_lifecycle.py](../../tests/test_lifecycle.py), [test_projects.py](../../tests/test_projects.py).

```python
return self.jobs.result(d["run_id"])
```


## run_retry

[SOURCE VERIFIED] [pascal/desktop.py L248-L249](../../pascal/desktop.py#L248-L249) · Run scope, job ownership or lifecycle eligibility.

Data fields read here — run_id. Complete forwarded objects are validated in the called service. UI references — [workspaces.js](../../pascal/ui/workspaces.js). Test string matches — [test_lifecycle.py](../../tests/test_lifecycle.py).

```python
return self.jobs.retry(d["run_id"])
```


## run_show

[SOURCE VERIFIED] [pascal/desktop.py L244-L245](../../pascal/desktop.py#L244-L245) · Run scope, job ownership or lifecycle eligibility.

Data fields read here — run_id. Complete forwarded objects are validated in the called service. UI references — [workspaces.js](../../pascal/ui/workspaces.js). Test string matches — [test_development.py](../../tests/test_development.py), [test_projects.py](../../tests/test_projects.py).

```python
return lifecycle.runs(d["run_id"])
```


## runs

[SOURCE VERIFIED] [pascal/desktop.py L236-L241](../../pascal/desktop.py#L236-L241) · Run scope, job ownership or lifecycle eligibility.

Data fields read here — —. Complete forwarded objects are validated in the called service. UI references — [intelligence.js](../../pascal/ui/intelligence.js), [workspaces.js](../../pascal/ui/workspaces.js). Test string matches — [extension_distribution_smoke.py](../../tests/extension_distribution_smoke.py), [test_agents.py](../../tests/test_agents.py), [test_knowledge.py](../../tests/test_knowledge.py), [test_lifecycle.py](../../tests/test_lifecycle.py), [test_presentation.py](../../tests/test_presentation.py), [test_projects.py](../../tests/test_projects.py), [test_remote.py](../../tests/test_remote.py), [test_studio.py](../../tests/test_studio.py), [windows_package_smoke.py](../../tests/windows_package_smoke.py).

```python
rows = lifecycle.runs()
with self.jobs.lock:
    for row in rows:
        row["can_retry"] = row["run_id"] in self.jobs.retries
return rows
```


## save

[SOURCE VERIFIED] [pascal/desktop.py L343-L375](../../pascal/desktop.py#L343-L375) · Session and epoch plus branch checks below. Do not assume a tool approval.

Data fields read here — kind, name, value. Complete forwarded objects are validated in the called service. UI references — [agents.js](../../pascal/ui/agents.js), [development.js](../../pascal/ui/development.js), [intelligence.js](../../pascal/ui/intelligence.js), [laboratory.js](../../pascal/ui/laboratory.js), [security.js](../../pascal/ui/security.js), [studio.js](../../pascal/ui/studio.js), [workspaces.js](../../pascal/ui/workspaces.js). Test string matches — [ai_engineering_smoke.py](../../tests/ai_engineering_smoke.py), [ai_project_smoke.py](../../tests/ai_project_smoke.py), [development_smoke.py](../../tests/development_smoke.py), [operations_smoke.py](../../tests/operations_smoke.py), [test_agents.py](../../tests/test_agents.py), [test_development.py](../../tests/test_development.py), [test_operations.py](../../tests/test_operations.py), [test_projects.py](../../tests/test_projects.py), [test_studio.py](../../tests/test_studio.py), [test_workstation.py](../../tests/test_workstation.py).

```python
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
```


## schedule

[SOURCE VERIFIED] [pascal/desktop.py L376-L378](../../pascal/desktop.py#L376-L378) · Session and epoch plus branch checks below. Do not assume a tool approval.

Data fields read here — name, recipe, seconds, text. Complete forwarded objects are validated in the called service. UI references — [studio.js](../../pascal/ui/studio.js), [workspaces.js](../../pascal/ui/workspaces.js). Test string matches — [test_studio.py](../../tests/test_studio.py).

```python
automation.schedule(d["name"], d["recipe"], d["seconds"], d.get("text", ""))
return automation.schedules()
```


## schedule_edit

[SOURCE VERIFIED] [pascal/desktop.py L379-L396](../../pascal/desktop.py#L379-L396) · Session and epoch plus branch checks below. Do not assume a tool approval.

Data fields read here — delete, name, enabled. Complete forwarded objects are validated in the called service. UI references — [workspaces.js](../../pascal/ui/workspaces.js). Test string matches — —.

```python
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
```


## sdk_manual

[SOURCE VERIFIED] [pascal/desktop.py L270-L271](../../pascal/desktop.py#L270-L271) · Session and epoch plus branch checks below. Do not assume a tool approval.

Data fields read here — —. Complete forwarded objects are validated in the called service. UI references — [interface.js](../../pascal/ui/interface.js). Test string matches — [test_presentation.py](../../tests/test_presentation.py).

```python
return presentation.sdk_manual()
```


## shell_close

[SOURCE VERIFIED] [pascal/desktop.py L461-L463](../../pascal/desktop.py#L461-L463) · Existing local terminal and session checks.

Data fields read here — —. Complete forwarded objects are validated in the called service. UI references — —. Test string matches — —.

```python
self.shell.close()
self.shell = None
```


## shell_open

[SOURCE VERIFIED] [pascal/desktop.py L432-L447](../../pascal/desktop.py#L432-L447) · Execution or interactive review path. Inspect supplied approval and handler.

Data fields read here — —. Complete forwarded objects are validated in the called service. UI references — [app.js](../../pascal/ui/app.js). Test string matches — [test_permissions.py](../../tests/test_permissions.py), [test_projects.py](../../tests/test_projects.py).

```python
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
```


## shell_poll

[SOURCE VERIFIED] [pascal/desktop.py L454-L455](../../pascal/desktop.py#L454-L455) · Existing local terminal and session checks.

Data fields read here — —. Complete forwarded objects are validated in the called service. UI references — [app.js](../../pascal/ui/app.js). Test string matches — —.

```python
return self.shell.poll()
```


## shell_resize

[SOURCE VERIFIED] [pascal/desktop.py L459-L460](../../pascal/desktop.py#L459-L460) · Existing local terminal and session checks.

Data fields read here — rows, cols. Complete forwarded objects are validated in the called service. UI references — [app.js](../../pascal/ui/app.js). Test string matches — —.

```python
self.shell.resize(d["rows"], d["cols"])
```


## shell_write

[SOURCE VERIFIED] [pascal/desktop.py L456-L458](../../pascal/desktop.py#L456-L458) · Existing local terminal and session checks.

Data fields read here — text. Complete forwarded objects are validated in the called service. UI references — [app.js](../../pascal/ui/app.js). Test string matches — [test_permissions.py](../../tests/test_permissions.py).

```python
permissions.check_access({"system.modify"})
self.shell.write(d["text"])
```


## state

[SOURCE VERIFIED] [pascal/desktop.py L125-L133](../../pascal/desktop.py#L125-L133) · Session and epoch plus branch checks below. Do not assume a tool approval.

Data fields read here — —. Complete forwarded objects are validated in the called service. UI references — [app.js](../../pascal/ui/app.js), [extensions.js](../../pascal/ui/extensions.js), [infrastructure.js](../../pascal/ui/infrastructure.js), [intelligence.js](../../pascal/ui/intelligence.js), [projects.js](../../pascal/ui/projects.js). Test string matches — [knowledge_recovery_smoke.py](../../tests/knowledge_recovery_smoke.py), [operations_smoke.py](../../tests/operations_smoke.py), [presentation_distribution_smoke.py](../../tests/presentation_distribution_smoke.py), [test_agents.py](../../tests/test_agents.py), [test_development.py](../../tests/test_development.py), [test_extensions.py](../../tests/test_extensions.py), [test_infrastructure.py](../../tests/test_infrastructure.py), [test_knowledge.py](../../tests/test_knowledge.py), [test_laboratory.py](../../tests/test_laboratory.py), [test_lifecycle.py](../../tests/test_lifecycle.py), [test_operations.py](../../tests/test_operations.py), [test_presentation.py](../../tests/test_presentation.py), [test_projects.py](../../tests/test_projects.py), [test_remote.py](../../tests/test_remote.py), [test_security.py](../../tests/test_security.py), [test_studio.py](../../tests/test_studio.py), [vault_smoke.py](../../tests/vault_smoke.py), [windows_package_smoke.py](../../tests/windows_package_smoke.py).

```python
if pid:
    try:
        projects.get(pid)
    except PermissionError:
        self.project_id = ""
        self.epoch += 1
with projects.use(self.project_id):
    return self.state()
```


## studio

[SOURCE VERIFIED] [pascal/desktop.py L184-L187](../../pascal/desktop.py#L184-L187) · Manager-specific action and scope. Delegated runs have additional engine checks.

Data fields read here — —. Complete forwarded objects are validated in the called service. UI references — [intelligence.js](../../pascal/ui/intelligence.js), [studio.js](../../pascal/ui/studio.js). Test string matches — [studio_durable_smoke.py](../../tests/studio_durable_smoke.py), [test_extensions.py](../../tests/test_extensions.py), [test_operations.py](../../tests/test_operations.py), [test_studio.py](../../tests/test_studio.py).

```python
from . import studio
return studio.manage(self.coordinator, d)
```


## submit_run

[SOURCE VERIFIED] [pascal/desktop.py L223-L233](../../pascal/desktop.py#L223-L233) · Execution or interactive review path. Inspect supplied approval and handler.

Data fields read here — id, args, approval_id, timeout, idempotency_key. Complete forwarded objects are validated in the called service. UI references — [app.js](../../pascal/ui/app.js). Test string matches — [test_development.py](../../tests/test_development.py), [test_knowledge.py](../../tests/test_knowledge.py), [test_laboratory.py](../../tests/test_laboratory.py), [test_lifecycle.py](../../tests/test_lifecycle.py), [test_projects.py](../../tests/test_projects.py), [test_remote.py](../../tests/test_remote.py), [test_security.py](../../tests/test_security.py).

```python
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
```


## terminal

[SOURCE VERIFIED] [pascal/desktop.py L284-L285](../../pascal/desktop.py#L284-L285) · Execution or interactive review path. Inspect supplied approval and handler.

Data fields read here — line. Complete forwarded objects are validated in the called service. UI references — [app.js](../../pascal/ui/app.js), [development.js](../../pascal/ui/development.js), [interface.js](../../pascal/ui/interface.js), [projects.js](../../pascal/ui/projects.js), [workspaces.js](../../pascal/ui/workspaces.js). Test string matches — [test_lifecycle.py](../../tests/test_lifecycle.py), [test_permissions.py](../../tests/test_permissions.py), [test_projects.py](../../tests/test_projects.py).

```python
return cli.console_line(d["line"], session=self.session_id)
```


## Callers and responses in the first debugging session

[SOURCE VERIFIED] These representative envelopes use the shared POST transport. Read each full branch above for optional keys and the service-contract appendix for secondary actions.

| Operation | Input data | Successful result | Failure to reproduce safely |
|---|---|---|---|
| state | Empty object, first epoch -1 | View state with tools, project and preferences | Refresh after a stale selection |
| project_switch | id string or empty Global id | New epoch | Unknown registration or live shell |
| submit_run | id, args, optional timeout and idempotency_key | Run identifier | Duplicate key or unavailable queue |
| run_result | run_id | ready and run or value | Unknown job or pending approval |
| studio | action save and doc | Version reference used by load and start | Invalid node dependency |
| objectives | action inspect and id | Scoped graph and task states | Inaccessible objective |
| prefs | Allowed choice keys | Updated preferences | Project attempt to change global policy |

---

[Handbook](README.md) · [Previous](31-SOURCE-FILE-INDEX.md) · [Next](33-VERIFICATION-AND-LIMITATIONS.md)

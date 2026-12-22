"""Read-only desktop projections and visual preferences. No execution authority."""

import json
import platform
import sys
from pathlib import Path

from . import (
    dev_state,
    engine,
    lifecycle,
    machines,
    permissions,
    projects,
    store,
    studio,
)

CHOICES = {
    "interface": ("Classic Workstation", "Modern Workstation"),
    "experience": ("Simple", "Advanced"),
    "fontSize": ("13", "14", "15", "16"),
    "motion": ("System", "Reduced"),
    "navigation": ("Contextual", "Expanded", "Collapsed"),
    "panelLayout": ("Balanced", "Activity first", "Single column"),
    "terminalPlacement": ("Bottom", "Right"),
    "startup": (
        "Command Center",
        "Projects",
        "AI Assistant",
        "Automation Studio",
        "Development Workbench",
        "Security Laboratory",
        "Network Laboratory",
        "Infrastructure Workspace",
        "Plugin Manager",
        "Getting Started Center",
    ),
    "projectStart": ("Projects", "Development Workbench", "Command Center", "Git"),
    "editorSize": ("14", "12", "13", "16", "18", "20"),
    "editorTab": ("4", "2", "8"),
    "editorWrap": ("Off", "On"),
    "paletteKey": ("Ctrl+K", "Ctrl+Shift+P"),
}
DEFAULT_PINS = [
    "json.format",
    "encoding.convert",
    "hash.text",
    "dns.lookup",
    "api.send",
    "regex.test",
]


def preferences(profile):
    # Materialize only on read. Never replace an existing preference document.
    result = {k: v[0] for k, v in CHOICES.items()}
    if profile.get("level") == "Advanced":
        result["experience"] = "Advanced"
    result.update(profile)
    return result


def update(values):
    for key, value in values.items():
        if key in CHOICES and value not in CHOICES[key]:
            raise ValueError("Unsupported interface preference: " + key)
    return preferences(store.update_profile(values))


def _pins_key():
    return ("workstation.pins", permissions.local_identity(), store.scope.get())


def _read_pins(c):
    row = c.execute(
        "SELECT value FROM docs WHERE kind=? AND name=? AND project_id=?", _pins_key()
    ).fetchone()
    return json.loads(row[0]) if row else DEFAULT_PINS.copy()


def pins(change=None):
    projects.operator()
    with store.db() as c:
        if change is not None:
            c.execute("BEGIN IMMEDIATE")
        store.check_scope(c)
        available = {item["id"] for item in engine.catalog()}
        values = [k for k in _read_pins(c) if k in available]
        if change is not None:
            tool = change.get("tool")
            if (
                set(change) != {"tool", "pinned"}
                or not isinstance(tool, str)
                or tool not in available
                or type(change["pinned"]) is not bool
            ):
                raise ValueError("Select an available tool.")
            values = [k for k in values if k != tool]
            if change["pinned"]:
                if len(values) >= 24:
                    raise ValueError(
                        "Unpin a tool first. A workspace can hold 24 pins."
                    )
                values.append(tool)
            kind, name, pid = _pins_key()
            c.execute(
                "INSERT OR REPLACE INTO docs(kind,name,value,project_id) VALUES(?,?,?,?)",
                (kind, name, json.dumps(values), pid),
            )
        return values


def unavailable(tools, deps):
    """Advisory discovery hints only. Argument-specific authorization stays in dispatch."""
    with store.db() as c:
        _, network, changes = permissions._policy(c)
    project = store.scope.get()
    missing = {d["binary"] for d in deps if d["status"] != "Ready"}
    os_name = {"Darwin": "macOS"}.get(platform.system(), platform.system())
    reasons = {}
    for item in tools:
        k = item["id"]
        needs_project = k.startswith("project.") or (
            k.startswith("dev.") and k not in {"dev.tools", "dev.home"}
        )
        if project and (
            k in projects.GLOBAL_ONLY or k.startswith(("docker.", "kube."))
        ):
            reasons[k] = "Available in Global mode"
        elif needs_project and not project:
            reasons[k] = "Open a project first"
        elif item["network"] and not network:
            reasons[k] = "Network access disabled"
        elif item["permission"] == "modify" and not changes:
            reasons[k] = "Modifications disabled"
        elif os_name not in item["platforms"]:
            reasons[k] = "Unavailable on this platform"
        else:
            binary = {"git": "git", "kube": "kubectl", "docker": "docker"}.get(
                k.partition(".")[0]
            )
            if binary and binary in missing:
                reasons[k] = binary + " unavailable"
    return reasons


def overview(reviewer):
    projects.operator()
    runs = lifecycle.runs()
    active = [r for r in runs if r["state"] not in lifecycle.FINAL]
    pending = (
        sum(r["status"] == "pending" for r in reviewer.history())
        if any(r["state"] == "awaiting_approval" for r in active)
        else 0
    )
    workers = machines.manage("list", {})
    with store.db() as c:
        store.check_scope(c)
        scope = dev_state.scope()
        current = c.execute(
            """SELECT count(*) FROM objectives WHERE owner=? AND project_id=?
                         AND finished IS NULL""",
            scope[:2],
        ).fetchone()[0]
        latest = c.execute(
            "SELECT stamp,mode FROM studio_receipts WHERE "
            + studio.SCOPE
            + " ORDER BY stamp DESC LIMIT 1",
            scope,
        ).fetchone()
        schedules = c.execute(
            "SELECT count(*) FROM studio_triggers WHERE " + studio.SCOPE, scope
        ).fetchone()[0]
    return {
        "active": [{"tool": r["tool_id"], "state": r["state"]} for r in active[:4]],
        "executions": len(active),
        "pending": pending,
        "objectives": current,
        "machines": len(workers),
        "connected": sum(m["status"] == "connected" for m in workers),
        "workflow": dict(latest) if latest else None,
        "triggers": schedules,
        "history": store.history(),
    }


def sdk_manual():
    root = (
        Path(sys.executable).parent
        if getattr(sys, "frozen", False)
        else Path(__file__).resolve().parents[1] / "docs"
    )
    return (root / "PLUGIN-SDK.md").read_text(encoding="utf-8")

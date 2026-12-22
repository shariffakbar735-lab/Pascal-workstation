"""Controls are confined to the live desktop invocation and cannot launch code."""

import json
import re
import subprocess
import threading
import time
from pathlib import Path

from . import dev_process as proc
from . import dev_state as db
from . import lifecycle, permissions, store
from .dev_files import raw

sessions = {}
lock = threading.RLock()


def inputs(v):
    p = db.path(v["path"])
    source = raw(p)
    if p.suffix.lower() not in (
        (".py", ".pyw")
        if v["adapter"] == "Python"
        else (".js", ".cjs", ".mjs", ".ts", ".mts", ".cts")
    ):
        raise ValueError(
            "Use Python or a JavaScript file. TypeScript requires a compatible Node runtime."
        )
    lines = v["breakpoints"].replace(",", " ").split()
    if len(lines) > 50 or any(
        not x.isdigit() or not 1 <= int(x) <= len(source.splitlines()) for x in lines
    ):
        raise ValueError("Enter up to 50 valid line numbers.")
    watches = v["watches"].replace(",", " ").split()
    if len(watches) > 20 or any(
        not re.fullmatch(r"[a-zA-Z_]\w{0,63}", x) for x in watches
    ):
        raise ValueError("Watch simple variable names only.")
    return ([int(x) for x in lines], watches), db.digest(source)


def control(session, rid, command):
    with lock:
        state = sessions.get(rid)
        if not state:
            if command == "watch":
                return dict(state="inactive")
            raise ValueError("Debug session is no longer active.")
        if not session or session != state["session"] or db.scope() != state["scope"]:
            raise PermissionError("Debugger belongs to another selection or window.")
        if command == "watch":
            return {
                **state["snapshot"],
                "output": db.redact(state["output"].decode("utf8", "replace")),
            }
        if command not in {"pause", "into", "over", "out", "continue"}:
            raise PermissionError("Unknown debugger control.")
        if (command == "pause") != (state["snapshot"]["state"] == "running"):
            raise ValueError("Debugger state changed.")
        with store.db() as c:
            c.execute("BEGIN IMMEDIATE")
            run = lifecycle._get(c, rid)
            if run["state"] != "running":
                raise ValueError("Debug run ended.")
            lifecycle._event(c, rid, "debug", command)
        state["proc"].stdin.write((command + "\n").encode("ascii"))
        state["proc"].stdin.flush()
        state["snapshot"] = dict(state="running")
        return state["snapshot"]


def debug(**v):
    from .development import recheck

    rid = permissions.active_run.get()
    opts, _ = inputs(v)
    cwd, argv = proc.plan("debug", v)
    root = Path(__file__).parent / "adapters"
    adapter = (
        ["-I", "-u", str(root / "python_debug.py")]
        if v["adapter"] == "Python"
        else [str(root / "node_debug.cjs")]
    )
    recheck("debug", v)
    start = time.monotonic()
    child = proc.spawn(
        [argv[0], *adapter, argv[1], json.dumps(opts)],
        cwd,
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )
    state = dict(
        session=lifecycle.owner_session.get(),
        proc=child,
        scope=db.scope(),
        snapshot=dict(state="running"),
        output=bytearray(),
        stops=0,
    )
    with lock:
        sessions[rid] = state

    def observe():
        for line in iter(lambda: child.stdout.readline(65536), b""):
            try:
                item = json.loads(line)
                if item == {"done": True}:
                    child.stdin.close()
                    break
                if not isinstance(item, dict) or type(item.get("line")) is not int:
                    continue
                with lock:
                    state["snapshot"] = {**item, "state": "paused"}
                    state["stops"] += 1
            except (ValueError, RecursionError):
                pass

    def logs():
        while block := child.stderr.read1(4096):
            with lock:
                state["output"].extend(block[: max(0, 65536 - len(state["output"]))])

    readers = [threading.Thread(target=fn, daemon=True) for fn in (observe, logs)]
    for t in readers:
        t.start()
    try:
        while child.poll() is None:
            lifecycle.checkpoint()
            try:
                child.wait(timeout=0.1)
            except subprocess.TimeoutExpired:
                pass
    finally:
        with lock:
            sessions.pop(rid, None)
        proc.terminate(child)
        child.stdin.close()
        for t in readers:
            t.join(1)
        for stream in (child.stdout, child.stderr):
            stream.close()
    output = db.redact(state["output"].decode("utf8", "replace"))
    row = db.record(
        "debug",
        dict(
            target=db.relative(db.path(v["path"])),
            action=v["adapter"],
            stops=state["stops"],
            exit_code=child.returncode,
            elapsed=round(time.monotonic() - start, 3),
        ),
    )
    if child.returncode or not state["stops"]:
        raise RuntimeError("Debugger did not complete normally. " + output[:1200])
    return dict(report=row, output=output)

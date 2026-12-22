"""Child-side Python debugger. No expression evaluation or network listener."""

import bdb
import json
import os
import queue
import re
import sys
import threading

commands = queue.Queue()
events = sys.stdout
source = os.path.abspath(sys.argv[1])
breaks, watches = json.loads(sys.argv[2])
sys.stdout = sys.stderr
pause = threading.Event()


def input_loop():
    for row in sys.stdin:
        if row.strip() == "pause":
            pause.set()
        else:
            commands.put(row.strip())


def value(name, x):
    if re.search("secret|token|password|key|auth|credential", name, re.I):
        return "[redacted]"
    if type(x) in (float, bool, type(None)):
        return repr(x)
    if type(x) is int and x.bit_length() < 1024:
        return str(x)
    if type(x) is str:
        return repr(x[:180])
    if type(x) in (list, tuple, dict, set, bytes):
        return "<" + type(x).__name__ + " length " + str(len(x)) + ">"
    return "<object>"


class Debugger(bdb.Bdb):
    def dispatch_line(self, frame):
        if pause.is_set() and frame.f_code.co_filename == source:
            pause.clear()
            self.set_step()
        return super().dispatch_line(frame)

    def user_line(self, frame):
        if frame.f_code.co_filename != source:
            self.set_return(frame)
            return
        visible = {
            k: value(k, v)
            for k, v in list(frame.f_locals.items())[:80]
            if not k.startswith("__")
        }
        stack = []
        current = frame
        while current and len(stack) < 32:
            if current.f_code.co_filename == source:
                stack.append(
                    dict(
                        file=source,
                        line=current.f_lineno,
                        function=current.f_code.co_name,
                    )
                )
            current = current.f_back
        watch = {
            k: value(k, frame.f_locals.get(k, frame.f_globals.get(k)))
            if k in frame.f_locals or k in frame.f_globals
            else "<unbound>"
            for k in watches
        }
        print(
            json.dumps(
                dict(line=frame.f_lineno, variables=visible, stack=stack, watches=watch)
            ),
            file=events,
            flush=True,
        )
        cmd = commands.get()
        if cmd == "into":
            self.set_step()
        elif cmd == "over":
            self.set_next(frame)
        elif cmd == "out":
            self.set_return(frame)
        elif cmd == "continue":
            # Keep tracing even without breakpoints so pause can interrupt a loop.
            self._set_stopinfo(self.botframe, None, -1)
        else:
            self.set_quit()


threading.Thread(target=input_loop, daemon=True).start()
debugger = Debugger()
for n in breaks:
    if debugger.set_break(source, n):
        raise ValueError("Invalid breakpoint")
sys.path.insert(0, os.path.dirname(source))
sys.argv = [source]
with open(source, "rb") as handle:
    code = compile(handle.read(), source, "exec")
debugger.run(code, {"__name__": "__main__", "__file__": source})

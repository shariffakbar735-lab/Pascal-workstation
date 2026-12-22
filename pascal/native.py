import os
import threading
from collections import deque


class NativeSession:
    """A user-operated PTY. Never registered as a workflow or model tool."""

    def __init__(self):
        self.lock = threading.Lock()
        self.chunks = deque(maxlen=256)
        self.closed = False
        if os.name == "nt":
            from winpty import PtyProcess

            self.process = PtyProcess.spawn(
                "powershell.exe -NoLogo -NoProfile", dimensions=(20, 100)
            )
        else:
            from ptyprocess import PtyProcessUnicode

            self.process = PtyProcessUnicode.spawn(
                [os.environ.get("SHELL", "/bin/sh"), "-i"],
                dimensions=(20, 100),
                env={**os.environ, "TERM": "xterm-256color"},
            )
        threading.Thread(target=self._read, daemon=True).start()

    def _read(self):
        try:
            while not self.closed:
                block = self.process.read(8192)
                if not block:
                    break
                with self.lock:
                    self.chunks.append(block)
        except (EOFError, OSError, RuntimeError):
            pass
        finally:
            self.closed = True

    def poll(self):
        with self.lock:
            output = "".join(self.chunks)
            self.chunks.clear()
        return {"output": output, "closed": self.closed}

    def write(self, text):
        if self.closed:
            raise ValueError("Shell session ended.")
        self.process.write(text)

    def resize(self, rows, cols):
        rows, cols = max(2, min(200, int(rows))), max(10, min(500, int(cols)))
        self.process.setwinsize(rows, cols)

    def close(self):
        self.closed = True
        self.process.close(force=True)

"""Bounded desktop scheduling and short-lived, session-private results."""

import threading
import time
from concurrent.futures import ThreadPoolExecutor, wait
from contextvars import copy_context
from dataclasses import replace

from . import engine, lifecycle, permissions, store


class Jobs:
    def __init__(self, session):
        self.session = session
        self.lock = threading.RLock()
        self.closed = False
        self.pool = ThreadPoolExecutor(
            max_workers=lifecycle.LIMITS["workers"][2], thread_name_prefix="pascal-run"
        )
        self.tasks = {}
        self.retries = {}

    def clean(self):
        with self.lock:
            now = time.monotonic()
            self.tasks = {k: v for k, v in self.tasks.items() if v[1] > now}
            self.retries = {k: v for k, v in self.retries.items() if v[1] > now}

    def submit(self, request):
        if (
            permissions.active_run.get()
            or request.source != "GUI"
            or request.session != self.session
        ):
            raise PermissionError("Only the local desktop may submit jobs here.")
        with self.lock:
            self.clean()
            if self.closed:
                raise RuntimeError("Workstation is closing.")
            if len(self.tasks) >= 300:
                raise RuntimeError(
                    "Collect earlier results before submitting more jobs."
                )
            token = lifecycle.owner_session.set(self.session)
            try:
                prepared = engine.prepare(request)
                run = prepared[-1]
                try:
                    future = self.pool.submit(
                        copy_context().run, engine.execute_prepared, *prepared
                    )
                except RuntimeError:
                    run.finish("failed", "worker_unavailable")
                    raise
                self.tasks[run.id] = (
                    future,
                    float("inf"),
                    run.project_id,
                    request.tool_id,
                )

                def done(f):
                    with self.lock:
                        if run.id in self.tasks:
                            self.tasks[run.id] = (
                                f,
                                time.monotonic() + 300,
                                run.project_id,
                                request.tool_id,
                            )
                        if (
                            not self.closed
                            and request.tool_id in lifecycle.SAFE
                            and not request.approval_id
                            and not f.cancelled()
                            and f.exception()
                        ):
                            if len(self.retries) >= 32:
                                self.retries.pop(next(iter(self.retries)))
                            self.retries[run.id] = (
                                prepared[0],
                                time.monotonic() + 300,
                                run.project_id,
                            )

                future.add_done_callback(done)
                return run.id
            finally:
                lifecycle.owner_session.reset(token)

    def retry(self, rid):
        with self.lock:
            self.clean()
            if rid not in self.retries or self.retries[rid][2] != store.scope.get():
                raise ValueError(
                    "Re-enter the original inputs to start another operation."
                )
            request = self.retries[rid][0]
            attempt = self.submit(replace(request, retry_of=rid, idempotency_key=None))
            self.retries.pop(rid, None)
            return attempt

    def result(self, rid):
        with self.lock:
            if rid not in self.tasks or self.tasks[rid][2] != store.scope.get():
                raise ValueError(
                    "Result already collected, expired or owned by another desktop."
                )
            future = self.tasks[rid][0]
            if not future.done():
                run = lifecycle.runs(rid)
                if self.tasks[rid][3] == "lab.interfaces":
                    from .netobserve import live_samples

                    run["sample"] = live_samples.get(rid)
                return {"ready": False, "run": run}
            tool = self.tasks.pop(rid)[3]
        result = future.result()
        if tool in {"knowledge.search", "knowledge.semantic"}:
            from . import retrieval

            with store.db() as c:
                c.execute("BEGIN")
                retrieval.verify(
                    c, [hit["reference"] for hit in result.value["results"]]
                )
        return {"ready": True, "value": result.value, "run_id": result.run_id}

    def close(self):
        with self.lock:
            self.closed = True
            pending = [task[0] for task in self.tasks.values()]
            self.retries.clear()
        lifecycle.shutdown(self.session)
        self.pool.shutdown(wait=False, cancel_futures=True)
        wait([f for f in pending if not f.done()], timeout=4)
        with self.lock:
            self.tasks.clear()

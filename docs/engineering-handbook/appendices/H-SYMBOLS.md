# H Symbols

[Handbook](../README.md) · [Previous](../appendices/G-CHANGE-AND-EXTENSION-EXAMPLES.md) · [Next](../appendices/I-TOOL-CATALOGUE.md)

[SOURCE VERIFIED] Declared Python classes, functions and methods with positional and keyword names, selected call targets, literal SQL tables and explicit exceptions. Nested scopes are qualified. Class calls include method bodies. Tests, external code and JS declarations are inventoried separately. Defaults and decorators remain in the linked source. Transaction tags flag explicit begin or store.db use, not commit success.


## examples/ai_project/run.py

Use the PASCAL CLI contract. No provider credentials or private PASCAL imports.

| Declaration | Source | Selected calls | SQL | Raises |
|---|---|---|---|---|
| `main()` | [examples/ai_project/run.py L9-L63](../../../examples/ai_project/run.py#L9-L63) | argparse.ArgumentParser, parser.add_argument, parser.parse_args, SystemExit, json.loads, subprocess.run, args.file.read_text, parser.error | — | SystemExit |


## pascal/desktop.py

Own the window, shell, jobs, session and HTTP dispatcher

| Declaration | Source | Selected calls | SQL | Raises |
|---|---|---|---|---|
| `Desktop class` | [pascal/desktop.py L41-L560](../../../pascal/desktop.py#L41-L560) | time.perf_counter, store.initialize, secrets.token_urlsafe, secrets.token_hex, jobs.Jobs, permissions.Reviewer, threading.Lock, threading.Event | activity, infra_reports, dev_reports, security_assessments, network_reports, schedules · tx | ValueError, RuntimeError, PermissionError |
| `Desktop.__init__(self)` | [pascal/desktop.py L42-L65](../../../pascal/desktop.py#L42-L65) | time.perf_counter, store.initialize, secrets.token_urlsafe, secrets.token_hex, jobs.Jobs, permissions.Reviewer, threading.Lock, threading.Event | — | — |
| `Desktop.state(self)` | [pascal/desktop.py L67-L89](../../../pascal/desktop.py#L67-L89) | catalog, host.dependencies, presentation.unavailable, presentation.pins, projects.recent, presentation.preferences, host.system_info, store.history | — | — |
| `Desktop.dispatch(self, op, d, epoch)` | [pascal/desktop.py L91-L143](../../../pascal/desktop.py#L91-L143) | time.perf_counter, lifecycle.owner_session.set, lifecycle.owner_stop.set, self.stop.is_set, cli.operations.RUNTIME.update, lifecycle.owner_stop.reset, lifecycle.owner_session.reset, RuntimeError | — | RuntimeError, PermissionError, ValueError |
| `Desktop._dispatch(self, op, d)` | [pascal/desktop.py L145-L549](../../../pascal/desktop.py#L145-L549) | op.startswith, ValueError, ExecutionRequest, execute_interactive, dev_debug.control, packets.control, projects.operator, machines.manage | activity, infra_reports, dev_reports, security_assessments, network_reports, schedules · tx | ValueError, PermissionError |
| `Desktop._dispatch.interactive(tool, values, handler)` | [pascal/desktop.py L148-L156](../../../pascal/desktop.py#L148-L156) | ExecutionRequest, execute_interactive | — | — |
| `Desktop._dispatch.clear()` | [pascal/desktop.py L315-L339](../../../pascal/desktop.py#L315-L339) | store.db, c.execute, security.scope, permissions.local_identity | activity, infra_reports, dev_reports, security_assessments, network_reports · tx | — |
| `Desktop._dispatch.run(plan)` | [pascal/desktop.py L421-L425](../../../pascal/desktop.py#L421-L425) | automation.run_snapshot, self.plans.pop, PermissionError | — | PermissionError |
| `Desktop._dispatch.open_shell()` | [pascal/desktop.py L434-L445](../../../pascal/desktop.py#L434-L445) | PermissionError, self.shell.close, NativeSession | — | PermissionError |
| `Desktop._dispatch.open_guide(url)` | [pascal/desktop.py L477-L479](../../../pascal/desktop.py#L477-L479) | webbrowser.open | — | — |
| `Desktop._dispatch.export(destination, text)` | [pascal/desktop.py L529-L544](../../../pascal/desktop.py#L529-L544) | ValueError, store.db, lab.read, PermissionError, packets.pcap, Path | — · tx | ValueError, PermissionError |
| `Desktop.close(self)` | [pascal/desktop.py L551-L560](../../../pascal/desktop.py#L551-L560) | self.stop.set, self.coordinator.shutdown, self.jobs.close, self.coordinator.drain, self.listener.close, self.scheduler.join, self.shell.close | — | — |
| `serve(desktop)` | [pascal/desktop.py L563-L653](../../../pascal/desktop.py#L563-L653) | ThreadingHTTPServer, threading.Thread, desktop.scheduler.start, self.send_response, self.send_header, self.end_headers, self.send_data, self.wfile.write | — | ValueError |
| `serve.Handler class` | [pascal/desktop.py L564-L638](../../../pascal/desktop.py#L564-L638) | self.send_response, self.send_header, self.end_headers, self.send_data, self.wfile.write, self.valid_host, self.send_error, p.read_bytes | — | ValueError |
| `serve.Handler.log_message(self, args)` | [pascal/desktop.py L565-L566](../../../pascal/desktop.py#L565-L566) | — | — | — |
| `serve.Handler.send_data(self, code, data, content_type)` | [pascal/desktop.py L568-L583](../../../pascal/desktop.py#L568-L583) | self.send_response, self.send_header, self.end_headers, self.wfile.write | — | — |
| `serve.Handler.valid_host(self)` | [pascal/desktop.py L585-L586](../../../pascal/desktop.py#L585-L586) | — | — | — |
| `serve.Handler.do_GET(self)` | [pascal/desktop.py L588-L601](../../../pascal/desktop.py#L588-L601) | self.send_data, self.valid_host, self.send_error, p.read_bytes, p.is_relative_to, p.is_file, ASSETS.resolve, mimetypes.guess_type | — | — |
| `serve.Handler.do_POST(self)` | [pascal/desktop.py L603-L638](../../../pascal/desktop.py#L603-L638) | self.send_data, self.send_error, json.loads, desktop.dispatch, self.valid_host, hmac.compare_digest, ValueError, self.rfile.read | — | ValueError |
| `launch(browser)` | [pascal/desktop.py L656-L666](../../../pascal/desktop.py#L656-L666) | _launch, store.record | — | — |
| `_launch(browser)` | [pascal/desktop.py L669-L694](../../../pascal/desktop.py#L669-L694) | Desktop, serve, store.record, app.close, server.shutdown, server.server_close, webbrowser.open, app.stop.wait | — | — |


## pascal/native.py

Create and control native terminal sessions

| Declaration | Source | Selected calls | SQL | Raises |
|---|---|---|---|---|
| `NativeSession class` | [pascal/native.py L6-L59](../../../pascal/native.py#L6-L59) | threading.Lock, deque, self.process.write, self.process.setwinsize, self.process.close, PtyProcess.spawn, PtyProcessUnicode.spawn, ''.join | — | ValueError |
| `NativeSession.__init__(self)` | [pascal/native.py L9-L27](../../../pascal/native.py#L9-L27) | threading.Lock, deque, PtyProcess.spawn, PtyProcessUnicode.spawn, threading.Thread | — | — |
| `NativeSession._read(self)` | [pascal/native.py L29-L40](../../../pascal/native.py#L29-L40) | self.process.read | — | — |
| `NativeSession.poll(self)` | [pascal/native.py L42-L46](../../../pascal/native.py#L42-L46) | ''.join, self.chunks.clear | — | — |
| `NativeSession.write(self, text)` | [pascal/native.py L48-L51](../../../pascal/native.py#L48-L51) | self.process.write, ValueError | — | ValueError |
| `NativeSession.resize(self, rows, cols)` | [pascal/native.py L53-L55](../../../pascal/native.py#L53-L55) | self.process.setwinsize | — | — |
| `NativeSession.close(self)` | [pascal/native.py L57-L59](../../../pascal/native.py#L57-L59) | self.process.close | — | — |


## pascal/automation.py

Compose legacy sequences and periodic jobs

| Declaration | Source | Selected calls | SQL | Raises |
|---|---|---|---|---|
| `validate_steps(steps, allow_saved_workflow)` | [pascal/automation.py L11-L39](../../../pascal/automation.py#L11-L39) | ValueError, permissions.check_delegation | — | ValueError |
| `as_text(value)` | [pascal/automation.py L42-L47](../../../pascal/automation.py#L42-L47) | json.dumps | — | — |
| `sequence(steps, text, source, identity)` | [pascal/automation.py L50-L86](../../../pascal/automation.py#L50-L86) | validate_steps, lifecycle.progress, lifecycle.checkpoint, lifecycle.step_number.set, as_text, execute, lifecycle.step_number.reset, ValueError | — | ValueError |
| `snapshot_plan(steps)` | [pascal/automation.py L92-L101](../../../pascal/automation.py#L92-L101) | validate_steps, ValueError | — | ValueError |
| `run_snapshot(plan, identity)` | [pascal/automation.py L104-L112](../../../pascal/automation.py#L104-L112) | json.loads, _reviewed_recipes.set, permissions.project_agent.set, sequence, _reviewed_recipes.reset, permissions.project_agent.reset | — | — |
| `workflow(name, text)` | [pascal/automation.py L122-L133](../../../pascal/automation.py#L122-L133) | tool, sequence, ValueError, f, caller.identity.partition | — | ValueError |
| `script_steps(body)` | [pascal/automation.py L136-L142](../../../pascal/automation.py#L136-L142) | body.splitlines, validate_steps, json.loads, line.lstrip | — | — |
| `script(name, text)` | [pascal/automation.py L152-L156](../../../pascal/automation.py#L152-L156) | tool, sequence, ValueError, script_steps, f | — | ValueError |
| `validate_plugin(manifest)` | [pascal/automation.py L159-L171](../../../pascal/automation.py#L159-L171) | validate_steps, ValueError, permissions.check_delegation, re.fullmatch | — | ValueError |
| `extension(name, text)` | [pascal/automation.py L181-L186](../../../pascal/automation.py#L181-L186) | tool, validate_plugin, sequence, ValueError, f | — | ValueError |
| `schedules()` | [pascal/automation.py L189-L197](../../../pascal/automation.py#L189-L197) | store.db, c.execute | schedules · tx | — |
| `schedule(name, recipe, seconds, text)` | [pascal/automation.py L200-L223](../../../pascal/automation.py#L200-L223) | ValueError, store.db, c.execute, time.time | schedules · tx | ValueError |
| `run_due(stop)` | [pascal/automation.py L226-L262](../../../pascal/automation.py#L226-L262) | store.db, c.execute, time.time, stop.is_set, projects.use, execute, permissions.local_identity | schedules, projects · tx | — |
| `scheduler(stop, session, cleanup, coordinator)` | [pascal/automation.py L265-L289](../../../pascal/automation.py#L265-L289) | lifecycle.owner_session.set, lifecycle.owner_stop.set, lifecycle.owner_stop.reset, lifecycle.owner_session.reset, stop.wait, lifecycle.recover, operations.tick, run_due | — | — |


## pascal/cli.py

Parse arguments, enter scoped invocation, register built-ins

| Declaration | Source | Selected calls | SQL | Raises |
|---|---|---|---|---|
| `_review(args, source)` | [pascal/cli.py L110-L137](../../../pascal/cli.py#L110-L137) | permissions.Reviewer, reviewer.inspect, view.pop, reviewer.decide, PermissionError, reviewer.history, ValueError, json.dumps | — | PermissionError, ValueError |
| `_import(args, source, session)` | [pascal/cli.py L140-L199](../../../pascal/cli.py#L140-L199) | json.dumps, ExecutionRequest, execute_interactive, ValueError, PermissionError, automation.validate_steps, automation.script_steps, store.db | docs · tx | ValueError, PermissionError |
| `_import.replace(name, document, previous)` | [pascal/cli.py L181-L189](../../../pascal/cli.py#L181-L189) | store.db, c.execute, PermissionError | docs · tx | PermissionError |
| `_runs(args, source)` | [pascal/cli.py L202-L248](../../../pascal/cli.py#L202-L248) | ValueError, PermissionError, lifecycle.runs, lifecycle.limits, lifecycle.events, lifecycle.cancel, lifecycle.reconcile, time.monotonic | — | ValueError, PermissionError |
| `invoke(argv, source, piped, session)` | [pascal/cli.py L251-L406](../../../pascal/cli.py#L251-L406) | args.pop, projects.opened, knowledge.manage, machines.invoke, ValueError, _review, _runs, next | — | ValueError, PermissionError |
| `console_line(line, source, session)` | [pascal/cli.py L409-L424](../../../pascal/cli.py#L409-L424) | shlex.shlex, invoke, ValueError, os.path.expandvars | — | ValueError |
| `main(argv)` | [pascal/cli.py L427-L474](../../../pascal/cli.py#L427-L474) | store.initialize, launch, automation.scheduler, readline.parse_and_bind, readline.set_completer, automation.as_text, threading.Event, invoke | — | — |


## pascal/engine.py

Shared registry, input validation, permission checks and execution log.

| Declaration | Source | Selected calls | SQL | Raises |
|---|---|---|---|---|
| `Registry class` | [pascal/engine.py L16-L38](../../../pascal/engine.py#L16-L38) | name.startswith, KeyError, self.extensions.resolve, self.extensions.specs | — | KeyError |
| `Registry.get(self, name, default)` | [pascal/engine.py L21-L24](../../../pascal/engine.py#L21-L24) | name.startswith, self.extensions.resolve | — | — |
| `Registry.__missing__(self, name)` | [pascal/engine.py L26-L30](../../../pascal/engine.py#L26-L30) | KeyError | — | KeyError |
| `Registry.__contains__(self, name)` | [pascal/engine.py L32-L33](../../../pascal/engine.py#L32-L33) | — | — | — |
| `Registry.scoped(self)` | [pascal/engine.py L35-L38](../../../pascal/engine.py#L35-L38) | self.extensions.specs | — | — |
| `ExecutionRequest class` | [pascal/engine.py L47-L60](../../../pascal/engine.py#L47-L60) | dataclass | — | — |
| `ExecutionResult class` | [pascal/engine.py L64-L68](../../../pascal/engine.py#L64-L68) | dataclass | — | — |
| `field(key, label, kind, default, choices, required, hint)` | [pascal/engine.py L71-L80](../../../pascal/engine.py#L71-L80) | — | — | — |
| `Tool class` | [pascal/engine.py L84-L95](../../../pascal/engine.py#L84-L95) | — | — | — |
| `tool(id, name, group, description, fields, output, permission, network, automated, platforms)` | [pascal/engine.py L98-L128](../../../pascal/engine.py#L98-L128) | Tool, RuntimeError | — | RuntimeError |
| `tool.register(fn)` | [pascal/engine.py L110-L126](../../../pascal/engine.py#L110-L126) | Tool, RuntimeError | — | RuntimeError |
| `catalog()` | [pascal/engine.py L131-L136](../../../pascal/engine.py#L131-L136) | asdict, REGISTRY.scoped | — | — |
| `execute(id, inputs, source, approved, approval_id, session)` | [pascal/engine.py L139-L144](../../../pascal/engine.py#L139-L144) | execute_request, ExecutionRequest | — | — |
| `execute_request(request)` | [pascal/engine.py L147-L148](../../../pascal/engine.py#L147-L148) | execute_prepared, prepare | — | — |
| `prepare(request)` | [pascal/engine.py L151-L172](../../../pascal/engine.py#L151-L172) | replace, request.tool_id.startswith, REGISTRY.extensions.handler, lifecycle.Run, PermissionError, request.inputs.copy | — | PermissionError |
| `execute_prepared(request, spec, handler, run)` | [pascal/engine.py L175-L193](../../../pascal/engine.py#L175-L193) | _dispatch, replace, lifecycle.Run | — | — |
| `execute_interactive(request, handler)` | [pascal/engine.py L196-L230](../../../pascal/engine.py#L196-L230) | Tool, PermissionError, _dispatch, field, lifecycle.Run | — | PermissionError |
| `_dispatch(request, spec, handler, attempt)` | [pascal/engine.py L233-L411](../../../pascal/engine.py#L233-L411) | time.monotonic, lifecycle.current.set, permissions.active_run.set, attempt.enter, permissions.describe, attempt.start, permissions.active_caller.set, json.dumps | — | ValueError, PermissionError |


## pascal/jobs.py

Bounded desktop scheduling and short-lived, session-private results.

| Declaration | Source | Selected calls | SQL | Raises |
|---|---|---|---|---|
| `Jobs class` | [pascal/jobs.py L12-L138](../../../pascal/jobs.py#L12-L138) | threading.RLock, ThreadPoolExecutor, future.result, lifecycle.shutdown, self.pool.shutdown, wait, time.monotonic, PermissionError | — · tx | PermissionError, RuntimeError, ValueError |
| `Jobs.__init__(self, session)` | [pascal/jobs.py L13-L21](../../../pascal/jobs.py#L13-L21) | threading.RLock, ThreadPoolExecutor | — | — |
| `Jobs.clean(self)` | [pascal/jobs.py L23-L27](../../../pascal/jobs.py#L23-L27) | time.monotonic | — | — |
| `Jobs.submit(self, request)` | [pascal/jobs.py L29-L89](../../../pascal/jobs.py#L29-L89) | PermissionError, self.clean, lifecycle.owner_session.set, RuntimeError, engine.prepare, future.add_done_callback, lifecycle.owner_session.reset, self.pool.submit | — | PermissionError, RuntimeError |
| `Jobs.submit.done(f)` | [pascal/jobs.py L62-L84](../../../pascal/jobs.py#L62-L84) | f.exception, f.cancelled, self.retries.pop, time.monotonic, next, iter | — | — |
| `Jobs.retry(self, rid)` | [pascal/jobs.py L91-L101](../../../pascal/jobs.py#L91-L101) | self.clean, self.submit, self.retries.pop, ValueError, replace | — | ValueError |
| `Jobs.result(self, rid)` | [pascal/jobs.py L103-L127](../../../pascal/jobs.py#L103-L127) | future.result, ValueError, future.done, lifecycle.runs, self.tasks.pop, store.db, c.execute, retrieval.verify | — · tx | ValueError |
| `Jobs.close(self)` | [pascal/jobs.py L129-L138](../../../pascal/jobs.py#L129-L138) | lifecycle.shutdown, self.pool.shutdown, wait, self.retries.clear, self.tasks.clear, f.done | — | — |


## pascal/lifecycle.py

Durable attempts, ordered events and cooperative execution context.

| Declaration | Source | Selected calls | SQL | Raises |
|---|---|---|---|---|
| `Cancelled class` | [pascal/lifecycle.py L83-L84](../../../pascal/lifecycle.py#L83-L84) | — | — | — |
| `DeadlineExceeded class` | [pascal/lifecycle.py L87-L88](../../../pascal/lifecycle.py#L87-L88) | — | — | — |
| `DuplicateRun class` | [pascal/lifecycle.py L91-L94](../../../pascal/lifecycle.py#L91-L94) | — | — | — |
| `DuplicateRun.__init__(self, run_id)` | [pascal/lifecycle.py L92-L94](../../../pascal/lifecycle.py#L92-L94) | — | — | — |
| `limits(c)` | [pascal/lifecycle.py L97-L99](../../../pascal/lifecycle.py#L97-L99) | validate_limits, store.profile, store.prefs | — | — |
| `validate_limits(data)` | [pascal/lifecycle.py L102-L111](../../../pascal/lifecycle.py#L102-L111) | ValueError, LIMITS.keys | — | ValueError |
| `_get(c, rid)` | [pascal/lifecycle.py L114-L118](../../../pascal/lifecycle.py#L114-L118) | ValueError, c.execute | runs | ValueError |
| `_event(c, rid, kind, detail)` | [pascal/lifecycle.py L121-L127](../../../pascal/lifecycle.py#L121-L127) | c.execute, time.time | runs, run_events | — |
| `move(c, rid, state, kind, detail, updates)` | [pascal/lifecycle.py L130-L146](../../../pascal/lifecycle.py#L130-L146) | ','.join, _event, _get, ValueError, updates.setdefault, RuntimeError, time.time, c.execute | runs | ValueError, RuntimeError |
| `_uncertain(c, rid, reason)` | [pascal/lifecycle.py L149-L157](../../../pascal/lifecycle.py#L149-L157) | move | — | — |
| `_check_user(c, rid)` | [pascal/lifecycle.py L160-L168](../../../pascal/lifecycle.py#L160-L168) | _get, PermissionError, permissions.local_identity | — | PermissionError |
| `_prune(c, count)` | [pascal/lifecycle.py L171-L185](../../../pascal/lifecycle.py#L171-L185) | c.execute | runs, agent_runs, rm_dispatch, rm_receipts, run_events | — |
| `_stop(row)` | [pascal/lifecycle.py L188-L192](../../../pascal/lifecycle.py#L188-L192) | Cancelled, DeadlineExceeded | — | Cancelled, DeadlineExceeded |
| `Run class` | [pascal/lifecycle.py L195-L451](../../../pascal/lifecycle.py#L195-L451) | permissions.Caller.local, time.monotonic, os.getpid, permissions.local_identity, time.thread_time, _stop, self.check, uuid4 | run_keys, approvals, runs · tx | PermissionError, RuntimeError, Cancelled, DeadlineExceeded, ValueError, DuplicateRun |
| `Run.__init__(self, request, spec, delay)` | [pascal/lifecycle.py L196-L360](../../../pascal/lifecycle.py#L196-L360) | permissions.Caller.local, time.monotonic, os.getpid, permissions.local_identity, uuid4, PermissionError, store.db, c.execute | run_keys, approvals, runs · tx | PermissionError, RuntimeError, Cancelled, ValueError, DuplicateRun |
| `Run.enter(self)` | [pascal/lifecycle.py L362-L387](../../../pascal/lifecycle.py#L362-L387) | time.thread_time, PermissionError, time.monotonic, self.check, time.sleep, recover, store.db, c.execute | runs · tx | PermissionError |
| `Run.check(self)` | [pascal/lifecycle.py L389-L398](../../../pascal/lifecycle.py#L389-L398) | _stop, store.db, _get, cancel, Cancelled, time.monotonic, DeadlineExceeded | — · tx | Cancelled, DeadlineExceeded |
| `Run.start(self, action)` | [pascal/lifecycle.py L400-L419](../../../pascal/lifecycle.py#L400-L419) | self.check, store.db, c.execute, _stop, permissions._check_policy, move, _get, projects.root | — · tx | PermissionError |
| `Run.finish(self, state, error, result, uncertain)` | [pascal/lifecycle.py L421-L451](../../../pascal/lifecycle.py#L421-L451) | store.db, c.execute, _get, _uncertain, move, _prune, time.thread_time | runs · tx | — |
| `checkpoint()` | [pascal/lifecycle.py L454-L457](../../../pascal/lifecycle.py#L454-L457) | run.check | — | — |
| `progress(done, total, unit)` | [pascal/lifecycle.py L460-L486](../../../pascal/lifecycle.py#L460-L486) | time.monotonic, run.check, ValueError, store.db, c.execute, _get, _stop, _event | runs · tx | ValueError |
| `remaining(maximum)` | [pascal/lifecycle.py L489-L494](../../../pascal/lifecycle.py#L489-L494) | run.check, time.monotonic | — | — |
| `approval_changed(c, row)` | [pascal/lifecycle.py L497-L531](../../../pascal/lifecycle.py#L497-L531) | _stop, move, c.execute, _get | runs | — |
| `consume(c, rid, aid, effect)` | [pascal/lifecycle.py L534-L548](../../../pascal/lifecycle.py#L534-L548) | _get, _stop, move, PermissionError, c.execute | runs | PermissionError |
| `_cancel(c, rid, reason)` | [pascal/lifecycle.py L551-L579](../../../pascal/lifecycle.py#L551-L579) | c.execute, permissions.close_review, move | runs | — |
| `cancel(rid, reason, internal)` | [pascal/lifecycle.py L582-L588](../../../pascal/lifecycle.py#L582-L588) | store.db, c.execute, _cancel, _check_user, _get | — · tx | — |
| `shutdown(session)` | [pascal/lifecycle.py L591-L601](../../../pascal/lifecycle.py#L591-L601) | store.db, c.execute, _cancel | runs · tx | — |
| `_alive(pid, birth)` | [pascal/lifecycle.py L604-L615](../../../pascal/lifecycle.py#L604-L615) | psutil.Process, proc.is_running, abs, proc.status, proc.create_time | — | — |
| `recover()` | [pascal/lifecycle.py L618-L657](../../../pascal/lifecycle.py#L618-L657) | store.db, c.execute, recover_locked, knowledge.recover, remote.recover, move, _alive, _uncertain | runs, approvals · tx | — |
| `reconcile(rid, outcome)` | [pascal/lifecycle.py L660-L678](../../../pascal/lifecycle.py#L660-L678) | ValueError, store.db, c.execute, _check_user, move, permissions.local_identity | — · tx | ValueError |
| `_public(row)` | [pascal/lifecycle.py L681-L696](../../../pascal/lifecycle.py#L681-L696) | json.loads, d.pop, time.time | — | — |
| `runs(rid)` | [pascal/lifecycle.py L699-L720](../../../pascal/lifecycle.py#L699-L720) | permissions.local_identity, store.db, _check_user, _public, c.execute | runs, approvals · tx | — |
| `events(rid, after)` | [pascal/lifecycle.py L723-L735](../../../pascal/lifecycle.py#L723-L735) | store.db, _check_user, c.execute, permissions.local_identity | runs, run_events · tx | — |


## pascal/toolkit.py

Supply standalone transformation and utility handlers

| Declaration | Source | Selected calls | SQL | Raises |
|---|---|---|---|---|
| `choice(key, label, choices)` | [pascal/toolkit.py L26-L27](../../../pascal/toolkit.py#L26-L27) | f | — | — |
| `format_json(text, mode)` | [pascal/toolkit.py L48-L57](../../../pascal/toolkit.py#L48-L57) | tool, json.loads, json.dumps, f, choice, ValueError | — | — |
| `regex_test(pattern, text, flags)` | [pascal/toolkit.py L77-L89](../../../pascal/toolkit.py#L77-L89) | tool, f, choice, m.start, m.end, islice, m.groups, regex.finditer | — | — |
| `syntax(text)` | [pascal/toolkit.py L100-L102](../../../pascal/toolkit.py#L100-L102) | tool, ast.parse | — | — |
| `encoding(format, mode, text)` | [pascal/toolkit.py L118-L138](../../../pascal/toolkit.py#L118-L138) | tool, text.encode, ''.join, unquote, html.unescape, choice, re.search, ValueError | — | ValueError |
| `transform(mode, text)` | [pascal/toolkit.py L163-L173](../../../pascal/toolkit.py#L163-L173) | tool, text.upper, text.lower, '\n'.join, normalized.replace, choice, text.replace, text.splitlines | — | — |
| `hash_text(algorithm, text)` | [pascal/toolkit.py L185-L186](../../../pascal/toolkit.py#L185-L186) | tool, hashlib.new, text.encode | — | — |
| `hmac_sign(algorithm, key, text)` | [pascal/toolkit.py L197-L198](../../../pascal/toolkit.py#L197-L198) | tool, f, hmac.new, key.encode, text.encode | — | — |
| `random_value(length)` | [pascal/toolkit.py L210-L214](../../../pascal/toolkit.py#L210-L214) | tool, secrets.token_hex, ValueError, f | — | ValueError |
| `password_inspect(password)` | [pascal/toolkit.py L224-L235](../../../pascal/toolkit.py#L224-L235) | tool, f, password.lower | — | — |
| `jwt_decode(text)` | [pascal/toolkit.py L245-L254](../../../pascal/toolkit.py#L245-L254) | tool, ValueError, json.loads, decode, f, base64.urlsafe_b64decode | — | ValueError |
| `inspect_url(url)` | [pascal/toolkit.py L265-L274](../../../pascal/toolkit.py#L265-L274) | tool, urlsplit, parse_qsl, f | — | — |
| `cookie(text)` | [pascal/toolkit.py L285-L301](../../../pascal/toolkit.py#L285-L301) | tool, SimpleCookie, c.load, ValueError | — | ValueError |
| `ip_calc(address)` | [pascal/toolkit.py L312-L324](../../../pascal/toolkit.py#L312-L324) | tool, ipaddress.ip_interface, f | — | — |
| `dns_lookup(host, record)` | [pascal/toolkit.py L335-L342](../../../pascal/toolkit.py#L335-L342) | tool, dns.resolver.resolve, choice, lifecycle.remaining, r.to_text | — | — |
| `tls_inspect(host)` | [pascal/toolkit.py L353-L360](../../../pascal/toolkit.py#L353-L360) | tool, socket.create_connection, lifecycle.remaining, tls.version, tls.getpeercert, ssl.create_default_context, tls.cipher | — | — |
| `headers_inspect(text)` | [pascal/toolkit.py L372-L393](../../../pascal/toolkit.py#L372-L393) | tool, f, text.splitlines | — | — |
| `NoRedirect class` | [pascal/toolkit.py L396-L398](../../../pascal/toolkit.py#L396-L398) | — | — | — |
| `NoRedirect.redirect_request(self, req, fp, code, msg, headers, newurl)` | [pascal/toolkit.py L397-L398](../../../pascal/toolkit.py#L397-L398) | — | — | — |
| `http_send(method, url, query, headers, token, body)` | [pascal/toolkit.py L419-L421](../../../pascal/toolkit.py#L419-L421) | tool, http_request, send_request | — | — |
| `http_request(method, url, query, headers, token, body)` | [pascal/toolkit.py L424-L462](../../../pascal/toolkit.py#L424-L462) | urlsplit, query.splitlines, urlunsplit, headers.splitlines, Request, ValueError, parsed._replace, line.partition | — | ValueError, PermissionError |
| `send_request(req)` | [pascal/toolkit.py L465-L482](../../../pascal/toolkit.py#L465-L482) | time.monotonic, r.read, round, raw[:262144].decode, build_opener, lifecycle.remaining, NoRedirect, r.headers.get_content_charset | — | — |


## pascal/permissions.py

Local execution policy and single-use approvals. Only trusted adapters select a caller.

| Declaration | Source | Selected calls | SQL | Raises |
|---|---|---|---|---|
| `local_identity()` | [pascal/permissions.py L66-L74](../../../pascal/permissions.py#L66-L74) | ctypes.create_unicode_buffer, ctypes.c_ulong, ctypes.windll.secur32.GetUserNameExW, PermissionError, ctypes.byref, os.getuid | — | PermissionError |
| `Caller class` | [pascal/permissions.py L78-L85](../../../pascal/permissions.py#L78-L85) | dataclass, local_identity, cls | — | — |
| `Caller.local(cls, kind, session)` | [pascal/permissions.py L83-L85](../../../pascal/permissions.py#L83-L85) | local_identity, cls | — | — |
| `Action class` | [pascal/permissions.py L89-L97](../../../pascal/permissions.py#L89-L97) | dataclass | — | — |
| `PendingApproval class` | [pascal/permissions.py L100-L116](../../../pascal/permissions.py#L100-L116) | — | — | — |
| `PendingApproval.__init__(self, record)` | [pascal/permissions.py L101-L108](../../../pascal/permissions.py#L101-L108) | — | — | — |
| `PendingApproval.response(self)` | [pascal/permissions.py L110-L116](../../../pascal/permissions.py#L110-L116) | — | — | — |
| `_canonical(value)` | [pascal/permissions.py L119-L122](../../../pascal/permissions.py#L119-L122) | json.dumps | — | — |
| `_protected_path(path)` | [pascal/permissions.py L125-L150](../../../pascal/permissions.py#L125-L150) | PermissionError, os.path.samestat, store.data_dir, path.resolve, internal.stat, path.stat | — | PermissionError |
| `_docker_scope()` | [pascal/permissions.py L153-L166](../../../pascal/permissions.py#L153-L166) | Path, config.is_file, json.loads, Path.home, config.read_text, hashlib.sha256, endpoint.encode | — | — |
| `check_delegation(spec, kind)` | [pascal/permissions.py L169-L175](../../../pascal/permissions.py#L169-L175) | PermissionError | — | PermissionError |
| `_resource_identity(values)` | [pascal/permissions.py L178-L199](../../../pascal/permissions.py#L178-L199) | Path, path.stat, path.parent.stat | — | — |
| `security_namespace()` | [pascal/permissions.py L202-L206](../../../pascal/permissions.py#L202-L206) | hashlib.sha256, socket.gethostname | — | — |
| `knowledge_access(c, agent)` | [pascal/permissions.py L209-L260](../../../pascal/permissions.py#L209-L260) | local_identity, store.check_scope, c.execute, claim.check, PermissionError, json.loads, memories.add, time.time | kb_collections, kb_access, kb_memory | PermissionError |
| `describe(spec, values, caller)` | [pascal/permissions.py L263-L523](../../../pascal/permissions.py#L263-L523) | tool.startswith, Action, worker.policy, PermissionError, check_delegation, projects.root, extensions.authorize, capabilities.add | — · tx | PermissionError, ValueError |
| `_policy(c, pid)` | [pascal/permissions.py L526-L553](../../../pascal/permissions.py#L526-L553) | store.profile, PermissionError, c.execute | authorization_state | PermissionError |
| `_check_policy(policy, capabilities)` | [pascal/permissions.py L556-L563](../../../pascal/permissions.py#L556-L563) | PermissionError | — | PermissionError |
| `check_access(capabilities)` | [pascal/permissions.py L566-L569](../../../pascal/permissions.py#L566-L569) | store.db, _check_policy, _policy | — · tx | — |
| `_key(c, create)` | [pascal/permissions.py L572-L597](../../../pascal/permissions.py#L572-L597) | path.is_symlink, path.read_bytes, store.data_dir, PermissionError, path.exists, os.fdopen, f.write, f.flush | approvals, objectives | PermissionError |
| `_mac(key, purpose, value)` | [pascal/permissions.py L600-L603](../../../pascal/permissions.py#L600-L603) | hmac.new, _canonical | — | — |
| `_preview(key, approval_id, values)` | [pascal/permissions.py L606-L623](../../../pascal/permissions.py#L606-L623) | secrets.token_bytes, AESGCM, cipher.encrypt, urlsplit, hmac.digest, _canonical, approval_id.encode, base64.b64encode | — | — |
| `_signature(key, row)` | [pascal/permissions.py L626-L636](../../../pascal/permissions.py#L626-L636) | _mac | — | — |
| `_write(c, key, row, new)` | [pascal/permissions.py L639-L659](../../../pascal/permissions.py#L639-L659) | _signature, lifecycle.approval_changed, ','.join, c.execute, sqlite3.IntegrityError | approvals | sqlite3.IntegrityError |
| `_load(c, key, approval_id)` | [pascal/permissions.py L662-L705](../../../pascal/permissions.py#L662-L705) | PermissionError, hmac.compare_digest, c.execute, _signature, row['caller_id'].partition | approvals, approval_receipts | PermissionError |
| `_refresh(c, key, row, policy, now)` | [pascal/permissions.py L708-L718](../../../pascal/permissions.py#L708-L718) | row.update, _write | — | — |
| `_fingerprint(key, action, values)` | [pascal/permissions.py L721-L727](../../../pascal/permissions.py#L721-L727) | _mac, {'file.read', 'directory.read'}.intersection, _resource_identity | — | — |
| `close_review(c, approval_id, refresh_only)` | [pascal/permissions.py L730-L748](../../../pascal/permissions.py#L730-L748) | _key, _load, time.time, _refresh, _policy, row.update, _write, local_identity | — | — |
| `authorize(action, values, run_id, parent_run_id, approval_id)` | [pascal/permissions.py L751-L844](../../../pascal/permissions.py#L751-L844) | PermissionError, check_access, store.db, c.execute, _policy, _check_policy, _key, PendingApproval | approval_receipts · tx | PermissionError, PendingApproval, sqlite3.IntegrityError |
| `check_dispatch(spec, values, action, receipt)` | [pascal/permissions.py L847-L860](../../../pascal/permissions.py#L847-L860) | describe, store.db, _key, PermissionError, _fingerprint, time.time, _policy | — · tx | PermissionError |
| `finish(approval_id, run_id, outcome)` | [pascal/permissions.py L863-L875](../../../pascal/permissions.py#L863-L875) | store.db, c.execute, _key, _load, row.update, _write, PermissionError, time.time | — · tx | PermissionError |
| `_public(row)` | [pascal/permissions.py L878-L881](../../../pascal/permissions.py#L878-L881) | json.loads | — | — |
| `Reviewer class` | [pascal/permissions.py L884-L1002](../../../pascal/permissions.py#L884-L1002) | local_identity, secrets.token_bytes, PermissionError, store.db, c.execute, _key, _load, self._check | approvals · tx | PermissionError, ValueError |
| `Reviewer.__init__(self, channel)` | [pascal/permissions.py L890-L895](../../../pascal/permissions.py#L890-L895) | local_identity, secrets.token_bytes, PermissionError | — | PermissionError |
| `Reviewer._check(self, row)` | [pascal/permissions.py L897-L906](../../../pascal/permissions.py#L897-L906) | PermissionError, local_identity, row['caller_id'].partition | — | PermissionError |
| `Reviewer.inspect(self, approval_id)` | [pascal/permissions.py L908-L949](../../../pascal/permissions.py#L908-L949) | store.db, c.execute, _key, _load, self._check, _refresh, _public, _policy | — · tx | ValueError |
| `Reviewer.decide(self, approval_id, decision, review_token)` | [pascal/permissions.py L951-L982](../../../pascal/permissions.py#L951-L982) | PermissionError, ValueError, store.db, c.execute, _key, _load, self._check, _mac | — · tx | PermissionError, ValueError |
| `Reviewer.history(self)` | [pascal/permissions.py L984-L1002](../../../pascal/permissions.py#L984-L1002) | store.db, c.execute, _key, _policy, _load, self._check, _refresh, time.time | approvals · tx | — |


## pascal/projects.py

Local project catalog. Only trusted adapters may enter or change scope.

| Declaration | Source | Selected calls | SQL | Raises |
|---|---|---|---|---|
| `operator()` | [pascal/projects.py L80-L82](../../../pascal/projects.py#L80-L82) | PermissionError | — | PermissionError |
| `_identity(p)` | [pascal/projects.py L85-L87](../../../pascal/projects.py#L85-L87) | p.stat | — | — |
| `get(pid, c, archived)` | [pascal/projects.py L90-L102](../../../pascal/projects.py#L90-L102) | PermissionError, json.loads, store.db, get, c.execute, permissions.local_identity | projects · tx | PermissionError |
| `root(p)` | [pascal/projects.py L105-L113](../../../pascal/projects.py#L105-L113) | Path, PermissionError, path.is_dir, path.resolve, _identity | — | PermissionError |
| `use(pid)` | [pascal/projects.py L117-L128](../../../pascal/projects.py#L117-L128) | store.scope.set, operator, get, store.scope.reset, PermissionError | — | PermissionError |
| `_log(c, pid, event)` | [pascal/projects.py L131-L135](../../../pascal/projects.py#L131-L135) | c.execute, time.time, permissions.local_identity | project_activity | — |
| `recent()` | [pascal/projects.py L138-L148](../../../pascal/projects.py#L138-L148) | operator, store.db, c.execute, permissions.local_identity | projects · tx | — |
| `activity(pid)` | [pascal/projects.py L151-L162](../../../pascal/projects.py#L151-L162) | operator, store.db, get, c.execute | project_activity · tx | — |
| `opened(pid)` | [pascal/projects.py L165-L173](../../../pascal/projects.py#L165-L173) | operator, store.db, c.execute, get, root, _log, time.time | projects · tx | — |
| `_link(p)` | [pascal/projects.py L176-L180](../../../pascal/projects.py#L176-L180) | p.lstat, stat.S_ISLNK, getattr | — | — |
| `_folder(value)` | [pascal/projects.py L183-L198](../../../pascal/projects.py#L183-L198) | p.resolve, value.startswith, ValueError, _link, p.is_relative_to, PermissionError, Path, p.is_dir | — | ValueError, PermissionError |
| `resolve(value, project)` | [pascal/projects.py L201-L243](../../../pascal/projects.py#L201-L243) | root, Path, path.resolve, PermissionError, raw.is_absolute, path.relative_to, resolved.is_relative_to, get | — | PermissionError |
| `_markers(path)` | [pascal/projects.py L246-L256](../../../pascal/projects.py#L246-L256) | marker.exists, _link, marker.is_dir, marker.is_file | — | — |
| `discover(directory)` | [pascal/projects.py L259-L300](../../../pascal/projects.py#L259-L300) | operator, _folder, PermissionError, stack.pop, _markers, _link, os.scandir, path.resolve | — | PermissionError |
| `_text(value, n)` | [pascal/projects.py L303-L306](../../../pascal/projects.py#L303-L306) | ValueError | — | ValueError |
| `_profile(p, updates)` | [pascal/projects.py L309-L387](../../../pascal/projects.py#L309-L387) | root, resolve, ValueError, _text, repo.is_dir, repo.relative_to, DEFAULTS.keys, re.fullmatch | — | ValueError |
| `register(name, directory, profile, imported)` | [pascal/projects.py L390-L439](../../../pascal/projects.py#L390-L439) | operator, _folder, _text, _identity, _profile, get, PermissionError, ValueError | kb_sources, kb_collections, projects · tx | PermissionError, ValueError |
| `configure(pid, updates, name, revision)` | [pascal/projects.py L442-L461](../../../pascal/projects.py#L442-L461) | operator, get, PermissionError, store.db, c.execute, _profile, _log, _invalidate | projects · tx | PermissionError, ValueError |
| `_invalidate(c, pid)` | [pascal/projects.py L464-L469](../../../pascal/projects.py#L464-L469) | permissions.close_review, c.execute | approvals | — |
| `change_status(pid, action, confirmation)` | [pascal/projects.py L472-L534](../../../pascal/projects.py#L472-L534) | operator, PermissionError, store.db, c.execute, get, _log, _remove_keys, ValueError | objectives, runs, infra_profiles, infra_reports, dev_profiles, dev_reports, security_assessments, network_reports, rm_grants, kb_access, agent_grants, schedules, docs, projects · tx | PermissionError, ValueError |
| `export_profile(pid)` | [pascal/projects.py L537-L557](../../../pascal/projects.py#L537-L557) | operator, get, PermissionError | — | PermissionError |
| `credential_service(pid)` | [pascal/projects.py L560-L562](../../../pascal/projects.py#L560-L562) | — | — | — |
| `_remove_keys(c, pid)` | [pascal/projects.py L565-L571](../../../pascal/projects.py#L565-L571) | credential_service, c.execute, keyring.get_password, keyring.delete_password | docs | — |
| `git_boundary(repo, p, values)` | [pascal/projects.py L574-L619](../../../pascal/projects.py#L574-L619) | resolve, config.exists, PermissionError, meta.exists, meta.is_dir, config.read_text, re.search, file.is_dir | — | PermissionError |
| `_read(path)` | [pascal/projects.py L622-L626](../../../pascal/projects.py#L622-L626) | resolve, path.read_text, ValueError, path.is_file, path.stat | — | ValueError |
| `manifest_data(path)` | [pascal/projects.py L629-L658](../../../pascal/projects.py#L629-L658) | Path, resolve, _read, _markers, file.is_file, json.loads, re.match, text.splitlines | — | — |
| `inspect_environment(profile)` | [pascal/projects.py L661-L700](../../../pascal/projects.py#L661-L700) | resolve, cfg.is_file, lib.is_dir, candidates.extend, site.is_dir, line.partition, _read, re.fullmatch | — | — |
| `management(action, data)` | [pascal/projects.py L703-L747](../../../pascal/projects.py#L703-L747) | operator, ValueError, PermissionError, recent, get, discover, register, activity | — | ValueError, PermissionError |
| `invoke(args)` | [pascal/projects.py L750-L774](../../../pascal/projects.py#L750-L774) | ValueError, management, json.loads, _read | — | ValueError |
| `_origin(url)` | [pascal/projects.py L777-L788](../../../pascal/projects.py#L777-L788) | urlsplit, PermissionError, re.fullmatch | — | PermissionError |
| `secret(action, name, origin, value)` | [pascal/projects.py L791-L830](../../../pascal/projects.py#L791-L830) | operator, credential_service, PermissionError, store.db, c.execute, get, _invalidate, _log | docs, projects · tx | PermissionError, ValueError |
| `token_for(token, url)` | [pascal/projects.py L833-L845](../../../pascal/projects.py#L833-L845) | keyring.get_password, token.startswith, PermissionError, credential_service, token.partition, _origin | — | PermissionError |


## pascal/agent_runtime.py

Supervised runtime. Registry children are the only tool and provider boundary.

| Declaration | Source | Selected calls | SQL | Raises |
|---|---|---|---|---|
| `TaskError class` | [pascal/agent_runtime.py L21-L22](../../../pascal/agent_runtime.py#L21-L22) | — | — | — |
| `Claim class` | [pascal/agent_runtime.py L26-L116](../../../pascal/agent_runtime.py#L26-L116) | dataclass, agents.require, self.check, c.execute, self.log, event, PermissionError, lifecycle.Cancelled | agent_tasks, objectives, agent_runs, delegations | PermissionError, lifecycle.Cancelled |
| `Claim.check(self, c, tool)` | [pascal/agent_runtime.py L37-L91](../../../pascal/agent_runtime.py#L37-L91) | agents.require, PermissionError, lifecycle.Cancelled, studio.authorize, allowed.add, allowed.update, c.execute, permissions.local_identity | agent_tasks, objectives | PermissionError, lifecycle.Cancelled |
| `Claim.attach(self, c, run, request)` | [pascal/agent_runtime.py L93-L106](../../../pascal/agent_runtime.py#L93-L106) | self.check, c.execute, self.log, PermissionError | agent_runs | PermissionError |
| `Claim.log(self, c, kind, detail)` | [pascal/agent_runtime.py L108-L109](../../../pascal/agent_runtime.py#L108-L109) | event | — | — |
| `Claim.status(self, c, state)` | [pascal/agent_runtime.py L111-L116](../../../pascal/agent_runtime.py#L111-L116) | c.execute | agent_tasks, delegations | — |
| `run_task(t, payload, session)` | [pascal/agent_runtime.py L119-L144](../../../pascal/agent_runtime.py#L119-L144) | Claim, permissions.agent_claim.set, engine.ExecutionRequest, permissions.agent_claim.reset, engine.execute_request | — | — |
| `_gate(claim)` | [pascal/agent_runtime.py L147-L154](../../../pascal/agent_runtime.py#L147-L154) | lifecycle.checkpoint, time.sleep, store.db, claim.check, graph._objective | — · tx | — |
| `invoke(claim, tool, args)` | [pascal/agent_runtime.py L157-L198](../../../pascal/agent_runtime.py#L157-L198) | _gate, engine.execute_request, call, engine.ExecutionRequest, store.db, c.execute, claim.check, claim.status | — · tx | lifecycle.Cancelled, TaskError |
| `invoke.call(aid)` | [pascal/agent_runtime.py L160-L165](../../../pascal/agent_runtime.py#L160-L165) | engine.execute_request, engine.ExecutionRequest | — | — |
| `_source(path)` | [pascal/agent_runtime.py L201-L233](../../../pascal/agent_runtime.py#L201-L233) | projects.resolve, file.read_bytes, PermissionError, ValueError, raw.decode, file.suffix.lower, file.is_file, part.startswith | — | PermissionError, ValueError |
| `read_source(path)` | [pascal/agent_runtime.py L243-L244](../../../pascal/agent_runtime.py#L243-L244) | tool, _source, field | — | — |
| `edit(path, original_sha256, replacement)` | [pascal/agent_runtime.py L255-L276](../../../pascal/agent_runtime.py#L255-L276) | tool, projects.resolve, replacement.encode, tempfile.mkstemp, TaskError, os.chmod, lifecycle.checkpoint, os.replace | — | TaskError |
| `_provider(kind, endpoint)` | [pascal/agent_runtime.py L279-L296](../../../pascal/agent_runtime.py#L279-L296) | TaskError, keyring.get_password, assistant.providers.enabled, assistant.providers.identity, projects.credential_service | — | TaskError |
| `analyze(kind, endpoint, model, instructions, context)` | [pascal/agent_runtime.py L311-L388](../../../pascal/agent_runtime.py#L311-L388) | tool, _provider, store.db, PermissionError, assistant.complete, json.loads, field, claim.check | — · tx | PermissionError, TaskError, ValueError |
| `_context(c, claim, payload)` | [pascal/agent_runtime.py L391-L420](../../../pascal/agent_runtime.py#L391-L420) | graph._objective, graph._deps, unseal, PermissionError, c.execute | agent_tasks | PermissionError |
| `_interpret(claim, cfg, context)` | [pascal/agent_runtime.py L423-L478](../../../pascal/agent_runtime.py#L423-L478) | permissions.check_access, _provider, TaskError, json.dumps, store.db, claim.log, invoke | — · tx | TaskError |
| `_evidence(tool, run)` | [pascal/agent_runtime.py L481-L499](../../../pascal/agent_runtime.py#L481-L499) | tool.startswith, json.dumps | — | — |
| `task()` | [pascal/agent_runtime.py L503-L591](../../../pascal/agent_runtime.py#L503-L591) | tool, invoke, _evidence, lifecycle.checkpoint, store.db, c.execute, claim.check, claim.status | agent_tasks · tx | TaskError |


## pascal/agents.py

Versioned operator-owned agent definitions and explicit scope grants.

| Declaration | Source | Selected calls | SQL | Raises |
|---|---|---|---|---|
| `seal(c, key, value)` | [pascal/agents.py L110-L118](../../../pascal/agents.py#L110-L118) | AESGCM, os.urandom, hmac.digest, permissions._key, base64.b64encode, cipher.encrypt, permissions._canonical, key.encode | — | — |
| `unseal(c, key, value)` | [pascal/agents.py L121-L126](../../../pascal/agents.py#L121-L126) | AESGCM, base64.b64decode, json.loads, hmac.digest, cipher.decrypt, permissions._key, key.encode | — | — |
| `event(c, kind, aid, oid, tid, detail, pid)` | [pascal/agents.py L129-L143](../../../pascal/agents.py#L129-L143) | c.execute, time.time, permissions.local_identity | agent_events | — |
| `template(role)` | [pascal/agents.py L146-L181](../../../pascal/agents.py#L146-L181) | — | — | — |
| `provider()` | [pascal/agents.py L184-L185](../../../pascal/agents.py#L184-L185) | — | — | — |
| `supported()` | [pascal/agents.py L188-L190](../../../pascal/agents.py#L188-L190) | engine.REGISTRY.keys, ext.delegated | — | — |
| `validate(config, saving, contributed)` | [pascal/agents.py L193-L262](../../../pascal/agents.py#L193-L262) | ValueError, projects._text, template, supported, assistant.providers.catalog, assistant.providers.enabled, re.fullmatch | — | ValueError |
| `seed(c)` | [pascal/agents.py L265-L271](../../../pascal/agents.py#L265-L271) | permissions.local_identity, _save, template, c.execute | agents | — |
| `_save(c, cfg, prior, role)` | [pascal/agents.py L274-L304](../../../pascal/agents.py#L274-L304) | time.time, c.execute, event, json.dumps, uuid4, permissions.local_identity | agents, agent_versions | — |
| `get(c, aid, retired)` | [pascal/agents.py L307-L345](../../../pascal/agents.py#L307-L345) | json.loads, PermissionError, supported, permitted.add, permitted.discard, c.execute, ext.check_agent, k.startswith | agents, agent_versions, agent_grants | PermissionError |
| `require(c, aid, tool, version, limited)` | [pascal/agents.py L348-L368](../../../pascal/agents.py#L348-L368) | get, PermissionError | — | PermissionError |
| `_grant(c, a, items)` | [pascal/agents.py L371-L402](../../../pascal/agents.py#L371-L402) | c.execute, c.executemany, event, allowed.add, ValueError, p['profile']['agents'].copy, projects._profile, projects._invalidate | projects, agent_grants | ValueError |
| `manage(action, data)` | [pascal/agents.py L405-L522](../../../pascal/agents.py#L405-L522) | projects.operator, store.db, c.execute, store.check_scope, seed, get, _save, invalidate | agents, extension_agents, agent_events, delegations, agent_runs, runs, agent_tasks, agent_versions, agent_grants · tx | ValueError, PermissionError |
| `invalidate(c, aid, pid)` | [pascal/agents.py L525-L535](../../../pascal/agents.py#L525-L535) | c.execute, lifecycle._cancel | agent_runs, runs, delegations | — |


## pascal/orchestration.py

Persistent local task graphs. Only the interactive coordinator may assign work.

| Declaration | Source | Selected calls | SQL | Raises |
|---|---|---|---|---|
| `_objective(c, oid)` | [pascal/orchestration.py L33-L40](../../../pascal/orchestration.py#L33-L40) | PermissionError, c.execute, permissions.local_identity | objectives | PermissionError |
| `_tasks(c, oid)` | [pascal/orchestration.py L43-L49](../../../pascal/orchestration.py#L43-L49) | c.execute | agent_tasks | — |
| `_deps(c, tid)` | [pascal/orchestration.py L52-L56](../../../pascal/orchestration.py#L52-L56) | c.execute | agent_edges | — |
| `_runs(c, tid)` | [pascal/orchestration.py L59-L69](../../../pascal/orchestration.py#L59-L69) | c.execute | agent_runs, runs, delegations, approvals | — |
| `_safe(c, t)` | [pascal/orchestration.py L72-L91](../../../pascal/orchestration.py#L72-L91) | _runs | — | — |
| `approval_info(c, rid)` | [pascal/orchestration.py L94-L110](../../../pascal/orchestration.py#L94-L110) | PermissionError, json.loads, c.execute, info.pop | agent_runs, agent_tasks, objectives, delegations, agent_versions, runs | PermissionError |
| `inspect(oid)` | [pascal/orchestration.py L113-L163](../../../pascal/orchestration.py#L113-L163) | projects.operator, store.db, c.execute, store.check_scope, _objective, unseal, _tasks, _deps | objectives, agent_versions, delegations, agent_events · tx | — |
| `suggest(data)` | [pascal/orchestration.py L166-L255](../../../pascal/orchestration.py#L166-L255) | projects._text, needs, ValueError, re.search, add, path.endswith, agents.manage, PermissionError | — | ValueError, PermissionError |
| `suggest.add(role, tool, args, depends, review)` | [pascal/orchestration.py L174-L195](../../../pascal/orchestration.py#L174-L195) | — | — | — |
| `suggest.needs(pattern)` | [pascal/orchestration.py L197-L198](../../../pascal/orchestration.py#L197-L198) | re.search | — | — |
| `_validate_graph(tasks)` | [pascal/orchestration.py L258-L294](../../../pascal/orchestration.py#L258-L294) | ValueError | — | ValueError |
| `_assigned(c, t, payload, aid, check_version)` | [pascal/orchestration.py L297-L308](../../../pascal/orchestration.py#L297-L308) | agents.require, studio.runner | — | — |
| `create(data, limited, studio_plan, validate_only)` | [pascal/orchestration.py L311-L462](../../../pascal/orchestration.py#L311-L462) | projects.operator, projects._text, _validate_graph, ValueError, suggest, uuid4, store.db, c.execute | objectives, agent_tasks, agent_edges · tx | ValueError, PermissionError |
| `_terminal(c, t, state, error, result)` | [pascal/orchestration.py L465-L479](../../../pascal/orchestration.py#L465-L479) | time.time, c.execute, event, t.update, seal | agent_tasks, delegations | — |
| `_aggregate(c, obj, rows)` | [pascal/orchestration.py L482-L554](../../../pascal/orchestration.py#L482-L554) | next, c.execute, event, _terminal, unseal, sum, time.time, seal | objectives | — |
| `recover_locked(c)` | [pascal/orchestration.py L557-L582](../../../pascal/orchestration.py#L557-L582) | lifecycle._alive, store.scope.set, c.execute, _tasks, event, _aggregate, store.scope.reset, permissions.local_identity | objectives | — |
| `Coordinator class` | [pascal/orchestration.py L585-L903](../../../pascal/orchestration.py#L585-L903) | threading.RLock, projects.operator, self.control, c.execute, self.pump, wait, suggest, create | objectives, agent_tasks, delegations · tx | PermissionError, ValueError |
| `Coordinator.__init__(self, jobs, stop)` | [pascal/orchestration.py L588-L593](../../../pascal/orchestration.py#L588-L593) | threading.RLock | — | — |
| `Coordinator.handle(self, d)` | [pascal/orchestration.py L595-L608](../../../pascal/orchestration.py#L595-L608) | projects.operator, self.control, suggest, create, inspect | — | — |
| `Coordinator._bind(self, c, oid)` | [pascal/orchestration.py L610-L614](../../../pascal/orchestration.py#L610-L614) | c.execute, os.getpid, psutil.Process | objectives | — |
| `Coordinator.control(self, action, oid, tid, d)` | [pascal/orchestration.py L616-L750](../../../pascal/orchestration.py#L616-L750) | projects.operator, self.pump, store.db, c.execute, store.check_scope, _objective, _tasks, event | objectives, agent_tasks · tx | PermissionError, ValueError |
| `Coordinator.pump(self, oid)` | [pascal/orchestration.py L752-L814](../../../pascal/orchestration.py#L752-L814) | self.stop.is_set, store.db, c.execute, _objective, _tasks, _aggregate, self.jobs.pool.submit, self.futures.add | agent_tasks, delegations · tx | — |
| `Coordinator._done(self, f)` | [pascal/orchestration.py L816-L820](../../../pascal/orchestration.py#L816-L820) | self.futures.discard, f.cancelled, f.result | — | — |
| `Coordinator._worker(self, t, payload)` | [pascal/orchestration.py L822-L828](../../../pascal/orchestration.py#L822-L828) | store.db, self._execute, anchor.execute | agent_tasks · tx | — |
| `Coordinator._execute(self, t, payload)` | [pascal/orchestration.py L830-L871](../../../pascal/orchestration.py#L830-L871) | self.pump, run_task, store.db, c.execute, _terminal, _aggregate, result.pop, _objective | — · tx | — |
| `Coordinator.drain(pending)` | [pascal/orchestration.py L874-L875](../../../pascal/orchestration.py#L874-L875) | wait, f.done | — | — |
| `Coordinator.shutdown(self)` | [pascal/orchestration.py L877-L903](../../../pascal/orchestration.py#L877-L903) | store.db, c.execute, store.scope.set, _tasks, event, _aggregate, store.scope.reset, _terminal | objectives · tx | — |


## pascal/ai_lab.py

Versioned project experiments through PASCAL's provider and retrieval adapters.

| Declaration | Source | Selected calls | SQL | Raises |
|---|---|---|---|---|
| `binding(parts)` | [pascal/ai_lab.py L40-L41](../../../pascal/ai_lab.py#L40-L41) | json.dumps, scope | — | — |
| `require(cond, message)` | [pascal/ai_lab.py L44-L46](../../../pascal/ai_lab.py#L44-L46) | ValueError | — | ValueError |
| `canonical(v)` | [pascal/ai_lab.py L49-L50](../../../pascal/ai_lab.py#L49-L50) | json.dumps | — | — |
| `parse(s)` | [pascal/ai_lab.py L53-L60](../../../pascal/ai_lab.py#L53-L60) | json.loads, canonical, require | — | — |
| `parse.obj(pairs)` | [pascal/ai_lab.py L54-L56](../../../pascal/ai_lab.py#L54-L56) | require | — | — |
| `get(c, name, version)` | [pascal/ai_lab.py L63-L69](../../../pascal/ai_lab.py#L63-L69) | require, agents.unseal, binding, c.execute, scope | ai_versions | — |
| `model(kind, model)` | [pascal/ai_lab.py L72-L77](../../../pascal/ai_lab.py#L72-L77) | require, providers.enabled, providers.model_id | — | — |
| `validate(data)` | [pascal/ai_lab.py L80-L152](../../../pascal/ai_lab.py#L80-L152) | require, dev_state.safe, canonical, model, providers.identity, re.search, render, store.db | — · tx | — |
| `render(data, case)` | [pascal/ai_lab.py L155-L171](../../../pascal/ai_lab.py#L155-L171) | require, VARS.sub, canonical, sum, map | — | — |
| `render.insert(m)` | [pascal/ai_lab.py L158-L161](../../../pascal/ai_lab.py#L158-L161) | require, canonical | — | — |
| `prepare(v)` | [pascal/ai_lab.py L174-L180](../../../pascal/ai_lab.py#L174-L180) | require, store.db, store.check_scope, get | — · tx | — |
| `target(tool, values)` | [pascal/ai_lab.py L183-L206](../../../pascal/ai_lab.py#L183-L206) | prepare, model, require, embeddings.policy, providers.identity | — | — |
| `save(name, previous, definition)` | [pascal/ai_lab.py L221-L242](../../../pascal/ai_lab.py#L221-L242) | tool, require, dev_state.safe, validate, re.fullmatch, parse, store.db, c.execute | ai_versions · tx | — |
| `library()` | [pascal/ai_lab.py L251-L303](../../../pascal/ai_lab.py#L251-L303) | tool, providers.enabled, store.db, store.check_scope, c.execute, scope, agents.unseal, binding | ai_versions, ai_trials · tx | — |
| `open_version(name, version)` | [pascal/ai_lab.py L313-L328](../../../pascal/ai_lab.py#L313-L328) | tool, store.db, store.check_scope, get, '\n'.join, json.dumps, difflib.unified_diff, lines | — · tx | — |
| `open_version.lines(data)` | [pascal/ai_lab.py L320-L323](../../../pascal/ai_lab.py#L320-L323) | json.dumps | — | — |
| `result(run)` | [pascal/ai_lab.py L338-L348](../../../pascal/ai_lab.py#L338-L348) | tool, store.db, store.check_scope, require, agents.unseal, retrieval.verify, f, binding | ai_trials · tx | — |
| `receive_stream(response)` | [pascal/ai_lab.py L351-L384](../../../pascal/ai_lab.py#L351-L384) | time.monotonic, require, lifecycle.checkpoint, response.readline, parse, line.startswith, round, ''.join | — | — |
| `exchange(opts, kind, base, key, headers, payload, url, timeout)` | [pascal/ai_lab.py L387-L472](../../../pascal/ai_lab.py#L387-L472) | kind.startswith, require, dev_state.redact, providers.adapter, payload.update, providers.fetch, ''.join, math.isfinite | — | — |
| `check(mode, case, actual)` | [pascal/ai_lab.py L475-L504](../../../pascal/ai_lab.py#L475-L504) | parse, canonical, value.keys | — | — |
| `search(data, case)` | [pascal/ai_lab.py L507-L568](../../../pascal/ai_lab.py#L507-L568) | retrieval.search, embeddings.semantic, scores.update, store.db, require, ' '.join, sum, re.findall | — · tx | — |
| `evaluate(name, version, case, local)` | [pascal/ai_lab.py L571-L664](../../../pascal/ai_lab.py#L571-L664) | target, prepare, time.monotonic, round, operations.evidence, model, render, row.update | ai_trials · tx | ValueError |
| `local_search(name, version, case)` | [pascal/ai_lab.py L674-L675](../../../pascal/ai_lab.py#L674-L675) | tool, evaluate | — | — |
| `run(name, version, case)` | [pascal/ai_lab.py L687-L688](../../../pascal/ai_lab.py#L687-L688) | tool, evaluate | — | — |


## pascal/assistant.py

Translate prompts and response protocols

| Declaration | Source | Selected calls | SQL | Raises |
|---|---|---|---|---|
| `configure(kind, model, endpoint, key)` | [pascal/assistant.py L16-L36](../../../pascal/assistant.py#L16-L36) | providers.model_id, providers.endpoint, providers.identity, store.save, ValueError, keyring.set_password, providers.accounts, projects.credential_service | — | ValueError |
| `disconnect()` | [pascal/assistant.py L39-L40](../../../pascal/assistant.py#L39-L40) | providers.remove | — | — |
| `respond(message, operator)` | [pascal/assistant.py L43-L75](../../../pascal/assistant.py#L43-L75) | providers.secret, complete, _reply, ValueError, permissions.check_access, PermissionError, json.dumps | — | ValueError, PermissionError |
| `complete(kind, model, base, key, instruction, message, timeout, experiment)` | [pascal/assistant.py L78-L159](../../../pascal/assistant.py#L78-L159) | kind.startswith, headers.update, exchange, providers.adapter, providers.endpoint, '\n'.join, ValueError, reply.replace | — | ValueError, PermissionError, providers.http_error |
| `_reply(reply, operator)` | [pascal/assistant.py L162-L173](../../../pascal/assistant.py#L162-L173) | json.loads, ValueError, validate_steps | — | ValueError |


## pascal/providers.py

Maintained provider metadata and discovery for the shared assistant.

| Declaration | Source | Selected calls | SQL | Raises |
|---|---|---|---|---|
| `targets(host, port)` | [pascal/providers.py L93-L116](../../../pascal/providers.py#L93-L116) | socket.getaddrinfo, ipaddress.ip_address, ValueError, PermissionError, ipaddress.ip_network | — | ValueError, PermissionError |
| `adapter(kind)` | [pascal/providers.py L119-L122](../../../pascal/providers.py#L119-L122) | provider | — | — |
| `catalog()` | [pascal/providers.py L125-L140](../../../pascal/providers.py#L125-L140) | available_providers | — | — |
| `endpoint(kind, custom)` | [pascal/providers.py L143-L176](../../../pascal/providers.py#L143-L176) | urlsplit, kind.startswith, endpoint, ValueError, PermissionError, re.fullmatch, custom.rstrip, permissions.check_access | — | ValueError, PermissionError |
| `http_error(code)` | [pascal/providers.py L179-L191](../../../pascal/providers.py#L179-L191) | ValueError | — | — |
| `fetch(kind, base, path, headers, payload, timeout, stream)` | [pascal/providers.py L194-L245](../../../pascal/providers.py#L194-L245) | urlsplit, cls, endpoint, targets, socket.create_connection, con.request, con.getresponse, r.read | — | http_error, ValueError |
| `model_id(value)` | [pascal/providers.py L248-L258](../../../pascal/providers.py#L248-L258) | documents.SENSITIVE.search, ValueError, re.fullmatch | — | ValueError |
| `describe(kind, row)` | [pascal/providers.py L261-L315](../../../pascal/providers.py#L261-L315) | model_id, features.add, name.lower | — | — |
| `identity(kind, base)` | [pascal/providers.py L318-L319](../../../pascal/providers.py#L318-L319) | hashlib.sha256 | — | — |
| `secret(cfg)` | [pascal/providers.py L322-L332](../../../pascal/providers.py#L322-L332) | cfg['kind'].startswith, keyring.get_password, endpoint, identity, PermissionError, projects.credential_service, ValueError | — | PermissionError, ValueError |
| `accounts()` | [pascal/providers.py L335-L347](../../../pascal/providers.py#L335-L347) | kind.startswith, catalog | — | — |
| `enabled()` | [pascal/providers.py L350-L351](../../../pascal/providers.py#L350-L351) | accounts | — | — |
| `selected(task)` | [pascal/providers.py L354-L365](../../../pascal/providers.py#L354-L365) | accounts | — | — |
| `discover(kind, base, key)` | [pascal/providers.py L368-L407](../../../pascal/providers.py#L368-L407) | kind.startswith, fetch, permissions.check_access, secret, ValueError, adapter, time.time, re.fullmatch | — | ValueError |
| `remove(kind)` | [pascal/providers.py L410-L424](../../../pascal/providers.py#L410-L424) | store.remove, projects.credential_service, accounts, keyring.get_password, keyring.delete_password | — | — |
| `manage(d)` | [pascal/providers.py L427-L510](../../../pascal/providers.py#L427-L510) | projects.operator, accounts, kind.startswith, ValueError, catalog, remove, adapter, endpoint | — | ValueError |


## pascal/documents.py

Bounded, read-only source validation and structure-aware text extraction.

| Declaration | Source | Selected calls | SQL | Raises |
|---|---|---|---|---|
| `Excluded class` | [pascal/documents.py L57-L58](../../../pascal/documents.py#L57-L58) | — | — | — |
| `clean(value, n, required)` | [pascal/documents.py L61-L69](../../../pascal/documents.py#L61-L69) | projects._text, SENSITIVE.search, ValueError, unicodedata.normalize, Excluded | — | ValueError, Excluded |
| `options(values)` | [pascal/documents.py L72-L94](../../../pascal/documents.py#L72-L94) | ValueError, DEFAULTS.keys, clean, x.lower | — | ValueError |
| `local_path(raw, kind)` | [pascal/documents.py L97-L145](../../../pascal/documents.py#L97-L145) | permissions._protected_path, raw.startswith, PermissionError, projects.resolve, p.resolve, p.is_relative_to, private.is_relative_to, ValueError | projects · tx | PermissionError, ValueError, Excluded |
| `web_location(url)` | [pascal/documents.py L148-L163](../../../pascal/documents.py#L148-L163) | urlsplit, ValueError, re.fullmatch, ch.isspace | — | ValueError |
| `_fetch(host, path, maximum)` | [pascal/documents.py L166-L215](../../../pascal/documents.py#L166-L215) | socket.getaddrinfo, http.client.HTTPSConnection, Excluded, socket.create_connection, conn.request, conn.close, lifecycle.remaining, ssl.create_default_context | — | Excluded |
| `page(url, limit)` | [pascal/documents.py L218-L233](../../../pascal/documents.py#L218-L233) | web_location, _fetch, RobotFileParser, rules.parse, lifecycle.checkpoint, rules.crawl_delay, rules.request_rate, Excluded | — | Excluded |
| `PageText class` | [pascal/documents.py L236-L269](../../../pascal/documents.py#L236-L269) | re.fullmatch, re.search, Excluded | — | Excluded |
| `PageText.__init__(self)` | [pascal/documents.py L237-L240](../../../pascal/documents.py#L237-L240) | — | — | — |
| `PageText.handle_starttag(self, tag, attrs)` | [pascal/documents.py L242-L259](../../../pascal/documents.py#L242-L259) | re.fullmatch, re.search, Excluded | — | Excluded |
| `PageText.handle_endtag(self, tag)` | [pascal/documents.py L261-L265](../../../pascal/documents.py#L261-L265) | — | — | — |
| `PageText.handle_data(self, data)` | [pascal/documents.py L267-L269](../../../pascal/documents.py#L267-L269) | — | — | — |
| `docx(data)` | [pascal/documents.py L272-L289](../../../pascal/documents.py#L272-L289) | doc.findall, '\n\n'.join, zipfile.ZipFile, z.getinfo, z.read, ElementTree.fromstring, p.find, io.BytesIO | — | Excluded |
| `extract(data, ext)` | [pascal/documents.py L292-L333](../../../pascal/documents.py#L292-L333) | PdfReader, docx, data.decode, io.BytesIO, Excluded, lifecycle.checkpoint, ValueError, PageText | — | Excluded, ValueError |
| `sections(text, ext)` | [pascal/documents.py L336-L381](../../../pascal/documents.py#L336-L381) | text.splitlines, ast.parse, re.match, next, ''.join, match.groups | — | — |
| `chunks(data, ext, cfg)` | [pascal/documents.py L384-L433](../../../pascal/documents.py#L384-L433) | extract, ValueError, unicodedata.normalize, SENSITIVE.search, sections, Excluded, text.replace, block.rfind | — | ValueError, Excluded |
| `fingerprint(data)` | [pascal/documents.py L436-L437](../../../pascal/documents.py#L436-L437) | hashlib.sha256 | — | — |
| `files(base, cfg)` | [pascal/documents.py L440-L514](../../../pascal/documents.py#L440-L514) | GitIgnoreSpec.from_lines, base.is_file, base.is_dir, projects.root, ignores, stack.pop, lifecycle.checkpoint, reversed | — | Excluded |
| `ignores(folder)` | [pascal/documents.py L517-L542](../../../pascal/documents.py#L517-L542) | f.exists, folder.is_relative_to, projects._link, Excluded, projects.root, GitIgnoreSpec.from_lines, f.stat, f.read_text | — | Excluded |
| `ignored(path, rules, directory)` | [pascal/documents.py L545-L555](../../../pascal/documents.py#L545-L555) | spec.check_file, path.is_relative_to, path.relative_to | — | — |


## pascal/embeddings.py

Independent, opt-in compatible /embeddings transport and atomic vector spaces.

| Declaration | Source | Selected calls | SQL | Raises |
|---|---|---|---|---|
| `status(c)` | [pascal/embeddings.py L21-L29](../../../pascal/embeddings.py#L21-L29) | c.execute, kb.owner | kb_vectors, kb_profiles | — |
| `configure(action, d)` | [pascal/embeddings.py L32-L94](../../../pascal/embeddings.py#L32-L94) | store.db, c.execute, store.check_scope, urlsplit, doc.clean, kb.identifier, ValueError, keyring.set_password | kb_profiles, docs · tx | ValueError |
| `current(c, selected)` | [pascal/embeddings.py L97-L107](../../../pascal/embeddings.py#L97-L107) | ValueError, c.execute, kb.owner | kb_profiles | ValueError |
| `batch(c)` | [pascal/embeddings.py L110-L120](../../../pascal/embeddings.py#L110-L120) | retrieval.allowed, ValueError, c.execute | — | ValueError |
| `policy(tool, values)` | [pascal/embeddings.py L123-L133](../../../pascal/embeddings.py#L123-L133) | store.db, current, doc.clean, batch, hashlib.sha256, ''.join | — · tx | — |
| `_vectors(cfg, items, expected)` | [pascal/embeddings.py L136-L182](../../../pascal/embeddings.py#L136-L182) | permissions.check_access, Request, keyring.get_password, projects.credential_service, PermissionError, json.dumps, json.loads, ValueError | — | PermissionError, ValueError |
| `cosine(v, raw)` | [pascal/embeddings.py L185-L188](../../../pascal/embeddings.py#L185-L188) | sum, ValueError, zip, struct.unpack | — | ValueError |
| `build()` | [pascal/embeddings.py L199-L255](../../../pascal/embeddings.py#L199-L255) | engine.tool, lifecycle.progress, store.db, current, batch, PermissionError, lifecycle.checkpoint, _vectors | approvals, kb_chunks, kb_profiles, kb_vectors · tx | PermissionError, ValueError |
| `semantic(mode, filters)` | [pascal/embeddings.py L270-L280](../../../pascal/embeddings.py#L270-L280) | engine.tool, retrieval.search, store.db, current, retrieval.allowed, _vectors, engine.field, PermissionError | approvals · tx | PermissionError |


## pascal/knowledge.py

Owner-managed collections, scope gates, incremental indexing and lifecycle adapters.

| Declaration | Source | Selected calls | SQL | Raises |
|---|---|---|---|---|
| `identifier()` | [pascal/knowledge.py L18-L19](../../../pascal/knowledge.py#L18-L19) | uuid4 | — | — |
| `owner()` | [pascal/knowledge.py L22-L23](../../../pascal/knowledge.py#L22-L23) | permissions.local_identity | — | — |
| `_collection(c, kid)` | [pascal/knowledge.py L26-L34](../../../pascal/knowledge.py#L26-L34) | store.check_scope, PermissionError, c.execute, owner | kb_collections | PermissionError |
| `_source(c, sid)` | [pascal/knowledge.py L37-L48](../../../pascal/knowledge.py#L37-L48) | _collection, PermissionError, row['location'].startswith, json.loads, c.execute, permissions.security_namespace | kb_sources | PermissionError |
| `access(c, data, private)` | [pascal/knowledge.py L51-L70](../../../pascal/knowledge.py#L51-L70) | PermissionError | projects | PermissionError |
| `grants(c, kid)` | [pascal/knowledge.py L73-L83](../../../pascal/knowledge.py#L73-L83) | c.execute | kb_access | — |
| `save_collection(c, d)` | [pascal/knowledge.py L86-L128](../../../pascal/knowledge.py#L86-L128) | access, doc.clean, time.time, c.executemany, _collection, ValueError, PermissionError, identifier | kb_collections, kb_access | ValueError, PermissionError |
| `register(c, d)` | [pascal/knowledge.py L131-L159](../../../pascal/knowledge.py#L131-L159) | _collection, doc.clean, identifier, doc.options, c.execute, doc.web_location, ValueError, json.dumps | kb_sources | ValueError |
| `_edit_source(c, d)` | [pascal/knowledge.py L162-L201](../../../pascal/knowledge.py#L162-L201) | _source, doc.options, c.execute, ValueError, PermissionError, doc.clean, json.dumps, time.time | kb_sources | ValueError, PermissionError |
| `_dashboard(c)` | [pascal/knowledge.py L204-L250](../../../pascal/knowledge.py#L204-L250) | permissions.knowledge_access, k.update, c.execute, grants, _source, embeddings.status, permissions.security_namespace, owner | kb_sources, kb_documents, kb_chunks, kb_history | — |
| `manage(action, d)` | [pascal/knowledge.py L253-L336](../../../pascal/knowledge.py#L253-L336) | projects.operator, embeddings.configure, store.db, c.execute, store.check_scope, memory.manage, _dashboard, save_collection | kb_sources, kb_documents, kb_sync, kb_errors, kb_fts, kb_chunks · tx | ValueError |
| `policy(tool, values, caller)` | [pascal/knowledge.py L339-L376](../../../pascal/knowledge.py#L339-L376) | PermissionError, store.db, _source, embeddings.policy, memory.review_target | — · tx | PermissionError |
| `SourceReader class` | [pascal/knowledge.py L379-L384](../../../pascal/knowledge.py#L379-L384) | — | — | — |
| `SourceReader.__call__(self, source)` | [pascal/knowledge.py L384](../../../pascal/knowledge.py#L384) | — | — | — |
| `_web(s)` | [pascal/knowledge.py L387-L390](../../../pascal/knowledge.py#L387-L390) | permissions.check_access, doc.page | — | — |
| `_local(s)` | [pascal/knowledge.py L393-L406](../../../pascal/knowledge.py#L393-L406) | doc.local_path, doc.files, doc.Excluded, p.suffix[1:].lower, p.relative_to | — | doc.Excluded |
| `_read(item, limit)` | [pascal/knowledge.py L418-L436](../../../pascal/knowledge.py#L418-L436) | doc.local_path, p.stat, projects._link, doc.Excluded, p.open, f.read, os.fstat, f.fileno | — | doc.Excluded |
| `_scan(s, old, force)` | [pascal/knowledge.py L439-L488](../../../pascal/knowledge.py#L439-L488) | lifecycle.progress, lifecycle.checkpoint, _read, doc.fingerprint, seen.add, doc.Excluded, kept.add, doc.chunks | — | doc.Excluded |
| `_publish(s, rid, old, updates, kept, errors)` | [pascal/knowledge.py L491-L563](../../../pascal/knowledge.py#L491-L563) | time.time, store.db, c.execute, _source, lifecycle._stop, c.executemany, PermissionError, lifecycle._get | kb_documents, kb_chunks, kb_source_versions, kb_errors, kb_sources, kb_sync · tx | PermissionError |
| `_failed(c, sid, rid, status, reason)` | [pascal/knowledge.py L566-L577](../../../pascal/knowledge.py#L566-L577) | c.execute, time.time | kb_sources, kb_sync, kb_errors | — |
| `sync(source, force)` | [pascal/knowledge.py L590-L656](../../../pascal/knowledge.py#L590-L656) | tool, PermissionError, store.db, c.execute, _source, lifecycle.checkpoint, _scan, _publish | kb_sync, kb_documents, kb_sources · tx | PermissionError, ValueError |
| `recover(c)` | [pascal/knowledge.py L659-L665](../../../pascal/knowledge.py#L659-L665) | _failed, c.execute | kb_sources, runs | — |
| `run_due(stop)` | [pascal/knowledge.py L668-L699](../../../pascal/knowledge.py#L668-L699) | store.db, c.execute, time.time, scheduled.set, stop.is_set, scheduled.reset, projects.use, engine.execute | kb_sources, kb_collections, projects · tx | — |


## pascal/knowledge_schema.py

Transactional schema for the local knowledge index and memory.

| Declaration | Source | Selected calls | SQL | Raises |
|---|---|---|---|---|
| `migrate(c)` | [pascal/knowledge_schema.py L4-L69](../../../pascal/knowledge_schema.py#L4-L69) | c.execute | kb_collections, kb_access, kb_sources, kb_source_versions, kb_documents, kb_sync, kb_errors, kb_memory, kb_memory_versions, kb_chunks, kb_fts, kb_profiles, kb_vectors, kb_history | — |


## pascal/memory.py

Explicit memory creation, review, revisions and scoped deletion.

| Declaration | Source | Selected calls | SQL | Raises |
|---|---|---|---|---|
| `_get(c, mid)` | [pascal/memory.py L12-L19](../../../pascal/memory.py#L12-L19) | PermissionError, c.execute, kb.owner | kb_memory | PermissionError |
| `_commit(c, row, previous)` | [pascal/memory.py L22-L58](../../../pascal/memory.py#L22-L58) | c.execute, ValueError, json.dumps, time.time, kb.identifier, ','.join | kb_memory, kb_memory_versions, kb_chunks | ValueError |
| `_conflicts(c, row)` | [pascal/memory.py L61-L77](../../../pascal/memory.py#L61-L77) | c.execute, kb.owner, time.time | kb_memory | — |
| `_save(c, d, suggestion)` | [pascal/memory.py L80-L162](../../../pascal/memory.py#L80-L162) | kb.access, doc.clean, doc.fingerprint, time.time, _commit, _get, PermissionError, ValueError | kb_memory | PermissionError, ValueError |
| `suggest(c, t, result, idea)` | [pascal/memory.py L165-L184](../../../pascal/memory.py#L165-L184) | _save, doc.clean | — | — |
| `manage(c, action, d)` | [pascal/memory.py L187-L249](../../../pascal/memory.py#L187-L249) | _get, PermissionError, _save, ValueError, c.execute, _commit, json.loads, _conflicts | kb_memory, kb_memory_versions | PermissionError, ValueError |
| `review_target(c, values)` | [pascal/memory.py L252-L262](../../../pascal/memory.py#L252-L262) | _get, PermissionError, ','.join, _conflicts | — | PermissionError |
| `accept(values)` | [pascal/memory.py L276-L292](../../../pascal/memory.py#L276-L292) | tool, store.db, c.execute, review_target, _get, field, _commit, time.time | — · tx | — |


## pascal/retrieval.py

Filtered candidate selection, hybrid ranking, source references and redacted audit.

| Declaration | Source | Selected calls | SQL | Raises |
|---|---|---|---|---|
| `allowed(c, filters, own)` | [pascal/retrieval.py L22-L68](../../../pascal/retrieval.py#L22-L68) | permissions.knowledge_access, params.extend, json.dumps, PermissionError, c.execute, permissions.security_namespace, doc.clean | kb_memory, kb_sources, kb_chunks, kb_documents, kb_collections | PermissionError |
| `verify(c, refs)` | [pascal/retrieval.py L71-L84](../../../pascal/retrieval.py#L71-L84) | allowed, PermissionError, c.execute, json.dumps | — | PermissionError |
| `_query(text)` | [pascal/retrieval.py L87-L95](../../../pascal/retrieval.py#L87-L95) | doc.clean, re.findall, ValueError | — | ValueError |
| `_find(c, filters, vector, mode)` | [pascal/retrieval.py L98-L215](../../../pascal/retrieval.py#L98-L215) | _query, allowed, ranked.sort, c.execute, ValueError, ' '.join, seen.add, PermissionError | kb_chunks, kb_fts, kb_vectors | ValueError, PermissionError |
| `search(filters, mode, vector)` | [pascal/retrieval.py L218-L256](../../../pascal/retrieval.py#L218-L256) | PermissionError, store.db, c.execute, _find, verify, permissions.local_identity, time.time, json.dumps | kb_history · tx | PermissionError |
| `keyword(filters)` | [pascal/retrieval.py L266-L267](../../../pascal/retrieval.py#L266-L267) | engine.tool, search | — | — |


## pascal/adapters/python_debug.py

Child-side Python debugger. No expression evaluation or network listener.

| Declaration | Source | Selected calls | SQL | Raises |
|---|---|---|---|---|
| `input_loop()` | [pascal/adapters/python_debug.py L19-L24](../../../pascal/adapters/python_debug.py#L19-L24) | pause.set, commands.put | — | — |
| `value(name, x)` | [pascal/adapters/python_debug.py L27-L38](../../../pascal/adapters/python_debug.py#L27-L38) | re.search, repr, x.bit_length | — | — |
| `Debugger class` | [pascal/adapters/python_debug.py L41-L93](../../../pascal/adapters/python_debug.py#L41-L93) | pause.is_set, pause.clear, self.set_step, self.set_return, value, json.dumps, self.set_next, k.startswith | — | — |
| `Debugger.dispatch_line(self, frame)` | [pascal/adapters/python_debug.py L42-L46](../../../pascal/adapters/python_debug.py#L42-L46) | pause.is_set, pause.clear, self.set_step | — | — |
| `Debugger.user_line(self, frame)` | [pascal/adapters/python_debug.py L48-L93](../../../pascal/adapters/python_debug.py#L48-L93) | self.set_return, value, json.dumps, self.set_step, self.set_next, k.startswith, self._set_stopinfo, self.set_quit | — | — |


## pascal/dev_debug.py

Controls are confined to the live desktop invocation and cannot launch code.

| Declaration | Source | Selected calls | SQL | Raises |
|---|---|---|---|---|
| `inputs(v)` | [pascal/dev_debug.py L19-L40](../../../pascal/dev_debug.py#L19-L40) | db.path, raw, p.suffix.lower, ValueError, db.digest, v['breakpoints'].replace, v['watches'].replace, re.fullmatch | — | ValueError |
| `control(session, rid, command)` | [pascal/dev_debug.py L43-L70](../../../pascal/dev_debug.py#L43-L70) | state['proc'].stdin.write, state['proc'].stdin.flush, ValueError, PermissionError, store.db, c.execute, lifecycle._get, lifecycle._event | — · tx | ValueError, PermissionError |
| `debug(v)` | [pascal/dev_debug.py L73-L157](../../../pascal/dev_debug.py#L73-L157) | inputs, proc.plan, recheck, time.monotonic, proc.spawn, db.redact, db.record, iter | — | RuntimeError |
| `debug.observe()` | [pascal/dev_debug.py L105-L118](../../../pascal/dev_debug.py#L105-L118) | iter, child.stdout.readline, json.loads, child.stdin.close | — | — |
| `debug.logs()` | [pascal/dev_debug.py L120-L123](../../../pascal/dev_debug.py#L120-L123) | child.stderr.read1, state['output'].extend | — | — |


## pascal/dev_files.py

Bounded source navigation and conflict-aware reviewed edits.

| Declaration | Source | Selected calls | SQL | Raises |
|---|---|---|---|---|
| `language(p)` | [pascal/dev_files.py L65-L66](../../../pascal/dev_files.py#L65-L66) | p.suffix.lower | — | — |
| `classify(p)` | [pascal/dev_files.py L69-L76](../../../pascal/dev_files.py#L69-L76) | p.name.startswith | — | — |
| `tree(path)` | [pascal/dev_files.py L79-L118](../../../pascal/dev_files.py#L79-L118) | db.path, parent.iterdir, projects.resolve, projects._link, db.relative, p.name.lower, p.name.startswith, lifecycle.checkpoint | — | — |
| `raw(p)` | [pascal/dev_files.py L121-L130](../../../pascal/dev_files.py#L121-L130) | ValueError, p.open, f.read, p.is_file, os.path.samestat, PermissionError, p.stat, os.fstat | — | ValueError, PermissionError |
| `decode(data)` | [pascal/dev_files.py L133-L152](../../../pascal/dev_files.py#L133-L152) | data.startswith, re.search, ValueError, re.findall, data.decode | — | ValueError |
| `diagnostics(language, text)` | [pascal/dev_files.py L155-L178](../../../pascal/dev_files.py#L155-L178) | ast.parse, json.loads, tomllib.loads, yaml.parse, getattr | — | — |
| `inspect(path)` | [pascal/dev_files.py L181-L202](../../../pascal/dev_files.py#L181-L202) | db.path, raw, decode, os.access, re.search, db.relative, language, db.digest | — · tx | — |
| `search(query, mode)` | [pascal/dev_files.py L205-L269](../../../pascal/dev_files.py#L205-L269) | re.compile, ValueError, db.path, todo.pop, directory.iterdir, re.fullmatch, re.escape, lifecycle.checkpoint | — | ValueError |
| `replacement(path, text, sha256)` | [pascal/dev_files.py L272-L293](../../../pascal/dev_files.py#L272-L293) | db.path, raw, decode, db.digest, PermissionError, ValueError, os.access, next | — | PermissionError, ValueError |
| `save(path, text, sha256)` | [pascal/dev_files.py L296-L318](../../../pascal/dev_files.py#L296-L318) | replacement, tempfile.mkstemp, os.chmod, lifecycle.checkpoint, os.replace, db.digest, OSError, os.fdopen | — | OSError, PermissionError |
| `diff(path, text, sha256)` | [pascal/dev_files.py L321-L332](../../../pascal/dev_files.py#L321-L332) | replacement, ''.join, difflib.unified_diff, original.splitlines, text.splitlines, db.relative | — | — |
| `operation(action, path, destination)` | [pascal/dev_files.py L335-L354](../../../pascal/dev_files.py#L335-L354) | db.path, action.startswith, PermissionError, p.exists, ValueError, FileNotFoundError, p.is_dir, p.parent.is_dir | — | PermissionError, ValueError, FileNotFoundError |
| `file(action, path, destination)` | [pascal/dev_files.py L357-L372](../../../pascal/dev_files.py#L357-L372) | operation, lifecycle.checkpoint, p.touch, p.mkdir, db.relative, p.rename, p.is_dir, p.rmdir | — | — |


## pascal/dev_process.py

Reviewed local build recipes. The shared engine owns lifecycle, policy and history.

| Declaration | Source | Selected calls | SQL | Raises |
|---|---|---|---|---|
| `runtime(env)` | [pascal/dev_process.py L125-L126](../../../pascal/dev_process.py#L125-L126) | Path | — | — |
| `discover(only)` | [pascal/dev_process.py L129-L235](../../../pascal/dev_process.py#L129-L235) | Path, os.get_exec_path, db.project, db.path, f.is_file, local.is_file, dict.fromkeys, next | — | — |
| `args_list(text)` | [pascal/dev_process.py L238-L253](../../../pascal/dev_process.py#L238-L253) | db.safe, json.loads, ValueError, ' '.join, re.search | — | ValueError |
| `package(action, value, cwd)` | [pascal/dev_process.py L256-L318](../../../pascal/dev_process.py#L256-L318) | action.startswith, db.path, folder.exists, ValueError, db.project, PermissionError, re.fullmatch, runtime | — | ValueError, PermissionError |
| `executable(tool)` | [pascal/dev_process.py L321-L333](../../../pascal/dev_process.py#L321-L333) | ValueError, discover, Path | — | ValueError |
| `plan(kind, v)` | [pascal/dev_process.py L336-L385](../../../pascal/dev_process.py#L336-L385) | db.path, executable, cwd.is_dir, ValueError, package, v['action'].startswith, PermissionError, db.safe | — | ValueError, PermissionError |
| `target(kind, v)` | [pascal/dev_process.py L388-L428](../../../pascal/dev_process.py#L388-L428) | plan, p.is_file, Path, db.path, p.is_absolute, p.stat, db.digest, db.project | — | ValueError |
| `environment()` | [pascal/dev_process.py L431-L477](../../../pascal/dev_process.py#L431-L477) | os.pathsep.join, env.update, db.project, db.path, exe.is_file, runtime, k.upper, os.get_exec_path | — | — |
| `terminate(proc)` | [pascal/dev_process.py L480-L496](../../../pascal/dev_process.py#L480-L496) | reversed, proc.poll, proc.kill, proc.wait, child.kill, psutil.Process | — | — |
| `spawn(argv, cwd, kw)` | [pascal/dev_process.py L499-L507](../../../pascal/dev_process.py#L499-L507) | subprocess.Popen, environment, getattr | — | — |
| `capture(argv, cwd)` | [pascal/dev_process.py L510-L551](../../../pascal/dev_process.py#L510-L551) | spawn, bytearray, threading.Thread, t.start, terminate, zip, proc.poll, lifecycle.checkpoint | — | — |
| `capture.drain(stream, buf)` | [pascal/dev_process.py L520-L526](../../../pascal/dev_process.py#L520-L526) | stream.read1, buf.extend | — | — |
| `diagnostics(text, source)` | [pascal/dev_process.py L554-L583](../../../pascal/dev_process.py#L554-L583) | text.splitlines, re.search, line.lower | — | — |
| `test_results(text)` | [pascal/dev_process.py L586-L631](../../../pascal/dev_process.py#L586-L631) | text.splitlines, re.match, re.findall, state.lower, map, re.search | — | — |
| `commit()` | [pascal/dev_process.py L634-L649](../../../pascal/dev_process.py#L634-L649) | db.path, projects.git_boundary, projects.resolve, re.fullmatch, db.project, head.stat, ref.stat, ref.read_text | — | — |
| `artifacts(cwd)` | [pascal/dev_process.py L652-L676](../../../pascal/dev_process.py#L652-L676) | db.path, base.exists, base.is_dir, base.iterdir, p.is_file, p.stat, projects._link, p.relative_to | — | — |
| `execute(kind, v)` | [pascal/dev_process.py L679-L754](../../../pascal/dev_process.py#L679-L754) | plan, recheck, time.monotonic, artifacts, commit, lifecycle.progress, capture, diagnostics | — | CommandFailure |
| `CommandFailure class` | [pascal/dev_process.py L757-L765](../../../pascal/dev_process.py#L757-L765) | — | — | — |
| `CommandFailure.__init__(self, report, output)` | [pascal/dev_process.py L760-L765](../../../pascal/dev_process.py#L760-L765) | — | — | — |


## pascal/dev_services.py

Reviewed project API templates, credential-bound SQL connections and Git operations.

| Declaration | Source | Selected calls | SQL | Raises |
|---|---|---|---|---|
| `json_object(text)` | [pascal/dev_services.py L41-L47](../../../pascal/dev_services.py#L41-L47) | json.loads, ValueError | — | ValueError |
| `scrub(value)` | [pascal/dev_services.py L50-L59](../../../pascal/dev_services.py#L50-L59) | db.redact, scrub, PRIVATE.search | — | — |
| `api_input(v)` | [pascal/dev_services.py L62-L113](../../../pascal/dev_services.py#L62-L113) | json_object, netprobe.origin, ValueError, args.pop, re.sub, PermissionError, args[k].splitlines, db.safe | — | ValueError, PermissionError |
| `api_input.substitute(m)` | [pascal/dev_services.py L74-L77](../../../pascal/dev_services.py#L74-L77) | ValueError | — | ValueError |
| `template(v)` | [pascal/dev_services.py L116-L126](../../../pascal/dev_services.py#L116-L126) | api_input, db.safe, PRIVATE.search, ValueError | — | ValueError |
| `request(v)` | [pascal/dev_services.py L129-L174](../../../pascal/dev_services.py#L129-L174) | api_input, toolkit.http_request, toolkit.send_request, db.redact, db.record, json.dumps, reply['body'].replace, scrub | — | — |
| `openapi(path)` | [pascal/dev_services.py L177-L213](../../../pascal/dev_services.py#L177-L213) | yaml.safe_load, ValueError, dev_files.raw, db.path, yaml.scan, method.upper, db.redact | — | ValueError |
| `database(v)` | [pascal/dev_services.py L216-L241](../../../pascal/dev_services.py#L216-L241) | netprobe.hostname, ValueError, db.path, p.is_dir, v['port'].isdigit, p.parent.is_dir, db.relative, re.fullmatch | — | ValueError |
| `connection(name)` | [pascal/dev_services.py L244-L248](../../../pascal/dev_services.py#L244-L248) | database, PermissionError | — | PermissionError |
| `password_name(profile)` | [pascal/dev_services.py L251-L252](../../../pascal/dev_services.py#L251-L252) | db.digest, json.dumps | — | — |
| `credential(profile, password, action)` | [pascal/dev_services.py L255-L270](../../../pascal/dev_services.py#L255-L270) | connection, password_name, projects.credential_service, ValueError, store.save, keyring.set_password, store.remove, keyring.get_password | — | ValueError |
| `remote_sql(cfg, sql, write)` | [pascal/dev_services.py L273-L354](../../../pascal/dev_services.py#L273-L354) | PermissionError, cur.execute, lifecycle.checkpoint, lifecycle.remaining, keyring.get_password, pg8000.dbapi.connect, cx.cursor, pymysql.connect | — | PermissionError, RuntimeError |
| `statement(profile, view, sql, table, write)` | [pascal/dev_services.py L357-L403](../../../pascal/dev_services.py#L357-L403) | connection, PermissionError, db.safe, re.fullmatch, ValueError, PRIVATE.search, re.match, re.search | — | PermissionError, ValueError |
| `query(write, profile, sql, table, view)` | [pascal/dev_services.py L406-L438](../../../pascal/dev_services.py#L406-L438) | statement, time.monotonic, round, db.record, host.query_database, remote_sql, db.path, PRIVATE.search | — | — |
| `repo()` | [pascal/dev_services.py L441-L445](../../../pascal/dev_services.py#L441-L445) | db.project, db.path, projects.git_boundary | — | — |
| `association()` | [pascal/dev_services.py L448-L452](../../../pascal/dev_services.py#L448-L452) | ValueError, db.project, re.fullmatch | — | ValueError |
| `reference(value)` | [pascal/dev_services.py L455-L458](../../../pascal/dev_services.py#L455-L458) | ValueError, re.fullmatch | — | ValueError |
| `git_args(action, value)` | [pascal/dev_services.py L461-L482](../../../pascal/dev_services.py#L461-L482) | reference, association | — | — |
| `git(action, value)` | [pascal/dev_services.py L485-L489](../../../pascal/dev_services.py#L485-L489) | db.redact, host.git, repo, git_args | — | — |
| `sync(action, branch, account)` | [pascal/dev_services.py L492-L510](../../../pascal/dev_services.py#L492-L510) | reference, projects.token_for, host.git, association, repo, ValueError, db.redact, out.replace | — | ValueError |
| `github(action, number, account, message)` | [pascal/dev_services.py L513-L592](../../../pascal/dev_services.py#L513-L592) | association, toolkit.http_request, toolkit.send_request, json.loads, ValueError, json.dumps, body.replace, re.fullmatch | — | ValueError |


## pascal/dev_state.py

Project-scoped configuration and reduced development evidence.

| Declaration | Source | Selected calls | SQL | Raises |
|---|---|---|---|---|
| `project()` | [pascal/dev_state.py L13-L14](../../../pascal/dev_state.py#L13-L14) | — | — | — |
| `scope()` | [pascal/dev_state.py L17-L18](../../../pascal/dev_state.py#L17-L18) | permissions.local_identity, socket.gethostname | — | — |
| `path(value, allow_meta, database)` | [pascal/dev_state.py L21-L67](../../../pascal/dev_state.py#L21-L67) | project, projects.root, projects.resolve, permissions._protected_path, PermissionError, item.relative_to, item.is_relative_to, store.db | projects · tx | PermissionError, ValueError |
| `relative(p)` | [pascal/dev_state.py L70-L71](../../../pascal/dev_state.py#L70-L71) | p.relative_to, projects.root, project | — | — |
| `digest(data)` | [pascal/dev_state.py L74-L75](../../../pascal/dev_state.py#L74-L75) | hashlib.sha256 | — | — |
| `safe(text)` | [pascal/dev_state.py L78-L87](../../../pascal/dev_state.py#L78-L87) | documents.SENSITIVE.search, re.search, ValueError | — | ValueError |
| `redact(text)` | [pascal/dev_state.py L90-L108](../../../pascal/dev_state.py#L90-L108) | re.sub, '\n'.join, text.splitlines, documents.SENSITIVE.search, re.search | — · tx | — |
| `envelope(keys)` | [pascal/dev_state.py L111-L112](../../../pascal/dev_state.py#L111-L112) | json.dumps, scope | — | — |
| `profiles(c)` | [pascal/dev_state.py L115-L128](../../../pascal/dev_state.py#L115-L128) | store.check_scope, c.execute, scope, store.db, profiles, data.setdefault, agents.unseal, envelope | dev_profiles · tx | — |
| `get(kind, name, default)` | [pascal/dev_state.py L131-L132](../../../pascal/dev_state.py#L131-L132) | profiles | — | — |
| `settings(kind, name, value, revision)` | [pascal/dev_state.py L135-L170](../../../pascal/dev_state.py#L135-L170) | store.db, c.execute, lifecycle._stop, lifecycle._event, PermissionError, lifecycle._get, ValueError, agents.seal | dev_profiles · tx | PermissionError, ValueError |
| `record(op, value)` | [pascal/dev_state.py L173-L198](../../../pascal/dev_state.py#L173-L198) | ValueError, store.db, c.execute, store.check_scope, time.time, permissions._canonical, scope, store.prefs | dev_reports · tx | ValueError |
| `reports(run)` | [pascal/dev_state.py L201-L211](../../../pascal/dev_state.py#L201-L211) | store.db, store.check_scope, scope, c.execute, agents.unseal, envelope | dev_reports · tx | — |
| `report(run)` | [pascal/dev_state.py L214-L217](../../../pascal/dev_state.py#L214-L217) | PermissionError, next, reports | — | PermissionError |
| `history()` | [pascal/dev_state.py L220-L235](../../../pascal/dev_state.py#L220-L235) | reports | — | — |


## pascal/development.py

Development Workbench registry. All adapters are dispatched by the shared engine.

| Declaration | Source | Selected calls | SQL | Raises |
|---|---|---|---|---|
| `config(v)` | [pascal/development.py L55-L100](../../../pascal/development.py#L55-L100) | services.json_object, db.safe, ValueError, re.fullmatch, services.database, services.template, json.dumps, process.args_list | — | ValueError |
| `profile(v)` | [pascal/development.py L103-L104](../../../pascal/development.py#L103-L104) | db.settings, config | — | — |
| `home()` | [pascal/development.py L107-L121](../../../pascal/development.py#L107-L121) | db.project, socket.gethostname, projects.inspect_environment, db.profiles | — | — |
| `context(kind, path, start, end, sha256, run)` | [pascal/development.py L124-L148](../../../pascal/development.py#L124-L148) | files.inspect, ValueError, PermissionError, host.git, db.report, db.safe, '\n'.join, services.repo | — | ValueError, PermissionError |
| `overview()` | [pascal/development.py L151-L225](../../../pascal/development.py#L151-L225) | files.tree, sum, rows.extend, missing.add, db.reports, security.history, process.discover, os.path.splitext | — | — |
| `scope_target(kind, v)` | [pascal/development.py L228-L336](../../../pascal/development.py#L228-L336) | caps.add, db.path, caps.update, process.target, config, services.connection, json.dumps, services.api_input | — | ValueError |
| `policy(op, v, caller, project)` | [pascal/development.py L339-L361](../../../pascal/development.py#L339-L361) | scope_target, PermissionError, ValueError, documents.clean, getattr | — | PermissionError, ValueError |
| `recheck(key, v)` | [pascal/development.py L364-L372](../../../pascal/development.py#L364-L372) | scope_target, store.db, lifecycle._get, lifecycle._stop, permissions._load, permissions._key, PermissionError | — · tx | PermissionError |
| `open_file(path)` | [pascal/development.py L375-L378](../../../pascal/development.py#L375-L378) | files.inspect, db.record | — | — |
| `changes()` | [pascal/development.py L381-L387](../../../pascal/development.py#L381-L387) | host.git, services.repo, db.redact, db.digest, value.encode | — | — |
| `register(key, name, description, fields, handler, level, network)` | [pascal/development.py L390-L405](../../../pascal/development.py#L390-L405) | tool, handler, recheck | — | — |
| `register.invoke(v)` | [pascal/development.py L402-L405](../../../pascal/development.py#L402-L405) | tool, handler, recheck | — | — |


## pascal/engineering.py

Project tools registered with the existing PASCAL dispatcher.

| Declaration | Source | Selected calls | SQL | Raises |
|---|---|---|---|---|
| `dependencies(path)` | [pascal/engineering.py L19-L28](../../../pascal/engineering.py#L19-L28) | tool, ValueError, projects.inspect_environment, projects.manifest_data, field, Path | — | ValueError |
| `diagnose(path)` | [pascal/engineering.py L38-L64](../../../pascal/engineering.py#L38-L64) | tool, Path, projects._read, file.suffix.lower, field, ast.parse, json.loads, text.splitlines | — | ValueError |
| `tests(path)` | [pascal/engineering.py L74-L112](../../../pascal/engineering.py#L74-L112) | tool, json.loads, lifecycle.progress, projects._read, ValueError, lifecycle.step_number.set, sum, field | — | ValueError |


## pascal/host.py

Implement local system, Git, database and container tools

| Declaration | Source | Selected calls | SQL | Raises |
|---|---|---|---|---|
| `command(args, cwd, limit, env, timeout)` | [pascal/host.py L40-L95](../../../pascal/host.py#L40-L95) | shutil.which, FileNotFoundError, tempfile.TemporaryFile, subprocess.Popen, out.seek, out.read, ValueError, time.monotonic | — | FileNotFoundError, ValueError, subprocess.TimeoutExpired |
| `dependencies()` | [pascal/host.py L110-L144](../../../pascal/host.py#L110-L144) | tool, shutil.which, time.monotonic, command, json.loads | — | — |
| `install_dependency(binary)` | [pascal/host.py L157-L202](../../../pascal/host.py#L157-L202) | tool, subprocess.run, next, ValueError, choice, shutil.which, lifecycle.remaining, getattr | — | ValueError |
| `metrics()` | [pascal/host.py L205-L217](../../../pascal/host.py#L205-L217) | psutil.virtual_memory, psutil.disk_usage, psutil.cpu_percent, psutil.pids, store.data_dir | — | — |
| `system_info()` | [pascal/host.py L227-L257](../../../pascal/host.py#L227-L257) | tool, platform.release, platform.processor, platform.machine, socket.gethostname, psutil.cpu_count, psutil.boot_time, metrics | — | — |
| `processes()` | [pascal/host.py L267-L289](../../../pascal/host.py#L267-L289) | tool, time.sleep, psutil.process_iter, p.cpu_percent, round, p.status, p.memory_info | — | — |
| `interfaces()` | [pascal/host.py L300-L312](../../../pascal/host.py#L300-L312) | tool, psutil.net_if_stats, psutil.net_if_addrs | — | — |
| `listeners()` | [pascal/host.py L322-L327](../../../pascal/host.py#L322-L327) | tool, psutil.net_connections | — | — |
| `localapi(port, path)` | [pascal/host.py L342-L377](../../../pascal/host.py#L342-L377) | tool, http.client.HTTPConnection, time.monotonic, ValueError, listeners, conn.request, conn.getresponse, evidence.update | — | ValueError |
| `routes()` | [pascal/host.py L387-L395](../../../pascal/host.py#L387-L395) | tool, command | — | — |
| `env()` | [pascal/host.py L404-L405](../../../pascal/host.py#L404-L405) | tool, os.get_exec_path | — | — |
| `list_files(path)` | [pascal/host.py L421-L444](../../../pascal/host.py#L421-L444) | tool, p.stat, projects.resolve, Path, time.strftime, r['name'].lower, p.is_dir, time.localtime | — | — |
| `file_hash(path, algorithm)` | [pascal/host.py L455-L459](../../../pascal/host.py#L455-L459) | tool, hashlib.new, _stream, digest.hexdigest, Path | — | — |
| `_stream(source, write)` | [pascal/host.py L462-L471](../../../pascal/host.py#L462-L471) | lifecycle.progress, lifecycle.checkpoint, os.fstat, source.read, write, source.fileno | — | — |
| `file_info(path)` | [pascal/host.py L481-L492](../../../pascal/host.py#L481-L492) | tool, p.open, stream.read, Path, p.absolute, p.stat, head.hex, head.decode | — | — |
| `copy_file(path, destination)` | [pascal/host.py L503-L520](../../../pascal/host.py#L503-L520) | tool, target.open, f, Path, _stream, dst.flush, os.fstat, dst.close | — | — |
| `git(repo, args, https)` | [pascal/host.py L523-L611](../../../pascal/host.py#L523-L611) | command, env.update, re.search, options.extend, PermissionError, re.fullmatch, projects.resolve, k.upper | — | PermissionError |
| `git_status(repo)` | [pascal/host.py L622-L623](../../../pascal/host.py#L622-L623) | tool, git | — | — |
| `git_info(repo, view)` | [pascal/host.py L641-L649](../../../pascal/host.py#L641-L649) | tool, git, choice | — | — |
| `git_change(repo, action, value)` | [pascal/host.py L676-L687](../../../pascal/host.py#L676-L687) | tool, ValueError, git, choice, f, value.startswith | — | ValueError |
| `query_database(path, statement, writable, metadata)` | [pascal/host.py L693-L751](../../../pascal/host.py#L693-L751) | sqlite3.connect, conn.execute, conn.setlimit, conn.set_authorizer, conn.set_progress_handler, conn.close, lifecycle.remaining, time.monotonic | — | — |
| `query_database.check_query()` | [pascal/host.py L719-L727](../../../pascal/host.py#L719-L727) | time.monotonic, lifecycle.checkpoint | — | — |
| `sqlite_query(path, sql)` | [pascal/host.py L769-L770](../../../pascal/host.py#L769-L770) | tool, query_database, f | — | — |
| `sqlite_write(path, statement)` | [pascal/host.py L781-L782](../../../pascal/host.py#L781-L782) | tool, query_database, f | — | — |
| `docker_list(view)` | [pascal/host.py L799-L808](../../../pascal/host.py#L799-L808) | tool, command, json.loads, choice, out.splitlines | — | — |
| `check_name(s)` | [pascal/host.py L814-L816](../../../pascal/host.py#L814-L816) | re.fullmatch, ValueError | — | ValueError |
| `docker_inspect(container, view)` | [pascal/host.py L827-L834](../../../pascal/host.py#L827-L834) | tool, check_name, command, choice | — | — |
| `docker_control(container, action)` | [pascal/host.py L846-L848](../../../pascal/host.py#L846-L848) | tool, check_name, command, choice | — | — |
| `contexts()` | [pascal/host.py L858-L859](../../../pascal/host.py#L858-L859) | tool, command | — | — |
| `cluster(resource, context, namespace)` | [pascal/host.py L879-L885](../../../pascal/host.py#L879-L885) | tool, command, choice, f | — | — |


## pascal/lab.py

Network Laboratory registry, scoped evidence and explicit knowledge publication.

| Declaration | Source | Selected calls | SQL | Raises |
|---|---|---|---|---|
| `read(c, rid)` | [pascal/lab.py L165-L173](../../../pascal/lab.py#L165-L173) | store.check_scope, agents.unseal, PermissionError, c.execute, permissions.local_identity | network_reports | PermissionError |
| `destination(c, report, collection)` | [pascal/lab.py L176-L181](../../../pascal/lab.py#L176-L181) | read, knowledge._collection | — | — |
| `policy(op, v, caller)` | [pascal/lab.py L184-L255](../../../pascal/lab.py#L184-L255) | PermissionError, probe.number, probe.hostname, extra.add, probe.origin, store.db, ValueError, ipaddress.ip_address | — · tx | PermissionError, ValueError |
| `retain(report)` | [pascal/lab.py L258-L282](../../../pascal/lab.py#L258-L282) | permissions.local_identity, store.db, c.execute, store.check_scope, agents.seal, permissions._canonical, store.prefs | network_reports · tx | — |
| `perform(op, handler, values)` | [pascal/lab.py L285-L357](../../../pascal/lab.py#L285-L357) | policy, retain, PermissionError, extra.add, probe.origin, store.db, lifecycle._get, handler | — · tx | PermissionError |
| `register(key, spec)` | [pascal/lab.py L360-L374](../../../pascal/lab.py#L360-L374) | tool, perform | — | — |
| `register.diagnostic(values)` | [pascal/lab.py L373-L374](../../../pascal/lab.py#L373-L374) | tool, perform | — | — |
| `history()` | [pascal/lab.py L382-L393](../../../pascal/lab.py#L382-L393) | tool, store.db, store.check_scope, c.execute, permissions.local_identity, packets.available | network_reports · tx | — |
| `report(report)` | [pascal/lab.py L403-L405](../../../pascal/lab.py#L403-L405) | tool, store.db, read | — · tx | — |
| `publish(report, collection)` | [pascal/lab.py L416-L430](../../../pascal/lab.py#L416-L430) | tool, store.db, c.execute, lifecycle._get, permissions._load, read, index_snapshot, f | — · tx | PermissionError |
| `index_snapshot(c, run, report, collection, value, namespace)` | [pascal/lab.py L433-L469](../../../pascal/lab.py#L433-L469) | documents.options, documents.chunks, time.time, documents.fingerprint, lifecycle._stop, c.execute, c.executemany, knowledge.identifier | kb_sources, kb_source_versions, kb_documents, kb_chunks | — |


## pascal/netobserve.py

Local, passive network observations. No route writes, probes or scans.

| Declaration | Source | Selected calls | SQL | Raises |
|---|---|---|---|---|
| `native(name, args)` | [pascal/netobserve.py L16-L22](../../../pascal/netobserve.py#L16-L22) | host.command, Path | — | — |
| `kind(name, addrs)` | [pascal/netobserve.py L25-L34](../../../pascal/netobserve.py#L25-L34) | re.search | — | — |
| `address(a)` | [pascal/netobserve.py L37-L50](../../../pascal/netobserve.py#L37-L50) | ip.ip_address, ip.ip_network | — | — |
| `adapters(interface)` | [pascal/netobserve.py L53-L83](../../../pascal/netobserve.py#L53-L83) | psutil.net_if_stats, psutil.net_io_counters, next, ValueError, psutil.net_if_addrs, address, kind | — | ValueError |
| `interfaces(interface, samples)` | [pascal/netobserve.py L90-L95](../../../pascal/netobserve.py#L90-L95) | _sample, live_samples.pop | — | — |
| `_sample(interface, samples)` | [pascal/netobserve.py L98-L139](../../../pascal/netobserve.py#L98-L139) | adapters, time.time, lifecycle.progress, lifecycle.checkpoint, time.sleep, state.keys, last.keys | — | — |
| `subnet(address)` | [pascal/netobserve.py L142-L178](../../../pascal/netobserve.py#L142-L178) | ip.ip_interface, next, n.hosts, adapters | — | — |
| `sockets(interface, protocol, search)` | [pascal/netobserve.py L181-L225](../../../pascal/netobserve.py#L181-L225) | psutil.net_connections, search.casefold, adapters, psutil.Process | — | — |
| `parse_routes(text)` | [pascal/netobserve.py L228-L266](../../../pascal/netobserve.py#L228-L266) | text.splitlines, ip.ip_network, ip.ip_address, parts.index | — | — |
| `routes()` | [pascal/netobserve.py L269-L290](../../../pascal/netobserve.py#L269-L290) | parse_routes, native | — | — |
| `local_network(interface, network)` | [pascal/netobserve.py L293-L312](../../../pascal/netobserve.py#L293-L312) | ip.ip_network, ValueError, adapters, net.subnet_of | — | ValueError |
| `neighbors(interface, network)` | [pascal/netobserve.py L315-L361](../../../pascal/netobserve.py#L315-L361) | local_network, text.splitlines, adapters, re.match, match.groups, ip.ip_address, next, native | — | OSError |
| `wifi_fields(raw)` | [pascal/netobserve.py L364-L397](../../../pascal/netobserve.py#L364-L397) | raw.splitlines, line.partition, re.sub | — | — |
| `wifi()` | [pascal/netobserve.py L400-L434](../../../pascal/netobserve.py#L400-L434) | re.fullmatch, wifi_fields, native | — | — |
| `topology(interface, network)` | [pascal/netobserve.py L437-L477](../../../pascal/netobserve.py#L437-L477) | routes, sockets, neighbors, node, adapters, link, nodes[key]['details'].update | — | — |
| `topology.node(key, kind, info)` | [pascal/netobserve.py L444-L448](../../../pascal/netobserve.py#L444-L448) | nodes[key]['details'].update | — | — |
| `topology.link(a, b, relation)` | [pascal/netobserve.py L450-L452](../../../pascal/netobserve.py#L450-L452) | — | — | — |


## pascal/netprobe.py

Single-target probes for the workstation. No redirects or TLS verification overrides.

| Declaration | Source | Selected calls | SQL | Raises |
|---|---|---|---|---|
| `number(value, low, high)` | [pascal/netprobe.py L22-L25](../../../pascal/netprobe.py#L22-L25) | ValueError, re.fullmatch | — | ValueError |
| `hostname(value)` | [pascal/netprobe.py L28-L49](../../../pascal/netprobe.py#L28-L49) | ipaddress.ip_address, ValueError, re.fullmatch, value.rstrip | — | ValueError |
| `origin(url)` | [pascal/netprobe.py L52-L69](../../../pascal/netprobe.py#L52-L69) | urlsplit, hostname, re.search, ValueError | — | ValueError |
| `resolvers(servers)` | [pascal/netprobe.py L72-L78](../../../pascal/netprobe.py#L72-L78) | ValueError, dict.fromkeys, ipaddress.ip_address, hostname | — | ValueError |
| `lookup(host, record, servers)` | [pascal/netprobe.py L81-L118](../../../pascal/netprobe.py#L81-L118) | resolvers, lifecycle.checkpoint, time.monotonic, round, ipaddress.ip_address, dns.resolver.Resolver, resolver.resolve, row.update | — | — |
| `cert_info(raw)` | [pascal/netprobe.py L121-L137](../../../pascal/netprobe.py#L121-L137) | x509.load_der_x509_certificate, leaf.extensions.get_extension_for_class, leaf.subject.rfc4514_string, leaf.issuer.rfc4514_string, leaf.not_valid_before_utc.isoformat, leaf.not_valid_after_utc.isoformat, leaf.fingerprint, hashes.SHA256 | — | — |
| `negotiated(sock)` | [pascal/netprobe.py L140-L151](../../../pascal/netprobe.py#L140-L151) | getattr, sock.version, cert_info, sock.cipher, sock.getpeercert, chain | — | — |
| `tls(host, port)` | [pascal/netprobe.py L154-L176](../../../pascal/netprobe.py#L154-L176) | socket.create_connection, negotiated, lifecycle.remaining, ssl.create_default_context | — | — |
| `request(url, timeout, limit, method, query, headers, body, measure, inspect_head)` | [pascal/netprobe.py L179-L295](../../../pascal/netprobe.py#L179-L295) | origin, toolkit.http_request, req.header_items, urlsplit, time.monotonic, cls, ValueError, conn.connect | — | ValueError, TimeoutError |
| `bandwidth(url, timeout, limit)` | [pascal/netprobe.py L298-L299](../../../pascal/netprobe.py#L298-L299) | request | — | — |
| `ping(host, count, wait)` | [pascal/netprobe.py L302-L351](../../../pascal/netprobe.py#L302-L351) | lifecycle.checkpoint, re.search, lifecycle.progress, abs, netobserve.native, time.sleep, zip, round | — | — |


## pascal/packets.py

Opt-in Windows Npcap metadata capture. No payload storage or transmit API.

| Declaration | Source | Selected calls | SQL | Raises |
|---|---|---|---|---|
| `available()` | [pascal/packets.py L20-L21](../../../pascal/packets.py#L20-L21) | driver.is_file | — | — |
| `decode(frame, stamp, original)` | [pascal/packets.py L24-L59](../../../pascal/packets.py#L24-L59) | struct.unpack_from, int.from_bytes, ipaddress.ip_address, base64.b64encode | — | — |
| `pcap(rows)` | [pascal/packets.py L62-L76](../../../pascal/packets.py#L62-L76) | bytearray, bytes, struct.pack, base64.b64decode, decode, data.extend, ValueError | — | ValueError |
| `Header class` | [pascal/packets.py L79-L85](../../../pascal/packets.py#L79-L85) | — | — | — |
| `Program class` | [pascal/packets.py L88-L89](../../../pascal/packets.py#L88-L89) | — | — | — |
| `Reader class` | [pascal/packets.py L92-L168](../../../pascal/packets.py#L92-L168) | ct.c_uint64, ct.CDLL, ct.create_string_buffer, lib.pcap_open_live, self.lib.pcap_close, ct.c_void_p, self.lib.pcap_next_ex, api.ConvertInterfaceAliasToLuid | — | OSError |
| `Reader.__init__(self, interface, protocol)` | [pascal/packets.py L93-L151](../../../pascal/packets.py#L93-L151) | ct.c_uint64, ct.CDLL, ct.create_string_buffer, lib.pcap_open_live, api.ConvertInterfaceAliasToLuid, api.ConvertInterfaceLuidToGuid, OSError, ct.POINTER | — | OSError |
| `Reader.close(self)` | [pascal/packets.py L153-L154](../../../pascal/packets.py#L153-L154) | self.lib.pcap_close | — | — |
| `Reader.poll(self)` | [pascal/packets.py L156-L168](../../../pascal/packets.py#L156-L168) | ct.c_void_p, self.lib.pcap_next_ex, ct.POINTER, ct.byref, OSError, decode, ct.string_at | — | OSError |
| `control(session, rid, command)` | [pascal/packets.py L171-L185](../../../pascal/packets.py#L171-L185) | time.monotonic, PermissionError | — | PermissionError |
| `capture(interface, protocol, seconds, limit, peer)` | [pascal/packets.py L188-L243](../../../pascal/packets.py#L188-L243) | netobserve.adapters, time.monotonic, available, ValueError, lifecycle.checkpoint, permissions.check_access, handle.poll, handle.close | — | ValueError |


## pascal/security.py

Scoped security assessments, evidence and operator decisions on the standard engine.

| Declaration | Source | Selected calls | SQL | Raises |
|---|---|---|---|---|
| `scope()` | [pascal/security.py L179-L180](../../../pascal/security.py#L179-L180) | permissions.local_identity, socket.gethostname | — | — |
| `envelope(rid)` | [pascal/security.py L183-L184](../../../pascal/security.py#L183-L184) | json.dumps, scope | — | — |
| `read(c, rid)` | [pascal/security.py L187-L226](../../../pascal/security.py#L187-L226) | store.check_scope, agents.unseal, PermissionError, envelope, item.update, value.startswith, c.execute, scope | security_assessments, security_findings, security_changes | PermissionError |
| `decision(c, v)` | [pascal/security.py L229-L248](../../../pascal/security.py#L229-L248) | read, next, knowledge._collection, ValueError | — | ValueError |
| `approved(c, target)` | [pascal/security.py L251-L259](../../../pascal/security.py#L251-L259) | store.check_scope, lifecycle._get, lifecycle._stop, permissions._load, permissions._key, PermissionError | — | PermissionError |
| `selected(key, path)` | [pascal/security.py L262-L263](../../../pascal/security.py#L262-L263) | files.selection | — | — |
| `prefix()` | [pascal/security.py L266-L267](../../../pascal/security.py#L266-L267) | socket.gethostname | — | — |
| `policy(op, v, caller)` | [pascal/security.py L270-L347](../../../pascal/security.py#L270-L347) | PermissionError, files.local, selected, extra.add, path.is_dir, ValueError, documents.clean, deps.baselines | — · tx | PermissionError, ValueError |
| `save(report)` | [pascal/security.py L350-L381](../../../pascal/security.py#L350-L381) | permissions._canonical, documents.SENSITIVE.search, ValueError, store.db, c.execute, store.check_scope, lifecycle._stop, c.executemany | security_assessments, security_findings · tx | ValueError, PermissionError |
| `perform(key, handler, v)` | [pascal/security.py L384-L506](../../../pascal/security.py#L384-L506) | policy, scope, time.time, lifecycle.checkpoint, handler, report['findings'].sort, save, v.pop | — · tx | PermissionError, ValueError |
| `perform.find(rule, title, severity, evidence, advice, component, potential, advisories, reference)` | [pascal/security.py L437-L490](../../../pascal/security.py#L437-L490) | ValueError, uuid4 | — | ValueError |
| `register(key, spec)` | [pascal/security.py L509-L522](../../../pascal/security.py#L509-L522) | tool, perform | — | — |
| `register.inspect(values)` | [pascal/security.py L521-L522](../../../pascal/security.py#L521-L522) | tool, perform | — | — |
| `history(page)` | [pascal/security.py L536-L579](../../../pascal/security.py#L536-L579) | tool, store.db, store.check_scope, f, lifecycle.checkpoint, read, findings.extend, socket.gethostname | security_assessments · tx | — |
| `report(report)` | [pascal/security.py L589-L591](../../../pascal/security.py#L589-L591) | tool, store.db, read | — · tx | — |
| `status(v)` | [pascal/security.py L607-L608](../../../pascal/security.py#L607-L608) | tool, record_decision, f, choice | — | — |
| `verify(v)` | [pascal/security.py L624-L625](../../../pascal/security.py#L624-L625) | tool, record_decision, f, choice | — | — |
| `record_decision(v)` | [pascal/security.py L628-L661](../../../pascal/security.py#L628-L661) | store.db, c.execute, approved, next, lifecycle._event, read, ValueError, prefix | security_findings, security_changes · tx | ValueError |
| `publish(v)` | [pascal/security.py L672-L684](../../../pascal/security.py#L672-L684) | tool, store.db, c.execute, approved, read, lab.index_snapshot, f, permissions.security_namespace | — · tx | — |
| `changes(r)` | [pascal/security.py L687-L706](../../../pascal/security.py#L687-L706) | — | — | — |
| `compare(before, after)` | [pascal/security.py L719-L762](../../../pascal/security.py#L719-L762) | tool, store.db, ValueError, changes, f, read, rules, old.keys | — · tx | ValueError |
| `compare.rules(r)` | [pascal/security.py L733-L734](../../../pascal/security.py#L733-L734) | — | — | — |
| `brief(v)` | [pascal/security.py L778-L781](../../../pascal/security.py#L778-L781) | tool, security_reports.download, f, choice | — | — |


## pascal/security_checks.py

One authorized HEAD response, passive Phase 7 correlation and local baseline checks.

| Declaration | Source | Selected calls | SQL | Raises |
|---|---|---|---|---|
| `site(url)` | [pascal/security_checks.py L20-L34](../../../pascal/security_checks.py#L20-L34) | netprobe.origin, ValueError, urlsplit, re.fullmatch | — | ValueError |
| `tls(find, data, component)` | [pascal/security_checks.py L37-L78](../../../pascal/security_checks.py#L37-L78) | find, datetime.fromisoformat, datetime.now | — | — |
| `web(find, live, url)` | [pascal/security_checks.py L81-L209](../../../pascal/security_checks.py#L81-L209) | site, origin.startswith, toolkit.headers_inspect, WEB_SLOT.acquire, ValueError, netprobe.request, WEB_SLOT.release, k.lower | — | ValueError |
| `web.summarize(status, headers, peer)` | [pascal/security_checks.py L85-L197](../../../pascal/security_checks.py#L85-L197) | toolkit.headers_inspect, k.lower, find, '\n'.join, urlsplit, tls, key.lower, urljoin | — | — |
| `sources(value)` | [pascal/security_checks.py L212-L235](../../../pascal/security_checks.py#L212-L235) | ValueError, store.db, PermissionError, value.replace, lab.read, socket.gethostname | — · tx | ValueError, PermissionError |
| `network_scope(reports)` | [pascal/security_checks.py L238-L241](../../../pascal/security_checks.py#L238-L241) | sources, hashlib.sha256, permissions._canonical | — | — |
| `network(find, live, reports)` | [pascal/security_checks.py L244-L354](../../../pascal/security_checks.py#L244-L354) | sources, lifecycle.checkpoint, item.update, find, hashlib.sha256, permissions._canonical, tls | — | — |
| `windows()` | [pascal/security_checks.py L375-L397](../../../pascal/security_checks.py#L375-L397) | Path, host.command, json.loads | — | — |
| `audit(find, live)` | [pascal/security_checks.py L400-L463](../../../pascal/security_checks.py#L400-L463) | windows, find | — | — |


## pascal/security_crypto.py

Local cryptographic inspections. User input and derived material stay in live results.

| Declaration | Source | Selected calls | SQL | Raises |
|---|---|---|---|---|
| `public(text)` | [pascal/security_crypto.py L45-L51](../../../pascal/security_crypto.py#L45-L51) | data.startswith, ValueError, serialization.load_pem_public_key, serialization.load_ssh_public_key | — | ValueError |
| `verify(key, algorithm, signature, data)` | [pascal/security_crypto.py L54-L70](../../../pascal/security_crypto.py#L54-L70) | key.verify, padding.PKCS1v15, hashes.SHA256, ValueError | — | ValueError |
| `crypto(find, live, action, text, key, public_key, expected, length, algorithm)` | [pascal/security_crypto.py L73-L179](../../../pascal/security_crypto.py#L73-L179) | ValueError, action.startswith, toolkit.hash_text, find, toolkit.hmac_sign, hmac.compare_digest, toolkit.random_value, action.lower | — | ValueError |
| `decode(part)` | [pascal/security_crypto.py L182-L188](../../../pascal/security_crypto.py#L182-L188) | base64.urlsafe_b64decode, re.fullmatch, ValueError, base64.urlsafe_b64encode | — | ValueError |
| `unique(items)` | [pascal/security_crypto.py L191-L195](../../../pascal/security_crypto.py#L191-L195) | ValueError | — | ValueError |
| `jwt(find, live, token, mode, public_key)` | [pascal/security_crypto.py L198-L305](../../../pascal/security_crypto.py#L198-L305) | decode, time.time, json.loads, ValueError, find, alg.lower, verify, public | — | ValueError |
| `authentication(find, live, storage, mfa, session, rotation)` | [pascal/security_crypto.py L308-L349](../../../pascal/security_crypto.py#L308-L349) | find | — | — |


## pascal/security_dependencies.py

Static manifest inventory and explicitly selected package advisories. No install hooks.

| Declaration | Source | Selected calls | SQL | Raises |
|---|---|---|---|---|
| `valid_name(name)` | [pascal/security_dependencies.py L57-L62](../../../pascal/security_dependencies.py#L57-L62) | re.fullmatch, documents.SENSITIVE.search | — | — |
| `number(value)` | [pascal/security_dependencies.py L65-L67](../../../pascal/security_dependencies.py#L65-L67) | re.fullmatch, value.count | — | — |
| `validate(v)` | [pascal/security_dependencies.py L70-L81](../../../pascal/security_dependencies.py#L70-L81) | ValueError, valid_name, number | — | ValueError |
| `check(find, eco, name, version, source)` | [pascal/security_dependencies.py L84-L100](../../../pascal/security_dependencies.py#L84-L100) | number, find, name.lower | — | — |
| `assess(find, live, ecosystem, package, version, latest)` | [pascal/security_dependencies.py L103-L120](../../../pascal/security_dependencies.py#L103-L120) | check, find, number | — | — |
| `query(body)` | [pascal/security_dependencies.py L123-L146](../../../pascal/security_dependencies.py#L123-L146) | http.client.HTTPSConnection, conn.request, conn.getresponse, bytearray, json.loads, conn.close, lifecycle.remaining, ValueError | — | ValueError |
| `osv(find, live, ecosystem, package, version)` | [pascal/security_dependencies.py L149-L199](../../../pascal/security_dependencies.py#L149-L199) | query, ValueError, find, re.fullmatch, time.time | — | ValueError |
| `parse(name, text)` | [pascal/security_dependencies.py L202-L296](../../../pascal/security_dependencies.py#L202-L296) | documents.SENSITIVE.search, version.startswith, version.removeprefix, text.splitlines, re.fullmatch, json.loads, valid_name, add | — | ValueError |
| `parse.add(eco, key, version, license, parent, locked)` | [pascal/security_dependencies.py L205-L235](../../../pascal/security_dependencies.py#L205-L235) | documents.SENSITIVE.search, version.startswith, version.removeprefix, valid_name, re.fullmatch, number | — | — |
| `baselines(text)` | [pascal/security_dependencies.py L299-L316](../../../pascal/security_dependencies.py#L299-L316) | text.splitlines, ValueError, valid_name, number | — | ValueError |
| `dependencies(find, live, rows, baseline)` | [pascal/security_dependencies.py L319-L377](../../../pascal/security_dependencies.py#L319-L377) | baselines, acquire, lifecycle.progress, parse, info.update, items.extend, check, seen.add | — | — |


## pascal/security_files.py

Bounded static analysis of an explicitly selected local file or flat directory.

| Declaration | Source | Selected calls | SQL | Raises |
|---|---|---|---|---|
| `local(value)` | [pascal/security_files.py L39-L92](../../../pascal/security_files.py#L39-L92) | raw.resolve, permissions._protected_path, path.stat, raw.drive.startswith, PermissionError, projects.resolve, raw.absolute, projects._link | projects · tx | PermissionError |
| `identity(s)` | [pascal/security_files.py L95-L96](../../../pascal/security_files.py#L95-L96) | — | — | — |
| `selection(path, manifests)` | [pascal/security_files.py L99-L135](../../../pascal/security_files.py#L99-L135) | local, base.is_dir, ValueError, paths.sort, p.stat, sum, base.iterdir, projects._link | — | ValueError, PermissionError |
| `snapshot(rows)` | [pascal/security_files.py L138-L141](../../../pascal/security_files.py#L138-L141) | hashlib.sha256, permissions._canonical, identity | — | — |
| `acquire(p, before)` | [pascal/security_files.py L144-L164](../../../pascal/security_files.py#L144-L164) | bytes, local, PermissionError, p.open, bytearray, identity, lifecycle.checkpoint, f.read | — | PermissionError |
| `executable(data)` | [pascal/security_files.py L167-L238](../../../pascal/security_files.py#L167-L238) | next, data.startswith, struct.unpack_from, result.update, u, ValueError, offset, re.fullmatch | — | ValueError |
| `executable.u(fmt, offset)` | [pascal/security_files.py L190-L191](../../../pascal/security_files.py#L190-L191) | struct.unpack_from | — | — |
| `executable.offset(addr)` | [pascal/security_files.py L215-L220](../../../pascal/security_files.py#L215-L220) | ValueError, u | — | ValueError |
| `timeline(data)` | [pascal/security_files.py L241-L256](../../../pascal/security_files.py#L241-L256) | data[:524288].splitlines, re.search, when[0].decode, category[0].decode | — | — |
| `analyze(find, live, rows, forensic, expected, indicators)` | [pascal/security_files.py L259-L370](../../../pascal/security_files.py#L259-L370) | ValueError, acquire, lifecycle.progress, oct, hmac.compare_digest, item.update, sum, indicators.lower | — | ValueError |


## pascal/security_reports.py

Local, operator-approved reports over existing authenticated laboratory evidence.

| Declaration | Source | Selected calls | SQL | Raises |
|---|---|---|---|---|
| `utc(stamp)` | [pascal/security_reports.py L33-L34](../../../pascal/security_reports.py#L33-L34) | datetime.fromtimestamp | — | — |
| `fingerprint(value)` | [pascal/security_reports.py L37-L38](../../../pascal/security_reports.py#L37-L38) | hashlib.sha256, permissions._canonical | — | — |
| `validate(values)` | [pascal/security_reports.py L41-L54](../../../pascal/security_reports.py#L41-L54) | ValueError, store.db, c.execute, security.read, ID.fullmatch, re.fullmatch | — · tx | ValueError |
| `safe_label(value)` | [pascal/security_reports.py L57-L70](../../../pascal/security_reports.py#L57-L70) | ' '.join, documents.SENSITIVE.search, re.search | — | — |
| `snapshot(r, severity)` | [pascal/security_reports.py L73-L168](../../../pascal/security_reports.py#L73-L168) | r['operation'].removeprefix, ValueError, sum, ID.fullmatch, utc, fingerprint, safe_label, datetime.now | — | ValueError |
| `pdf(data)` | [pascal/security_reports.py L171-L328](../../../pascal/security_reports.py#L171-L328) | io.BytesIO, Canvas, doc.setTitle, doc.setAuthor, start, line, doc.save, buf.getvalue | — | — |
| `pdf.text(x, yy, value, size, color, bold)` | [pascal/security_reports.py L187-L190](../../../pascal/security_reports.py#L187-L190) | doc.setFillColor, doc.setFont, doc.drawString, HexColor | — | — |
| `pdf.start()` | [pascal/security_reports.py L192-L204](../../../pascal/security_reports.py#L192-L204) | doc.setFillColor, doc.rect, text, doc.setStrokeColor, doc.line, doc.showPage, HexColor, doc.getPageNumber | — | — |
| `pdf.line(value, size, color, bold, space)` | [pascal/security_reports.py L206-L216](../../../pascal/security_reports.py#L206-L216) | simpleSplit, text, value.encode, start | — | — |
| `render(values)` | [pascal/security_reports.py L331-L341](../../../pascal/security_reports.py#L331-L341) | validate, snapshot, pdf, ValueError, json.dumps | — | ValueError |
| `download(values)` | [pascal/security_reports.py L344-L346](../../../pascal/security_reports.py#L344-L346) | render, base64.b64encode | — | — |
| `save_new(destination, values)` | [pascal/security_reports.py L349-L357](../../../pascal/security_reports.py#L349-L357) | Path, render, lifecycle.checkpoint, path.suffix.lower, ValueError, path.open, f.write, values['format'].lower | — | ValueError |


## pascal/infra_access.py

Strict SSH agent references and projection of Phase 6 capabilities.

| Declaration | Source | Selected calls | SQL | Raises |
|---|---|---|---|---|
| `workers(c)` | [pascal/infra_access.py L35-L53](../../../pascal/infra_access.py#L35-L53) | c.execute, machines.info, machines.owner, pick, machines.operations | rm_machines, rm_grants | — |
| `config(kind, cfg)` | [pascal/infra_access.py L56-L64](../../../pascal/infra_access.py#L56-L64) | netprobe.hostname, require, match, cfg['port'].isdigit | — | — |
| `bind(b)` | [pascal/infra_access.py L67-L81](../../../pascal/infra_access.py#L67-L81) | b.caps.add, require, db.path, b.resource.startswith, p.parent.is_dir, p.exists | — | — |
| `connection(cfg)` | [pascal/infra_access.py L85-L116](../../../pascal/infra_access.py#L85-L116) | socket.create_connection, paramiko.Transport, transport.start_client, transport.get_remote_server_key, require, lifecycle.checkpoint, paramiko.Agent, next | — | — |
| `run(b, phase)` | [pascal/infra_access.py L119-L168](../../../pascal/infra_access.py#L119-L168) | connection, transport.open_session, channel.settimeout, channel.invoke_subsystem, paramiko.SFTPClient, s.lstat, require, db.digest | — | — |


## pascal/infra_cloud.py

AWS profile adapter. An exact account check precedes all regional service calls.

| Declaration | Source | Selected calls | SQL | Raises |
|---|---|---|---|---|
| `config(kind, cfg)` | [pascal/infra_cloud.py L74-L77](../../../pascal/infra_cloud.py#L74-L77) | match | — | — |
| `bind(b)` | [pascal/infra_cloud.py L80-L99](../../../pascal/infra_cloud.py#L80-L99) | b.caps.add, match, require, sensitive | — | — |
| `session(cfg)` | [pascal/infra_cloud.py L102-L136](../../../pascal/infra_cloud.py#L102-L136) | require, creds.get_frozen_credentials, boto3.Session, Config, lifecycle.checkpoint, sdk.client, SharedCredentialProvider, sdk.get_available_regions | — | — |
| `session.client(name)` | [pascal/infra_cloud.py L132-L134](../../../pascal/infra_cloud.py#L132-L134) | lifecycle.checkpoint, sdk.client | — | — |
| `run(b, phase)` | [pascal/infra_cloud.py L139-L172](../../../pascal/infra_cloud.py#L139-L172) | session, require, lifecycle.checkpoint, operation, re.fullmatch, Issue, client | — | Issue |
| `operation(b, phase, client)` | [pascal/infra_cloud.py L175-L327](../../../pascal/infra_cloud.py#L175-L327) | a.startswith, datetime.now, ec2, client, svc.create_tags, pick, timedelta, getattr | — | Issue |
| `operation.ec2(key, resource)` | [pascal/infra_cloud.py L178-L190](../../../pascal/infra_cloud.py#L178-L190) | getattr, client, pick | — | — |
| `operation.state()` | [pascal/infra_cloud.py L202-L215](../../../pascal/infra_cloud.py#L202-L215) | next, digest, svc.describe_instances | — | — |


## pascal/infra_core.py

Shared types and bounded, non-shell plumbing for Infrastructure Workspace adapters.

| Declaration | Source | Selected calls | SQL | Raises |
|---|---|---|---|---|
| `Issue class` | [pascal/infra_core.py L14-L15](../../../pascal/infra_core.py#L14-L15) | — | — | — |
| `require(condition, message)` | [pascal/infra_core.py L18-L20](../../../pascal/infra_core.py#L18-L20) | Issue | — | Issue |
| `match(value, pattern)` | [pascal/infra_core.py L23-L28](../../../pascal/infra_core.py#L23-L28) | require, re.fullmatch | — | — |
| `digest(obj)` | [pascal/infra_core.py L31-L34](../../../pascal/infra_core.py#L31-L34) | db.digest, json.dumps | — | — |
| `unique(entries)` | [pascal/infra_core.py L37-L42](../../../pascal/infra_core.py#L37-L42) | require | — | — |
| `parse(text)` | [pascal/infra_core.py L45-L49](../../../pascal/infra_core.py#L45-L49) | json.loads, Issue | — | Issue |
| `sensitive(s)` | [pascal/infra_core.py L59-L60](../../../pascal/infra_core.py#L59-L60) | documents.SENSITIVE.search, SENSITIVE.search | — | — |
| `logs(text)` | [pascal/infra_core.py L63-L76](../../../pascal/infra_core.py#L63-L76) | re.search, text.splitlines, line[:1].isspace, sensitive | — | — |
| `clean(obj)` | [pascal/infra_core.py L79-L92](../../../pascal/infra_core.py#L79-L92) | clean, sensitive, documents.SENSITIVE.search | — | — |
| `pick(row, keys)` | [pascal/infra_core.py L95-L96](../../../pascal/infra_core.py#L95-L96) | — | — | — |
| `executable(name)` | [pascal/infra_core.py L99-L111](../../../pascal/infra_core.py#L99-L111) | shutil.which, Path, Path.cwd, found.lower, p.is_relative_to, db.scope, db.path | — | — |
| `Bound class` | [pascal/infra_core.py L115-L192](../../../pascal/infra_core.py#L115-L192) | field, db.path, dev_files.raw, self.identity.update, self.caps.add, executable, require, lifecycle.checkpoint | — | Issue |
| `Bound.cfg(self)` | [pascal/infra_core.py L126-L127](../../../pascal/infra_core.py#L126-L127) | — | — | — |
| `Bound.source(self)` | [pascal/infra_core.py L129-L134](../../../pascal/infra_core.py#L129-L134) | db.path, dev_files.raw, self.identity.update, self.caps.add, db.relative, db.digest | — | — |
| `Bound.cli(self, name)` | [pascal/infra_core.py L136-L141](../../../pascal/infra_core.py#L136-L141) | executable, require, self.identity.update, self.caps.add, Path | — | — |
| `Bound.command(self, cwd, env, args)` | [pascal/infra_core.py L143-L192](../../../pascal/infra_core.py#L143-L192) | lifecycle.checkpoint, permissions.check_access, require, host.command, Issue, result.endswith, k.upper | — | Issue |


## pascal/infra_docker.py

Docker CLI adapter. Pin the local engine, artifact bytes and resource identity.

| Declaration | Source | Selected calls | SQL | Raises |
|---|---|---|---|---|
| `config(kind, cfg)` | [pascal/infra_docker.py L97-L98](../../../pascal/infra_docker.py#L97-L98) | — | — | — |
| `context(directory)` | [pascal/infra_docker.py L101-L137](../../../pascal/infra_docker.py#L101-L137) | db.path, require, os.walk, validate, root.is_dir, lifecycle.checkpoint, files['Dockerfile'].decode, p.is_dir | — | ValueError |
| `compose(b)` | [pascal/infra_docker.py L140-L202](../../../pascal/infra_docker.py#L140-L202) | require, yaml_docs, b.data.update, match, context, b.source, sensitive, db.path | — | — |
| `bind(b)` | [pascal/infra_docker.py L205-L242](../../../pascal/infra_docker.py#L205-L242) | b.cli, b.identity.update, b.action.startswith, match, compose, context, b.caps.add, digest | — | — |
| `rows(value)` | [pascal/infra_docker.py L245-L248](../../../pascal/infra_docker.py#L245-L248) | value.startswith, json.loads, value.splitlines | — | — |
| `call(b, cwd, args)` | [pascal/infra_docker.py L251-L252](../../../pascal/infra_docker.py#L251-L252) | b.command | — | — |
| `listing(b, action)` | [pascal/infra_docker.py L255-L275](../../../pascal/infra_docker.py#L255-L275) | pick, rows, call | — | — |
| `details(b, kind)` | [pascal/infra_docker.py L278-L310](../../../pascal/infra_docker.py#L278-L310) | pick, json.loads, info.update, call | — | — |
| `staged(b, path)` | [pascal/infra_docker.py L313-L317](../../../pascal/infra_docker.py#L313-L317) | p.parent.mkdir, p.write_bytes | — | — |
| `compose_run(b, phase)` | [pascal/infra_docker.py L320-L383](../../../pascal/infra_docker.py#L320-L383) | tempfile.TemporaryDirectory, Path, staged, execute, json.dumps, call, pick, status | — | — |
| `compose_run.execute(tail)` | [pascal/infra_docker.py L336-L337](../../../pascal/infra_docker.py#L336-L337) | call | — | — |
| `compose_run.status()` | [pascal/infra_docker.py L356-L360](../../../pascal/infra_docker.py#L356-L360) | pick, rows, execute | — | — |
| `run(b, phase)` | [pascal/infra_docker.py L386-L469](../../../pascal/infra_docker.py#L386-L469) | call, require, a.startswith, next, pick, a.lower, details, json.loads | — | — |


## pascal/infra_kube.py

kubectl adapter. No global context switches, executable authentication or raw Secret output.

| Declaration | Source | Selected calls | SQL | Raises |
|---|---|---|---|---|
| `kubeconfig()` | [pascal/infra_kube.py L52-L61](../../../pascal/infra_kube.py#L52-L61) | require, file.read_bytes, yaml_docs, raw.decode, db.digest, Path.home, file.is_file, file.stat | — | — |
| `contexts()` | [pascal/infra_kube.py L64-L72](../../../pascal/infra_kube.py#L64-L72) | kubeconfig, pick | — | — |
| `select(doc, group, name)` | [pascal/infra_kube.py L75-L78](../../../pascal/infra_kube.py#L75-L78) | require | — | — |
| `config(kind, cfg)` | [pascal/infra_kube.py L81-L83](../../../pascal/infra_kube.py#L81-L83) | match | — | — |
| `manifest(b)` | [pascal/infra_kube.py L86-L132](../../../pascal/infra_kube.py#L86-L132) | require, yaml_docs, match, walk, b.identity.update, b.source, sensitive, digest | — | — |
| `walk(x)` | [pascal/infra_kube.py L135-L142](../../../pascal/infra_kube.py#L135-L142) | walk | — | — |
| `bind(b)` | [pascal/infra_kube.py L145-L185](../../../pascal/infra_kube.py#L145-L185) | b.cli, b.caps.update, kubeconfig, select, require, urlsplit, b.identity.update, match | — | — |
| `call(b, args)` | [pascal/infra_kube.py L188-L202](../../../pascal/infra_kube.py#L188-L202) | require, b.command, kubeconfig, Path.home | — | — |
| `summary(doc)` | [pascal/infra_kube.py L205-L238](../../../pascal/infra_kube.py#L205-L238) | pick, row.update, logs | — | — |
| `get(b, kind, name)` | [pascal/infra_kube.py L241-L253](../../../pascal/infra_kube.py#L241-L253) | json.loads, call, summary | — | — |
| `submit_manifest(b, current, dry)` | [pascal/infra_kube.py L256-L277](../../../pascal/infra_kube.py#L256-L277) | tempfile.TemporaryDirectory, f.write_text, call, Path, json.dumps | — | — |
| `review(b)` | [pascal/infra_kube.py L280-L318](../../../pascal/infra_kube.py#L280-L318) | call, require, json.loads, submit_manifest, result.update, json.dumps, summary, diff | — | — |
| `review.render(x)` | [pascal/infra_kube.py L308-L309](../../../pascal/infra_kube.py#L308-L309) | json.dumps | — | — |
| `run(b, phase)` | [pascal/infra_kube.py L321-L365](../../../pascal/infra_kube.py#L321-L365) | get, review, submit_manifest, call, logs, json.loads | — | — |


## pascal/infra_local.py

Machine snapshots, bounded project configuration and database diagnostics.

| Declaration | Source | Selected calls | SQL | Raises |
|---|---|---|---|---|
| `config(kind, cfg)` | [pascal/infra_local.py L55-L57](../../../pascal/infra_local.py#L55-L57) | dev_services.connection | — | — |
| `yaml_docs(text)` | [pascal/infra_local.py L60-L89](../../../pascal/infra_local.py#L60-L89) | require, unique, yaml.load_all, getattr, Issue, self.check_event, self.construct_object | — | Issue |
| `yaml_docs.Strict class` | [pascal/infra_local.py L61-L77](../../../pascal/infra_local.py#L61-L77) | require, unique, self.check_event, self.construct_object | — | — |
| `yaml_docs.Strict.compose_node(self, parent, index)` | [pascal/infra_local.py L62-L66](../../../pascal/infra_local.py#L62-L66) | require, self.check_event | — | — |
| `yaml_docs.Strict.construct_mapping(self, node, deep)` | [pascal/infra_local.py L68-L77](../../../pascal/infra_local.py#L68-L77) | unique, self.construct_object | — | — |
| `diff(old, new)` | [pascal/infra_local.py L92-L102](../../../pascal/infra_local.py#L92-L102) | require, '\n'.join, difflib.unified_diff, old.splitlines, new.splitlines, sum, map | — | — |
| `validate(name, text)` | [pascal/infra_local.py L105-L181](../../../pascal/infra_local.py#L105-L181) | require, Issue, yaml_docs, parse, tomllib.loads, re.sub, Path, configparser.RawConfigParser | — | Issue |
| `bind(b)` | [pascal/infra_local.py L184-L248](../../../pascal/infra_local.py#L184-L248) | dev_services.connection, db.path, b.caps.add, b.cli, b.action.endswith, require, b.identity.update, p.is_file | — | — |
| `inventory()` | [pascal/infra_local.py L251-L299](../../../pascal/infra_local.py#L251-L299) | db.path, os.walk, lifecycle.checkpoint, d.startswith, Path, name.lower, db.relative, p.stat | — | — |
| `database(b, phase)` | [pascal/infra_local.py L302-L365](../../../pascal/infra_local.py#L302-L365) | time.monotonic, db.path, sqlite3.connect, dev_services.remote_sql, p.stat, require, cx.execute, cx.set_progress_handler | — | — |
| `run(b, phase)` | [pascal/infra_local.py L368-L444](../../../pascal/infra_local.py#L368-L444) | a.endswith, dev_files.save, db.path, database, shutil.disk_usage, psutil.virtual_memory, psutil.win_service_iter, inventory | — | — |


## pascal/infra_state.py

Scoped profile generations and single-use, sealed infrastructure evidence.

| Declaration | Source | Selected calls | SQL | Raises |
|---|---|---|---|---|
| `envelope(keys)` | [pascal/infra_state.py L14-L15](../../../pascal/infra_state.py#L14-L15) | json.dumps, db.scope | — | — |
| `profiles(c)` | [pascal/infra_state.py L18-L29](../../../pascal/infra_state.py#L18-L29) | store.check_scope, c.execute, db.scope, agents.unseal, envelope | infra_profiles | — |
| `profile(name)` | [pascal/infra_state.py L32-L44](../../../pascal/infra_state.py#L32-L44) | store.db, require, profiles | — · tx | — |
| `active(c)` | [pascal/infra_state.py L47-L55](../../../pascal/infra_state.py#L47-L55) | store.check_scope, lifecycle._get, lifecycle._stop, permissions._load, permissions._key, PermissionError | — | PermissionError |
| `settings(value, revoke)` | [pascal/infra_state.py L58-L86](../../../pascal/infra_state.py#L58-L86) | store.db, c.execute, active, profiles, require, uuid4, agents.seal, db.scope | infra_profiles · tx | — |
| `decode(c, row)` | [pascal/infra_state.py L89-L93](../../../pascal/infra_state.py#L89-L93) | require, agents.unseal, envelope | — | — |
| `read(rid, c)` | [pascal/infra_state.py L96-L105](../../../pascal/infra_state.py#L96-L105) | store.check_scope, decode, store.db, read, c.execute, db.scope | infra_reports · tx | — |
| `public(item)` | [pascal/infra_state.py L108-L109](../../../pascal/infra_state.py#L108-L109) | — | — | — |
| `summary(item)` | [pascal/infra_state.py L112-L145](../../../pascal/infra_state.py#L112-L145) | ' · '.join, pick, k.replace | — | — |
| `history(c)` | [pascal/infra_state.py L148-L153](../../../pascal/infra_state.py#L148-L153) | c.execute, db.scope, summary, decode | infra_reports | — |
| `save(row)` | [pascal/infra_state.py L156-L186](../../../pascal/infra_state.py#L156-L186) | require, public, store.db, c.execute, store.check_scope, db.scope, store.prefs, permissions._canonical | infra_reports · tx | — |
| `plan(rid, c)` | [pascal/infra_state.py L189-L202](../../../pascal/infra_state.py#L189-L202) | require, read, time.time, store.profile, store.prefs | — | — |
| `consume(row, target)` | [pascal/infra_state.py L205-L221](../../../pascal/infra_state.py#L205-L221) | store.db, c.execute, active, require, plan, profiles | infra_reports · tx | — |
| `destination(c, v)` | [pascal/infra_state.py L224-L227](../../../pascal/infra_state.py#L224-L227) | read, knowledge._collection | — | — |
| `publish(v)` | [pascal/infra_state.py L230-L250](../../../pascal/infra_state.py#L230-L250) | store.db, c.execute, active, require, read, pick, lab.index_snapshot, destination | — · tx | — |


## pascal/infrastructure.py

Infrastructure Workspace tools registered with the shared PASCAL execution engine.

| Declaration | Source | Selected calls | SQL | Raises |
|---|---|---|---|---|
| `catalog()` | [pascal/infrastructure.py L47-L64](../../../pascal/infrastructure.py#L47-L64) | executable, importlib.util.find_spec | — | — |
| `home()` | [pascal/infrastructure.py L67-L93](../../../pascal/infrastructure.py#L67-L93) | store.db, state.profiles, state.history, infra_access.workers, permissions._policy, catalog, db.profiles, db.scope | runs · tx | — |
| `registration(v)` | [pascal/infrastructure.py L96-L132](../../../pascal/infrastructure.py#L96-L132) | match, require, parse, adapter.config, store.db, v['name'].lower, state.profiles, x.isprintable | — · tx | — |
| `bind(v, write)` | [pascal/infrastructure.py L135-L174](../../../pascal/infrastructure.py#L135-L174) | state.profile, require, Bound, b.data.update, adapter.bind, dev_process.commit, label.startswith, value.isprintable | — | — |
| `impact(b)` | [pascal/infrastructure.py L177-L185](../../../pascal/infrastructure.py#L177-L185) | — | — | — |
| `target(b)` | [pascal/infrastructure.py L188-L206](../../../pascal/infrastructure.py#L188-L206) | ' · '.join, json.dumps, db.scope | — | — |
| `binding(b)` | [pascal/infrastructure.py L209-L212](../../../pascal/infrastructure.py#L209-L212) | digest, db.scope | — | — |
| `prepare(op, v)` | [pascal/infrastructure.py L215-L238](../../../pascal/infrastructure.py#L215-L238) | bind, state.plan, require, b.data.update, b.caps.add, state.read, binding, state.profile | — | — |
| `scope(op, v)` | [pascal/infrastructure.py L241-L275](../../../pascal/infrastructure.py#L241-L275) | prepare, registration, state.profile, require, state.read, target, store.db, op.upper | — · tx | — |
| `policy(tool_id, v, caller)` | [pascal/infrastructure.py L278-L300](../../../pascal/infrastructure.py#L278-L300) | PermissionError, scope, Issue, getattr | — | PermissionError, Issue |
| `inverse(b, observed, result)` | [pascal/infrastructure.py L303-L327](../../../pascal/infrastructure.py#L303-L327) | args.update | — | — |
| `Unconfirmed class` | [pascal/infrastructure.py L330-L331](../../../pascal/infrastructure.py#L330-L331) | — | — | — |
| `perform(op, v)` | [pascal/infrastructure.py L334-L450](../../../pascal/infrastructure.py#L334-L450) | prepare, time.time, scope, require, permissions.check_access, lifecycle.progress, raw.pop, clean | — · tx | — |
| `invoke(op, v)` | [pascal/infrastructure.py L453-L479](../../../pascal/infrastructure.py#L453-L479) | state.read, clean, perform, home, state.settings, state.publish, state.public, registration | — | Issue |
| `register(op, title, fields, permission)` | [pascal/infrastructure.py L482-L492](../../../pascal/infrastructure.py#L482-L492) | tool, invoke | — | — |
| `register.handler(v)` | [pascal/infrastructure.py L491-L492](../../../pascal/infrastructure.py#L491-L492) | tool, invoke | — | — |


## pascal/durable.py

Durable v1 HTTP adapter. All workflow state and retries belong to the service.

| Declaration | Source | Selected calls | SQL | Raises |
|---|---|---|---|---|
| `definition(doc)` | [pascal/durable.py L25-L93](../../../pascal/durable.py#L25-L93) | studio.clean, ValueError, json.dumps, allowed.add, allowed.update, re.fullmatch | — | ValueError |
| `request(port, path, body)` | [pascal/durable.py L96-L123](../../../pascal/durable.py#L96-L123) | http.client.HTTPConnection, ValueError, con.request, con.getresponse, r.read, json.loads, con.close, re.fullmatch | — | ValueError, ConnectionError |
| `health(port)` | [pascal/durable.py L134-L144](../../../pascal/durable.py#L134-L144) | tool, request, field | — | — |
| `publish(port, flow, version, body)` | [pascal/durable.py L147-L172](../../../pascal/durable.py#L147-L172) | ValueError, request, PermissionError, UUID | — | ValueError, PermissionError |
| `receipt(c, port, nonce)` | [pascal/durable.py L175-L188](../../../pascal/durable.py#L175-L188) | store.check_scope, unseal, PermissionError, studio.key, c.execute, studio.scope | studio_receipts | PermissionError |
| `verify_run(run, data)` | [pascal/durable.py L191-L199](../../../pascal/durable.py#L191-L199) | PermissionError, UUID | — | PermissionError |
| `read(port, data)` | [pascal/durable.py L202-L210](../../../pascal/durable.py#L202-L210) | request, verify_run, ValueError | — | ValueError |
| `timeline(port, nonce)` | [pascal/durable.py L224-L227](../../../pascal/durable.py#L224-L227) | tool, read, store.db, receipt, field | — · tx | — |
| `control(action, port, nonce, flow, version, text)` | [pascal/durable.py L251-L327](../../../pascal/durable.py#L251-L327) | tool, request, verify_run, re.fullmatch, ValueError, definition, json.loads, studio.clean | studio_receipts · tx | ValueError, PermissionError |


## pascal/studio.py

Studio compiles to the existing supervised coordinator or Durable v1.

| Declaration | Source | Selected calls | SQL | Raises |
|---|---|---|---|---|
| `choices()` | [pascal/studio.py L54-L63](../../../pascal/studio.py#L54-L63) | engine.REGISTRY.keys, engine.REGISTRY.extensions.delegated | — | — |
| `key(parts)` | [pascal/studio.py L66-L67](../../../pascal/studio.py#L66-L67) | json.dumps, scope | — | — |
| `load(c, flow, version)` | [pascal/studio.py L70-L80](../../../pascal/studio.py#L70-L80) | store.check_scope, unseal, PermissionError, key, c.execute, scope | studio_versions | PermissionError |
| `save(doc, flow, previous)` | [pascal/studio.py L83-L107](../../../pascal/studio.py#L83-L107) | validate, store.db, c.execute, store.check_scope, load, ValueError, time.time, seal | studio_versions · tx | ValueError |
| `runner(c, aid, create)` | [pascal/studio.py L110-L137](../../../pascal/studio.py#L110-L137) | dev_state.digest, PermissionError, agents.template, time.time, c.execute, json.dumps, key, scope | agents, agent_versions | PermissionError |
| `attach(c, oid, plan)` | [pascal/studio.py L140-L157](../../../pascal/studio.py#L140-L157) | runner, c.execute, re.fullmatch, ValueError, time.time, scope | studio_receipts | ValueError |
| `authorize(c, claim, action)` | [pascal/studio.py L160-L173](../../../pascal/studio.py#L160-L173) | runner, unseal, PermissionError, c.execute, choices | agent_tasks | PermissionError |
| `clean(value, n)` | [pascal/studio.py L176-L186](../../../pascal/studio.py#L176-L186) | documents.SENSITIVE.search, ValueError | — | ValueError |
| `compile_graph(doc, text)` | [pascal/studio.py L189-L346](../../../pascal/studio.py#L189-L346) | clean, graph._validate_graph, ValueError, guard.partition, BUILTINS[k].keys, op.startswith, permissions.describe, permissions.check_access | — | ValueError, PermissionError |
| `validate(doc)` | [pascal/studio.py L349-L375](../../../pascal/studio.py#L349-L375) | compile_graph, graph.create, ValueError, durable.definition, json.dumps, clean | — | ValueError |
| `start(coordinator, flow, version, nonce, text, debug)` | [pascal/studio.py L378-L397](../../../pascal/studio.py#L378-L397) | compile_graph, graph.create, coordinator.control, ValueError, store.db, load, PermissionError, c.execute | studio_receipts · tx | ValueError, PermissionError |
| `resolve(c, claim, node)` | [pascal/studio.py L400-L419](../../../pascal/studio.py#L400-L419) | node['values'].copy, graph._deps, node['when'].partition, PermissionError, unseal, v.startswith, clean, c.execute | agent_tasks | PermissionError |
| `approval(message)` | [pascal/studio.py L430-L431](../../../pascal/studio.py#L430-L431) | tool, field | — | — |
| `result(op, value, rid)` | [pascal/studio.py L434-L440](../../../pascal/studio.py#L434-L440) | — | — | — |
| `perform(claim, node)` | [pascal/studio.py L443-L478](../../../pascal/studio.py#L443-L478) | result, op.startswith, TaskError, choices, lifecycle.checkpoint, time.sleep, lifecycle.progress, clean | — | TaskError |
| `cursor(path)` | [pascal/studio.py L481-L486](../../../pascal/studio.py#L481-L486) | dev_state.path, p.stat, p.is_file, ValueError | — | ValueError |
| `schedule(d)` | [pascal/studio.py L489-L537](../../../pascal/studio.py#L489-L537) | clean, validate, ValueError, store.db, load, uuid4, cursor, c.execute | studio_triggers · tx | ValueError |
| `tick(coordinator)` | [pascal/studio.py L540-L595](../../../pascal/studio.py#L540-L595) | store.db, coordinator.stop.is_set, time.time, c.execute, projects.use, start, logging.getLogger, extensions.read | studio_triggers, studio_receipts, objectives · tx | ValueError, PermissionError |
| `manage(coordinator, d)` | [pascal/studio.py L598-L704](../../../pascal/studio.py#L598-L704) | projects.operator, validate, save, start, schedule, store.db, store.check_scope, automation.script_steps | studio_triggers · tx | ValueError |
| `manage.rows(table, order)` | [pascal/studio.py L659-L663](../../../pascal/studio.py#L659-L663) | c.execute, scope | — | — |
| `generate(kind, endpoint, model, prompt)` | [pascal/studio.py L716-L780](../../../pascal/studio.py#L716-L780) | tool, providers.selected, clean, assistant.complete, PermissionError, store.db, json.dumps, providers.secret | agents · tx | PermissionError, ValueError |


## pascal/extensions.py

Scoped plugin services. Extension packages are data, never Python imports.

| Declaration | Source | Selected calls | SQL | Raises |
|---|---|---|---|---|
| `guard(condition, reason)` | [pascal/extensions.py L36-L38](../../../pascal/extensions.py#L36-L38) | PermissionError | — | PermissionError |
| `read(c)` | [pascal/extensions.py L41-L50](../../../pascal/extensions.py#L41-L50) | agents.unseal, json.dumps, store.db, read, c.execute, scope | extension_state · tx | — |
| `save(c, state)` | [pascal/extensions.py L53-L60](../../../pascal/extensions.py#L53-L60) | require, agents.seal, c.execute, json.dumps, sdk.canonical, scope | extension_state | — |
| `event(c, rec, action, detail)` | [pascal/extensions.py L63-L77](../../../pascal/extensions.py#L63-L77) | c.execute, time.time, scope | extension_events | — |
| `active(r)` | [pascal/extensions.py L80-L81](../../../pascal/extensions.py#L80-L81) | time.time | — | — |
| `check_dependencies(items, identifier, enabled)` | [pascal/extensions.py L84-L106](../../../pascal/extensions.py#L84-L106) | visit, require, seen.add, sdk.compatible, active | — | — |
| `check_dependencies.visit(k, ancestors)` | [pascal/extensions.py L87-L104](../../../pascal/extensions.py#L87-L104) | require, seen.add, sdk.compatible, visit, active | — | — |
| `live(state)` | [pascal/extensions.py L109-L121](../../../pascal/extensions.py#L109-L121) | guard, active, check_dependencies, sdk.digest, market.check | — | — |
| `active_tools(state)` | [pascal/extensions.py L124-L128](../../../pascal/extensions.py#L124-L128) | live, sdk.tool_permissions | — | — |
| `binding(r, t)` | [pascal/extensions.py L131-L152](../../../pascal/extensions.py#L131-L152) | engine.Tool, sdk.package_id, sdk.tool_permissions, engine.field | — | — |
| `specs()` | [pascal/extensions.py L155-L156](../../../pascal/extensions.py#L155-L156) | binding, active_tools, read | — | — |
| `resolve(name)` | [pascal/extensions.py L159-L162](../../../pascal/extensions.py#L159-L162) | next, name.startswith, specs | — | — |
| `delegated(flag)` | [pascal/extensions.py L165-L170](../../../pascal/extensions.py#L165-L170) | sdk.package_id, active_tools, read | — | — |
| `lookup(spec, state)` | [pascal/extensions.py L173-L177](../../../pascal/extensions.py#L173-L177) | active_tools, PermissionError, binding | — | PermissionError |
| `available_providers()` | [pascal/extensions.py L180-L191](../../../pascal/extensions.py#L180-L191) | live, read | — | — |
| `provider(kind)` | [pascal/extensions.py L194-L199](../../../pascal/extensions.py#L194-L199) | guard, available_providers | — | — |
| `catalog(state)` | [pascal/extensions.py L202-L224](../../../pascal/extensions.py#L202-L224) | live, sdk.package_id, active_tools | — | — |
| `trace(state, action, data)` | [pascal/extensions.py L227-L239](../../../pascal/extensions.py#L227-L239) | market.check, ' / '.join, ', '.join, market.source, market.label, sdk.digest | — | — |
| `authorize(spec, values, caller, project)` | [pascal/extensions.py L242-L319](../../../pascal/extensions.py#L242-L319) | read, lookup, guard, permissions.describe, replace, permissions.Action, sdk.loads, require | — | — |
| `authorize.action(target, caps, review)` | [pascal/extensions.py L246-L261](../../../pascal/extensions.py#L246-L261) | permissions.Action, guard | — | — |
| `assert_execution(tool)` | [pascal/extensions.py L322-L332](../../../pascal/extensions.py#L322-L332) | guard, store.db, c.execute | runs · tx | — |
| `handler(spec)` | [pascal/extensions.py L335-L374](../../../pascal/extensions.py#L335-L374) | assert_execution, lookup, read, lifecycle.checkpoint, sdk.transform, store.db, c.execute, event | — · tx | — |
| `handler.invoke(values)` | [pascal/extensions.py L336-L372](../../../pascal/extensions.py#L336-L372) | assert_execution, lookup, read, lifecycle.checkpoint, sdk.transform, store.db, c.execute, event | — · tx | — |
| `retire(c, r)` | [pascal/extensions.py L377-L387](../../../pascal/extensions.py#L377-L387) | agents.invalidate, c.execute, agents.event, scope | agents, studio_triggers | — |
| `provision(c, r)` | [pascal/extensions.py L390-L415](../../../pascal/extensions.py#L390-L415) | agents._save, c.execute, sdk.package_id, agents.template, agents.validate, scope, sdk.tool_permissions, next | extension_agents | — |
| `check_agent(c, aid)` | [pascal/extensions.py L418-L426](../../../pascal/extensions.py#L418-L426) | scope, c.execute, live, read | extension_agents | — |
| `record(m)` | [pascal/extensions.py L429-L442](../../../pascal/extensions.py#L429-L442) | sdk.digest, m['config'].copy, uuid4 | — | — |
| `configure(r, settings)` | [pascal/extensions.py L445-L450](../../../pascal/extensions.py#L445-L450) | sdk.settings, require, r['config'].update, settings.keys, r['manifest']['config'].keys | — | — |
| `migrate_config(old, new)` | [pascal/extensions.py L453-L462](../../../pascal/extensions.py#L453-L462) | require | — | — |
| `transition(c, state, action, d)` | [pascal/extensions.py L465-L630](../../../pascal/extensions.py#L465-L630) | event, sdk.fields, market.check, sdk.key, require, record, uuid4, check_dependencies | — | ValueError |
| `backup(r)` | [pascal/extensions.py L633-L636](../../../pascal/extensions.py#L633-L636) | — | — | — |
| `change(action, data, revision)` | [pascal/extensions.py L651-L662](../../../pascal/extensions.py#L651-L662) | engine.tool, assert_execution, store.db, c.execute, store.check_scope, read, require, transition | — · tx | — |
| `discover(location, credential)` | [pascal/extensions.py L676-L684](../../../pascal/extensions.py#L676-L684) | engine.tool, assert_execution, market.source, target.startswith, market.fetch, require, market.local, engine.field | — | — |
| `inventory()` | [pascal/extensions.py L693-L706](../../../pascal/extensions.py#L693-L706) | engine.tool, read, active | — | — |
| `inspect(d)` | [pascal/extensions.py L709-L751](../../../pascal/extensions.py#L709-L751) | projects.operator, read, require, market.unpack, market.check, sdk.test, store.db, r.update | extension_events · tx | — |


## pascal/market.py

Bounded JSON repository transport and verification. No executable archives.

| Declaration | Source | Selected calls | SQL | Raises |
|---|---|---|---|---|
| `check(m)` | [pascal/market.py L17-L26](../../../pascal/market.py#L17-L26) | sdk.validate, require, ValueError, documents.SENSITIVE.search, sdk.canonical | — | ValueError |
| `label(m, state)` | [pascal/market.py L29-L38](../../../pascal/market.py#L29-L38) | check, sdk.verify, sdk.digest | — | — |
| `details(m, state)` | [pascal/market.py L41-L50](../../../pascal/market.py#L41-L50) | sdk.digest, label, sdk.verify, sdk.compatible | — | — |
| `source(raw)` | [pascal/market.py L53-L82](../../../pascal/market.py#L53-L82) | require, raw.startswith, path.resolve, _protected_path, re.fullmatch, sdk.https, projects.resolve, Path | — | — |
| `local(path)` | [pascal/market.py L85-L110](../../../pascal/market.py#L85-L110) | Path, p.glob, require, p.is_dir, read, f.open, sdk.loads, f.stat | — | — |
| `local.read(f)` | [pascal/market.py L86-L95](../../../pascal/market.py#L86-L95) | require, f.open, sdk.loads, f.is_file, stream.read, f.is_symlink, f.suffix.lower, f.stat | — | — |
| `fetch(url, ref)` | [pascal/market.py L113-L130](../../../pascal/market.py#L113-L130) | urlsplit, require, sdk.https, sdk.key, providers.fetch, projects.token_for, sdk.canonical | — | — |
| `unpack(data, state)` | [pascal/market.py L133-L147](../../../pascal/market.py#L133-L147) | require, sdk.fields, sdk.array, details | — | — |


## pascal_sdk/__init__.py

PASCAL SDK 1. Build data-only extension packages with Python.

| Declaration | Source | Selected calls | SQL | Raises |
|---|---|---|---|---|
| `require(ok, message)` | [pascal_sdk/__init__.py L107-L109](../../../pascal_sdk/__init__.py#L107-L109) | ValueError | — | ValueError |
| `canonical(value)` | [pascal_sdk/__init__.py L112-L119](../../../pascal_sdk/__init__.py#L112-L119) | json.dumps | — | — |
| `digest(value)` | [pascal_sdk/__init__.py L122-L123](../../../pascal_sdk/__init__.py#L122-L123) | hashlib.sha256, canonical | — | — |
| `loads(data, limit)` | [pascal_sdk/__init__.py L126-L146](../../../pascal_sdk/__init__.py#L126-L146) | require, json.loads, ValueError, canonical | — | ValueError |
| `loads.unique(items)` | [pascal_sdk/__init__.py L127-L130](../../../pascal_sdk/__init__.py#L127-L130) | require | — | — |
| `fields(obj, required, optional)` | [pascal_sdk/__init__.py L149-L156](../../../pascal_sdk/__init__.py#L149-L156) | require, obj.keys | — | — |
| `plain(s, limit)` | [pascal_sdk/__init__.py L159-L164](../../../pascal_sdk/__init__.py#L159-L164) | require, SECRET.search | — | — |
| `key(s, pattern)` | [pascal_sdk/__init__.py L167-L169](../../../pascal_sdk/__init__.py#L167-L169) | require, re.fullmatch, plain | — | — |
| `version(s)` | [pascal_sdk/__init__.py L172-L177](../../../pascal_sdk/__init__.py#L172-L177) | require, re.fullmatch, map, plain | — | — |
| `compatible(v, requirement)` | [pascal_sdk/__init__.py L180-L185](../../../pascal_sdk/__init__.py#L180-L185) | version | — | — |
| `https(value)` | [pascal_sdk/__init__.py L188-L196](../../../pascal_sdk/__init__.py#L188-L196) | urlsplit, require, plain, re.fullmatch | — | — |
| `array(value, limit)` | [pascal_sdk/__init__.py L199-L201](../../../pascal_sdk/__init__.py#L199-L201) | require | — | — |
| `settings(data)` | [pascal_sdk/__init__.py L204-L215](../../../pascal_sdk/__init__.py#L204-L215) | require, key, plain, re.search | — | — |
| `package_id(m, name)` | [pascal_sdk/__init__.py L218-L219](../../../pascal_sdk/__init__.py#L218-L219) | version | — | — |
| `tool_permissions(t)` | [pascal_sdk/__init__.py L222-L230](../../../pascal_sdk/__init__.py#L222-L230) | p.add | — | — |
| `required(m)` | [pascal_sdk/__init__.py L233-L249](../../../pascal_sdk/__init__.py#L233-L249) | out.update, out.add, tool_permissions | — | — |
| `verify(m)` | [pascal_sdk/__init__.py L252-L268](../../../pascal_sdk/__init__.py#L252-L268) | fields, require, base64.b64decode, canonical, ValueError, Ed25519PublicKey.from_public_bytes, hashlib.sha256 | — | ValueError |
| `sign(m, private)` | [pascal_sdk/__init__.py L271-L281](../../../pascal_sdk/__init__.py#L271-L281) | copy.deepcopy, obj.pop, validate, encode, private.sign, base64.b64encode, canonical, private.public_key | — | — |
| `validate(m)` | [pascal_sdk/__init__.py L284-L450](../../../pascal_sdk/__init__.py#L284-L450) | fields, require, key, version, array, settings, verify, plain | — | ValueError |
| `node_contract()` | [pascal_sdk/__init__.py L453-L462](../../../pascal_sdk/__init__.py#L453-L462) | — | — | — |
| `transform(t, text, config, trace)` | [pascal_sdk/__init__.py L465-L519](../../../pascal_sdk/__init__.py#L465-L519) | require, text.upper, text.lower, text.title, re.sub, text.splitlines, '\n'.join, hashlib.sha256 | — | ValueError |
| `Plugin class` | [pascal_sdk/__init__.py L522-L602](../../../pascal_sdk/__init__.py#L522-L602) | self.manifest.update, self.tool, self.manifest['permissions'].extend, copy.deepcopy, validate, self.build, test, node_contract | — | — |
| `Plugin.__init__(self, identifier, name, category, publisher, metadata)` | [pascal_sdk/__init__.py L525-L548](../../../pascal_sdk/__init__.py#L525-L548) | self.manifest.update | — | — |
| `Plugin.tool(self, identifier, name, handler, options)` | [pascal_sdk/__init__.py L550-L554](../../../pascal_sdk/__init__.py#L550-L554) | — | — | — |
| `Plugin.node(self, identifier, name, steps)` | [pascal_sdk/__init__.py L556-L557](../../../pascal_sdk/__init__.py#L556-L557) | self.tool, node_contract | — | — |
| `Plugin.on(self, event, message)` | [pascal_sdk/__init__.py L559-L561](../../../pascal_sdk/__init__.py#L559-L561) | — | — | — |
| `Plugin.provider(self, endpoint, models, chat, auth)` | [pascal_sdk/__init__.py L563-L573](../../../pascal_sdk/__init__.py#L563-L573) | — | — | — |
| `Plugin.agent(self, name, instructions, tools, options)` | [pascal_sdk/__init__.py L575-L579](../../../pascal_sdk/__init__.py#L575-L579) | — | — | — |
| `Plugin.panel(self, name, text, tool, workspace)` | [pascal_sdk/__init__.py L581-L585](../../../pascal_sdk/__init__.py#L581-L585) | — | — | — |
| `Plugin.trigger(self, name, seconds)` | [pascal_sdk/__init__.py L587-L589](../../../pascal_sdk/__init__.py#L587-L589) | — | — | — |
| `Plugin.request(self, perms)` | [pascal_sdk/__init__.py L591-L593](../../../pascal_sdk/__init__.py#L591-L593) | self.manifest['permissions'].extend | — | — |
| `Plugin.build(self)` | [pascal_sdk/__init__.py L595-L598](../../../pascal_sdk/__init__.py#L595-L598) | copy.deepcopy, validate, required | — | — |
| `Plugin.run(self, tool, text, config)` | [pascal_sdk/__init__.py L600-L602](../../../pascal_sdk/__init__.py#L600-L602) | self.build, test | — | — |
| `test(m, tool, text, config, trace)` | [pascal_sdk/__init__.py L605-L614](../../../pascal_sdk/__init__.py#L605-L614) | validate, next, require, settings, transform, supplied.keys, m['config'].keys | — | — |
| `registry(packages)` | [pascal_sdk/__init__.py L617-L618](../../../pascal_sdk/__init__.py#L617-L618) | validate | — | — |


## pascal_sdk/__main__.py

Offline SDK commands. Private key material never enters the package.

| Declaration | Source | Selected calls | SQL | Raises |
|---|---|---|---|---|
| `write(path, obj)` | [pascal_sdk/__main__.py L13-L15](../../../pascal_sdk/__main__.py#L13-L15) | json.dump, Path | — | — |
| `main()` | [pascal_sdk/__main__.py L18-L104](../../../pascal_sdk/__main__.py#L18-L104) | argparse.ArgumentParser, p.add_argument, p.parse_args, validate, Path, folder.mkdir, sample.update, write | — | SystemExit, ValueError |


## pascal_sdk/author_example.py

Run as python -m pascal_sdk.author_example from an installed SDK.

| Declaration | Source | Selected calls | SQL | Raises |
|---|---|---|---|---|
| `example()` | [pascal_sdk/author_example.py L8-L25](../../../pascal_sdk/author_example.py#L8-L25) | Plugin | — | — |


## pascal_sdk/starters.py

Working examples used in the SDK and the offline repository.

| Declaration | Source | Selected calls | SQL | Raises |
|---|---|---|---|---|
| `starters()` | [pascal_sdk/starters.py L6-L162](../../../pascal_sdk/starters.py#L6-L162) | Plugin, create | — | — |
| `starters.create(identifier, name, category, description, extras)` | [pascal_sdk/starters.py L7-L17](../../../pascal_sdk/starters.py#L7-L17) | Plugin | — | — |


## pascal/machines.py

Operator enrollment, machine profiles and the scope gates shared by dispatch and transport.

| Declaration | Source | Selected calls | SQL | Raises |
|---|---|---|---|---|
| `audit(c, kind, mid, run, project)` | [pascal/machines.py L23-L27](../../../pascal/machines.py#L23-L27) | c.execute, owner, time.time | rm_audit | — |
| `safe(value)` | [pascal/machines.py L30-L35](../../../pascal/machines.py#L30-L35) | documents.clean, guard, re.fullmatch | — | — |
| `machine(c, mid)` | [pascal/machines.py L38-L44](../../../pascal/machines.py#L38-L44) | guard, c.execute, ident, owner | rm_machines | — |
| `config(c)` | [pascal/machines.py L47-L50](../../../pascal/machines.py#L47-L50) | guard, c.execute, owner | rm_controller | — |
| `status(m, now)` | [pascal/machines.py L53-L63](../../../pascal/machines.py#L53-L63) | time.time | — | — |
| `expire(c)` | [pascal/machines.py L66-L70](../../../pascal/machines.py#L66-L70) | c.execute, time.time | rm_invites | — |
| `enroll(c, d)` | [pascal/machines.py L73-L107](../../../pascal/machines.py#L73-L107) | expire, guard, trust.validate, trust.public, safe, c.execute, audit, machine | rm_invites, rm_machines | — |
| `ticket(c, tid)` | [pascal/machines.py L110-L119](../../../pascal/machines.py#L110-L119) | expire, guard, c.execute, ident, owner, machine | rm_invites | — |
| `retire(c, m, why)` | [pascal/machines.py L122-L131](../../../pascal/machines.py#L122-L131) | c.execute, time.time | rm_revoked, rm_grants, rm_dispatch | — |
| `approve(c, d)` | [pascal/machines.py L134-L179](../../../pascal/machines.py#L134-L179) | guard, config, trust.issue, c.execute, audit, machine, retire, trust.secret | rm_invites, rm_machines | — |
| `group(c, gid)` | [pascal/machines.py L182-L189](../../../pascal/machines.py#L182-L189) | guard, json.loads, c.execute, owner, ident | rm_groups | — |
| `permits(c, m, pid, principal, operation)` | [pascal/machines.py L192-L199](../../../pascal/machines.py#L192-L199) | group, c.execute | rm_grants | — |
| `supports(c, m, pid, principal, op)` | [pascal/machines.py L202-L215](../../../pascal/machines.py#L202-L215) | json.loads, permits, status | — | — |
| `select(c, aid, op, preferences)` | [pascal/machines.py L218-L242](../../../pascal/machines.py#L218-L242) | guard, c.execute, json.loads, owner, supports | rm_machines | — |
| `operations(c, pid, mid)` | [pascal/machines.py L245-L254](../../../pascal/machines.py#L245-L254) | c.execute, owner | rm_dispatch, runs | — |
| `info(c, m, pid)` | [pascal/machines.py L257-L278](../../../pascal/machines.py#L257-L278) | status, json.loads, m.pop, c.execute, supports, json.dumps | rm_grants | — |
| `manage(action, d)` | [pascal/machines.py L281-L497](../../../pascal/machines.py#L281-L497) | projects.operator, guard, store.db, c.execute, store.check_scope, expire, machine, audit | rm_dispatch, rm_audit, rm_machines, rm_grants, rm_controller, rm_groups, rm_invites · tx | — |
| `requests(c)` | [pascal/machines.py L500-L508](../../../pascal/machines.py#L500-L508) | c.execute, owner | rm_invites | — |
| `invoke(args)` | [pascal/machines.py L511-L571](../../../pascal/machines.py#L511-L571) | projects.operator, ValueError, Controller, json.dumps, manage, server.close, json.loads, server.start | — | ValueError |


## pascal/remote.py

Reviewed remote actions and delivery evidence attached to existing lifecycle runs.

| Declaration | Source | Selected calls | SQL | Raises |
|---|---|---|---|---|
| `Unknown class` | [pascal/remote.py L27-L28](../../../pascal/remote.py#L27-L28) | — | — | — |
| `sample(seconds)` | [pascal/remote.py L38-L48](../../../pascal/remote.py#L38-L48) | tool, guard, lifecycle.progress, round, field, seconds.isdecimal, lifecycle.checkpoint, psutil.cpu_percent | — | — |
| `arguments(op, resource, pid)` | [pascal/remote.py L51-L83](../../../pascal/remote.py#L51-L83) | guard, documents.clean, PurePosixPath, re.fullmatch, path.is_absolute, v.endswith, documents.PRIVATE.search | — | — |
| `normalize(values)` | [pascal/remote.py L86-L101](../../../pascal/remote.py#L86-L101) | arguments, guard | — | — |
| `target(c, m, principal, op, pid)` | [pascal/remote.py L104-L109](../../../pascal/remote.py#L104-L109) | guard, machines.supports | — | — |
| `policy(values)` | [pascal/remote.py L112-L124](../../../pascal/remote.py#L112-L124) | normalize, store.db, target, claim.check, machines.machine | — · tx | — |
| `dispatch(values)` | [pascal/remote.py L141-L208](../../../pascal/remote.py#L141-L208) | tool, normalize, time.time, lifecycle.remaining, store.db, c.execute, lifecycle._get, permissions._load | rm_dispatch · tx | — |
| `record(c, d, phase)` | [pascal/remote.py L211-L219](../../../pascal/remote.py#L211-L219) | c.execute, audit, lifecycle._event, time.time | rm_dispatch | — |
| `wait(rid)` | [pascal/remote.py L222-L275](../../../pascal/remote.py#L222-L275) | time.sleep, store.db, lifecycle._get, lifecycle.Cancelled, ValueError, Unknown, time.time, c.execute | rm_dispatch, rm_machines · tx | lifecycle.Cancelled, ValueError, Unknown |
| `authorized(c, m, d)` | [pascal/remote.py L278-L309](../../../pascal/remote.py#L278-L309) | agents.unseal, permissions._load, guard, permissions._key, projects.root, store.scope.set, agents.require, store.scope.reset | agent_tasks | — |
| `evidence(op, result)` | [pascal/remote.py L312-L331](../../../pascal/remote.py#L312-L331) | guard, re.fullmatch, machines.safe | — | — |
| `report(c, m, update)` | [pascal/remote.py L334-L391](../../../pascal/remote.py#L334-L391) | ident, guard, lifecycle._get, c.execute, record, evidence, settle, lifecycle._event | rm_dispatch, runs | — |
| `settle(c, rid, phase)` | [pascal/remote.py L394-L406](../../../pascal/remote.py#L394-L406) | lifecycle.move, audit, c.execute | rm_dispatch | — |
| `recover(c)` | [pascal/remote.py L409-L421](../../../pascal/remote.py#L409-L421) | c.execute, settle, record, owner | rm_dispatch, runs | — |
| `deliver(c, m, update, key)` | [pascal/remote.py L424-L455](../../../pascal/remote.py#L424-L455) | report, record, c.execute, authorized, lifecycle._get, guard, time.time, trust.sign | rm_dispatch | — |


## pascal/remote_schema.py

Machine and transport state. SQLite still owns the shared run timeline.

| Declaration | Source | Selected calls | SQL | Raises |
|---|---|---|---|---|
| `migrate(c)` | [pascal/remote_schema.py L4-L29](../../../pascal/remote_schema.py#L4-L29) | c.execute | rm_controller, rm_groups, rm_machines, rm_invites, rm_grants, rm_revoked, rm_audit, rm_dispatch, rm_worker, rm_receipts | — |


## pascal/transport.py

Bounded, worker-initiated TLS exchanges. No desktop RPC or shell listener.

| Declaration | Source | Selected calls | SQL | Raises |
|---|---|---|---|---|
| `receive(sock)` | [pascal/transport.py L19-L35](../../../pascal/transport.py#L19-L35) | guard, json.loads, time.monotonic, bytearray, bytes, struct.unpack, sock.recv, buf.extend | — | — |
| `receive.exact(size)` | [pascal/transport.py L22-L29](../../../pascal/transport.py#L22-L29) | bytearray, bytes, guard, sock.recv, buf.extend, time.monotonic | — | — |
| `send(sock, value)` | [pascal/transport.py L38-L41](../../../pascal/transport.py#L38-L41) | permissions._canonical, guard, sock.sendall, struct.pack | — | — |
| `request(cfg, payload, ctx)` | [pascal/transport.py L44-L58](../../../pascal/transport.py#L44-L58) | trust.host, guard, trust.client, socket.create_connection, context.wrap_socket, x509.load_der_x509_certificate, send, receive | — | — |
| `capabilities(data)` | [pascal/transport.py L61-L110](../../../pascal/transport.py#L61-L110) | guard, machines.safe, ident | — | — |
| `poll(c, peer, address, d, key)` | [pascal/transport.py L132-L165](../../../pascal/transport.py#L132-L165) | ident, machines.machine, guard, c.execute, capabilities, machines.status, json.loads, m.update | rm_revoked, rm_machines | — |
| `Channel class` | [pascal/transport.py L168-L203](../../../pascal/transport.py#L168-L203) | self.request.settimeout, server.context.wrap_socket, server.denied, sock.getpeercert, receive, send, store.db, c.execute | — · tx | PermissionError |
| `Channel.handle(self)` | [pascal/transport.py L169-L203](../../../pascal/transport.py#L169-L203) | self.request.settimeout, server.context.wrap_socket, server.denied, sock.getpeercert, receive, send, store.db, c.execute | — · tx | PermissionError |
| `Listener class` | [pascal/transport.py L206-L232](../../../pascal/transport.py#L206-L232) | threading.BoundedSemaphore, self.denied, time.monotonic, self.slots.acquire, self.shutdown_request, self.slots.release, store.db, machines.audit | — · tx | — |
| `Listener.__init__(self, address)` | [pascal/transport.py L209-L212](../../../pascal/transport.py#L209-L212) | threading.BoundedSemaphore | — | — |
| `Listener.denied(self)` | [pascal/transport.py L214-L218](../../../pascal/transport.py#L214-L218) | time.monotonic, store.db, machines.audit | — · tx | — |
| `Listener.process_request(self, request, client_address)` | [pascal/transport.py L220-L223](../../../pascal/transport.py#L220-L223) | self.slots.acquire, self.shutdown_request | — | — |
| `Listener.process_request_thread(self, args)` | [pascal/transport.py L225-L229](../../../pascal/transport.py#L225-L229) | self.slots.release | — | — |
| `Listener.handle_error(self, args)` | [pascal/transport.py L231-L232](../../../pascal/transport.py#L231-L232) | self.denied | — | — |
| `Controller class` | [pascal/transport.py L235-L280](../../../pascal/transport.py#L235-L280) | threading.RLock, guard, permissions.check_access, trust.host, Listener, self.describe, threading.Thread, self.thread.start | — · tx | — |
| `Controller.__init__(self)` | [pascal/transport.py L236-L238](../../../pascal/transport.py#L236-L238) | threading.RLock | — | — |
| `Controller.start(self, host, port, bind)` | [pascal/transport.py L240-L264](../../../pascal/transport.py#L240-L264) | guard, permissions.check_access, trust.host, Listener, self.describe, threading.Thread, self.thread.start, store.db | — · tx | — |
| `Controller.describe(self)` | [pascal/transport.py L266-L271](../../../pascal/transport.py#L266-L271) | — | — | — |
| `Controller.close(self)` | [pascal/transport.py L273-L280](../../../pascal/transport.py#L273-L280) | self.server.shutdown, self.server.server_close, store.db, machines.audit | — · tx | — |


## pascal/trust.py

Local ECDSA identities. Only public certificates cross the network.

| Declaration | Source | Selected calls | SQL | Raises |
|---|---|---|---|---|
| `guard(condition, msg)` | [pascal/trust.py L25-L27](../../../pascal/trust.py#L25-L27) | PermissionError | — | PermissionError |
| `ident(value)` | [pascal/trust.py L30-L32](../../../pascal/trust.py#L30-L32) | guard, re.fullmatch | — | — |
| `host(value)` | [pascal/trust.py L35-L42](../../../pascal/trust.py#L35-L42) | guard, re.fullmatch | — | — |
| `sha(data)` | [pascal/trust.py L45-L46](../../../pascal/trust.py#L45-L46) | hashlib.sha256 | — | — |
| `public(key)` | [pascal/trust.py L49-L52](../../../pascal/trust.py#L49-L52) | sha, key.public_bytes | — | — |
| `fingerprint(cert)` | [pascal/trust.py L55-L56](../../../pascal/trust.py#L55-L56) | cert.fingerprint, hashes.SHA256 | — | — |
| `load(pem)` | [pascal/trust.py L59-L60](../../../pascal/trust.py#L59-L60) | x509.load_pem_x509_certificate, pem.encode | — | — |
| `_protect(data, encrypt)` | [pascal/trust.py L63-L84](../../../pascal/trust.py#L63-L84) | ctypes.create_string_buffer, Blob, ctypes.addressof, fn, PermissionError, ctypes.string_at, ctypes.windll.kernel32.LocalFree, ctypes.byref | — | PermissionError |
| `_protect.Blob class` | [pascal/trust.py L68-L69](../../../pascal/trust.py#L68-L69) | — | — | — |
| `folder()` | [pascal/trust.py L87-L96](../../../pascal/trust.py#L87-L96) | root.mkdir, guard, store.data_dir, _link, root.stat | — | — |
| `_write(path, data)` | [pascal/trust.py L99-L105](../../../pascal/trust.py#L99-L105) | os.fdopen, f.write, f.flush, os.fsync, os.open, f.fileno | — | — |
| `newkey()` | [pascal/trust.py L108-L119](../../../pascal/trust.py#L108-L119) | ec.generate_private_key, _write, uuid4, ec.SECP256R1, _protect, key.private_bytes, secrets.token_urlsafe, folder | — | — |
| `paths(kid)` | [pascal/trust.py L122-L131](../../../pascal/trust.py#L122-L131) | key.with_suffix, guard, folder, _protect, ident, lock.read_bytes, p.is_symlink, p.stat | — | — |
| `secret(kid)` | [pascal/trust.py L134-L136](../../../pascal/trust.py#L134-L136) | paths, ser.load_pem_private_key, key.read_bytes | — | — |
| `chain(ctx, kid, leaf)` | [pascal/trust.py L139-L145](../../../pascal/trust.py#L139-L145) | paths, key.with_suffix, guard, ctx.load_cert_chain, path.exists, _write, leaf.encode, path.read_bytes | — | — |
| `name(subject)` | [pascal/trust.py L148-L149](../../../pascal/trust.py#L148-L149) | x509.Name, x509.NameAttribute | — | — |
| `csr(key, install)` | [pascal/trust.py L152-L159](../../../pascal/trust.py#L152-L159) | hashes.SHA256, name, x509.CertificateSigningRequestBuilder, ident | — | — |
| `validate(csr_text, install)` | [pascal/trust.py L162-L172](../../../pascal/trust.py#L162-L172) | guard, x509.load_pem_x509_csr, r.public_key, csr_text.encode, name, ident | — | — |
| `issue(ca_key, issuer, subject, key, kind, days)` | [pascal/trust.py L175-L217](../../../pascal/trust.py#L175-L217) | datetime.now, b.sign, x509.KeyUsage, b.add_extension, hashes.SHA256, x509.ExtendedKeyUsage, x509.AuthorityKeyIdentifier.from_issuer_public_key, x509.IPAddress | — | — |
| `pem(cert)` | [pascal/trust.py L220-L221](../../../pascal/trust.py#L220-L221) | cert.public_bytes | — | — |
| `controller(c, hostname, port)` | [pascal/trust.py L224-L262](../../../pascal/trust.py#L224-L262) | permissions.local_identity, newkey, issue, c.execute, load, guard, secret, host | rm_controller | — |
| `server(cfg)` | [pascal/trust.py L265-L271](../../../pascal/trust.py#L265-L271) | ssl.SSLContext, ctx.load_verify_locations, chain | — | — |
| `client(cfg)` | [pascal/trust.py L274-L280](../../../pascal/trust.py#L274-L280) | ssl.SSLContext, ctx.load_verify_locations, chain | — | — |
| `sign(key, message)` | [pascal/trust.py L283-L286](../../../pascal/trust.py#L283-L286) | base64.b64encode, key.sign, permissions._canonical, ec.ECDSA, hashes.SHA256 | — | — |
| `verify(cert, message, signature)` | [pascal/trust.py L289-L294](../../../pascal/trust.py#L289-L294) | base64.b64decode, permissions._canonical, ec.ECDSA, cert.public_key, hashes.SHA256 | — | — |


## pascal/worker.py

Headless outbound worker. All tasks execute through engine.execute_prepared.

| Declaration | Source | Selected calls | SQL | Raises |
|---|---|---|---|---|
| `read(c, name, default)` | [pascal/worker.py L36-L38](../../../pascal/worker.py#L36-L38) | json.loads, c.execute | rm_worker | — |
| `save(c, name, data)` | [pascal/worker.py L41-L42](../../../pascal/worker.py#L41-L42) | c.execute, json.dumps | rm_worker | — |
| `enrollment(invitation, label)` | [pascal/worker.py L45-L79](../../../pascal/worker.py#L45-L79) | guard, trust.newkey, transport.request, store.db, c.execute, read, save, time.time | — · tx | — |
| `finish()` | [pascal/worker.py L82-L106](../../../pascal/worker.py#L82-L106) | guard, transport.request, trust.load, cert.verify_directly_issued_by, data.update, trust.client, store.db, read | — · tx | — |
| `mapping(pid, directory)` | [pascal/worker.py L109-L126](../../../pascal/worker.py#L109-L126) | ident, guard, store.db, projects.register, c.execute, read, save, projects.root | — · tx | — |
| `unmap(pid)` | [pascal/worker.py L129-L138](../../../pascal/worker.py#L129-L138) | projects.change_status, store.db, c.execute, read, links.pop, save, ident | — · tx | — |
| `grant(pid, principal, ops)` | [pascal/worker.py L141-L154](../../../pascal/worker.py#L141-L154) | guard, store.db, c.execute, rows.extend, save, ident, read | — · tx | — |
| `rights(c)` | [pascal/worker.py L157-L178](../../../pascal/worker.py#L157-L178) | read, projects.root | — | — |
| `check(c, e)` | [pascal/worker.py L181-L200](../../../pascal/worker.py#L181-L200) | read, guard, rights, projects.root, trust.fingerprint, time.time, trust.load | — | — |
| `validate(c, e, certificate, signature)` | [pascal/worker.py L203-L253](../../../pascal/worker.py#L203-L253) | trust.verify, guard, check, ident, remote.arguments, time.time, c.execute | rm_receipts | — |
| `policy(caller, tool, values)` | [pascal/worker.py L256-L283](../../../pascal/worker.py#L256-L283) | guard, store.db, check, projects.resolve, permissions.Caller.local, time.time, c.execute, path.is_file | rm_receipts · tx | — |
| `state(c, rid, phase, value, local_run)` | [pascal/worker.py L286-L296](../../../pascal/worker.py#L286-L296) | c.execute, time.time, agents.seal | rm_receipts | — |
| `recover()` | [pascal/worker.py L299-L311](../../../pascal/worker.py#L299-L311) | store.db, c.execute, state, lifecycle._get, guard | rm_receipts · tx | — |
| `health(c, installed, update)` | [pascal/worker.py L314-L330](../../../pascal/worker.py#L314-L330) | psutil.virtual_memory, platform.system, platform.machine, psutil.cpu_percent, rights, psutil.cpu_count, platform.release, psutil.disk_usage | — | — |
| `receipt(c, mid)` | [pascal/worker.py L333-L346](../../../pascal/worker.py#L333-L346) | agents.unseal, lifecycle._get, c.execute | rm_receipts | — |
| `Worker class` | [pascal/worker.py L349-L511](../../../pascal/worker.py#L349-L511) | trust.client, ident, permissions.worker_claim.set, transport.request, time.monotonic, recover, store.db, read | rm_receipts · tx | PermissionError |
| `Worker.__init__(self)` | [pascal/worker.py L350-L361](../../../pascal/worker.py#L350-L361) | trust.client, store.db, read, guard | — · tx | — |
| `Worker.accept(self, reply)` | [pascal/worker.py L363-L386](../../../pascal/worker.py#L363-L386) | ident, store.db, c.execute, PermissionError, validate, time.time | rm_receipts · tx | PermissionError |
| `Worker.launch(self, e)` | [pascal/worker.py L388-L422](../../../pascal/worker.py#L388-L422) | permissions.worker_claim.set, permissions.worker_claim.reset, store.db, check, projects.use, engine.ExecutionRequest, engine.prepare, state | — · tx | — |
| `Worker.cancel(self)` | [pascal/worker.py L424-L434](../../../pascal/worker.py#L424-L434) | store.db, c.execute, state, lifecycle._cancel | rm_receipts · tx | — |
| `Worker.tick(self)` | [pascal/worker.py L436-L484](../../../pascal/worker.py#L436-L484) | transport.request, time.monotonic, store.db, c.execute, guard, save, receipt, health | rm_receipts · tx | — |
| `Worker.run(self, stop, reconnect)` | [pascal/worker.py L486-L511](../../../pascal/worker.py#L486-L511) | recover, self.cancel, stop.is_set, stop.wait, self.thread.join, self.tick, time.monotonic | — | — |
| `lock()` | [pascal/worker.py L514-L529](../../../pascal/worker.py#L514-L529) | handle.seek, msvcrt.locking, fcntl.flock, handle.close, PermissionError, trust.folder, handle.fileno | — | PermissionError |
| `command(args)` | [pascal/worker.py L532-L575](../../../pascal/worker.py#L532-L575) | grant, mapping, store.db, lock, threading.Event, sys.stdin.isatty, getpass.getpass, sys.stdin.read | rm_worker · tx | — |
| `main(argv)` | [pascal/worker.py L578-L623](../../../pascal/worker.py#L578-L623) | argparse.ArgumentParser, parser.add_argument, parser.add_subparsers, sub.add_parser, link.add_argument, access.add_argument, parser.parse_args, guard | rm_controller · tx | — |


## pascal/operations.py

Operations projections. No exception bodies, user inputs, provider payloads or paths.

| Declaration | Source | Selected calls | SQL | Raises |
|---|---|---|---|---|
| `policy(tool, values, caller, project)` | [pascal/operations.py L77-L111](../../../pascal/operations.py#L77-L111) | tool.startswith, PermissionError, ai_lab.target, ValueError, re.fullmatch, providers.enabled | — | PermissionError, ValueError |
| `config(c)` | [pascal/operations.py L114-L121](../../../pascal/operations.py#L114-L121) | c.execute, json.loads, DEFAULT.copy, scope | op_config | — |
| `save(c, revision, settings)` | [pascal/operations.py L124-L132](../../../pascal/operations.py#L124-L132) | c.execute, time.time, json.dumps, scope | op_config | — |
| `evidence(fields)` | [pascal/operations.py L135-L146](../../../pascal/operations.py#L135-L146) | store.db, c.execute, store.check_scope, prune, time.time, json.dumps, scope, config | op_links · tx | — |
| `prune(c, table, n)` | [pascal/operations.py L149-L155](../../../pascal/operations.py#L149-L155) | c.execute, scope | — | — |
| `healthcheck(c)` | [pascal/operations.py L158-L166](../../../pascal/operations.py#L158-L166) | time.perf_counter, round, c.execute | — | — |
| `sample(c, cfg, force)` | [pascal/operations.py L169-L201](../../../pascal/operations.py#L169-L201) | time.time, psutil.Process, proc.cpu_times, time.perf_counter, c.execute, prune, json.loads, round | op_samples, runs | — |
| `tick()` | [pascal/operations.py L204-L229](../../../pascal/operations.py#L204-L229) | time.time, store.db, config, sample, permissions.check_access, snapshots.make, store.profile, snapshots.inventory | — · tx | — |
| `environment()` | [pascal/operations.py L232-L321](../../../pascal/operations.py#L232-L321) | add, shutil.which, os.access, find_spec, store.data_dir, i.lower, psutil.net_if_stats | — | — |
| `environment.add(name, state, current, expected, repair, required)` | [pascal/operations.py L235-L245](../../../pascal/operations.py#L235-L245) | — | — | — |
| `logs(c, n)` | [pascal/operations.py L324-L375](../../../pascal/operations.py#L324-L375) | c.execute, time.time, r.update, round, json.loads, dict.__contains__, re.fullmatch, scope | studio_receipts, extension_events, runs, approvals, agent_runs, agent_tasks, rm_dispatch, op_links, dev_reports | — |
| `diagnoses(rows, health)` | [pascal/operations.py L378-L420](../../../pascal/operations.py#L378-L420) | time.time | — | — |
| `incidents(c, diagnostics, cfg)` | [pascal/operations.py L423-L471](../../../pascal/operations.py#L423-L471) | reversed, prune, json.loads, by.setdefault, save_incident, c.execute, scope, time.time | op_incidents | — |
| `save_incident(c, i)` | [pascal/operations.py L474-L478](../../../pascal/operations.py#L474-L478) | c.execute, json.dumps, scope | op_incidents | — |
| `platform(c, rows, metric)` | [pascal/operations.py L481-L713](../../../pascal/operations.py#L481-L713) | healthcheck, add, providers.accounts, c.execute, sum, recent, next, json.loads | activity, agents, agent_tasks, objectives, rm_machines, rm_grants | — |
| `platform.add(component, state, current, action, required, depends)` | [pascal/operations.py L485-L503](../../../pascal/operations.py#L485-L503) | component.lower | — | — |
| `platform.recent(name, matches, detail, action, dependency)` | [pascal/operations.py L573-L597](../../../pascal/operations.py#L573-L597) | next, add, detail.update, sum, time.time | — | — |
| `performance(rows, samples)` | [pascal/operations.py L716-L737](../../../pascal/operations.py#L716-L737) | sum, round, time.time | — | — |
| `policy_check(c, cfg, history, rows)` | [pascal/operations.py L740-L773](../../../pascal/operations.py#L740-L773) | permissions._check_policy, sample, verify, i.update, save_incident, config, permissions._policy | — | — |
| `snapshot()` | [pascal/operations.py L776-L816](../../../pascal/operations.py#L776-L816) | environment, diagnoses, store.db, store.check_scope, config, sample, logs, platform | op_samples · tx | — |
| `inspect()` | [pascal/operations.py L825-L826](../../../pascal/operations.py#L825-L826) | tool, snapshot | — | — |
| `report()` | [pascal/operations.py L835-L870](../../../pascal/operations.py#L835-L870) | tool, snapshot | — | — |
| `control(action, revision, incident, settings)` | [pascal/operations.py L899-L972](../../../pascal/operations.py#L899-L972) | tool, store.db, c.execute, store.check_scope, config, json.loads, save_incident, f | op_config, op_incidents · tx | ValueError, PermissionError |
| `verify(c, i, cfg)` | [pascal/operations.py L975-L1002](../../../pascal/operations.py#L975-L1002) | logs, next, platform, environment, sample | — | — |
| `reconnect(provider)` | [pascal/operations.py L1014-L1022](../../../pascal/operations.py#L1014-L1022) | tool, evidence, providers.enabled, providers.discover, f, category | — | — |
| `category(exc)` | [pascal/operations.py L1025-L1033](../../../pascal/operations.py#L1025-L1033) | — | — | — |
| `backup(action, snapshot, token)` | [pascal/operations.py L1053-L1062](../../../pascal/operations.py#L1053-L1062) | tool, snapshots.restore, PermissionError, snapshots.make, snapshots.preview, f, store.db, config | — · tx | PermissionError |
| `observe(tool, values, result, error)` | [pascal/operations.py L1065-L1114](../../../pascal/operations.py#L1065-L1114) | evidence, fields.update, re.fullmatch, providers.enabled, category, store.db, permissions._key, providers.model_id | — · tx | — |


## pascal/snapshots.py

Local encrypted SQLite snapshots. No arbitrary input/output paths or live replacement.

| Declaration | Source | Selected calls | SQL | Raises |
|---|---|---|---|---|
| `folder()` | [pascal/snapshots.py L42-L47](../../../pascal/snapshots.py#L42-L47) | p.mkdir, store.data_dir, p.is_symlink, PermissionError, p.resolve | — | PermissionError |
| `write(path, data)` | [pascal/snapshots.py L50-L56](../../../pascal/snapshots.py#L50-L56) | os.fdopen, f.write, f.flush, os.fsync, os.open, f.fileno | — | — |
| `cipher(create)` | [pascal/snapshots.py L59-L67](../../../pascal/snapshots.py#L59-L67) | AESGCM, store.data_dir, write, path.is_symlink, PermissionError, path.read_bytes, path.exists, os.urandom | — | PermissionError |
| `inventory()` | [pascal/snapshots.py L70-L79](../../../pascal/snapshots.py#L70-L79) | path.stat, folder, path.is_symlink, re.fullmatch | — | — |
| `make(kind, keep)` | [pascal/snapshots.py L82-L116](../../../pascal/snapshots.py#L82-L116) | os.urandom, dest.with_suffix, write, tmp.replace, preview, store.db, closing, src.execute | — · tx | ValueError |
| `unpack(name)` | [pascal/snapshots.py L119-L130](../../../pascal/snapshots.py#L119-L130) | ValueError, name.encode, inventory, folder, cipher, hashlib.sha256 | — | ValueError |
| `preview(name)` | [pascal/snapshots.py L133-L180](../../../pascal/snapshots.py#L133-L180) | unpack, closing, store.db, c.deserialize, sqlite3.connect, ValueError, store.profile, c.execute | — · tx | ValueError |
| `restore(name, token, mode)` | [pascal/snapshots.py L183-L203](../../../pascal/snapshots.py#L183-L203) | preview, unpack, make, target.mkdir, write, ValueError, store.update_profile, folder | — | ValueError |


## pascal/store.py

Resolve profile, upgrade tables and manage documents

| Declaration | Source | Selected calls | SQL | Raises |
|---|---|---|---|---|
| `data_dir()` | [pascal/store.py L13-L22](../../../pascal/store.py#L13-L22) | Path, Path.home | — | — |
| `db()` | [pascal/store.py L26-L36](../../../pascal/store.py#L26-L36) | data_dir, folder.mkdir, sqlite3.connect, connection.execute, connection.close | — | — |
| `initialize()` | [pascal/store.py L39-L150](../../../pascal/store.py#L39-L150) | lifecycle.recover, db, c.execute, _extend, _operations, time.monotonic, RuntimeError, snapshots.make | network_reports, security_assessments, security_findings, security_changes, dev_profiles, dev_reports, infra_profiles, infra_reports, studio_versions, studio_receipts, studio_triggers · tx | RuntimeError |
| `_operations(c)` | [pascal/store.py L153-L175](../../../pascal/store.py#L153-L175) | c.execute, RuntimeError | op_schema, op_config, op_samples, op_incidents, op_links, ai_versions, ai_trials | RuntimeError |
| `_extend(c)` | [pascal/store.py L178-L198](../../../pascal/store.py#L178-L198) | c.execute, RuntimeError | extension_schema, extension_state, extension_events, extension_agents | RuntimeError |
| `_add_agents(c)` | [pascal/store.py L201-L248](../../../pascal/store.py#L201-L248) | c.execute | agents, agent_versions, agent_grants, objectives, agent_tasks, agent_edges, delegations, agent_runs, agent_events | — |
| `_add_projects(c)` | [pascal/store.py L251-L279](../../../pascal/store.py#L251-L279) | c.execute | projects, project_activity, docs, schedules | — |
| `_add_lifecycle(c)` | [pascal/store.py L282-L306](../../../pascal/store.py#L282-L306) | c.execute | runs, run_events, run_keys | — |
| `_create_core(c)` | [pascal/store.py L309-L322](../../../pascal/store.py#L309-L322) | c.execute | docs, activity, schedules | — |
| `_add_approvals(c)` | [pascal/store.py L325-L354](../../../pascal/store.py#L325-L354) | c.execute | activity, authorization_state, approvals, approval_receipts | — |
| `profile(c)` | [pascal/store.py L357-L361](../../../pascal/store.py#L357-L361) | json.loads, c.execute | docs | — |
| `update_profile(values, replace)` | [pascal/store.py L364-L383](../../../pascal/store.py#L364-L383) | db, c.execute, profile, json.dumps, ValueError | authorization_state, docs · tx | ValueError |
| `save(kind, name, value)` | [pascal/store.py L386-L400](../../../pascal/store.py#L386-L400) | json.dumps, update_profile, ValueError, db, check_scope, c.execute | docs | ValueError |
| `check_scope(c)` | [pascal/store.py L403-L407](../../../pascal/store.py#L403-L407) | — | — | — |
| `items(kind)` | [pascal/store.py L410-L419](../../../pascal/store.py#L410-L419) | db, check_scope, json.loads, c.execute | docs | — |
| `remove(kind, name)` | [pascal/store.py L422-L436](../../../pascal/store.py#L422-L436) | update_profile, db, check_scope, c.execute | docs, schedules | — |
| `prefs()` | [pascal/store.py L439-L441](../../../pascal/store.py#L439-L441) | db, profile | — | — |
| `record(tool, source, ok, ms, detail, run_id, parent_run_id, error_code, approval_id)` | [pascal/store.py L444-L482](../../../pascal/store.py#L444-L482) | prefs, db, c.execute, time.time | activity | — |
| `history(limit)` | [pascal/store.py L485-L493](../../../pascal/store.py#L485-L493) | db, c.execute | activity | — |


## pascal/presentation.py

Read-only desktop projections and visual preferences. No execution authority.

| Declaration | Source | Selected calls | SQL | Raises |
|---|---|---|---|---|
| `preferences(profile)` | [pascal/presentation.py L55-L61](../../../pascal/presentation.py#L55-L61) | result.update | — | — |
| `update(values)` | [pascal/presentation.py L64-L68](../../../pascal/presentation.py#L64-L68) | preferences, store.update_profile, ValueError | — | ValueError |
| `_pins_key()` | [pascal/presentation.py L71-L72](../../../pascal/presentation.py#L71-L72) | permissions.local_identity | — | — |
| `_read_pins(c)` | [pascal/presentation.py L75-L79](../../../pascal/presentation.py#L75-L79) | json.loads, DEFAULT_PINS.copy, c.execute, _pins_key | docs | — |
| `pins(change)` | [pascal/presentation.py L82-L111](../../../pascal/presentation.py#L82-L111) | projects.operator, store.db, store.check_scope, c.execute, _pins_key, engine.catalog, _read_pins, ValueError | docs · tx | ValueError |
| `unavailable(tools, deps)` | [pascal/presentation.py L114-L145](../../../pascal/presentation.py#L114-L145) | store.db, permissions._policy, platform.system, k.startswith, k.partition | — · tx | — |
| `overview(reviewer)` | [pascal/presentation.py L148-L185](../../../pascal/presentation.py#L148-L185) | projects.operator, lifecycle.runs, machines.manage, sum, store.db, store.check_scope, dev_state.scope, store.history | objectives, studio_receipts, studio_triggers · tx | — |
| `sdk_manual()` | [pascal/presentation.py L188-L194](../../../pascal/presentation.py#L188-L194) | getattr, Path | — | — |


## packaging/plugin_sdk.py

Build the standalone developer kit, including only approved example sources.

| Declaration | Source | Selected calls | SQL | Raises |
|---|---|---|---|---|
| `main()` | [packaging/plugin_sdk.py L15-L56](../../../packaging/plugin_sdk.py#L15-L56) | Path, dist.mkdir, registry, zipfile.ZipFile, loads, ValueError, out.write, archive.testzip | — | ValueError |


## packaging/portable.py

Assemble and integrity-check the Windows portable distribution.

| Declaration | Source | Selected calls | SQL | Raises |
|---|---|---|---|---|
| `license_files(bundle, worker)` | [packaging/portable.py L17-L60](../../../packaging/portable.py#L17-L60) | folder.mkdir, shutil.copy2, Requirement, pending.pop, canonicalize_name, seen.add, distribution, pending.extend | — | — |
| `main()` | [packaging/portable.py L63-L131](../../../packaging/portable.py#L63-L131) | license_files, shutil.copy2, shutil.copytree, SystemExit, zipfile.ZipFile, out.testzip, shutil.ignore_patterns, BUNDLE.rglob | — | SystemExit, RuntimeError |


## packaging/windows/build.py

Package the verified portable payload without modifying it.

| Declaration | Source | Selected calls | SQL | Raises |
|---|---|---|---|---|
| `digest(path)` | [packaging/windows/build.py L21-L23](../../../packaging/windows/build.py#L21-L23) | path.open, hashlib.file_digest | — | — |
| `build(destination, version)` | [packaging/windows/build.py L26-L52](../../../packaging/windows/build.py#L26-L52) | digest, ValueError, tempfile.TemporaryDirectory, subprocess.run, json.dumps, zipfile.ZipFile, bundle.extractall, Path | — | ValueError |


## packaging/windows/verify.py

Exercise a real clean per-user installation. Refuse existing installs and shortcuts.

| Declaration | Source | Selected calls | SQL | Raises |
|---|---|---|---|---|
| `powershell(code)` | [packaging/windows/verify.py L31-L42](../../../packaging/windows/verify.py#L31-L42) | subprocess.check_output | — | — |
| `link(kind)` | [packaging/windows/verify.py L45-L49](../../../packaging/windows/verify.py#L45-L49) | Path, powershell | — | — |
| `registration()` | [packaging/windows/verify.py L55-L63](../../../packaging/windows/verify.py#L55-L63) | winreg.OpenKey, winreg.QueryValueEx | — | — |
| `setup(file, success, extra)` | [packaging/windows/verify.py L66-L68](../../../packaging/windows/verify.py#L66-L68) | subprocess.run | — | — |
| `verify(version, desktop)` | [packaging/windows/verify.py L71-L95](../../../packaging/windows/verify.py#L71-L95) | registration, DESKTOP.exists, path.is_file, zipfile.ZipFile, Path, powershell, z.infolist, digest | — | — |
| `uninstall()` | [packaging/windows/verify.py L98-L123](../../../packaging/windows/verify.py#L98-L123) | registration, Path, setup, RuntimeError, time.sleep, binary.match, DIR.exists, START.exists | — | RuntimeError |
| `launch(shortcut, profile, first)` | [packaging/windows/verify.py L126-L184](../../../packaging/windows/verify.py#L126-L184) | os.startfile, socket.socket, sock.bind, sock.getsockname, time.sleep, RuntimeError, sync_playwright, pw.chromium.connect_over_cdp | — | RuntimeError |
| `main()` | [packaging/windows/verify.py L187-L239](../../../packaging/windows/verify.py#L187-L239) | registration, RuntimeError, digest, tempfile.TemporaryDirectory, Path, build, setup, verify | — | RuntimeError |


## packaging/workers.py

Build and verify the separate source and native headless worker archives.

| Declaration | Source | Selected calls | SQL | Raises |
|---|---|---|---|---|
| `sources()` | [packaging/workers.py L49-L50](../../../packaging/workers.py#L49-L50) | — | — | — |
| `linux()` | [packaging/workers.py L53-L94](../../../packaging/workers.py#L53-L94) | tempfile.TemporaryDirectory, sources, shutil.copy2, Path, tarfile.open, archive.add, '\n'.join, folder.rglob | — | — |
| `windows()` | [packaging/workers.py L97-L169](../../../packaging/workers.py#L97-L169) | CArchiveReader, a.open_embedded_archive, sources, shutil.copy2, license_files, next, {'pascal.presentation', 'pascal.extensions', 'pascal.market', 'pascal, pyz.extract | — | — |


## website/build.py

Build self-contained files for file://, a domain or a Pages subdirectory.

| Declaration | Source | Selected calls | SQL | Raises |
|---|---|---|---|---|
| `icon(key)` | [website/build.py L54-L57](../../../website/build.py#L54-L57) | — | — | — |
| `gh(label)` | [website/build.py L60-L61](../../../website/build.py#L60-L61) | — | — | — |
| `link(slug, label)` | [website/build.py L64-L65](../../../website/build.py#L64-L65) | — | — | — |
| `brand()` | [website/build.py L68-L69](../../../website/build.py#L68-L69) | — | — | — |
| `page(slug, title, summary, body, category)` | [website/build.py L72-L98](../../../website/build.py#L72-L98) | ''.join, escape, brand, active, icon, gh, link | — | — |
| `page.active(key)` | [website/build.py L75-L76](../../../website/build.py#L75-L76) | — | — | — |
| `shot(name, alt, lazy)` | [website/build.py L101-L102](../../../website/build.py#L101-L102) | escape, icon | — | — |
| `preview()` | [website/build.py L105-L113](../../../website/build.py#L105-L113) | k.title, shot | — | — |
| `directory()` | [website/build.py L116-L124](../../../website/build.py#L116-L124) | ''.join, icon | — | — |
| `intro(label, title, desc)` | [website/build.py L127-L128](../../../website/build.py#L127-L128) | — | — | — |
| `home()` | [website/build.py L131-L162](../../../website/build.py#L131-L162) | page, icon, preview, directory, shot, intro | — | — |
| `howto(key, g)` | [website/build.py L165-L207](../../../website/build.py#L165-L207) | ''.join, page, shot, steps.replace, link, icon | — | — |
| `packages(data)` | [website/build.py L210-L214](../../../website/build.py#L210-L214) | ''.join, icon | — | — |
| `hashes(data)` | [website/build.py L217-L221](../../../website/build.py#L217-L221) | ''.join, icon | — | — |
| `downloads()` | [website/build.py L224-L281](../../../website/build.py#L224-L281) | page, hashes, intro, icon, ''.join, packages, link, github_steps | — | — |
| `docs(release)` | [website/build.py L284-L340](../../../website/build.py#L284-L340) | support, intro, page, icon, item.partition, escape, link | — | — |
| `main()` | [website/build.py L343-L380](../../../website/build.py#L343-L380) | OUT.exists, shutil.copytree, home, docs, shutil.rmtree, shutil.copyfile, ''.join, howto | — | ValueError |


## website/guides.py

Page copy. The order here also controls the workspace directory.

| Declaration | Source | Selected calls | SQL | Raises |
|---|---|---|---|---|
| `Guide class` | [website/guides.py L7-L20](../../../website/guides.py#L7-L20) | — | — | — |


## website/pages.py

pages · website and deployment

| Declaration | Source | Selected calls | SQL | Raises |
|---|---|---|---|---|
| `code(text)` | [website/pages.py L5-L10](../../../website/pages.py#L5-L10) | escape | — | — |
| `github_steps(r)` | [website/pages.py L13-L69](../../../website/pages.py#L13-L69) | zip, ValueError, code, re.fullmatch | — | ValueError |
| `support(shot, preview, release, r)` | [website/pages.py L72-L163](../../../website/pages.py#L72-L163) | preview, ''.join, code | — | — |


## website/tools/capture.py

Photograph real workspaces with a new, temporary PASCAL profile.

| Declaration | Source | Selected calls | SQL | Raises |
|---|---|---|---|---|
| `photograph(p)` | [website/tools/capture.py L16-L109](../../../website/tools/capture.py#L16-L109) | choose_interface, go, click, photo, p.locator, settings, palette, p.wait_for_timeout | — | — |
| `photograph.go(label)` | [website/tools/capture.py L17-L20](../../../website/tools/capture.py#L17-L20) | palette, p.wait_for_timeout, p.locator | — | — |
| `photograph.click(text)` | [website/tools/capture.py L22-L23](../../../website/tools/capture.py#L22-L23) | p.locator | — | — |
| `photograph.photo(name)` | [website/tools/capture.py L25-L41](../../../website/tools/capture.py#L25-L41) | p.wait_for_timeout, p.screenshot, p.evaluate, p.get_by_text, socket.gethostname | — | — |
| `main()` | [website/tools/capture.py L112-L162](../../../website/tools/capture.py#L112-L162) | tempfile.TemporaryDirectory, Desktop, d.mkdir, projects.register, serve, Path, app.close, server.shutdown | — | — |


## website/tools/check_public.py

Read the public Pages deployment in a fresh Chromium profile, with no GitHub login.

| Declaration | Source | Selected calls | SQL | Raises |
|---|---|---|---|---|
| `digest(f)` | [website/tools/check_public.py L17-L19](../../../website/tools/check_public.py#L17-L19) | f.open, hashlib.file_digest | — | — |
| `run()` | [website/tools/check_public.py L22-L174](../../../website/tools/check_public.py#L22-L174) | sync_playwright, pw.chromium.launch, browser.new_context, ctx.new_page, p.set_default_timeout, p.on, load, snap | — | — |
| `run.load(name)` | [website/tools/check_public.py L50-L79](../../../website/tools/check_public.py#L50-L79) | p.goto, checked.add, p.evaluate, response.body, files[path].read_bytes, link.startswith, p.locator, urlsplit | — | — |
| `run.snap(name)` | [website/tools/check_public.py L81-L84](../../../website/tools/check_public.py#L81-L84) | p.screenshot | — | — |


## website/tools/github_check.py

Test the download instructions against local packages without accessing GitHub.

| Declaration | Source | Selected calls | SQL | Raises |
|---|---|---|---|---|
| `Snippets class` | [website/tools/github_check.py L13-L30](../../../website/tools/github_check.py#L13-L30) | — | — | — |
| `Snippets.__init__(self)` | [website/tools/github_check.py L14-L17](../../../website/tools/github_check.py#L14-L17) | — | — | — |
| `Snippets.handle_starttag(self, tag, attrs)` | [website/tools/github_check.py L19-L22](../../../website/tools/github_check.py#L19-L22) | — | — | — |
| `Snippets.handle_data(self, data)` | [website/tools/github_check.py L24-L26](../../../website/tools/github_check.py#L24-L26) | — | — | — |
| `Snippets.handle_endtag(self, tag)` | [website/tools/github_check.py L28-L30](../../../website/tools/github_check.py#L28-L30) | — | — | — |
| `test()` | [website/tools/github_check.py L33-L101](../../../website/tools/github_check.py#L33-L101) | json.loads, Snippets, h.feed, zip, tempfile.TemporaryDirectory, subprocess.run, snippet.replace, k.upper | — | — |


## website/tools/portable.py

Launch the website's portable download from a freshly extracted directory.

| Declaration | Source | Selected calls | SQL | Raises |
|---|---|---|---|---|
| `main()` | [website/tools/portable.py L22-L88](../../../website/tools/portable.py#L22-L88) | json.loads, archive.open, tempfile.TemporaryDirectory, Path, subprocess.check_output, subprocess.Popen, ZipFile, z.extractall | — | TimeoutError |


## website/tools/verify.py

Browser tests against generated files under a local project URL prefix.

| Declaration | Source | Selected calls | SQL | Raises |
|---|---|---|---|---|
| `Site class` | [website/tools/verify.py L22-L27](../../../website/tools/verify.py#L22-L27) | — | — | — |
| `Site.__init__(self, args, kwargs)` | [website/tools/verify.py L23-L24](../../../website/tools/verify.py#L23-L24) | — | — | — |
| `Site.log_message(self, args)` | [website/tools/verify.py L26-L27](../../../website/tools/verify.py#L26-L27) | — | — | — |
| `check()` | [website/tools/verify.py L30-L234](../../../website/tools/verify.py#L30-L234) | PRE.mkdir, ThreadingHTTPServer, server.shutdown, server.server_close, p.goto, p.evaluate, p.screenshot, sync_playwright | — | AssertionError |
| `check.load(slug)` | [website/tools/verify.py L38-L44](../../../website/tools/verify.py#L38-L44) | p.goto, p.evaluate | — | — |
| `check.snap(name, full)` | [website/tools/verify.py L46-L47](../../../website/tools/verify.py#L46-L47) | p.screenshot | — | — |

---

[Handbook](../README.md) · [Previous](../appendices/G-CHANGE-AND-EXTENSION-EXAMPLES.md) · [Next](../appendices/I-TOOL-CATALOGUE.md)

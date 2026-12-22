# K Service Contracts

[Handbook](../README.md) · [Previous](../appendices/J-UI-BINDINGS.md)

[SOURCE VERIFIED] Use this companion to inspect secondary action dispatch and service APIs. These are internal method conditions. They are not independent HTTP URLs. An action name appearing in a branch alone is not a permission grant. The Python index shows call chains and explicit exceptions.


## projects

| Dispatch | Branch predicate | Selected operations |
|---|---|---|
| [pascal/projects.py L493](../../../pascal/projects.py#L493) | `action == 'remove'` | _remove_keys, c.execute, PermissionError |
| [pascal/projects.py L522](../../../pascal/projects.py#L522) | `action in {'archive', 'restore'}` | c.execute, root, _invalidate, time.time |
| [pascal/projects.py L523](../../../pascal/projects.py#L523) | `action == 'restore'` | root |
| [pascal/projects.py L579](../../../pascal/projects.py#L579) | `values.get('action') == 'Initialize'` | — |
| [pascal/projects.py L615](../../../pascal/projects.py#L615) | `values.get('action') in {'Stage', 'Unstage'}` | resolve, file.is_dir, PermissionError, file.is_relative_to, file.relative_to |
| [pascal/projects.py L707](../../../pascal/projects.py#L707) | `store.scope.get() and (pid != store.scope.get() or action not in {'show', 'configure', 'activity', 'export'})` | PermissionError |
| [pascal/projects.py L712](../../../pascal/projects.py#L712) | `action == 'list'` | recent |
| [pascal/projects.py L714](../../../pascal/projects.py#L714) | `action == 'show'` | get |
| [pascal/projects.py L716](../../../pascal/projects.py#L716) | `action == 'discover'` | discover |
| [pascal/projects.py L718](../../../pascal/projects.py#L718) | `action in {'create', 'import'}` | register, ValueError, Path |
| [pascal/projects.py L721](../../../pascal/projects.py#L721) | `action != 'import' or not isinstance(portable, dict) or portable.get('format') != 'pascal-project-1'` | ValueError |
| [pascal/projects.py L739](../../../pascal/projects.py#L739) | `action == 'activity'` | activity |
| [pascal/projects.py L741](../../../pascal/projects.py#L741) | `action == 'configure'` | configure |
| [pascal/projects.py L743](../../../pascal/projects.py#L743) | `action == 'export'` | export_profile |
| [pascal/projects.py L745](../../../pascal/projects.py#L745) | `action in {'archive', 'restore', 'remove'}` | change_status |
| [pascal/projects.py L751](../../../pascal/projects.py#L751) | `not args or args == ['list']` | management |
| [pascal/projects.py L754](../../../pascal/projects.py#L754) | `action == 'discover' and len(params) == 1` | management |
| [pascal/projects.py L756](../../../pascal/projects.py#L756) | `action == 'create' and len(params) == 2` | management |
| [pascal/projects.py L758](../../../pascal/projects.py#L758) | `action == 'import' and len(params) in (1, 2)` | management, json.loads, _read |
| [pascal/projects.py L763](../../../pascal/projects.py#L763) | `action == 'configure' and len(params) == 2` | management, json.loads |
| [pascal/projects.py L765](../../../pascal/projects.py#L765) | `action == 'remove' and len(params) == 3 and (params[1] == '--confirm')` | management |
| [pascal/projects.py L767](../../../pascal/projects.py#L767) | `action in {'show', 'activity', 'export', 'archive', 'restore'} and len(params) == 1` | management |
| [pascal/projects.py L801](../../../pascal/projects.py#L801) | `action == 'store'` | c.execute, ValueError, _origin, json.dumps |
| [pascal/projects.py L813](../../../pascal/projects.py#L813) | `action == 'forget'` | c.execute |
| [pascal/projects.py L826](../../../pascal/projects.py#L826) | `action == 'store'` | keyring.set_password |


## agents

| Dispatch | Branch predicate | Selected operations |
|---|---|---|
| [pascal/agents.py L412](../../../pascal/agents.py#L412) | `action == 'list'` | get, c.execute, template, supported, permissions.local_identity, provider |
| [pascal/agents.py L431](../../../pascal/agents.py#L431) | `action == 'preview'` | validate |
| [pascal/agents.py L433](../../../pascal/agents.py#L433) | `action in ('create', 'import')` | get, _save, ValueError, validate |
| [pascal/agents.py L435](../../../pascal/agents.py#L435) | `action == 'import'` | ValueError |
| [pascal/agents.py L442](../../../pascal/agents.py#L442) | `action == 'history'` | c.execute |
| [pascal/agents.py L469](../../../pascal/agents.py#L469) | `action == 'export'` | — |
| [pascal/agents.py L471](../../../pascal/agents.py#L471) | `action == 'duplicate'` | get, _save, validate |
| [pascal/agents.py L480](../../../pascal/agents.py#L480) | `action != 'grant' and c.execute('SELECT 1 FROM extension_agents WHERE agent=?', (aid,)).fetchone()` | PermissionError |
| [pascal/agents.py L487](../../../pascal/agents.py#L487) | `action == 'grant'` | _grant, invalidate, get |
| [pascal/agents.py L495](../../../pascal/agents.py#L495) | `action == 'delete'` | c.execute, event, invalidate, PermissionError, time.time |
| [pascal/agents.py L507](../../../pascal/agents.py#L507) | `action == 'save'` | validate, ValueError, template |
| [pascal/agents.py L513](../../../pascal/agents.py#L513) | `action == 'enable' and type(data['enabled']) is bool` | — |
| [pascal/agents.py L519](../../../pascal/agents.py#L519) | `action == 'save'` | c.execute |


## orchestration

| Dispatch | Branch predicate | Selected operations |
|---|---|---|
| [pascal/orchestration.py L263](../../../pascal/orchestration.py#L263) | `not isinstance(t, dict) or set(t) - {'agent_id', 'tool', 'args', 'description', 'expected', 'depends', 'priority', 'review', 'timeout', 'worker_preferences', 'knowledge_query', 'parent'}` | ValueError |
| [pascal/orchestration.py L354](../../../pascal/orchestration.py#L354) | `limited or guard_op not in a['available'] or guard_op not in machines.OPS or args.get('workflow')` | PermissionError |
| [pascal/orchestration.py L363](../../../pascal/orchestration.py#L363) | `args.get('machine') == 'auto'` | machines.select |
| [pascal/orchestration.py L598](../../../pascal/orchestration.py#L598) | `action == 'suggest'` | suggest |
| [pascal/orchestration.py L600](../../../pascal/orchestration.py#L600) | `action == 'plan'` | create |
| [pascal/orchestration.py L602](../../../pascal/orchestration.py#L602) | `action == 'test'` | create, self.control |
| [pascal/orchestration.py L606](../../../pascal/orchestration.py#L606) | `action == 'inspect'` | inspect |
| [pascal/orchestration.py L636](../../../pascal/orchestration.py#L636) | `action == 'start' and state == 'planned'` | self._bind |
| [pascal/orchestration.py L638](../../../pascal/orchestration.py#L638) | `action == 'pause' and state == 'running'` | c.execute |
| [pascal/orchestration.py L640](../../../pascal/orchestration.py#L640) | `action == 'resume' and state in {'paused', 'interrupted'} and (not obj['finished'])` | self._bind |
| [pascal/orchestration.py L646](../../../pascal/orchestration.py#L646) | `action == 'initiate' and state == 'running' and t and (t['state'] == 'waiting')` | c.execute, ValueError, _deps |
| [pascal/orchestration.py L655](../../../pascal/orchestration.py#L655) | `action == 'cancel' and (not obj['finished'])` | _aggregate, c.execute, _terminal, _runs, ValueError, lifecycle._cancel |
| [pascal/orchestration.py L679](../../../pascal/orchestration.py#L679) | `action in {'retry', 'reassign'} and t and (t['state'] in {'failed', 'interrupted', 'recovery_required', 'clarification', 'waiting'})` | unseal, _assigned, c.execute, event, PermissionError, projects._text |
| [pascal/orchestration.py L691](../../../pascal/orchestration.py#L691) | `state == 'cancelling' or not _safe(c, t) or (t['state'] == 'waiting' and action == 'retry')` | PermissionError |
| [pascal/orchestration.py L701](../../../pascal/orchestration.py#L701) | `'studio' in payload and action == 'reassign'` | PermissionError |
| [pascal/orchestration.py L728](../../../pascal/orchestration.py#L728) | `action == 'resolve' and state in {'conflict', 'review'}` | projects._text, unseal, summary.update, c.execute, ValueError, permissions.local_identity |


## providers

| Dispatch | Branch predicate | Selected operations |
|---|---|---|
| [pascal/providers.py L433](../../../pascal/providers.py#L433) | `action == 'list'` | catalog, k.startswith |
| [pascal/providers.py L447](../../../pascal/providers.py#L447) | `action == 'remove'` | remove |
| [pascal/providers.py L452](../../../pascal/providers.py#L452) | `action in {'test', 'connect'}` | endpoint, model_id, next, assistant.configure, store.save, ValueError |
| [pascal/providers.py L455](../../../pascal/providers.py#L455) | `cfg and cfg['endpoint'] != base and (action == 'connect')` | ValueError |
| [pascal/providers.py L457](../../../pascal/providers.py#L457) | `action == 'connect' and d.get('manual') and (kind in {'Compatible', 'Local'})` | ValueError |
| [pascal/providers.py L463](../../../pascal/providers.py#L463) | `action == 'test'` | — |
| [pascal/providers.py L488](../../../pascal/providers.py#L488) | `action in {'enable', 'disable'}` | store.save, store.remove |
| [pascal/providers.py L490](../../../pascal/providers.py#L490) | `action == 'disable' and store.items('ai').get('provider', {}).get('kind') == kind` | store.remove |
| [pascal/providers.py L496](../../../pascal/providers.py#L496) | `action in {'provider', 'workflow', 'fallback'} and cfg.get('enabled')` | store.save, model_id, ValueError |


## knowledge

| Dispatch | Branch predicate | Selected operations |
|---|---|---|
| [pascal/knowledge.py L168](../../../pascal/knowledge.py#L168) | `d['action'] == 'remove'` | c.execute |
| [pascal/knowledge.py L257](../../../pascal/knowledge.py#L257) | `action in {'provider', 'disconnect'}` | embeddings.configure |
| [pascal/knowledge.py L266](../../../pascal/knowledge.py#L266) | `action == 'home'` | _dashboard |
| [pascal/knowledge.py L268](../../../pascal/knowledge.py#L268) | `action == 'collection'` | save_collection |
| [pascal/knowledge.py L270](../../../pascal/knowledge.py#L270) | `action == 'register'` | register |
| [pascal/knowledge.py L272](../../../pascal/knowledge.py#L272) | `action in {'remove', 'configure'}` | _edit_source |
| [pascal/knowledge.py L274](../../../pascal/knowledge.py#L274) | `action == 'export'` | _collection, c.execute, permissions.security_namespace |
| [pascal/knowledge.py L299](../../../pascal/knowledge.py#L299) | `action == 'inspect'` | _source, c.execute |
| [pascal/knowledge.py L325](../../../pascal/knowledge.py#L325) | `action == 'check'` | c.execute, ValueError |


## memory

| Dispatch | Branch predicate | Selected operations |
|---|---|---|
| [pascal/memory.py L188](../../../pascal/memory.py#L188) | `action == 'memories'` | json.loads, _conflicts, c.execute, kb.owner, time.time |
| [pascal/memory.py L201](../../../pascal/memory.py#L201) | `action == 'remember'` | _save, orchestration._objective, next, agents.unseal, PermissionError, orchestration._tasks |
| [pascal/memory.py L223](../../../pascal/memory.py#L223) | `action == 'versions'` | json.loads, c.execute |
| [pascal/memory.py L233](../../../pascal/memory.py#L233) | `action == 'forget'` | c.execute |
| [pascal/memory.py L236](../../../pascal/memory.py#L236) | `action == 'toggle' and row['status'] != 'pending'` | _commit, _conflicts, ValueError, time.time |


## machines

| Dispatch | Branch predicate | Selected operations |
|---|---|---|
| [pascal/machines.py L284](../../../pascal/machines.py#L284) | `action == 'grant' and d.get('project')` | guard, projects.use, manage, ident |
| [pascal/machines.py L293](../../../pascal/machines.py#L293) | `action in {'run', 'runs', 'cancel'}` | guard, operations, c.execute, lifecycle._cancel, audit, agents.unseal |
| [pascal/machines.py L294](../../../pascal/machines.py#L294) | `action == 'runs'` | operations |
| [pascal/machines.py L301](../../../pascal/machines.py#L301) | `action == 'run'` | agents.unseal, c.execute |
| [pascal/machines.py L323](../../../pascal/machines.py#L323) | `action in {'list', 'home', 'show', 'capabilities', 'logs'}` | info, next, guard, c.execute, operations, requests |
| [pascal/machines.py L332](../../../pascal/machines.py#L332) | `action == 'list'` | — |
| [pascal/machines.py L334](../../../pascal/machines.py#L334) | `action != 'home'` | next, guard, c.execute, owner |
| [pascal/machines.py L337](../../../pascal/machines.py#L337) | `action == 'logs'` | c.execute, owner |
| [pascal/machines.py L366](../../../pascal/machines.py#L366) | `action == 'grant'` | machine, guard, c.execute, c.executemany, audit, ident |
| [pascal/machines.py L396](../../../pascal/machines.py#L396) | `action == 'pending'` | requests |
| [pascal/machines.py L398](../../../pascal/machines.py#L398) | `action == 'invite'` | config, secrets.token_urlsafe, time.time, c.execute, audit, guard |
| [pascal/machines.py L419](../../../pascal/machines.py#L419) | `action == 'approve'` | approve |
| [pascal/machines.py L421](../../../pascal/machines.py#L421) | `action in {'reject', 'withdraw'}` | guard, audit, c.execute, owner |
| [pascal/machines.py L431](../../../pascal/machines.py#L431) | `action == 'group'` | safe, guard, audit, group, c.execute, uuid4 |
| [pascal/machines.py L458](../../../pascal/machines.py#L458) | `action == 'configure'` | group, safe, guard, c.execute |
| [pascal/machines.py L469](../../../pascal/machines.py#L469) | `action == 'refresh'` | c.execute |
| [pascal/machines.py L481](../../../pascal/machines.py#L481) | `action == 'remove'` | guard, c.execute |
| [pascal/machines.py L514](../../../pascal/machines.py#L514) | `action == 'serve'` | Controller, server.close, json.dumps, server.start, threading.Event |
| [pascal/machines.py L535](../../../pascal/machines.py#L535) | `action == 'invite'` | json.dumps, manage |
| [pascal/machines.py L540](../../../pascal/machines.py#L540) | `action in {'grant', 'configure', 'group'}` | manage, json.loads |
| [pascal/machines.py L542](../../../pascal/machines.py#L542) | `action in {'list', 'home', 'pending', 'runs', 'show', 'capabilities', 'logs', 'revoke', 'connect', 'disconnect', 'remove', 'enable', 'disable', 'refresh', 'approve', 'reject', 'withdraw', 'cancel', 'r` | manage |


## studio

| Dispatch | Branch predicate | Selected operations |
|---|---|---|
| [pascal/studio.py L166](../../../pascal/studio.py#L166) | `action != 'agent.task' and (not (action == node['kind'] and action in choices() or (action == 'studio.approve' and node['kind'] == 'approval')))` | PermissionError |
| [pascal/studio.py L210](../../../pascal/studio.py#L210) | `set(n) - {'id', 'kind', 'args', 'depends', 'agent', 'tool', 'when', 'timeout', 'description', 'x', 'y'}` | ValueError |
| [pascal/studio.py L246](../../../pascal/studio.py#L246) | `k == 'transform' and (args['mode'] not in {'upper', 'lower', 'strip', 'append'} or not 1 <= int(args['repeat']) <= 20)` | ValueError |
| [pascal/studio.py L251](../../../pascal/studio.py#L251) | `k == 'wait' and (not 0 <= int(args['seconds']) <= 300)` | ValueError |
| [pascal/studio.py L254](../../../pascal/studio.py#L254) | `op.startswith('ext.') and op not in (agents.supported() if is_agent else choices())` | ValueError |
| [pascal/studio.py L287](../../../pascal/studio.py#L287) | `not is_agent and op.startswith(('files.', 'git.', 'dev.'))` | PermissionError, dev_state.path |
| [pascal/studio.py L293](../../../pascal/studio.py#L293) | `op == 'api.send'` | projects._origin, ValueError, PermissionError, re.fullmatch |
| [pascal/studio.py L295](../../../pascal/studio.py#L295) | `args.get('headers') or (token and (not re.fullmatch('@project:[A-Za-z0-9_-]{1,48}', token)))` | ValueError |
| [pascal/studio.py L316](../../../pascal/studio.py#L316) | `name in {'url', 'token', 'path', 'destination', 'repo', 'operation', 'machine', 'recipe', 'profile', 'action', 'revision', 'message'} or v[1:] not in (*values, *deps)` | ValueError |
| [pascal/studio.py L449](../../../pascal/studio.py#L449) | `op.startswith('ext.') and op not in choices()` | TaskError |
| [pascal/studio.py L451](../../../pascal/studio.py#L451) | `op == 'wait'` | lifecycle.checkpoint, time.sleep, lifecycle.progress |
| [pascal/studio.py L457](../../../pascal/studio.py#L457) | `op == 'condition'` | — |
| [pascal/studio.py L459](../../../pascal/studio.py#L459) | `op == 'validate' and args['contains'] not in value` | TaskError |
| [pascal/studio.py L461](../../../pascal/studio.py#L461) | `op == 'transform'` | lifecycle.checkpoint, clean, getattr |
| [pascal/studio.py L469](../../../pascal/studio.py#L469) | `op == 'approval' or op in choices()` | invoke, _evidence, documents.SENSITIVE.search, result, json.dumps |
| [pascal/studio.py L471](../../../pascal/studio.py#L471) | `op == 'api.send'` | result |
| [pascal/studio.py L601](../../../pascal/studio.py#L601) | `action == 'validate'` | validate |
| [pascal/studio.py L603](../../../pascal/studio.py#L603) | `action == 'save'` | save |
| [pascal/studio.py L605](../../../pascal/studio.py#L605) | `action == 'start'` | start |
| [pascal/studio.py L614](../../../pascal/studio.py#L614) | `action == 'schedule'` | schedule |
| [pascal/studio.py L616](../../../pascal/studio.py#L616) | `action == 'expand'` | validate, automation.script_steps, automation.validate_plugin, ValueError |
| [pascal/studio.py L645](../../../pascal/studio.py#L645) | `action == 'list'` | agents.manage |
| [pascal/studio.py L649](../../../pascal/studio.py#L649) | `action == 'load'` | load |
| [pascal/studio.py L651](../../../pascal/studio.py#L651) | `action == 'remove'` | c.execute, scope |
| [pascal/studio.py L656](../../../pascal/studio.py#L656) | `action != 'list'` | ValueError |


## extensions

| Dispatch | Branch predicate | Selected operations |
|---|---|---|
| [pascal/extensions.py L229](../../../pascal/extensions.py#L229) | `action in ('install', 'update', 'repair')` | market.check, ' / '.join, market.label, sdk.digest |
| [pascal/extensions.py L235](../../../pascal/extensions.py#L235) | `action in ('pin', 'unpin')` | — |
| [pascal/extensions.py L237](../../../pascal/extensions.py#L237) | `action == 'add_source'` | market.source |
| [pascal/extensions.py L297](../../../pascal/extensions.py#L297) | `op == 'pipeline'` | action |
| [pascal/extensions.py L302](../../../pascal/extensions.py#L302) | `op == 'api.get'` | action, guard |
| [pascal/extensions.py L309](../../../pascal/extensions.py#L309) | `op in ('project.context', 'machine.context')` | action |
| [pascal/extensions.py L343](../../../pascal/extensions.py#L343) | `op == 'pipeline'` | sdk.transform |
| [pascal/extensions.py L345](../../../pascal/extensions.py#L345) | `op == 'api.get'` | market.fetch |
| [pascal/extensions.py L347](../../../pascal/extensions.py#L347) | `op == 'project.context'` | — |
| [pascal/extensions.py L350](../../../pascal/extensions.py#L350) | `op == 'machine.context'` | scope |
| [pascal/extensions.py L467](../../../pascal/extensions.py#L467) | `action in ('add_source', 'remove_source', 'pin', 'unpin')` | event, sdk.fields, sdk.key, market.source, require, state['sources'].pop |
| [pascal/extensions.py L468](../../../pascal/extensions.py#L468) | `action == 'add_source'` | sdk.fields, sdk.key, market.source, require, url.startswith |
| [pascal/extensions.py L481](../../../pascal/extensions.py#L481) | `action == 'remove_source'` | state['sources'].pop |
| [pascal/extensions.py L489](../../../pascal/extensions.py#L489) | `action == 'pin'` | sdk.plain |
| [pascal/extensions.py L506](../../../pascal/extensions.py#L506) | `action in ('install', 'update', 'repair')` | sdk.fields, market.check |
| [pascal/extensions.py L518](../../../pascal/extensions.py#L518) | `action == 'install'` | require, record |
| [pascal/extensions.py L526](../../../pascal/extensions.py#L526) | `action in ('update', 'repair', 'rollback')` | retire, require, market.check, record, configure, guard |
| [pascal/extensions.py L528](../../../pascal/extensions.py#L528) | `action == 'rollback'` | require, market.check, record, configure |
| [pascal/extensions.py L536](../../../pascal/extensions.py#L536) | `action == 'repair'` | require, record, sdk.digest |
| [pascal/extensions.py L569](../../../pascal/extensions.py#L569) | `action == 'configure'` | sdk.fields, configure |
| [pascal/extensions.py L572](../../../pascal/extensions.py#L572) | `action == 'restore'` | sdk.fields, require, configure |
| [pascal/extensions.py L586](../../../pascal/extensions.py#L586) | `action in ('enable', 'revoke', 'disable', 'uninstall')` | sdk.fields, sdk.array, require, guard, retire, r.update |
| [pascal/extensions.py L587](../../../pascal/extensions.py#L587) | `action == 'enable'` | sdk.fields, sdk.array, require, guard, retire, r.update |
| [pascal/extensions.py L614](../../../pascal/extensions.py#L614) | `action == 'uninstall'` | require, backup, ', '.join |
| [pascal/extensions.py L628](../../../pascal/extensions.py#L628) | `action == 'enable'` | check_dependencies |
| [pascal/extensions.py L713](../../../pascal/extensions.py#L713) | `action == 'validate'` | market.unpack, sdk.loads |
| [pascal/extensions.py L715](../../../pascal/extensions.py#L715) | `action in ('test', 'debug')` | market.check, sdk.test, sdk.loads |


## operations

| Dispatch | Branch predicate | Selected operations |
|---|---|---|
| [pascal/operations.py L906](../../../pascal/operations.py#L906) | `action == 'Configure'` | save, json.loads, ValueError, PermissionError, new.keys, DEFAULT.keys |
| [pascal/operations.py L925](../../../pascal/operations.py#L925) | `action == 'Rollback'` | save, json.loads, DEFAULT.copy, c.execute, scope |
| [pascal/operations.py L933](../../../pascal/operations.py#L933) | `action == 'Refresh measurements'` | sample |
| [pascal/operations.py L935](../../../pascal/operations.py#L935) | `action == 'Reload plugins'` | extensions.live, extensions.read |
| [pascal/operations.py L947](../../../pascal/operations.py#L947) | `action == 'Verify'` | verify, ValueError |
| [pascal/operations.py L953](../../../pascal/operations.py#L953) | `action == 'Resolve'` | ValueError, verify |
| [pascal/operations.py L1056](../../../pascal/operations.py#L1056) | `action == 'Create'` | snapshots.make, store.db, config |
| [pascal/operations.py L1060](../../../pascal/operations.py#L1060) | `action == 'Preview'` | snapshots.preview |


## worker

| Dispatch | Branch predicate | Selected operations |
|---|---|---|
| [pascal/worker.py L408](../../../pascal/worker.py#L408) | `e['operation'] == 'system.info'` | — |
| [pascal/worker.py L466](../../../pascal/worker.py#L466) | `cmd in ('disconnect', 'cancel')` | self.cancel |
| [pascal/worker.py L468](../../../pascal/worker.py#L468) | `cmd == 'task'` | self.accept |
| [pascal/worker.py L470](../../../pascal/worker.py#L470) | `cmd == 'ack'` | guard, store.db, c.execute |
| [pascal/worker.py L476](../../../pascal/worker.py#L476) | `cmd == 'continue'` | guard, store.db, state, threading.Thread, self.thread.start |
| [pascal/worker.py L533](../../../pascal/worker.py#L533) | `args.action == 'run'` | lock, threading.Event, signal.signal, store.db, anchor.execute, stop.set |
| [pascal/worker.py L542](../../../pascal/worker.py#L542) | `args.action == 'enroll'` | sys.stdin.isatty, getpass.getpass, sys.stdin.read, lock, enrollment, json.loads |
| [pascal/worker.py L552](../../../pascal/worker.py#L552) | `args.action == 'finish'` | lock, finish |
| [pascal/worker.py L555](../../../pascal/worker.py#L555) | `args.action == 'allow'` | grant |
| [pascal/worker.py L557](../../../pascal/worker.py#L557) | `args.action == 'map'` | mapping |
| [pascal/worker.py L559](../../../pascal/worker.py#L559) | `args.action == 'unmap'` | lock, unmap |
| [pascal/worker.py L562](../../../pascal/worker.py#L562) | `args.action == 'forget'` | lock, store.db, c.execute |


## cli

| Dispatch | Branch predicate | Selected operations |
|---|---|---|
| [pascal/cli.py L116](../../../pascal/cli.py#L116) | `args == ['list']` | reviewer.history |
| [pascal/cli.py L118](../../../pascal/cli.py#L118) | `len(args) != 2 or args[0] != 'review'` | ValueError |
| [pascal/cli.py L141](../../../pascal/cli.py#L141) | `len(args) < 4 or (args[4:] not in ([], ['--approve']) and (not (len(args) == 6 and args[4] == '--approval-id')))` | ValueError |
| [pascal/cli.py L205](../../../pascal/cli.py#L205) | `args == ['list']` | lifecycle.runs |
| [pascal/cli.py L207](../../../pascal/cli.py#L207) | `args == ['limits']` | lifecycle.limits |
| [pascal/cli.py L211](../../../pascal/cli.py#L211) | `action == 'show'` | lifecycle.runs |
| [pascal/cli.py L213](../../../pascal/cli.py#L213) | `action == 'events'` | lifecycle.events |
| [pascal/cli.py L215](../../../pascal/cli.py#L215) | `action == 'cancel'` | lifecycle.cancel |
| [pascal/cli.py L217](../../../pascal/cli.py#L217) | `action == 'watch' and source == 'CLI'` | time.monotonic, lifecycle.runs, lifecycle.events, time.sleep, lifecycle.recover, json.dumps |
| [pascal/cli.py L236](../../../pascal/cli.py#L236) | `action == 'reconcile'` | lifecycle.reconcile, PermissionError, json.dumps, sys.stdin.isatty, sys.stdout.isatty, lifecycle.runs |
| [pascal/cli.py L253](../../../pascal/cli.py#L253) | `args[:1] == ['pascal']` | args.pop |
| [pascal/cli.py L255](../../../pascal/cli.py#L255) | `not args or args[0] in ('help', '--help', '-h')` | — |
| [pascal/cli.py L257](../../../pascal/cli.py#L257) | `args == ['--version']` | — |
| [pascal/cli.py L259](../../../pascal/cli.py#L259) | `args[0] in {'--project', 'projects'}` | projects.opened, PermissionError, projects.invoke, ValueError, projects.use, invoke |
| [pascal/cli.py L264](../../../pascal/cli.py#L264) | `args[0] == 'projects'` | projects.invoke |
| [pascal/cli.py L271](../../../pascal/cli.py#L271) | `args[:2] in (['knowledge', 'home'], ['knowledge', 'memories'], ['knowledge', 'inspect'], ['knowledge', 'check'])` | knowledge.manage, PermissionError |
| [pascal/cli.py L282](../../../pascal/cli.py#L282) | `args[0] == 'machines' and source == 'CLI'` | machines.invoke |
| [pascal/cli.py L286](../../../pascal/cli.py#L286) | `args[0] in {'agents', 'objectives'}` | ValueError, PermissionError, agents.manage, orchestration.inspect |
| [pascal/cli.py L291](../../../pascal/cli.py#L291) | `args == ['agents', 'list']` | agents.manage |
| [pascal/cli.py L301](../../../pascal/cli.py#L301) | `args[:2] == ['agents', 'history'] and len(args) == 3` | agents.manage |
| [pascal/cli.py L303](../../../pascal/cli.py#L303) | `args[0] == 'objectives' and len(args) <= 2` | orchestration.inspect |
| [pascal/cli.py L306](../../../pascal/cli.py#L306) | `args[0] == 'approvals'` | _review |
| [pascal/cli.py L308](../../../pascal/cli.py#L308) | `args[0] == 'runs'` | _runs |
| [pascal/cli.py L310](../../../pascal/cli.py#L310) | `args[:2] == ['tools', 'list']` | REGISTRY.scoped |
| [pascal/cli.py L316](../../../pascal/cli.py#L316) | `args[:2] == ['tools', 'describe'] and len(args) == 3` | next, ValueError, catalog |
| [pascal/cli.py L321](../../../pascal/cli.py#L321) | `args in (['workflow', 'list'], ['script', 'list'])` | — |
| [pascal/cli.py L323](../../../pascal/cli.py#L323) | `args == ['schedule', 'list']` | automation.schedules |
| [pascal/cli.py L325](../../../pascal/cli.py#L325) | `args[:2] in (['workflow', 'import'], ['script', 'import'])` | _import |
| [pascal/cli.py L327](../../../pascal/cli.py#L327) | `args[0] == 'history'` | store.history |
| [pascal/cli.py L329](../../../pascal/cli.py#L329) | `args[0] == 'alias'` | store.save, ValueError, args[1].isidentifier |
| [pascal/cli.py L336](../../../pascal/cli.py#L336) | `args[:2] == ['run', '--help']` | — |
| [pascal/cli.py L340](../../../pascal/cli.py#L340) | `args[0] == 'run' and len(args) > 1` | args.pop |
| [pascal/cli.py L343](../../../pascal/cli.py#L343) | `args[0] == 'hash' and len(args) >= 3` | — |
| [pascal/cli.py L346](../../../pascal/cli.py#L346) | `args[:2] == ['docker', 'containers']` | — |
| [pascal/cli.py L373](../../../pascal/cli.py#L373) | `word == '--input-json' and args` | json.loads, values.update, args.pop, ValueError |
| [pascal/cli.py L378](../../../pascal/cli.py#L378) | `word == '--stdin' and args and (source == 'CLI')` | sys.stdin.read, args.pop |
| [pascal/cli.py L382](../../../pascal/cli.py#L382) | `word.startswith('--') and args` | args.pop |
| [pascal/cli.py L430](../../../pascal/cli.py#L430) | `args[:1] == ['gui']` | launch |
| [pascal/cli.py L435](../../../pascal/cli.py#L435) | `args == ['scheduler']` | automation.scheduler, threading.Event |
| [pascal/cli.py L442](../../../pascal/cli.py#L442) | `args == ['console']` | readline.parse_and_bind, readline.set_completer, input, automation.as_text, console_line, k.startswith |


## Adjacent Durable checkout

[SOURCE VERIFIED] Native declarations from the separate local service checkout, including routes beyond what PASCAL calls. This folder may be absent in another source copy. See [build/durable11/backend/app/schemas.py](../../../build/durable11/backend/app/schemas.py) for request constraints and [build/durable11/backend/app/api.py](../../../build/durable11/backend/app/api.py) for exceptions.

| Implementation | Route and response | Signature |
|---|---|---|
| [build/durable11/backend/app/api.py L49](../../../build/durable11/backend/app/api.py#L49) | `router.get('/system/health', response_model=Health)` | `health(db=DB)` |
| [build/durable11/backend/app/api.py L54](../../../build/durable11/backend/app/api.py#L54) | `router.get('/system/stats', response_model=Stats)` | `stats(db=DB)` |
| [build/durable11/backend/app/api.py L59](../../../build/durable11/backend/app/api.py#L59) | `router.get('/workers', response_model=Page[WorkerOut])` | `workers(limit: Limit=30, offset: Offset=0, db=DB)` |
| [build/durable11/backend/app/api.py L69](../../../build/durable11/backend/app/api.py#L69) | `router.get('/workers/{worker_id}', response_model=WorkerOut)` | `worker(worker_id: UUID, db=DB)` |
| [build/durable11/backend/app/api.py L74](../../../build/durable11/backend/app/api.py#L74) | `router.get('/workers/{worker_id}/executions', response_model=Page[AttemptOut])` | `worker_executions(worker_id: UUID, limit: Limit=30, offset: Offset=0, db=DB)` |
| [build/durable11/backend/app/api.py L89](../../../build/durable11/backend/app/api.py#L89) | `router.post('/workflows', response_model=WorkflowOut, status_code=201)` | `create(body: Draft, db=DB)` |
| [build/durable11/backend/app/api.py L95](../../../build/durable11/backend/app/api.py#L95) | `router.get('/workflows', response_model=Page[WorkflowOut])` | `listing(search: Search='', status: Literal['draft', 'active'] \| None=None, limit: Limit=30, offset: Offset=0, db=DB)` |
| [build/durable11/backend/app/api.py L118](../../../build/durable11/backend/app/api.py#L118) | `router.get('/workflows/{workflow_id}', response_model=WorkflowOut)` | `workflow(workflow_id: UUID, db=DB)` |
| [build/durable11/backend/app/api.py L123](../../../build/durable11/backend/app/api.py#L123) | `router.put('/workflows/{workflow_id}', response_model=WorkflowOut)` | `edit(workflow_id: UUID, body: Draft, db=DB)` |
| [build/durable11/backend/app/api.py L129](../../../build/durable11/backend/app/api.py#L129) | `router.delete('/workflows/{workflow_id}', status_code=204)` | `delete(workflow_id: UUID, db=DB)` |
| [build/durable11/backend/app/api.py L139](../../../build/durable11/backend/app/api.py#L139) | `router.post('/definitions/validate', response_model=Validation)` | `validate_unsaved(body: Definition)` |
| [build/durable11/backend/app/api.py L144](../../../build/durable11/backend/app/api.py#L144) | `router.post('/workflows/{workflow_id}/validate', response_model=Validation)` | `validate(workflow_id: UUID, db=DB)` |
| [build/durable11/backend/app/api.py L153](../../../build/durable11/backend/app/api.py#L153) | `router.post('/workflows/{workflow_id}/publish', response_model=VersionOut, status_code=201)` | `publish(workflow_id: UUID, db=DB)` |
| [build/durable11/backend/app/api.py L158](../../../build/durable11/backend/app/api.py#L158) | `router.get('/workflows/{workflow_id}/versions', response_model=Page[VersionOut])` | `versions(workflow_id: UUID, limit: Limit=30, offset: Offset=0, db=DB)` |
| [build/durable11/backend/app/api.py L171](../../../build/durable11/backend/app/api.py#L171) | `router.get('/workflows/{workflow_id}/versions/{version}', response_model=VersionOut)` | `version(workflow_id: UUID, version: int, db=DB)` |
| [build/durable11/backend/app/api.py L181](../../../build/durable11/backend/app/api.py#L181) | `router.post('/workflows/{workflow_id}/runs', response_model=RunOut, status_code=201)` | `start(workflow_id: UUID, body: Start, response: Response)` |
| [build/durable11/backend/app/api.py L193](../../../build/durable11/backend/app/api.py#L193) | `router.get('/runs', response_model=Page[RunOut])` | `runs(status: RunState \| None=None, workflow_id: UUID \| None=None, search: Search='', date_from: datetime \| None=None, date_to: datetime \| None=None, limit: Limit=30, offset: Offset=0, db=DB)` |
| [build/durable11/backend/app/api.py L221](../../../build/durable11/backend/app/api.py#L221) | `router.get('/runs/{run_id}', response_model=RunOut)` | `run_detail(run_id: UUID, db=DB)` |
| [build/durable11/backend/app/api.py L226](../../../build/durable11/backend/app/api.py#L226) | `router.get('/runs/{run_id}/steps', response_model=Page[StepOut])` | `run_steps(run_id: UUID, limit: Limit=50, offset: Offset=0, db=DB)` |
| [build/durable11/backend/app/api.py L239](../../../build/durable11/backend/app/api.py#L239) | `router.get('/runs/{run_id}/attempts', response_model=Page[AttemptOut])` | `attempts(run_id: UUID, limit: Limit=50, offset: Offset=0, db=DB)` |
| [build/durable11/backend/app/api.py L252](../../../build/durable11/backend/app/api.py#L252) | `router.get('/runs/{run_id}/events', response_model=Page[EventOut])` | `run_events(run_id: UUID, limit: Limit=50, offset: Offset=0, db=DB)` |
| [build/durable11/backend/app/api.py L265](../../../build/durable11/backend/app/api.py#L265) | `router.get('/runs/{run_id}/timeline', response_model=Timeline)` | `timeline(run_id: UUID, limit: Limit=50, offset: Offset=0, db=DB)` |
| [build/durable11/backend/app/api.py L282](../../../build/durable11/backend/app/api.py#L282) | `router.post('/runs/{run_id}/cancel', response_model=RunOut)` | `cancel(run_id: UUID)` |
| [build/durable11/backend/app/api.py L287](../../../build/durable11/backend/app/api.py#L287) | `router.post('/runs/{run_id}/pause', response_model=RunOut)` | `pause(run_id: UUID)` |
| [build/durable11/backend/app/api.py L292](../../../build/durable11/backend/app/api.py#L292) | `router.post('/runs/{run_id}/resume', response_model=RunOut)` | `resume(run_id: UUID)` |
| [build/durable11/backend/app/api.py L297](../../../build/durable11/backend/app/api.py#L297) | `router.post('/runs/{run_id}/retry', response_model=RunOut)` | `retry(run_id: UUID)` |
| [build/durable11/backend/app/api.py L302](../../../build/durable11/backend/app/api.py#L302) | `router.post('/runs/{run_id}/steps/{step_execution_id}/retry', response_model=RunOut)` | `retry_step(run_id: UUID, step_execution_id: UUID)` |
| [build/durable11/backend/app/api.py L307](../../../build/durable11/backend/app/api.py#L307) | `router.get('/tasks/registry', response_model=list[TaskInfo])` | `registered()` |
| [build/durable11/backend/app/api.py L319](../../../build/durable11/backend/app/api.py#L319) | `router.get('/tasks', response_model=Page[StepOut])` | `tasks(status: StepState \| None=None, limit: Limit=30, offset: Offset=0, db=DB)` |
| [build/durable11/backend/app/api.py L331](../../../build/durable11/backend/app/api.py#L331) | `router.get('/tasks/{task_execution_id}', response_model=StepOut)` | `task(task_execution_id: UUID, db=DB)` |
| [build/durable11/backend/app/api.py L336](../../../build/durable11/backend/app/api.py#L336) | `router.get('/tasks/{task_execution_id}/attempts', response_model=Page[AttemptOut])` | `task_attempts(task_execution_id: UUID, limit: Limit=50, offset: Offset=0, db=DB)` |
| [build/durable11/backend/app/api.py L351](../../../build/durable11/backend/app/api.py#L351) | `router.get('/events', response_model=Page[EventOut])` | `events(event_type: Annotated[str \| None, Query(max_length=80)]=None, workflow_run_id: UUID \| None=None, date_from: datetime \| None=None, date_to: datetime \| None=None, limit: Limit=50, offset: Offset=0, db=DB)` |

---

[Handbook](../README.md) · [Previous](../appendices/J-UI-BINDINGS.md)

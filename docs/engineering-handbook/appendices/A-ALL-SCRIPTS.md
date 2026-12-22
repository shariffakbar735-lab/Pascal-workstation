# A All Scripts

[Handbook](../README.md) · [Previous](../33-VERIFICATION-AND-LIMITATIONS.md) · [Next](../appendices/B-ALL-IMPORTANT-COMMANDS.md)

[SOURCE VERIFIED] Inventory of first-party runnable entries, browser script modules, service/build recipes and all test files, including imported helpers. No first-party PowerShell, batch, shell or Actions workflow appeared in the editable inventory. SQL upgrades are Python routines, not a standalone migration executable. See chapters 19 and 31 for libraries, all direct consumers and configuration. The external service and generated, vendored and frozen trees are excluded from this count.

[INFERRED] Commands below describe how to reach an entry, including the owning harness for imported modules. Run from the root with the development venv active and PYTHONPATH set to the root unless noted. Set $browser to a Chromium executable, $assets and $editorStage to reviewed editor directories, $previous and $current to matching test artifacts, $durablePython to the separate service interpreter. Use isolated profiles and inspect the environment appendix before running any check. A harness launch does not guarantee execution of every conditional branch. Do not run this catalogue as a script. Safety codes are defined in appendix B.


## PASCAL-Worker.spec

[SOURCE VERIFIED] PyInstaller Python · PASCAL-Worker · build packaging and release · [PASCAL-Worker.spec L1](../../../PASCAL-Worker.spec#L1)

- Parameters — `No direct parameters identified. Host or runner supplies context.`
- Dependencies — host and standard library. Inspect the owning entry for effects.
- Source landmarks in declaration order — —

[INFERRED] OS · Resolve declared inputs and imports. Follow front-to-back source anchors below. Uses staged files, then generates or exercises a distribution. Check output files, logs and exit status. Installer verification changes Windows registration and removes test installations.

```powershell
python -m PyInstaller --noconfirm PASCAL-Worker.spec
```


## PASCAL.spec

[SOURCE VERIFIED] PyInstaller Python · PASCAL · build packaging and release · [PASCAL.spec L1](../../../PASCAL.spec#L1)

- Parameters — `No direct parameters identified. Host or runner supplies context.`
- Dependencies beyond stdlib — PyInstaller. Review for vault.
- Source landmarks in declaration order — —

[INFERRED] OS · Resolve declared inputs and imports. Follow front-to-back source anchors below. Uses staged files, then generates or exercises a distribution. Check output files, logs and exit status. Installer verification changes Windows registration and removes test installations.

```powershell
python -m PyInstaller --noconfirm PASCAL.spec
```


## command.py

[SOURCE VERIFIED] Python · command · core execution engine · [command.py L3](../../../command.py#L3)

- Parameters — `CLI parser and subcommands in chapter 21. Also gui --browser.`
- Dependencies beyond stdlib — pascal. Review the caller for side effects.
- Source landmarks in declaration order — —

[INFERRED] DSW · Resolve declared inputs and imports. Follow front-to-back source anchors below. Pass arguments to the selected entry. Inspect stdout, application window or generated package and check process exit.

```powershell
python command.py help
```


## examples/ai_project/run.py

[SOURCE VERIFIED] Python · Use the PASCAL CLI contract. No provider credentials or private PASCAL imports. · [examples/ai_project/run.py L66](../../../examples/ai_project/run.py#L66)

- Parameters — `parser.add_argument('project', help='Project ID from pascal projects list') · parser.add_argument('action', choices=['library', 'save', 'evaluate', 'trace']) · parser.add_argument('--cli', default='pascal') · parser.add_argument('--file', type=Path, default=Path(__file__).with_name('retrieval.json')) · parser.add_argument('--previous', type=int, default=0) · parser.add_argument('--version', type=int) · parser.add_argument('--case', type=int, default=1) · parser.add_argument('--approval-id', help='Previously reviewed single-use decision')`
- Dependencies beyond stdlib — —. Review for process.
- Source landmarks in declaration order — [examples/ai_project/run.py L9](../../../examples/ai_project/run.py#L9) main

[INFERRED] DSW · Resolve declared inputs and imports. Follow front-to-back source anchors below. Pass arguments to the selected entry. Inspect stdout, application window or generated package and check process exit.

```powershell
python examples/ai_project/run.py "$projectId" library
```


## packaging/editor/build.mjs

[SOURCE VERIFIED] Node ESM · build · build packaging and release · [packaging/editor/build.mjs L1](../../../packaging/editor/build.mjs#L1)

- Parameters — `Destination folder in argv[2]`
- Dependencies beyond stdlib — Host toolchain and imported resources. Review the caller for side effects.
- Source landmarks in declaration order — —

[INFERRED] OS · Resolve declared inputs and imports. Follow front-to-back source anchors below. From packaging/editor, bundle local code and write generated assets and notices to the destination.

```powershell
node build.mjs "$editorStage"
```


## packaging/editor/editor.js

[SOURCE VERIFIED] Browser JavaScript · editor · build packaging and release · [packaging/editor/editor.js L1](../../../packaging/editor/editor.js#L1)

- Parameters — `No direct parameters identified. Host or runner supplies context.`
- Dependencies beyond stdlib — Host toolchain and imported resources. Review the caller for side effects.
- Source landmarks in declaration order — [packaging/editor/editor.js L36](../../../packaging/editor/editor.js#L36) parserHints, [packaging/editor/editor.js L43](../../../packaging/editor/editor.js#L43) options, [packaging/editor/editor.js L47](../../../packaging/editor/editor.js#L47) create

[INFERRED] OS · Resolve declared inputs and imports. Follow front-to-back source anchors below. From packaging/editor, bundle local code and write generated assets and notices to the destination.

```powershell
node build.mjs "$editorStage"
```


## packaging/entry.py

[SOURCE VERIFIED] Python · Both packaged programs use the same bundled modules and assets. · [packaging/entry.py L1](../../../packaging/entry.py#L1)

- Parameters — `CLI parser and subcommands in chapter 21. Also gui --browser.`
- Dependencies beyond stdlib — pascal. Review the caller for side effects.
- Source landmarks in declaration order — —

[INFERRED] OS · Resolve declared inputs and imports. Follow front-to-back source anchors below. Uses staged files, then generates or exercises a distribution. Check output files, logs and exit status. Installer verification changes Windows registration and removes test installations.

```powershell
python -m PyInstaller --noconfirm PASCAL.spec
```


## packaging/pascal-worker.service

[SOURCE VERIFIED] systemd user unit · pascal-worker · build packaging and release · [packaging/pascal-worker.service L8](../../../packaging/pascal-worker.service#L8)

- Parameters — `No direct parameters identified. Host or runner supplies context.`
- Dependencies beyond stdlib — Host toolchain and imported resources. Review the caller for side effects.
- Source landmarks in declaration order — [packaging/pascal-worker.service](../../../packaging/pascal-worker.service)

[INFERRED] OS · Resolve declared inputs and imports. Follow front-to-back source anchors below. Linux only. The user service runs the installed worker. The example checks service state without enabling it.

```bash
systemctl --user status pascal-worker.service
```


## packaging/plugin_sdk.py

[SOURCE VERIFIED] Python · Build the standalone developer kit, including only approved example sources. · [packaging/plugin_sdk.py L22](../../../packaging/plugin_sdk.py#L22)

- Parameters — `No direct parameters identified. Host or runner supplies context.`
- Dependencies beyond stdlib — pascal_sdk. Review for write.
- Source landmarks in declaration order — [packaging/plugin_sdk.py L15](../../../packaging/plugin_sdk.py#L15) main

[INFERRED] OS · Resolve declared inputs and imports. Follow front-to-back source anchors below. Uses staged files, then generates or exercises a distribution. Check output files, logs and exit status. Installer verification changes Windows registration and removes test installations.

```powershell
python packaging/plugin_sdk.py
```


## packaging/portable.py

[SOURCE VERIFIED] Python · Assemble and integrity-check the Windows portable distribution. · [packaging/portable.py L83](../../../packaging/portable.py#L83)

- Parameters — `No direct parameters identified. Host or runner supplies context.`
- Dependencies beyond stdlib — packaging. Review for write.
- Source landmarks in declaration order — [packaging/portable.py L17](../../../packaging/portable.py#L17) license_files, [packaging/portable.py L63](../../../packaging/portable.py#L63) main

[INFERRED] OS · Resolve declared inputs and imports. Follow front-to-back source anchors below. Uses staged files, then generates or exercises a distribution. Check output files, logs and exit status. Installer verification changes Windows registration and removes test installations.

```powershell
python packaging/portable.py
```


## packaging/windows/build.py

[SOURCE VERIFIED] Python · Package the verified portable payload without modifying it. · [packaging/windows/build.py L55](../../../packaging/windows/build.py#L55)

- Parameters — `No direct parameters identified. Host or runner supplies context.`
- Dependencies beyond stdlib — —. Review for process.
- Source landmarks in declaration order — [packaging/windows/build.py L21](../../../packaging/windows/build.py#L21) digest, [packaging/windows/build.py L26](../../../packaging/windows/build.py#L26) build

[INFERRED] OS · Resolve declared inputs and imports. Follow front-to-back source anchors below. Uses staged files, then generates or exercises a distribution. Check output files, logs and exit status. Installer verification changes Windows registration and removes test installations.

```powershell
python packaging/windows/build.py
```


## packaging/windows/verify.py

[SOURCE VERIFIED] Python · Exercise a real clean per-user installation. Refuse existing installs and shortcuts. · [packaging/windows/verify.py L242](../../../packaging/windows/verify.py#L242)

- Parameters — `No direct parameters identified. Host or runner supplies context.`
- Dependencies beyond stdlib — build, playwright, psutil, windows_package_smoke. Review for write, process, network.
- Source landmarks in declaration order — [packaging/windows/verify.py L31](../../../packaging/windows/verify.py#L31) powershell, [packaging/windows/verify.py L45](../../../packaging/windows/verify.py#L45) link, [packaging/windows/verify.py L55](../../../packaging/windows/verify.py#L55) registration, [packaging/windows/verify.py L66](../../../packaging/windows/verify.py#L66) setup, [packaging/windows/verify.py L71](../../../packaging/windows/verify.py#L71) verify, [packaging/windows/verify.py L98](../../../packaging/windows/verify.py#L98) uninstall, [packaging/windows/verify.py L126](../../../packaging/windows/verify.py#L126) launch, [packaging/windows/verify.py L187](../../../packaging/windows/verify.py#L187) main

[INFERRED] OSD · Resolve declared inputs and imports. Follow front-to-back source anchors below. Uses staged files, then generates or exercises a distribution. Check output files, logs and exit status. Installer verification changes Windows registration and removes test installations.

```powershell
python packaging/windows/verify.py
```


## packaging/windows/workstation.iss

[SOURCE VERIFIED] Inno Setup · Define base workstation surface · [packaging/windows/workstation.iss L1](../../../packaging/windows/workstation.iss#L1)

- Parameters — `Inno defines Release, Payload and Destination supplied by build.py`
- Dependencies beyond stdlib — Host toolchain and imported resources. Review the caller for side effects.
- Source landmarks in declaration order — [packaging/windows/workstation.iss](../../../packaging/windows/workstation.iss)

[INFERRED] OS · Resolve declared inputs and imports. Follow front-to-back source anchors below. Uses staged files, then generates or exercises a distribution. Check output files, logs and exit status. Installer verification changes Windows registration and removes test installations.

```powershell
python packaging/windows/build.py
```


## packaging/worker_entry.py

[SOURCE VERIFIED] Python · Standalone worker console. · [packaging/worker_entry.py L5](../../../packaging/worker_entry.py#L5)

- Parameters — `--version, enroll --name, finish, run --backoff, status, forget, map PROJECT PATH, unmap PROJECT, allow [--project ID] [--principal ID] [operations…]. See worker.py parser.`
- Dependencies beyond stdlib — pascal. Review the caller for side effects.
- Source landmarks in declaration order — —

[INFERRED] OS · Resolve declared inputs and imports. Follow front-to-back source anchors below. Uses staged files, then generates or exercises a distribution. Check output files, logs and exit status. Installer verification changes Windows registration and removes test installations.

```powershell
python -m PyInstaller --noconfirm PASCAL-Worker.spec
```


## packaging/workers.py

[SOURCE VERIFIED] Python · Build and verify the separate source and native headless worker archives. · [packaging/workers.py L27](../../../packaging/workers.py#L27)

- Parameters — `No direct parameters identified. Host or runner supplies context.`
- Dependencies beyond stdlib — PyInstaller, portable. Review for write.
- Source landmarks in declaration order — [packaging/workers.py L49](../../../packaging/workers.py#L49) sources, [packaging/workers.py L53](../../../packaging/workers.py#L53) linux, [packaging/workers.py L97](../../../packaging/workers.py#L97) windows

[INFERRED] OS · Resolve declared inputs and imports. Follow front-to-back source anchors below. Uses staged files, then generates or exercises a distribution. Check output files, logs and exit status. Installer verification changes Windows registration and removes test installations.

```powershell
python packaging/workers.py
```


## pascal/__main__.py

[SOURCE VERIFIED] Python · main · core execution engine · [pascal/__main__.py L1](../../../pascal/__main__.py#L1)

- Parameters — `CLI parser and subcommands in chapter 21. Also gui --browser.`
- Dependencies — host and standard library. Inspect the owning entry for effects.
- Source landmarks in declaration order — —

[INFERRED] DSW · Resolve declared inputs and imports. Follow front-to-back source anchors below. Pass arguments to the selected entry. Inspect stdout, application window or generated package and check process exit.

```powershell
python -m pascal help
```


## pascal/adapters/node_debug.cjs

[SOURCE VERIFIED] Node CommonJS · node debug · development workbench · [pascal/adapters/node_debug.cjs L1](../../../pascal/adapters/node_debug.cjs#L1)

- Parameters — `Source filename and encoded debugger configuration supplied by dev_debug`
- Dependencies beyond stdlib — Host toolchain and imported resources. Review the caller for side effects.
- Source landmarks in declaration order — [pascal/adapters/node_debug.cjs L29](../../../pascal/adapters/node_debug.cjs#L29) post, [pascal/adapters/node_debug.cjs L37](../../../pascal/adapters/node_debug.cjs#L37) here, [pascal/adapters/node_debug.cjs L91](../../../pascal/adapters/node_debug.cjs#L91) start, [pascal/adapters/node_debug.cjs L98](../../../pascal/adapters/node_debug.cjs#L98) read

[INFERRED] DSW · Resolve declared inputs and imports. Follow front-to-back source anchors below. Launched by dev_debug with breakpoints. Executes project code and emits debugger events. Use the owning test harness.

```powershell
python -m unittest discover -s tests -p test_development.py -v
```


## pascal/adapters/python_debug.py

[SOURCE VERIFIED] Python · Child-side Python debugger. No expression evaluation or network listener. · [pascal/adapters/python_debug.py L105](../../../pascal/adapters/python_debug.py#L105)

- Parameters — `Source filename and encoded debugger configuration supplied by dev_debug`
- Dependencies beyond stdlib — —. Review for concurrency.
- Source landmarks in declaration order — [pascal/adapters/python_debug.py L19](../../../pascal/adapters/python_debug.py#L19) input_loop, [pascal/adapters/python_debug.py L27](../../../pascal/adapters/python_debug.py#L27) value, [pascal/adapters/python_debug.py L41](../../../pascal/adapters/python_debug.py#L41) Debugger, [pascal/adapters/python_debug.py L42](../../../pascal/adapters/python_debug.py#L42) dispatch_line, [pascal/adapters/python_debug.py L48](../../../pascal/adapters/python_debug.py#L48) user_line

[INFERRED] DSW · Resolve declared inputs and imports. Follow front-to-back source anchors below. Launched by dev_debug with breakpoints. Executes project code and emits debugger events. Use the owning test harness.

```powershell
python -m unittest discover -s tests -p test_development.py -v
```


## pascal/cli.py

[SOURCE VERIFIED] Python · Parse arguments, enter scoped invocation, register built-ins · [pascal/cli.py L1](../../../pascal/cli.py#L1)

- Parameters — `CLI parser and subcommands in chapter 21. Also gui --browser.`
- Dependencies beyond stdlib — —. Review for SQL, write, network, concurrency.
- Source landmarks in declaration order — [pascal/cli.py L110](../../../pascal/cli.py#L110) _review, [pascal/cli.py L140](../../../pascal/cli.py#L140) _import, [pascal/cli.py L181](../../../pascal/cli.py#L181) replace, [pascal/cli.py L202](../../../pascal/cli.py#L202) _runs, [pascal/cli.py L251](../../../pascal/cli.py#L251) invoke, [pascal/cli.py L409](../../../pascal/cli.py#L409) console_line, [pascal/cli.py L427](../../../pascal/cli.py#L427) main

[INFERRED] DSW · Resolve declared inputs and imports. Follow front-to-back source anchors below. Pass arguments to the selected entry. Inspect stdout, application window or generated package and check process exit.

```powershell
python -m pascal help
```


## pascal/ui/agents.js

[SOURCE VERIFIED] Browser JavaScript · Render agents workspace and controls · [pascal/ui/agents.js L1](../../../pascal/ui/agents.js#L1)

- Parameters — `No direct parameters identified. Host or runner supplies context.`
- Dependencies beyond stdlib — Host toolchain and imported resources. Review for DOM, bridge.
- Source landmarks in declaration order — [pascal/ui/agents.js L5](../../../pascal/ui/agents.js#L5) agentRPC, [pascal/ui/agents.js L6](../../../pascal/ui/agents.js#L6) graphRPC, [pascal/ui/agents.js L7](../../../pascal/ui/agents.js#L7) scopeLabel, [pascal/ui/agents.js L8](../../../pascal/ui/agents.js#L8) agentButton, [pascal/ui/agents.js L19](../../../pascal/ui/agents.js#L19) agentClick, [pascal/ui/agents.js L22](../../../pascal/ui/agents.js#L22) agentChecks

[INFERRED] DSW · Resolve declared inputs and imports. Follow front-to-back source anchors below. Loaded by the HTML shell. Register functions or events, update the DOM on interaction and route actions to the host. See appendix J.

```powershell
python -m pascal gui
```


## pascal/ui/app.js

[SOURCE VERIFIED] Browser JavaScript · Own desktop client state and RPC · [pascal/ui/app.js L933](../../../pascal/ui/app.js#L933)

- Parameters — `No direct parameters identified. Host or runner supplies context.`
- Dependencies beyond stdlib — Host toolchain and imported resources. Review for write, DOM, bridge.
- Source landmarks in declaration order — [pascal/ui/app.js L4](../../../pascal/ui/app.js#L4) esc, [pascal/ui/app.js L9](../../../pascal/ui/app.js#L9) pretty, [pascal/ui/app.js L10](../../../pascal/ui/app.js#L10) sizeGb, [pascal/ui/app.js L11](../../../pascal/ui/app.js#L11) timeOf, [pascal/ui/app.js L81](../../../pascal/ui/app.js#L81) mark, [pascal/ui/app.js L84](../../../pascal/ui/app.js#L84) parentOf

[INFERRED] DSW · Resolve declared inputs and imports. Follow front-to-back source anchors below. Loaded by the HTML shell. Register functions or events, update the DOM on interaction and route actions to the host. See appendix J.

```powershell
python -m pascal gui
```


## pascal/ui/development.js

[SOURCE VERIFIED] Browser JavaScript · Render development workspace and controls · [pascal/ui/development.js L1](../../../pascal/ui/development.js#L1)

- Parameters — `No direct parameters identified. Host or runner supplies context.`
- Dependencies beyond stdlib — Host toolchain and imported resources. Review for write, network, DOM, bridge.
- Source landmarks in declaration order — [pascal/ui/development.js L3](../../../pascal/ui/development.js#L3) clearWorkspaceCache, [pascal/ui/development.js L16](../../../pascal/ui/development.js#L16) devPage, [pascal/ui/development.js L17](../../../pascal/ui/development.js#L17) view, [pascal/ui/development.js L20](../../../pascal/ui/development.js#L20) b, [pascal/ui/development.js L30](../../../pascal/ui/development.js#L30) note, [pascal/ui/development.js L31](../../../pascal/ui/development.js#L31) box

[INFERRED] DSW · Resolve declared inputs and imports. Follow front-to-back source anchors below. Loaded by the HTML shell. Register functions or events, update the DOM on interaction and route actions to the host. See appendix J.

```powershell
python -m pascal gui
```


## pascal/ui/extensions.js

[SOURCE VERIFIED] Browser JavaScript · Render extensions workspace and controls · [pascal/ui/extensions.js L1](../../../pascal/ui/extensions.js#L1)

- Parameters — `No direct parameters identified. Host or runner supplies context.`
- Dependencies beyond stdlib — Host toolchain and imported resources. Review for DOM, bridge.
- Source landmarks in declaration order — [pascal/ui/extensions.js L3](../../../pascal/ui/extensions.js#L3) syncExtensionNav, [pascal/ui/extensions.js L16](../../../pascal/ui/extensions.js#L16) extensionPanel, [pascal/ui/extensions.js L23](../../../pascal/ui/extensions.js#L23) extensionPage, [pascal/ui/extensions.js L36](../../../pascal/ui/extensions.js#L36) remember, [pascal/ui/extensions.js L40](../../../pascal/ui/extensions.js#L40) message, [pascal/ui/extensions.js L41](../../../pascal/ui/extensions.js#L41) load

[INFERRED] DSW · Resolve declared inputs and imports. Follow front-to-back source anchors below. Loaded by the HTML shell. Register functions or events, update the DOM on interaction and route actions to the host. See appendix J.

```powershell
python -m pascal gui
```


## pascal/ui/guide.js

[SOURCE VERIFIED] Browser JavaScript · Present guided setup · [pascal/ui/guide.js L1](../../../pascal/ui/guide.js#L1)

- Parameters — `No direct parameters identified. Host or runner supplies context.`
- Dependencies beyond stdlib — Host toolchain and imported resources. Review for network, DOM.
- Source landmarks in declaration order — [pascal/ui/guide.js L221](../../../pascal/ui/guide.js#L221) contextHelp, [pascal/ui/guide.js L227](../../../pascal/ui/guide.js#L227) showHelp, [pascal/ui/guide.js L232](../../../pascal/ui/guide.js#L232) guidePage, [pascal/ui/guide.js L246](../../../pascal/ui/guide.js#L246) select, [pascal/ui/guide.js L259](../../../pascal/ui/guide.js#L259) filter

[INFERRED] DSW · Resolve declared inputs and imports. Follow front-to-back source anchors below. Loaded by the HTML shell. Register functions or events, update the DOM on interaction and route actions to the host. See appendix J.

```powershell
python -m pascal gui
```


## pascal/ui/icons.js

[SOURCE VERIFIED] Browser JavaScript · Render icon families · [pascal/ui/icons.js L1](../../../pascal/ui/icons.js#L1)

- Parameters — `No direct parameters identified. Host or runner supplies context.`
- Dependencies beyond stdlib — Host toolchain and imported resources. Review the caller for side effects.
- Source landmarks in declaration order — [pascal/ui/icons.js L73](../../../pascal/ui/icons.js#L73) icon

[INFERRED] DSW · Resolve declared inputs and imports. Follow front-to-back source anchors below. Loaded by the HTML shell. Register functions or events, update the DOM on interaction and route actions to the host. See appendix J.

```powershell
python -m pascal gui
```


## pascal/ui/infrastructure.js

[SOURCE VERIFIED] Browser JavaScript · Render infrastructure workspace and controls · [pascal/ui/infrastructure.js L1](../../../pascal/ui/infrastructure.js#L1)

- Parameters — `No direct parameters identified. Host or runner supplies context.`
- Dependencies beyond stdlib — Host toolchain and imported resources. Review for DOM, bridge.
- Source landmarks in declaration order — [pascal/ui/infrastructure.js L15](../../../pascal/ui/infrastructure.js#L15) infrastructurePage, [pascal/ui/infrastructure.js L18](../../../pascal/ui/infrastructure.js#L18) q, [pascal/ui/infrastructure.js L20](../../../pascal/ui/infrastructure.js#L20) button, [pascal/ui/infrastructure.js L30](../../../pascal/ui/infrastructure.js#L30) box, [pascal/ui/infrastructure.js L31](../../../pascal/ui/infrastructure.js#L31) note, [pascal/ui/infrastructure.js L32](../../../pascal/ui/infrastructure.js#L32) bar

[INFERRED] DSW · Resolve declared inputs and imports. Follow front-to-back source anchors below. Loaded by the HTML shell. Register functions or events, update the DOM on interaction and route actions to the host. See appendix J.

```powershell
python -m pascal gui
```


## pascal/ui/intelligence.js

[SOURCE VERIFIED] Browser JavaScript · Display AI engineering and operational controls · [pascal/ui/intelligence.js L1](../../../pascal/ui/intelligence.js#L1)

- Parameters — `No direct parameters identified. Host or runner supplies context.`
- Dependencies beyond stdlib — Host toolchain and imported resources. Review for write, DOM, bridge.
- Source landmarks in declaration order — [pascal/ui/intelligence.js L2](../../../pascal/ui/intelligence.js#L2) intelligenceButton, [pascal/ui/intelligence.js L19](../../../pascal/ui/intelligence.js#L19) intelRun, [pascal/ui/intelligence.js L20](../../../pascal/ui/intelligence.js#L20) intelPanel, [pascal/ui/intelligence.js L22](../../../pascal/ui/intelligence.js#L22) intelBar, [pascal/ui/intelligence.js L23](../../../pascal/ui/intelligence.js#L23) intelDetails, [pascal/ui/intelligence.js L25](../../../pascal/ui/intelligence.js#L25) intelFrame

[INFERRED] DSW · Resolve declared inputs and imports. Follow front-to-back source anchors below. Loaded by the HTML shell. Register functions or events, update the DOM on interaction and route actions to the host. See appendix J.

```powershell
python -m pascal gui
```


## pascal/ui/interface.js

[SOURCE VERIFIED] Browser JavaScript · Apply layout preferences and keyboard navigation · [pascal/ui/interface.js L1](../../../pascal/ui/interface.js#L1)

- Parameters — `No direct parameters identified. Host or runner supplies context.`
- Dependencies beyond stdlib — Host toolchain and imported resources. Review for write, DOM, bridge.
- Source landmarks in declaration order — [pascal/ui/interface.js L59](../../../pascal/ui/interface.js#L59) advanced, [pascal/ui/interface.js L60](../../../pascal/ui/interface.js#L60) modern, [pascal/ui/interface.js L68](../../../pascal/ui/interface.js#L68) groupPages, [pascal/ui/interface.js L73](../../../pascal/ui/interface.js#L73) resetTree, [pascal/ui/interface.js L78](../../../pascal/ui/interface.js#L78) sideLink, [pascal/ui/interface.js L87](../../../pascal/ui/interface.js#L87) drawTree

[INFERRED] DSW · Resolve declared inputs and imports. Follow front-to-back source anchors below. Loaded by the HTML shell. Register functions or events, update the DOM on interaction and route actions to the host. See appendix J.

```powershell
python -m pascal gui
```


## pascal/ui/knowledge.js

[SOURCE VERIFIED] Browser JavaScript · Render knowledge workspace and controls · [pascal/ui/knowledge.js L1](../../../pascal/ui/knowledge.js#L1)

- Parameters — `No direct parameters identified. Host or runner supplies context.`
- Dependencies beyond stdlib — Host toolchain and imported resources. Review for DOM, bridge.
- Source landmarks in declaration order — [pascal/ui/knowledge.js L3](../../../pascal/ui/knowledge.js#L3) knowledgeRPC, [pascal/ui/knowledge.js L4](../../../pascal/ui/knowledge.js#L4) knowledgeRun, [pascal/ui/knowledge.js L5](../../../pascal/ui/knowledge.js#L5) kbDate, [pascal/ui/knowledge.js L6](../../../pascal/ui/knowledge.js#L6) kbButton, [pascal/ui/knowledge.js L16](../../../pascal/ui/knowledge.js#L16) kbActions, [pascal/ui/knowledge.js L17](../../../pascal/ui/knowledge.js#L17) kbBlock

[INFERRED] DSW · Resolve declared inputs and imports. Follow front-to-back source anchors below. Loaded by the HTML shell. Register functions or events, update the DOM on interaction and route actions to the host. See appendix J.

```powershell
python -m pascal gui
```


## pascal/ui/laboratory.js

[SOURCE VERIFIED] Browser JavaScript · Render laboratory workspace and controls · [pascal/ui/laboratory.js L1](../../../pascal/ui/laboratory.js#L1)

- Parameters — `No direct parameters identified. Host or runner supplies context.`
- Dependencies beyond stdlib — Host toolchain and imported resources. Review for write, DOM, bridge.
- Source landmarks in declaration order — [pascal/ui/laboratory.js L3](../../../pascal/ui/laboratory.js#L3) labPage, [pascal/ui/laboratory.js L7](../../../pascal/ui/laboratory.js#L7) button, [pascal/ui/laboratory.js L10](../../../pascal/ui/laboratory.js#L10) run, [pascal/ui/laboratory.js L12](../../../pascal/ui/laboratory.js#L12) machine, [pascal/ui/laboratory.js L24](../../../pascal/ui/laboratory.js#L24) remember, [pascal/ui/laboratory.js L32](../../../pascal/ui/laboratory.js#L32) placeholder

[INFERRED] DSW · Resolve declared inputs and imports. Follow front-to-back source anchors below. Loaded by the HTML shell. Register functions or events, update the DOM on interaction and route actions to the host. See appendix J.

```powershell
python -m pascal gui
```


## pascal/ui/machines.js

[SOURCE VERIFIED] Browser JavaScript · Render machines workspace and controls · [pascal/ui/machines.js L1](../../../pascal/ui/machines.js#L1)

- Parameters — `No direct parameters identified. Host or runner supplies context.`
- Dependencies beyond stdlib — Host toolchain and imported resources. Review for network, DOM, bridge.
- Source landmarks in declaration order — [pascal/ui/machines.js L2](../../../pascal/ui/machines.js#L2) machinesRPC, [pascal/ui/machines.js L3](../../../pascal/ui/machines.js#L3) machineButton, [pascal/ui/machines.js L13](../../../pascal/ui/machines.js#L13) machinePage, [pascal/ui/machines.js L36](../../../pascal/ui/machines.js#L36) until, [pascal/ui/machines.js L37](../../../pascal/ui/machines.js#L37) controller, [pascal/ui/machines.js L62](../../../pascal/ui/machines.js#L62) enrollment

[INFERRED] DSW · Resolve declared inputs and imports. Follow front-to-back source anchors below. Loaded by the HTML shell. Register functions or events, update the DOM on interaction and route actions to the host. See appendix J.

```powershell
python -m pascal gui
```


## pascal/ui/overview.js

[SOURCE VERIFIED] Browser JavaScript · Render workstation overview · [pascal/ui/overview.js L1](../../../pascal/ui/overview.js#L1)

- Parameters — `No direct parameters identified. Host or runner supplies context.`
- Dependencies beyond stdlib — Host toolchain and imported resources. Review for DOM, bridge.
- Source landmarks in declaration order — [pascal/ui/overview.js L4](../../../pascal/ui/overview.js#L4) meters, [pascal/ui/overview.js L17](../../../pascal/ui/overview.js#L17) renderLaunchers, [pascal/ui/overview.js L32](../../../pascal/ui/overview.js#L32) renderActivity, [pascal/ui/overview.js L53](../../../pascal/ui/overview.js#L53) stampOf, [pascal/ui/overview.js L54](../../../pascal/ui/overview.js#L54) syncHome, [pascal/ui/overview.js L69](../../../pascal/ui/overview.js#L69) home

[INFERRED] DSW · Resolve declared inputs and imports. Follow front-to-back source anchors below. Loaded by the HTML shell. Register functions or events, update the DOM on interaction and route actions to the host. See appendix J.

```powershell
python -m pascal gui
```


## pascal/ui/projects.js

[SOURCE VERIFIED] Browser JavaScript · Render projects workspace and controls · [pascal/ui/projects.js L1](../../../pascal/ui/projects.js#L1)

- Parameters — `No direct parameters identified. Host or runner supplies context.`
- Dependencies beyond stdlib — Host toolchain and imported resources. Review for network, DOM, bridge.
- Source landmarks in declaration order — [pascal/ui/projects.js L3](../../../pascal/ui/projects.js#L3) projectAction, [pascal/ui/projects.js L7](../../../pascal/ui/projects.js#L7) switchProject, [pascal/ui/projects.js L16](../../../pascal/ui/projects.js#L16) projectCommand, [pascal/ui/projects.js L30](../../../pascal/ui/projects.js#L30) projectPage, [pascal/ui/projects.js L82](../../../pascal/ui/projects.js#L82) loadProjects, [pascal/ui/projects.js L114](../../../pascal/ui/projects.js#L114) engineeringPage

[INFERRED] DSW · Resolve declared inputs and imports. Follow front-to-back source anchors below. Loaded by the HTML shell. Register functions or events, update the DOM on interaction and route actions to the host. See appendix J.

```powershell
python -m pascal gui
```


## pascal/ui/providers.js

[SOURCE VERIFIED] Browser JavaScript · Render providers workspace and controls · [pascal/ui/providers.js L1](../../../pascal/ui/providers.js#L1)

- Parameters — `No direct parameters identified. Host or runner supplies context.`
- Dependencies beyond stdlib — Host toolchain and imported resources. Review for DOM, bridge.
- Source landmarks in declaration order — [pascal/ui/providers.js L2](../../../pascal/ui/providers.js#L2) providerRPC, [pascal/ui/providers.js L3](../../../pascal/ui/providers.js#L3) providerPage, [pascal/ui/providers.js L12](../../../pascal/ui/providers.js#L12) q, [pascal/ui/providers.js L14](../../../pascal/ui/providers.js#L14) button, [pascal/ui/providers.js L17](../../../pascal/ui/providers.js#L17) hook, [pascal/ui/providers.js L18](../../../pascal/ui/providers.js#L18) reload

[INFERRED] DSW · Resolve declared inputs and imports. Follow front-to-back source anchors below. Loaded by the HTML shell. Register functions or events, update the DOM on interaction and route actions to the host. See appendix J.

```powershell
python -m pascal gui
```


## pascal/ui/security.js

[SOURCE VERIFIED] Browser JavaScript · Render security workspace and controls · [pascal/ui/security.js L1](../../../pascal/ui/security.js#L1)

- Parameters — `No direct parameters identified. Host or runner supplies context.`
- Dependencies beyond stdlib — Host toolchain and imported resources. Review for write, DOM, bridge.
- Source landmarks in declaration order — [pascal/ui/security.js L4](../../../pascal/ui/security.js#L4) securityPage, [pascal/ui/security.js L6](../../../pascal/ui/security.js#L6) buttons, [pascal/ui/security.js L7](../../../pascal/ui/security.js#L7) run, [pascal/ui/security.js L17](../../../pascal/ui/security.js#L17) reviewing, [pascal/ui/security.js L18](../../../pascal/ui/security.js#L18) active, [pascal/ui/security.js L20](../../../pascal/ui/security.js#L20) output

[INFERRED] DSW · Resolve declared inputs and imports. Follow front-to-back source anchors below. Loaded by the HTML shell. Register functions or events, update the DOM on interaction and route actions to the host. See appendix J.

```powershell
python -m pascal gui
```


## pascal/ui/studio.js

[SOURCE VERIFIED] Browser JavaScript · Render studio workspace and controls · [pascal/ui/studio.js L1](../../../pascal/ui/studio.js#L1)

- Parameters — `No direct parameters identified. Host or runner supplies context.`
- Dependencies beyond stdlib — Host toolchain and imported resources. Review for DOM, bridge.
- Source landmarks in declaration order — [pascal/ui/studio.js L2](../../../pascal/ui/studio.js#L2) studioPage, [pascal/ui/studio.js L3](../../../pascal/ui/studio.js#L3) q, [pascal/ui/studio.js L88](../../../pascal/ui/studio.js#L88) native, [pascal/ui/studio.js L94](../../../pascal/ui/studio.js#L94) layout, [pascal/ui/studio.js L103](../../../pascal/ui/studio.js#L103) replace, [pascal/ui/studio.js L110](../../../pascal/ui/studio.js#L110) refreshInfo

[INFERRED] DSW · Resolve declared inputs and imports. Follow front-to-back source anchors below. Loaded by the HTML shell. Register functions or events, update the DOM on interaction and route actions to the host. See appendix J.

```powershell
python -m pascal gui
```


## pascal/ui/workspaces.js

[SOURCE VERIFIED] Browser JavaScript · Assemble workspace renderers · [pascal/ui/workspaces.js L1](../../../pascal/ui/workspaces.js#L1)

- Parameters — `No direct parameters identified. Host or runner supplies context.`
- Dependencies beyond stdlib — Host toolchain and imported resources. Review for write, DOM, bridge.
- Source landmarks in declaration order — [pascal/ui/workspaces.js L4](../../../pascal/ui/workspaces.js#L4) setPage, [pascal/ui/workspaces.js L7](../../../pascal/ui/workspaces.js#L7) label, [pascal/ui/workspaces.js L17](../../../pascal/ui/workspaces.js#L17) opts, [pascal/ui/workspaces.js L31](../../../pascal/ui/workspaces.js#L31) sel, [pascal/ui/workspaces.js L34](../../../pascal/ui/workspaces.js#L34) inp, [pascal/ui/workspaces.js L47](../../../pascal/ui/workspaces.js#L47) area

[INFERRED] DSW · Resolve declared inputs and imports. Follow front-to-back source anchors below. Loaded by the HTML shell. Register functions or events, update the DOM on interaction and route actions to the host. See appendix J.

```powershell
python -m pascal gui
```


## pascal/worker.py

[SOURCE VERIFIED] Python · Headless outbound worker. All tasks execute through engine.execute_prepared. · [pascal/worker.py L626](../../../pascal/worker.py#L626)

- Parameters — `--version, enroll --name, finish, run --backoff, status, forget, map PROJECT PATH, unmap PROJECT, allow [--project ID] [--principal ID] [operations…]. See worker.py parser.`
- Dependencies beyond stdlib — psutil. Review for SQL, write, network, concurrency.
- Source landmarks in declaration order — [pascal/worker.py L36](../../../pascal/worker.py#L36) read, [pascal/worker.py L41](../../../pascal/worker.py#L41) save, [pascal/worker.py L45](../../../pascal/worker.py#L45) enrollment, [pascal/worker.py L82](../../../pascal/worker.py#L82) finish, [pascal/worker.py L109](../../../pascal/worker.py#L109) mapping, [pascal/worker.py L129](../../../pascal/worker.py#L129) unmap, [pascal/worker.py L141](../../../pascal/worker.py#L141) grant, [pascal/worker.py L157](../../../pascal/worker.py#L157) rights, [pascal/worker.py L181](../../../pascal/worker.py#L181) check

[INFERRED] DSW · Resolve declared inputs and imports. Follow front-to-back source anchors below. Pass arguments to the selected entry. Inspect stdout, application window or generated package and check process exit.

```powershell
python -m pascal.worker --version
```


## pascal_sdk/__main__.py

[SOURCE VERIFIED] Python · Offline SDK commands. Private key material never enters the package. · [pascal_sdk/__main__.py L107](../../../pascal_sdk/__main__.py#L107)

- Parameters — `templates, new TEMPLATE DIR, check FILE, test FILE TOOL TEXT, build INPUT OUTPUT, keygen PATH, sign FILE KEY OUTPUT, index OUTPUT FILES, run FILE CLI TOOL TEXT`
- Dependencies beyond stdlib — cryptography. Review for write, process.
- Source landmarks in declaration order — [pascal_sdk/__main__.py L13](../../../pascal_sdk/__main__.py#L13) write, [pascal_sdk/__main__.py L18](../../../pascal_sdk/__main__.py#L18) main

[INFERRED] DSW · Resolve declared inputs and imports. Follow front-to-back source anchors below. Pass arguments to the selected entry. Inspect stdout, application window or generated package and check process exit.

```powershell
python -m pascal_sdk templates
```


## pascal_sdk/author_example.py

[SOURCE VERIFIED] Python · Run as python -m pascal_sdk.author_example from an installed SDK. · [pascal_sdk/author_example.py L28](../../../pascal_sdk/author_example.py#L28)

- Parameters — `No direct parameters identified. Host or runner supplies context.`
- Dependencies beyond stdlib — pascal_sdk. Review for write.
- Source landmarks in declaration order — [pascal_sdk/author_example.py L8](../../../pascal_sdk/author_example.py#L8) example

[INFERRED] DSW · Resolve declared inputs and imports. Follow front-to-back source anchors below. Pass arguments to the selected entry. Inspect stdout, application window or generated package and check process exit.

```powershell
python pascal_sdk/author_example.py
```


## tests/agent_smoke.py

[SOURCE VERIFIED] Python · Shared source-browser and native WebView2 agent checks, on disposable data. · [tests/agent_smoke.py L1](../../../tests/agent_smoke.py#L1)

- Parameters — `No direct parameters identified. Host or runner supplies context.`
- Dependencies beyond stdlib — playwright. Review the caller for side effects.
- Source landmarks in declaration order — [tests/agent_smoke.py L8](../../../tests/agent_smoke.py#L8) project_agent_review, [tests/agent_smoke.py L39](../../../tests/agent_smoke.py#L39) agent_checks, [tests/agent_smoke.py L40](../../../tests/agent_smoke.py#L40) button, [tests/agent_smoke.py L43](../../../tests/agent_smoke.py#L43) open_workspace

[INFERRED] DS · Resolve declared inputs and imports. Follow front-to-back source anchors below. Runner constructs fixtures, invokes the subject and checks assertions or raises. Collect exit status and console output. browser, native packaging.

```powershell
python tests/desktop_smoke.py --browser "$browser"
```


## tests/ai_engineering_smoke.py

[SOURCE VERIFIED] Python · Drive the actual UI with a synthetic loopback model. No paid requests. · [tests/ai_engineering_smoke.py L197](../../../tests/ai_engineering_smoke.py#L197)

- Parameters — `parser.add_argument('--browser', required=True)`
- Dependencies beyond stdlib — interface_smoke, pascal, playwright, test_operations. Review for network, concurrency.
- Source landmarks in declaration order — [tests/ai_engineering_smoke.py L19](../../../tests/ai_engineering_smoke.py#L19) main, [tests/ai_engineering_smoke.py L67](../../../tests/ai_engineering_smoke.py#L67) press, [tests/ai_engineering_smoke.py L70](../../../tests/ai_engineering_smoke.py#L70) approve, [tests/ai_engineering_smoke.py L75](../../../tests/ai_engineering_smoke.py#L75) tab

[INFERRED] DS · Resolve declared inputs and imports. Follow front-to-back source anchors below. Runner constructs fixtures, invokes the subject and checks assertions or raises. Collect exit status and console output. doubles or patched branches, disposable filesystem, SQLite/profile, browser, loopback.

```powershell
python tests/ai_engineering_smoke.py --browser "$browser"
```


## tests/ai_project_smoke.py

[SOURCE VERIFIED] Python · End to end packaged CLI and Python sample, with the direct reviewer in isolated state. · [tests/ai_project_smoke.py L119](../../../tests/ai_project_smoke.py#L119)

- Parameters — `No direct parameters identified. Host or runner supplies context.`
- Dependencies beyond stdlib — pascal. Review for SQL, process.
- Source landmarks in declaration order — [tests/ai_project_smoke.py L15](../../../tests/ai_project_smoke.py#L15) main, [tests/ai_project_smoke.py L28](../../../tests/ai_project_smoke.py#L28) invoke, [tests/ai_project_smoke.py L81](../../../tests/ai_project_smoke.py#L81) snapshot

[INFERRED] DS · Resolve declared inputs and imports. Follow front-to-back source anchors below. Runner constructs fixtures, invokes the subject and checks assertions or raises. Collect exit status and console output. disposable filesystem, SQLite/profile, native packaging, subprocess.

```powershell
python tests/ai_project_smoke.py
```


## tests/contrast_smoke.py

[SOURCE VERIFIED] Python · Measure opaque foreground/background pairs in the actual Chrome desktop. · [tests/contrast_smoke.py L112](../../../tests/contrast_smoke.py#L112)

- Parameters — `parser.add_argument('--browser', required=True)`
- Dependencies beyond stdlib — pascal, playwright. Review for DOM.
- Source landmarks in declaration order — [tests/contrast_smoke.py L76](../../../tests/contrast_smoke.py#L76) check

[INFERRED] DS · Resolve declared inputs and imports. Follow front-to-back source anchors below. Runner constructs fixtures, invokes the subject and checks assertions or raises. Collect exit status and console output. disposable filesystem, SQLite/profile, browser.

```powershell
python tests/contrast_smoke.py --browser "$browser"
```


## tests/desktop_smoke.py

[SOURCE VERIFIED] Python · Exercise the real desktop frontend using an installed Chromium browser. · [tests/desktop_smoke.py L241](../../../tests/desktop_smoke.py#L241)

- Parameters — `parser.add_argument('--browser', required=True) · parser.add_argument('--screenshot')`
- Dependencies beyond stdlib — agent_smoke, development_smoke, extension_smoke, infrastructure_smoke, interface_smoke, knowledge_smoke, laboratory_smoke, machine_smoke, pascal, playwright, security_smoke, studio_smoke. Review for write, DOM, bridge.
- Source landmarks in declaration order — [tests/desktop_smoke.py L30](../../../tests/desktop_smoke.py#L30) run, [tests/desktop_smoke.py L143](../../../tests/desktop_smoke.py#L143) slow

[INFERRED] DS · Resolve declared inputs and imports. Follow front-to-back source anchors below. Runner constructs fixtures, invokes the subject and checks assertions or raises. Collect exit status and console output. doubles or patched branches, disposable filesystem, SQLite/profile, browser.

```powershell
python tests/desktop_smoke.py --browser "$browser"
```


## tests/development_distribution_smoke.py

[SOURCE VERIFIED] Python · Verify schema 9 rollback, old evidence, and real extracted workstation tools. · [tests/development_distribution_smoke.py L127](../../../tests/development_distribution_smoke.py#L127)

- Parameters — `args.add_argument('--previous', type=Path, required=True) · args.add_argument('--current', type=Path, required=True)`
- Dependencies beyond stdlib — pascal. Review for SQL, write, process.
- Source landmarks in declaration order — [tests/development_distribution_smoke.py L18](../../../tests/development_distribution_smoke.py#L18) verify, [tests/development_distribution_smoke.py L22](../../../tests/development_distribution_smoke.py#L22) call, [tests/development_distribution_smoke.py L39](../../../tests/development_distribution_smoke.py#L39) snapshot, [tests/development_distribution_smoke.py L92](../../../tests/development_distribution_smoke.py#L92) scoped, [tests/development_distribution_smoke.py L97](../../../tests/development_distribution_smoke.py#L97) approve

[INFERRED] DS · Resolve declared inputs and imports. Follow front-to-back source anchors below. Runner constructs fixtures, invokes the subject and checks assertions or raises. Collect exit status and console output. doubles or patched branches, disposable filesystem, SQLite/profile, native packaging, subprocess.

```powershell
python tests/development_distribution_smoke.py --previous "$previous" --current "$current"
```


## tests/development_editor_smoke.py

[SOURCE VERIFIED] Python · Load the staged offline editor, exercise the language extensions and document operations. · [tests/development_editor_smoke.py L90](../../../tests/development_editor_smoke.py#L90)

- Parameters — `parser.add_argument('--browser', required=True) · parser.add_argument('--assets', type=Path, required=True)`
- Dependencies beyond stdlib — playwright. Review for write, DOM.
- Source landmarks in declaration order — [tests/development_editor_smoke.py L9](../../../tests/development_editor_smoke.py#L9) check

[INFERRED] DS · Resolve declared inputs and imports. Follow front-to-back source anchors below. Runner constructs fixtures, invokes the subject and checks assertions or raises. Collect exit status and console output. browser.

```powershell
python tests/development_editor_smoke.py --browser "$browser" --assets "$assets"
```


## tests/development_smoke.py

[SOURCE VERIFIED] Python · Shared real Chromium and native WebView2 project editing checks. · [tests/development_smoke.py L1](../../../tests/development_smoke.py#L1)

- Parameters — `No direct parameters identified. Host or runner supplies context.`
- Dependencies beyond stdlib — playwright. Review for write.
- Source landmarks in declaration order — [tests/development_smoke.py L8](../../../tests/development_smoke.py#L8) development_checks, [tests/development_smoke.py L22](../../../tests/development_smoke.py#L22) click, [tests/development_smoke.py L28](../../../tests/development_smoke.py#L28) approve

[INFERRED] DS · Resolve declared inputs and imports. Follow front-to-back source anchors below. Runner constructs fixtures, invokes the subject and checks assertions or raises. Collect exit status and console output. doubles or patched branches, SQLite/profile, browser, native packaging, loopback.

```powershell
python tests/desktop_smoke.py --browser "$browser"
```


## tests/development_toolchain_smoke.py

[SOURCE VERIFIED] Python · Optional Windows toolchain qualification with a disposable offline wheelhouse. · [tests/development_toolchain_smoke.py L59](../../../tests/development_toolchain_smoke.py#L59)

- Parameters — `No direct parameters identified. Host or runner supplies context.`
- Dependencies beyond stdlib — pascal, test_development. Review for write.
- Source landmarks in declaration order — [tests/development_toolchain_smoke.py L15](../../../tests/development_toolchain_smoke.py#L15) qualify

[INFERRED] DS · Resolve declared inputs and imports. Follow front-to-back source anchors below. Runner constructs fixtures, invokes the subject and checks assertions or raises. Collect exit status and console output. doubles or patched branches.

```powershell
python tests/development_toolchain_smoke.py
```


## tests/extension_distribution_smoke.py

[SOURCE VERIFIED] Python · Exercise a Phase 11.1 database and approved plugin tools in the released ZIP. · [tests/extension_distribution_smoke.py L132](../../../tests/extension_distribution_smoke.py#L132)

- Parameters — `No direct parameters identified. Host or runner supplies context.`
- Dependencies beyond stdlib — pascal. Review for SQL, write, process.
- Source landmarks in declaration order — [tests/extension_distribution_smoke.py L16](../../../tests/extension_distribution_smoke.py#L16) verify, [tests/extension_distribution_smoke.py L24](../../../tests/extension_distribution_smoke.py#L24) invoke, [tests/extension_distribution_smoke.py L44](../../../tests/extension_distribution_smoke.py#L44) rows, [tests/extension_distribution_smoke.py L88](../../../tests/extension_distribution_smoke.py#L88) approve, [tests/extension_distribution_smoke.py L95](../../../tests/extension_distribution_smoke.py#L95) change

[INFERRED] DS · Resolve declared inputs and imports. Follow front-to-back source anchors below. Runner constructs fixtures, invokes the subject and checks assertions or raises. Collect exit status and console output. doubles or patched branches, disposable filesystem, SQLite/profile, native packaging, subprocess.

```powershell
python tests/extension_distribution_smoke.py
```


## tests/extension_sdk_smoke.py

[SOURCE VERIFIED] Python · Qualify the public SDK, declarative examples and the packaged execution bridge. · [tests/extension_sdk_smoke.py L21](../../../tests/extension_sdk_smoke.py#L21)

- Parameters — `--live`
- Dependencies beyond stdlib — pascal, pascal_sdk, test_extensions. Review for SQL, process.
- Source landmarks in declaration order — [tests/extension_sdk_smoke.py L27](../../../tests/extension_sdk_smoke.py#L27) check, [tests/extension_sdk_smoke.py L55](../../../tests/extension_sdk_smoke.py#L55) command

[INFERRED] DS · Resolve declared inputs and imports. Follow front-to-back source anchors below. Runner constructs fixtures, invokes the subject and checks assertions or raises. Collect exit status and console output. doubles or patched branches, disposable filesystem, SQLite/profile, native packaging, subprocess, conditional live path.

```powershell
python tests/extension_sdk_smoke.py
```


## tests/extension_smoke.py

[SOURCE VERIFIED] Python · Exercise the data-only plugin UI and signed approvals in a disposable profile. · [tests/extension_smoke.py L105](../../../tests/extension_smoke.py#L105)

- Parameters — `Browser executable path`
- Dependencies beyond stdlib — pascal, playwright. Review the caller for side effects.
- Source landmarks in declaration order — [tests/extension_smoke.py L11](../../../tests/extension_smoke.py#L11) extension_checks, [tests/extension_smoke.py L12](../../../tests/extension_smoke.py#L12) go, [tests/extension_smoke.py L15](../../../tests/extension_smoke.py#L15) click, [tests/extension_smoke.py L20](../../../tests/extension_smoke.py#L20) approve, [tests/extension_smoke.py L26](../../../tests/extension_smoke.py#L26) pick, [tests/extension_smoke.py L73](../../../tests/extension_smoke.py#L73) standalone

[INFERRED] DS · Resolve declared inputs and imports. Follow front-to-back source anchors below. Runner constructs fixtures, invokes the subject and checks assertions or raises. Collect exit status and console output. disposable filesystem, SQLite/profile, browser.

```powershell
python tests/extension_smoke.py "$browser"
```


## tests/infrastructure_distribution_smoke.py

[SOURCE VERIFIED] Python · Compare the complete schema 10 snapshot with a twice-launched portable schema 12 CLI. · [tests/infrastructure_distribution_smoke.py L172](../../../tests/infrastructure_distribution_smoke.py#L172)

- Parameters — `parser.add_argument('--previous', type=Path, required=True) · parser.add_argument('--current', type=Path, required=True) · parser.add_argument('--from-schema', type=int, choices=[10, 11], default=10)`
- Dependencies beyond stdlib — pascal. Review for SQL, write, process.
- Source landmarks in declaration order — [tests/infrastructure_distribution_smoke.py L18](../../../tests/infrastructure_distribution_smoke.py#L18) verify, [tests/infrastructure_distribution_smoke.py L28](../../../tests/infrastructure_distribution_smoke.py#L28) call, [tests/infrastructure_distribution_smoke.py L42](../../../tests/infrastructure_distribution_smoke.py#L42) scoped, [tests/infrastructure_distribution_smoke.py L47](../../../tests/infrastructure_distribution_smoke.py#L47) approve, [tests/infrastructure_distribution_smoke.py L69](../../../tests/infrastructure_distribution_smoke.py#L69) snapshot

[INFERRED] DS · Resolve declared inputs and imports. Follow front-to-back source anchors below. Runner constructs fixtures, invokes the subject and checks assertions or raises. Collect exit status and console output. doubles or patched branches, disposable filesystem, SQLite/profile, native packaging, subprocess.

```powershell
python tests/infrastructure_distribution_smoke.py --previous "$previous" --current "$current"
```


## tests/infrastructure_protocol_smoke.py

[SOURCE VERIFIED] Python · Run the real SSH/SFTP protocol on loopback and exercise AWS serializers offline. · [tests/infrastructure_protocol_smoke.py L190](../../../tests/infrastructure_protocol_smoke.py#L190)

- Parameters — `No direct parameters identified. Host or runner supplies context.`
- Dependencies beyond stdlib — botocore, paramiko, pascal, test_infrastructure. Review for network, concurrency.
- Source landmarks in declaration order — [tests/infrastructure_protocol_smoke.py L23](../../../tests/infrastructure_protocol_smoke.py#L23) transfer, [tests/infrastructure_protocol_smoke.py L28](../../../tests/infrastructure_protocol_smoke.py#L28) Access, [tests/infrastructure_protocol_smoke.py L29](../../../tests/infrastructure_protocol_smoke.py#L29) get_allowed_auths, [tests/infrastructure_protocol_smoke.py L32](../../../tests/infrastructure_protocol_smoke.py#L32) check_auth_publickey, [tests/infrastructure_protocol_smoke.py L39](../../../tests/infrastructure_protocol_smoke.py#L39) check_channel_request, [tests/infrastructure_protocol_smoke.py L46](../../../tests/infrastructure_protocol_smoke.py#L46) Files, [tests/infrastructure_protocol_smoke.py L47](../../../tests/infrastructure_protocol_smoke.py#L47) lstat, [tests/infrastructure_protocol_smoke.py L57](../../../tests/infrastructure_protocol_smoke.py#L57) open, [tests/infrastructure_protocol_smoke.py L75](../../../tests/infrastructure_protocol_smoke.py#L75) serve

[INFERRED] DS · Resolve declared inputs and imports. Follow front-to-back source anchors below. Runner constructs fixtures, invokes the subject and checks assertions or raises. Collect exit status and console output. doubles or patched branches, loopback.

```powershell
python tests/infrastructure_protocol_smoke.py
```


## tests/infrastructure_smoke.py

[SOURCE VERIFIED] Python · Shared Chrome and native WebView2 checks against isolated project data. · [tests/infrastructure_smoke.py L1](../../../tests/infrastructure_smoke.py#L1)

- Parameters — `No direct parameters identified. Host or runner supplies context.`
- Dependencies beyond stdlib — playwright. Review for write.
- Source landmarks in declaration order — [tests/infrastructure_smoke.py L8](../../../tests/infrastructure_smoke.py#L8) infrastructure_checks, [tests/infrastructure_smoke.py L16](../../../tests/infrastructure_smoke.py#L16) click, [tests/infrastructure_smoke.py L22](../../../tests/infrastructure_smoke.py#L22) approve

[INFERRED] DS · Resolve declared inputs and imports. Follow front-to-back source anchors below. Runner constructs fixtures, invokes the subject and checks assertions or raises. Collect exit status and console output. doubles or patched branches, browser, native packaging.

```powershell
python tests/desktop_smoke.py --browser "$browser"
```


## tests/interface_smoke.py

[SOURCE VERIFIED] Python · Exercise interface changes in a disposable desktop through its visible controls. · [tests/interface_smoke.py L276](../../../tests/interface_smoke.py#L276)

- Parameters — `parser.add_argument('--browser', required=True)`
- Dependencies beyond stdlib — pascal, playwright. Review for write, DOM.
- Source landmarks in declaration order — [tests/interface_smoke.py L18](../../../tests/interface_smoke.py#L18) settings, [tests/interface_smoke.py L33](../../../tests/interface_smoke.py#L33) choose_interface, [tests/interface_smoke.py L45](../../../tests/interface_smoke.py#L45) palette, [tests/interface_smoke.py L53](../../../tests/interface_smoke.py#L53) dimensions, [tests/interface_smoke.py L77](../../../tests/interface_smoke.py#L77) exercise, [tests/interface_smoke.py L242](../../../tests/interface_smoke.py#L242) main

[INFERRED] DS · Resolve declared inputs and imports. Follow front-to-back source anchors below. Runner constructs fixtures, invokes the subject and checks assertions or raises. Collect exit status and console output. doubles or patched branches, disposable filesystem, SQLite/profile, browser.

```powershell
python tests/interface_smoke.py --browser "$browser"
```


## tests/knowledge_recovery_smoke.py

[SOURCE VERIFIED] Python · Independent crash and restart qualification with a disposable Git project. · [tests/knowledge_recovery_smoke.py L103](../../../tests/knowledge_recovery_smoke.py#L103)

- Parameters — `No direct parameters identified. Host or runner supplies context.`
- Dependencies beyond stdlib — pascal, test_knowledge. Review for SQL, write, process.
- Source landmarks in declaration order — [tests/knowledge_recovery_smoke.py L17](../../../tests/knowledge_recovery_smoke.py#L17) qualify, [tests/knowledge_recovery_smoke.py L37](../../../tests/knowledge_recovery_smoke.py#L37) kb, [tests/knowledge_recovery_smoke.py L89](../../../tests/knowledge_recovery_smoke.py#L89) hits

[INFERRED] DS · Resolve declared inputs and imports. Follow front-to-back source anchors below. Runner constructs fixtures, invokes the subject and checks assertions or raises. Collect exit status and console output. doubles or patched branches, disposable filesystem, SQLite/profile, native packaging, subprocess.

```powershell
python tests/knowledge_recovery_smoke.py
```


## tests/knowledge_smoke.py

[SOURCE VERIFIED] Python · Shared checks for the source browser and packaged WebView2. · [tests/knowledge_smoke.py L1](../../../tests/knowledge_smoke.py#L1)

- Parameters — `No direct parameters identified. Host or runner supplies context.`
- Dependencies beyond stdlib — keyring, playwright. Review for write, vault, bridge.
- Source landmarks in declaration order — [tests/knowledge_smoke.py L11](../../../tests/knowledge_smoke.py#L11) knowledge_checks, [tests/knowledge_smoke.py L15](../../../tests/knowledge_smoke.py#L15) press, [tests/knowledge_smoke.py L18](../../../tests/knowledge_smoke.py#L18) fill, [tests/knowledge_smoke.py L81](../../../tests/knowledge_smoke.py#L81) packaged_vault

[INFERRED] DS · Resolve declared inputs and imports. Follow front-to-back source anchors below. Runner constructs fixtures, invokes the subject and checks assertions or raises. Collect exit status and console output. disposable filesystem, SQLite/profile, browser, native packaging, vault access.

```powershell
python tests/desktop_smoke.py --browser "$browser"
```


## tests/lab_upgrade_smoke.py

[SOURCE VERIFIED] Python · Optional cross-release qualification using two real portable distributions. · [tests/lab_upgrade_smoke.py L109](../../../tests/lab_upgrade_smoke.py#L109)

- Parameters — `parser.add_argument('--previous', type=Path, required=True) · parser.add_argument('--current', type=Path, required=True) · parser.add_argument('--from-schema', type=int, default=7) · parser.add_argument('--to-schema', type=int, default=8)`
- Dependencies beyond stdlib — —. Review for SQL, process.
- Source landmarks in declaration order — [tests/lab_upgrade_smoke.py L14](../../../tests/lab_upgrade_smoke.py#L14) check, [tests/lab_upgrade_smoke.py L21](../../../tests/lab_upgrade_smoke.py#L21) call, [tests/lab_upgrade_smoke.py L33](../../../tests/lab_upgrade_smoke.py#L33) snapshot, [tests/lab_upgrade_smoke.py L48](../../../tests/lab_upgrade_smoke.py#L48) machines, [tests/lab_upgrade_smoke.py L51](../../../tests/lab_upgrade_smoke.py#L51) listener, [tests/lab_upgrade_smoke.py L59](../../../tests/lab_upgrade_smoke.py#L59) stop

[INFERRED] DS · Resolve declared inputs and imports. Follow front-to-back source anchors below. Runner constructs fixtures, invokes the subject and checks assertions or raises. Collect exit status and console output. doubles or patched branches, disposable filesystem, SQLite/profile, native packaging, subprocess, loopback.

```powershell
python tests/lab_upgrade_smoke.py --previous "$previous" --current "$current"
```


## tests/laboratory_smoke.py

[SOURCE VERIFIED] Python · Exercise the real lab tab using either Chrome or packaged WebView2. · [tests/laboratory_smoke.py L1](../../../tests/laboratory_smoke.py#L1)

- Parameters — `No direct parameters identified. Host or runner supplies context.`
- Dependencies beyond stdlib — playwright. Review the caller for side effects.
- Source landmarks in declaration order — [tests/laboratory_smoke.py L6](../../../tests/laboratory_smoke.py#L6) laboratory_checks, [tests/laboratory_smoke.py L11](../../../tests/laboratory_smoke.py#L11) select, [tests/laboratory_smoke.py L14](../../../tests/laboratory_smoke.py#L14) submit

[INFERRED] DS · Resolve declared inputs and imports. Follow front-to-back source anchors below. Runner constructs fixtures, invokes the subject and checks assertions or raises. Collect exit status and console output. browser, native packaging, loopback.

```powershell
python tests/desktop_smoke.py --browser "$browser"
```


## tests/legacy_schema.py

[SOURCE VERIFIED] Python · Reconstruct pre-knowledge migration fixtures in disposable test databases. · [tests/legacy_schema.py L1](../../../tests/legacy_schema.py#L1)

- Parameters — `No direct parameters identified. Host or runner supplies context.`
- Dependencies beyond stdlib — —. Review for SQL.
- Source landmarks in declaration order — [tests/legacy_schema.py L4](../../../tests/legacy_schema.py#L4) drop_studio, [tests/legacy_schema.py L9](../../../tests/legacy_schema.py#L9) drop_infrastructure, [tests/legacy_schema.py L15](../../../tests/legacy_schema.py#L15) drop_development, [tests/legacy_schema.py L21](../../../tests/legacy_schema.py#L21) drop_security, [tests/legacy_schema.py L27](../../../tests/legacy_schema.py#L27) drop_remote, [tests/legacy_schema.py L45](../../../tests/legacy_schema.py#L45) drop_knowledge

[INFERRED] DS · Resolve declared inputs and imports. Follow front-to-back source anchors below. Runner constructs fixtures, invokes the subject and checks assertions or raises. Collect exit status and console output. doubles or patched branches.

```powershell
python -m unittest discover -s tests -p test_knowledge.py -v
```


## tests/machine_smoke.py

[SOURCE VERIFIED] Python · Real outbound worker controlled from the workstation browser or WebView2. · [tests/machine_smoke.py L1](../../../tests/machine_smoke.py#L1)

- Parameters — `No direct parameters identified. Host or runner supplies context.`
- Dependencies beyond stdlib — playwright. Review for process.
- Source landmarks in declaration order — [tests/machine_smoke.py L13](../../../tests/machine_smoke.py#L13) machine_checks, [tests/machine_smoke.py L24](../../../tests/machine_smoke.py#L24) call, [tests/machine_smoke.py L37](../../../tests/machine_smoke.py#L37) click

[INFERRED] DS · Resolve declared inputs and imports. Follow front-to-back source anchors below. Runner constructs fixtures, invokes the subject and checks assertions or raises. Collect exit status and console output. doubles or patched branches, disposable filesystem, browser, native packaging, subprocess.

```powershell
python tests/desktop_smoke.py --browser "$browser"
```


## tests/operations_smoke.py

[SOURCE VERIFIED] Python · Browser and packaged WebView2 checks against an isolated live project. · [tests/operations_smoke.py L154](../../../tests/operations_smoke.py#L154)

- Parameters — `parser.add_argument('--browser', required=True)`
- Dependencies beyond stdlib — interface_smoke, pascal, playwright. Review the caller for side effects.
- Source landmarks in declaration order — [tests/operations_smoke.py L16](../../../tests/operations_smoke.py#L16) checks, [tests/operations_smoke.py L70](../../../tests/operations_smoke.py#L70) main

[INFERRED] DS · Resolve declared inputs and imports. Follow front-to-back source anchors below. Runner constructs fixtures, invokes the subject and checks assertions or raises. Collect exit status and console output. disposable filesystem, SQLite/profile, browser, native packaging.

```powershell
python tests/operations_smoke.py --browser "$browser"
```


## tests/operations_upgrade.py

[SOURCE VERIFIED] Python · Upgrade a disposable profile created by the preserved Phase 14 packaged CLI. · [tests/operations_upgrade.py L74](../../../tests/operations_upgrade.py#L74)

- Parameters — `No direct parameters identified. Host or runner supplies context.`
- Dependencies beyond stdlib — pascal. Review for SQL, process.
- Source landmarks in declaration order — [tests/operations_upgrade.py L16](../../../tests/operations_upgrade.py#L16) main, [tests/operations_upgrade.py L30](../../../tests/operations_upgrade.py#L30) invoke

[INFERRED] DS · Resolve declared inputs and imports. Follow front-to-back source anchors below. Runner constructs fixtures, invokes the subject and checks assertions or raises. Collect exit status and console output. disposable filesystem, SQLite/profile, native packaging, subprocess.

```powershell
python tests/operations_upgrade.py
```


## tests/presentation_distribution_smoke.py

[SOURCE VERIFIED] Python · Open a populated Phase 12 profile with the new CLI and desktop services. · [tests/presentation_distribution_smoke.py L140](../../../tests/presentation_distribution_smoke.py#L140)

- Parameters — `No direct parameters identified. Host or runner supplies context.`
- Dependencies beyond stdlib — pascal. Review for SQL, write, process.
- Source landmarks in declaration order — [tests/presentation_distribution_smoke.py L15](../../../tests/presentation_distribution_smoke.py#L15) verify, [tests/presentation_distribution_smoke.py L24](../../../tests/presentation_distribution_smoke.py#L24) call, [tests/presentation_distribution_smoke.py L35](../../../tests/presentation_distribution_smoke.py#L35) change, [tests/presentation_distribution_smoke.py L81](../../../tests/presentation_distribution_smoke.py#L81) snapshot

[INFERRED] DS · Resolve declared inputs and imports. Follow front-to-back source anchors below. Runner constructs fixtures, invokes the subject and checks assertions or raises. Collect exit status and console output. doubles or patched branches, disposable filesystem, SQLite/profile, native packaging, subprocess.

```powershell
python tests/presentation_distribution_smoke.py
```


## tests/security_distribution_smoke.py

[SOURCE VERIFIED] Python · Cross-release preservation and extracted CLI checks with disposable profiles only. · [tests/security_distribution_smoke.py L128](../../../tests/security_distribution_smoke.py#L128)

- Parameters — `parser.add_argument('--previous', type=Path, required=True) · parser.add_argument('--current', type=Path, required=True) · parser.add_argument('--live', action='store_true', help='Also check local Windows audit and submit the public PyPI requests 2.31.0 coordinate to OSV.')`
- Dependencies beyond stdlib — pascal. Review for SQL, write, process.
- Source landmarks in declaration order — [tests/security_distribution_smoke.py L19](../../../tests/security_distribution_smoke.py#L19) verify, [tests/security_distribution_smoke.py L22](../../../tests/security_distribution_smoke.py#L22) run, [tests/security_distribution_smoke.py L32](../../../tests/security_distribution_smoke.py#L32) snapshot, [tests/security_distribution_smoke.py L76](../../../tests/security_distribution_smoke.py#L76) call, [tests/security_distribution_smoke.py L82](../../../tests/security_distribution_smoke.py#L82) approve

[INFERRED] DS · Resolve declared inputs and imports. Follow front-to-back source anchors below. Runner constructs fixtures, invokes the subject and checks assertions or raises. Collect exit status and console output. doubles or patched branches, disposable filesystem, SQLite/profile, native packaging, subprocess, conditional live path.

```powershell
python tests/security_distribution_smoke.py --previous "$previous" --current "$current"
```


## tests/security_review_distribution_smoke.py

[SOURCE VERIFIED] Python · Open a previous application record and verify approved reports in the actual portable CLI. · [tests/security_review_distribution_smoke.py L138](../../../tests/security_review_distribution_smoke.py#L138)

- Parameters — `parser.add_argument('--out', type=Path)`
- Dependencies beyond stdlib — pascal, pypdf. Review for SQL, write, process.
- Source landmarks in declaration order — [tests/security_review_distribution_smoke.py L21](../../../tests/security_review_distribution_smoke.py#L21) verify, [tests/security_review_distribution_smoke.py L29](../../../tests/security_review_distribution_smoke.py#L29) run, [tests/security_review_distribution_smoke.py L36](../../../tests/security_review_distribution_smoke.py#L36) approved

[INFERRED] DS · Resolve declared inputs and imports. Follow front-to-back source anchors below. Runner constructs fixtures, invokes the subject and checks assertions or raises. Collect exit status and console output. doubles or patched branches, disposable filesystem, SQLite/profile, native packaging, subprocess.

```powershell
python tests/security_review_distribution_smoke.py
```


## tests/security_review_smoke.py

[SOURCE VERIFIED] Python · Review a declared configuration, record a decision and export without probing a target. · [tests/security_review_smoke.py L126](../../../tests/security_review_smoke.py#L126)

- Parameters — `parser.add_argument('--browser', required=True)`
- Dependencies beyond stdlib — interface_smoke, pascal, playwright, pypdf. Review the caller for side effects.
- Source landmarks in declaration order — [tests/security_review_smoke.py L18](../../../tests/security_review_smoke.py#L18) review_checks, [tests/security_review_smoke.py L80](../../../tests/security_review_smoke.py#L80) main

[INFERRED] DS · Resolve declared inputs and imports. Follow front-to-back source anchors below. Runner constructs fixtures, invokes the subject and checks assertions or raises. Collect exit status and console output. doubles or patched branches, disposable filesystem, SQLite/profile, browser.

```powershell
python tests/security_review_smoke.py --browser "$browser"
```


## tests/security_smoke.py

[SOURCE VERIFIED] Python · Same Security Laboratory controls in Chrome and packaged Windows WebView2. · [tests/security_smoke.py L1](../../../tests/security_smoke.py#L1)

- Parameters — `No direct parameters identified. Host or runner supplies context.`
- Dependencies beyond stdlib — playwright, security_review_smoke. Review the caller for side effects.
- Source landmarks in declaration order — [tests/security_smoke.py L7](../../../tests/security_smoke.py#L7) security_checks, [tests/security_smoke.py L12](../../../tests/security_smoke.py#L12) click, [tests/security_smoke.py L18](../../../tests/security_smoke.py#L18) run, [tests/security_smoke.py L21](../../../tests/security_smoke.py#L21) approve

[INFERRED] DS · Resolve declared inputs and imports. Follow front-to-back source anchors below. Runner constructs fixtures, invokes the subject and checks assertions or raises. Collect exit status and console output. browser, native packaging.

```powershell
python tests/desktop_smoke.py --browser "$browser"
```


## tests/studio_durable_smoke.py

[SOURCE VERIFIED] Python · Test harness for a disposable PostgreSQL cluster and the real Durable checkout. · [tests/studio_durable_smoke.py L446](../../../tests/studio_durable_smoke.py#L446)

- Parameters — `Durable interpreter, --browser PATH, --upstream, --prepare`
- Dependencies beyond stdlib — pascal, playwright. Review for SQL, write, process, network, bridge.
- Source landmarks in declaration order — [tests/studio_durable_smoke.py L19](../../../tests/studio_durable_smoke.py#L19) port, [tests/studio_durable_smoke.py L25](../../../tests/studio_durable_smoke.py#L25) wait_for, [tests/studio_durable_smoke.py L40](../../../tests/studio_durable_smoke.py#L40) runtime, [tests/studio_durable_smoke.py L65](../../../tests/studio_durable_smoke.py#L65) run, [tests/studio_durable_smoke.py L87](../../../tests/studio_durable_smoke.py#L87) launch, [tests/studio_durable_smoke.py L103](../../../tests/studio_durable_smoke.py#L103) stop, [tests/studio_durable_smoke.py L133](../../../tests/studio_durable_smoke.py#L133) verify, [tests/studio_durable_smoke.py L141](../../../tests/studio_durable_smoke.py#L141) execute, [tests/studio_durable_smoke.py L158](../../../tests/studio_durable_smoke.py#L158) submit

[INFERRED] DS · Resolve declared inputs and imports. Follow front-to-back source anchors below. Runner constructs fixtures, invokes the subject and checks assertions or raises. Collect exit status and console output. doubles or patched branches, disposable filesystem, SQLite/profile, browser, native packaging, subprocess, loopback, external backend harness.

```powershell
python tests/studio_durable_smoke.py "$durablePython"
```


## tests/studio_smoke.py

[SOURCE VERIFIED] Python · Browser and packaged WebView2 checks using a loopback model fixture. · [tests/studio_smoke.py L1](../../../tests/studio_smoke.py#L1)

- Parameters — `No direct parameters identified. Host or runner supplies context.`
- Dependencies beyond stdlib — playwright. Review for write.
- Source landmarks in declaration order — [tests/studio_smoke.py L10](../../../tests/studio_smoke.py#L10) Fixture, [tests/studio_smoke.py L11](../../../tests/studio_smoke.py#L11) log_message, [tests/studio_smoke.py L14](../../../tests/studio_smoke.py#L14) send, [tests/studio_smoke.py L22](../../../tests/studio_smoke.py#L22) do_GET, [tests/studio_smoke.py L26](../../../tests/studio_smoke.py#L26) do_POST, [tests/studio_smoke.py L51](../../../tests/studio_smoke.py#L51) studio_checks, [tests/studio_smoke.py L52](../../../tests/studio_smoke.py#L52) click, [tests/studio_smoke.py L55](../../../tests/studio_smoke.py#L55) go

[INFERRED] DS · Resolve declared inputs and imports. Follow front-to-back source anchors below. Runner constructs fixtures, invokes the subject and checks assertions or raises. Collect exit status and console output. doubles or patched branches, browser, native packaging, loopback.

```powershell
python tests/desktop_smoke.py --browser "$browser"
```


## tests/test_agents.py

[SOURCE VERIFIED] Python · Exercise the real scheduler, registry, signed reviews and SQLite in disposable workspaces. · [tests/test_agents.py L1](../../../tests/test_agents.py#L1)

- Parameters — `No direct parameters identified. Host or runner supplies context.`
- Dependencies beyond stdlib — legacy_schema, pascal. Review for SQL, write, network, concurrency.
- Source landmarks in declaration order — [tests/test_agents.py L29](../../../tests/test_agents.py#L29) AgentTests, [tests/test_agents.py L30](../../../tests/test_agents.py#L30) setUp, [tests/test_agents.py L46](../../../tests/test_agents.py#L46) manager, [tests/test_agents.py L49](../../../tests/test_agents.py#L49) op, [tests/test_agents.py L52](../../../tests/test_agents.py#L52) grant, [tests/test_agents.py L57](../../../tests/test_agents.py#L57) step, [tests/test_agents.py L65](../../../tests/test_agents.py#L65) begin, [tests/test_agents.py L70](../../../tests/test_agents.py#L70) wait, [tests/test_agents.py L79](../../../tests/test_agents.py#L79) register

[INFERRED] DS · Resolve declared inputs and imports. Follow front-to-back source anchors below. Runner constructs fixtures, invokes the subject and checks assertions or raises. Collect exit status and console output. doubles or patched branches, disposable filesystem, SQLite/profile, loopback, vault access.

```powershell
python -m unittest discover -s tests -p test_agents.py -v
```


## tests/test_development.py

[SOURCE VERIFIED] Python · Development Workbench integration through genuine project sessions and reviewed actions. · [tests/test_development.py L1](../../../tests/test_development.py#L1)

- Parameters — `No direct parameters identified. Host or runner supplies context.`
- Dependencies beyond stdlib — legacy_schema, pascal, test_laboratory. Review for SQL, write, process, network, vault.
- Source landmarks in declaration order — [tests/test_development.py L26](../../../tests/test_development.py#L26) DevelopmentTests, [tests/test_development.py L38](../../../tests/test_development.py#L38) setUp, [tests/test_development.py L46](../../../tests/test_development.py#L46) dispatch, [tests/test_development.py L49](../../../tests/test_development.py#L49) allow, [tests/test_development.py L60](../../../tests/test_development.py#L60) call, [tests/test_development.py L68](../../../tests/test_development.py#L68) approved, [tests/test_development.py L74](../../../tests/test_development.py#L74) profile, [tests/test_development.py L77](../../../tests/test_development.py#L77) test_schema_nine_rollback_and_upgrade, [tests/test_development.py L98](../../../tests/test_development.py#L98) test_languages_diagnostics_tree_search

[INFERRED] DS · Resolve declared inputs and imports. Follow front-to-back source anchors below. Runner constructs fixtures, invokes the subject and checks assertions or raises. Collect exit status and console output. doubles or patched branches, SQLite/profile, subprocess, loopback, vault access.

```powershell
python -m unittest discover -s tests -p test_development.py -v
```


## tests/test_execution_contract.py

[SOURCE VERIFIED] Python · Verify test execution contract behavior · [tests/test_execution_contract.py L1](../../../tests/test_execution_contract.py#L1)

- Parameters — `No direct parameters identified. Host or runner supplies context.`
- Dependencies beyond stdlib — pascal. Review for SQL, write, concurrency.
- Source landmarks in declaration order — [tests/test_execution_contract.py L14](../../../tests/test_execution_contract.py#L14) ExecutionContractTests, [tests/test_execution_contract.py L15](../../../tests/test_execution_contract.py#L15) setUp, [tests/test_execution_contract.py L26](../../../tests/test_execution_contract.py#L26) test_legacy_migration_is_concurrent_and_preserves_records, [tests/test_execution_contract.py L63](../../../tests/test_execution_contract.py#L63) test_future_schema_is_rejected, [tests/test_execution_contract.py L71](../../../tests/test_execution_contract.py#L71) test_entry_point_parity_and_workflow_correlation, [tests/test_execution_contract.py L92](../../../tests/test_execution_contract.py#L92) test_stable_errors_and_payload_redaction, [tests/test_execution_contract.py L127](../../../tests/test_execution_contract.py#L127) test_history_failure_preserves_result_and_primary_error

[INFERRED] DS · Resolve declared inputs and imports. Follow front-to-back source anchors below. Runner constructs fixtures, invokes the subject and checks assertions or raises. Collect exit status and console output. doubles or patched branches, disposable filesystem, SQLite/profile.

```powershell
python -m unittest discover -s tests -p test_execution_contract.py -v
```


## tests/test_extensions.py

[SOURCE VERIFIED] Python · SDK, host and approval regressions. All data and private keys are disposable. · [tests/test_extensions.py L1](../../../tests/test_extensions.py#L1)

- Parameters — `No direct parameters identified. Host or runner supplies context.`
- Dependencies beyond stdlib — cryptography, pascal, pascal_sdk, test_agents. Review for SQL, write, vault, DOM.
- Source landmarks in declaration order — [tests/test_extensions.py L31](../../../tests/test_extensions.py#L31) custom, [tests/test_extensions.py L45](../../../tests/test_extensions.py#L45) Extensions, [tests/test_extensions.py L55](../../../tests/test_extensions.py#L55) review, [tests/test_extensions.py L65](../../../tests/test_extensions.py#L65) approved, [tests/test_extensions.py L68](../../../tests/test_extensions.py#L68) change, [tests/test_extensions.py L78](../../../tests/test_extensions.py#L78) install, [tests/test_extensions.py L89](../../../tests/test_extensions.py#L89) test_upgrade_and_rollback_preserve_data, [tests/test_extensions.py L119](../../../tests/test_extensions.py#L119) test_bad_manifest_and_unauthorized_registration, [tests/test_extensions.py L136](../../../tests/test_extensions.py#L136) test_package_limits_and_references

[INFERRED] DS · Resolve declared inputs and imports. Follow front-to-back source anchors below. Runner constructs fixtures, invokes the subject and checks assertions or raises. Collect exit status and console output. doubles or patched branches, SQLite/profile, vault access.

```powershell
python -m unittest discover -s tests -p test_extensions.py -v
```


## tests/test_infrastructure.py

[SOURCE VERIFIED] Python · Infrastructure operations through the desktop dispatcher and real signed reviews. · [tests/test_infrastructure.py L1](../../../tests/test_infrastructure.py#L1)

- Parameters — `No direct parameters identified. Host or runner supplies context.`
- Dependencies beyond stdlib — botocore, legacy_schema, paramiko, pascal, test_development, test_laboratory, yaml. Review for SQL, write, network, concurrency.
- Source landmarks in declaration order — [tests/test_infrastructure.py L32](../../../tests/test_infrastructure.py#L32) InfrastructureTests, [tests/test_infrastructure.py L51](../../../tests/test_infrastructure.py#L51) i, [tests/test_infrastructure.py L54](../../../tests/test_infrastructure.py#L54) see, [tests/test_infrastructure.py L57](../../../tests/test_infrastructure.py#L57) plan, [tests/test_infrastructure.py L60](../../../tests/test_infrastructure.py#L60) apply, [tests/test_infrastructure.py L63](../../../tests/test_infrastructure.py#L63) add, [tests/test_infrastructure.py L72](../../../tests/test_infrastructure.py#L72) mock_cli, [tests/test_infrastructure.py L81](../../../tests/test_infrastructure.py#L81) test_docker_network_and_volume_inventory, [tests/test_infrastructure.py L84](../../../tests/test_infrastructure.py#L84) docker

[INFERRED] DS · Resolve declared inputs and imports. Follow front-to-back source anchors below. Runner constructs fixtures, invokes the subject and checks assertions or raises. Collect exit status and console output. doubles or patched branches, SQLite/profile, loopback.

```powershell
python -m unittest discover -s tests -p test_infrastructure.py -v
```


## tests/test_knowledge.py

[SOURCE VERIFIED] Python · Phase 5 integration contracts with disposable databases and deterministic providers. · [tests/test_knowledge.py L1](../../../tests/test_knowledge.py#L1)

- Parameters — `No direct parameters identified. Host or runner supplies context.`
- Dependencies beyond stdlib — legacy_schema, pascal, pypdf, test_agents. Review for SQL, write, concurrency, DOM.
- Source landmarks in declaration order — [tests/test_knowledge.py L33](../../../tests/test_knowledge.py#L33) pdf, [tests/test_knowledge.py L56](../../../tests/test_knowledge.py#L56) KnowledgeTests, [tests/test_knowledge.py L67](../../../tests/test_knowledge.py#L67) setUp, [tests/test_knowledge.py L77](../../../tests/test_knowledge.py#L77) kb, [tests/test_knowledge.py L80](../../../tests/test_knowledge.py#L80) call, [tests/test_knowledge.py L85](../../../tests/test_knowledge.py#L85) approved, [tests/test_knowledge.py L98](../../../tests/test_knowledge.py#L98) source, [tests/test_knowledge.py L107](../../../tests/test_knowledge.py#L107) index, [tests/test_knowledge.py L112](../../../tests/test_knowledge.py#L112) find

[INFERRED] DS · Resolve declared inputs and imports. Follow front-to-back source anchors below. Runner constructs fixtures, invokes the subject and checks assertions or raises. Collect exit status and console output. doubles or patched branches, SQLite/profile, loopback.

```powershell
python -m unittest discover -s tests -p test_knowledge.py -v
```


## tests/test_laboratory.py

[SOURCE VERIFIED] Python · Laboratory contracts. Real local dispatch, isolated storage and fixed protocol fixtures. · [tests/test_laboratory.py L1](../../../tests/test_laboratory.py#L1)

- Parameters — `No direct parameters identified. Host or runner supplies context.`
- Dependencies beyond stdlib — cryptography, dns, legacy_schema, pascal, test_agents. Review for SQL, write, concurrency.
- Source landmarks in declaration order — [tests/test_laboratory.py L36](../../../tests/test_laboratory.py#L36) wait_until, [tests/test_laboratory.py L45](../../../tests/test_laboratory.py#L45) Endpoint, [tests/test_laboratory.py L46](../../../tests/test_laboratory.py#L46) respond, [tests/test_laboratory.py L65](../../../tests/test_laboratory.py#L65) log_message, [tests/test_laboratory.py L69](../../../tests/test_laboratory.py#L69) LabTests, [tests/test_laboratory.py L81](../../../tests/test_laboratory.py#L81) endpoint, [tests/test_laboratory.py L90](../../../tests/test_laboratory.py#L90) diagnostic, [tests/test_laboratory.py L93](../../../tests/test_laboratory.py#L93) approve, [tests/test_laboratory.py L102](../../../tests/test_laboratory.py#L102) active

[INFERRED] DS · Resolve declared inputs and imports. Follow front-to-back source anchors below. Runner constructs fixtures, invokes the subject and checks assertions or raises. Collect exit status and console output. doubles or patched branches, SQLite/profile, loopback.

```powershell
python -m unittest discover -s tests -p test_laboratory.py -v
```


## tests/test_lifecycle.py

[SOURCE VERIFIED] Python · Integration checks for local execution, crash recovery and controls. · [tests/test_lifecycle.py L1](../../../tests/test_lifecycle.py#L1)

- Parameters — `No direct parameters identified. Host or runner supplies context.`
- Dependencies beyond stdlib — legacy_schema, pascal, psutil. Review for SQL, write, process, concurrency.
- Source landmarks in declaration order — [tests/test_lifecycle.py L24](../../../tests/test_lifecycle.py#L24) LifecycleTests, [tests/test_lifecycle.py L25](../../../tests/test_lifecycle.py#L25) setUp, [tests/test_lifecycle.py L45](../../../tests/test_lifecycle.py#L45) configure, [tests/test_lifecycle.py L48](../../../tests/test_lifecycle.py#L48) wait_for, [tests/test_lifecycle.py L57](../../../tests/test_lifecycle.py#L57) submit, [tests/test_lifecycle.py L63](../../../tests/test_lifecycle.py#L63) collect, [tests/test_lifecycle.py L64](../../../tests/test_lifecycle.py#L64) probe, [tests/test_lifecycle.py L70](../../../tests/test_lifecycle.py#L70) review, [tests/test_lifecycle.py L78](../../../tests/test_lifecycle.py#L78) decide

[INFERRED] DS · Resolve declared inputs and imports. Follow front-to-back source anchors below. Runner constructs fixtures, invokes the subject and checks assertions or raises. Collect exit status and console output. doubles or patched branches, disposable filesystem, SQLite/profile, subprocess.

```powershell
python -m unittest discover -s tests -p test_lifecycle.py -v
```


## tests/test_operations.py

[SOURCE VERIFIED] Python · Integration scenarios in fresh PASCAL profiles. Only model responses are simulated. · [tests/test_operations.py L1](../../../tests/test_operations.py#L1)

- Parameters — `No direct parameters identified. Host or runner supplies context.`
- Dependencies beyond stdlib — pascal, test_development, test_studio. Review for SQL, write, network, concurrency.
- Source landmarks in declaration order — [tests/test_operations.py L27](../../../tests/test_operations.py#L27) Fixture, [tests/test_operations.py L28](../../../tests/test_operations.py#L28) log_message, [tests/test_operations.py L31](../../../tests/test_operations.py#L31) do_POST, [tests/test_operations.py L58](../../../tests/test_operations.py#L58) Operations, [tests/test_operations.py L73](../../../tests/test_operations.py#L73) setUp, [tests/test_operations.py L78](../../../tests/test_operations.py#L78) sample, [tests/test_operations.py L81](../../../tests/test_operations.py#L81) configure, [tests/test_operations.py L89](../../../tests/test_operations.py#L89) connect, [tests/test_operations.py L103](../../../tests/test_operations.py#L103) save

[INFERRED] DS · Resolve declared inputs and imports. Follow front-to-back source anchors below. Runner constructs fixtures, invokes the subject and checks assertions or raises. Collect exit status and console output. doubles or patched branches, SQLite/profile, loopback.

```powershell
python -m unittest discover -s tests -p test_operations.py -v
```


## tests/test_permissions.py

[SOURCE VERIFIED] Python · Approval lifecycle tests use temporary data directories and local fixtures only. · [tests/test_permissions.py L1](../../../tests/test_permissions.py#L1)

- Parameters — `No direct parameters identified. Host or runner supplies context.`
- Dependencies beyond stdlib — pascal. Review for SQL, write, process, concurrency.
- Source landmarks in declaration order — [tests/test_permissions.py L20](../../../tests/test_permissions.py#L20) ApprovalTests, [tests/test_permissions.py L21](../../../tests/test_permissions.py#L21) setUp, [tests/test_permissions.py L38](../../../tests/test_permissions.py#L38) pending, [tests/test_permissions.py L46](../../../tests/test_permissions.py#L46) decide, [tests/test_permissions.py L50](../../../tests/test_permissions.py#L50) approved, [tests/test_permissions.py L55](../../../tests/test_permissions.py#L55) consume, [tests/test_permissions.py L58](../../../tests/test_permissions.py#L58) test_review_is_persistent_and_audited, [tests/test_permissions.py L96](../../../tests/test_permissions.py#L96) test_invalid_ids_legacy_flags_and_unauthorized_review, [tests/test_permissions.py L127](../../../tests/test_permissions.py#L127) test_rejected_cancelled_and_stale_review

[INFERRED] DS · Resolve declared inputs and imports. Follow front-to-back source anchors below. Runner constructs fixtures, invokes the subject and checks assertions or raises. Collect exit status and console output. doubles or patched branches, disposable filesystem, SQLite/profile, subprocess, vault access.

```powershell
python -m unittest discover -s tests -p test_permissions.py -v
```


## tests/test_presentation.py

[SOURCE VERIFIED] Python · Phase 13 profile and dashboard tests use disposable local databases. · [tests/test_presentation.py L1](../../../tests/test_presentation.py#L1)

- Parameters — `No direct parameters identified. Host or runner supplies context.`
- Dependencies beyond stdlib — pascal. Review for SQL, write.
- Source landmarks in declaration order — [tests/test_presentation.py L13](../../../tests/test_presentation.py#L13) PresentationTests, [tests/test_presentation.py L14](../../../tests/test_presentation.py#L14) setUp, [tests/test_presentation.py L29](../../../tests/test_presentation.py#L29) project, [tests/test_presentation.py L34](../../../tests/test_presentation.py#L34) test_defaults_are_additive, [tests/test_presentation.py L61](../../../tests/test_presentation.py#L61) test_invalid_change_is_atomic, [tests/test_presentation.py L69](../../../tests/test_presentation.py#L69) test_appearance_preserves_policy_and_session, [tests/test_presentation.py L86](../../../tests/test_presentation.py#L86) test_pins_per_project_and_restart, [tests/test_presentation.py L99](../../../tests/test_presentation.py#L99) test_pins_cannot_execute_or_inject_actions, [tests/test_presentation.py L109](../../../tests/test_presentation.py#L109) test_scope_and_availability

[INFERRED] DS · Resolve declared inputs and imports. Follow front-to-back source anchors below. Runner constructs fixtures, invokes the subject and checks assertions or raises. Collect exit status and console output. doubles or patched branches, disposable filesystem, SQLite/profile.

```powershell
python -m unittest discover -s tests -p test_presentation.py -v
```


## tests/test_projects.py

[SOURCE VERIFIED] Python · Project-scope integration tests with disposable folders and an in-memory vault. · [tests/test_projects.py L1](../../../tests/test_projects.py#L1)

- Parameters — `No direct parameters identified. Host or runner supplies context.`
- Dependencies beyond stdlib — legacy_schema, pascal. Review for SQL, write, process, vault, concurrency.
- Source landmarks in declaration order — [tests/test_projects.py L30](../../../tests/test_projects.py#L30) ProjectTests, [tests/test_projects.py L31](../../../tests/test_projects.py#L31) setUp, [tests/test_projects.py L50](../../../tests/test_projects.py#L50) pending, [tests/test_projects.py L55](../../../tests/test_projects.py#L55) approve, [tests/test_projects.py L60](../../../tests/test_projects.py#L60) test_discovery_is_bounded_and_read_only, [tests/test_projects.py L70](../../../tests/test_projects.py#L70) files, [tests/test_projects.py L85](../../../tests/test_projects.py#L85) test_recent_identity_and_independent_desktops, [tests/test_projects.py L98](../../../tests/test_projects.py#L98) test_projects_block_traversal_overlap_aliases_and_private_data, [tests/test_projects.py L128](../../../tests/test_projects.py#L128) test_link_or_junction_escape

[INFERRED] DS · Resolve declared inputs and imports. Follow front-to-back source anchors below. Runner constructs fixtures, invokes the subject and checks assertions or raises. Collect exit status and console output. doubles or patched branches, disposable filesystem, SQLite/profile, subprocess, vault access.

```powershell
python -m unittest discover -s tests -p test_projects.py -v
```


## tests/test_remote.py

[SOURCE VERIFIED] Python · Schema, real TLS transport, scope and worker lifecycle qualification. · [tests/test_remote.py L1](../../../tests/test_remote.py#L1)

- Parameters — `No direct parameters identified. Host or runner supplies context.`
- Dependencies beyond stdlib — cryptography, legacy_schema, pascal, test_agents. Review for SQL, write, process, network.
- Source landmarks in declaration order — [tests/test_remote.py L38](../../../tests/test_remote.py#L38) eventually, [tests/test_remote.py L48](../../../tests/test_remote.py#L48) RemoteTests, [tests/test_remote.py L54](../../../tests/test_remote.py#L54) setUp, [tests/test_remote.py L60](../../../tests/test_remote.py#L60) m, [tests/test_remote.py L63](../../../tests/test_remote.py#L63) invite, [tests/test_remote.py L66](../../../tests/test_remote.py#L66) apply, [tests/test_remote.py L81](../../../tests/test_remote.py#L81) peer, [tests/test_remote.py L91](../../../tests/test_remote.py#L91) caps, [tests/test_remote.py L95](../../../tests/test_remote.py#L95) poll

[INFERRED] DS · Resolve declared inputs and imports. Follow front-to-back source anchors below. Runner constructs fixtures, invokes the subject and checks assertions or raises. Collect exit status and console output. doubles or patched branches, SQLite/profile, subprocess, loopback.

```powershell
python -m unittest discover -s tests -p test_remote.py -v
```


## tests/test_security.py

[SOURCE VERIFIED] Python · Phase 8 contracts, disposable profiles, reviewed loopback and deterministic evidence. · [tests/test_security.py L1](../../../tests/test_security.py#L1)

- Parameters — `No direct parameters identified. Host or runner supplies context.`
- Dependencies beyond stdlib — cryptography, legacy_schema, pascal, test_laboratory. Review for SQL, write, process, network.
- Source landmarks in declaration order — [tests/test_security.py L37](../../../tests/test_security.py#L37) pem, [tests/test_security.py L43](../../../tests/test_security.py#L43) SecurityTests, [tests/test_security.py L57](../../../tests/test_security.py#L57) sec, [tests/test_security.py L60](../../../tests/test_security.py#L60) approve, [tests/test_security.py L74](../../../tests/test_security.py#L74) active, [tests/test_security.py L77](../../../tests/test_security.py#L77) test_offline_cve_provenance_and_severity, [tests/test_security.py L96](../../../tests/test_security.py#L96) test_osv_minimum_disclosure_fixture, [tests/test_security.py L122](../../../tests/test_security.py#L122) test_scoped_web_head_and_approval_replay, [tests/test_security.py L144](../../../tests/test_security.py#L144) test_web_tls_redirect_cors_fixture

[INFERRED] DS · Resolve declared inputs and imports. Follow front-to-back source anchors below. Runner constructs fixtures, invokes the subject and checks assertions or raises. Collect exit status and console output. doubles or patched branches, SQLite/profile, subprocess, loopback.

```powershell
python -m unittest discover -s tests -p test_security.py -v
```


## tests/test_security_review.py

[SOURCE VERIFIED] Python · Existing local reports only. No remote services or project source inspection. · [tests/test_security_review.py L1](../../../tests/test_security_review.py#L1)

- Parameters — `No direct parameters identified. Host or runner supplies context.`
- Dependencies beyond stdlib — pascal, pypdf, test_security. Review for SQL, network.
- Source landmarks in declaration order — [tests/test_security_review.py L15](../../../tests/test_security_review.py#L15) ReviewTests, [tests/test_security_review.py L21](../../../tests/test_security_review.py#L21) sample, [tests/test_security_review.py L31](../../../tests/test_security_review.py#L31) select, [tests/test_security_review.py L39](../../../tests/test_security_review.py#L39) finding, [tests/test_security_review.py L46](../../../tests/test_security_review.py#L46) test_review_and_remediation_are_independent, [tests/test_security_review.py L60](../../../tests/test_security_review.py#L60) test_false_positive_not_marked_fixed, [tests/test_security_review.py L68](../../../tests/test_security_review.py#L68) test_history_total_and_machine, [tests/test_security_review.py L75](../../../tests/test_security_review.py#L75) test_approval_replay_and_filter_binding, [tests/test_security_review.py L86](../../../tests/test_security_review.py#L86) test_stale_snapshot_denied

[INFERRED] DS · Resolve declared inputs and imports. Follow front-to-back source anchors below. Runner constructs fixtures, invokes the subject and checks assertions or raises. Collect exit status and console output. doubles or patched branches, SQLite/profile.

```powershell
python -m unittest discover -s tests -p test_security_review.py -v
```


## tests/test_studio.py

[SOURCE VERIFIED] Python · Phase 11 acceptance. All state and provider responses are disposable. · [tests/test_studio.py L1](../../../tests/test_studio.py#L1)

- Parameters — `No direct parameters identified. Host or runner supplies context.`
- Dependencies beyond stdlib — legacy_schema, pascal, test_agents. Review for SQL, write, network.
- Source landmarks in declaration order — [tests/test_studio.py L28](../../../tests/test_studio.py#L28) node, [tests/test_studio.py L32](../../../tests/test_studio.py#L32) doc, [tests/test_studio.py L36](../../../tests/test_studio.py#L36) Studio, [tests/test_studio.py L46](../../../tests/test_studio.py#L46) call, [tests/test_studio.py L49](../../../tests/test_studio.py#L49) start, [tests/test_studio.py L52](../../../tests/test_studio.py#L52) test_upgrade_11_atomic, [tests/test_studio.py L75](../../../tests/test_studio.py#L75) test_versions_sealing_and_stale_edit, [tests/test_studio.py L94](../../../tests/test_studio.py#L94) test_import_and_tool_boundaries, [tests/test_studio.py L118](../../../tests/test_studio.py#L118) test_transform_script_and_branch

[INFERRED] DS · Resolve declared inputs and imports. Follow front-to-back source anchors below. Runner constructs fixtures, invokes the subject and checks assertions or raises. Collect exit status and console output. doubles or patched branches, SQLite/profile, loopback, vault access.

```powershell
python -m unittest discover -s tests -p test_studio.py -v
```


## tests/test_workstation.py

[SOURCE VERIFIED] Python · Verify test workstation behavior · [tests/test_workstation.py L459](../../../tests/test_workstation.py#L459)

- Parameters — `No direct parameters identified. Host or runner supplies context.`
- Dependencies beyond stdlib — pascal. Review for SQL, write, process, network, concurrency.
- Source landmarks in declaration order — [tests/test_workstation.py L22](../../../tests/test_workstation.py#L22) TestWorkstation, [tests/test_workstation.py L23](../../../tests/test_workstation.py#L23) setUp, [tests/test_workstation.py L35](../../../tests/test_workstation.py#L35) reviewed, [tests/test_workstation.py L44](../../../tests/test_workstation.py#L44) run_approved, [tests/test_workstation.py L49](../../../tests/test_workstation.py#L49) test_initial_tools_and_encodings, [tests/test_workstation.py L105](../../../tests/test_workstation.py#L105) test_files_and_sql_permissions, [tests/test_workstation.py L140](../../../tests/test_workstation.py#L140) test_git_on_disposable_repository, [tests/test_workstation.py L145](../../../tests/test_workstation.py#L145) change, [tests/test_workstation.py L163](../../../tests/test_workstation.py#L163) test_history_excludes_payloads

[INFERRED] DS · Resolve declared inputs and imports. Follow front-to-back source anchors below. Runner constructs fixtures, invokes the subject and checks assertions or raises. Collect exit status and console output. doubles or patched branches, disposable filesystem, SQLite/profile, subprocess, loopback, vault access.

```powershell
python -m unittest discover -s tests -p test_workstation.py -v
```


## tests/vault_smoke.py

[SOURCE VERIFIED] Python · Explicit live WinVault qualification. Uses only disposable project identities. · [tests/vault_smoke.py L126](../../../tests/vault_smoke.py#L126)

- Parameters — `Parent has no args. Internal restart parameters supplied by harness.`
- Dependencies beyond stdlib — keyring, pascal. Review for process, vault.
- Source landmarks in declaration order — [tests/vault_smoke.py L21](../../../tests/vault_smoke.py#L21) denied, [tests/vault_smoke.py L29](../../../tests/vault_smoke.py#L29) restarted, [tests/vault_smoke.py L38](../../../tests/vault_smoke.py#L38) qualify

[INFERRED] DS · Resolve declared inputs and imports. Follow front-to-back source anchors below. Runner constructs fixtures, invokes the subject and checks assertions or raises. Collect exit status and console output. doubles or patched branches, disposable filesystem, SQLite/profile, subprocess, vault access.

```powershell
python tests/vault_smoke.py
```


## tests/verify_distribution.py

[SOURCE VERIFIED] Python · Check the portable Windows distribution against its ZIP, UI and Python sources. · [tests/verify_distribution.py L74](../../../tests/verify_distribution.py#L74)

- Parameters — `--previous`
- Dependencies beyond stdlib — PyInstaller, pascal_sdk. Review the caller for side effects.
- Source landmarks in declaration order — [tests/verify_distribution.py L17](../../../tests/verify_distribution.py#L17) verify, [tests/verify_distribution.py L33](../../../tests/verify_distribution.py#L33) center

[INFERRED] DS · Resolve declared inputs and imports. Follow front-to-back source anchors below. Runner constructs fixtures, invokes the subject and checks assertions or raises. Collect exit status and console output. native packaging.

```powershell
python tests/verify_distribution.py
```


## tests/windows_package_smoke.py

[SOURCE VERIFIED] Python · Verify the packaged Windows CLI, native WebView2 window and interactive PTY. · [tests/windows_package_smoke.py L323](../../../tests/windows_package_smoke.py#L323)

- Parameters — `parser.add_argument('--durable-python', type=Path, help='Isolated Durable test environment with pgserver') · parser.add_argument('--check-switching', action='store_true', help='Run the additional live interface suite')`
- Dependencies beyond stdlib — agent_smoke, development_smoke, extension_smoke, infrastructure_smoke, interface_smoke, knowledge_smoke, laboratory_smoke, machine_smoke, operations_smoke, pascal, playwright, security_smoke, studio_durable_smoke, studio_smoke. Review for write, process, network.
- Source landmarks in declaration order — [tests/windows_package_smoke.py L28](../../../tests/windows_package_smoke.py#L28) close_window, [tests/windows_package_smoke.py L33](../../../tests/windows_package_smoke.py#L33) visit, [tests/windows_package_smoke.py L43](../../../tests/windows_package_smoke.py#L43) durable_check, [tests/windows_package_smoke.py L82](../../../tests/windows_package_smoke.py#L82) run, [tests/windows_package_smoke.py L153](../../../tests/windows_package_smoke.py#L153) copy, [tests/windows_package_smoke.py L224](../../../tests/windows_package_smoke.py#L224) cli_run

[INFERRED] DS · Resolve declared inputs and imports. Follow front-to-back source anchors below. Runner constructs fixtures, invokes the subject and checks assertions or raises. Collect exit status and console output. doubles or patched branches, disposable filesystem, SQLite/profile, browser, native packaging, subprocess, loopback.

```powershell
python tests/windows_package_smoke.py
```


## tests/worker_distribution_smoke.py

[SOURCE VERIFIED] Python · Run a packaged controller and two independent worker profiles on Windows loopback. · [tests/worker_distribution_smoke.py L140](../../../tests/worker_distribution_smoke.py#L140)

- Parameters — `No direct parameters identified. Host or runner supplies context.`
- Dependencies beyond stdlib — pascal. Review for process, concurrency.
- Source landmarks in declaration order — [tests/worker_distribution_smoke.py L23](../../../tests/worker_distribution_smoke.py#L23) run, [tests/worker_distribution_smoke.py L38](../../../tests/worker_distribution_smoke.py#L38) call, [tests/worker_distribution_smoke.py L50](../../../tests/worker_distribution_smoke.py#L50) machines, [tests/worker_distribution_smoke.py L53](../../../tests/worker_distribution_smoke.py#L53) stop

[INFERRED] DS · Resolve declared inputs and imports. Follow front-to-back source anchors below. Runner constructs fixtures, invokes the subject and checks assertions or raises. Collect exit status and console output. disposable filesystem, SQLite/profile, native packaging, subprocess, loopback.

```powershell
python tests/worker_distribution_smoke.py
```


## website/build.py

[SOURCE VERIFIED] Python · Build self-contained files for file://, a domain or a Pages subdirectory. · [website/build.py L383](../../../website/build.py#L383)

- Parameters — `No direct parameters identified. Host or runner supplies context.`
- Dependencies beyond stdlib — guides, pages. Review for write.
- Source landmarks in declaration order — [website/build.py L54](../../../website/build.py#L54) icon, [website/build.py L60](../../../website/build.py#L60) gh, [website/build.py L64](../../../website/build.py#L64) link, [website/build.py L68](../../../website/build.py#L68) brand, [website/build.py L72](../../../website/build.py#L72) page, [website/build.py L75](../../../website/build.py#L75) active, [website/build.py L101](../../../website/build.py#L101) shot, [website/build.py L105](../../../website/build.py#L105) preview, [website/build.py L116](../../../website/build.py#L116) directory

[INFERRED] OS · Resolve declared inputs and imports. Follow front-to-back source anchors below. Uses staged files, then generates or exercises a distribution. Check output files, logs and exit status. Installer verification changes Windows registration and removes test installations.

```powershell
python website/build.py
```


## website/site.js

[SOURCE VERIFIED] Browser JavaScript · Implement public page interactions and styles · [website/site.js L1](../../../website/site.js#L1)

- Parameters — `No direct parameters identified. Host or runner supplies context.`
- Dependencies beyond stdlib — Host toolchain and imported resources. Review for DOM.
- Source landmarks in declaration order — [website/site.js L3](../../../website/site.js#L3) setOpen, [website/site.js L27](../../../website/site.js#L27) select, [website/site.js L49](../../../website/site.js#L49) fromHash

[INFERRED] OS · Resolve declared inputs and imports. Follow front-to-back source anchors below. Loaded by the HTML shell. Register functions or events, update the DOM on interaction and route actions to the host. See appendix J.

```powershell
python -m http.server 8765 --bind 127.0.0.1 --directory website/dist
```


## website/tools/capture.py

[SOURCE VERIFIED] Python · Photograph real workspaces with a new, temporary PASCAL profile. · [website/tools/capture.py L135](../../../website/tools/capture.py#L135)

- Parameters — `No direct parameters identified. Host or runner supplies context.`
- Dependencies beyond stdlib — interface_smoke, pascal, playwright. Review for write, network.
- Source landmarks in declaration order — [website/tools/capture.py L16](../../../website/tools/capture.py#L16) photograph, [website/tools/capture.py L17](../../../website/tools/capture.py#L17) go, [website/tools/capture.py L22](../../../website/tools/capture.py#L22) click, [website/tools/capture.py L25](../../../website/tools/capture.py#L25) photo, [website/tools/capture.py L112](../../../website/tools/capture.py#L112) main

[INFERRED] OS · Resolve declared inputs and imports. Follow front-to-back source anchors below. Uses staged files, then generates or exercises a distribution. Check output files, logs and exit status. Installer verification changes Windows registration and removes test installations.

```powershell
python website/tools/capture.py
```


## website/tools/check_public.py

[SOURCE VERIFIED] Python · Read the public Pages deployment in a fresh Chromium profile, with no GitHub login. · [website/tools/check_public.py L177](../../../website/tools/check_public.py#L177)

- Parameters — `No direct parameters identified. Host or runner supplies context.`
- Dependencies beyond stdlib — playwright. Review for DOM.
- Source landmarks in declaration order — [website/tools/check_public.py L17](../../../website/tools/check_public.py#L17) digest, [website/tools/check_public.py L22](../../../website/tools/check_public.py#L22) run, [website/tools/check_public.py L50](../../../website/tools/check_public.py#L50) load, [website/tools/check_public.py L81](../../../website/tools/check_public.py#L81) snap

[INFERRED] OS · Resolve declared inputs and imports. Follow front-to-back source anchors below. Uses staged files, then generates or exercises a distribution. Check output files, logs and exit status. Installer verification changes Windows registration and removes test installations.

```powershell
python website/tools/check_public.py
```


## website/tools/github_check.py

[SOURCE VERIFIED] Python · Test the download instructions against local packages without accessing GitHub. · [website/tools/github_check.py L104](../../../website/tools/github_check.py#L104)

- Parameters — `No direct parameters identified. Host or runner supplies context.`
- Dependencies beyond stdlib — —. Review for write, process.
- Source landmarks in declaration order — [website/tools/github_check.py L13](../../../website/tools/github_check.py#L13) Snippets, [website/tools/github_check.py L14](../../../website/tools/github_check.py#L14) __init__, [website/tools/github_check.py L19](../../../website/tools/github_check.py#L19) handle_starttag, [website/tools/github_check.py L24](../../../website/tools/github_check.py#L24) handle_data, [website/tools/github_check.py L28](../../../website/tools/github_check.py#L28) handle_endtag, [website/tools/github_check.py L33](../../../website/tools/github_check.py#L33) test

[INFERRED] OS · Resolve declared inputs and imports. Follow front-to-back source anchors below. Uses staged files, then generates or exercises a distribution. Check output files, logs and exit status. Installer verification changes Windows registration and removes test installations.

```powershell
python website/tools/github_check.py
```


## website/tools/portable.py

[SOURCE VERIFIED] Python · Launch the website's portable download from a freshly extracted directory. · [website/tools/portable.py L91](../../../website/tools/portable.py#L91)

- Parameters — `No direct parameters identified. Host or runner supplies context.`
- Dependencies beyond stdlib — playwright, windows_package_smoke. Review for process, network.
- Source landmarks in declaration order — [website/tools/portable.py L22](../../../website/tools/portable.py#L22) main

[INFERRED] OS · Resolve declared inputs and imports. Follow front-to-back source anchors below. Uses staged files, then generates or exercises a distribution. Check output files, logs and exit status. Installer verification changes Windows registration and removes test installations.

```powershell
python website/tools/portable.py
```


## website/tools/verify.py

[SOURCE VERIFIED] Python · Browser tests against generated files under a local project URL prefix. · [website/tools/verify.py L237](../../../website/tools/verify.py#L237)

- Parameters — `No direct parameters identified. Host or runner supplies context.`
- Dependencies beyond stdlib — playwright. Review for write, process, DOM.
- Source landmarks in declaration order — [website/tools/verify.py L22](../../../website/tools/verify.py#L22) Site, [website/tools/verify.py L23](../../../website/tools/verify.py#L23) __init__, [website/tools/verify.py L26](../../../website/tools/verify.py#L26) log_message, [website/tools/verify.py L30](../../../website/tools/verify.py#L30) check, [website/tools/verify.py L38](../../../website/tools/verify.py#L38) load, [website/tools/verify.py L46](../../../website/tools/verify.py#L46) snap

[INFERRED] OS · Resolve declared inputs and imports. Follow front-to-back source anchors below. Uses staged files, then generates or exercises a distribution. Check output files, logs and exit status. Installer verification changes Windows registration and removes test installations.

```powershell
python website/tools/verify.py
```


## workstation.py

[SOURCE VERIFIED] Python · Start the native workstation · [workstation.py L3](../../../workstation.py#L3)

- Parameters — `No direct parameters identified. Host or runner supplies context.`
- Dependencies beyond stdlib — pascal. Review the caller for side effects.
- Source landmarks in declaration order — —

[INFERRED] DSW · Resolve declared inputs and imports. Follow front-to-back source anchors below. Pass arguments to the selected entry. Inspect stdout, application window or generated package and check process exit.

```powershell
python workstation.py
```


## Complete entry · workstation.py

[workstation.py L1-L4](../../../workstation.py#L1-L4)

```python
from pascal.desktop import launch

if __name__ == "__main__":
    launch()
```

| Original line | Effect |
|---|---|
| 1 | Import desktop launch, which loads backend dependencies. |
| 3 | Prevent launch when imported as a module. |
| 4 | Enter the native desktop lifecycle. |


## Complete entry · command.py

[command.py L1-L4](../../../command.py#L1-L4)

```python
from pascal.cli import main

if __name__ == "__main__":
    raise SystemExit(main())
```

| Original line | Effect |
|---|---|
| 1 | Resolve the CLI entry point. |
| 3 | Guard against accidental invocation on import. |
| 4 | Propagate the return code to the shell. |


## Complete entry · pascal/__main__.py

[pascal/__main__.py L1-L3](../../../pascal/__main__.py#L1-L3)

```python
from .cli import main

raise SystemExit(main())
```

| Original line | Effect |
|---|---|
| 1 | Resolve main through the installed package. |
| 3 | Run the CLI and translate its return into process status. |


## Complete entry · packaging/worker_entry.py

[packaging/worker_entry.py L1-L6](../../../packaging/worker_entry.py#L1-L6)

```python
"""Standalone worker console."""

from pascal.worker import main

if __name__ == "__main__":
    raise SystemExit(main())
```

| Original line | Effect |
|---|---|
| 1 | Describe the worker-only launcher. |
| 3 | Resolve the headless worker main function. |
| 5 | Run only when selected as the entry point. |
| 6 | Return worker exit status to the OS. |


## Complete entry · packaging/entry.py

[packaging/entry.py L1-L13](../../../packaging/entry.py#L1-L13)

```python
"""Both packaged programs use the same bundled modules and assets."""

import sys
from pathlib import Path

if Path(sys.executable).stem.lower() == "pascal":
    from pascal.cli import main

    raise SystemExit(main())
else:
    from pascal.desktop import launch

    launch()
```

| Original line | Effect |
|---|---|
| 1 | State shared bundle intent. |
| 3 | Read executable identity from sys. |
| 4 | Use path stem parsing independent of extension. |
| 6 | Select the console branch by case-insensitive executable stem. |
| 7 | Import CLI only in this branch. |
| 9 | Propagate the console return status. |
| 10 | Select windowed behavior for other names. |
| 11 | Import desktop startup. |
| 13 | Create the workstation. |


## Complete entry · PASCAL.spec

[PASCAL.spec L1-L20](../../../PASCAL.spec#L1-L20)

```python
# Build with python -m PyInstaller --noconfirm PASCAL.spec
from pathlib import Path
import sys
from PyInstaller.utils.hooks import collect_data_files, collect_dynamic_libs

root = Path(SPECPATH)
datas = [(str(root / "pascal/adapters" / f),"pascal/adapters") for f in ("node_debug.cjs","python_debug.py")] + [(str(root / "pascal/ui"), "pascal/ui"), (str(root / "LICENSE"), "licenses/PASCAL")]
binaries = []
if sys.platform == "win32":
    datas += collect_data_files("winpty", includes=["*.exe"])
    binaries += collect_dynamic_libs("winpty")

a = Analysis([str(root / "packaging/entry.py")], pathex=[str(root)],
             binaries=binaries, datas=datas, hiddenimports=["keyring.backends.Windows"] if sys.platform=="win32" else [],
             excludes=["playwright","pytest"], noarchive=False)
pyz = PYZ(a.pure)
icon = str(root / "packaging/pascal.ico") if sys.platform=="win32" else None
gui = EXE(pyz,a.scripts,[],exclude_binaries=True,name="PASCAL Workstation",console=False,icon=icon,upx=False)
cli = EXE(pyz,a.scripts,[],exclude_binaries=True,name="pascal",console=True,icon=icon,upx=False)
bundle = COLLECT(gui,cli,a.binaries,a.datas,name="PASCAL",upx=False)
```

| Original line | Effect |
|---|---|
| 1 | Document the build invocation. |
| 2 | Resolve filesystem paths. |
| 3 | Inspect target OS. |
| 4 | Import asset and library collection helpers. |
| 6 | Use the spec directory as project root. |
| 7 | Package debugger adapters, UI and declared resources. |
| 8 | Start with an empty binary list. |
| 9 | Limit Windows PTY handling to Windows. |
| 10 | Collect executable PTY helpers. |
| 11 | Collect dynamic PTY libraries. |
| 13 | Analyze the shared entry with the root on the search path. |
| 14 | Include assets and explicit Windows keyring support. |
| 15 | Exclude test dependencies and enable the code archive. |
| 16 | Freeze the pure Python modules. |
| 17 | Choose Windows icon conditionally. |
| 18 | Create the windowed executable without separate libraries inside it. |
| 19 | Create the console executable from the same analysis. |
| 20 | Collect both executables and shared files into one directory. |


## Complete entry · PASCAL-Worker.spec

[PASCAL-Worker.spec L1-L8](../../../PASCAL-Worker.spec#L1-L8)

```python
# Standalone console distribution, no webview, desktop or shell.
from pathlib import Path
root=Path(SPECPATH)
a=Analysis([str(root / "packaging/worker_entry.py")],pathex=[str(root)],
    binaries=[],datas=[],hiddenimports=[],excludes=["pascal.extensions","pascal.market","pascal_sdk","playwright","pytest","webview","pascal.studio","pascal.durable","pascal.desktop","pascal.cli","pascal.native","winpty","pascal.lab","pascal.netprobe","pascal.netobserve","pascal.security","pascal.security_reports","reportlab","pascal.security_checks","pascal.security_files","pascal.security_dependencies","pascal.security_crypto","pascal.infrastructure","paramiko","boto3","botocore","pascal.development","pascal.dev_files","pascal.dev_process","pascal.dev_debug","pascal.dev_services","pascal.dev_state","pg8000","pymysql","yaml","pascal.packets"],noarchive=False)
pyz=PYZ(a.pure)
cli=EXE(pyz,a.scripts,[],exclude_binaries=True,name="pascal-worker",console=True,icon=str(root/"packaging/pascal.ico"),upx=False)
bundle=COLLECT(cli,a.binaries,a.datas,name="PASCAL-Worker",upx=False)
```

| Original line | Effect |
|---|---|
| 1 | Describe worker isolation from GUI dependencies. |
| 2 | Import path utilities. |
| 3 | Use spec location as root. |
| 4 | Analyze worker entry from root. |
| 5 | Exclude workstation and development-only modules. |
| 6 | Archive Python modules. |
| 7 | Create a console worker executable and icon. |
| 8 | Gather files into the standalone worker directory. |


## Complete entry · packaging/editor/build.mjs

[packaging/editor/build.mjs L1-L22](../../../packaging/editor/build.mjs#L1-L22)

```javascript
import {build} from "esbuild";
import fs from "node:fs";
import path from "node:path";
const dest=path.resolve(process.argv[2]);
const out=await build({entryPoints:["editor.js"],bundle:true,minify:true,metafile:true,format:"iife",target:"es2021",outfile:path.join(dest,"editor.js")});
const notices=new Map();
for(const input of Object.keys(out.metafile.inputs)){
 if(!input.includes("node_modules"))continue;
 let p=path.dirname(path.resolve(input));
 while(p!==path.dirname(p)){
  const lic=fs.readdirSync(p).find(s=>/^licen[sc]e(?:\.md|\.txt)?$/i.test(s));
  if(lic&&fs.existsSync(path.join(p,"package.json"))){
   const {name,version}=JSON.parse(fs.readFileSync(path.join(p,"package.json")));
   notices.set(name+" "+version,fs.readFileSync(path.join(p,lic),"utf8"));
   break;
  }
  p=path.dirname(p);
 }
 if(p===path.dirname(p))throw Error("Missing license "+input);
}
fs.writeFileSync(path.join(dest,"EDITOR-LICENSES"),[...notices].sort().map(([k,v])=>k+"\n"+v).join("\n\n"));
console.log("Bundled packages with notices",notices.size);
```

| Original line | Effect |
|---|---|
| 1 | Load esbuild. |
| 2 | Load filesystem operations. |
| 3 | Load path operations. |
| 4 | Resolve output directory from the first argument. |
| 5 | Bundle the editor for local browser use and retain a dependency metafile. |
| 6 | Initialize a package notice map. |
| 7 | Walk all bundled inputs. |
| 8 | Skip first-party sources in this collection pass. |
| 9 | Start at dependency directory. |
| 10 | Walk upward until a package license is found. |
| 11 | Look for supported license filenames. |
| 12 | Require package metadata in the same directory. |
| 13 | Read package identity and version. |
| 14 | Deduplicate notices by package and version. |
| 15 | End the search for this input. |
| 16 | Close metadata branch. |
| 17 | Move to parent directory. |
| 18 | Close ascent loop. |
| 19 | Fail the build if no license was found. |
| 20 | Finish processing dependencies. |
| 21 | Write sorted license texts to the output directory. |
| 22 | Print the number of collected notices. |


## Complete installer builder

[SOURCE VERIFIED] Shown for review. The builder writes a release artifact. Run only in a separate approved build copy.

[packaging/windows/build.py L1-L56](../../../packaging/windows/build.py#L1-L56)

```python
"""Package the verified portable payload without modifying it."""

import hashlib
import json
import os
import subprocess
import tempfile
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
TARGET = ROOT / "dist/Phase-15-16"
ARCHIVE = TARGET / "PASCAL-Windows-x64.zip"
SETUP = "PASCAL-Setup-Windows-x64.exe"
VERSION = "1.0.0"
EXPECTED = "222e1e1c6998a1bdcc9355390383299e04437c4bccee125d8ea10fa0cd47a752"
COMPILER = os.getenv("ISCC", str(ROOT / "build/installer-tools/inno/ISCC.exe"))


def digest(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def build(destination=TARGET, version=VERSION):
    if digest(ARCHIVE) != EXPECTED:
        raise ValueError("Portable release changed. Verify before updating the pin.")
    with tempfile.TemporaryDirectory() as temp:
        with zipfile.ZipFile(ARCHIVE) as bundle:
            bundle.extractall(temp)
        payload = Path(temp) / "PASCAL"
        if not (payload / "PASCAL Workstation.exe").is_file():
            raise ValueError("Missing desktop executable")
        subprocess.run(
            [
                COMPILER,
                "/Qp",
                f"/DRelease={version}",
                f"/DPayload={payload}",
                f"/DDestination={destination}",
                HERE / "workstation.iss",
            ],
            check=True,
        )
    exe = destination / SETUP
    print(
        json.dumps(
            {"file": exe.name, "bytes": exe.stat().st_size, "sha256": digest(exe)}
        )
    )
    return exe


if __name__ == "__main__":
    build()
```


| Line | Effect |
|---|---|
| 1 | State the portable-payload invariant. |
| 3 | Load digest support. |
| 4 | Serialize the release summary. |
| 5 | Read compiler environment override. |
| 6 | Invoke ISCC as a child. |
| 7 | Provide isolated extraction space. |
| 8 | Read the ZIP. |
| 9 | Resolve paths without shell quoting. |
| 11 | Locate the Windows packaging folder. |
| 12 | Walk to the editable project root. |
| 13 | Select the current release staging folder. |
| 14 | Identify the approved portable archive. |
| 15 | Name the setup artifact. |
| 16 | Pin the displayed release number. |
| 17 | Pin the reviewed portable SHA-256. |
| 18 | Prefer the configured compiler, otherwise use local build tools. |
| 21 | Declare byte-digest helper. |
| 22 | Read the source in binary mode. |
| 23 | Stream the exact file into SHA-256. |
| 26 | Default to the staged destination and release number. |
| 27 | Compare the archive against the expected digest. |
| 28 | Stop before compilation on drift. |
| 29 | Scope temporary extracted files to the build. |
| 30 | Open the verified archive. |
| 31 | Extract into temporary storage. |
| 32 | Select the inner application tree. |
| 33 | Require the desktop launcher. |
| 34 | Abort for a wrong directory layout. |
| 35 | Begin the compiler call. |
| 36 | Build a list of arguments instead of a shell string. |
| 37 | Select the compiler binary. |
| 38 | Pass the compiler progress option. |
| 39 | Supply the release preprocessor variable. |
| 40 | Supply the payload root. |
| 41 | Supply the setup output directory. |
| 42 | Select the installer recipe. |
| 43 | Finish the compiler argument vector. |
| 44 | Propagate compiler failure. |
| 45 | Finish invocation. |
| 46 | Resolve the expected product file. |
| 47 | Write a build summary to standard output. |
| 48 | Encode structured data. |
| 49 | Read file name, length and newly computed hash. |
| 50 | Finish JSON conversion. |
| 51 | Finish output. |
| 52 | Return the generated path to a caller. |
| 55 | Guard direct script invocation. |
| 56 | Use the default release settings. |

---

[Handbook](../README.md) · [Previous](../33-VERIFICATION-AND-LIMITATIONS.md) · [Next](../appendices/B-ALL-IMPORTANT-COMMANDS.md)

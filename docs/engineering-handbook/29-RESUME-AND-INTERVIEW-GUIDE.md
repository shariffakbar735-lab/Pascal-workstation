# 29 Resume and Interview Guide

[Handbook](README.md) · [Previous](28-DEVELOPER-LEARNING-ROADMAP.md) · [Next](30-GLOSSARY.md)

[INFERRED] Interview material grounded in the linked chapters. Use these examples only for work you can demonstrate. [DOCUMENTED] The handover brief describes extensive AI assistance. [UNKNOWN] Individual authorship and which specific lines were generated cannot be established from the local history. Distinguish product direction, requirements, implementation, review and independent testing. Do not claim all five as personal work without evidence.

## One sentence

PASCAL is a local-first Windows technical workstation that connects a desktop and CLI to shared, permission-controlled execution, project history and automation.

## Thirty seconds

PASCAL brings development tools, operational evidence and supervised automation into one desktop. Its Python registry keeps tool contracts consistent across the command line and a webview. SQLite stores projects and run evidence. The most important engineering constraint is that actions remain attributable and reviewable, including when an external operation finishes after the local caller has stopped waiting.

## Two minutes

Start with a text hash. The desktop serializes a tool identifier and string fields. An authenticated loopback handler submits a job. The shared engine validates metadata, computes required capabilities, records the run and dispatches a handler. The desktop polls for progress. The CLI can reach the same contract synchronously. That gives us two ways to reproduce a fault without duplicating the operation.

Now replace the hash with a protected change. A reviewer sees the action. Approval is tied to the caller, normalized input and policy. A receipt records consumption so a duplicate request cannot simply replay it. If the external target changes and the process crashes, local history may be inconclusive. Reconciliation becomes part of the user experience.

This model also supports supervised agent tasks and versioned workflows. Local graphs reuse the coordinator, while a selected subset can go to a separate Durable service. The data-passing bug in a text template is a good example of why tests must inspect intermediate values. A completed status hid the wrong answer when the test input was already uppercase. Mixed-case input exposed the missing native source binding.

## Five-minute technical walkthrough

Use the two-minute explanation first. Then spend about a minute on each of these demonstrations.

1. **Isolation and credentials.** Open the project chapter and draw two projects with identical filenames. Explain why display names are inadequate and why a profile needs a stable identifier. Show where the bridge changes the epoch, where project paths are resolved and where the store checks scope. Follow a delayed click from the previous page. Explain that an account with direct OS access can still read files outside the project. Discuss why an external keyring reference is useful and why snapshots alone cannot recover that external secret.
2. **Evidence and recovery.** Draw the three-node local run from chapter 15 and read its actual observations aloud. Contrast the native format key with the local dollar-prefixed reference. Walk through a lost HTTP reply after Durable accepted a submission. Show why the receipt, native ID and original nonce matter. Then draw a worker that stops polling after receiving an assignment. Explain what the controller can infer, why the worker keeps receipts and how to verify an effect before retrying. State the limits of loopback tests.
3. **Release and qualification.** Draw the two executable paths converging on one asset tree. Show the role of WebView2, the installer input digest, Start shortcut, preserved profile and separate download assets. Explain why upgrading a temporary lower-version fixture is useful but incomplete. Compare the recorded 361-test run with the 14 focused checks in this handbook. Acknowledge incomplete external inference qualification, unsigned setup, missing physical multi-machine evidence and unavailable non-Windows desktops. Finish by describing one test you personally reran and what it cannot prove.

## Resume material

**PASCAL Universal Technical Workstation · AI-assisted desktop engineering project**

Python, SQLite, JavaScript, HTML/CSS, pywebview, WebView2, CodeMirror, PostgreSQL integration, PyInstaller, Inno Setup and Playwright.

Select only verifiable contributions. Add your actual role and a concrete review or test you performed to each selected statement.

- Defined shared GUI and CLI tool contracts with lifecycle and history requirements.
- Specified scoped approval, single-use review and project isolation behavior.
- Reviewed supervised graph orchestration and the separation of workflow order from input selection.
- Coordinated tests for interrupted operations, migrations and packaged Windows behavior.
- Maintained distinct installer and portable-delivery requirements with checksum verification.

[TEST VERIFIED] The fresh catalogue snapshot and focused tests are detailed in chapter 33. [DOCUMENTED] The final phase report records 361 cumulative tests. These are project-level observations, not personal productivity metrics. [docs/PHASE-15-16-REPORT.md L44](../../docs/PHASE-15-16-REPORT.md#L44).

## Technical interview bank

[INFERRED] Use the linked implementation chapters to verify each answer. Try the follow-up with the source open, then repeat without notes.


### 1. Why can a CLI-only import matter to the GUI?

The import graph executes decorators that populate the registry. Moving imports can silently leave a valid handler out of both catalogues. Compare cold-start counts in both entry paths. [Implementation and evidence](04-APPLICATION-STARTUP.md)

**Follow-up** — How would you distinguish a missing import from a scoped plugin?


### 2. What runs before the first DOM event?

The launcher initializes storage, creates session and coordinator state and binds a loopback server. The view can request state only after this succeeds. [Implementation and evidence](04-APPLICATION-STARTUP.md)

**Follow-up** — Which failure could happen before startup logging?


### 3. Why can browser mode work while native mode fails?

The server and HTML can work while WebView2 initialization or native dialog support fails. Browser mode exercises the HTTP boundary but skips native hosting. [Implementation and evidence](04-APPLICATION-STARTUP.md)

**Follow-up** — Which test proves the packaged window actually rendered?


### 4. What does a Tool object own?

It describes identity, fields, output, version and execution metadata. The registry and callable map are separate, so inspect both when a visible entry fails to dispatch. [Implementation and evidence](05-CORE-EXECUTION-ENGINE.md)

**Follow-up** — Where does a scoped extension obtain its handler?


### 5. Why return a run identifier first?

A synchronous HTTP response cannot provide progress during a slow handler. Jobs retains live completion while SQLite records durable transitions that remain inspectable after exit. [Implementation and evidence](05-CORE-EXECUTION-ENGINE.md)

**Follow-up** — What evidence survives loss of the in-memory result?


### 6. How would you test concurrent admission?

Hold one handler open, fill bounded slots and observe queue refusal. Count actual handler entries, then release the blocker and check that subsequent work can complete. [Implementation and evidence](05-CORE-EXECUTION-ENGINE.md)

**Follow-up** — What if one job owns a nested workflow?


### 7. Can a timeout safely trigger another copy?

The target may have changed before the deadline was noticed. Check the receipt and actual destination first. The retry policy limits eligible operations and compares prior request evidence. [Implementation and evidence](05-CORE-EXECUTION-ENGINE.md)

**Follow-up** — How should an invalid output after dispatch be classified?


### 8. Why is the launch token insufficient for a mutation?

It authenticates access to the local bridge. The engine still derives a caller, target, capability set and a policy decision for the requested action. [Implementation and evidence](06-PERMISSIONS-AND-SECURITY.md)

**Follow-up** — Where does a client-supplied approved flag lose any supposed authority?


### 9. What stops two consumers using one review?

The signed decision is consumed under a write transaction with a unique receipt. The concurrency test checks the stronger fact that only one handler actually ran. [Implementation and evidence](06-PERMISSIONS-AND-SECURITY.md)

**Follow-up** — Why test both receipts and call counts?


### 10. Why use both HMAC and AES-GCM?

The approval record needs verifiable integrity while preview content also needs confidentiality. The key material must remain private and recoverable with its ledger. [Implementation and evidence](06-PERMISSIONS-AND-SECURITY.md)

**Follow-up** — What happens if an old profile lacks its approval key?


### 11. How is permission revocation represented?

Global switches and revisions combine with scoped project policy. A changed fingerprint or policy invalidates a previously reviewed request at a live check. [Implementation and evidence](06-PERMISSIONS-AND-SECURITY.md)

**Follow-up** — Which effects can revocation no longer undo?


### 12. Why is a folder path a poor project identity?

Names can change and two roots can contain the same relative files. Stable registrations bind profile, grants and history while path validation checks the current target separately. [Implementation and evidence](07-PROJECTS-AND-ISOLATION.md)

**Follow-up** — What if the original path now points to a different directory?


### 13. Why pass a selection epoch?

An old tab can submit data after a user switches projects. The bridge compares the submitted epoch with current selection before interpreting relative fields. [Implementation and evidence](07-PROJECTS-AND-ISOLATION.md)

**Follow-up** — What else must a long-running view check on response?


### 14. Does archiving delete project files?

Registration lifecycle manages PASCAL state. Removal requires a closed scope, archived registration and exact confirmation. Treat credential and metadata loss separately from source files. [Implementation and evidence](07-PROJECTS-AND-ISOLATION.md)

**Follow-up** — What pending execution states block removal?


### 15. Is the agent planner itself a model?

suggest matches text against local rules, enabled roles and available tools. Optional model interpretation occurs downstream under a separate assignment. [Implementation and evidence](08-AGENTS-AND-ORCHESTRATION.md)

**Follow-up** — Which plan can run without credentials?


### 16. How do two agents coordinate?

Persist edges and prerequisites under one objective. The pump computes the completed set and schedules eligible work. Evidence passes through task records instead of an unconstrained chat loop. [Implementation and evidence](08-AGENTS-AND-ORCHESTRATION.md)

**Follow-up** — What happens to a join after one prerequisite fails?


### 17. Why version agent configuration?

A running assignment needs a stable meaning even if the builder is edited later. Live permission checks must still reject invalidated authority. [Implementation and evidence](08-AGENTS-AND-ORCHESTRATION.md)

**Follow-up** — How does reassignment differ from retry?


### 18. Why cannot every model use the same HTTP request?

Anthropic messages, Gemini generateContent and compatible chat APIs encode roles, authentication and results differently. Model discovery is a separate protocol path. [Implementation and evidence](09-AI-PROVIDER-ARCHITECTURE.md)

**Follow-up** — How would you add a provider with different rate-limit errors?


### 19. Does a feature badge prove support?

Metadata is interpreted from provider responses and can be incomplete. The chosen caller must also construct and parse that modality. Chat text success does not qualify vision or tool execution. [Implementation and evidence](09-AI-PROVIDER-ARCHITECTURE.md)

**Follow-up** — Which experiment path parses streamed data?


### 20. What did live model testing establish?

The older acceptance record describes one real OpenRouter interaction. Later synthetic experiments validate transport and UI behavior only. This investigation used no inference service. [Implementation and evidence](09-AI-PROVIDER-ARCHITECTURE.md)

**Follow-up** — What would qualify a model fallback without spending unexpectedly?


### 21. Why chunk documents instead of sending whole collections?

Chunks give bounded, citable units and allow scope filtering before selection. Overlap preserves boundary context but can introduce repeated evidence. [Implementation and evidence](10-KNOWLEDGE-MEMORY-AND-RAG.md)

**Follow-up** — How would you detect duplicate evidence?


### 22. Why reject a changed embedding profile?

Two vector spaces can be incompatible even when dimensions match. The retrieval check binds stored vectors to the selected profile before scoring. [Implementation and evidence](10-KNOWLEDGE-MEMORY-AND-RAG.md)

**Follow-up** — What still works offline after switching profiles?


### 23. How does hybrid scoring work?

Lexical and semantic components are combined with fixed weights and a priority or importance adjustment. Stable ID breaks ties. A high score is not factual verification. [Implementation and evidence](10-KNOWLEDGE-MEMORY-AND-RAG.md)

**Follow-up** — How can priority affect a weaker lexical match?


### 24. Does shell=False make a project build safe?

It avoids implicit shell parsing of the argument vector. A package build or project script can still execute arbitrary project logic with the account's privileges. [Implementation and evidence](11-DEVELOPMENT-WORKBENCH.md)

**Follow-up** — What would a stronger OS boundary require?


### 25. What prevents a stale editor save?

The workbench tracks source identity and compares current content before committing changes. A conflict should lead to reload or merge instead of overwriting newer bytes. [Implementation and evidence](11-DEVELOPMENT-WORKBENCH.md)

**Follow-up** — Which test would cover concurrent editors?


### 26. Why can a locally observed network report be incomplete?

OS visibility, platform support and capture privileges constrain what can be observed. The retention path may also reduce oversized reports to metadata. Preserve those distinctions. [Implementation and evidence](12-NETWORK-LABORATORY.md)

**Follow-up** — How would an offline fixture exercise truncation?


### 27. What does Verified mean in defensive review?

It is an evidence decision recorded by the review workflow. Severity and verification are separate. A report alone cannot demonstrate autonomous discovery or OS sandboxing. [Implementation and evidence](13-SECURITY-LABORATORY.md)

**Follow-up** — How can a subsequent assessment invalidate a previous conclusion?


### 28. Why require both a plan and authorization?

The plan captures intended target and impact. The review grants permission for a particular action. Revalidate both because provider state or profile generation may change. [Implementation and evidence](14-INFRASTRUCTURE-WORKSPACE.md)

**Follow-up** — Why can an inverse plan fail to restore prior state?


### 29. How did the original Durable template return a plausible wrong answer?

Dependency order let report run after format but the missing source still selected original input. All-uppercase test data concealed this. Mixed-case data forces the two paths to differ. [Implementation and evidence](15-AUTOMATION-AND-DURABLE.md)

**Follow-up** — Why preserve the legacy interpretation on saved versions?


### 30. What is the difference between $format and format?

Local Studio resolves a dollar-prefixed data reference against allowed dependencies. Native config.source expects an earlier step key. The adapter validates those grammars separately. [Implementation and evidence](15-AUTOMATION-AND-DURABLE.md)

**Follow-up** — Can a dependency alone select a previous output?


### 31. What should happen after a lost submission response?

Preserve the local receipt, nonce, workflow version and native key. Recover against the same intent and compare identity before exposing history. A fresh submission could multiply side effects. [Implementation and evidence](15-AUTOMATION-AND-DURABLE.md)

**Follow-up** — Why does a stable key not guarantee exactly-once external execution?


### 32. What gets installed from a Python-authored plugin?

The SDK emits validated JSON. The runtime understands declared operations, tool schemas and bounded pipelines. Authoring code is outside the supported package interpreter. [Implementation and evidence](16-PLUGIN-ECOSYSTEM.md)

**Follow-up** — How are host operations different from pure transforms?


### 33. What does a publisher pin add?

A valid signature connects bytes to a key. A locally trusted publisher and fingerprint pair connects the key to an expected identity. Neither establishes safe behavior. [Implementation and evidence](16-PLUGIN-ECOSYSTEM.md)

**Follow-up** — Which grant must still be checked after enablement?


### 34. Can disabling a plugin leave stale UI entries?

A cached view may still display earlier metadata. The runtime must check current scope and grants when resolving the tool. Refresh navigation for accurate feedback. [Implementation and evidence](16-PLUGIN-ECOSYSTEM.md)

**Follow-up** — How would you test a click after revocation?


### 35. Why is enrollment distinct from polling?

An unenrolled worker cannot already have a recognized client identity. The invitation and approval bootstrap that identity. The normal poll path can then require the issued certificate and current policy. [Implementation and evidence](17-REMOTE-WORKERS.md)

**Follow-up** — What should remain possible after certificate revocation?


### 36. What if a worker receives the same assignment twice?

Check the worker receipt and delivery state before treating a repeated message as new work. Treat a lost reply as uncertainty until the controller correlates evidence. [Implementation and evidence](17-REMOTE-WORKERS.md)

**Follow-up** — How do cancellation and disconnect interact?


### 37. What remains unproven by loopback?

Independent processes on one host can exercise TLS, message exchange and concurrency. They share network conditions, clock and operating system. Physical routing and Linux runtime still need separate qualification. [Implementation and evidence](17-REMOTE-WORKERS.md)

**Follow-up** — Which failure would a second clock reveal?


### 38. Can Operations diagnose a memory leak from a positive delta?

It observes sampled process RSS. Allocation bursts and caching can also increase RSS. Compare several workloads, sample intervals and process restarts before interpreting the trend. [Implementation and evidence](18-OPERATIONS-AND-OBSERVABILITY.md)

**Follow-up** — Which timestamps should be aligned with run IDs?


### 39. Why does restore create a new directory?

It prevents full restore from replacing the active database. A fresh path also permits inspection with schedules paused. References to real project directories can still be live. [Implementation and evidence](18-OPERATIONS-AND-OBSERVABILITY.md)

**Follow-up** — Which preferences-only path changes the current profile?


### 40. Can a snapshot restore provider access?

It restores selected local state and applicable ledger material. The OS credential vault, external services and project files have separate lifetimes. Restore access only through trusted account procedures. [Implementation and evidence](18-OPERATIONS-AND-OBSERVABILITY.md)

**Follow-up** — What if snapshot.key was lost?


### 41. Why take an immediate migration lock?

Two processes could otherwise both observe an old version before changing schema. Acquiring write intent before the version check serializes competing migrations. [Implementation and evidence](19-DATABASE-AND-PERSISTENCE.md)

**Follow-up** — Why might WAL setup still need separate busy handling?


### 42. Why inspect more than user_version?

The extension and operations table families use independent version rows. A database at version 12 can still differ in their presence. Read all three ledgers before diagnosing compatibility. [Implementation and evidence](19-DATABASE-AND-PERSISTENCE.md)

**Follow-up** — Where does recovery run relative to commit?


### 43. Why avoid copying a running SQLite file?

Committed data may remain in WAL. Use a supported consistent snapshot or close every owner and preserve the whole profile including key material. [Implementation and evidence](19-DATABASE-AND-PERSISTENCE.md)

**Follow-up** — Why test a restored copy instead of assuming file copy success?


### 44. Do the two workstation appearances need separate APIs?

Both use the same app.js client and server. The preference value changes root classes, layout and display choices. Authorization stays on the Python side. [Implementation and evidence](20-UI-AND-FRONTEND-ENGINEERING.md)

**Follow-up** — How would you test a feature under both layouts?


### 45. Why distinguish HTTP failure from application failure?

A rejected session returns a transport error. A normal HTTP response can contain ok false, including a pending review. Only the latter can carry an actionable review request. [Implementation and evidence](20-UI-AND-FRONTEND-ENGINEERING.md)

**Follow-up** — How do you avoid reopening the same review indefinitely?


### 46. How would you make a new button accessible?

Use a native button, keyboard focus and a labelled status output. Disable repeated clicks while awaiting the operation and guard stale responses. Exercise narrow views and reduced motion. [Implementation and evidence](20-UI-AND-FRONTEND-ENGINEERING.md)

**Follow-up** — Why use textContent for tool output?


### 47. How should historical test totals be presented?

Each later suite can include prior tests. Report the 361 cumulative result with its report and distinguish the 14 fresh selections. Do not add upstream, browser and package counts into that total. [Implementation and evidence](22-TESTING-AND-VERIFICATION.md)

**Follow-up** — Which of the fresh checks required a running Durable server?


### 48. What is a meaningful integration assertion?

Assert observable effects across boundaries. For example verify actual propagated input, output and receipt in a local workflow. A saved definition alone tests translation and storage only. [Implementation and evidence](22-TESTING-AND-VERIFICATION.md)

**Follow-up** — What test input would catch accidental reuse?


### 49. Why should users keep the whole portable folder?

The collection has two launchers and shared dependencies and UI assets. Moving only the EXE can break imports or asset loading. Setup uses a verified copy of the collection. [Implementation and evidence](23-BUILD-PACKAGING-AND-RELEASE.md)

**Follow-up** — Which file controls selection of the console branch?


### 50. What can a matching SHA-256 establish?

The sampled bytes match the reference digest. It does not authenticate a publisher who supplied both file and checksum. Setup was unsigned at inspection. [Implementation and evidence](23-BUILD-PACKAGING-AND-RELEASE.md)

**Follow-up** — How would you qualify a new compiler output?


### 51. Is the installer upgrade trial equivalent to a real legacy upgrade?

The lower-version fixture used current payload bytes. It exercises version checks, replacement and shortcuts but not every historical schema or dependency layout. [Implementation and evidence](23-BUILD-PACKAGING-AND-RELEASE.md)

**Follow-up** — What separate test covers old database structure?


### 52. Does GitHub Pages build PASCAL?

The local generator copies verified files into static output. Pages publishes the separate website tree. A Pages success cannot prove a native executable starts. [Implementation and evidence](24-WEBSITE-AND-DEPLOYMENT.md)

**Follow-up** — Where would you change an artifact hash?


### 53. Can you claim source availability from the website repository?

The checkout contains generated publication files. Its two commits cannot recover desktop development history. The release repository and tag are separately unset in the manifest. [Implementation and evidence](24-WEBSITE-AND-DEPLOYMENT.md)

**Follow-up** — How would you verify an actual GitHub Releases download?

---

[Handbook](README.md) · [Previous](28-DEVELOPER-LEARNING-ROADMAP.md) · [Next](30-GLOSSARY.md)

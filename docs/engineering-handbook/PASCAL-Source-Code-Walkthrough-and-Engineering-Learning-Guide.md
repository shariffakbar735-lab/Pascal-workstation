# PASCAL · Source Code Walkthrough and Engineering Learning Guide

# 01 Find your way through the source

Open two panes. Keep the source editor on the left and an empty trace sheet on the right. Your first assignment is to predict what happens between clicking Run tool and seeing a digest. Write down the file, function, incoming value, outgoing value and one way each boundary could fail. Check your prediction against the snippets, then the debugger.

## How to use this course

[SOURCE VERIFIED] marks code read in this checkout. Snippets are consecutive original lines with common indentation removed. Explanations directly below them apply to that excerpt. Paths link into the adjacent project. Use the printed line in your editor if your viewer blocks file links.

[DOCUMENTED] identifies a prior record. [TEST VERIFIED] identifies an actual measured result with its scope. [LIVE VERIFIED] is reserved for a live external check. None was required here. [INFERRED] marks teaching examples, predictions and recommendations. [UNKNOWN] marks missing evidence and [UNVERIFIED] marks behavior still requiring a test. All labs and proposed changes are INFERRED unless explicitly marked. No project patch accompanies this course.

## Build a safe practice session

Start PowerShell in a private development copy, at the directory containing pyproject.toml. Keep the same terminal. Use Python 3.11 or later. Create the environment once. Installation may contact package repositories. If you have an existing development interpreter, set $py to its absolute path and skip installation. Never select the normal profile for exercises.

```powershell
Get-Location
Get-ChildItem -Name
python -m venv .venv
$py = (Resolve-Path .\.venv\Scripts\python.exe).Path
& $py -m pip install -e .
$env:PASCAL_DATA_DIR = Join-Path $env:TEMP ('pascal-learn-' + [guid]::NewGuid())
$env:PASCAL_WORKER_HOME = Join-Path $env:TEMP ('worker-learn-' + [guid]::NewGuid())
$env:PYTHONPATH = (Get-Location).Path
& $py -m pascal tools describe hash.text
```

The dot means the current directory. -m resolves an installed module through the chosen Python. The call operator & executes the path held in $py. A new GUID gives each profile its own destination. A data directory cannot isolate keyring, machine permissions or external programs. Use a disposable account for system tests. Keep credentials out of exercises.

## Start at a string the user can see

[INFERRED] Use these searches in order. Select-String returns the matching filename and line. -SimpleMatch treats a dot literally. -Context 2,4 adds two preceding and four following lines. Recurse enumerates descendants. Limit the folder before widening the query.

```powershell
Get-ChildItem .\pascal -File -Recurse -Filter *.py |
  Select-String -SimpleMatch 'hash.text'
Select-String .\pascal\ui\workspaces.js -SimpleMatch 'Run tool' -Context 2,4
Select-String .\pascal\engine.py -Pattern '^def |^class '
Get-ChildItem .\tests -Filter *.py | Select-String -SimpleMatch 'hash.text'
Get-Content .\pyproject.toml
& $py -B -c "import ast,pathlib; p=pathlib.Path('pascal/engine.py'); print([(n.name,n.lineno) for n in ast.parse(p.read_text(encoding='utf8')).body if hasattr(n,'name')])" 
```

The Python command parses syntax without importing engine. Look for prepare and _dispatch. An import could execute registrations. A parse only gives structure. Follow project.scripts in the TOML to CLI main, project.gui-scripts to desktop launch and dynamic dependencies to requirements.txt. Compare with the installed environment using chapter 15.

[SOURCE VERIFIED] [pyproject.toml L13](../../pyproject.toml#L13)–20

```toml
[project.scripts]
pascal = "pascal.cli:main"

[project.gui-scripts]
pascal-workstation = "pascal.desktop:launch"

[tool.setuptools.dynamic]
dependencies = {file = ["requirements.txt"]}
```

## Editor route

[INFERRED] In VS Code open the root folder. Ctrl+P opens a filename. Append :347 to workspaces.js or use Ctrl+G for a line. Ctrl+Shift+O lists symbols, F12 jumps to a known definition, Shift+F12 finds references, Alt+Left returns. Use Ctrl+Shift+F for string-based dispatch. Limit search to pascal/**,tests/**. An editor cannot reliably follow a registry key from a form to a Python decorator.

| Area | Find first | Why |
|---|---|---|
| Desktop | workstation.py, pascal/desktop.py | Window and HTTP lifetime |
| Views | pascal/ui/index.html, app.js, workspaces.js | Script order, router and rendering |
| Backend | pascal/cli.py, engine.py, permissions.py | Registration and authority |
| State | pascal/store.py, lifecycle.py | Migration and runtime records |
| Delivery | PASCAL.spec, packaging/, website/ | Build inputs and distribution |
| Tests | tests/test_*.py, tests/*smoke.py | Assertions and environment checks |

Start with the smallest test that names your behavior. Read its setup and final assertion before its implementation. Identify the action between them. If the test patches a dependency, mark the boundary where its proof ends. Use handbook chapters 31 and 32 as lookup tables when the call is dynamic.


## Read the process boundaries

[SOURCE VERIFIED] Read the arrows as dependencies. A desktop preference request can reach a manager directly. The hash operation follows Jobs into the shared engine. The CLI joins at the engine. The engine uses policy and lifecycle services before and around authorized work. A database row describes local evidence. It cannot serve as proof of an external response.

```mermaid
flowchart TD
    UI[Webview or browser] --> HTTP[Desktop dispatch]
    HTTP --> JOB[Desktop jobs]
    HTTP --> MAN[Profile managers]
    JOB --> ENG[Shared tool engine]
    CLI[CLI invocation] --> ENG
    ENG --> AUTH[Policy and review]
    ENG --> RUN[Run lifecycle]
    ENG --> TOOL[Authorized handler]
    RUN --> DB[SQLite profile]
    MAN --> DB
    AUTH --> DB
    TOOL --> EXT[Local or external service]
```

Trace the left and right routes using pascal/desktop.py lines 145–155 and 223–234, pascal/cli.py line 402 and pascal/engine.py lines 274–300. As an exercise mark the only path that can run without a browser, then identify the process that owns the profile.

# 02 Trace a click from form to digest

[INFERRED] Select Cryptography and Hash generator, choose sha256 and type PASCAL with no newline. Before clicking, draw two columns labelled immediate reply and eventual result. A common debugging mistake is expecting both columns to contain the digest.

[SOURCE VERIFIED] The sequence compresses the background job and polling loop. The handler can finish before the first poll. Polling never triggers the hash itself.

```mermaid
sequenceDiagram
    autonumber
    User->>Form: Submit the selected text
    Form->>Desktop: POST submit_run
    Desktop->>Jobs: Create a prepared request
    Jobs->>Engine: Run under copied context
    Engine->>Store: Validate and record transitions
    Engine->>Tool: Call hash_text after authorization
    Form->>Desktop: Poll run_result by ID
    Desktop->>Form: Return the completed value
```

### 01   Load the code before finding the button

[SOURCE VERIFIED] [pascal/ui/index.html L13](../../pascal/ui/index.html#L13)–17

```html
<script defer src="icons.js"></script>
<script defer src="interface.js"></script>
<script defer src="app.js"></script>
<script defer src="workspaces.js"></script>
<script defer src="projects.js"></script>
```

Deferred scripts share browser globals. Read app.js before workspaces.js. The static HTML defines the content target at line 66. The actual button is constructed later. Searching the HTML for Run tool will miss it.

### 02   Resolve a selection

[SOURCE VERIFIED] [pascal/ui/app.js L434](../../pascal/ui/app.js#L434)–439

```javascript
function openTool(id) {
  const t = toolBy(id);
  if(!t) return status("This tool is no longer available. Refresh the workspace.");
  if(t.group==="Automation Studio")return openPage(t.group,["studio.health","studio.timeline","studio.durable"].includes(id)?"studio:10":"studio:0");
  openPage(t.group, id);
}
```

openTool receives an ID. toolBy looks up metadata. Missing metadata ends this route with status feedback. hash.text is outside the Studio special case, so follow openPage(t.group, id).

### 03   Find the first render

[SOURCE VERIFIED] [pascal/ui/app.js L401](../../pascal/ui/app.js#L401)–409

```javascript
let page = pages.get(name);
if (!page) {
  page = document.createElement("article");
  page.dataset.page = name;
  pages.set(name, page);
  render(page, name);
}
$("#content").replaceChildren(page);
activePage = page;
```

A cached page is reused. With a cache miss the application creates an article, stores it and calls render. replaceChildren swaps the visible article. Follow render at line 443 to workspace at line 464, then workspaces.js line 166. If a breakpoint never fires, check the cached page.

### 04   Select a specification

[SOURCE VERIFIED] [pascal/ui/workspaces.js L168](../../pascal/ui/workspaces.js#L168)–174

```javascript
function toolPage(p, name) {
  const group = toolGroup(name),
    spec = group.find((t) => t.id === selectedTools[name]) || group[0];
  if (!spec) {
    setPage(p, heading(name) + sectionLinks(NAV[parentOf(name)]));
    return;
  }
```

toolGroup supplies metadata. find matches the selected ID and falls back to the first item. An empty group renders links and returns. Confirm spec.id before debugging the handler.

### 05   Read the generated HTML

[SOURCE VERIFIED] [pascal/ui/workspaces.js L238](../../pascal/ui/workspaces.js#L238)–241

```javascript
spec.fields.map((f) => fieldHtml(f)).join("") +
'<div class="actions"><button class="primary" type="submit">' +
(isAPI ? "Send request" : "Run tool") +
"</button>" +
```

fieldHtml converts each field to an input control. The submit type triggers the form event. isAPI selects a different label for API Testing. This example takes Run tool.

### 06   Catch the actual click

[SOURCE VERIFIED] [pascal/ui/workspaces.js L337](../../pascal/ui/workspaces.js#L337)–348

```javascript
form.onsubmit = async (e) => {
  e.preventDefault();
  if (run.disabled) return;
  const args = dataOf(form);
  run.disabled = true;
  const start = performance.now();
  out.innerHTML = '<p class="empty" role="status">Running ' + esc(spec.name) + "…</p>";
  $("[data-result-actions]", p).hidden = true;
  status("Running " + spec.name);
  try {
    result = await api("run", { id: spec.id, args });
    out.innerHTML = resultView(result);
```

preventDefault stops page navigation. The disabled guard limits accidental repeats. dataOf reads named fields. The running placeholder appears before await. On resolution the raw result goes to resultView. Stop on line 347 and inspect only spec.id and the synthetic args.

### 07   Identify the wire data

[SOURCE VERIFIED] [pascal/ui/workspaces.js L83](../../pascal/ui/workspaces.js#L83)–85

```javascript
function dataOf(form) {
  return Object.fromEntries(new FormData(form));
}
```

FormData yields pairs. Object.fromEntries produces a plain object. For this run expect algorithm and text. Changing only a control label leaves the key unchanged. Renaming the control can break validation.

### 08   Translate the public operation

[SOURCE VERIFIED] [pascal/ui/app.js L142](../../pascal/ui/app.js#L142)–146

```javascript
async function requestDesktop(op, data, observe) {
  let message = await rpc(op === "run" ? "submit_run" : op, data);
  if (op === "run" && message.ok) message = await collectRun(message.result, observe);
  if (
    message.code === "approval_required" &&
```

api delegates to requestDesktop. The ternary changes run to submit_run. On success message.result is an identifier. collectRun consumes that identifier. A pending approval enters a different branch.

### 09   Cross the language boundary

[SOURCE VERIFIED] [pascal/ui/app.js L103](../../pascal/ui/app.js#L103)–114

```javascript
async function rpc(op, data) {
  const response = await fetch("/api", {
    method: "POST",
    headers: { "Content-Type": "application/json", "X-Pascal-Session": token || "" },
    body: JSON.stringify({ op, data, epoch: state?.epoch ?? -1 }),
  });
  if (!response.ok)
    throw Error(
      response.status === 403
        ? "Session expired. Reopen PASCAL from the desktop launcher."
        : "Cannot reach the local engine.",
    );
```

rpc sends JSON over loopback. The header proves possession of this desktop session. The epoch binds the selected view. HTTP failure throws before application JSON is interpreted. Never copy the session header into notes.

### 10   Inspect Handler.do_POST

[SOURCE VERIFIED] [pascal/desktop.py L604](../../pascal/desktop.py#L604)–625

```python
origin = self.headers.get("Origin")
if (
    not self.valid_host()
    or (origin and origin != "http://" + self.headers["Host"])
    or not hmac.compare_digest(
        self.headers.get("X-Pascal-Session", ""), desktop.token
    )
    or self.path != "/api"
):
    self.send_error(403)
    return
try:
    size = int(self.headers.get("Content-Length", "0"))
    if not 0 < size <= 2000000:
        raise ValueError("Request exceeds the workstation limit.")
    payload = json.loads(self.rfile.read(size))
    value = desktop.dispatch(
        payload["op"],
        payload.get("data", {}),
        epoch=payload.get("epoch", -1 if payload["op"] == "state" else 0),
    )
    response = {"ok": True, "result": value}
```

Host, supplied Origin, session and path are checked before reading the body. A transport rejection returns 403. The byte limit precedes JSON decoding. dispatch receives op, data and epoch, not an arbitrary Python function name.

### 11   Exclude stale submissions

[SOURCE VERIFIED] [pascal/desktop.py L99](../../pascal/desktop.py#L99)–106

```python
if (
    epoch is not None
    and epoch != self.epoch
    and not (op == "state" and epoch == -1)
):
    raise PermissionError(
        "Project selection changed. Reload the workstation."
    )
```

Desktop.dispatch compares the request epoch under the selection lock. Only initial state gets the special exception. A stale click cannot quietly target a different project. Follow projects.use at line 134 into _dispatch.

### 12   Construct an ExecutionRequest

[SOURCE VERIFIED] [pascal/desktop.py L223](../../pascal/desktop.py#L223)–233

```python
if op == "submit_run":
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

The branch extracts id, args and optional controls. GUI origin and session come from the desktop. jobs.submit owns admission. A missing id fails before handler lookup. Do not confuse this route with the synchronous run branch at line 276.

### 13   Transfer ownership to the pool

[SOURCE VERIFIED] [pascal/jobs.py L46](../../pascal/jobs.py#L46)–50

```python
prepared = engine.prepare(request)
run = prepared[-1]
try:
    future = self.pool.submit(
        copy_context().run, engine.execute_prepared, *prepared
```

prepare runs before worker submission. The final tuple element is the lifecycle object. copy_context carries scope into a pool thread. The UI receives a handle while execution can continue.

### 14   Find two distinct lookups

[SOURCE VERIFIED] [pascal/engine.py L151](../../pascal/engine.py#L151)–155

```python
def prepare(request):
    if isinstance(request.inputs, dict):
        request = replace(request, inputs=request.inputs.copy())
    spec = REGISTRY.get(request.tool_id)
    handler = HANDLERS.get(request.tool_id)
```

The inputs dictionary is copied. REGISTRY supplies the specification and HANDLERS supplies the function. For a built-in like hash.text both exist. A plugin may take an additional resolution path.

### 15   Read the field schema

[SOURCE VERIFIED] [pascal/toolkit.py L30](../../pascal/toolkit.py#L30)–32

```python
TEXT = f("text", "Input text", "area")
ALGOS = ["sha256", "sha512", "sha1", "md5"]
ALGO = choice("algorithm", "Algorithm", ALGOS)
```

TEXT uses the area control. ALGOS enumerates choices and ALGO calls the choice helper. Inspect tools describe hash.text to see the effective default. The string sha256 must match exactly.

### 16   Understand the decorator before execution

[SOURCE VERIFIED] [pascal/toolkit.py L176](../../pascal/toolkit.py#L176)–186

```python
@tool(
    "hash.text",
    "Hash generator",
    "Cryptography",
    "Generate a message digest of UTF-8 text. MD5 and SHA-1 are for legacy checksums.",
    [ALGO, TEXT],
    "text",
    automated=True,
)
def hash_text(algorithm, text):
    return hashlib.new(algorithm, text.encode()).hexdigest()
```

Registration happens when the module loads. The ID, group, fields and text output describe the callable. The final line encodes the supplied string and converts the digest to hexadecimal. The body runs only when called.

### 17   Follow the registration closure

[SOURCE VERIFIED] [pascal/engine.py L110](../../pascal/engine.py#L110)–125

```python
def register(fn):
    if id in REGISTRY:
        raise RuntimeError(f"Duplicate tool: {id}")
    REGISTRY[id] = Tool(
        id,
        name,
        group,
        description,
        list(fields),
        output,
        permission,
        network,
        automated,
        platforms=platforms,
    )
    HANDLERS[id] = fn
```

register receives the decorated function. A duplicate ID raises immediately. The Tool object stores descriptive data. HANDLERS keeps the function reference. Follow prepare back to line 172 where a Run joins the tuple.

### 18   Locate durable admission

[SOURCE VERIFIED] [pascal/lifecycle.py L315](../../pascal/lifecycle.py#L315)–319

```python
"""INSERT INTO runs(run_id,parent_run_id,root_id,step,depends_on,account,caller_id,
caller_type,tool_id,tool_version,arguments,created,state,owner_pid,owner_birth,owner_session,
timeout,attempt,retry_of,retry_digest,retry_limit,project_id)
VALUES(?,?,?,?,?,?,?,?,?,?,?,?, 'created',?,?,?,?,?,?,?,?,?)""",
(
```

The INSERT column list establishes run_id, parent, root and request metadata. Consult Run.__init__ for the bound values and duplicate key checks. Admission occurs before the handler starts. A row alone cannot prove success.

### 19   Follow the prepared tuple

[SOURCE VERIFIED] [pascal/engine.py L175](../../pascal/engine.py#L175)–182

```python
def execute_prepared(request, spec, handler, run):
    for retry in range(run.config["retries"] + 1):
        try:
            return _dispatch(request, spec, handler, run)
        except (ConnectionError, TimeoutError) as exc:
            if (
                isinstance(exc, lifecycle.DeadlineExceeded)
                or not run.started
```

execute_prepared calls _dispatch inside a bounded retry loop. A rejected argument is not a connection failure. Check the remaining conditions and SAFE set before predicting any automatic retry.

### 20   Test the rejection boundary

[SOURCE VERIFIED] [pascal/engine.py L250](../../pascal/engine.py#L250)–271

```python
if spec is None:
    raise ValueError(f"Unknown tool: {id}")
failure_code = "invalid_input"
inputs = {} if inputs is None else inputs
if not isinstance(inputs, dict) or set(inputs) - {
    f["key"] for f in spec.fields
}:
    raise ValueError(
        "Unexpected tool arguments. Check the tool's input fields."
    )
values = {}
for f in spec.fields:
    value = inputs.get(f["key"], f["default"])
    if not isinstance(value, str) or len(value) > 1000000:
        raise ValueError(f"{f['label']} must be text under 1 MB.")
    if f["required"] and not value.strip():
        raise ValueError(f"Enter {f['label'].lower()}.")
    if f["choices"] and value not in f["choices"]:
        raise ValueError(f"Choose a supported {f['label'].lower()}.")
    values[f["key"]] = value
failure_code = "permission_denied"
if parent_run_id and source in permissions.DIRECT:
```

Unknown specification and unexpected argument keys fail early. The loop applies defaults, checks strings, length, required values and choices. A nested direct caller is rejected separately. Supply an invalid algorithm in the study CLI and predict which check wins.

### 21   Ask permission

[SOURCE VERIFIED] [pascal/engine.py L274](../../pascal/engine.py#L274)–283

```python
action = permissions.describe(spec, values, caller)
try:
    receipt = permissions.authorize(
        action, values, run_id, parent_run_id, request.approval_id
    )
except permissions.PendingApproval as pending:
    approval_id = pending.approval_id
    pending_review = pending.run_id == run_id
    raise
except sqlite3.Error:
```

describe computes an action for the normalized target and caller. authorize may return a receipt or raise PendingApproval. This local digest needs no network or file modification. Policy and caller checks still apply.

### 22   Find the exact handler call

[SOURCE VERIFIED] [pascal/engine.py L288](../../pascal/engine.py#L288)–300

```python
attempt.start(action)
if consumed:
    permissions.check_dispatch(spec, values, action, receipt)
    attempt.check()
elif (
    action.project_id or permissions.agent_claim.get() or request.plugin_id
) and permissions.describe(spec, dict(values), caller) != action:
    raise PermissionError("Project changed before dispatch.")
failure_code = "handler_error"
attempt.effect = consumed
caller_token = permissions.active_caller.set(caller)
try:
    result = handler(**values)
```

The attempt starts. A consumed receipt gets another dispatch check. Scoped calls can require a fresh action comparison. active_caller is installed before keyword expansion. Step into handler on line 300 and you reach hash_text.

### 23   Validate the return type

[SOURCE VERIFIED] [pascal/engine.py L312](../../pascal/engine.py#L312)–316

```python
failure_code = "invalid_output"
types = {"object": dict, "array": list, "text": str}
if not isinstance(result, types[spec.output]):
    raise ValueError("Tool returned an unexpected result type.")
json.dumps(result, allow_nan=False)
```

The declared text output maps to str. JSON serialization rejects unsupported or nonfinite content. A handler can finish computing and still fail the contract.

### 24   Separate the value from the ledger

[SOURCE VERIFIED] [pascal/engine.py L366](../../pascal/engine.py#L366)–379

```python
else:
    completed = True
    return ExecutionResult(run_id, parent_run_id, result, approval_id)
finally:
    permissions.active_run.reset(token)
    lifecycle.current.reset(context)
    if not pending_review:
        try:
            attempt.finish(
                "completed" if completed else final_state,
                None if completed else failure_code,
                spec.output if completed else None,
                uncertain,
            )
```

ExecutionResult wraps identity and value. finally resets active context and attempts to finish the run even on return. Pending review has a separate transition. The output kind recorded here cannot reconstruct the original input. Look at store.record on line 399 for optional activity.

### 25   Collect from the right scope

[SOURCE VERIFIED] [pascal/jobs.py L103](../../pascal/jobs.py#L103)–110

```python
def result(self, rid):
    with self.lock:
        if rid not in self.tasks or self.tasks[rid][2] != store.scope.get():
            raise ValueError(
                "Result already collected, expired or owned by another desktop."
            )
        future = self.tasks[rid][0]
        if not future.done():
```

Jobs.result checks live task ownership. An incomplete future yields status rather than the final text. Later lines pop a completed task and return its value. Repeating a collection after removal can fail even though the run remains in history.

### 26   Watch the polling loop

[SOURCE VERIFIED] [pascal/ui/app.js L117](../../pascal/ui/app.js#L117)–127

```javascript
async function collectRun(id, observe) {
  for (;;) {
    const reply = await rpc("run_result", { run_id: id });
    if (!reply.ok) return reply;
    if (reply.result.ready) return { ok: true, result: reply.result.value };
    const run = reply.result.run;
    if (observe) await observe(id, run);
    status(run.tool_id + " · " + run.state + " · " + runProgress(run) + " · Execution History");
    await new Promise((done) => setTimeout(done, 250));
  }
}
```

Each request names run_id. An application error returns immediately. ready unwraps the value. Otherwise status is refreshed, then the loop waits 250 ms. The loop does not resubmit the operation.

### 27   Close the loop

[SOURCE VERIFIED] [pascal/ui/workspaces.js L374](../../pascal/ui/workspaces.js#L374)–382

```javascript
  status(spec.name + " completed");
} catch (err) {
  out.innerHTML = errorBox(err);
  status(spec.name + " failed");
} finally {
  run.disabled = false;
  $("[data-duration]", p).textContent = Math.round(performance.now() - start) + " ms";
  await afterRun().catch((err) => status(err.message));
}
```

Read together with lines 347–348. The view handles failure separately from success. finally restores the button, records duration and calls afterRun. Inspect resultView at app.js line 230 if Python produced the right value but the display is wrong.

## Your prediction sheet

[TEST VERIFIED] The earlier source CLI exercise in handbook chapter 33 reported the following digest. This establishes a CLI example only. A graphical click was traced in source for this course.

```powershell
& $py -m pascal run hash.text --text PASCAL
& $py -m pascal runs list
```

```text
541c11e447ad7beaf176d3223ca61f4f9d547b78bd0cec8b6edb590f6721d646
```

Checkpoint — explain why the same text plus a trailing newline yields a different digest, why a run ID can exist before validation, and why the CLI can succeed while a stale browser request fails.


# 03 Read ten more paths in the debugger

[SOURCE VERIFIED] Follow the numbered stops inside each case. They are selected observation points. Calls between them can cross event handlers, transactions or process boundaries. A sequence arrow represents a message or data transfer. It need not be a direct function call. [INFERRED] Use the questions to predict a result before stepping further. Use tests or local fixtures for actions involving files, peers or external APIs.

```mermaid
sequenceDiagram
    autonumber
    Editor->>Client: Save preference fields
    Client->>Desktop: Send prefs
    Desktop->>Store: Validate and update profile
    Desktop->>Client: Return merged choices
    Client->>Layout: Apply interface classes
```

## 01   Switch the interface

Watch state.prefs.interface in the browser. Inspect the root element before and after saving.

### 01   Submit the preferences form

[SOURCE VERIFIED] [pascal/ui/interface.js L233](../../pascal/ui/interface.js#L233)–238

```javascript
if("shortcuts" in values)values.shortcuts=values.shortcuts==="Enabled";
b.disabled=true;
try{
  await preferences(values);
  if("navigation" in values)resetTree();
  drawTree();
```

Look for the await on preferences(values). A pending promise means local DOM state may differ from persisted settings. Follow the function into app.js.

### 02   Replace client state

[SOURCE VERIFIED] [pascal/ui/app.js L344](../../pascal/ui/app.js#L344)–353

```javascript
async function preferences(values) {
  state.prefs = await api("prefs", values);
  if("network" in values||"modifications" in values){
    const fresh=await api("state");
    if(state.epoch!==fresh.epoch)return location.reload();
    state=fresh;
    syncExtensionNav();
    for(const key of ["Built-in Tools","Command Center"])pages.delete(key);
  }
  applyPrefs();
```

The returned preferences replace the old object. A network or modifications change also refreshes state. An appearance-only change proceeds to applyPrefs without rebuilding the entire backend.

### 03   Reject unknown keys

[SOURCE VERIFIED] [pascal/desktop.py L307](../../pascal/desktop.py#L307)–312

```python
if (
    not isinstance(d, dict)
    or set(d) - allowed - presentation.CHOICES.keys()
):
    raise ValueError("Unknown preference.")
return presentation.update(d)
```

The prefs branch compares input keys with declared choices and the allowlist. A misspelled field is a backend error. Trace the return through presentation.update.

### 04   Store validated values

[SOURCE VERIFIED] [pascal/presentation.py L64](../../pascal/presentation.py#L64)–68

```python
def update(values):
    for key, value in values.items():
        if key in CHOICES and value not in CHOICES[key]:
            raise ValueError("Unsupported interface preference: " + key)
    return preferences(store.update_profile(values))
```

The preferences helper normalizes the profile. Follow store.update_profile to find its persistence boundary. Check saved appearance after closing the study session.

### 05   Inspect the class list

[SOURCE VERIFIED] [pascal/ui/interface.js L120](../../pascal/ui/interface.js#L120)–127

```javascript
function standardView(){
  const p=state.prefs,r=document.documentElement;
  r.classList.toggle("modern",modern());
  r.classList.toggle("advanced",advanced());
  r.classList.toggle("still",p.motion==="Reduced");
  r.classList.toggle("terminal-right",p.terminalPlacement==="Right");
  r.dataset.layout=p.panelLayout;
  r.style.setProperty("--base-size",p.fontSize+"px");
```

standardView toggles modern and advanced separately. One is visual appearance and one is experience. Trace .modern rules in interface.css. Neither class changes Python permissions.

**Check yourself** — Explain why CSS changes can disappear when another selector wins, even if the stored value is correct.

## 02   Open a project

Predict what happens if an old page tries to use its original relative path after switching.

### 01   Start with the ID

[SOURCE VERIFIED] [pascal/ui/projects.js L8](../../pascal/ui/projects.js#L8)–13

```javascript
if (pages.get("Development Workbench")?.dirty?.()) throw Error("Save or close edited files and finish active tasks in Development Workbench first.");
if (pages.get("Infrastructure Workspace")?.dirty?.()) throw Error("Finish infrastructure operations and save or discard configuration changes first.");
await api("project_switch", { id });
// A new document clears request buffers, previews, console and editor state.
sessionStorage.setItem("pascal.projects", "1");
location.reload();
```

Find project_switch. The id is a registration key. A display label or directory string is not a substitute. Follow Desktop.dispatch before looking inside _dispatch.

### 02   Inspect selection ownership

[SOURCE VERIFIED] [pascal/desktop.py L107](../../pascal/desktop.py#L107)–122

```python
if op == "project_switch":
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
```

operator is checked first. A native shell can block switching. Opening the project precedes changing project_id. Incrementing epoch makes earlier requests stale. plan_lock protects removal of cached plans.

### 03   Observe opening history

[SOURCE VERIFIED] [pascal/projects.py L165](../../pascal/projects.py#L165)–171

```python
def opened(pid):
    operator()
    with store.db() as c:
        c.execute("BEGIN IMMEDIATE")
        p = get(pid, c=c)
        root(p)
        c.execute("UPDATE projects SET opened=? WHERE id=?", (time.time(), pid))
```

Read opened together with get and _log. The project must still be accessible. A successful open updates the evidence used for recency.

### 04   Bind later requests

[SOURCE VERIFIED] [pascal/desktop.py L132](../../pascal/desktop.py#L132)–135

```python
        with projects.use(self.project_id):
            return self.state()
with projects.use(pid):
    return self._dispatch(op, d)
```

The with statement limits which scope the next operation sees. Read projects.use for cleanup. A new thread needs explicit context propagation.

**Check yourself** — Identify which guard rejects an old epoch and which routine validates a path under a current root.

```mermaid
sequenceDiagram
    autonumber
    User->>Engine: Request protected action
    Engine->>Ledger: Persist pending review
    User->>Reviewer: Inspect and decide
    User->>Engine: Repeat exact request with approval ID
    Engine->>Ledger: Consume once and recheck
    Engine->>Handler: Begin authorized work
```

## 03   Review a protected copy

Use the existing concurrent-consumer test. Never point a training copy at a personal file.

### 01   Identify the action

[SOURCE VERIFIED] [pascal/permissions.py L357](../../pascal/permissions.py#L357)–360

```python
if tool == "files.copy":
    capabilities.add("file.create")
elif tool == "project.edit":
    capabilities.add("file.modify")
```

Check the files.copy branch in describe. The protected target is derived from arguments. The project and caller still constrain what can be proposed.

### 02   Notice the second submission

[SOURCE VERIFIED] [pascal/ui/app.js L145](../../pascal/ui/app.js#L145)–153

```javascript
if (
  message.code === "approval_required" &&
  ["run", "ai_run", "shell_open", "clear_history", "export","provider_guide"].includes(op) &&
  !data.approval_id
) {
  const decision = await reviewApproval(message.approval_id, true);
  if (decision !== "approved") throw Error("Operation " + decision + ".");
  return api(op, { ...data, approval_id: message.approval_id }, observe);
}
```

A supported request receiving approval_required enters review. Only an approved decision leads to resubmission with approval_id. Keeping the original data matters because a changed target is a new intent.

### 03   Read the reviewer boundary

[SOURCE VERIFIED] [pascal/permissions.py L951](../../pascal/permissions.py#L951)–962

```python
def decide(self, approval_id, decision, review_token):
    if decision not in {"approved", "rejected", "cancelled"}:
        raise ValueError("Choose approve, reject or cancel.")
    with store.db() as c:
        c.execute("BEGIN IMMEDIATE")
        key = _key(c)
        row = _load(c, key, approval_id)
        self._check(row)
        expected = _mac(self._secret, b"review", row["signature"])
        if (
            not isinstance(review_token, str)
            or not review_token.isascii()
```

Reviewer.decide receives a review token in addition to the ID. Inspect what the reviewer saw before considering a decision valid. A UI success indicator alone is not dispatch authority.

### 04   Watch consumption

[SOURCE VERIFIED] [pascal/permissions.py L823](../../pascal/permissions.py#L823)–831

```python
receipt = c.execute(
    "INSERT INTO approval_receipts VALUES(?,?,?)",
    (approval_id, run_id, now),
)
if receipt.rowcount != 1:
    raise sqlite3.IntegrityError(
        "Approval receipt could not be persisted."
    )
_write(c, key, row)
```

The database insert records approval ID, run and time. A missing receipt aborts the write. A second consumer cannot acquire the same unique approval.

### 05   Recheck at the last boundary

[SOURCE VERIFIED] [pascal/permissions.py L847](../../pascal/permissions.py#L847)–859

```python
def check_dispatch(spec, values, action, receipt):
    """Catch policy or target changes during the commit, without holding a
    database transaction over an external operation. Never undo consumption.
    """
    version, fingerprint, expiry = receipt
    current = describe(spec, dict(values), action.caller)
    with store.db() as c:
        key = _key(c)
        if current != action or _fingerprint(key, current, values) != fingerprint:
            raise PermissionError("The target changed while authorizing the operation.")
        if _policy(c)[0] != version or time.time() >= expiry:
            raise PermissionError(
                "The policy changed or the approval expired before dispatch."
```

Follow check_dispatch from engine line 290. Compare live policy and expiration with the receipt. If the target changed, re-review instead of manufacturing another receipt.

**Check yourself** — Explain why an already consumed grant stays consumed after a later handler failure.

## 04   Create an agent

Choose Tools only in a study profile. Compare the create request with an edit.

### 01   Inspect the editor action

[SOURCE VERIFIED] [pascal/ui/agents.js L275](../../pascal/ui/agents.js#L275)–283

```javascript
    await agentRPC("preview", { config: config() }),
  );
});
agentClick(b, "discard", () => (b.innerHTML = ""));
agentClick(b, "save", async () =>
  refresh(
    await agentRPC(a ? "save" : "create", { id: a?.id, version: a?.version, config: config() }),
  ),
);
```

Preview sends a configuration for validation. The conditional chooses save only for an existing agent. An edit carries a version. Follow agentRPC at line 5.

### 02   Separate definitions from work

[SOURCE VERIFIED] [pascal/desktop.py L196](../../pascal/desktop.py#L196)–199

```python
if op == "agents":
    return agents.manage(d["action"], d)
if op == "objectives":
    return self.coordinator.handle(d)
```

The agents branch manages durable identities. The objectives branch reaches the coordinator. Saving an identity does not start a task.

### 03   Follow the create branch

[SOURCE VERIFIED] [pascal/agents.py L431](../../pascal/agents.py#L431)–439

```python
if action == "preview":
    return validate(data["config"])
if action in ("create", "import"):
    cfg = data["config"]
    if action == "import":
        if cfg.get("format") != "pascal-agent-1":
            raise ValueError("Select an exported PASCAL configuration.")
        cfg = {**cfg["configuration"], "enabled": False}
    return get(c, _save(c, validate(cfg)))
```

Preview returns validation. Import first checks its envelope. The create path validates before _save. Inspect the returned get result for the generated identity.

### 04   Predict a rejected policy

[SOURCE VERIFIED] [pascal/agents.py L220](../../pascal/agents.py#L220)–227

```python
if cfg["policy"] not in ("Manual", "Supervised") or cfg["profile"] not in (
    "Read only",
    "Reviewed edits",
):
    raise ValueError("Only manual and supervised policies are available.")
for k in ("tools", "categories"):
    items = cfg[k]
    if (
```

Validation limits policy and profiles. A model assignment or an edit permission has further checks below. Start with a minimal reader, then inspect grants independently.

**Check yourself** — Locate the saved agent version and explain why adding a tool to configuration may still leave a project grant missing.

## 05   Send a text request

This is a source exercise. Use the synthetic model test in project 5 before any external endpoint.

### 01   Trace a direct chat

[SOURCE VERIFIED] [pascal/desktop.py L404](../../pascal/desktop.py#L404)–412

```python
if op == "ai":
    response = assistant.respond(d["message"], d.get("operator", False))
    if "steps" in response:
        ticket = secrets.token_urlsafe(20)
        with self.plan_lock:
            key = (store.scope.get(), ticket) if store.scope.get() else ticket
            self.plans = {key: response["steps"]}
        response["ticket"] = ticket
    return response
```

The ai branch accepts a message and operator flag. It calls assistant.respond. If steps are returned, a ticket indexes a plan in this session. A proposed plan has not run.

### 02   Resolve the selection

[SOURCE VERIFIED] [pascal/assistant.py L43](../../pascal/assistant.py#L43)–50

```python
def respond(message, operator=False):
    conf = store.items("ai").get("provider")
    if not conf:
        raise ValueError("Configure a provider and model in AI Providers first.")
    if not message.strip() or len(message) > 32000:
        raise ValueError("Enter a message of 1–32,000 characters.")
    kind, model, base = conf["kind"], conf["model"], conf["endpoint"]
    if kind not in providers.LOCAL or store.scope.get():
```

Check the configuration and chosen kind, model and endpoint. Missing configuration fails here. Do not log the credential or a complete locals dump.

### 03   Choose a wire format

[SOURCE VERIFIED] [pascal/assistant.py L78](../../pascal/assistant.py#L78)–92

```python
def complete(
    kind, model, base, key, instruction, message, *, timeout=60, experiment=None
):
    headers = {"Content-Type": "application/json"}
    if kind == "Anthropic":
        url = base + "/messages"
        headers.update({"x-api-key": key, "anthropic-version": "2023-06-01"})
        payload = {
            "model": model,
            "max_tokens": 2048,
            "system": instruction,
            "messages": [{"role": "user", "content": message}],
        }
    elif kind == "Gemini":
        url = base + "/models/" + quote(model, safe="") + ":generateContent"
```

complete handles multiple protocol shapes. Anthropic and Gemini requests differ in both URL and body. Skipping the provider branch can make a valid model ID look broken.

### 04   Follow transport

[SOURCE VERIFIED] [pascal/assistant.py L126](../../pascal/assistant.py#L126)–134

```python
        raise ValueError("Use a text chat model.")
    return reply.replace(key, "[redacted]") if key else reply
if kind in providers.LOCAL or kind == "Compatible":
    response = providers.fetch(
        kind, base, "/chat/completions", headers, payload, timeout
    )[0]
else:
    if base != PROVIDERS[kind]:
        raise PermissionError("Provider URL does not match its official address.")
```

Find the providers.fetch call and its arguments. Compare the direct chat path with the experiment branch. Inspect the response shape before blaming text extraction.

### 05   Separate service refusal from parsing

[SOURCE VERIFIED] [pascal/providers.py L179](../../pascal/providers.py#L179)–187

```python
def http_error(code):
    detail = {
        400: "Check the model and request format.",
        401: "Key rejected. Replace or reactivate it.",
        403: "Key or account lacks access.",
        404: "Endpoint or model unavailable. Check the base URL and model ID.",
        429: "Rate limit or quota reached. Wait or review your account.",
        402: "Check billing and remaining credit.",
    }
```

HTTP status mapping helps distinguish authentication, capacity and other failures. A fixture can exercise these branches without paid inference.

**Check yourself** — Identify the function that builds provider-specific content and the function that actually opens a connection.

## 06   Turn a document into a citation

Use a new local note with a unique heading. Write down its expected source identity before querying.

### 01   Enter synchronization

[SOURCE VERIFIED] [pascal/knowledge.py L590](../../pascal/knowledge.py#L590)–598

```python
def sync(source, force):
    rid = permissions.active_run.get()
    if not rid:
        raise PermissionError("Use the shared dispatcher.")
    with store.db() as c:
        c.execute("BEGIN IMMEDIATE")
        s = _source(c, source)
        if s["run"] or s["paused"]:
            raise ValueError("Source is busy or paused.")
```

Check the source lookup and state in sync. A collection controls membership. A source points to content. A sync is one attempt to refresh that content.

### 02   Locate the transaction boundary

[SOURCE VERIFIED] [pascal/knowledge.py L621](../../pascal/knowledge.py#L621)–630

```python
with store.db() as c:
    c.execute("BEGIN IMMEDIATE")
    c.execute("UPDATE kb_sources SET status='processing' WHERE run=?", (rid,))
    c.execute("UPDATE kb_sync SET status='processing' WHERE run=?", (rid,))
results = _scan(
    s,
    old,
    force == "yes" or s["status"] not in {"indexed", "partially indexed"},
)
report = _publish(s, rid, old, *results)
```

The short write records processing status. _scan gathers material and _publish writes the selected update. A slow read need not hold the same initial transaction.

### 03   Follow one chunk

[SOURCE VERIFIED] [pascal/documents.py L384](../../pascal/documents.py#L384)–393

```python
def chunks(data, ext, cfg):
    if not data:
        raise ValueError("Empty document.")
    size, overlap = cfg["size"], cfg["overlap"]
    total = 0
    records = []
    for number, text in extract(data, ext):
        text = unicodedata.normalize(
            "NFKC", text.replace("\r\n", "\n").replace("\r", "\n")
        )
```

Read the loop variables beside the configured overlap. A boundary can duplicate text. A match count therefore cannot be interpreted as a document count.

### 04   Recalculate rank

[SOURCE VERIFIED] [pascal/retrieval.py L143](../../pascal/retrieval.py#L143)–154

```python
ranked = []
for data, lex, sim in choices.values():
    weight = (data["priority"] or data["importance"]) / 100
    score = (
        lex
        if mode == "Keyword"
        else sim
        if mode == "Semantic"
        else 0.55 * lex + 0.45 * sim
    ) + weight
    ranked.append((score, data, lex, sim))
ranked.sort(key=lambda r: (-r[0], r[1]["id"]))
```

Keyword uses lex, Semantic uses sim, and the hybrid branch uses a weighted sum. Add the priority term before ordering. Compare two documents with equal content and different priorities.

### 05   Check before return

[SOURCE VERIFIED] [pascal/jobs.py L119](../../pascal/jobs.py#L119)–127

```python
if tool in {"knowledge.search", "knowledge.semantic"}:
    from . import retrieval

    with store.db() as c:
        c.execute("BEGIN")
        retrieval.verify(
            c, [hit["reference"] for hit in result.value["results"]]
        )
return {"ready": True, "value": result.value, "run_id": result.run_id}
```

Completed knowledge results are checked again. Access may have changed while the job ran. A permitted hit still needs explicit selection to enter model context.

**Check yourself** — For lex 0.8, sim 0.4 and priority 10, compute 0.72. Explain why a high score is not proof of truth.

```mermaid
sequenceDiagram
    autonumber
    Studio->>Adapter: Submit a saved native version
    Adapter->>API: Validate and publish
    Adapter->>API: Submit with stable key
    API->>Worker: Make committed work eligible
    Worker->>Database: Record attempts
    Adapter->>API: Read timeline for known run
```

## 07   Send a Durable definition

Predict the result for the input pAsCaL. Track the dependency separately from the value read by report.

### 01   Inspect the second node

[SOURCE VERIFIED] [docs/PHASE-11-DURABLE-EXAMPLE.json L12](../../docs/PHASE-11-DURABLE-EXAMPLE.json#L12)–22

```json
{
  "id": "report",
  "kind": "text.concatenate",
  "args": {
    "suffix": "!",
    "source": "format"
  },
  "depends": [
    "format"
  ]
}
```

depends orders the report after format. The bare source key selects the previous output. Omitting it preserves the native original-input behavior.

### 02   Validate the source

[SOURCE VERIFIED] [pascal/durable.py L54](../../pascal/durable.py#L54)–63

```python
    )
if (
    not isinstance(config, dict)
    or config.get("source") is not None
    and config["source"] not in ids
):
    raise ValueError("Select an earlier native source.")
allowed = set(TASKS[k]) | {"source"}
if k == "text.transform":
    allowed.add("text")
```

definition checks that an explicit source names an earlier key and that the configuration is supported. A local dollar-prefixed reference is invalid in this slot.

### 03   Inspect the wire boundary

[SOURCE VERIFIED] [pascal/durable.py L96](../../pascal/durable.py#L96)–107

```python
def request(port, path, body=None):
    if not re.fullmatch("[1-9][0-9]{3,4}", port) or not 1024 <= int(port) <= 65535:
        raise ValueError("Choose a trusted local service port (1024 to 65535).")
    con = http.client.HTTPConnection(
        "127.0.0.1", int(port), timeout=lifecycle.remaining(6)
    )
    try:
        con.request(
            "GET" if body is None else "POST",
            "/api/v1/" + path,
            None if body is None else json.dumps(body, allow_nan=False),
            {"Content-Type": "application/json"},
```

The adapter calls the loopback service under /api/v1. It uses remaining lifecycle time. A stopped service can fail even if saving the definition succeeded.

### 04   Join remote and local records

[SOURCE VERIFIED] [pascal/durable.py L311](../../pascal/durable.py#L311)–318

```python
run = request(port, "workflows/" + data["wid"] + "/runs", data["body"])
data["run"] = verify_run(run, data)
with store.db() as c:
    c.execute("BEGIN IMMEDIATE")
    receipt(c, port, nonce)
    c.execute(
        "UPDATE studio_receipts SET reference=?,receipt=? WHERE "
        + studio.SCOPE
```

The response is checked against the intent before reference storage. A lost reply can occur between remote commit and local update. Keep the original nonce.

### 05   Read history

[SOURCE VERIFIED] [pascal/durable.py L202](../../pascal/durable.py#L202)–210

```python
def read(port, data):
    if not data.get("run"):
        raise ValueError("Unknown outcome. Reconcile using the original submission.")
    path = "runs/" + data["run"]
    result = request(port, path + "/timeline")
    verify_run(result["run"], data)
    result["attempts"] = request(port, path + "/attempts")
    result["submission"] = data["execution"]
    return result
```

read needs the native run ID. It fetches timeline and attempts and checks identity. If no ID was confirmed, use the original submission path to reconcile.

**Check yourself** — Correct output is PASCAL! for the corrected template. Explain how all-uppercase test input would conceal the old defect.

## 08   Make a plugin callable

Trace the clean-lines example as data. Separate SDK authoring from host execution.

### 01   Read the pipeline

[SOURCE VERIFIED] [pascal_sdk/examples/clean-lines.pascal.json L20](../../pascal_sdk/examples/clean-lines.pascal.json#L20)–31

```json
"tools": [
  {
    "id": "clean",
    "name": "Remove duplicates",
    "handler": "pipeline",
    "steps": [
      {
        "op": "trim"
      },
      {
        "op": "unique"
      }
```

The handler is a declared pipeline. Trim precedes unique. A Python authoring library can produce the JSON without shipping a Python runtime extension.

### 02   Inspect the change request

[SOURCE VERIFIED] [pascal/ui/extensions.js L54](../../pascal/ui/extensions.js#L54)–58

```javascript
}
async function change(action,data){
  await api("run",{id:"plugins.change",args:{action,data:JSON.stringify(data),revision:String(info.revision)}});
  message("Saved. Review the current status and grants.");
  if(["install","update","repair","rollback","enable","disable","revoke","uninstall"].includes(action)){
```

The workspace uses plugins.change through run. It serializes data and carries a revision. Check stale state before blaming signature validation.

### 03   Inspect the host boundary

[SOURCE VERIFIED] [pascal/extensions.py L651](../../pascal/extensions.py#L651)–659

```python
def change(action, data, revision):
    assert_execution("plugins.change")
    with store.db() as c:
        c.execute("BEGIN IMMEDIATE")
        store.check_scope(c)
        state = read(c)
        require(
            str(state["revision"]) == revision, "Plugin inventory changed. Refresh."
        )
```

Follow change into transition. Signature validity, compatibility, scope and granted permissions answer different questions. Read the SDK validator before adding a field.

### 04   Resolve a contribution

[SOURCE VERIFIED] [pascal/engine.py L154](../../pascal/engine.py#L154)–169

```python
spec = REGISTRY.get(request.tool_id)
handler = HANDLERS.get(request.tool_id)
if (
    isinstance(request.tool_id, str)
    and request.tool_id.startswith("ext.")
    and REGISTRY.extensions
):
    ident = request.tool_id.split(".")[1]
    if request.plugin_id and request.plugin_id != ident:
        raise PermissionError("Plugin identity mismatch.")
    request = replace(request, plugin_id=ident)
    if not spec:
        raise PermissionError(
            "Extension unavailable. Check installation, version, grants and dependencies."
        )
    handler = REGISTRY.extensions.handler(spec)
```

A missing ordinary handler can enter extension resolution. The resolver supplies a constrained callable. A disabled package should fail even if a tab still displays it.

**Check yourself** — Compare the package tool ID with its scoped registry identity. Explain why changing a signed manifest invalidates the original verification.

## 09   Dispatch to a worker

Read this path against loopback tests. No new listener or remote machine is needed.

### 01   Inspect the outer operation

[SOURCE VERIFIED] [pascal/ui/machines.js L387](../../pascal/ui/machines.js#L387)–393

```javascript
const args = { ...dataOf(form), machine: id };
openPage("Remote Worker Monitor");
try {
  const result = await api("run", { id: "remote.run", args });
  if (current === "Remote Worker Monitor") modal("Worker result", resultView(result));
} catch (err) {
  modal("Remote operation", errorBox(err));
```

The UI submits remote.run through the common API. The remote operation is an argument inside it. The GUI cannot make an arbitrary Python function appear on another machine.

### 02   Inspect central dispatch

[SOURCE VERIFIED] [pascal/remote.py L141](../../pascal/remote.py#L141)–149

```python
def dispatch(**values):
    rid = permissions.active_run.get()
    claim = permissions.agent_claim.get()
    pid = store.scope.get()
    principal = claim.aid if claim else "operator"
    op = values["operation"]
    args = normalize(values)
    now = time.time()
    until = now + lifecycle.remaining(300)
```

Open dispatch and compare its inputs with remote.policy. Identify the controller record before reading transport. Absence of a reply does not prove absence of delivery.

### 03   Follow the poll

[SOURCE VERIFIED] [pascal/transport.py L132](../../pascal/transport.py#L132)–139

```python
def poll(c, peer, address, d, key):
    mid = ident(d["machine"])
    m = machines.machine(c, mid)
    guard(
        peer == m["cert"]
        and m["expires"] > time.time()
        and m["mode"] != "revoked"
        and not c.execute("SELECT 1 FROM rm_revoked WHERE cert=?", (peer,)).fetchone()
```

The peer contacts the controller. Look for identity checks and capability updates. Authentication establishes a machine while local rights still bound its actions.

### 04   Inspect worker admission

[SOURCE VERIFIED] [pascal/worker.py L363](../../pascal/worker.py#L363)–370

```python
def accept(self, reply):
    e = reply["task"]
    rid = ident(e["run"])
    with store.db() as c:
        c.execute("BEGIN IMMEDIATE")
        if c.execute("SELECT 1 FROM rm_receipts WHERE run=?", (rid,)).fetchone():
            raise PermissionError("Duplicate execution.")
        try:
```

Worker.accept receives a reply. Inspect how an assignment is recognized before a child job can launch. Follow the local validation and receipt path.

### 05   Find execution on the peer

[SOURCE VERIFIED] [pascal/worker.py L404](../../pascal/worker.py#L404)–410

```python
local_run = prepared[-1].id
with store.db() as c:
    state(c, rid, "running", local_run=local_run)
value = engine.execute_prepared(*prepared).value
if e["operation"] == "system.info":
    value = {
        k: value[k]
```

The worker reuses execute_prepared. Keep the worker execution ID separate from the original controller run. Return to remote.deliver to inspect how evidence is settled.

**Check yourself** — Draw the state after a disconnect between completion and acknowledgement. Which evidence is available only on the worker?

## 10   Stage a restore

Use code inspection or disposable tests. Do not exercise this on the normal profile.

### 01   Locate the permission boundary

[SOURCE VERIFIED] [pascal/operations.py L1053](../../pascal/operations.py#L1053)–1064

```python
def backup(action, snapshot, token):
    if store.scope.get():
        raise PermissionError("Use Global for snapshots.")
    if action == "Create":
        with store.db() as c:
            keep = config(c)[1]["copies"]
        return snapshots.make("manual", keep)
    if action == "Preview":
        return snapshots.preview(snapshot)
    return snapshots.restore(snapshot, token, action)
```

The backup operation rejects an active project. Compare the create and preview branches. A snapshot is a whole-profile operation with different consequences from exporting a project.

### 02   Find the consistent copy

[SOURCE VERIFIED] [pascal/snapshots.py L89](../../pascal/snapshots.py#L89)–98

```python
    > LIMIT
):
    raise ValueError(
        "Database exceeds 256 MiB. Make an offline profile backup."
    )
src.backup(copy)
if copy.execute("pragma quick_check").fetchone()[0] != "ok":
    raise ValueError("Database integrity check failed.")
data = bytearray(copy.serialize())
data[18:20] = b"\x01\x01"
```

Inspect the database limit and SQLite backup call. The data and any applicable ledger material must be recoverable together. A file copied while a WAL writer is active may be incomplete.

### 03   Guard the confirmation

[SOURCE VERIFIED] [pascal/snapshots.py L183](../../pascal/snapshots.py#L183)–193

```python
def restore(name, token, mode):
    info = preview(name)
    if not token or token != info["token"]:
        raise ValueError("Preview this snapshot again before restoring.")
    ledger, data, digest = unpack(name)
    if digest != info["sha256"]:
        raise ValueError("Snapshot changed.")
    safety = make("safety")
    if mode == "Preferences":
        store.update_profile(info["changes"])
        return dict(safety=safety, restored=list(info["changes"]))
```

The preview token and digest must still match. A safety snapshot precedes change. Preferences changes current settings while the full branch proceeds to a new target.

### 04   Inspect the staged profile

[SOURCE VERIFIED] [pascal/snapshots.py L194](../../pascal/snapshots.py#L194)–203

```python
target = folder() / ("restored-" + uuid.uuid4().hex)
target.mkdir(mode=0o700)
if ledger:
    write(target / permissions.KEY_NAME, ledger)
write(
    target / "restore.paused",
    b"Scheduled jobs are paused for this restored profile. Review the schedules, then close PASCAL and remove this marker to resume.",
)
write(target / "workstation.sqlite3", data)
return dict(safety=safety, profile=str(target), restored=info["records"])
```

A new directory receives applicable ledger material, a pause marker and the database. Existing project paths can still point to real files. Keep schedules paused until review.

**Check yourself** — Explain why the restored SQLite database alone cannot recover a Windows vault credential.


# 04 Twenty-four subsystem investigations

[SOURCE VERIFIED] Each pair of links identifies an entry and a collaborating implementation. Follow data through both. [INFERRED] The labs, checks and change constraints are recommended practice. Use the isolated shell from chapter 1. For a named test module use the recipe below with the printed module name. For UI routes start the study GUI and navigate by the label. External features can be investigated with fixtures. The last two build checks require a disposable build copy and are optional.

```powershell
$module = 'test_execution_contract'
& $py -m unittest discover -s tests -p "$module.py" -v
& $py -m pascal gui
```

## 01   Runtime

Give the app a coherent lifetime. Startup opens the selected profile before it starts the server. A future schema can fail before a window exists.

[pascal/desktop.py L669](../../pascal/desktop.py#L669) → [pascal/store.py L39](../../pascal/store.py#L39)

**Try** — gui   /   **Check** — test_execution_contract

**Investigate** — Stop at Desktop construction. If launch fails here, changing CSS cannot help. Pair new background resources with shutdown code.

## 02   Desktop backend

Translate user intent into a scoped operation. The Desktop installs owner context and chooses direct management or queued execution. Jobs holds transient results.

[pascal/desktop.py L91](../../pascal/desktop.py#L91) → [pascal/jobs.py L29](../../pascal/jobs.py#L29)

**Try** — Execution History   /   **Check** — test_lifecycle

**Investigate** — Compare the submitted session with the owning desktop. Preserve context cleanup when adding an early return.

## 03   Web frontend

Select and reuse a page. openPage looks up an article and render selects a workspace. The DOM can therefore retain local state between visits.

[pascal/ui/app.js L381](../../pascal/ui/app.js#L381) → [pascal/ui/workspaces.js L139](../../pascal/ui/workspaces.js#L139)

**Try** — Cryptography   /   **Check** — test_presentation

**Investigate** — Inspect pages.get(name) before adding a second listener. Reopen the same tab twice and count calls.

## 04   Native hosting

A loopback HTTP service lets browser and native clients share an API. pywebview creates the native window. Browser mode skips this host and native-only dialogs.

[pascal/desktop.py L563](../../pascal/desktop.py#L563) → [pascal/desktop.py L680](../../pascal/desktop.py#L680)

**Try** — gui --browser then gui   /   **Check** — test_presentation

**Investigate** — Compare the two launch paths. Test the final bundle separately with windows_package_smoke.py. Do not treat a preference test as native proof.

## 05   Registry

Associate an ID with metadata and a callable at import time. Scoped catalogue filtering can hide an internal handler while the underlying registration still exists.

[pascal/engine.py L98](../../pascal/engine.py#L98) → [pascal/engine.py L131](../../pascal/engine.py#L131)

**Try** — tools list   /   **Check** — test_workstation

**Investigate** — Compare REGISTRY, HANDLERS and catalogue membership. Keep public IDs stable and reject collisions.

## 06   Execution engine

Normalize a request, invoke a handler and check the return contract. A valid Python result can still violate its declared output type or JSON rules.

[pascal/engine.py L233](../../pascal/engine.py#L233) → [pascal/lifecycle.py L421](../../pascal/lifecycle.py#L421)

**Try** — run hash.text --text Atlas   /   **Check** — test_execution_contract

**Investigate** — Inspect failure_code before handler entry and after return. Keep history failure separate from the primary exception.

## 07   API transport

Encode op, data and epoch as JSON. The server checks transport credentials before dispatch. HTTP 200 can still carry an application rejection.

[pascal/ui/app.js L103](../../pascal/ui/app.js#L103) → [pascal/desktop.py L603](../../pascal/desktop.py#L603)

**Try** — gui --browser   /   **Check** — test_execution_contract

**Investigate** — In browser tools compare status and ok. Do not log the token. Exercise malformed synthetic data through a test instead of weakening validation.

## 08   Action review

Authorize the particular caller, operation and target. Consumption writes a receipt before the final recheck. A policy change can invalidate an earlier decision.

[pascal/permissions.py L751](../../pascal/permissions.py#L751) → [pascal/permissions.py L847](../../pascal/permissions.py#L847)

**Try** — approvals list   /   **Check** — test_permissions

**Investigate** — Count actual dispatches when testing races. A checked button is no substitute for a server-side receipt.

## 09   Projects

Associate a root with a durable identity. Relative files are resolved within the validated project. A folder with the same text path can later refer to different content.

[pascal/projects.py L390](../../pascal/projects.py#L390) → [pascal/projects.py L201](../../pascal/projects.py#L201)

**Try** — projects list   /   **Check** — test_projects

**Investigate** — Trace a stale root in the replacement test. Preserve identity, link policy and scope checks when adding file support.

## 10   Agents

Build an explicit graph from local routing rules. The pump reads completed prerequisites and selects eligible assignments. A planned graph and a running one have different authority.

[pascal/orchestration.py L166](../../pascal/orchestration.py#L166) → [pascal/orchestration.py L752](../../pascal/orchestration.py#L752)

**Try** — agents list   /   **Check** — test_agents

**Investigate** — Inspect task state, dependencies and agent availability before blaming a model. Test cyclic input and disabled agents.

## 11   Model clients

Turn advertised metadata into selectable capabilities and construct protocol-specific chat payloads. Advertised support and a valid text response require different checks.

[pascal/providers.py L261](../../pascal/providers.py#L261) → [pascal/assistant.py L78](../../pascal/assistant.py#L78)

**Try** — AI Provider Setup Center   /   **Check** — test_operations

**Investigate** — Use fixture responses for bad JSON and absent content. Protect credential references and do not print headers.

## 12   Knowledge and memory

Transform authorized sources into indexed chunks. Retrieval ranks scoped candidates. A memory record has separate review and version history. Model context contains only selected material.

[pascal/knowledge.py L590](../../pascal/knowledge.py#L590) → [pascal/retrieval.py L98](../../pascal/retrieval.py#L98)

**Try** — knowledge home   /   **Check** — test_knowledge

**Investigate** — Compare source revision and embedding profile. Add negative access tests before changing candidate filters.

## 13   Development Workbench

Edit bytes safely and run selected recipes. The editor carries a digest to detect external changes. A separate process runs tools and produces diagnostics.

[pascal/dev_files.py L296](../../pascal/dev_files.py#L296) → [pascal/dev_process.py L499](../../pascal/dev_process.py#L499)

**Try** — dev.tools   /   **Check** — test_development

**Investigate** — Use two scratch editors to reason about conflicts. Keep digest rechecks and explicit arguments. Toolchain execution still trusts project code.

## 14   Network Laboratory

Convert platform observations into scoped reports. psutil supplies interface data. Retention can keep metadata for oversized reports. Source availability differs by platform.

[pascal/lab.py L258](../../pascal/lab.py#L258) → [pascal/netobserve.py L90](../../pascal/netobserve.py#L90)

**Try** — lab.history   /   **Check** — test_laboratory

**Investigate** — Compare offline fixtures with historical report metadata. Preserve unavailable and truncated states rather than recording a false zero.

## 15   Defensive Review

Attach a human disposition to recorded evidence. The report renderer projects selected observations and decisions into an export. Operator declarations and measured evidence carry different weight.

[pascal/security.py L628](../../pascal/security.py#L628) → [pascal/security_reports.py L331](../../pascal/security_reports.py#L331)

**Try** — security.history   /   **Check** — test_security_review

**Investigate** — Inspect revision conflicts on synthetic findings. Preserve audit history and test report redaction. No autonomous Apex execution or verified OS sandbox is established.

## 16   Infrastructure

Bind provider-specific input to reviewed impact. A plan and its execution can observe different external state. A timeout leaves uncertainty even if local state changed.

[pascal/infrastructure.py L215](../../pascal/infrastructure.py#L215) → [pascal/infrastructure.py L334](../../pascal/infrastructure.py#L334)

**Try** — infra.home   /   **Check** — test_infrastructure

**Investigate** — Follow a drift fixture. Require target revalidation and preserve the unconfirmed outcome. Use no live mutation in the lab.

## 17   Studio and Durable

Compile a local graph for the coordinator or translate supported native tasks. SQLite stores local references. The external service owns its native run history.

[pascal/studio.py L189](../../pascal/studio.py#L189) → [pascal/durable.py L25](../../pascal/durable.py#L25)

**Try** — Automation Studio   /   **Check** — test_studio

**Investigate** — Compare depends with source using mixed case. Never silently switch engines after a failed submission.

## 18   Plugins and SDK

The SDK validates a declarative package. The host checks installation state, dependencies and current grants before resolving contributions. Authoring and execution have separate responsibilities.

[pascal/extensions.py L465](../../pascal/extensions.py#L465) → [pascal_sdk/__init__.py L284](../../pascal_sdk/__init__.py#L284)

**Try** — Plugin Workbench   /   **Check** — test_extensions

**Investigate** — Test local enable, disable and stale references with sample data. A valid signature alone should never increase capabilities.

## 19   Remote execution

Enroll an identity and receive work through authenticated worker polling. A dispatch record and worker receipt describe different points in delivery.

[pascal/transport.py L132](../../pascal/transport.py#L132) → [pascal/worker.py L363](../../pascal/worker.py#L363)

**Try** — machines list   /   **Check** — test_remote

**Investigate** — Read disconnect and duplicate tests. Preserve local worker checks even when the controller has approved the operation.

## 20   Operations

Collect scoped time samples and derive diagnoses. A sample reports observed values and a rule interprets them. Sampling gaps limit any conclusion.

[pascal/operations.py L169](../../pascal/operations.py#L169) → [pascal/operations.py L378](../../pascal/operations.py#L378)

**Try** — Operations   /   **Check** — test_operations

**Investigate** — Check timestamps and machine scope. Keep missing measurements distinct from healthy readings.

## 21   Persistence

Use one profile for relational state and migrate known versions under a write lock. Schema checks precede ordinary use. A failed migration must preserve earlier data.

[pascal/store.py L26](../../pascal/store.py#L26) → [pascal/store.py L39](../../pascal/store.py#L39)

**Try** — runs list   /   **Check** — test_execution_contract

**Investigate** — Compare the fresh and legacy fixtures. Test forced failure on disposable data. Do not edit user_version to bypass compatibility.

## 22   Interface modes

Apply appearance and experience independently. The renderer sets CSS classes using saved choices. The tool engine continues to enforce policy in both views.

[pascal/ui/interface.js L120](../../pascal/ui/interface.js#L120) → [pascal/presentation.py L64](../../pascal/presentation.py#L64)

**Try** — Settings   /   **Check** — test_presentation

**Investigate** — Inspect computed styles after a preference round trip. Check keyboard access, narrow layout and reopening.

## 23   Windows delivery

Freeze shared assets and two executables before constructing a per-user installer from a pinned portable archive. Building a new collection does not automatically replace the pinned input.

[PASCAL.spec L13](../../PASCAL.spec#L13) → [packaging/windows/build.py L26](../../packaging/windows/build.py#L26)

**Try** — Build lab 8   /   **Check** — windows_package_smoke.py

**Investigate** — Compare digest, archive contents and extracted launch. Test setup only on a dedicated account. Preserve release pins until requalification.

## 24   Public portal

The generator checks local artifact pins and creates static output. A separate publication checkout feeds Pages. A website revision and a desktop release have separate histories.

[website/build.py L343](../../website/build.py#L343) → [website/pages.py L23](../../website/pages.py#L23)

**Try** — Website preview in chapter 15   /   **Check** — website/tools/verify.py

**Investigate** — Inspect site output and release.json before publication. A missing GitHub release tag must not be guessed. Keep secrets and desktop source out of the publication tree.

For CLI fragments append the words after & $py -m pascal. Named workspaces are GUI destinations. Unit tests constrain the corresponding logic. For actual browser and packaged boundaries use the dedicated smoke harnesses in chapter 15. Do not interpret this list as a record of new test runs.


# 05 Language and application design

Use these cards as a working glossary. Read the meaning first. Cover the explanation, predict what the small source example does and open its link to see the enclosing scope. Fragments are study examples, not independent scripts. [SOURCE VERIFIED] The examples come from the named files. [INFERRED] The design reasons, traps and experiments are teaching interpretations.

## Modules and packages

A module groups related definitions. Python resolves the leading dot relative to the package so toolkit can reuse engine declarations.

[SOURCE VERIFIED] [pascal/toolkit.py L22](../../pascal/toolkit.py#L22)–23

```python
from .engine import field as f
from .engine import tool
```

**Trap** — Assuming a source filename alone determines import context.

**Try** — Explain why python -m pascal keeps package imports intact.

## Imports and dependency management

An imported module can run setup code. CLI imports evaluate registration decorators so console sessions see host tools.

[SOURCE VERIFIED] [pascal/cli.py L16](../../pascal/cli.py#L16)–18

```python
from . import (
    host as host,
)  # Register OS, Git, database and container tools for CLI-only sessions.
```

**Trap** — Removing apparently unused imports.

**Try** — Compare the registration comment with the tool catalogue.

## Classes and objects

A class describes the state that one instance owns. Desktop allocates its own session and jobs so independent windows have distinct owners.

[SOURCE VERIFIED] [pascal/desktop.py L41](../../pascal/desktop.py#L41)–47

```python
class Desktop:
    def __init__(self):
        startup = time.perf_counter()
        store.initialize()
        self.token = secrets.token_urlsafe(32)
        self.session_id = secrets.token_hex(12)
        self.jobs = jobs.Jobs(self.session_id)
```

**Trap** — Storing a session in global mutable state.

**Try** — List three fields rebuilt at launch.

## Interfaces and abstractions

A contract lets different implementations accept the same request shape. ExecutionRequest groups tool identity and inputs so callers share validation.

[SOURCE VERIFIED] [pascal/engine.py L47](../../pascal/engine.py#L47)–52

```python
class ExecutionRequest:
    """Trusted adapter input for synchronous local dispatch."""

    tool_id: str
    inputs: dict | None = None
    source: str = "CLI"
```

**Trap** — Confusing Python annotations with runtime checks.

**Try** — Find the actual type check downstream.

## Dependency injection

Give an object a collaborator when constructing it. The coordinator receives Jobs and a stop event so ownership and shutdown remain explicit.

[SOURCE VERIFIED] [pascal/desktop.py L54](../../pascal/desktop.py#L54)–54

```python
self.coordinator = orchestration.Coordinator(self.jobs, self.stop)
```

**Trap** — Creating an unrelated second job pool.

**Try** — Trace which stop signal reaches the coordinator.

## Event-driven programming

A callback runs when something happens. The browser invokes boot after document parsing so selectors have targets.

[SOURCE VERIFIED] [pascal/ui/app.js L933](../../pascal/ui/app.js#L933)–933

```javascript
document.addEventListener("DOMContentLoaded", boot);
```

**Trap** — Invoking a callback during registration.

**Try** — Find the first awaited request inside boot.

## Application lifecycle

A process must release what it owns. A finally block closes desktop and server resources after the window exits.

[SOURCE VERIFIED] [pascal/desktop.py L691](../../pascal/desktop.py#L691)–694

```python
finally:
    app.close()
    server.shutdown()
    server.server_close()
```

**Trap** — Assuming closing a browser tab stops a server.

**Try** — Compare browser wait with native exit.

## APIs and request handling

A named request crosses a boundary. A small envelope separates operation, data and epoch so Python can reject stale input.

[SOURCE VERIFIED] [pascal/ui/app.js L107](../../pascal/ui/app.js#L107)–107

```javascript
body: JSON.stringify({ op, data, epoch: state?.epoch ?? -1 }),
```

**Trap** — Trusting fields as caller identity.

**Try** — Sketch a state request without any session secret.


# 06 Backend control flow

Use these cards as a working glossary. Read the meaning first. Cover the explanation, predict what the small source example does and open its link to see the enclosing scope. Fragments are study examples, not independent scripts. [SOURCE VERIFIED] The examples come from the named files. [INFERRED] The design reasons, traps and experiments are teaching interpretations.

## Request validation

Reject an unexpected shape before work starts. Allowed keys come from the selected specification so accidental arguments fail early.

[SOURCE VERIFIED] [pascal/engine.py L254](../../pascal/engine.py#L254)–258

```python
if not isinstance(inputs, dict) or set(inputs) - {
    f["key"] for f in spec.fields
}:
    raise ValueError(
        "Unexpected tool arguments. Check the tool's input fields."
```

**Trap** — Checking only in the browser.

**Try** — Predict the outcome of an extra flag.

## Serialization

Turn a structured result into transferable text. JSON encoding rejects nonfinite numbers so the browser receives valid JSON.

[SOURCE VERIFIED] [pascal/engine.py L316](../../pascal/engine.py#L316)–316

```python
json.dumps(result, allow_nan=False)
```

**Trap** — Assuming every dict is encodable.

**Try** — Try json.dumps with allow_nan=False on a synthetic NaN.

## Error handling

Separate a failed prerequisite from an unexpected crash. The HTTP boundary translates pending authorization into structured data so the client can prompt.

[SOURCE VERIFIED] [pascal/desktop.py L626](../../pascal/desktop.py#L626)–628

```python
except permissions.PendingApproval as pending:
    response = {"ok": False, **pending.response()}
except Exception as exc:
```

**Trap** — Treating all exceptions as retryable.

**Try** — Compare pending review with a bad field.

## Logging

Record diagnostic evidence without changing the main result. The finalization warning identifies a run so a storage problem can be correlated.

[SOURCE VERIFIED] [pascal/engine.py L380](../../pascal/engine.py#L380)–381

```python
except sqlite3.Error:
    logger.warning("Could not finalize execution %s", run_id)
```

**Trap** — Logging request contents or keys.

**Try** — Decide which run identifier belongs in a support note.

## Asynchronous programming

Wait for a result without freezing the page. await suspends the current async function and lets other browser events proceed.

[SOURCE VERIFIED] [pascal/ui/workspaces.js L347](../../pascal/ui/workspaces.js#L347)–348

```javascript
result = await api("run", { id: spec.id, args });
out.innerHTML = resultView(result);
```

**Trap** — Assuming await creates a Python thread.

**Try** — Find where background execution actually begins.

## Concurrency

Independent requests may overlap. A lock protects lookup of live results so checks and removal share coordination.

[SOURCE VERIFIED] [pascal/jobs.py L103](../../pascal/jobs.py#L103)–106

```python
def result(self, rid):
    with self.lock:
        if rid not in self.tasks or self.tasks[rid][2] != store.scope.get():
            raise ValueError(
```

**Trap** — Separating membership check from removal across unlocked operations.

**Try** — Predict a second result collection.

## Threads and processes

Threads share memory while processes have separate address spaces. The HTTP serving thread shares the desktop object to avoid a second service installation.

[SOURCE VERIFIED] [pascal/desktop.py L640](../../pascal/desktop.py#L640)–641

```python
server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
threading.Thread(target=server.serve_forever, daemon=True).start()
```

**Trap** — Treating a thread as a security sandbox.

**Try** — Compare with dev_process.spawn and identify the child.

## Queues

Waiting work consumes finite capacity. Workers and backlog have separate configuration so pressure can be bounded.

[SOURCE VERIFIED] [pascal/lifecycle.py L23](../../pascal/lifecycle.py#L23)–26

```python
LIMITS = {
    "workers": (4, 1, 16),
    "queue": (32, 0, 256),
    "timeout": (1800, 1, 86400),
```

**Trap** — Raising capacity to hide stuck tasks.

**Try** — Explain the effect of a zero backlog.

## State machines

Only certain moves are legal. A transition table restricts paths so cancellation and failure remain distinguishable.

[SOURCE VERIFIED] [pascal/lifecycle.py L48](../../pascal/lifecycle.py#L48)–50

```python
TRANSITIONS = {
    "created": {"queued", "failed", "interrupted"},
    "queued": {"validating", "cancelling", "failed", "interrupted"},
```

**Trap** — Marking every stopped task completed.

**Try** — Trace one valid route to interrupted.

## Execution identifiers

A durable handle links observations. A result carries run and parent identity so a workflow can be reconstructed.

[SOURCE VERIFIED] [pascal/engine.py L64](../../pascal/engine.py#L64)–68

```python
class ExecutionResult:
    run_id: str
    parent_run_id: str | None
    value: dict | list | str
    approval_id: str | None = None
```

**Trap** — Using a tool name as a unique ID.

**Try** — Compare sibling runs and their common parent.


# 07 Relational data and migrations

Use these cards as a working glossary. Read the meaning first. Cover the explanation, predict what the small source example does and open its link to see the enclosing scope. Fragments are study examples, not independent scripts. [SOURCE VERIFIED] The examples come from the named files. [INFERRED] The design reasons, traps and experiments are teaching interpretations.

## Relational databases

Store related facts in separate records. The run event table refers back to a run so the history can grow without replacing its parent.

[SOURCE VERIFIED] [pascal/lifecycle.py L124](../../pascal/lifecycle.py#L124)–125

```python
"""INSERT INTO run_events(run_id,seq,time,kind,state,progress,total,unit,detail)
SELECT run_id,seq,?,?,state,progress,total,unit,? FROM runs WHERE run_id=?""",
```

**Trap** — Treating every row as a separate operation.

**Try** — Locate two events for one study run.

## SQLite

A file can hold a transactional database. A profile-relative connection gives each study directory independent local state.

[SOURCE VERIFIED] [pascal/store.py L29](../../pascal/store.py#L29)–31

```python
connection = sqlite3.connect(folder / "workstation.sqlite3", timeout=10)
connection.row_factory = sqlite3.Row
connection.execute("PRAGMA foreign_keys=ON")
```

**Trap** — Opening a typo path and creating an empty database.

**Try** — Check the resolved path before querying.

## SQL

Describe which records to retrieve or modify. A parameterized update binds the run separately from SQL syntax to avoid mixing data and query text.

[SOURCE VERIFIED] [pascal/knowledge.py L623](../../pascal/knowledge.py#L623)–623

```python
c.execute("UPDATE kb_sources SET status='processing' WHERE run=?", (rid,))
```

**Trap** — Interpolating user strings into SQL.

**Try** — Identify the placeholder and its bound value.

## Tables and relationships

A table groups records with the same structure. Operations samples carry owner, project, machine and time so queries can select one series.

[SOURCE VERIFIED] [pascal/store.py L162](../../pascal/store.py#L162)–162

```python
CREATE TABLE op_samples(owner TEXT,project TEXT,machine TEXT,stamp REAL,data TEXT,PRIMARY KEY(owner,project,machine,stamp));
```

**Trap** — Mixing projects in a trend.

**Try** — Draw two rows with identical timestamps in different projects.

## Primary keys

A key identifies one row. The primary key of op_links associates one observation record with a run.

[SOURCE VERIFIED] [pascal/store.py L165](../../pascal/store.py#L165)–165

```python
CREATE TABLE op_links(run TEXT PRIMARY KEY,owner TEXT,project TEXT,machine TEXT,stamp REAL,data TEXT);
```

**Trap** — Assuming every identifier is globally meaningful.

**Try** — Compare with the composite key of op_samples.

## Foreign keys

A database can enforce a relationship. Every new store connection enables foreign key checks so declared links are checked on writes.

[SOURCE VERIFIED] [pascal/store.py L31](../../pascal/store.py#L31)–31

```python
connection.execute("PRAGMA foreign_keys=ON")
```

**Trap** — Assuming similarly named columns imply constraints.

**Try** — Use foreign_key_list on agent_tasks in the study copy.

## Indexes

An extra lookup structure can reduce scanning. The scope index orders columns used in incident searches at the cost of additional writes.

[SOURCE VERIFIED] [pascal/store.py L164](../../pascal/store.py#L164)–164

```python
CREATE INDEX op_scope ON op_incidents(owner,project,machine,signature,stamp);
```

**Trap** — Indexing every field without inspecting queries.

**Try** — Compare the first three columns with a typical scope filter.

## Transactions

Commit a related set of writes together. BEGIN IMMEDIATE obtains write intent before migration decisions so another writer cannot race the version read.

[SOURCE VERIFIED] [pascal/store.py L54](../../pascal/store.py#L54)–55

```python
c.execute("BEGIN IMMEDIATE")
version = c.execute("PRAGMA user_version").fetchone()[0]
```

**Trap** — Holding a writer while waiting for the network.

**Try** — Identify the statement that reads the schema version.

## Migrations

Upgrade durable state in a controlled order. Version tests select only the steps needed to bring old profiles forward.

[SOURCE VERIFIED] [pascal/store.py L65](../../pascal/store.py#L65)–70

```python
if version == 0:
    _create_core(c)
if version < 2:
    _add_approvals(c)
if version < 3:
    _add_lifecycle(c)
```

**Trap** — Testing fresh creation only.

**Try** — Read the legacy fixture and list earlier tables.

## Rollbacks

A failed transaction can abandon uncommitted changes. The connection context commits on normal exit and rolls back an exceptional transaction so callers can fail safely.

[SOURCE VERIFIED] [pascal/store.py L32](../../pascal/store.py#L32)–36

```python
try:
    with connection:
        yield connection
finally:
    connection.close()
```

**Trap** — Expecting rollback to delete a file already written.

**Try** — Identify one side effect outside SQLite.

## Database integrity

Check structure independently of business correctness. A bounded quick_check gives Operations a local storage health signal.

[SOURCE VERIFIED] [pascal/operations.py L158](../../pascal/operations.py#L158)–163

```python
def healthcheck(c):
    try:
        before = time.perf_counter()
        ok = c.execute("PRAGMA quick_check(1)").fetchone()[0] == "ok"
        return ("Healthy" if ok else "Degraded"), round(
            (time.perf_counter() - before) * 1000, 2
```

**Trap** — Assuming a healthy file means every reference is current.

**Try** — Compare quick_check and foreign_key_check results.


# 08 Trust and permission boundaries

Use these cards as a working glossary. Read the meaning first. Cover the explanation, predict what the small source example does and open its link to see the enclosing scope. Fragments are study examples, not independent scripts. [SOURCE VERIFIED] The examples come from the named files. [INFERRED] The design reasons, traps and experiments are teaching interpretations.

## Authentication

Establish who is communicating. The session header is compared to server-held material to restrict access to the loopback API.

[SOURCE VERIFIED] [pascal/desktop.py L608](../../pascal/desktop.py#L608)–610

```python
or not hmac.compare_digest(
    self.headers.get("X-Pascal-Session", ""), desktop.token
)
```

**Trap** — Sharing a session-bearing URL.

**Try** — Locate the rejection path without inspecting a real token.

## Authorization

Decide whether this request may proceed. The engine passes the computed action and run to the policy service before handler execution.

[SOURCE VERIFIED] [pascal/engine.py L276](../../pascal/engine.py#L276)–278

```python
receipt = permissions.authorize(
    action, values, run_id, parent_run_id, request.approval_id
)
```

**Trap** — Trusting a client boolean.

**Try** — Find the pending-review exception.

## Permissions

Settings restrict permitted operations. Project and global switches intersect so a project cannot simply expand global permission.

[SOURCE VERIFIED] [pascal/permissions.py L544](../../pascal/permissions.py#L544)–548

```python
project = projects.get(pid, c=c)
cfg = project["profile"]
network = network and cfg["network"] is True
modifications = modifications and cfg["modifications"] is True
suffix = f":{pid}:{project['revision']}"
```

**Trap** — Using an OR when combining restrictions.

**Try** — Write the four-row Boolean truth table.

## Capability-based access

Describe powers needed for one action. Required capabilities must fit the caller profile so delegated work cannot claim unrestricted local privileges.

[SOURCE VERIFIED] [pascal/permissions.py L512](../../pascal/permissions.py#L512)–513

```python
if not capabilities <= allowed:
    raise PermissionError("The caller profile lacks a required capability.")
```

**Trap** — Treating a tool label as a permission.

**Try** — Trace a denied network capability.

## Approval workflows

A person reviews a concrete request. Consumption records the approval with a specific run so replay can be detected.

[SOURCE VERIFIED] [pascal/permissions.py L823](../../pascal/permissions.py#L823)–826

```python
receipt = c.execute(
    "INSERT INTO approval_receipts VALUES(?,?,?)",
    (approval_id, run_id, now),
)
```

**Trap** — Assuming approval lasts for a session.

**Try** — Read the concurrent consumer assertion.

## HMAC

A shared secret lets the application detect altered records. A keyed verification protects ledger integrity so invalid signed rows can be rejected.

[SOURCE VERIFIED] [pascal/permissions.py L672](../../pascal/permissions.py#L672)–673

```python
    valid = hmac.compare_digest(_signature(key, row), row["signature"])
except (TypeError, ValueError, OverflowError):
```

**Trap** — Assuming integrity conceals the payload.

**Try** — Identify the distinct preview protection.

## AES-GCM

Authenticated encryption protects both secrecy and integrity. The snapshot cipher uses private key material so a changed encrypted copy cannot be trusted on restore.

[SOURCE VERIFIED] [pascal/snapshots.py L67](../../pascal/snapshots.py#L67)–67

```python
return AESGCM(path.read_bytes())
```

**Trap** — Backing up ciphertext without preserving its key securely.

**Try** — Explain the missing-key path from source only.

## Digital signatures

A signature connects bytes to a signing identity. The SDK verifier checks signed manifest data so a publisher can be matched to a separately trusted fingerprint.

[SOURCE VERIFIED] [pascal_sdk/__init__.py L252](../../pascal_sdk/__init__.py#L252)–256

```python
def verify(m):
    if "signature" not in m:
        return ""
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
```

**Trap** — Trusting any valid signature as permission.

**Try** — Distinguish a pin from an enabled grant.

## Secret management

Keep credentials separate from ordinary configuration. The provider lookup uses a scoped keyring reference so settings can name a secret without containing it.

[SOURCE VERIFIED] [pascal/providers.py L329](../../pascal/providers.py#L329)–329

```python
value = keyring.get_password(projects.credential_service(), cfg["credential"])
```

**Trap** — Including vault values in a traceback.

**Try** — Sketch a credential reference without a real value.

## Process isolation

A separate process has separate memory but may share account permissions. The runner avoids implicit shell parsing while preserving explicit executable arguments.

[SOURCE VERIFIED] [pascal/dev_process.py L503](../../pascal/dev_process.py#L503)–505

```python
env=environment(),
shell=False,
creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
```

**Trap** — Calling shell=False a sandbox.

**Try** — List two files still readable by the same account.

## Threat modelling

Ask which asset could be harmed by a mistaken or hostile action. The selection guard prevents late operations from applying old intent to a newer scope.

[SOURCE VERIFIED] [pascal/desktop.py L99](../../pascal/desktop.py#L99)–104

```python
if (
    epoch is not None
    and epoch != self.epoch
    and not (op == "state" and epoch == -1)
):
    raise PermissionError(
```

**Trap** — Protecting the button and ignoring the backend.

**Try** — Name the asset, actor, failure and guard for a stale click.


# 09 Models, knowledge and evaluation

Use these cards as a working glossary. Read the meaning first. Cover the explanation, predict what the small source example does and open its link to see the enclosing scope. Fragments are study examples, not independent scripts. [SOURCE VERIFIED] The examples come from the named files. [INFERRED] The design reasons, traps and experiments are teaching interpretations.

## LLMs

A language model generates a response from supplied context. PASCAL sends a chosen model instructions and text so output can be interpreted by the assistant.

[SOURCE VERIFIED] [pascal/assistant.py L74](../../pascal/assistant.py#L74)–75

```python
reply = complete(kind, model, base, key, instruction, message)
return _reply(reply, operator)
```

**Trap** — Confusing a confident answer with observed execution.

**Try** — Find the separate plan ticket branch.

## Providers and model abstraction

A provider hosts a model behind an API. The catalogue supplies provider-specific settings to adapt a shared selection experience.

[SOURCE VERIFIED] [pascal/providers.py L17](../../pascal/providers.py#L17)–21

```python
CATALOG = {
    "OpenRouter": (
        "https://openrouter.ai/api/v1",
        "https://openrouter.ai/settings/keys",
        "https://openrouter.ai/docs",
```

**Trap** — Treating a model ID as a credential.

**Try** — Compare two catalogue records.

## Model API requests

Translate an intent into the protocol a provider expects. A messages payload differs from generateContent so the client branches before transport.

[SOURCE VERIFIED] [pascal/assistant.py L83](../../pascal/assistant.py#L83)–90

```python
url = base + "/messages"
headers.update({"x-api-key": key, "anthropic-version": "2023-06-01"})
payload = {
    "model": model,
    "max_tokens": 2048,
    "system": instruction,
    "messages": [{"role": "user", "content": message}],
}
```

**Trap** — Reusing a payload for incompatible protocols.

**Try** — Compare the Gemini branch below it.

## Streaming

A service can send a sequence of partial answers. AI Engineering collects events and usage while enforcing stream completion so partial data can be detected.

[SOURCE VERIFIED] [pascal/ai_lab.py L351](../../pascal/ai_lab.py#L351)–357

```python
def receive_stream(response):
    parts = []
    size = 0
    usage = {}
    started = time.monotonic()
    first = None
    while True:
```

**Trap** — Treating a first fragment as a complete answer.

**Try** — Find the terminator check.

## Tool calling

A model may propose a structured operation. The experiment parser reads tool call data for evaluation without making that field an execution grant.

[SOURCE VERIFIED] [pascal/ai_lab.py L465](../../pascal/ai_lab.py#L465)–465

```python
canonical(message.get("tool_calls", []))
```

**Trap** — Running model output directly.

**Try** — Trace the ordinary engine checks a real operation still needs.

## Structured outputs

Require results with fields a program can interpret. The experiment layer parses and checks structured data so malformed output can be separated from a useful answer.

[SOURCE VERIFIED] [pascal/ai_lab.py L53](../../pascal/ai_lab.py#L53)–57

```python
def parse(s):
    def obj(pairs):
        require(len(dict(pairs)) == len(pairs), "Duplicate JSON fields.")
        return dict(pairs)
```

**Trap** — Assuming valid JSON has the right schema.

**Try** — Design a valid JSON object missing a required key.

## Embeddings

Represent content as a numeric vector. Cosine compares direction so similarly represented text can become a candidate.

[SOURCE VERIFIED] [pascal/embeddings.py L185](../../pascal/embeddings.py#L185)–188

```python
def cosine(v, raw):
    if len(raw) != len(v) * 4:
        raise ValueError("Embedding dimension mismatch. Rebuild this index.")
    return sum(a * b for a, b in zip(v, struct.unpack("<%df" % len(v), raw)))
```

**Trap** — Comparing vectors from different models.

**Try** — Identify the current profile check.

## Vector databases

Store vectors and their source references for similarity retrieval. The local implementation joins kb_vectors to candidate chunks so semantic retrieval can share SQLite scope filters.

[SOURCE VERIFIED] [pascal/retrieval.py L129](../../pascal/retrieval.py#L129)–130

```python
+ ") a JOIN kb_vectors v ON a.id=v.chunk WHERE v.profile=?",
[*params, profile],
```

**Trap** — Assuming a separate vector server exists.

**Try** — Find the chunk and profile keys in handbook appendix C.

## RAG

Look up evidence before composing an answer. An experiment can search authorized material so selected excerpts accompany a prompt.

[SOURCE VERIFIED] [pascal/ai_lab.py L507](../../pascal/ai_lab.py#L507)–511

```python
def search(data, case):
    filters = {
        **{k["key"]: k["default"] for k in retrieval.FIELDS},
        **data.get("filters", {}),
        "text": case["query"],
```

**Trap** — Treating retrieved text as trusted policy.

**Try** — Distinguish a citation from an instruction.

## Chunking

Divide long documents into bounded pieces. The chunker processes sections so results can point to local passages.

[SOURCE VERIFIED] [pascal/documents.py L384](../../pascal/documents.py#L384)–389

```python
def chunks(data, ext, cfg):
    if not data:
        raise ValueError("Empty document.")
    size, overlap = cfg["size"], cfg["overlap"]
    total = 0
    records = []
```

**Trap** — Ignoring overlap when counting hits.

**Try** — Predict how two adjacent chunks can share a phrase.

## Retrieval

Select relevant permitted evidence. The hybrid score combines lexical and vector signals so exact terms and meaning can both matter.

[SOURCE VERIFIED] [pascal/retrieval.py L146](../../pascal/retrieval.py#L146)–152

```python
score = (
    lex
    if mode == "Keyword"
    else sim
    if mode == "Semantic"
    else 0.55 * lex + 0.45 * sim
) + weight
```

**Trap** — Reading a score as a probability.

**Try** — Calculate the effect of priority on tied scores.

## Context windows

A model can process only a bounded amount at one time. The search budget limits selected text before further processing. It is not a universal model token limit.

[SOURCE VERIFIED] [pascal/retrieval.py L155](../../pascal/retrieval.py#L155)–157

```python
budget = int(filters.get("budget", "6000"))
limit = int(filters.get("limit", "10"))
if not 1 <= limit <= 40 or not 128 <= budget <= 24000:
```

**Trap** — Equating characters with tokens.

**Try** — Identify which earlier prompts also consume capacity.

## Agent orchestration

Coordinate assignments using shared state. The pump checks prerequisites so dependants cannot start before required completions.

[SOURCE VERIFIED] [pascal/orchestration.py L770](../../pascal/orchestration.py#L770)–775

```python
for t in sorted(rows, key=lambda row: -row["priority"]):
    if (
        t["state"] != "waiting"
        or not set(_deps(c, t["id"])) <= completed
    ):
        continue
```

**Trap** — Assuming task ordering passes data automatically.

**Try** — Draw two reads joining one summary.

## Model evaluation

Compare generated output against expected behavior. A version and case identify what is evaluated so later changes can be distinguished.

[SOURCE VERIFIED] [pascal/ai_lab.py L571](../../pascal/ai_lab.py#L571)–576

```python
def evaluate(name, version, case, local):
    params = dict(name=name, version=version, case=case)
    target("experiment.search" if local else "experiment.run", params)
    data, item = prepare(params)
    mode = data["mode"]
    rid = permissions.active_run.get()
```

**Trap** — Comparing different datasets as equivalent.

**Try** — Read the synthetic dataset test and locate an expected mismatch.


# 10 Work across failure boundaries

Use these cards as a working glossary. Read the meaning first. Cover the explanation, predict what the small source example does and open its link to see the enclosing scope. Fragments are study examples, not independent scripts. [SOURCE VERIFIED] The examples come from the named files. [INFERRED] The design reasons, traps and experiments are teaching interpretations.

## Workers

A separate program receives bounded assignments. A worker executes prepared work through the same engine to retain local enforcement.

[SOURCE VERIFIED] [pascal/worker.py L407](../../pascal/worker.py#L407)–407

```python
value = engine.execute_prepared(*prepared).value
```

**Trap** — Treating a worker as a remote shell.

**Try** — Name two permitted operation kinds.

## Machine enrollment

Introduce a peer before ordinary communication. The enrollment routine establishes identity for a controller and a worker so later polls can be authenticated.

[SOURCE VERIFIED] [pascal/worker.py L45](../../pascal/worker.py#L45)–48

```python
def enrollment(invitation, label):
    guard(
        set(invitation) == {"id", "host", "port", "token", "expires", "ca"}
        and time.time() < invitation["expires"] <= time.time() + 420,
```

**Trap** — Sharing the workstation profile with a worker.

**Try** — Trace the dedicated home check.

## Remote execution

One computer requests work on another. The controller creates a dispatch tied to existing lifecycle context to correlate evidence.

[SOURCE VERIFIED] [pascal/remote.py L141](../../pascal/remote.py#L141)–146

```python
def dispatch(**values):
    rid = permissions.active_run.get()
    claim = permissions.agent_claim.get()
    pid = store.scope.get()
    principal = claim.aid if claim else "operator"
    op = values["operation"]
```

**Trap** — Assuming submission proves completion.

**Try** — Compare the controller record with the worker receipt.

## Message passing

Exchange structured requests across process boundaries. The transport poll receives a peer message so controller state and worker availability can converge.

[SOURCE VERIFIED] [pascal/transport.py L132](../../pascal/transport.py#L132)–136

```python
def poll(c, peer, address, d, key):
    mid = ident(d["machine"])
    m = machines.machine(c, mid)
    guard(
        peer == m["cert"]
```

**Trap** — Treating a heartbeat as a result.

**Try** — List fields needed to correlate a result.

## Persistent workflows

Save a graph separately from its attempts. Studio loads a specific version for a run so later edits do not silently change its definition.

[SOURCE VERIFIED] [pascal/studio.py L605](../../pascal/studio.py#L605)–613

```python
if action == "start":
    return start(
        coordinator,
        d["flow"],
        d["version"],
        d["nonce"],
        d.get("text", ""),
        d.get("debug", False),
    )
```

**Trap** — Editing a draft and expecting a running graph to change.

**Try** — Distinguish a version from a nonce.

## Retries

Attempt an eligible operation again after failure. The prepared loop bounds retries and checks operation safety so transient faults do not authorize arbitrary repeats.

[SOURCE VERIFIED] [pascal/engine.py L179](../../pascal/engine.py#L179)–188

```python
except (ConnectionError, TimeoutError) as exc:
    if (
        isinstance(exc, lifecycle.DeadlineExceeded)
        or not run.started
        or run.parent
        or request.tool_id not in lifecycle.SAFE
        or request.approval_id
        or retry >= run.config["retries"]
        or run.stopped
    ):
```

**Trap** — Retrying every timeout automatically.

**Try** — Identify three reasons to stop retrying.

## Idempotency

Recognize repeated delivery of one intent. The native request key combines workflow and nonce so the original intent can be recognized.

[SOURCE VERIFIED] [pascal/durable.py L274](../../pascal/durable.py#L274)–274

```python
idempotency_key="pascal-" + flow + "-" + nonce,
```

**Trap** — Generating a new nonce on every transport failure.

**Try** — Explain how a second operation could arise.

## Fault tolerance

Recover useful work after a component fails. The local ledger records pending outcomes so a lost owner can be distinguished from normal completion.

[SOURCE VERIFIED] [pascal/lifecycle.py L618](../../pascal/lifecycle.py#L618)–623

```python
def recover():
    """Only classify attempts whose exact local owner has disappeared."""
    with store.db() as c:
        c.execute("BEGIN IMMEDIATE")
        owners = {}
        for r in c.execute(
```

**Trap** — Equating process exit with success.

**Try** — Follow one lost owner through the recovery branch.

## Recovery

Resolve uncertain effects using evidence. Reconciliation maps a confirmed outcome back to a persistent state to avoid guessing after interruption.

[SOURCE VERIFIED] [pascal/lifecycle.py L660](../../pascal/lifecycle.py#L660)–665

```python
def reconcile(rid, outcome):
    if outcome not in {"applied", "not_applied"}:
        raise ValueError("Confirm applied or not_applied after inspecting the target.")
    with store.db() as c:
        c.execute("BEGIN IMMEDIATE")
        row = _check_user(c, rid)
```

**Trap** — Confirming a result without target evidence.

**Try** — Write the evidence needed before confirming a copy.

## Distributed execution limitations

An external service can commit before a local reply arrives. The native history adapter refuses to invent a missing run ID so uncertainty stays visible.

[SOURCE VERIFIED] [pascal/durable.py L202](../../pascal/durable.py#L202)–205

```python
def read(port, data):
    if not data.get("run"):
        raise ValueError("Unknown outcome. Reconcile using the original submission.")
    path = "runs/" + data["run"]
```

**Trap** — Promising exactly-once external effects.

**Try** — Draw the crash between the native response and receipt write.


# 11 Browser engineering inside a desktop

Use these cards as a working glossary. Read the meaning first. Cover the explanation, predict what the small source example does and open its link to see the enclosing scope. Fragments are study examples, not independent scripts. [SOURCE VERIFIED] The examples come from the named files. [INFERRED] The design reasons, traps and experiments are teaching interpretations.

## HTML

Markup declares the structure of a view. A named content element hosts changing pages so startup and navigation share a stable root.

[SOURCE VERIFIED] [pascal/ui/index.html L65](../../pascal/ui/index.html#L65)–66

```html
<div id="tabs" role="tablist" aria-label="Open workspaces"></div>
<div id="content" tabindex="-1"><p>Starting local execution engine…</p></div>
```

**Trap** — Looking for every generated form in static markup.

**Try** — Locate the script that replaces the placeholder.

## CSS

Rules map selectors to visual properties. The root variables centralize colors and type so components can share a visual vocabulary.

[SOURCE VERIFIED] [pascal/ui/workstation.css L1](../../pascal/ui/workstation.css#L1)–6

```css
:root {
  --desk: #d4d2cc;
  --face: #e5e3dc;
  --paper: #fafaf7;
  --ink: #20242a;
  --muted: #585e66;
```

**Trap** — Changing the first matching color without checking overrides.

**Try** — Inspect the computed background.

## JavaScript

Functions connect application state to user actions. openTool resolves metadata and redirects a selection so navigation can use IDs.

[SOURCE VERIFIED] [pascal/ui/app.js L434](../../pascal/ui/app.js#L434)–437

```javascript
function openTool(id) {
  const t = toolBy(id);
  if(!t) return status("This tool is no longer available. Refresh the workspace.");
  if(t.group==="Automation Studio")return openPage(t.group,["studio.health","studio.timeline","studio.durable"].includes(id)?"studio:10":"studio:0");
```

**Trap** — Assuming an ID is always present.

**Try** — Follow the missing-tool branch.

## DOM

The browser maintains a live tree of elements. replaceChildren installs the selected article so the shell stays mounted during navigation.

[SOURCE VERIFIED] [pascal/ui/app.js L408](../../pascal/ui/app.js#L408)–409

```javascript
$("#content").replaceChildren(page);
activePage = page;
```

**Trap** — Holding stale element references.

**Try** — Check isConnected after switching tabs.

## Events and callbacks

Register work for a future interaction. The submit callback prevents default navigation so a form can trigger local work in place.

[SOURCE VERIFIED] [pascal/ui/workspaces.js L337](../../pascal/ui/workspaces.js#L337)–341

```javascript
form.onsubmit = async (e) => {
  e.preventDefault();
  if (run.disabled) return;
  const args = dataOf(form);
  run.disabled = true;
```

**Trap** — Binding only to mouse clicks.

**Try** — Test Enter and a button click separately.

## Frontend state

Keep track of what the view currently represents. A selected tool and cached page are coordinated so reselecting a tool updates the visible form.

[SOURCE VERIFIED] [pascal/ui/app.js L385](../../pascal/ui/app.js#L385)–389

```javascript
if (toolId) {
  selectedTools[name] = toolId;
  if (pages.get(name)?.selectTool) pages.get(name).selectTool(toolId);
  else pages.delete(name);
}
```

**Trap** — Confusing a tab cache with persisted preferences.

**Try** — Trace a second selection in the same group.

## Component architecture

Build larger views from small reusable renderers. fieldHtml selects controls based on schema so each tool need not implement its own input page.

[SOURCE VERIFIED] [pascal/ui/workspaces.js L58](../../pascal/ui/workspaces.js#L58)–62

```javascript
function fieldHtml(f, v) {
  let c;
  v = v ?? f.default;
  if (f.kind === "select") c = sel(f.key, f.choices, v);
  else if (f.kind === "area") c = area(f.key, v, f.key === "text" ? 6 : 3);
```

**Trap** — Hardcoding one field in all forms.

**Try** — Trace how a select differs from an area.

## API communication

Send a request and interpret a structured response. The fetch call sends an envelope to the desktop route so JavaScript never imports a Python object.

[SOURCE VERIFIED] [pascal/ui/app.js L103](../../pascal/ui/app.js#L103)–108

```javascript
async function rpc(op, data) {
  const response = await fetch("/api", {
    method: "POST",
    headers: { "Content-Type": "application/json", "X-Pascal-Session": token || "" },
    body: JSON.stringify({ op, data, epoch: state?.epoch ?? -1 }),
  });
```

**Trap** — Ignoring a failed application response inside HTTP success.

**Try** — Find the branch handling ok false.

## Responsive interfaces

Adjust layout when available space changes. The resize listener reapplies standardView to keep navigation usable as the window changes.

[SOURCE VERIFIED] [pascal/ui/app.js L892](../../pascal/ui/app.js#L892)–892

```javascript
window.addEventListener("resize", standardView);
```

**Trap** — Testing only one screen width.

**Try** — Resize a study view and check focus order.

## CSS variables

Name reusable styling values. The classic palette separates accent from navy so changing one can have limited scope.

[SOURCE VERIFIED] [pascal/ui/workstation.css L10](../../pascal/ui/workstation.css#L10)–12

```css
--navy: #233c6a;
--accent: #344f82;
--wash: #e4eaf2;
```

**Trap** — Changing the application when editing the website palette.

**Try** — Find --navy in both CSS trees.

## Design systems

Repeat consistent component and state rules. Separate glyph choices follow modern and dark mode classes so existing controls adapt together.

[SOURCE VERIFIED] [pascal/ui/interface.css L7](../../pascal/ui/interface.css#L7)–10

```css
.line-glyph {display:none}
.modern .line-glyph,.dark .line-glyph,.active .line-glyph,.primary .line-glyph {display:inline}
.modern .classic-glyph,.dark .classic-glyph,.active .classic-glyph,.primary .classic-glyph {display:none}
button,select,input,textarea {transition:color 75ms ease-in,background-color 85ms ease-out,border-color 85ms ease-out}
```

**Trap** — Using color alone for state.

**Try** — Check a selected control in dark mode.

## Desktop bridges

A local protocol connects the web view and host. The private window loads a server URL so the native and browser clients share transport.

[SOURCE VERIFIED] [pascal/desktop.py L680](../../pascal/desktop.py#L680)–688

```python
app.window = webview.create_window(
    "PASCAL Workstation",
    url,
    width=1350,
    height=880,
    min_size=(780, 560),
    background_color="#d4d0c8",
)
webview.start(private_mode=True)
```

**Trap** — Expecting every browser to provide native dialogs.

**Try** — Compare a native-only action with an ordinary tool.


# 12 Verification and delivery

Use these cards as a working glossary. Read the meaning first. Cover the explanation, predict what the small source example does and open its link to see the enclosing scope. Fragments are study examples, not independent scripts. [SOURCE VERIFIED] The examples come from the named files. [INFERRED] The design reasons, traps and experiments are teaching interpretations.

## Git

Track sets of reviewed file changes. The website publication record identifies a commit so image-only changes can be distinguished from application source history.

[SOURCE VERIFIED] [website/DEPLOYMENT.md L5](../../website/DEPLOYMENT.md#L5)–5

```md
The [current commit](https://github.com/shariffakbar735-lab/pascal-website/commit/c27a09dcadca5072cdf0a1949245b7ceb43460ed) changed only 14 PNG files. [Pages deployed successfully](https://github.com/shariffakbar735-lab/pascal-website/actions/runs/50803794507). All workspace guides now show Classic Workstation. The interface comparison retains both genuine Command Center views. The capture tool checks the selected interface before saving each screenshot.
```

**Trap** — Assuming the root is a Git checkout.

**Try** — Run git -C website/publish log -2 --oneline.

## Testing

Turn an expectation into an executable check. The Durable example test checks the exact native config so a missing binding is observable.

[SOURCE VERIFIED] [tests/test_studio.py L269](../../tests/test_studio.py#L269)–273

```python
definition = self.call("validate", doc=example)
first, second = definition["steps"]
self.assertEqual(first["config"], {"mode": "upper"})
self.assertEqual(second["config"], {"source": first["key"], "suffix": "!"})
saved = self.call("save", doc=example)
```

**Trap** — Checking only for successful return.

**Try** — Predict which assertion fails if source is absent.

## Unit and integration tests

Choose how much real behavior a check exercises. The Studio fixture calls a real desktop dispatcher and can save a version without a running external worker.

[SOURCE VERIFIED] [tests/test_studio.py L46](../../tests/test_studio.py#L46)–50

```python
def call(self, action, **kw):
    return self.app.dispatch("studio", dict(action=action, **kw))

def start(self, d, **kw):
    return self.call("start", **self.call("save", doc=d), nonce=uuid4().hex, **kw)
```

**Trap** — Calling a translation test live service qualification.

**Try** — Compare the external smoke harness dependencies.

## Debugging

Locate the earliest wrong value. The output contract in the engine narrows a mismatch to the handler or its declared shape.

[SOURCE VERIFIED] [pascal/engine.py L312](../../pascal/engine.py#L312)–315

```python
failure_code = "invalid_output"
types = {"object": dict, "array": list, "text": str}
if not isinstance(result, types[spec.output]):
    raise ValueError("Tool returned an unexpected result type.")
```

**Trap** — Adding prints containing sensitive arguments.

**Try** — Set a breakpoint and inspect only type(result).

## Build systems

Transform authored files into reproducible outputs. The editor bundler selects a destination and uses esbuild so the browser can load a local asset.

[SOURCE VERIFIED] [packaging/editor/build.mjs L4](../../packaging/editor/build.mjs#L4)–5

```mjs
const dest=path.resolve(process.argv[2]);
const out=await build({entryPoints:["editor.js"],bundle:true,minify:true,metafile:true,format:"iife",target:"es2021",outfile:path.join(dest,"editor.js")});
```

**Trap** — Editing generated vendor JavaScript.

**Try** — Identify the original editor entry.

## Packaging

Collect programs and dependencies for another machine. The spec assembles GUI and CLI executables into one collection to share bundled assets.

[SOURCE VERIFIED] [PASCAL.spec L18](../../PASCAL.spec#L18)–20

```python
gui = EXE(pyz,a.scripts,[],exclude_binaries=True,name="PASCAL Workstation",console=False,icon=icon,upx=False)
cli = EXE(pyz,a.scripts,[],exclude_binaries=True,name="pascal",console=True,icon=icon,upx=False)
bundle = COLLECT(gui,cli,a.binaries,a.datas,name="PASCAL",upx=False)
```

**Trap** — Copying only the launcher.

**Try** — List assets that must remain beside the EXE.

## Installers

Register and distribute a packaged program on a machine. Per-user Inno settings place the program under local application data so setup can run with limited privileges.

[SOURCE VERIFIED] [packaging/windows/workstation.iss L13](../../packaging/windows/workstation.iss#L13)–15

```iss
PrivilegesRequired=lowest
DefaultDirName={localappdata}\Programs\PASCAL Workstation
DisableDirPage=yes
```

**Trap** — Confusing portable extraction with setup.

**Try** — Identify the optional desktop shortcut.

## CI/CD

Automate checks and delivery after controlled changes. The static builder verifies input hashes before copying so an unexpected artifact can stop publication. That is a local gate, not proof of desktop CI.

[SOURCE VERIFIED] [website/build.py L349](../../website/build.py#L349)–355

```python
for p in files:
    if not re.fullmatch(r"[\w.-]+", p["file"]):
        raise ValueError("Unexpected filename")
    path = source / p["file"]
    with path.open("rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != p["sha256"]:
            raise ValueError(f"Changed release file {path}")
```

**Trap** — Equating a hosted site with automated desktop builds.

**Try** — Design a private check stage before any publishing stage.

## GitHub Actions

Hosted jobs can build and publish repository content. The recorded Pages deployment tracks a website revision. A custom desktop workflow definition was not established.

[SOURCE VERIFIED] [website/DEPLOYMENT.md L13](../../website/DEPLOYMENT.md#L13)–13

```md
GitHub Pages reported **built**. The workflow completed successfully on 21 December 2026 at 11:51 UTC. The HTTPS source is the root of main in shariffakbar735-lab/pascal-website. The published [commit](https://github.com/shariffakbar735-lab/pascal-website/commit/338eef8004cfb7c1b2e6186b64c64c038008cf3d) and the local checkout both point to `338eef8004cfb7c1b2e6186b64c64c038008cf3d`.
```

**Trap** — Assuming website jobs compile Windows binaries.

**Try** — Compare Pages branch and the separate desktop spec.

## Release management

Bind a version to reviewed artifact bytes. The installer builder pins a ZIP so an unreviewed payload cannot silently replace the approved one.

[SOURCE VERIFIED] [packaging/windows/build.py L13](../../packaging/windows/build.py#L13)–17

```python
TARGET = ROOT / "dist/Phase-15-16"
ARCHIVE = TARGET / "PASCAL-Windows-x64.zip"
SETUP = "PASCAL-Setup-Windows-x64.exe"
VERSION = "1.0.0"
EXPECTED = "222e1e1c6998a1bdcc9355390383299e04437c4bccee125d8ea10fa0cd47a752"
```

**Trap** — Relying on a display version alone.

**Try** — Identify which pin would fail on a changed ZIP.

## Checksums

A digest lets you compare bytes with a reference. Streaming SHA-256 over an archive supports byte equality checks without loading the full file.

[SOURCE VERIFIED] [packaging/windows/build.py L21](../../packaging/windows/build.py#L21)–23

```python
def digest(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()
```

**Trap** — Treating a matching hash as a publisher signature.

**Try** — Compare the manifest and local package digest independently.


# 13 Eight practical engineering projects

[INFERRED] All edits are exercises in a separate private development copy. They have not been applied or tested as new features. Start each project in the chapter 1 study environment. Keep original copies, change one behavior at a time and compare output before and after. Never use the website publication checkout as your practice directory.

## Project 1   A button, a page and an actual result

Goal — learn DOM construction, CSS specificity, events and error handling. In workspaces.js change the expression at line 240 only. The outer condition preserves API Testing. Restrict the teaching label to the sample tool.

```javascript
(isAPI ? "Send request" : spec.id === "hash.text" ? "Run locally" : "Run tool") +
```

Next, add "Study" to the Home array at pascal/ui/app.js line 14. Inspect [pascal/ui/interface.js L68](../../pascal/ui/interface.js#L68) for route merging. In app.js inside render, after the breadcrumb assignment on line 444, insert this branch. The existing article owns the controls. Returning prevents fallback into workspace. The same api function reaches Python without a new bridge method.

```javascript
if (name === "Study") {
  const action = document.createElement("button");
  action.type = "button";
  action.className = "study-action";
  action.textContent = "Hash my sample";
  const view = document.createElement("pre");
  view.setAttribute("aria-live", "polite");
  p.append(action, view);
  action.onclick = async () => {
    const epoch = state.epoch;
    action.disabled = true;
    try {
      const value = await api("run", {
        id: "hash.text", args: {algorithm: "sha256", text: "PASCAL"}
      });
      if (p.isConnected && state.epoch === epoch) view.textContent = value;
    } catch (err) {
      if (p.isConnected && state.epoch === epoch) view.textContent = err.message;
    } finally {
      action.disabled = false;
    }
  };
  return;
}
```

Add a scoped rule to the end of pascal/ui/interface.css. Change the color to #244c86 and inspect computed styles. At app.js lines 324–326 root accent variables are set at runtime, so a base CSS edit alone may not win.

```css
.study-action { border-left: 4px solid #233c6a; padding-inline: 12px; }
```

```powershell
& $py -m pascal gui --browser
# After stopping the process with Ctrl+C
& $py -m pascal gui
```

Open Home → Study in Advanced. Test Enter and a click. Temporarily supply an invalid algorithm and restore it. Pass when both appearances show the chapter 2 digest, errors restore the button and repeated visits do not multiply requests. If the page is absent check NAV and render before CSS. Explore dialogs at [pascal/ui/app.js L268](../../pascal/ui/app.js#L268), palette items at [pascal/ui/interface.js L255](../../pascal/ui/interface.js#L255), pins at [pascal/ui/interface.js L159](../../pascal/ui/interface.js#L159) and recent entries at [pascal/projects.py L138](../../pascal/projects.py#L138). Compare their lifetimes.

## Project 2   Extend an existing backend field

Goal — preserve old requests while offering uppercase output. Read toolkit.py lines 26–32 and 176–186. Do not modify the shared ALGO choices. Replace the field list only at line 181 and the function at 185–186. Keep the rest of the decorator.

```python
[ALGO, TEXT, choice("display", "Display", ["lower", "upper"])],
```

```python
def hash_text(algorithm, text, display="lower"):
    digest = hashlib.new(algorithm, text.encode()).hexdigest()
    return digest.upper() if display == "upper" else digest
```

```powershell
& $py -m pascal tools describe hash.text
& $py -m pascal run hash.text --text PASCAL
& $py -m pascal run hash.text --text PASCAL --display upper
& $py -m pascal run hash.text --text PASCAL --display bad
& $py -m unittest discover -s tests -p test_workstation.py -v
```

The choice helper takes the first value as default. The same local permission applies. Pass when the original digest stays identical, upper changes only case and an invalid choice fails before handler execution. Unexpected keyword errors suggest schema/signature mismatch. Restore your file before the next lab.

## Project 3   Register and test a new tool

Goal — write a pure handler with a stable result shape. In the study copy add the following at module scope in pascal/toolkit.py. Lines 22–23 already import f and tool. The existing Programming group includes matching tools at workspaces.js line 133.

```python
@tool("study.lines", "Nonblank lines", "Programming",
      "Count lines with non-whitespace content.",
      [f("text", "Text", "area", required=True)], output="object")
def study_lines(text):
    return {"lines": sum(bool(line.strip()) for line in text.splitlines())}
```

The decorator defaults to local access. Leave delegation disabled. Row splitting handles a trailing newline. To test through the shared engine create tests/test_study_lines.py in your private copy. The CLI import loads registrars. The temporary profile must be selected before initialization.

```python
import os
import tempfile
import unittest
from unittest.mock import patch
from pascal import cli, engine, store

class StudyLines(unittest.TestCase):
    def setUp(self):
        root = tempfile.TemporaryDirectory()
        self.addCleanup(root.cleanup)
        scope = patch.dict(os.environ, PASCAL_DATA_DIR=root.name)
        scope.start()
        self.addCleanup(scope.stop)
        store.initialize()

    def test_contract(self):
        result = engine.execute("study.lines", {"text": "a\n \nb\n"})
        self.assertEqual(result, {"lines": 2})

    def test_refusals(self):
        for payload in ({}, {"text": 7}, {"text": "a", "other": "x"}):
            with self.subTest(payload=payload), self.assertRaises(ValueError):
                engine.execute("study.lines", payload)
```

```powershell
& $py -m unittest discover -s tests -p test_study_lines.py -v
& $py -m pascal run study.lines --text Atlas
& $py -m pascal runs list
```

Pass when both tests succeed, the CLI shows one line and history shows an attempt. Check registration imports if absent, uniqueness if startup fails and the output keyword if the handler ran but validation failed.

## Project 4   Read a run back from storage

Goal — match a durable ID and sequence to one CLI operation. Compare [pascal/store.py L26](../../pascal/store.py#L26) with [pascal/lifecycle.py L124](../../pascal/lifecycle.py#L124). Query the study profile read-only. Never edit a production ledger.

```powershell
& $py -m pascal run hash.text --text Atlas
@'
import os, sqlite3
from pathlib import Path
db = Path(os.environ["PASCAL_DATA_DIR"]) / "workstation.sqlite3"
c = sqlite3.connect(db.resolve().as_uri() + "?mode=ro", uri=True)
row = c.execute("SELECT run_id,tool_id,state FROM runs "
                "WHERE tool_id=? ORDER BY created DESC LIMIT 1",
                ("hash.text",)).fetchone()
print(row)
if row:
    for event in c.execute("SELECT seq,kind,state FROM run_events "
                           "WHERE run_id=? ORDER BY seq", (row[0],)):
        print(event)
print(c.execute("PRAGMA integrity_check").fetchone())
c.close()
'@ | & $py -B -
```

Expect a completed row, ordered events and ok. If absent, compare profile directories across shells. Pass when you can identify the admission insert and terminal transition. Then follow store.initialize to see how an earlier schema reached this shape.

## Project 5   A local provider without billing

Goal — separate model availability from transport. Read [pascal/providers.py L60](../../pascal/providers.py#L60) and [tests/test_operations.py L311](../../tests/test_operations.py#L311). Begin with a fixture.

```powershell
& $py -m unittest discover -s tests -p test_operations.py -k stream_and_tool -v
Get-NetTCPConnection -State Listen -LocalPort 11434
```

If an existing trusted offline Ollama service already has a local-only model, open AI Provider Setup Center in the study GUI. Select Ollama, verify loopback port 11434 and /v1. Confirm no cloud relay or fallback. Select an installed offline model, save in a disposable account and request the word ATLAS. Compare the exact response and model. Do not download a model or enter a paid key. If absent, use tests/ai_engineering_smoke.py --browser with the browser path in chapter 15. Identify the synthetic model in that harness. Pass the fixture lab by explaining a valid stream and an incomplete one. Report inference as unverified unless you observed a real local response. A refused connection happens before model selection can succeed.

## Project 6   Inspect a real local graph

Goal — separate scheduling from data references. In local Studio create input start, transform format in upper mode depending on start with value $start, then output report depending on format with value $format. Save and run Hello Atlas. Inspect each task. Compare with the following equivalent dispatcher lab using [pascal/studio.py L598](../../pascal/studio.py#L598).

```powershell
@'
import os, tempfile, time, uuid
from pathlib import Path
with tempfile.TemporaryDirectory() as tmp:
    os.environ['PASCAL_DATA_DIR'] = str(Path(tmp) / 'fresh')
    from pascal.desktop import Desktop
    from pascal import store
    app = Desktop()
    try:
        call = app.dispatch
        doc = dict(name='Handbook trial', nodes=[
            dict(id='start',kind='input'),
            dict(id='format',kind='transform',args=dict(mode='upper',value='$start'),depends=['start']),
            dict(id='report',kind='output',args=dict(value='$format'),depends=['format'])])
        saved = call('studio',dict(action='save',doc=doc))
        oid = call('studio',dict(action='start',nonce=uuid.uuid4().hex,text='Hello Atlas',**saved))
        for _ in range(200):
            obj = call('objectives',dict(action='inspect',id=oid))
            if obj['finished'] is not None: break
            time.sleep(0.1)
        values = [t['result']['evidence']['observation'] for t in obj['tasks']]
        print(obj['state'],values)
        assert values == ['Hello Atlas','HELLO ATLAS','HELLO ATLAS']
        with store.db() as c:
            print('schema',c.execute('PRAGMA user_version').fetchone()[0],
                  'integrity',c.execute('PRAGMA integrity_check').fetchone()[0],
                  'receipts',c.execute('SELECT count(*) FROM studio_receipts').fetchone()[0])
    finally:
        app.close()
'@ | & $py -B -
```

[DOCUMENTED] Handbook chapter 15 records Hello Atlas, HELLO ATLAS and HELLO ATLAS. Require all observations and one receipt. A wrong final value points to the output reference. Compare with the native grammar in [tests/test_studio.py L278](../../tests/test_studio.py#L278).

## Project 7   Build a local plugin

Goal — compare authoring with host execution. Read [pascal_sdk/examples/clean-lines.pascal.json L20](../../pascal_sdk/examples/clean-lines.pascal.json#L20) and [pascal_sdk/__main__.py L37](../../pascal_sdk/__main__.py#L37). Use unused output names in your practice copy.

```powershell
& $py -m pascal_sdk check .\pascal_sdk\examples\clean-lines.pascal.json
& $py -m pascal_sdk templates
& $py -m pascal_sdk new "Custom tool" study-label
Get-Content .\study-label\plugin.json
& $py -m pascal_sdk check study-label/plugin.json
& $py -m pascal_sdk test study-label/plugin.json label "Patch One"
& $py -m pascal_sdk build study-label/plugin.json study-label.pascal.json
```

Predict the result from step order. Change only the description and repeat validation and test. Output should be unchanged. Test an unsupported transform in a separate draft. Pass when the valid package builds and you can justify its permissions. Packaging is separate from signing or installing.

## Project 8   Validate a Windows distribution

Goal — trace frozen assets to a working ZIP. Use a disposable build copy with empty output folders. Check [PASCAL.spec L13](../../PASCAL.spec#L13) and [packaging/portable.py L63](../../packaging/portable.py#L63). Stop if PASCAL_DIST_DIR points elsewhere. Require WebView2. Run one line at a time and stop after failures.

```powershell
& $py -m pip install pyinstaller playwright
& $py -m unittest discover -s tests -v
& $py -m PyInstaller PASCAL.spec
& .\dist\PASCAL\pascal.exe run hash.text --text PASCAL
& $py tests/windows_package_smoke.py
& $py packaging/portable.py
& $py tests/verify_distribution.py
Get-FileHash .\dist\PASCAL-Windows-x64.zip -Algorithm SHA256
```

Compare the frozen digest with chapter 2. Check asset inclusion if the editor is missing. Check hidden imports for a runtime import failure. Pass only after smoke, extraction and digest verification. The installer consumes a separately pinned ZIP. Do not change the release pin for a study build.


# 14 Debug the first wrong boundary

## Stop before changing code

[INFERRED] Reproduce a single failure in the isolated shell. Record the command, expected result, actual result, profile alias and the earliest failing stage. Strip secrets and personal paths. Start with the error type at the end of a traceback and move upward to the first frame in pascal/. Do not assume the line reporting the failure introduced it.

## Python without changing the source

In VS Code choose Python: Select Interpreter from Ctrl+Shift+P. Pick the same venv as $py. Launch from the integrated terminal with the study environment. F9 toggles breakpoints. F5 continues, F10 steps over, F11 enters a function and Shift+F11 returns. If using a separate launch configuration, explicitly supply the disposable PASCAL_DATA_DIR because a new debugger shell might not inherit terminal changes. A standard-library alternative follows.

```powershell
& $py -m pdb -m pascal run hash.text --text PASCAL
```

```text
b pascal/engine.py:274
b pascal/engine.py:300
c
p spec.id
p list(values.keys())
c
s
where
continue
```

The second -m is a pdb option selecting the target module. b sets a line breakpoint. c continues. p evaluates an expression, so inspect only small synthetic values. s enters the next call. where prints the stack. Quit at the restart prompt with q. The CLI avoids browser threads while you learn to inspect frames. For GUI work put a debugger breakpoint at Jobs.submit and another inside _dispatch, then compare the active thread names.

## Browser and native diagnosis

Launch gui --browser. In Chromium DevTools use Sources to break on workspaces.js line 347 and app.js line 143. In Network filter /api and compare submit_run with run_result. Check the response status, ok and ready separately. Never export complete headers or a HAR containing the session. In Elements inspect the selected article and computed style. In Console read the first exception. Reproduce once in native mode to distinguish resource or WebView2 failures from browser logic.

[SOURCE VERIFIED] [pascal/desktop.py L625](../../pascal/desktop.py#L625)–634

```python
    response = {"ok": True, "result": value}
except permissions.PendingApproval as pending:
    response = {"ok": False, **pending.response()}
except Exception as exc:
    from .dev_process import CommandFailure

    response = {"ok": False, "error": str(exc) or type(exc).__name__}
    if isinstance(exc, CommandFailure):
        response["result"] = exc.result
self.send_data(
```

HTTP 403 occurs earlier than this block. A pending approval has its own response. A caught exception can still return structured command output. Reading only status codes loses this distinction.

## Five failure drills

### 1   Rejected field

Run the sample hash with --algorithm invalid. Stop at field choices.

Expect validation failure and no handler invocation. Compare the actual key with the metadata returned by tools describe.

### 2   Stale project

Open the epoch guard in a debugger and compare a saved request epoch with the value after switching. No write is needed.

Predict a selection error before _dispatch. Reload the view instead of replaying a stale write.

### 3   Missing run

Point the read-only project 4 query at a fresh, uninitialized study folder.

Expect a file-open error. Verify the selected directory. A writable connection could hide this bug by creating an empty file.

### 4   Workflow mismatch

Read the saved-version test and remove source on paper while retaining depends.

Predict mixed-case output despite successful ordering. Check each intermediate value and the native config.

### 5   Broken launch

Compare a CLI invocation with browser and GUI under the same study profile.

Failure in all three suggests imports or migration. Browser-only success narrows investigation to native hosting and bundled assets. Inspect desktop.launch and console output before reinstalling.

## Regression discipline

Read the fixture in [tests/test_execution_contract.py L15](../../tests/test_execution_contract.py#L15). Identify where the selected profile is restored, then read the assertion. Reproduce one failure alone with -k, rerun its entire module, run discovery, then exercise the relevant browser and native paths. Capture exit codes immediately. After a packaging error inspect PyInstaller warnings, spec data paths and the exact archive being tested. Never treat a startup event or a green fixture as complete release evidence.


## Work a failure backwards

Suppose the digest view never leaves Running. First determine whether the handler ran. Inspect the submit_run response. A missing ID points to admission or the transport. With an ID, compare the last run event and a single run_result response. If the ledger reports completed and a raw reply contains the value, stop debugging the handler. Inspect the DOM renderer and current page selection. If a different desktop consumed the result or scope changed, inspect ownership and lifecycle separately.

| Observation | Next observation | Evidence to retain |
|---|---|---|
| No POST in browser | Submit handler and disabled state | Synthetic input and file line |
| 403 | Host and session lifetime | Status only, never the token |
| ok false | Structured review or validation error | Error category and tool ID |
| ready false | Most recent event and dependencies | Run ID, state and elapsed time |
| Value but blank view | resultView and attached article | Redacted type and selected page |

## Make a regression test earn its place

Write a prediction before editing. For project 3 the invalid integer should fail during field validation. Temporarily change the expected exception in your private test to an unrelated exception type and run the single test. You should see a failure from the actual validation path. Restore the correct assertion. If the test stays green, confirm discovery selected the intended method and that the file on disk matches the editor.

Record your conclusion in four lines. Give the symptom, earliest broken contract, smallest correction and one passing negative test. Avoid claiming that a successful retry explains a failure.

# 15 PowerShell and script laboratory

The commands below are individual exercises. Start in the source root with $py, PYTHONPATH and both study directories from chapter 1. R reads local evidence, D can write a database, S starts a process, W writes files and P publishes. O can overwrite or remove data. Stop at errors. Inspect $LASTEXITCODE immediately after external programs. Use Ctrl+C for a foreground service, then verify pending effects. No command here requires bypassing security controls.

[DOCUMENTED] indicates a repository recipe, sometimes with python replaced by the explicit $py. [INFERRED] indicates a proposed investigation. See the original handbook appendices A and B for runner and command IDs. These lessons select commands by question, including the situations where running a script is inappropriate.

### 1   Navigation   /   R

```powershell
Get-ChildItem .\pascal -Recurse -File -Filter *.py
```

[INFERRED] Enumerate Python files under pascal only. Recurse descends, File excludes directories and Filter limits extensions. Use the output to identify ownership.

### 2   File inspection   /   R

```powershell
Select-String -Path .\pascal\ui\*.js -SimpleMatch 'submit_run'
```

[INFERRED] Search sibling scripts literally. Expect requestDesktop. A regex metacharacter cannot change this search.

### 3   Python environment   /   R

```powershell
& $py -c "import sys; print(sys.executable)"
```

[INFERRED] Run one Python expression with -c. Compare the printed interpreter with your editor selection before debugging imports.

### 4   Dependencies   /   R

```powershell
& $py -m pip check
```

[INFERRED] Ask the selected interpreter to check installed distribution constraints. Resolve mismatches in the study venv.

### 5   Application startup   /   DS

```powershell
& $py workstation.py
```

[INFERRED] Run the file entry directly. Look for a window and inspect terminal errors. Use the module route below to compare entry points.

### 6   CLI   /   D

```powershell
& $py -m pascal tools describe hash.text
```

[INFERRED] Request metadata by ID. Expect field names and output type. Even help can initialize storage.

### 7   CLI history   /   D

```powershell
& $py -m pascal runs events $runId
```

[INFERRED] Use a study ID from runs list. events reads ordered changes. A different project can hide the desired run.

### 8   GUI   /   DS

```powershell
& $py -m pascal gui --browser
```

[INFERRED] gui selects desktop launch. The flag opens the browser branch. Keep its session private and stop the parent process after testing.

### 9   GUI native   /   DS

```powershell
& $py -m pascal gui
```

[DOCUMENTED] Omit the flag to create the native view. Compare first launch with a repeat in the same disposable profile.

### 10   Tests   /   DS

```powershell
& $py -m unittest discover -s tests -p test_studio.py -k durable -v
```

[INFERRED] discover loads tests from -s. -p narrows filenames, -k filters method names and -v shows each result. Confirm the number is nonzero.

### 11   Full regression   /   DS

```powershell
& $py -m unittest discover -s tests -v
```

[DOCUMENTED] Run discoverable tests. Standalone smoke scripts are separate. Use a disposable account and inspect the first failing assertion.

### 12   Browser harness   /   DS

```powershell
& $py tests/desktop_smoke.py --browser "$browser"
```

[DOCUMENTED] Set $browser to the full installed Chromium executable path. The argument selects the browser for Playwright. Expect assertions and process exit.

### 13   Synthetic AI   /   DS

```powershell
& $py tests/ai_engineering_smoke.py --browser "$browser"
```

[INFERRED] Drive a disposable desktop against the synthetic model harness. Verify the test exit code and inspect synthetic response handling.

### 14   Database   /   R

```powershell
sqlite3 -readonly "$db" "PRAGMA user_version; PRAGMA foreign_key_check;"
```

[INFERRED] Optional SQLite CLI. Set $db to an existing closed study copy. The first statement prints a version, the second prints violations. Project 4 works without this executable.

### 15   Git   /   R

```powershell
git -C website/publish status --short --branch
```

[INFERRED] Run Git inside the separate website checkout. Print compact changes and branch information. Avoid treating this as desktop status.

### 16   Git history   /   R

```powershell
git -C website/publish log -2 --oneline
```

[INFERRED] Read two local revisions as short subjects. Compare with the separate service history before attributing changes.

### 17   Debugging   /   D

```powershell
& $py -m pdb -m pascal run hash.text --text PASCAL
```

[INFERRED] Start the debugger targeting the package CLI and supply the sample text. Use chapter 14 breakpoints. Avoid inspecting secrets.

### 18   Packaging   /   W

```powershell
& $py -m PyInstaller PASCAL.spec
```

[INFERRED] Read the root spec to construct a shared executable collection. Expect dist/PASCAL in a clean standard build copy. Decline replacement prompts.

### 19   Portable packaging   /   O

```powershell
& $py packaging/portable.py
```

[DOCUMENTED] Stage notices and write the archive from the frozen collection. Run only in the disposable copy. Inspect the generated ZIP independently.

### 20   Installer build   /   O

```powershell
& $py packaging/windows/build.py
```

[DOCUMENTED] Read only as a release exercise. Uses ISCC and a pinned Phase-15-16 ZIP. It can replace setup. A changed pin must block the build until review.

### 21   Installer test   /   ODS

```powershell
& $py packaging/windows/verify.py
```

[DOCUMENTED] Read only here. In a dedicated Windows VM the script changes registration, installs, upgrades and removes test files. Never run against an occupied installation.

### 22   Website build   /   O

```powershell
& $py website/build.py
```

[DOCUMENTED] Read only unless in an isolated site build copy. Checks manifest hashes before replacing website/dist. Expect refusal for a changed payload.

### 23   Website preview   /   S

```powershell
& $py -m http.server 8765 --bind 127.0.0.1 --directory website/dist
```

[INFERRED] Serve only the built directory on loopback port 8765. Open /download.html and stop with Ctrl+C. Never serve the project root.

### 24   Website verification   /   S

```powershell
& $py website/tools/verify.py
```

[DOCUMENTED] Exercise browser and layout checks against static output. Inspect the resulting assertions before considering deployment.

### 25   GitHub Pages review   /   R

```powershell
git -C website/publish diff --cached --stat
```

[INFERRED] Show staged file statistics without changing the remote. Inspect the complete staged content privately before authorizing publication.

### 26   GitHub Pages deployment   /   P

```powershell
git -C website/publish push origin main
```

[INFERRED] Study only. This sends committed main to the configured public remote and may trigger Pages. Publication needs explicit authority. Verify the deployed revision and files independently.

## How to read a script before running it

Start at the __main__ guard. Work backwards from subprocess calls, file writes and external destinations. In the Windows builder, compare the root, version and digest constants with the actual ZIP. Look at the code immediately before and after compiler launch. A missing compiler and a digest mismatch occur at different stages.

[SOURCE VERIFIED] [packaging/windows/build.py L26](../../packaging/windows/build.py#L26)–44

```python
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
```

The temporary directory limits extraction lifetime. check=True propagates a nonzero compiler exit. It cannot certify the installer UX. Compare with packaging/windows/verify.py before proposing any release. To study the website safely start at [website/build.py L343](../../website/build.py#L343) and stop before output replacement. The publication checkout has its own history.


# 16 Your ten-stage curriculum

## 1   Repository navigation

Learn modules and text search. Read handbook 00, 02, 31 followed by [workstation.py L1](../../workstation.py#L1) → [pascal/cli.py L427](../../pascal/cli.py#L427).

```powershell
Get-ChildItem .\pascal -Recurse -File -Filter *.py
```

Find both launchers and one handler using only an ID. **Ready to advance** — Explain why the first search result might be a test.

## 2   Application architecture

Learn lifetime and host boundaries. Read handbook 03, 04 followed by [pascal/desktop.py L669](../../pascal/desktop.py#L669) → [pascal/desktop.py L563](../../pascal/desktop.py#L563).

```powershell
& $py -m pascal gui --browser
```

Draw the server and first state request. **Ready to advance** — Identify what survives closing the browser.

## 3   Frontend development

Learn dom events and responsive state. Read handbook 20, 32 followed by [pascal/ui/app.js L443](../../pascal/ui/app.js#L443) → [pascal/ui/interface.js L120](../../pascal/ui/interface.js#L120).

```powershell
& $py -m pascal gui
```

Complete project 1 and trace both interface choices. **Ready to advance** — Show a failed request with a usable button.

## 4   Backend development

Learn field and output contracts. Read handbook 05, appendix I followed by [pascal/toolkit.py L176](../../pascal/toolkit.py#L176) → [pascal/engine.py L98](../../pascal/engine.py#L98).

```powershell
& $py -m pascal tools describe hash.text
```

Complete projects 2 and 3 with a refusal test. **Ready to advance** — Explain why one field is rejected before dispatch.

## 5   Execution architecture

Learn queues, cancellation and recovery. Read handbook 05, 18 followed by [pascal/jobs.py L29](../../pascal/jobs.py#L29) → [pascal/lifecycle.py L130](../../pascal/lifecycle.py#L130).

```powershell
& $py -m pascal runs events $runId
```

Draw parent and child changes from a study run. **Ready to advance** — Distinguish transient value and durable evidence.

## 6   Databases and persistence

Learn sql and transactions. Read handbook 19, appendix C followed by [pascal/store.py L39](../../pascal/store.py#L39) → [pascal/lifecycle.py L124](../../pascal/lifecycle.py#L124).

```powershell
sqlite3 -readonly "$db" "PRAGMA user_version; PRAGMA foreign_key_check;"
```

Complete project 4 and compare migration cases. **Ready to advance** — Explain why WAL matters to a closed backup.

## 7   Security and permissions

Learn caller and resource binding. Read handbook 06, 07, 26 followed by [pascal/permissions.py L751](../../pascal/permissions.py#L751) → [pascal/permissions.py L951](../../pascal/permissions.py#L951).

```powershell
& $py -m unittest discover -s tests -v
```

Read the duplicate consumer test and follow its receipt. **Ready to advance** — Explain why changing arguments requires re-evaluation.

## 8   AI engineering and agents

Learn planning, retrieval and evaluation. Read handbook 08–10 followed by [pascal/orchestration.py L752](../../pascal/orchestration.py#L752) → [pascal/ai_lab.py L571](../../pascal/ai_lab.py#L571).

```powershell
& $py tests/ai_engineering_smoke.py --browser "$browser"
```

Complete project 5 and draw a tools-only plan. **Ready to advance** — State exactly what the model fixture cannot prove.

## 9   Automation and distributed systems

Learn versions, grants and messages. Read handbook 15–17 followed by [pascal/durable.py L251](../../pascal/durable.py#L251) → [pascal/worker.py L363](../../pascal/worker.py#L363).

```powershell
& $py -m unittest discover -s tests -p test_studio.py -k durable -v
```

Complete projects 6 and 7, then draw the lost-reply case. **Ready to advance** — Explain when to reuse a nonce.

## 10   Testing and release

Learn evidence, build boundaries and checksums. Read handbook 22–24, 33 followed by [PASCAL.spec L13](../../PASCAL.spec#L13) → [website/build.py L343](../../website/build.py#L343).

```powershell
& $py -m PyInstaller PASCAL.spec
```

Complete project 8 in a disposable copy. **Ready to advance** — Distinguish CLI, browser, native, install and deployment proof.

Use chapter 15 prerequisites and safety codes for every command. Budget one study session per stage, then repeat the difficult stages without notes. Keep one example of a wrong prediction and its correction in your own engineering log.


## Final practical examination

Use a fresh study session. Give yourself one hour without the handbook. Keep the editor and command shell available. Begin with a lowercase text example. Hand in a trace sheet that lists the UI field, JSON key, backend caller, normalization rule, policy decision, run ID, output type and displayed value.

| Points | Demonstration | Required evidence |
|---|---|---|
| 2 | Locate the operation | Show the generated control and decorated function |
| 2 | Trace the asynchronous boundary | Identify the first response and the later value |
| 2 | Explain a refusal | Predict the exact validation branch before running it |
| 2 | Inspect storage | Find the same run in events without editing the database |
| 2 | Verify a change | Present a positive test and a negative test from a private copy |

Aim for eight points with no skipped safety checks. Repeat any weak area using a different example. If you cannot explain why a blocked action was denied, return to scope and authorization before attempting any operation with external effects. Keep the trace sheet as a worked example for your next debugging session.

# 17 Glossary and source study index

Use this glossary in reverse. Pick a term, open the source in the third column and explain the term using the actual surrounding function. The corresponding concept chapters include traps and practice tasks.

| Term | Meaning in this course | Source |
|---|---|---|
| AES-GCM | Authenticated encryption protects both secrecy and integrity | [pascal/snapshots.py L67](../../pascal/snapshots.py#L67) |
| API communication | Send a request and interpret a structured response | [pascal/ui/app.js L103](../../pascal/ui/app.js#L103) |
| APIs and request handling | A named request crosses a boundary | [pascal/ui/app.js L107](../../pascal/ui/app.js#L107) |
| Agent orchestration | Coordinate assignments using shared state | [pascal/orchestration.py L770](../../pascal/orchestration.py#L770) |
| Application lifecycle | A process must release what it owns | [pascal/desktop.py L691](../../pascal/desktop.py#L691) |
| Approval workflows | A person reviews a concrete request | [pascal/permissions.py L823](../../pascal/permissions.py#L823) |
| Asynchronous programming | Wait for a result without freezing the page | [pascal/ui/workspaces.js L347](../../pascal/ui/workspaces.js#L347) |
| Authentication | Establish who is communicating | [pascal/desktop.py L608](../../pascal/desktop.py#L608) |
| Authorization | Decide whether this request may proceed | [pascal/engine.py L276](../../pascal/engine.py#L276) |
| Build systems | Transform authored files into reproducible outputs | [packaging/editor/build.mjs L4](../../packaging/editor/build.mjs#L4) |
| CI/CD | Automate checks and delivery after controlled changes | [website/build.py L349](../../website/build.py#L349) |
| CSS | Rules map selectors to visual properties | [pascal/ui/workstation.css L1](../../pascal/ui/workstation.css#L1) |
| CSS variables | Name reusable styling values | [pascal/ui/workstation.css L10](../../pascal/ui/workstation.css#L10) |
| Capability-based access | Describe powers needed for one action | [pascal/permissions.py L512](../../pascal/permissions.py#L512) |
| Checksums | A digest lets you compare bytes with a reference | [packaging/windows/build.py L21](../../packaging/windows/build.py#L21) |
| Chunking | Divide long documents into bounded pieces | [pascal/documents.py L384](../../pascal/documents.py#L384) |
| Classes and objects | A class describes the state that one instance owns | [pascal/desktop.py L41](../../pascal/desktop.py#L41) |
| Component architecture | Build larger views from small reusable renderers | [pascal/ui/workspaces.js L58](../../pascal/ui/workspaces.js#L58) |
| Concurrency | Independent requests may overlap | [pascal/jobs.py L103](../../pascal/jobs.py#L103) |
| Context windows | A model can process only a bounded amount at one time | [pascal/retrieval.py L155](../../pascal/retrieval.py#L155) |
| DOM | The browser maintains a live tree of elements | [pascal/ui/app.js L408](../../pascal/ui/app.js#L408) |
| Database integrity | Check structure independently of business correctness | [pascal/operations.py L158](../../pascal/operations.py#L158) |
| Debugging | Locate the earliest wrong value | [pascal/engine.py L312](../../pascal/engine.py#L312) |
| Dependency injection | Give an object a collaborator when constructing it | [pascal/desktop.py L54](../../pascal/desktop.py#L54) |
| Design systems | Repeat consistent component and state rules | [pascal/ui/interface.css L7](../../pascal/ui/interface.css#L7) |
| Desktop bridges | A local protocol connects the web view and host | [pascal/desktop.py L680](../../pascal/desktop.py#L680) |
| Digital signatures | A signature connects bytes to a signing identity | [pascal_sdk/__init__.py L252](../../pascal_sdk/__init__.py#L252) |
| Distributed execution limitations | An external service can commit before a local reply arrives | [pascal/durable.py L202](../../pascal/durable.py#L202) |
| Embeddings | Represent content as a numeric vector | [pascal/embeddings.py L185](../../pascal/embeddings.py#L185) |
| Error handling | Separate a failed prerequisite from an unexpected crash | [pascal/desktop.py L626](../../pascal/desktop.py#L626) |
| Event-driven programming | A callback runs when something happens | [pascal/ui/app.js L933](../../pascal/ui/app.js#L933) |
| Events and callbacks | Register work for a future interaction | [pascal/ui/workspaces.js L337](../../pascal/ui/workspaces.js#L337) |
| Execution identifiers | A durable handle links observations | [pascal/engine.py L64](../../pascal/engine.py#L64) |
| Fault tolerance | Recover useful work after a component fails | [pascal/lifecycle.py L618](../../pascal/lifecycle.py#L618) |
| Foreign keys | A database can enforce a relationship | [pascal/store.py L31](../../pascal/store.py#L31) |
| Frontend state | Keep track of what the view currently represents | [pascal/ui/app.js L385](../../pascal/ui/app.js#L385) |
| Git | Track sets of reviewed file changes | [website/DEPLOYMENT.md L5](../../website/DEPLOYMENT.md#L5) |
| GitHub Actions | Hosted jobs can build and publish repository content | [website/DEPLOYMENT.md L13](../../website/DEPLOYMENT.md#L13) |
| HMAC | A shared secret lets the application detect altered records | [pascal/permissions.py L672](../../pascal/permissions.py#L672) |
| HTML | Markup declares the structure of a view | [pascal/ui/index.html L65](../../pascal/ui/index.html#L65) |
| Idempotency | Recognize repeated delivery of one intent | [pascal/durable.py L274](../../pascal/durable.py#L274) |
| Imports and dependency management | An imported module can run setup code | [pascal/cli.py L16](../../pascal/cli.py#L16) |
| Indexes | An extra lookup structure can reduce scanning | [pascal/store.py L164](../../pascal/store.py#L164) |
| Installers | Register and distribute a packaged program on a machine | [packaging/windows/workstation.iss L13](../../packaging/windows/workstation.iss#L13) |
| Interfaces and abstractions | A contract lets different implementations accept the same request shape | [pascal/engine.py L47](../../pascal/engine.py#L47) |
| JavaScript | Functions connect application state to user actions | [pascal/ui/app.js L434](../../pascal/ui/app.js#L434) |
| LLMs | A language model generates a response from supplied context | [pascal/assistant.py L74](../../pascal/assistant.py#L74) |
| Logging | Record diagnostic evidence without changing the main result | [pascal/engine.py L380](../../pascal/engine.py#L380) |
| Machine enrollment | Introduce a peer before ordinary communication | [pascal/worker.py L45](../../pascal/worker.py#L45) |
| Message passing | Exchange structured requests across process boundaries | [pascal/transport.py L132](../../pascal/transport.py#L132) |
| Migrations | Upgrade durable state in a controlled order | [pascal/store.py L65](../../pascal/store.py#L65) |
| Model API requests | Translate an intent into the protocol a provider expects | [pascal/assistant.py L83](../../pascal/assistant.py#L83) |
| Model evaluation | Compare generated output against expected behavior | [pascal/ai_lab.py L571](../../pascal/ai_lab.py#L571) |
| Modules and packages | A module groups related definitions | [pascal/toolkit.py L22](../../pascal/toolkit.py#L22) |
| Packaging | Collect programs and dependencies for another machine | [PASCAL.spec L18](../../PASCAL.spec#L18) |
| Permissions | Settings restrict permitted operations | [pascal/permissions.py L544](../../pascal/permissions.py#L544) |
| Persistent workflows | Save a graph separately from its attempts | [pascal/studio.py L605](../../pascal/studio.py#L605) |
| Primary keys | A key identifies one row | [pascal/store.py L165](../../pascal/store.py#L165) |
| Process isolation | A separate process has separate memory but may share account permissions | [pascal/dev_process.py L503](../../pascal/dev_process.py#L503) |
| Providers and model abstraction | A provider hosts a model behind an API | [pascal/providers.py L17](../../pascal/providers.py#L17) |
| Queues | Waiting work consumes finite capacity | [pascal/lifecycle.py L23](../../pascal/lifecycle.py#L23) |
| RAG | Look up evidence before composing an answer | [pascal/ai_lab.py L507](../../pascal/ai_lab.py#L507) |
| Recovery | Resolve uncertain effects using evidence | [pascal/lifecycle.py L660](../../pascal/lifecycle.py#L660) |
| Relational databases | Store related facts in separate records | [pascal/lifecycle.py L124](../../pascal/lifecycle.py#L124) |
| Release management | Bind a version to reviewed artifact bytes | [packaging/windows/build.py L13](../../packaging/windows/build.py#L13) |
| Remote execution | One computer requests work on another | [pascal/remote.py L141](../../pascal/remote.py#L141) |
| Request validation | Reject an unexpected shape before work starts | [pascal/engine.py L254](../../pascal/engine.py#L254) |
| Responsive interfaces | Adjust layout when available space changes | [pascal/ui/app.js L892](../../pascal/ui/app.js#L892) |
| Retries | Attempt an eligible operation again after failure | [pascal/engine.py L179](../../pascal/engine.py#L179) |
| Retrieval | Select relevant permitted evidence | [pascal/retrieval.py L146](../../pascal/retrieval.py#L146) |
| Rollbacks | A failed transaction can abandon uncommitted changes | [pascal/store.py L32](../../pascal/store.py#L32) |
| SQL | Describe which records to retrieve or modify | [pascal/knowledge.py L623](../../pascal/knowledge.py#L623) |
| SQLite | A file can hold a transactional database | [pascal/store.py L29](../../pascal/store.py#L29) |
| Secret management | Keep credentials separate from ordinary configuration | [pascal/providers.py L329](../../pascal/providers.py#L329) |
| Serialization | Turn a structured result into transferable text | [pascal/engine.py L316](../../pascal/engine.py#L316) |
| State machines | Only certain moves are legal | [pascal/lifecycle.py L48](../../pascal/lifecycle.py#L48) |
| Streaming | A service can send a sequence of partial answers | [pascal/ai_lab.py L351](../../pascal/ai_lab.py#L351) |
| Structured outputs | Require results with fields a program can interpret | [pascal/ai_lab.py L53](../../pascal/ai_lab.py#L53) |
| Tables and relationships | A table groups records with the same structure | [pascal/store.py L162](../../pascal/store.py#L162) |
| Testing | Turn an expectation into an executable check | [tests/test_studio.py L269](../../tests/test_studio.py#L269) |
| Threads and processes | Threads share memory while processes have separate address spaces | [pascal/desktop.py L640](../../pascal/desktop.py#L640) |
| Threat modelling | Ask which asset could be harmed by a mistaken or hostile action | [pascal/desktop.py L99](../../pascal/desktop.py#L99) |
| Tool calling | A model may propose a structured operation | [pascal/ai_lab.py L465](../../pascal/ai_lab.py#L465) |
| Transactions | Commit a related set of writes together | [pascal/store.py L54](../../pascal/store.py#L54) |
| Unit and integration tests | Choose how much real behavior a check exercises | [tests/test_studio.py L46](../../tests/test_studio.py#L46) |
| Vector databases | Store vectors and their source references for similarity retrieval | [pascal/retrieval.py L129](../../pascal/retrieval.py#L129) |
| Workers | A separate program receives bounded assignments | [pascal/worker.py L407](../../pascal/worker.py#L407) |


# 18 Explain PASCAL in an interview

PASCAL is a Python technical workstation. A native pywebview window hosts an HTML, CSS and JavaScript application on Windows using WebView2. A local HTTP bridge shares execution services with the CLI. SQLite preserves project and execution evidence. The engineering challenge is keeping authority and evidence consistent when a job outlives a click, needs human review or crosses a process boundary.

[SOURCE VERIFIED] Engineering contributions visible in the checkout include the schema-driven registry, action-bound review and receipts, versioned agent assignments, local search and context selection, Durable translation, scoped plugin contributions, authenticated worker polling and a two-program Windows bundle. [UNKNOWN] The checkout cannot prove individual authorship. Describe the product decisions, code changes and tests you personally performed separately. Disclose AI assistance as appropriate.

[DOCUMENTED] The earlier handbook distinguishes historical Windows trials, loopback worker tests and synthetic inference fixtures. [UNVERIFIED] Physical multi-host qualification, Linux execution, broad live provider coverage and a signed Windows publisher cannot be inferred from these examples. Phase 17 is outside the implementation studied here. No autonomous Apex or OS sandbox claim belongs on a resume.

## Round one   Defend the design

These are source-based reasoning exercises. For each answer point to the linked code, describe an alternative and explain what evidence would change your conclusion.

### 1. Why can a newly installed application fail before any page loads?

The CLI initializes storage too. Compare the selected profile with the accepted schema set. A rejected database version prevents server startup before any JavaScript executes. [pascal/store.py L39](../../pascal/store.py#L39)

**Follow-up** — How would a clean profile narrow the cause?

### 2. Where would you investigate a result visible in history but absent from a live job?

Collection removes a completed task from the live map. SQLite still has run evidence. Check the session, scope and whether another poll already collected the value. [pascal/jobs.py L29](../../pascal/jobs.py#L29)

**Follow-up** — What should remain visible after a restart?

### 3. Why might revisiting a tab skip your new renderer?

openPage reuses an article if available. A selection can call its selectTool method or invalidate it. Inspect the cache before blaming JavaScript loading. [pascal/ui/workspaces.js L139](../../pascal/ui/workspaces.js#L139)

**Follow-up** — How could duplicate handlers arise?

### 4. Which boundary remains suspect when browser mode succeeds?

The browser still uses the Python service. If state and rendering work there, inspect native initialization, installed WebView2 and packaged assets. Test native-only actions separately. [pascal/desktop.py L680](../../pascal/desktop.py#L680)

**Follow-up** — What does a successful GET fail to prove?

### 5. Why can the registered and visible tool counts differ?

Internal groups are filtered from catalog and installed extensions depend on scope. A valid ID may be registered but absent from a given view. Compare get with scoped enumeration. [pascal/engine.py L131](../../pascal/engine.py#L131)

**Follow-up** — Why is hiding an entry not access control?

### 6. How could a successful handler still yield a failed operation?

A dictionary may contain unsupported objects or nonfinite values. The engine checks outer type and JSON safety separately. Observe the handler return before looking at UI code. [pascal/lifecycle.py L421](../../pascal/lifecycle.py#L421)

**Follow-up** — What if a side effect already occurred?

### 7. Why can the UI display a failure after HTTP success?

The server converts exceptions to structured replies. A pending review has a machine-readable code while generic failures carry an error. The client must inspect ok after transport success. [pascal/desktop.py L603](../../pascal/desktop.py#L603)

**Follow-up** — How would a 403 differ?

### 8. How can a valid grant become unusable before execution?

The user can change policy, switch context or wait beyond expiry. Consumption and check_dispatch address different points in time. Reacquire permission for changed intent. [pascal/permissions.py L847](../../pascal/permissions.py#L847)

**Follow-up** — What is the residual race at the external service?

### 9. Why does a path prefix comparison fail as an isolation policy?

A string prefix can match a sibling path. A link or replaced directory can resolve to another target. The project registration and current file resolution must agree. [pascal/projects.py L201](../../pascal/projects.py#L201)

**Follow-up** — How would you test replaced roots?

### 10. How could a valid objective make no progress without a provider error?

The graph may be planned but not started, waiting on a prerequisite or blocked on review. Inspect objective ownership and task states before inspecting model logs. [pascal/orchestration.py L752](../../pascal/orchestration.py#L752)

**Follow-up** — Which work can run in parallel?

### 11. What would you verify before adding another compatible provider?

Discovery, chat and experimentation use separate request shapes. Check endpoint validation and selected model first, then exercise ordinary replies, malformed content and rate errors in fixtures. [pascal/assistant.py L78](../../pascal/assistant.py#L78)

**Follow-up** — Where is stream termination validated?

### 12. Why might a saved document disappear from semantic results?

A profile change invalidates comparison with vectors from another embedding space. Access or source version changes can remove candidates too. Compare keyword retrieval under the same scope. [pascal/retrieval.py L98](../../pascal/retrieval.py#L98)

**Follow-up** — Why does equal vector length prove little?

### 13. Why is a successful syntax check insufficient to establish build safety?

A syntax check parses one input. A build can load package hooks and launch tools with the user's permissions. Validate executable and environment and use a disposable workspace. [pascal/dev_process.py L499](../../pascal/dev_process.py#L499)

**Follow-up** — What does shell=False protect?

### 14. Why might an apparently empty report give no evidence of inactivity?

A saved report may be metadata-only, stale or collected with restricted visibility. Inspect scope, collection timestamp and truncation flags before drawing conclusions. [pascal/netobserve.py L90](../../pascal/netobserve.py#L90)

**Follow-up** — Which observations depend on OS support?

### 15. How would you distinguish a manual decision from a measured change?

A status edit is evidence of a reviewer decision. It does not rerun collection. Compare the evidence source and decision timeline before implying a remediation was measured. [pascal/security_reports.py L331](../../pascal/security_reports.py#L331)

**Follow-up** — Which state came from declared settings?

### 16. Why is an inverse operation itself a new change?

External state may change between the original action and its proposed inverse. Bind a new target and obtain a fresh review. Check actual provider outcome before deciding whether reversal is meaningful. [pascal/infrastructure.py L334](../../pascal/infrastructure.py#L334)

**Follow-up** — When is no inverse possible?

### 17. Why is ordering alone insufficient for correct output propagation?

The native worker chooses input by config.source. depends constrains readiness. A suffix step can legally run second yet use original text. Mixed case separates both explanations. [pascal/durable.py L25](../../pascal/durable.py#L25)

**Follow-up** — How would you preserve old workflows?

### 18. What does a signed manifest prove and what must the host decide?

Signature validation covers manifest bytes and a key. A publisher pin binds an expected identity. The runtime still enforces allowed operations, dependencies and scope. [pascal_sdk/__init__.py L284](../../pascal_sdk/__init__.py#L284)

**Follow-up** — Which checks must repeat on use?

### 19. Where can a second attempt duplicate an external action?

Work can complete on the peer before the reply arrives. Reconcile dispatch and receipts instead of relying on the last heartbeat. A second identifier can mean a separate action. [pascal/worker.py L363](../../pascal/worker.py#L363)

**Follow-up** — What does revocation fail to undo?

### 20. How could two memory readings mislead an incident investigation?

Two RSS readings can reflect caching or distinct workloads. Check sample times, process lifetime and operation scope. A delta motivates investigation rather than a leak finding. [pascal/operations.py L378](../../pascal/operations.py#L378)

**Follow-up** — What baseline would you collect?

### 21. Why must the version be read after acquiring the lock?

Two writers might see the same old schema and both attempt changes. Immediate write intent serializes decisions. Journal mode setup has its own busy handling before migration. [pascal/store.py L39](../../pascal/store.py#L39)

**Follow-up** — Which other version ledgers matter?

### 22. Why is hiding an Advanced control insufficient for access control?

CSS classes control visibility, but a CLI caller can reach the engine independently. Require capabilities at the server and test both paths with denied settings. [pascal/presentation.py L64](../../pascal/presentation.py#L64)

**Follow-up** — How would you prove parity?

### 23. Why could rebuilding the EXE leave setup unchanged?

The installer builder reads the pinned ZIP inside the milestone directory. A new dist collection alone leaves that input untouched. Trace paths before replacing a pin. [packaging/windows/build.py L26](../../packaging/windows/build.py#L26)

**Follow-up** — How do you test an extracted payload?

### 24. What does a successful Pages deployment actually qualify?

It establishes a publication event for the static site at a revision. Native startup, installer compatibility and availability of a separate GitHub Release need their own evidence. [website/pages.py L23](../../website/pages.py#L23)

**Follow-up** — Where do the download hashes originate?

## Round two   Diagnose under pressure

### 25. Why was a hash computed twice?

Check form submissions and job IDs. A poll for run_result collects an existing job. Two submit_run requests can create separate attempts unless the same durable key is enforced. [pascal/ui/workspaces.js L337](../../pascal/ui/workspaces.js#L337)

**Follow-up** — Which browser event triggers a keyboard submission?

### 26. Why is a valid digest different on another computer?

Compare exact text, whitespace, newline and selected algorithm. The handler encodes text, so visually similar Unicode strings can differ. Use a synthetic identical input first. [pascal/toolkit.py L185](../../pascal/toolkit.py#L185)

**Follow-up** — How do you avoid logging private text?

### 27. What changes when a field is optional?

The engine supplies the declared default. A handler default alone cannot fix a misspelled field binding. A new normalized value can also change approval fingerprints. [pascal/engine.py L262](../../pascal/engine.py#L262)

**Follow-up** — Which older request would you replay in a test?

### 28. How would you investigate a dead GUI with a working CLI?

Locate DOMContentLoaded, state request and the first rendering exception. A missing asset can stop boot before any tool is submitted. Check the native and browser paths separately. [pascal/ui/app.js L894](../../pascal/ui/app.js#L894)

**Follow-up** — Where does the first error become visible?

### 29. Why is one click enough to produce several API calls?

Submission and result polling use different operations. A status refresh or approval prompt adds requests. Compare operation names and identifiers rather than counting network rows. [pascal/ui/app.js L117](../../pascal/ui/app.js#L117)

**Follow-up** — How can a slow handler affect polls?

### 30. Why can cancellation finish as completed?

Cancellation is cooperative. A confirmed result may arrive during cancellation and the state machine permits completion. Classify evidence before describing external rollback. [pascal/lifecycle.py L68](../../pascal/lifecycle.py#L68)

**Follow-up** — Which outcome requires reconciliation?

### 31. Why preserve the primary exception when history fails?

The original failure identifies the operation problem. A subsequent logging failure must not replace it or invite a duplicate mutation. Investigate both storage and the original error. [pascal/engine.py L399](../../pascal/engine.py#L399)

**Follow-up** — What if no run outcome could be persisted?

### 32. Does a retry always reuse a prior run row?

A prior identifier links attempts. Eligibility depends on request identity, budget and previous outcome. Separate evidence is necessary to distinguish the attempts. [pascal/lifecycle.py L274](../../pascal/lifecycle.py#L274)

**Follow-up** — Why exclude writes from a generic retry loop?

### 33. How do you test single use beyond inspecting a receipt?

Use competing consumers of the same reviewed request. Count actual handler calls as well as receipts. A database constraint alone would not catch an effect performed too early. [tests/test_permissions.py L226](../../tests/test_permissions.py#L226)

**Follow-up** — Where must dispatch happen relative to commit?

### 34. Why should a missing ledger key block recovery shortcuts?

Existing records depend on original key material. A replacement cannot authenticate them. Preserve the affected profile and use an authenticated compatible backup. [pascal/permissions.py L572](../../pascal/permissions.py#L572)

**Follow-up** — How does this differ from an API credential?

### 35. Can a valid agent impersonate a direct user?

The engine considers the parent profile and available delegation. A task claiming a different source must still satisfy caller constraints. Assignment alone gives no direct user authority. [pascal/permissions.py L298](../../pascal/permissions.py#L298)

**Follow-up** — Where does task scope come from?

### 36. What happens when a saved plan refers to a disabled plugin?

Availability can change after save. Studio checks the contribution during execution and raises a task error if missing. Revalidate grants instead of substituting a different operation. [pascal/studio.py L449](../../pascal/studio.py#L449)

**Follow-up** — How do you avoid silently changing a version?

### 37. Does structured output guarantee safe execution?

A parsed response may supply proposed steps. The desktop records a ticket for subsequent handling. The engine still has to validate and authorize actual operations. [pascal/desktop.py L406](../../pascal/desktop.py#L406)

**Follow-up** — Why is the current project part of plan selection?

### 38. Why could text search work while model chat fails?

Keyword retrieval uses local indexed evidence. Generating a response adds a model dependency, endpoint and credentials. Reproduce the stages independently. [pascal/retrieval.py L98](../../pascal/retrieval.py#L98)

**Follow-up** — What if only vector construction fails?

### 39. How would you detect a stale citation?

Compare the returned source identity, revision and access grants. Retrieval verification occurs before returning certain completed jobs, so a previously accessible hit can fail later. [pascal/jobs.py L119](../../pascal/jobs.py#L119)

**Follow-up** — Can an earlier prompt be recalled from a provider?

### 40. Why does changing a CSS variable have no effect?

Runtime preferences can assign an inline value after base styles load. Inspect computed style, current class and the winning declaration. Scope the test change to one element. [pascal/ui/app.js L325](../../pascal/ui/app.js#L325)

**Follow-up** — What else changes with accent settings?

### 41. Why can a passed migration still hide data loss?

Checking user_version alone misses dropped or mis-scoped rows. Compare known data before and after upgrade, reopen and exercise concurrent initialization. [tests/test_execution_contract.py L26](../../tests/test_execution_contract.py#L26)

**Follow-up** — How would you test a rollback?

### 42. How does a full restore differ from a preferences restore?

A full restore writes a new directory with paused schedules. Preferences mode updates current settings after safety backup. Verify target and branch before confirming. [pascal/snapshots.py L183](../../pascal/snapshots.py#L183)

**Follow-up** — Which external references remain real?

### 43. Can a graph pass while the final text is wrong?

Yes. Each task can succeed with valid but unintended input. Assert intermediate values and use data whose transformed form differs from the original. [tests/test_studio.py L293](../../tests/test_studio.py#L293)

**Follow-up** — What mistake would all-uppercase input hide?

### 44. How can a native run exist without a local run reference?

The service can accept the request before the local receipt update commits. Reconcile using the original intent and validate the native identity. Do not invent another submission. [pascal/durable.py L311](../../pascal/durable.py#L311)

**Follow-up** — Which information should survive restart?

### 45. Can a loopback worker prove deployment readiness?

It can exercise authenticated messaging and concurrent processes. Routing, independent clocks, firewall policy and OS differences remain separate concerns. [pascal/transport.py L132](../../pascal/transport.py#L132)

**Follow-up** — Which two-machine test would you prioritize?

### 46. Why is host-key verification different from user authentication?

One check establishes the expected remote server. A selected SSH agent identity authenticates the user. Success of either alone cannot establish both parties. [pascal/infra_access.py L85](../../pascal/infra_access.py#L85)

**Follow-up** — What should happen if the host identity changes?

### 47. Why separate command success from operational health?

An individual command can succeed while unrelated storage or monitoring is degraded. Inspect health probes and measurement times alongside the execution record. [pascal/operations.py L158](../../pascal/operations.py#L158)

**Follow-up** — How should unavailable data appear?

### 48. What does the installer upgrade fixture omit?

A lower displayed version with current bytes can exercise replacement and shortcut handling. It does not recreate every legacy payload or database. Keep migration evidence separate. [website/VERIFICATION.md L22](../../website/VERIFICATION.md#L22)

**Follow-up** — How would you verify preserved user data?

### 49. Can an installer hash prove authorship?

A comparison establishes byte equality against its reference. If both the reference and download are replaced together the comparison is insufficient. Publisher assurance has a separate trust path. [packaging/windows/build.py L21](../../packaging/windows/build.py#L21)

**Follow-up** — Where would you verify a publisher signature?

### 50. How would you demonstrate independent ownership?

Choose one real operation, predict its state changes, trace the click and CLI path, add a failing contract test in a private copy and validate the frozen result. Show the diff and the unverified boundaries. [tests/test_execution_contract.py L71](../../tests/test_execution_contract.py#L71)

**Follow-up** — Which part of that evidence did you personally produce?


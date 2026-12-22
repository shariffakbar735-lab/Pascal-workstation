"use strict";
const workbenchName = "Development Workbench";
function clearWorkspaceCache() {
  const p = pages.get(workbenchName);
  const infra = pages.get("Infrastructure Workspace");
  pages.clear();
  if (infra) pages.set("Infrastructure Workspace", infra);
  if (p) pages.set(workbenchName, p);
}
window.addEventListener("beforeunload", (e) => {
  if (pages.get(workbenchName)?.dirty?.() || pages.get("Infrastructure Workspace")?.dirty?.()) {
    e.preventDefault();
    e.returnValue = "";
  }
});
async function devPage(page, initial) {
  const view = (s) => $(s, page),
    act = kbActions,
    project = state.project;
  const b = (id, title, value = "", primary = false) =>
    '<button type="button" data-dev="' +
    id +
    '" data-v="' +
    esc(value) +
    '" class="' +
    (primary ? "primary" : "") +
    '">' +
    esc(title) +
    "</button>";
  const note = (text) => '<p class="note-line">' + esc(text) + "</p>";
  const box = (title, body, ico = "code", right = "") => panel(title, ico, kbBlock(body), right);
  const grid = (body) => '<div class="workgrid">' + body + "</div>";
  const regions = {
    Editor: "home tree search open file save diff",
    Toolchains: "tools verify",
    Packages: "package",
    "Build & Test": "run profile",
    Debug: "debug",
    "Git & GitHub": "changes git sync github comment",
    API: "request openapi",
    Database: "query write credential",
    Diagnostics: "diagnostics",
    Assistant: "context",
    Machines: "",
    Reports: "history report",
  };
  const files = new Map(),
    versions = new Map();
  let info,
    active,
    mode = "",
    dir = ".",
    running = "",
    snapshot,
    git = {},
    sql,
    dbResult,
    inventory,
    disposed = false;
  const run = (op, args = {}, observe) =>
    api("run", { id: op.includes(".") ? op : "dev." + op, args }, observe);
  const config = (k) => info?.profiles[k] || {};
  const pref = (k, n) => config(k)[n]?.value || {};
  const dirty = () => [...files.values()].some((t) => t.dirty);
  page.dirty = () => dirty() || !!running;
  page.dispose = () => {
    disposed = true;
    for (const f of files.values()) f.editor.destroy();
    sql?.destroy();
  };
  page.classList.add("dev");
  const nav = project
    ? Object.keys(regions)
        .map((k) => b("show", k, k))
        .join("")
    : "";
  setPage(
    page,
    heading(
      workbenchName,
      project
        ? project.name + "   ·   " + project.root
        : "Select or create a project to edit files and run development tools.",
    ) +
      '<div class="dev-bar">' +
      goBtn("Projects", project ? "Projects" : "Open or create project", "primary") +
      (project ? b("settings", "Project settings") + b("keys", "Credentials") : "") +
      btn("Terminal", "terminal") +
      goBtn("Execution History") + goBtn("AI Engineering") + goBtn("Operations") +
      b("refresh", "Refresh") +
      "<span data-machine></span></div>" +
      '<div class="dev-bar dev-nav">' +
      nav +
      '</div><div data-notice role="status"></div><div data-explorer hidden></div><div data-body></div>' +
      "<div data-job hidden>" +
      box(
        "Execution",
        '<div class="dev-bar"><b data-progress></b>' +
          b("cancel", "Cancel execution") +
          "</div><div data-live></div>",
        "clock",
      ) +
      "</div><div data-result hidden></div>",
  );
  const notify = (e) => {
    view("[data-notice]").innerHTML = errorBox(e);
    status(e.message);
  };
  function result(title, body) {
    const out = view("[data-result]");
    out.innerHTML = box(title, body, "activity", b("dismiss", "Close result"));
    out.hidden = false;
    if (page.isConnected) out.scrollIntoView({ block: "nearest" });
  }
  function diagnostics(rows) {
    return (
      rows
        ?.map(
          (r) =>
            '<div class="dev-entry"><b>' +
            esc(r.severity + " · " + r.source) +
            "</b> " +
            (r.file
              ? b("jump", r.file + " · " + (r.line || 1), JSON.stringify([r.file, r.line || 1]))
              : "") +
            "<div>" +
            esc(r.message) +
            "</div>" +
            note([r.evidence, r.suggestion].filter(Boolean).join(" · ")) +
            "</div>",
        )
        .join("") || note("No diagnostics in this result.")
    );
  }
  function report(data) {
    const r = data.report || data;
    return (
      facts([
        ["Action", r.action || r.operation],
        ["Result", r.outcome ?? r.exit_code],
        ["Elapsed", r.elapsed == null ? "—" : r.elapsed + " s"],
        ["Revision", r.revision ?? "—"],
        ["Commit", r.commit || "—"],
        ["Run", r.run],
      ]) +
      (r.run ? intelligenceButton("Trace execution","trace",r.run) : "") +
      (r.truncated ? note("Output was capped. Counts and diagnostics may be partial.") : "") +
      (r.reconcile ? note(r.reconcile) : "") +
      (r.version ? resultView(r.version) : "") +
      (r.counts
        ? facts(Object.entries(r.counts)) +
          (r.comparison
            ? note("Change since " + r.comparison.previous + " · " + pretty(r.comparison.delta))
            : "") +
          gridTable(r.cases, ["name", "status"])
        : "") +
      (r.diagnostics?.length ? diagnostics(r.diagnostics) : "") +
      (r.artifacts?.length ? "<h3>Output files</h3>" + gridTable(r.artifacts, ["path", "bytes"]) : "") +
      ["stdout", "stderr", "output", "trace"]
        .map((k) => (data[k] ? "<h3>" + k + "</h3>" + resultView(data[k]) : ""))
        .join("") +
      "<details><summary>Report details</summary>" +
      resultView(r) +
      "</details>"
    );
  }
  function controls(data) {
    snapshot = data;
    view("[data-live]").innerHTML =
      data.state === "inactive"
        ? ""
        : act(
            (data.state === "paused"
              ? [
                  ["over", "Step over"],
                  ["into", "Step into"],
                  ["out", "Step out"],
                  ["continue", "Continue"],
                ]
              : [["pause", "Pause"]]
            )
              .map(([k, t]) => b("debug-control", t, k))
              .join(""),
          ) +
          "<b>" +
          esc(data.state + (data.line ? " · line " + data.line : "")) +
          "</b>" +
          resultView(data);
  }
  async function execute(op, args = {}) {
    if (running) throw Error("Finish the current workbench execution first.");
    if (
      ["run", "package", "debug"].includes(op) &&
      dirty() &&
      !(await ask(
        "Unsaved source",
        "This task reads files from disk. Run with the saved versions?",
        "Use saved files",
      ))
    )
      return;
    running = "pending";
    snapshot = null;
    const job = view("[data-job]");
    job.hidden = false;
    view("[data-result]").hidden = true;
    view("[data-live]").innerHTML = "";
    view("[data-progress]").textContent = "Submitting " + op + "…";
    job.scrollIntoView({ block: "nearest" });
    try {
      const response = await run(op, args, async (id, r) => {
        running = id;
        view("[data-progress]").textContent = r.tool_id + " · " + r.state + " · " + runProgress(r);
        if (op === "debug") {
          const next = await api("debug_control", { run_id: id, command: "watch" });
          if (pretty(snapshot) !== pretty(next)) controls(next);
        }
      });
      if (op === "verify") {
        versions.set(args.toolchain, response.report);
        if (mode === "Toolchains") view("[data-body]").innerHTML = toolchains();
      }
      if (op === "query" || op === "write") dbResult = response;
      if (op === "changes") git = response;
      result(
        toolBy(op.includes(".") ? op : "dev." + op).name,
        response?.report
          ? report(response)
          : op === "changes"
            ? resultView(response.status) + resultView(response.diff)
            : dbResult === response
              ? facts([
                  ["Profile", response.profile],
                  ["Connection", response.connection],
                  ["Elapsed", response.elapsed + " s"],
                  ["Changed", response.changed ?? "—"],
                ]) +
                resultView(response) +
                act(b("export-db", "Export displayed result…"))
              : resultView(response),
      );
      afterRun().catch(notify);
    } catch (err) {
      if (err.result?.report) result("Execution failed", report(err.result));
      else result("Execution stopped", errorBox(err));
    } finally {
      job.hidden = true;
      running = "";
    }
  }
  const fromTool = (key) =>
    Object.keys(regions).find((n) => regions[n].split(" ").includes(key?.replace(/^dev\./, ""))) ||
    "Editor";
  const form = (op, defaults = {}, submit = "", extra = "") => {
    const spec = toolBy(op.includes(".") ? op : "dev." + op);
    return (
      '<form data-tool="' +
      op +
      '">' +
      grid(spec.fields.map((field) => fieldHtml(field, defaults[field.key])).join("")) +
      act('<button class="primary">' + esc(submit || spec.name) + "</button>" + extra) +
      "</form>"
    );
  };
  async function profile(kind, name, value, remove = false) {
    if (!name) throw Error("Choose or enter a profile name.");
    if (remove && !(await ask("Remove profile", name + " will be removed from this project.", "Remove")))
      return;
    await run("profile", {
      kind,
      name,
      action: remove ? "Remove" : "Save",
      data: JSON.stringify(value),
      revision: String(config(kind)[name]?.revision || 0),
    });
    info = await run("home");
    status(kind + " profile " + (remove ? "removed" : "saved"));
  }
  function library(kind, name = "") {
    return (
      '<div class="dev-profiles" data-library="' +
      kind +
      '">' +
      grid(
        label(
          "Saved " + kind.toLowerCase() + " profiles",
          sel("existing", ["", ...Object.keys(config(kind))], name),
        ) + label("Profile name", inp("name", name)),
      ) +
      act(b("load", "Load", kind) + b("store", "Save profile", kind) + b("remove", "Remove", kind)) +
      "</div>"
    );
  }

  const editorPrefs = () => ({
    size: state.prefs.editorSize, tab: state.prefs.editorTab, wrap: state.prefs.editorWrap,
    ...pref("Editor", "selected")
  });
  function explorer() {
    return (
      '<div class="dev-split">' +
      box(
        "Project Explorer",
        '<div data-crumb class="dev-bar"></div><div class="dev-bar">' +
          b("create", "New file", "New file") +
          b("create", "New folder", "New folder") +
          b("list", "Refresh folder") +
          "</div>" +
          "<form data-search>" +
          label("Search project", inp("query", "", "search", true)) +
          '<div class="dev-bar">' +
          sel("mode", ["Name", "Content","References","Definitions"]) +
          "<button>Search</button></div><small>Symbol search uses text patterns in saved files.</small></form>" +
          '<div class="dev-tree" data-tree></div><div data-recent></div>',
        "folder",
      ) +
      panel(
        "Source Editor",
        "code",
        '<div class="pad"><div class="dev-bar" data-tabs></div><div data-editor-actions class="dev-bar">' +
          b("save", "Save", "", true) +
          b("diff", "Review edits") +
          b("find", "Find / Replace") +
          b("goto", "Go to line") +
          b("fold", "Fold") +
          b("unfold", "Unfold") +
          b("complete", "Complete") +
          b("close", "Close file") +
          '</div><div data-editors></div><div data-line class="dev-line"></div><div data-welcome></div>' +
          "<details><summary>Editor settings and shortcuts</summary><form data-prefs>" +
          grid(
            label(
              "Font size",
              sel("size", ["12", "13", "14", "16", "18", "20"], editorPrefs().size || "14"),
            ) +
              label("Indent width", sel("tab", ["2", "4", "8"], editorPrefs().tab || "4")) +
              label("Word wrap", sel("wrap", ["Off", "On"], editorPrefs().wrap)),
          ) +
          "<button>Save editor settings</button></form>" +
          note(
            "Ctrl+S saves · Ctrl+F finds and replaces · Ctrl+Space completes · Ctrl+Alt+G goes to a line · Ctrl+Z undoes · Ctrl+backtick opens the terminal.",
          ) +
          "</details></div>",
        b("changes", "Git status"),
      ) +
      "</div>"
    );
  }
  function tabsView() {
    view("[data-tabs]").innerHTML = [...files.values()]
      .map((t) => b("tab", (t.dirty ? "* " : "") + t.path, t.path, t === active))
      .join("");
    view("[data-editor-actions]").hidden = !active;
    view("[data-welcome]").innerHTML = active
      ? ""
      : '<div class="dev-welcome">' +
        icon("code", 32) +
        "<h3>Open a project file</h3>" +
        note(
          "Choose a file at left, search the project or create a new file. Changes stay in the editor until you save and approve them.",
        ) +
        act(b("create", "New file", "New file", true) + b("show", "Check toolchains", "Toolchains")) +
        "</div>";
    for (const t of files.values()) t.panel.hidden = t !== active;
    if (active) {
      view('[data-dev="save"]').disabled = active.readonly || !active.dirty;
      active.editor.view.requestMeasure();
    }
    lineStatus();
  }
  function lineStatus() {
    const t = active;
    view("[data-line]").textContent = !t
      ? ""
      : [
          t.language,
          t.encoding,
          t.newline,
          "Line " + t.editor.selection().start,
          t.readonly ? "Read only" : t.dirty ? "Modified" : "Saved",
        ].join("   ·   ");
  }
  const edited = (t) => ({ path: t.path, text: t.editor.text(), sha256: t.sha256 });
  async function save(t) {
    if (!t || !t.dirty || t.readonly || t.saving) return;
    t.saving = true;
    try {
      const input = edited(t),
        r = await run("save", input);
      t.text = input.text;
      t.sha256 = r.sha256;
      t.dirty = t.text !== t.editor.text();
      t.diagnostics = r.diagnostics;
      if (!t.dirty) t.editor.diagnostics(r.diagnostics);
      tabsView();
      status("Saved " + t.path);
    } finally {
      t.saving = false;
    }
  }
  async function open(path, line) {
    if (mode !== "Editor") await show("Editor");
    if (!files.has(path)) {
      const t = await run("open", { path });
      if (disposed) return;
      path = t.path;
      if (!files.has(path)) {
        t.panel = document.createElement("div");
        t.panel.className = "dev-source";
        view("[data-editors]").append(t.panel);
        t.readonly = t.readonly || !state.project.profile.modifications;
        t.editor = PascalEditor.create(
          t.panel,
          t.text,
          t.language,
          editorPrefs(),
          (changed) => {
            if (changed) {
              t.dirty = t.editor.text() !== t.text;
              tabsView();
            } else lineStatus();
          },
          () => save(t).catch(notify),
          t.readonly,
        );
        t.editor.diagnostics(t.diagnostics);
        files.set(path, t);
      }
    }
    active = files.get(path);
    tabsView();
    if (line) active.editor.jump(line);
    else active.editor.focus();
  }
  const join = (name) => (dir === "." ? "" : dir + "/") + name;
  function fileRow(path, title, attr, folder = false) {
    const mark = (git.status || "")
      .split("\n")
      .find((s) => s.slice(3) === path)
      ?.slice(0, 2);
    return (
      '<div class="dev-file">' +
      b(folder ? "folder" : "open", (mark ? mark + " " : "") + title, path) +
      b("manage", "…", path) +
      "<small>" +
      esc(attr) +
      "</small></div>"
    );
  }
  async function list(path = dir) {
    const tree = await run("tree", { path });
    dir = tree.path;
    const parts = dir === "." ? [] : dir.split("/");
    view("[data-crumb]").innerHTML =
      b("folder", state.project.name, ".") +
      parts.map((x, i) => " › " + b("folder", x, parts.slice(0, i + 1).join("/"))).join("");
    view("[data-tree]").innerHTML =
      tree.entries
        .map((t) =>
          fileRow(join(t.name), t.name, t.directory ? "Folder" : t.config || t.language, t.directory),
        )
        .join("") +
      note(
        tree.entries.length +
          " entries" +
          (tree.limited ? " · limited" : "") +
          " · protected items omitted",
      );
  }
  async function recent() {
    const items = (await run("history")).rows.filter((r) => r.operation === "open");
    const paths = [...new Set(items.map((i) => i.target))].slice(0, 6);
    view("[data-recent]").innerHTML = paths.length
      ? "<details><summary>Recent files</summary>" +
        paths.map((path) => b("open", path, path)).join("") +
        "</details>"
      : "";
  }
  async function fileOperation(action, path) {
    if (files.has(path)) throw Error("Close this editor tab before renaming or deleting the file.");
    let destination = "";
    if (action === "Delete") {
      if (
        !(await ask(
          "Delete " + path + "?",
          "Permanent removal of this file or empty folder. This cannot be undone.",
          "Delete",
        ))
      )
        return;
    } else {
      const name = await askText(
        action,
        "Name in the current directory",
        action === "Rename" ? path.split("/").pop() : "",
      );
      if (!name) return;
      if (/[\\/]/.test(name)) throw Error("Enter a single name.");
      if (action === "Rename") destination = join(name);
      else path = join(name);
    }
    await run("file", { action, path, destination });
    await list();
    if (action === "New file") await open(path);
  }

  const trust = () =>
    note(
      "Local execution uses your OS account. Run trusted projects only. Enable network access and individual modifications in Project settings. Review the exact command before starting.",
    ) +
    act(goBtn("Execution History", "Execution limits and history") + b("show", "Reports", "Reports"));
  function toolchains() {
    return box(
      "Language and Toolchain Manager",
      act(goBtn("Environment Variables", "Workstation dependencies")) +
        note(
          "Detected paths are candidates. Save a preferred path before verification. An SDK may be missing even if its host is installed.",
        ) +
        "<form data-tools>" +
        inventory.rows
          .map(
            (r) =>
              '<div class="dev-tool"><b>' +
              esc(r.tool) +
              "</b>" +
              (r.choices.length
                ? sel(r.tool, ["", ...r.choices], r.configured || "")
                : note(r.guidance)) +
              "<span>" +
              esc(versions.get(r.tool)?.version || r.status) +
              "</span>" +
              (project && r.selected ? b("verify", "Verify", r.tool) : "") +
              (r.selected ? "<small>" + esc("Selected · " + r.selected) + "</small>" : "") +
              "</div>",
          )
          .join("") +
        (project ? act('<button class="primary">Save project paths</button>') : "") +
        "</form>" +
        "<details><summary>PATH and runtime environment</summary>" +
        resultView({
          path: inventory.path,
          variables: inventory.values,
          environment: inventory.environment,
        }) +
        "</details>",
    );
  }
  function build(name) {
    return box(
      "Build and Compilation Manager",
      library("Task", name) +
        form(
          "run",
          name
            ? pref("Task", name)
            : {
                source: active?.path || "",
                recipe: active?.language === "JavaScript" ? "Node check" : "Python syntax",
              },
          "Run task",
        ) +
        note(
          'Choose Custom to run the selected tool directly. Other recipes select their own toolchain. Supply individual test names in a JSON array, for example ["test_main.Example.test_total"] for unittest. Leave the array empty for a full suite.',
        ) +
        trust(),
    );
  }
  function apiPanel(name) {
    return (
      box(
        "API Testing Workbench",
        library("API", name) +
          note(
            "Use {{name}} for non-secret environment values, one Header: value or key=value per line and @project:name for HTTPS bearer authentication. Keep private data out of templates.",
          ) +
          form(
            "request",
            pref("API", name),
            "Send request",
            b("format", "Format JSON") +
              b("export-api", "Export collection…") +
              b("import-api", "Import template…") +
              b("keys", "Project tokens"),
          ),
        "network",
      ) + box("OpenAPI 3", form("openapi", { path: active?.path || "" }, "Inspect JSON or YAML"))
    );
  }
  function database(name) {
    const p = pref("Database", name),
      field = (key, title, defaultValue = "") => label(title, inp(key, p[key] || defaultValue));
    return (
      box(
        "Connection profiles",
        library("Database", name) +
          "<form data-db>" +
          grid(
            label("Driver", sel("driver", ["SQLite", "PostgreSQL", "MySQL"], p.driver)) +
              label("Access", sel("access", ["Read only", "Read and write"], p.access)) +
              field("path", "Project database path", "data.sqlite") +
              field("host", "Server") +
              field("port", "Port") +
              field("database", "Database") +
              field("user", "User"),
          ) +
          "</form>" +
          note(
            "SQLite uses the project path. Server connections use verified TLS and the project credential vault. Forget stored credentials before removing or changing a connection.",
          ) +
          (p.driver && p.driver !== "SQLite"
            ? form("credential", { profile: name }, "Update password")
            : ""),
        "database",
      ) +
      box(
        "Database Explorer",
        "<form data-sql>" +
          grid(
            label("Saved connection", sel("profile", Object.keys(config("Database")), name)) +
              label("View", sel("view", ["Tables", "Columns", "Indexes", "Rows", "SQL"])) +
              label("Table", inp("table")),
          ) +
          "</form>" +
          '<div data-sql-editor class="dev-source"></div>' +
          act(
            b("query", "Run selected view", "", true) +
              b("write", "Review and commit SQL…") +
              b("show", "Query history", "Reports"),
          ) +
          note(
            "Choose SQL to run a read query. Commit executes one statement on a write-enabled connection. A completed transaction can outlive cancellation.",
          ),
        "database",
      )
    );
  }
  async function assistant() {
    const people = (await agentRPC("list")).agents.filter(
      (a) => a.config.enabled && a.available.includes("dev.context"),
    );
    const reports = (await run("history")).rows.filter((x) => x.operation !== "open");
    const selection = active?.editor.selection();
    const selected = selection
      ? active.path + " · saved lines " + selection.start + "–" + selection.end
      : "Open source and select lines first.";
    const purposes = [
      "Explain selected code",
      "Explain architecture",
      "Suggest code",
      "Review for bugs",
      "Explain build or test failure",
      "Suggest refactoring",
      "Generate documentation",
      "Generate tests",
      "Explain dependencies",
      "Plan changes",
      "Analyze Git diff",
      "Review security evidence",
      "Assist with debugging",
    ];
    return box(
      "AI Engineering Assistant",
      note(
        "Generated proposals stay separate from verified results. Review the chosen evidence and provider in Agent Monitor. Grant dev.context to a project agent, and agent.model for AI analysis.",
      ) +
        (people.length
          ? "<form data-assist>" +
            grid(
              label("Agent", agentPicker(people)) +
                label("Goal", sel("goal", purposes)) +
                label("Context", sel("kind", ["Selected lines", "Git diff", "Report"]), selected) +
                label(
                  "Development report",
                  kbSelect(
                    "run",
                    reports.map((r) => ({
                      id: r.run,
                      name: kbDate(r.time) + " · " + (r.action || r.operation),
                    })),
                  ),
                ) +
                label("Optional knowledge query", inp("knowledge_query"), "Requires knowledge.search.") +
                label("Instructions or symbol", area("instructions", "", 2)),
            ) +
            act('<button class="primary">Plan supervised review</button>') +
            "</form>"
          : note("No enabled agent has this project grant.")) +
        act(
          goBtn("Agent Manager") +
            goBtn("Agent Monitor") +
            goBtn("Knowledge Search") +
            goBtn("Security Laboratory"),
        ),
      "ai",
    );
  }
  async function show(next, name = "") {
    const body = view("[data-body]"),
      editor = view("[data-explorer]");
    mode = project ? next : "Toolchains";
    view("[data-notice]").innerHTML = "";
    view("[data-result]").hidden = true;
    $$(".dev-nav button", page).forEach((el) => el.classList.toggle("primary", el.dataset.v === mode));
    editor.hidden = mode !== "Editor";
    body.hidden = !editor.hidden;
    const sqlText = sql?.text() ?? page.sqlText;
    page.sqlText = sqlText;
    sql?.destroy();
    sql = null;
    body.innerHTML = kbBlock("Reading " + esc(mode) + "…");
    if (mode === "Editor") {
      if (!editor.innerHTML) editor.innerHTML = explorer();
      tabsView();
      await list();
      await recent();
      return;
    }
    const path = active?.path || "",
      repo = info?.repository || ".",
      account = state.project?.profile.github_account || "";
    if (mode === "Toolchains" || mode === "Debug") inventory = await run("tools");
    if (mode !== next && project) return;
    switch (mode) {
      case "Toolchains":
        body.innerHTML = toolchains();
        break;
      case "Packages":
        body.innerHTML =
          box(
            "Package and Environment Manager",
            form("package", {}, "Review operation") +
              note(
                "Create .venv, then set Environment directory to .venv in Project settings. pip uses that environment. Check packages and conflicts after changes.",
              ) +
              act(
                b("settings", "Choose environment…") +
                  b("dependencies", "Inspect manifests") +
                  b("show", "Toolchains", "Toolchains"),
              ) +
              trust(),
          ) +
          box(
            "Selected environment",
            Object.keys(info.environment).length
              ? resultView(info.environment)
              : note("No environment directory selected."),
          );
        break;
      case "Build & Test":
        body.innerHTML = build(name);
        break;
      case "Debug": {
        const has = (k) => inventory.rows.some((r) => r.tool === k && r.selected),
          options = [...(has("python") ? ["Python"] : []), ...(has("node") ? ["Node.js"] : [])];
        body.innerHTML = box(
          "Interactive debugger",
          note(
            "Break at entry and on selected lines. Separate lines and simple watch names with commas. TypeScript needs a Node runtime that can load the file directly.",
          ) +
            (options.length
              ? form(
                  "debug",
                  { path, breakpoints: String(active?.editor.selection().start || 1) },
                  "Start debugging",
                )
              : "") +
            note(
              (!has("node") ? "Node.js missing. " : "") +
                (!has("python") ? "Python missing. " : "") +
                "C/C++ and Rust require a native debugger adapter, unavailable in this build.",
            ) +
            trust(),
        );
        if (options.length)
          view('[name="adapter"]').innerHTML = opts(
            options,
            path.endsWith(".py") ? "Python" : "Node.js",
          );
        break;
      }
      case "Git & GitHub":
        body.innerHTML =
          box(
            "Git · " + repo,
            act(
              b("changes", "Status and changes", "", true) +
                goBtn("Git", "Git Manager") +
                b("settings", "Repository settings"),
            ) +
              form("git.inspect", { repo }, "Inspect") +
              form("git.change", { repo, value: path }, "Review change") +
              form("git", {}, "Review branch or stash operation") +
              note(
                "For conflicts, inspect unmerged paths, resolve markers in the editor, save and review the staged diff before committing.",
              ),
          ) +
          box(
            "GitHub · " + (info.association || "Set owner/repository in Project settings"),
            note(
              "Use a github.com project token for Git transfers and an api.github.com token for API requests.",
            ) +
              form("sync", { account }, "Review transfer") +
              form("github", { account }, "Read activity") +
              form("comment", { account }, "Review publication…"),
          );
        break;
      case "API":
        body.innerHTML = apiPanel(name);
        break;
      case "Database":
        body.innerHTML = database(name);
        sql = PascalEditor.create(
          view("[data-sql-editor]"),
          sqlText || "SELECT 1;",
          "SQL",
          editorPrefs(),
        );
        break;
      case "Diagnostics": {
        const d = await run("diagnostics");
        const rows = [
          ...(active?.diagnostics || []).map((x) => ({ ...x, file: active.path })),
          ...d.diagnostics,
        ];
        if (git.status)
          rows.push({
            severity: "Info",
            source: "Git snapshot",
            message: git.status,
            suggestion: "Refresh after changing files.",
          });
        body.innerHTML =
          box(
            "Development Diagnostics",
            act(
              b("changes", "Check Git status") +
                goBtn("Security Laboratory") +
                b("dependencies", "Dependencies"),
            ) +
              note(d.coverage) +
              diagnostics(rows),
          ) +
          box(
            "Project configuration",
            gridTable(d.configurations, ["name", "language", "config", "size"]),
          );
        break;
      }
      case "Assistant":
        body.innerHTML = await assistant();
        break;
      case "Machines": {
        const list = await machinesRPC("list");
        body.innerHTML = box(
          "Execution machine",
          facts([
            ["Selected", info.machine],
            ["Platform", info.platform],
            ["Project", info.root],
            ["Network", state.project.profile.network],
            ["Changes", state.project.profile.modifications],
          ]) +
            note(
              "Development tasks run locally. Enrolled machines can run only the operations in Machine Manager. No project files or credentials are transferred.",
            ) +
            act(
              goBtn("Machine Manager") +
                goBtn("Remote Worker Monitor") +
                b("show", "Local toolchains", "Toolchains"),
            ) +
            gridTable(
              list.map((m) => ({
                worker: m.label,
                status: m.status,
                os: m.caps.os,
                allowed: m.usable,
                tools: m.caps.tools,
                cpu: m.caps.cpu,
                memory: m.caps.memory,
                project: m.mapping || "Unverified",
              })),
              ["worker", "status", "os", "allowed", "tools", "cpu", "memory", "project"],
            ),
          "monitor",
        );
        break;
      }
      case "Reports": {
        const rows = (await run("history")).rows;
        body.innerHTML = box(
          "Development history",
          note("Recent activity on this machine. Request bodies, SQL and raw logs are omitted.") +
            (rows
              .map(
                (r) =>
                  '<div class="dev-entry">' +
                  b(
                    r.operation === "open" ? "open" : "report",
                    r.action || r.operation,
                    r.operation === "open" ? r.target : r.run,
                  ) +
                  " " +
                  esc([kbDate(r.time), r.target, r.outcome, r.commit].filter(Boolean).join(" · ")) +
                  "</div>",
              )
              .join("") || note("No saved activity.")),
          "clock",
        );
        break;
      }
    }
  }

  async function plan(v) {
    const args = { kind: v.kind };
    if (v.kind === "Selected lines") {
      if (!active || active.dirty) throw Error("Open and save a file first.");
      const s = active.editor.selection();
      Object.assign(args, {
        path: active.path,
        start: String(s.start),
        end: String(s.end),
        sha256: active.sha256,
      });
    } else if (v.kind === "Report") args.run = v.run;
    else {
      git = await run("changes");
      args.sha256 = git.sha256;
    }
    const evidence = await run("context", args);
    if (!(await ask("Review selected evidence", pretty(evidence), "Plan only"))) return;
    selectedObjective = await graphRPC("plan", {
      title: v.goal,
      mode: "Supervised",
      tasks: [
        {
          agent_id: v.agent_id,
          tool: "dev.context",
          args,
          description: v.goal + " " + v.instructions,
          knowledge_query: v.knowledge_query,
          expected: "Clearly labeled suggestions and references to the selected evidence",
        },
      ],
    });
    openPage("Agent Monitor");
  }
  async function click(key, value, el) {
    switch (key) {
      case "show":
        return show(value);
      case "refresh":
        return refreshPage();
      case "settings":
        return projectSettings(state.project);
      case "keys":
        return projectKeys();

      case "list":
        return list();
      case "folder":
        return list(value);
      case "open":
      case "tab":
        return open(value);
      case "jump":
        return open(...JSON.parse(value));
      case "create":
        return fileOperation(value);
      case "manage": {
        const m = modal(
          value,
          act(b("rename", "Rename") + b("delete", "Delete…") + b("preview", "Preview")),
        );
        $$("[data-dev]", m).forEach(
          (x) =>
            (x.onclick = async () => {
              closeDialog();
              try {
                if (x.dataset.dev === "preview")
                  modal(value, resultView((await run("open", { path: value })).text));
                else await fileOperation(x.dataset.dev === "rename" ? "Rename" : "Delete", value);
              } catch (err) {
                notify(err);
              }
            }),
        );
        return;
      }
      case "save":
        return save(active);
      case "diff":
        return result("Unsaved changes", resultView((await run("diff", edited(active))).diff));
      case "find":
      case "goto":
      case "fold":
      case "unfold":
      case "complete":
        active.editor.focus();
        return active.editor[key]();
      case "close": {
        const t = active;
        if (t.saving || (t.dirty && !(await ask("Discard unsaved edits?", t.path, "Discard")))) return;
        t.editor.destroy();
        t.panel.remove();
        files.delete(t.path);
        active = [...files.values()].pop();
        return tabsView();
      }
      case "changes":
        await execute("changes");
        if (mode === "Editor") await list();
        return;
      case "dependencies":
        return execute("project.dependencies");
      case "verify":
        return execute("verify", { toolchain: value });
      case "cancel":
        if (running && running !== "pending") await api("run_cancel", { run_id: running });
        return;
      case "debug-control":
        return controls(await api("debug_control", { run_id: running, command: value }));
      case "dismiss":
        view("[data-result]").hidden = true;
        return;
      case "report":
        return result("Saved report", report(await run("report", { run: value })));
      case "load":
      case "store":
      case "remove": {
        const lib = el.closest("[data-library]"),
          named = $('[name="name"]', lib).value.trim(),
          existing = $("select", lib).value;
        if (key === "load") return show(mode, existing);
        const fields = dataOf(
          view(
            value === "API"
              ? '[data-tool="request"]'
              : value === "Task"
                ? '[data-tool="run"]'
                : "[data-db]",
          ),
        );
        await profile(value, key === "remove" ? existing : named, fields, key === "remove");
        return show(mode, key === "remove" ? "" : named);
      }
      case "format": {
        const c = view('[name="body"]');
        c.value = pretty(jsonValue(c.value));
        return;
      }
      case "export-api": {
        const templates = Object.entries(config("API")).map(([name, t]) => ({
          name,
          data: { ...t.value, token: "" },
        }));
        return exportFile("requests.json", templates);
      }
      case "import-api": {
        const m = modal(
          "Import API templates",
          '<p>Select a JSON collection. Each template requires its own approval.</p><input type="file" accept=".json">',
        );
        $("input", m).onchange = async (e) => {
          const file = e.target.files[0];
          closeDialog();
          if (!file) return;
          try {
            if (file.size > 524288) throw Error("Collection exceeds 512 KiB.");
            const templates = jsonValue(await file.text());
            if (!Array.isArray(templates) || templates.length > 128)
              throw Error("Choose a collection of up to 128 requests.");
            for (const item of templates) await profile("API", item.name, { ...item.data, token: "" });
            await show(mode);
          } catch (err) {
            notify(err);
          }
        };
        return;
      }
      case "write":
      case "query": {
        const args = dataOf(view("[data-sql]"));
        if (key === "write") return execute("write", { profile: args.profile, sql: sql.text() });
        return execute("query", { ...args, sql: args.view === "SQL" ? sql.text() : "" });
      }
      case "export-db":
        if (
          await ask(
            "Export displayed result",
            "Review all columns and rows for private data before exporting.",
            "Export",
          )
        )
          await exportFile("result.json", dbResult);
        return;
    }
  }
  page.addEventListener("click", async (e) => {
    const el = e.target.closest("[data-dev],[data-browse]");
    if (!el) return;
    view("[data-notice]").innerHTML = "";
    try {
      if (el.dataset.browse) {
        const path = await api("browse", { mode: el.dataset.mode });
        if (path) el.form.elements[el.dataset.browse].value = path;
      } else await click(el.dataset.dev, el.dataset.v, el);
    } catch (err) {
      notify(err);
    }
  });
  page.addEventListener("submit", async (e) => {
    e.preventDefault();
    const f = e.target,
      v = dataOf(f);
    view("[data-notice]").innerHTML = "";
    try {
      if (f.hasAttribute("data-search")) {
        const r = await run("search", v);
        view("[data-tree]").innerHTML =
          note(
            r.matches.length + " matches · " + r.visited + " visited" + (r.limited ? " · limited" : ""),
          ) +
          r.matches
            .map(
              (t) =>
                '<div class="dev-entry">' +
                b("jump", t.path + " · " + t.line, JSON.stringify([t.path, t.line])) +
                note(t.preview || "") +
                "</div>",
            )
            .join("");
      } else if (f.hasAttribute("data-tools")) {
        await profile(
          "Toolchain",
          "selected",
          Object.fromEntries(Object.entries(v).filter((x) => x[1])),
        );
        versions.clear();
        await show("Toolchains");
      } else if (f.hasAttribute("data-prefs")) {
        await profile("Editor", "selected", v);
        for (const t of files.values()) t.editor.options(v);
      } else if (f.hasAttribute("data-assist")) await plan(v);
      else if (f.dataset.tool) {
        if (f.elements.password) f.elements.password.value = "";
        await execute(f.dataset.tool, v);
      }
    } catch (err) {
      notify(err);
    }
  });
  async function refreshPage() {
    if (project) {
      info = await run("home");
      view("[data-machine]").textContent = info.machine + " · Local";
    }
    if (!disposed) await show(mode || fromTool(initial));
  }
  page.reloadWorkbench = () => refreshPage().catch(notify);
  page.selectTool = (id) => show(fromTool(id)).catch(notify);
  await page.reloadWorkbench();
}

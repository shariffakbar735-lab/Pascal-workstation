"use strict";
function intelligenceButton(title, key, value = "", primary = false) {
  return (
    '<button type="button" data-unit="' +
    esc(key) +
    '" data-value="' +
    esc(value) +
    '" class="' +
    (primary ? "primary" : "") +
    '">' +
    esc(title) +
    "</button>"
  );
}
document.addEventListener("click", (e) => {
  const link = e.target.closest("[data-unit=trace]");
  if (link) openPage("Operations", "trace:" + link.dataset.value);
});
const intelRun = (id, args = {}) => api("run", { id, args });
const intelPanel = (title, content, right = "") =>
  panel(title, "folder", '<div class="pad">' + content + "</div>", right);
const intelBar = (html) => '<div class="dev-bar">' + html + "</div>";
const intelDetails = (label, value) =>
  "<details><summary>" + esc(label) + "</summary>" + resultView(pretty(value)) + "</details>";
function intelFrame(p, name, tabs, initial, refresh, command) {
  p.classList.add("dev", "intelligence");
  let active = tabs.includes(initial) ? initial : tabs[0],
    busy = false;
  const find = (s) => $(s, p),
    button = intelligenceButton;
  setPage(
    p,
    heading(name, scopeLabel()) +
      '<div class="dev-bar dev-nav" data-sections></div><div data-feedback role="status"></div><div data-display></div>',
  );
  const content = find("[data-display]"),
    feedback = find("[data-feedback]");
  async function safe(work) {
    if (busy) return;
    busy = true;
    feedback.innerHTML = "";
    content.setAttribute("aria-busy", "true");
    const locked = $$("[data-unit]:not(:disabled)", p);
    locked.forEach((el) => (el.disabled = true));
    try {
      await work();
    } catch (e) {
      feedback.innerHTML = errorBox(e);
      feedback.scrollIntoView({ block: "nearest" });
    } finally {
      busy = false;
      locked.forEach((el) => (el.disabled = false));
      content.removeAttribute("aria-busy");
    }
  }
  async function show(tab = active) {
    active = tabs.includes(tab) ? tab : tabs[0];
    find("[data-sections]").innerHTML =
      tabs.map((t) => button(t, "page", t, t === active)).join("") + button("Refresh", "refresh");
    content.innerHTML = '<p role="status">Reading ' + esc(active) + "…</p>";
    const controls = $$("[data-sections] button", p);
    controls.forEach((el) => (el.disabled = true));
    try {
      await refresh(active, frame);
    } finally {
      controls.forEach((el) => (el.disabled = false));
    }
  }
  const frame = {
    content,
    find,
    feedback,
    show,
    safe,
    get active() {
      return active;
    },
  };
  p.addEventListener("click", (e) => {
    const b = e.target.closest("[data-unit]");
    if (!b || b.dataset.unit === "trace") return;
    e.preventDefault();
    const { unit, value } = b.dataset;
    safe(() =>
      unit === "page" ? show(value) : unit === "refresh" ? show() : command(unit, value, frame),
    );
  });
  p.addEventListener("submit", (e) => e.preventDefault());
  p.selectTool = (t) => safe(() => show(t));
  Promise.resolve().then(() => safe(() => show()));
  return frame;
}
function operationsPage(p, initial = "") {
  const b = intelligenceButton,
    tabs = [
      "Overview",
      "Platform Health",
      "Live Activity",
      "Logs",
      "Execution Traces",
      "Diagnostics",
      "Incidents",
      "Dependencies",
      "Performance",
      "Recovery",
      "Backup and Restore",
      "Environment Checks",
    ];
  let trace = initial.startsWith("trace:") ? initial.slice(6) : "",
    data,
    filtered = [],
    preview = null,
    interval = null,
    roundTrip;
  const frame = intelFrame(
    p,
    "Operations",
    tabs,
    trace ? "Execution Traces" : initial,
    renderOps,
    command,
  );
  p.selectTool = (t) => {
    trace = t.startsWith("trace:") ? t.slice(6) : "";
    frame.safe(() => frame.show(trace ? "Execution Traces" : t));
  };
  function stop() {
    clearInterval(interval);
    interval = null;
  }
  p.leave = p.dispose = stop;
  p.resumeStudio = () => {
    if (frame.active === "Live Activity" && !interval) poll();
  };
  function poll() {
    stop();
    async function update() {
      if (!p.isConnected || frame.active !== "Live Activity") return stop();
      const list = frame.find("[data-live]");
      if (!list || list.busy) return;
      list.busy = true;
      try {
        const rows = await api("runs");
        list.innerHTML = gridTable(
          rows.slice(0, 50).map((r) => ({ ...r, created: stampOf(r.created) })),
          ["created", "tool_id", "state", "progress", "total", "duration_ms", "run_id"],
        );
      } catch (e) {
        list.innerHTML = errorBox(e);
      } finally {
        list.busy = false;
      }
    }
    interval = setInterval(update, 2500);
    update();
  }
  const summary = () =>
    facts([
      ["Scope", scopeLabel()],
      ["Last read", stampOf(data.stamp)],
      ["Round trip", roundTrip + " ms"],
      ["Recovery", data.config.mode],
      ["Open incidents", data.incidents.filter((i) => i.status !== "Resolved").length],
      ["Local queue", data.samples[0]?.queue],
      ["Completions in 60 s", data.performance.completedLastMinute],
    ]);
  function healthTable(rows) {
    return gridTable(rows, ["component", "state", "current", "action"]);
  }
  async function renderOps(tab, { content, find }) {
    stop();
    preview = null;
    if (tab === "Live Activity") {
      content.innerHTML = intelPanel(
        "Live Activity",
        "<p>Most recent executions in this scope, refreshed every 2.5 seconds.</p><div data-live></div>",
        goBtn("Execution History", "Execution controls"),
      );
      poll();
      return;
    }
    let start = performance.now();
    data = await intelRun("ops.inspect");
    roundTrip = Math.round(performance.now() - start);
    const { health, environment, performance: perf, diagnostics, incidents, config, backups } = data;
    let html = "";
    if (tab === "Overview") {
      const checks = health.filter((r) => r.state !== "Not configured");
      html =
        intelPanel(
          "Workstation status",
          summary() +
            intelBar(
              b("Review incidents", "page", "Incidents") +
                b("Generate technical report", "report") +
                goBtn("AI Engineering") +
                goBtn("Development Workbench"),
            ) +
            "<div data-report></div>",
        ) +
        intelPanel(
          "Recent evidence",
          gridTable(
            checks.map((h) => ({ component: h.component, state: h.state, depends: h.depends })),
            ["component", "state", "depends"],
          ),
          b("All measurements", "page", "Platform Health"),
        ) +
        intelPanel(
          "Operational Intelligence Agent",
          "<p>Create a tools-only identity with no grants. Grant ops.report explicitly in Agent Manager, then test it or plan a supervised task.</p>" +
            intelBar(b("Create agent", "agent") + goBtn("Agent Manager") + goBtn("Agent Monitor")),
        );
    }
    if (tab === "Platform Health")
      html = intelPanel(
        tab,
        "<p>Local checks reflect this read. Endpoint states use observed requests from the last five minutes. An unknown state needs a separate check.</p>" +
          healthTable(health),
        goBtn("Machine Manager"),
      );
    if (tab === "Dependencies")
      html = intelPanel(
        "Service dependencies",
        gridTable(health, ["component", "depends", "mandatory", "state", "lastSuccess", "action"]) +
          gridTable(environment, ["component", "expected", "mandatory", "state"]),
      );
    if (tab === "Performance")
      html =
        intelPanel(
          "Execution window",
          summary() +
            facts(
              Object.entries(perf)
                .filter(([k]) => k !== "longest")
                .map(([k, v]) => [k, v ?? "Unknown"]),
            ) +
            gridTable(perf.longest, ["tool", "ms", "threadCpuMs", "execution"]),
        ) +
        intelPanel(
          "Host samples",
          gridTable(
            data.samples.map((m) => ({ ...m, stamp: stampOf(m.stamp) })),
            [
              "stamp",
              "rssMiB",
              "systemCPU",
              "processSeconds",
              "freeGiB",
              "diskGiB",
              "queryMs",
              "queue",
            ],
          ),
        );
    if (["Logs", "Execution Traces", "Incidents"].includes(tab)) {
      const focus = tab === "Execution Traces" ? trace : "";
      html = intelPanel(
        tab,
        '<form data-filter class="pref-grid">' +
          label("Search component, execution or trace", inp("needle", focus, "search")) +
          label("Severity", sel("severity", ["All", "Info", "Warning", "Error", "Critical"])) +
          label("Time range", sel("age", ["All", "15 minutes", "1 hour", "24 hours", "7 days"])) +
          "</form><div data-matches></div>",
        b("Export filtered rows", "export"),
      );
    }
    if (tab === "Diagnostics")
      html = intelPanel(
        "Diagnostic evidence",
        gridTable(
          diagnostics.map((d) => ({ ...d, time: stampOf(d.time) })),
          [
            "time",
            "component",
            "severity",
            "code",
            "hypothesis",
            "confidence",
            "action",
            "evidence",
            "trace",
          ],
        ),
        b("Incidents", "page", "Incidents"),
      );
    if (tab === "Environment Checks")
      html = intelPanel(
        tab,
        gridTable(environment, ["component", "state", "expected", "current", "mandatory", "action"]) +
          intelDetails("Preview diagnostic bundle", bundle()),
        b("Export bundle", "bundle"),
      );
    if (tab === "Recovery") {
      html =
        intelPanel(
          "Recovery and retention",
          '<form data-policy class="pref-grid">' +
            label("Recovery mode", sel("mode", ["Monitor", "Supervised", "Policy"], config.mode)) +
            Object.entries({
              interval: "Sample interval in seconds (10–3600)",
              keep: "Records per view (30–1000)",
              trials: "Trial retention (5–500)",
              ...(!state.project
                ? {
                    hours: "Backup interval in hours (0 disables)",
                    copies: "Versions per backup type (1–30)",
                  }
                : {}),
            })
              .map(([k, l]) => label(l, inp(k, config[k], "number")))
              .join("") +
            "</form><p>Policy authorizes a single automatic evidence recheck after an observed failure. External operations always require their existing permissions.</p>" +
            intelBar(
              b("Review settings", "configure", "", true) +
                b("Restore previous settings", "control", "Rollback") +
                b("Review incidents", "page", "Incidents"),
            ),
        ) +
        intelPanel(
          "Supervised actions",
          intelBar(
            b("Refresh measurements", "control", "Refresh measurements") +
              b("Reload plugin registry", "control", "Reload plugins") +
              goBtn("Plugin Manager") +
              goBtn("Execution History", "Eligible retries") +
              goBtn("Automation Studio", "Workflow recovery") +
              goBtn("Machine Manager") +
              goBtn("AI Provider Setup Center"),
          ) +
            intelBar(
              health
                .filter((h) => h.component.startsWith("Provider "))
                .map((h) => b("Revalidate " + h.component.slice(9), "provider", h.component.slice(9)))
                .join(""),
            ) +
            "<div data-action></div>",
        );
    }
    if (tab === "Backup and Restore")
      html = intelPanel(
        tab,
        state.project
          ? "Switch to Global in Projects to manage the whole profile. " + goBtn("Projects")
          : "<p>Encrypted local SQLite snapshots require the profile snapshot key. Full restore writes a new profile. External files, services and vault credentials remain separate.</p>" +
              intelBar(
                b("Create snapshot", "create", "", true) +
                  b("Schedule and retention", "page", "Recovery"),
              ) +
              (backups.length
                ? label(
                    "Version",
                    '<select name="snapshot">' +
                      backups
                        .map(
                          (r) =>
                            '<option value="' +
                            esc(r.id) +
                            '">' +
                            esc(stampOf(r.stamp) + " · " + r.id + " · " + r.bytes + " bytes") +
                            "</option>",
                        )
                        .join("") +
                      "</select>",
                  ) + b("Verify and preview", "preview")
                : "<p>No snapshots yet.</p>") +
              "<div data-preview></div>",
      );
    content.innerHTML = html;
    const form = find("[data-filter]");
    if (form) {
      form.oninput = () => filter(tab);
      filter(tab);
    }
    const pick = find("[name=snapshot]");
    if (pick)
      pick.onchange = () => {
        preview = null;
        find("[data-preview]").replaceChildren();
      };
  }
  function bundle() {
    return {
      generated: data.stamp,
      environment: data.environment,
      performance: data.performance,
      samples: data.samples.slice(0, 10),
      health: data.health.map(({ component, state, mandatory, action }) => ({
        component: component.startsWith("Provider ") ? "Provider" : component,
        state,
        mandatory,
        action,
      })),
      codes: data.diagnostics
        .map((d) => ({ severity: d.severity, code: d.code, time: d.time }))
        .slice(0, 100),
    };
  }
  function filter(tab) {
    const { needle, severity, age } = dataOf(frame.find("[data-filter]"));
    const start =
      Date.now() / 1000 -
      ({ "15 minutes": 900, "1 hour": 3600, "24 hours": 86400, "7 days": 604800 }[age] || 1e11);
    const items = tab === "Incidents" ? data.incidents : data.logs;
    const needleLower = needle.toLowerCase();
    let traceId = tab === "Execution Traces" && items.find((r) => r.id === needle)?.trace;
    filtered = items.filter(
      (r) =>
        (r.created || r.last) >= start &&
        (severity === "All" || r.severity === severity) &&
        (traceId ? r.trace === traceId : JSON.stringify(r).toLowerCase().includes(needleLower)),
    );
    let html = "<p>" + filtered.length + " matching records</p>";
    if (tab === "Incidents")
      html += filtered
        .map(
          (i) =>
            "<details><summary>" +
            esc(
              stampOf(i.last) +
                " · " +
                i.component +
                " · " +
                i.code +
                " × " +
                i.count +
                " · " +
                i.status,
            ) +
            "</summary><p>" +
            esc(i.action) +
            "</p>" +
            intelBar(
              (i.trace ? b("View trace", "trace", i.trace) : "") +
                b("Monitor", "Monitor", i.id) +
                b("Verify", "Verify", i.id) +
                b("Resolve", "Resolve", i.id) +
                b("Recovery settings", "page", "Recovery"),
            ) +
            resultView(i) +
            "</details>",
        )
        .join("");
    else if (tab === "Execution Traces")
      html += filtered
        .slice()
        .reverse()
        .map(
          (r) =>
            "<details " +
            (filtered.length < 12 ? "open" : "") +
            "><summary>" +
            esc(
              stampOf(r.created) +
                " · " +
                (r.parent ? "↳ " : "") +
                r.tool +
                " · " +
                r.decision +
                " · " +
                r.state +
                " · " +
                r.ms +
                " ms",
            ) +
            "</summary>" +
            resultView(r) +
            "</details>",
        )
        .join("");
    else
      html += gridTable(
        filtered.map((r) => ({ ...r, created: stampOf(r.created) })),
        [
          "created",
          "severity",
          "tool",
          "caller",
          "state",
          "ms",
          "error",
          "id",
          "trace",
          "agent",
          "workflow",
          "plugin",
          "machine",
          "project",
        ],
      );
    frame.find("[data-matches]").innerHTML = html;
  }
  async function command(key, value, { show, find, feedback }) {
    const act = (action, incident = "", settings = {}) =>
      intelRun("ops.control", {
        action,
        revision: String(data.revision),
        incident,
        settings: JSON.stringify(settings),
      });
    const backup = (action, snapshot = "", token = "") =>
      intelRun("ops.backup", { action, snapshot, token });
    if (key === "report") {
      find("[data-report]").innerHTML = resultView(await intelRun("ops.report"));
      return;
    }
    if (key === "agent") {
      const { agents, default: config } = await agentRPC("list");
      const name = "Operational Intelligence Agent";
      const a =
        agents.find((a) => a.config.name === name && a.config.tools.includes("ops.report")) ||
        (await agentRPC("create", {
          config: {
            ...config,
            name,
            role: "Operations",
            description: "Review measured operational evidence.",
            instructions:
              "Cite executions, timestamps and measurements. Distinguish hypotheses from confirmed causes. Never claim a recovery without verification.",
            tools: ["ops.report"],
          },
        }));
      selectedAgent = a.id;
      openPage("Agent Manager");
      return;
    }
    if (key === "export") return exportFile("operations.json", filtered);
    if (key === "bundle") return exportFile("diagnostic-bundle.json", bundle());
    if (key === "provider") {
      find("[data-action]").innerHTML = resultView(
        await intelRun("ops.reconnect", { provider: value }),
      );
      return;
    }
    if (key === "preview") {
      preview = await backup("Preview", find("[name=snapshot]").value);
      find("[data-preview]").innerHTML =
        resultView(preview) +
        intelBar(
          b("Restore appearance preferences", "restore", "Preferences") +
            b("Restore full profile to new folder", "restore", "Full"),
        );
      return;
    }
    let result;
    if (key === "restore" && preview) result = await backup(value, preview.id, preview.token);
    if (key === "create") result = await backup("Create");
    if (key === "configure") {
      const v = dataOf(find("[data-policy]"));
      for (const k in v) if (k !== "mode") v[k] = Number(v[k]);
      result = await act("Configure", "", v);
    }
    if (key === "control") result = await act(value);
    if (["Monitor", "Verify", "Resolve"].includes(key)) result = await act(key, value);
    if (result) {
      await show();
      feedback.innerHTML = intelPanel("Action result", resultView(result));
    }
  }
}
function aiEngineeringPage(p, initial) {
  if (!state.project) {
    setPage(
      p,
      heading(
        "AI Engineering",
        "Open or register a project to keep prompts, evaluation datasets and traces together.",
      ) +
        intelBar(
          goBtn("Projects", "Create or open project", "primary") +
            goBtn("AI Provider Setup Center") +
            goBtn("Operations"),
        ),
    );
    return;
  }
  let library,
    loaded = null,
    people = [],
    knowledge,
    selection = 0;
  const tabs = [
    "Model Lab",
    "Prompt Studio",
    "RAG Studio",
    "Agent Engineering",
    "Evaluation",
    "Starters",
  ];
  const b = intelligenceButton,
    ragModes = ["Keyword", "Semantic", "Hybrid"];
  const frame = intelFrame(p, "AI Engineering", tabs, initial, showLab, command);
  const run = (name, args) => intelRun("experiment." + name, args);
  const option = (k, text, chosen) =>
    '<option value="' + esc(k) + '" ' + (chosen ? "selected" : "") + ">" + esc(text) + "</option>";
  const select = (name, options) => '<select name="' + esc(name) + '">' + options + "</select>";
  const modelOptions = () =>
    library.models.map((m, i) => option(i, m.provider + " / " + m.model, i === selection)).join("");
  const versionSelect = () =>
    select(
      "saved",
      library.versions
        .map((r, i) =>
          option(
            i,
            r.name + " · v" + r.version + " · " + stampOf(r.stamp),
            r.version === loaded?.version && r.name === loaded?.name,
          ),
        )
        .join(""),
    );
  const modelNote =
    "<p>Only reported capabilities are shown. Unlisted features and costs are unknown. Each case sends one request to the selected endpoint and can incur charges, including when a local server proxies to the cloud.</p>";
  const links = () =>
    intelBar(
      goBtn("Projects") +
        goBtn("Development Workbench") +
        goBtn("AI Provider Setup Center") +
        goBtn("Automation Studio") +
        goBtn("Operations"),
    );
  const libraryBar = () =>
    library.versions.length
      ? intelBar(
          versionSelect() + b("Open version", "load") + b("Export configuration", "export-config"),
        )
      : "";
  function editor(rag) {
    const item = loaded && ragModes.includes(loaded.definition.mode) === rag ? loaded : null;
    const d = item?.definition || {},
      filters = d.filters || {};
    if (item && !rag)
      selection = library.models.findIndex((m) => m.provider === d.provider && m.model === d.model);
    const demo = rag
      ? [{ query: "release procedure", sources: [] }]
      : [{ vars: { input: "workstation" }, required: ["label"], expected: { label: "workstation" } }];
    const sources = rag
      ? select(
          "source",
          option("", "All authorized sources", !filters.source) +
            knowledge.sources
              .map((s) =>
                option(s.id, s.name + " · " + s.chunks + " chunks", s.id === filters.source),
              )
              .join(""),
        )
      : "";
    const fields = rag
      ? '<div class="pref-grid">' +
        label("Source", sources) +
        label("Retrieval", sel("mode", ragModes, d.mode)) +
        label("Document path contains", inp("path", filters.path)) +
        label("Section contains", inp("section", filters.section)) +
        label("Format", inp("format", filters.format)) +
        label("Results", inp("limit", filters.limit || "5", "number")) +
        label("Character budget", inp("budget", filters.budget || "6000", "number")) +
        "</div>" +
        intelBar(
          goBtn("Collections") +
            goBtn("Knowledge Sources", "Ingest or change chunking") +
            goBtn("Knowledge Home", "Embedding settings"),
        ) +
        intelDetails("Loaders and index", {
          sources: knowledge.sources.map(({ kind, name, options, status, chunks }) => ({
            kind,
            name,
            options,
            status,
            chunks,
          })),
          embedding: knowledge.embedding,
        }) +
        "<p>Use exact source paths from returned references as ground truth. Optional citations, facts and answer fields check retrieved paths, phrase coverage and word overlap. These diagnostics cannot establish factual accuracy.</p>"
      : modelNote +
        '<div class="pref-grid">' +
        label(
          "Provider and model",
          select("modelIndex", option("", "Select a model", selection < 0) + modelOptions()),
        ) +
        label("Method", sel("mode", ["Text", "JSON", "Tool", "Stream"], d.mode || "JSON")) +
        label(
          "Temperature",
          inp("temperature", d.temperature ?? 0, "number").replace(
            'type="number"',
            'type="number" step="0.1"',
          ),
        ) +
        label("Output limit", inp("maxTokens", d.maxTokens ?? 512, "number")) +
        label("Request native JSON mode", sel("native", ["No", "Yes"], d.nativeJSON ? "Yes" : "No")) +
        "</div>" +
        label(
          "System prompt",
          area(
            "system",
            d.system ?? "Return a JSON object with the single field label. Copy the input exactly.",
            2,
          ),
        ) +
        label(
          "Prompt template",
          area("template", d.template ?? "{{input}}", 4),
          "Use {{variable}} placeholders. Tool checks request one echo(text) call. No proposed call will execute.",
        );
    return intelPanel(
      rag ? "Retrieval pipeline" : "Versioned prompt",
      libraryBar() +
        "<form data-definition>" +
        label("Experiment name", inp("name", item?.name || "")) +
        fields +
        label(
          "Evaluation cases · JSON array",
          area("cases", pretty(d.cases || demo), 7),
          rag
            ? "Omit sources for diagnostic measurements."
            : "Each case can include vars, expected and required fields.",
        ) +
        intelBar(
          b("Save version", "save", "", true) +
            b("New", "new") +
            (item?.version ? b("Evaluate saved v" + item.version, "evaluate") : ""),
        ) +
        "</form>" +
        (item ? intelDetails("Compare with previous version", item.diff) : ""),
    );
  }
  function evaluations() {
    let html = intelPanel(
      "Run a saved dataset",
      libraryBar() +
        (loaded
          ? "<p>" +
            esc(
              loaded.name +
                " · v" +
                loaded.version +
                " · " +
                (loaded.definition.model || loaded.definition.mode),
            ) +
            "</p>" +
            intelBar(
              sel(
                "case",
                loaded.definition.cases.map((x, i) => String(i + 1)),
              ) +
                b("Run case", "one", "", true) +
                b("Run dataset", "all"),
            ) +
            intelDetails("Review saved inputs and settings", loaded.definition) +
            (loaded.definition.mode === "Keyword" ? "" : modelNote)
          : "<p>Open a saved version to run its cases. Save the same cases with a different model to compare.</p>") +
        "<div data-trials></div>",
    );
    const rows = library.history;
    const options = rows
      .map((r, i) =>
        option(
          i,
          r.name +
            " v" +
            r.version +
            " · " +
            (r.model || r.mode) +
            " · " +
            r.case +
            " · " +
            stampOf(r.stamp),
          false,
        ),
      )
      .join("");
    return (
      html +
      intelPanel(
        "Compare trials",
        rows.length
          ? '<div class="pref-grid">' +
              label("First", select("left", options)) +
              label("Second", select("right", options)) +
              "</div>" +
              intelBar(b("Compare selected", "compare") + b("Trace first", "trace-first")) +
              "<div data-comparison></div>" +
              gridTable(
                rows.map((r) => ({ ...r, stamp: stampOf(r.stamp) })),
                [
                  "stamp",
                  "name",
                  "version",
                  "case",
                  "mode",
                  "provider",
                  "model",
                  "status",
                  "error",
                  "durationMs",
                  "usage",
                  "measurements",
                ],
              )
          : "<p>No trials in this project.</p>",
      )
    );
  }
  async function showLab(tab, { content, find }) {
    library = await run("library");
    let html = links();
    if (tab === "Model Lab") {
      html +=
        intelPanel(
          "Configured models",
          modelNote +
            gridTable(library.models, [
              "provider",
              "model",
              "local",
              "features",
              "price",
              "checked",
            ]) +
            (library.models.length
              ? intelBar(
                  select("modelIndex", modelOptions()) +
                    b("Use in new prompt", "select") +
                    b("Refresh model catalogue", "discover"),
                )
              : goBtn("AI Provider Setup Center", "Connect a model", "primary")) +
            "<div data-discovered></div>",
        ) +
        intelPanel(
          "Local inference",
          facts([
            ["Logical CPUs", library.hardware.logicalCPUs],
            ["Available RAM", library.hardware.availableGiB + " GiB"],
            ["GPU", "Check local server or driver"],
          ]) +
            "<p>Compare available RAM with model size and leave space for context and the workstation. Use Ollama or LM Studio discovery to check installed models. PASCAL never downloads a model here.</p>" +
            goBtn("Operations", "Environment checks"),
        );
    }
    if (tab === "RAG Studio") knowledge = await knowledgeRPC("home");
    if (["RAG Studio", "Prompt Studio"].includes(tab)) html += editor(tab === "RAG Studio");
    if (tab === "Evaluation") html += evaluations();
    if (tab === "Agent Engineering") {
      people = (await agentRPC("list")).agents;
      html += intelPanel(
        "Agent configurations",
        intelBar(
          goBtn("Agent Manager", "Builder and grants") +
            goBtn("Agent Monitor", "Test and debug") +
            goBtn("Memory Manager") +
            goBtn("Collections") +
            goBtn("Automation Studio"),
        ) +
          gridTable(
            people.map((a) => ({
              name: a.config.name,
              version: a.version,
              model: a.config.model || a.config.provider,
              authorized: a.available,
              identity: a.id,
            })),
            ["name", "version", "model", "authorized", "identity"],
          ) +
          intelBar(
            select("person", people.map((a, i) => option(i, a.config.name, false)).join("")) +
              b("History and versions", "history") +
              b("Export agent", "agent-export"),
          ) +
          "<div data-agent-history></div>",
      );
    }
    if (tab === "Starters")
      html += intelPanel(
        "Project starters",
        "<p>Open an editable configuration or prepare a supervised task. Agent templates require explicit hash.text grants. An AI workflow requires a model-backed agent. Review the plan before starting it.</p>" +
          intelBar(
            [
              "Basic AI application",
              "RAG application",
              "Tool-using agent",
              "Multi-agent application",
              "AI workflow",
              "Structured extraction",
              "Local model",
            ]
              .map((title, i) => b(title, "starter", String(i)))
              .join(""),
          ) +
          goBtn("Agent Manager", "Assign models and tools") +
          "<div data-starter></div>",
      );
    content.innerHTML = html;
    if (tab === "Evaluation" && library.history.length > 1) find("[name=right]").value = "1";
  }
  const selected = () => library.versions[+frame.find("[name=saved]").value];
  async function load(meta) {
    const ref = { name: meta.name, version: String(meta.version) };
    loaded = { ...ref, ...(await run("open", ref)) };
    loaded.version = Number(loaded.version);
  }
  function info(r) {
    return intelPanel(
      r.name + " v" + r.version + " · " + r.status,
      resultView(r),
      b("Trace execution", "trace", r.run),
    );
  }
  async function command(key, value, { show, find, active, feedback }) {
    if (key === "select") {
      selection = Number(find("[name=modelIndex]").value);
      loaded = null;
      return show("Prompt Studio");
    }
    if (key === "discover") {
      const m = library.models[Number(find("[name=modelIndex]").value)];
      find("[data-discovered]").innerHTML = resultView(
        await intelRun("ops.reconnect", { provider: m.provider }),
      );
      return;
    }
    if (key === "new") {
      loaded = null;
      return show();
    }
    if (["load", "export-config"].includes(key)) {
      await load(selected());
      if (key === "export-config")
        return exportFile("experiment.json", {
          format: "pascal-experiment-1",
          name: loaded.name,
          version: loaded.version,
          definition: loaded.definition,
        });
      return show(
        active === "Evaluation"
          ? active
          : ragModes.includes(loaded.definition.mode)
            ? "RAG Studio"
            : "Prompt Studio",
      );
    }
    if (key === "save") {
      const v = dataOf(find("[data-definition]"));
      const definition = { mode: v.mode, cases: JSON.parse(v.cases) };
      if (active === "RAG Studio") {
        definition.filters = {
          source: v.source,
          path: v.path,
          section: v.section,
          format: v.format,
          limit: v.limit,
          budget: v.budget,
        };
      } else {
        if (!v.modelIndex) throw Error("Select a configured model.");
        const m = library.models[+v.modelIndex];
        Object.assign(definition, {
          provider: m.provider,
          model: m.model,
          temperature: Number(v.temperature),
          maxTokens: Number(v.maxTokens),
          system: v.system,
          template: v.template,
          nativeJSON: v.native === "Yes",
        });
      }
      const previous = library.versions.find((r) => r.name === v.name)?.version || 0;
      if (previous && (loaded?.name !== v.name || loaded?.version !== previous))
        throw Error("Open the existing experiment or choose another name.");
      const ref = await run("save", {
        name: v.name,
        definition: JSON.stringify(definition),
        previous: String(previous),
      });
      await load(ref);
      await show();
      feedback.textContent = "Saved " + ref.name + " v" + ref.version;
      return;
    }
    if (key === "evaluate") return show("Evaluation");
    if (key === "one" || key === "all") {
      const saved = loaded;
      const cases =
        key === "all"
          ? saved.definition.cases.map((_, i) => String(i + 1))
          : [find("[name=case]").value];
      const results = [];
      for (const test of cases) {
        if (!p.isConnected) break;
        results.push(
          await run(saved.definition.mode === "Keyword" ? "search" : "run", {
            case: test,
            version: String(saved.version),
            name: saved.name,
          }),
        );
      }
      await show();
      find("[data-trials]").innerHTML = results.map(info).join("");
      return;
    }
    if (key === "compare" || key === "trace-first") {
      const rows = ["left", "right"].map((k) => library.history[+find("[name=" + k + "]").value]);
      if (key === "trace-first") return openPage("Operations", "trace:" + rows[0].run);
      const trials = await Promise.all(rows.map((r) => run("result", { run: r.run })));
      find("[data-comparison]").innerHTML =
        (trials[0].dataset === trials[1].dataset ? "Same dataset" : "Different datasets") +
        '<div class="pref-grid">' +
        trials.map(info).join("") +
        "</div>";
      return;
    }
    if (key === "history" || key === "agent-export") {
      const a = people[+find("[name=person]").value],
        ref = { id: a.id, version: a.version };
      if (key === "agent-export") return exportFile("agent.json", await agentRPC("export", ref));
      find("[data-agent-history]").innerHTML = resultView(await agentRPC("history", ref));
      return;
    }
    if (key === "starter") return starter(Number(value));
  }
  async function starter(i) {
    if ([2, 3, 4].includes(i)) {
      const available = (await agentRPC("list")).agents.filter(
        (a) =>
          a.available.includes("hash.text") &&
          a.config.enabled &&
          (i !== 4 || a.available.includes("agent.model")),
      );
      if (available.length < (i === 3 ? 2 : 1))
        throw Error(
          "Grant hash.text to " +
            (i === 3
              ? "two agents"
              : i === 4
                ? "a model-backed agent with an explicit model grant"
                : "an agent") +
            " in Agent Manager first.",
        );
      const task = (a) => ({
        agent_id: a.id,
        tool: "hash.text",
        args: { text: "PASCAL" },
        description: "Explain the checksum and cite the execution.",
      });
      if (i === 4) {
        const doc = {
          name: "Explain a checksum",
          nodes: [
            { id: "source", kind: "input" },
            {
              id: "explain",
              kind: "agent",
              agent: available[0].id,
              tool: "hash.text",
              args: { text: "$source" },
              depends: ["source"],
            },
          ],
        };
        const meta = await api("studio", { action: "save", doc });
        frame.find("[data-starter]").innerHTML =
          resultView(meta) + goBtn("Automation Studio", "Open saved workflow");
        return;
      }
      const tasks = [task(available[0])];
      if (i === 3) tasks.push({ ...task(available[1]), depends: [1] });
      selectedObjective = await graphRPC("plan", {
        title: "Inspect a checksum",
        mode: "Supervised",
        tasks,
      });
      openPage("Agent Monitor");
      return;
    }
    const model = library.models.find((m) => i !== 6 || m.local);
    if (!model && i !== 1)
      throw Error("Connect " + (i === 6 ? "a local" : "a") + " provider in this project first.");
    const definition =
      i === 1
        ? { mode: "Keyword", cases: [{ query: "architecture" }] }
        : {
            mode: i === 5 ? "JSON" : "Text",
            provider: model.provider,
            model: model.model,
            system:
              i === 5
                ? "Extract the colour as a JSON object with field colour."
                : "Summarise the supplied input in one line.",
            template: "{{input}}",
            cases: [
              {
                vars: { input: "The sky is blue." },
                ...(i === 5 ? { expected: { colour: "blue" } } : {}),
              },
            ],
          };
    loaded = {
      name: ["Summary", "Retrieval", "", "", "", "Colour extraction", "Local summary"][i],
      definition,
      version: 0,
      diff: "Unsaved starter",
    };
    await frame.show(i === 1 ? "RAG Studio" : "Prompt Studio");
  }
}

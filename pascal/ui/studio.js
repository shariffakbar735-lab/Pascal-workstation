"use strict";
function studioPage(p) {
  const q = (s) => $(s, p),
    val = (name) => q('[name="' + name + '"]')?.value,
    rpc = (action, data = {}) => api("studio", { action, ...data }),
    run = (id, args) => api("run", { id: "studio." + id, args }),
    button = (action, title, id = "", primary = false) =>
      `<button type="button" data-studio="${action}" data-key="${esc(id)}" class="${primary ? "primary" : ""}">${esc(title)}</button>`,
    box = (title, body, ico = "workflow") =>
      panel(title, ico, '<div class="pad">' + body + "</div>"),
    actions = (...items) => '<div class="actions">' + items.join("") + "</div>",
    stamp = (t) => stampOf(t),
    tabs = [
      "Workflow Home",
      "Visual Builder",
      "Templates",
      "Monitor",
      "History",
      "Schedules",
      "Event Triggers",
      "Variables & Secrets",
      "Versions",
      "Debugger",
      "Durable Engine",
    ];
  const examples = [
    {
      name: "Format and verify",
      nodes: [
        { id: "start", kind: "input" },
        {
          id: "format",
          kind: "transform",
          args: { mode: "upper", value: "$start" },
          depends: ["start"],
        },
        { id: "report", kind: "output", args: { value: "$format" }, depends: ["format"] },
      ],
    },
    {
      name: "Parallel checks",
      nodes: [
        { id: "digest", kind: "hash.text", args: { text: "$input" } },
        { id: "length", kind: "condition", args: { contains: "yes", value: "$input" } },
        { id: "gate", kind: "approval", depends: ["digest", "length"], when: "length:yes" },
        {
          id: "report",
          kind: "output",
          depends: ["length"],
          when: "length:no",
          args: { value: "No approval needed" },
        },
      ],
    },
    {
      name: "Local infrastructure health",
      nodes: [
        { id: "health", kind: "infra.inspect", args: { action: "Health" } },
        { id: "report", kind: "output", args: { value: "$health" }, depends: ["health"] },
      ],
    },
    {
      name: "Durable text processing",
      mode: "Durable",
      nodes: [
        { id: "format", kind: "text.transform", args: { mode: "upper" } },
        {
          id: "report",
          kind: "text.concatenate",
          args: { source: "format", suffix: "!" },
          depends: ["format"],
        },
      ],
    },
  ];
  let info,
    doc = { name: "Untitled workflow", nodes: [] },
    ref = {},
    selected = 0,
    tab = Number(selectedTools["Automation Studio"]?.split(":")[1] || 0),
    monitor,
    port = "8001",
    timer,
    dirty = false,
    notice = "",
    input = "PASCAL",
    busy = false;
  const native = () => doc.mode === "Durable",
    nonce = () => crypto.randomUUID().replaceAll("-", ""),
    title = (r) =>
      info.versions.find((v) => v.flow === r.flow && v.version === r.version)?.name || r.flow,
    pick = () => doc.nodes[selected],
    saveLabel = () => (ref.flow ? "Save new version" : "Save workflow");
  function layout(d) {
    d.nodes.forEach((n, i) => {
      n.x ??= 20 + (i % 3) * 176;
      n.y ??= 20 + Math.floor(i / 3) * 104;
      n.args ??= {};
      n.depends ??= [];
    });
    return d;
  }
  function replace(d, meta = {}) {
    doc = layout(d);
    ref = meta;
    selected = 0;
    dirty = !ref.flow;
    input = native() ? '{"text":"PASCAL"}' : "PASCAL";
  }
  async function refreshInfo() {
    info = await rpc("list");
  }
  async function load(i) {
    const { flow, version } = info.versions[i];
    if (dirty && !(await ask("Replace draft", "Discard unsaved edits?", "Discard"))) return;
    replace(await rpc("load", { flow, version }), { flow, version });
    draw(1);
  }
  function versions(all) {
    const seen = new Set();
    return (
      info.versions
        .map((v, i) => {
          if (!all && seen.has(v.flow)) return "";
          seen.add(v.flow);
          return `<div class="st-row"><div><b>${esc(v.name)}</b> · v${v.version}<br><small>${v.mode} · ${stamp(v.stamp)}</small></div>${actions(button("load", "Open", i), button("duplicate", "Duplicate", i), button("export", "Export", i))}</div>`;
        })
        .join("") ||
      '<p class="muted">No saved workflows in this scope. Try a template to begin.</p>'
    );
  }
  function home() {
    return (
      '<div class="workgrid">' +
      box(
        "Workflows · " + scopeLabel(),
        actions(
          button("new", "New workflow", "Local", true),
          button("new", "New Durable chain", "Durable"),
          button("tab", "Templates", 2),
        ) + versions(false),
      ) +
      "<div>" +
      box(
        "Describe a workflow",
        label(
          "What should happen?",
          area("prompt", "", 4),
          "Use specific tool names and project-relative paths. Never paste secrets.",
        ) +
          (info.provider
            ? `<p>${esc(info.provider.kind + " / " + info.provider.model)} · Sending your description for a draft may cost money. Review the graph and every target before running.</p>` +
              button("generate", "Generate draft")
            : goBtn("AI Provider Setup Center", "Choose a model…")),
        "ai",
      ) +
      box(
        "Import workflow",
        label("Studio JSON", area("import", "", 4)) +
          actions(
            button("import", "Validate & open"),
            '<input type="file" accept=".json" data-importfile>',
          ) +
          "<p>Open a copy of an exported definition. Imported schedules, grants, keys and execution receipts are never accepted.</p>",
        "folder",
      ) +
      "</div></div>"
    );
  }
  function templates() {
    return (
      '<div class="workgrid">' +
      box(
        "Built-in examples",
        examples
          .map(
            (d, i) =>
              `<div class="st-row">${esc(d.name)}${button("example", "Use template", i)}</div>`,
          )
          .join("") +
          "<p>Edit the example, then save your own copy. The Durable example needs the local service.</p>",
      ) +
      box(
        "Existing commands",
        ["script", "plugin"]
          .map(
            (k) =>
              label(
                k === "script" ? "PASCAL script" : "Declarative extension",
                sel(k, Object.keys(state.docs[k])),
              ) + button("expand", "Open as nodes", k),
          )
          .join("<hr>") +
          "<p>Imports a snapshot of a linear transform sequence. Review again after changing the original.</p>" +
          actions(goBtn("Scripts"), goBtn("Community Plugins")),
        "tools",
      ) +
      "</div>"
    );
  }
  function palette() {
    const items = native()
      ? Object.keys(info.native)
      : [...Object.keys(info.controls), ...info.tools];
    const person = info.agents.filter(
      (a) => a.config.enabled && a.available.some((k) => k !== "agent.model"),
    );
    const add = (k, title = k) =>
      `<button draggable="true" type="button" data-studio="add" data-key="${esc(k)}">${esc(title)}</button>`;
    return (
      '<div class="st-palette"><b>' +
      (native() ? "Native tasks" : "Nodes") +
      "</b>" +
      items
        .slice(0, native() ? items.length : Object.keys(info.controls).length)
        .map((k) => add(k))
        .join("") +
      (native()
        ? ""
        : "<b>Agents</b>" +
          person.map((a) => add("@" + a.id, a.config.name)).join("") +
          goBtn("Agent Manager", "Edit grants…") +
          "<b>Tools</b>" +
          items
            .slice(Object.keys(info.controls).length)
            .map((k) => add(k))
            .join("")) +
      "</div>"
    );
  }
  function canvas() {
    const nodes = doc.nodes,
      w = Math.max(540, ...nodes.map((n) => n.x + 180)),
      h = Math.max(365, ...nodes.map((n) => n.y + 105));
    let wires = "";
    for (const n of nodes)
      for (const id of n.depends) {
        const d = nodes.find((a) => a.id === id);
        if (!d) continue;
        const x = d.x + 74,
          y = d.y + 30,
          x2 = n.x + 74,
          y2 = n.y + 30;
        wires += `<path d="M${x} ${y} H${(x + x2) / 2} V${y2} H${x2}" fill="none" stroke="currentColor" stroke-width="2"/>`;
      }
    return `<div class="st-scroll"><div class="st-canvas" style="width:${w}px;height:${h}px">
   <svg width="${w}" height="${h}">${wires}</svg>${nodes.map((n, i) => `<button type="button" draggable="true" data-studio="node" data-key="${i}" class="st-node ${selected === i ? "chosen" : ""}" style="left:${n.x}px;top:${n.y}px"><b>${esc(n.id)} · ${esc(n.tool || n.kind)}</b><small>${esc(n.when || n.depends.join(" + ") || "Start")}</small></button>`).join("")}
   ${nodes.length ? "" : '<p class="empty">Drag a node here or choose one on the left.</p>'}</div></div>`;
  }
  function editor() {
    const n = pick();
    if (!n) return '<p class="empty">Select a node to edit its inputs and connections.</p>';
    let html = label("Node ID", inp("nodeId", n.id), "Short lowercase name");
    if (!native()) {
      html +=
        '<b>Run after</b><div class="st-deps">' +
        doc.nodes
          .map((d, i) =>
            d === n
              ? ""
              : `<label><input type="checkbox" data-dep="${i}" ${n.depends.includes(d.id) ? "checked" : ""}> ${esc(d.id)}</label>`,
          )
          .join("") +
        "</div>";
      const guards = doc.nodes
        .filter((x) => x.kind === "condition" && n.depends.includes(x.id))
        .flatMap((x) => [x.id + ":yes", x.id + ":no"]);
      if (guards.length) html += label("Branch", sel("when", ["", ...guards], n.when));
      if (n.kind === "agent") {
        const a = info.agents.find((a) => a.id === n.agent);
        html +=
          "<p>" +
          esc(a?.config.name || "Assignment unavailable") +
          "</p>" +
          label(
            "Granted operation",
            sel(
              "tool",
              (a?.available || []).filter((k) => k !== "agent.model"),
              n.tool,
            ),
          ) +
          label("Assignment", area("description", n.description || "", 2));
      }
      const fields = info.controls[n.kind];
      if (fields) {
        html += Object.entries(fields)
          .map(([k, v]) =>
            label(
              k,
              k === "mode"
                ? sel("arg-" + k, ["upper", "lower", "strip", "append"], n.args[k] || v)
                : inp("arg-" + k, n.args[k] ?? v),
            ),
          )
          .join("");
      } else {
        let specs = toolBy(n.tool || n.kind)?.fields || [];
        if (["project.source", "project.edit"].includes(n.tool))
          specs = [
            { key: "path", label: "Project-relative source file", default: "", choices: [] },
          ];
        if (n.tool === "remote.run") specs = specs.filter((f) => f.key !== "workflow");
        if (n.kind === "api.send") specs = specs.filter((f) => f.key !== "headers");
        html += specs
          .map((f) =>
            label(
              f.label,
              f.key === "token"
                ? sel("arg-token", ["", ...info.secrets.map((k) => "@project:" + k)], n.args.token)
                : f.choices.length
                  ? sel("arg-" + f.key, f.choices, n.args[f.key] ?? f.default)
                  : f.kind === "area"
                    ? area("arg-" + f.key, n.args[f.key] ?? f.default, 3)
                    : inp("arg-" + f.key, n.args[f.key] ?? f.default),
              f.hint,
            ),
          )
          .join("");
      }
    } else {
      html +=
        label(
          "Native configuration",
          area("config", pretty(n.args), 5),
          "JSON. Each step follows the previous step.",
        ) +
        label("Max attempts", inp("attempts", n.attempts ?? 3, "number")) +
        label("Retry delay (seconds)", inp("delay", n.delay ?? 2, "number"));
    }
    return (
      '<div class="st-props">' +
      html +
      label("Timeout (seconds)", inp("timeout", n.timeout ?? (native() ? 30 : 600), "number")) +
      button("delete", "Remove node") +
      "</div>"
    );
  }
  function builder() {
    return `<div class="actions st-bar">${inp("name", doc.name)}<b>${native() ? "Durable" : "Local"} ${ref.version ? "v" + ref.version : "draft"}</b>${button("validate", "Validate")}${button("save", saveLabel(), "", true)}${button("copy", "Save copy")}${button("tab", "Variables", 7)}</div>
   <div class="st-board">${palette()}${canvas()}${editor()}</div><p class="muted">${native() ? "Durable chains run in insertion order. Change position by dragging to organize the view." : "Click or drag to add. Check Run after to connect. Unconnected tasks may run in parallel. Use $input, $var:name or $n1 for a direct result."}</p>
   ${launchControls()}`;
  }
  function launchControls() {
    return box(
      "Run reviewed version",
      label(
        native() ? "Run input (JSON object)" : "Workflow input",
        area("text", input, 2),
        "Never include credentials. Save all edits before starting.",
      ) +
        actions(
          native() ? inp("port", port) : "",
          button("start", native() ? "Submit to Durable" : "Run workflow", "", true),
          native() ? "" : button("debug", "Step through"),
          goBtn("Execution History"),
        ),
      "activity",
    );
  }
  function addNode(k, x, y) {
    if (doc.nodes.length >= 16) throw Error("Use at most 16 nodes.");
    let i = 1;
    while (doc.nodes.some((n) => n.id === "n" + i)) i++;
    const agent = k.startsWith("@") ? info.agents.find((a) => a.id === k.slice(1)) : null;
    const n = {
      id: "n" + i,
      kind: agent ? "agent" : k,
      args: { ...(native() ? info.native[k] : k.startsWith("ext.") ? {text:"$input"} : info.controls[k]) },
      depends: doc.nodes.length ? [doc.nodes.at(-1).id] : [],
    };
    if (agent) {
      n.agent = agent.id;
      n.tool = agent.available.find((t) => t !== "agent.model");
    }
    if (x != null) Object.assign(n, { x, y });
    selected = doc.nodes.push(n) - 1;
    layout(doc);
    dirty = true;
    draw(1);
  }
  function wire() {
    const area = q(".st-canvas");
    if (!area) return;
    const view = q(".st-scroll");
    view.scrollLeft = p.stX || 0;
    view.scrollTop = p.stY || 0;
    view.onscroll = () => {
      p.stX = view.scrollLeft;
      p.stY = view.scrollTop;
    };
    let drag;
    $$("[draggable]", p).forEach(
      (b) =>
        (b.ondragstart = (e) => {
          drag = b.dataset;
          e.dataTransfer.setData("text/plain", b.dataset.key);
        }),
    );
    area.ondragover = (e) => e.preventDefault();
    area.ondrop = (e) => {
      e.preventDefault();
      if (!drag) return;
      const r = area.getBoundingClientRect(),
        x = Math.max(0, Math.round(e.clientX - r.left - 74)),
        y = Math.max(0, Math.round(e.clientY - r.top - 30));
      if (drag.studio === "add") addNode(drag.key, x, y);
      else {
        selected = +drag.key;
        Object.assign(pick(), { x, y });
        dirty = true;
        draw(1);
      }
    };
    const n = pick();
    $$("[data-dep]", p).forEach(
      (b) =>
        (b.onchange = () => {
          n.depends = $$("[data-dep]:checked", p).map((el) => doc.nodes[+el.dataset.dep].id);
          n.when = "";
          dirty = true;
          draw(1);
        }),
    );
  }
  function trigger(watch) {
    return box(
      watch ? "Event Trigger Manager" : "Schedule Manager",
      "<p>Uses your saved local version while the desktop is open. Missed occurrences do not backfill. Approvals still require review. Overlapping runs are skipped.</p>" +
        label(
          "Pinned version",
          '<select name="target">' +
            info.versions
              .map((v, i) =>
                v.mode === "Local"
                  ? `<option value="${i}">${esc(v.name)} · v${v.version}</option>`
                  : "",
              )
              .join("") +
            "</select>",
        ) +
        (watch
          ? label(
              "Project file",
              inp("watch"),
              "Watch an existing file for changes to size or modification time. Requires an open project.",
            )
          : label("Interval (seconds)", inp("seconds", "3600", "number"), "At least 60 seconds.") +
            (info.pluginTimers?.length ? label("Plugin timer", '<select name="pluginTimer"><option value="">Manual interval</option>' +
              info.pluginTimers.map((t,i)=>`<option value="${i}">${esc(t.plugin)} / ${esc(t.name)} (${t.seconds}s)</option>`).join("")+"</select>") : "")) +
        button("schedule", watch ? "Watch file" : "Add schedule", "", true) +
        info.triggers
          .filter((t) => !!t.watch === watch)
          .map(
            (t) =>
              `<div class="st-row"><div><b>${esc(title(t))} v${t.version}</b> · ${esc(t.watch || t.seconds + " seconds")}<p>Next check ${stamp(t.due)} · ${esc(t.status)}</p></div>${button("removeTrigger", "Remove", t.id)}</div>`,
          )
          .join(""),
      "clock",
    );
  }
  function secrets() {
    return (
      '<div class="workgrid">' +
      box(
        "Workflow variables",
        label(
          "Non-secret values",
          area("variables", pretty(doc.variables || {}), 6),
          'Use a JSON object such as {"city":"Paris"}. Reference $var:city inside local data fields. Export includes these values.',
        ) + button("variables", "Apply to draft"),
      ) +
      box(
        "Project secrets",
        (state.project
          ? label("Reference name", inp("keyName")) +
            label("HTTPS service", inp("origin")) +
            label("Bearer token", inp("secret", "", "password")) +
            button("secret", "Store in vault") +
            info.secrets
              .map(
                (k) =>
                  `<div class="st-row">@project:${esc(k)} ${button("forget", "Forget", k)}</div>`,
              )
              .join("")
          : "Open a project to manage its tokens. " + goBtn("Projects")) +
          "<p>Choose a reference on an api.send node. The approved HTTPS request gets the token. Only the response status passes to the next node.</p>",
        "keys",
      ) +
      "</div>"
    );
  }
  function history() {
    return box(
      "Execution History",
      info.history
        .map(
          (r, i) =>
            `<div class="st-row"><div><b>${esc(title(r))} v${r.version}</b> · ${r.mode}<br>${stamp(r.stamp)} · ${esc(r.reference)}</div>${button("inspect", "Monitor", i)}</div>`,
        )
        .join("") || "Run a saved version to see its history.",
      "clock",
    );
  }
  function enginePage() {
    return box(
      "Durable Engine Integration Manager",
      label(
        "Local service port",
        inp("port", port),
        "API v1 · 127.0.0.1 only. Use a trusted private service. Native inputs and outputs are persisted by Durable outside PASCAL.",
      ) +
        actions(
          button("check", "Check connection", "", true),
          button("new", "New Durable chain", "Durable"),
          button("tab", "History", 4),
        ) +
        "<div data-health></div><p>Choose a native template or build a chain, save it and submit from Visual Builder. Durable owns publication, attempts and recovery. Local tasks, file watchers and agent grants remain here.</p><p>If a response is lost, open History, select the original entry and choose Reconcile. Never create a new submission just because a request timed out.</p>",
      "network",
    );
  }
  function monitorView() {
    if (!monitor) return history();
    return box(
      (tab === 9 ? "Workflow Debugger" : "Workflow Monitor") + " · " + title(monitor),
      (monitor.mode === "Durable" ? label("Original service port", inp("port", port)) : "") +
        actions(
          button("reload", "Refresh"),
          button("tab", "History", 4),
          goBtn("Execution History", "Execution ledger"),
        ) +
        "<div data-timeline>Reading execution…</div>",
      "activity",
    );
  }
  async function poll() {
    const el = q("[data-timeline]"),
      r = monitor;
    if (!el || !r) return;
    let again = false;
    const controls = (arr, op) =>
      actions(...arr.map((x) => button(op, x.charAt(0).toUpperCase() + x.slice(1), x)));
    try {
      if (r.mode === "Durable") {
        if (r.reference === "unknown") {
          el.innerHTML =
            "<p>Unknown outcome. Reconcile the original submission and idempotency key.</p>" +
            button("remote", "Reconcile", "reconcile");
          return;
        }
        const t = await run("timeline", { port, nonce: r.nonce }),
          st = t.run.status;
        again = ["PENDING", "RUNNING"].includes(st);
        el.innerHTML =
          `<h3>${esc(st)}</h3>` +
          controls(
            again
              ? ["pause", "cancel"]
              : st === "PAUSED"
                ? ["resume", "cancel"]
                : st === "FAILED"
                  ? ["retry"]
                  : [],
            "remote",
          ) +
          resultView(t);
      } else {
        const t = await graphRPC("inspect", { id: r.reference });
        again = !t.finished;
        const expanded = [...$$("details[open]", el)].map((d) => d.dataset.id);
        el.innerHTML =
          `<h3>${esc(t.state)} · ${t.tasks.filter((k) => k.state === "completed").length}/${t.tasks.length} steps · ${Math.max(0, Math.round((t.finished || Date.now() / 1000) - t.created))} s</h3>${esc(t.id)}` +
          controls(
            t.finished
              ? []
              : [
                  ...(t.state === "planned"
                    ? ["start"]
                    : t.state === "running"
                      ? ["pause"]
                      : ["resume"]),
                  "cancel",
                ],
            "control",
          ) +
          t.tasks
            .map((task) => {
              const pending = task.runs.find((x) => x.approval === "pending"),
                last = task.runs.at(-1),
                node = task.payload.studio;
              return `<div class="st-row"><div><b>${esc(node?.id)} · ${esc(node?.kind === "agent" ? task.name : node?.kind)}</b> · ${esc(task.state)} ${esc(last ? runProgress(last) : "")} ${esc(task.error || "")}
         <details data-id="${task.id}" ${expanded.includes(task.id) ? "open" : ""}><summary>Inputs, results and execution IDs</summary>${resultView({ task: task.id, parent: task.parent, arguments: node?.args, attempts: task.attempts, result: task.result, runs: task.runs })}</details></div>
         ${actions(pending ? button("review", "Review request", pending.approval_id, true) : "", task.retryable ? button("retry", "Retry", task.id) : "", task.state === "waiting" ? button("initiate", "Start step", task.id) : "")}</div>`;
            })
            .join("") +
          `<details data-id="log" ${expanded.includes("log") ? "open" : ""}><summary>Event log and aggregate report</summary>${resultView({ events: t.events, result: t.result })}</details>`;
      }
    } catch (err) {
      el.innerHTML = errorBox(err);
    }
    if (again && q("[data-timeline]") === el)
      timer = setTimeout(
        () => {
          if (p.isConnected) poll();
        },
        r.mode === "Durable" ? 3500 : 1200,
      );
  }
  function draw(next = tab) {
    clearTimeout(timer);
    tab = +next;
    const content = [
      home,
      builder,
      templates,
      monitorView,
      history,
      () => trigger(false),
      () => trigger(true),
      secrets,
      () => box("Version Management", versions(true)),
      () =>
        monitor
          ? monitorView()
          : box(
              "Workflow Debugger",
              "Save a version and use Step through in the builder. Select each ready step to start it." +
                actions(button("tab", "Open builder", 1)),
            ),
      enginePage,
    ];
    setPage(
      p,
      heading("Automation Studio", "Workflow definitions and runs · " + scopeLabel()) +
        '<div class="actions st-tabs">' +
        tabs.map((name, i) => button("tab", name, i, i === tab)).join("") +
        '</div><div class="st-msg" role="status">' +
        esc(notice) +
        "</div>" +
        content[tab](),
    );
    notice = "";
    if (tab === 1) wire();
    if (tab === 3 || tab === 9) poll();
    if (q("[data-importfile]"))
      q("[data-importfile]").onchange = async (e) => {
        const f = e.target.files[0];
        if (f && f.size <= 100000) q('[name="import"]').value = await f.text();
        else status("Use a file under 100 KB.");
      };
  }
  function editorChange(e) {
    const el = e.target,
      k = el.name,
      v = el.value;
    if (k === "port") port = v;
    if (k === "text") input = v;
    if (tab !== 1 || !k || ["port", "text"].includes(k)) return;
    const n = pick();
    dirty = true;
    if (k === "name") doc.name = v;
    else if (k.startsWith("arg-")) n.args[k.slice(4)] = v;
    else if (k === "nodeId" && e.type === "change") {
      if (!/^[a-z][a-z0-9_]{0,31}$/.test(v) || doc.nodes.some((d) => d !== n && d.id === v)) {
        el.value = n.id;
        return;
      }
      for (const d of doc.nodes) {
        d.depends = d.depends.map((id) => (id === n.id ? v : id));
        if (d.when?.startsWith(n.id + ":")) d.when = v + d.when.slice(n.id.length);
        for (const [a, value] of Object.entries(d.args))
          if (value === "$" + n.id) d.args[a] = "$" + v;
        if (native() && d.args.source === n.id) d.args.source = v;
      }
      n.id = v;
      draw();
    } else if (k === "tool" && e.type === "change") {
      n.tool = v;
      n.args = {};
      draw();
    } else if (["timeout", "delay", "attempts"].includes(k)) n[k] = Number(v);
    else if (["when", "description"].includes(k)) n[k] = v;
    else if (k === "config") {
      try {
        n.args = JSON.parse(v);
        el.setCustomValidity("");
      } catch {
        el.setCustomValidity("Use valid JSON.");
      }
    }
  }
  p.oninput = p.onchange = editorChange;
  async function command(a, id) {
    const n = pick();
    if (q("[name=config]:invalid")) throw Error("Correct the native JSON first.");
    if (a === "tab") {
      if (tab === 0 && +id === 0 && q("[data-studio=generate]")) return;
      await refreshInfo();
      draw(id);
      return;
    }
    if (
      a === "new" ||
      a === "example" ||
      a === "duplicate" ||
      a === "expand" ||
      a === "import" ||
      a === "generate"
    ) {
      if (dirty && !(await ask("Replace draft", "Discard the unsaved graph?", "Discard"))) return;
      let value;
      if (a === "new") value = { name: "Untitled workflow", mode: id, nodes: [] };
      if (a === "example") value = structuredClone(examples[id]);
      if (a === "duplicate") value = await rpc("load", info.versions[id]);
      if (a === "expand") value = await rpc("expand", { kind: id, name: val(id) });
      if (a === "import") value = jsonValue(val("import"));
      if (a === "generate") {
        const { kind, model, endpoint } = (await rpc("list")).provider || {};
        value = await run("generate", { kind, model, endpoint, prompt: val("prompt") });
      }
      if (a === "import" || a === "generate") {
        await rpc("validate", { doc: value });
        notice = "Validated draft. Review all actions, permissions and targets before saving.";
      }
      replace(value);
      draw(1);
      return;
    }
    if (a === "load") return load(id);
    if (a === "export") return exportFile("workflow.json", await rpc("load", info.versions[id]));
    if (a === "node") {
      selected = +id;
      draw();
      return;
    }
    if (a === "add") return addNode(id);
    if (a === "delete") {
      doc.nodes.splice(selected, 1);
      selected = 0;
      dirty = true;
      doc.nodes.forEach((d, i) => {
        d.depends = native() && i ? [doc.nodes[i - 1].id] : d.depends.filter((t) => t !== n.id);
        if (d.when?.startsWith(n.id + ":")) d.when = "";
      });
      draw();
      return;
    }
    if (a === "variables") {
      if (native()) throw Error("Supply JSON when submitting a Durable workflow.");
      doc.variables = jsonValue(val("variables"));
      dirty = true;
      draw(1);
      return;
    }
    if (a === "secret" || a === "forget") {
      await api("project_secret", {
        action: a === "secret" ? "store" : "forget",
        name: id || val("keyName"),
        value: a === "secret" ? val("secret") : "",
        origin: val("origin"),
      });
      await refreshInfo();
      draw();
      return;
    }
    if (a === "validate") {
      await rpc("validate", { doc });
      notice = "Structure and assignments validated. Runtime policy and reviews still apply.";
      draw();
      return;
    }
    if (a === "save" || a === "copy") {
      ref = await rpc("save", { doc, ...(a === "save" ? ref : {}) });
      dirty = false;
      await refreshInfo();
      notice = "Saved version " + ref.version + ".";
      draw();
      return;
    }
    if (a === "schedule") {
      const v = info.versions[val("target")];
      if (!v) throw Error("Save a local workflow first.");
      const timer = info.pluginTimers?.[val("pluginTimer")];
      await rpc(a, {
        extension: timer?.id,
        flow: v.flow,
        version: v.version,
        seconds: timer?.seconds || +val("seconds") || 0,
        watch: val("watch") || "",
      });
      await refreshInfo();
      draw();
      return;
    }
    if (a === "removeTrigger") {
      await rpc("remove", { id });
      await refreshInfo();
      draw();
      return;
    }
    if (a === "check") {
      q("[data-health]").innerHTML = resultView(await run("health", { port }));
      return;
    }
    if (a === "start" || a === "debug") {
      if (!ref.flow || dirty) throw Error("Save this version before running.");
      const request = nonce();
      if (
        !(await ask(
          "Review workflow",
          doc.name +
            " v" +
            ref.version +
            " · " +
            doc.nodes.map((x) => x.id + " / " + (x.tool || x.kind)).join(", ") +
            (native() ? " · Sends the definition and input to Durable on port " + port + "." : ""),
          "Continue",
        ))
      )
        return;
      if (native())
        await run("durable", {
          port,
          action: "submit",
          nonce: request,
          text: input,
          flow: ref.flow,
          version: String(ref.version),
        });
      else await rpc("start", { ...ref, nonce: request, text: input, debug: a === "debug" });
      await refreshInfo();
      monitor = info.history.find((r) => r.nonce === request);
      draw(a === "debug" ? 9 : 3);
      return;
    }
    if (a === "inspect") {
      monitor = info.history[id];
      draw(3);
      return;
    }
    if (a === "control") await graphRPC(id, { id: monitor.reference });
    if (a === "initiate" || a === "retry") await graphRPC(a, { id: monitor.reference, task: id });
    if (a === "review") await reviewApproval(id);
    if (a === "remote") {
      await run("durable", { port, action: id, nonce: monitor.nonce });
      await refreshInfo();
      monitor = info.history.find((r) => r.nonce === monitor.nonce);
    }
    draw();
  }
  p.onclick = async (e) => {
    const b = e.target.closest("[data-studio]");
    if (!b || busy) return;
    busy = true;
    try {
      await command(b.dataset.studio, b.dataset.key);
    } catch (err) {
      modal("Automation Studio", errorBox(err));
    } finally {
      busy = false;
    }
  };
  delete selectedTools["Automation Studio"];
  p.selectTool = id => {
    if(busy)return status("Finish the current workflow operation first.");
    const next=Number(id.split(":")[1] || 0);
    if(info)draw(next);
    else tab=next;
    delete selectedTools["Automation Studio"];
  };
  p.dispose = () => clearTimeout(timer);
  p.leave = () => {
    if (q("[name=secret]")) q("[name=secret]").value = "";
    clearTimeout(timer);
  };
  p.resumeStudio = () => {
    if (info && tab === 0) {
      const prompt = q("[name=prompt]"),
        source = q("[name=import]");
      refreshInfo()
        .then(() => {
          if (tab !== 0 || busy || !p.isConnected || prompt !== q("[name=prompt]")) return;
          draw(0);
          q("[name=prompt]").value = prompt.value;
          q("[name=import]").value = source.value;
        })
        .catch((err) => status(err.message));
    }
    if (q("[data-timeline]")) {
      clearTimeout(timer);
      poll();
    }
  };
  refreshInfo()
    .then(() => draw())
    .catch((e) => setPage(p, errorBox(e)));
}

"use strict";

let selectedAgent = "",
  selectedObjective = "";
const agentRPC = (action, data = {}) => api("agents", { action, ...data });
const graphRPC = (action, data = {}) => api("objectives", { action, ...data });
const scopeLabel = () => state.project?.name || "Global";
function agentButton(key, title, primary = false) {
  return (
    '<button type="button" data-agent-action="' +
    esc(key) +
    '"' +
    (primary ? ' class="primary"' : "") +
    ">" +
    esc(title) +
    "</button>"
  );
}
function agentClick(p, key, fn) {
  bind(p, '[data-agent-action="' + key + '"]', fn);
}
function agentChecks(list, chosen) {
  return (
    '<div class="actions">' +
    list
      .map(
        (t) =>
          '<label><input type="checkbox" style="width:auto" name="chosen" value="' +
          esc(t) +
          '" ' +
          (chosen.includes(t) ? "checked" : "") +
          "> " +
          esc(t) +
          "</label>",
      )
      .join("") +
    "</div>"
  );
}
function checkedTools(p) {
  return $$("[name=chosen]:checked", p).map((x) => x.value);
}
function agentPicker(agents, id) {
  return (
    '<select name="agent_id">' +
    agents
      .map(
        (a) =>
          '<option value="' +
          esc(a.id) +
          '" ' +
          (id === a.id ? "selected" : "") +
          ">" +
          esc(a.config.name + " · v" + a.version + (a.config.enabled ? "" : " · disabled")) +
          "</option>",
      )
      .join("") +
    "</select>"
  );
}
function managerPage(p) {
  setPage(
    p,
    heading("Agent Manager", "Manage identities and explicit grants for " + scopeLabel() + ".") +
      "<div data-manager>Loading agents…</div>",
  );
  const box = $("[data-manager]", p);
  agentRPC("list")
    .then((info) => {
      const list = info.agents;
      const a = list.find((row) => row.id === selectedAgent) || list[0];
      const cfg = a.config;
      const ref = { id: a.id, version: a.version };
      const permitted = cfg.tools.filter(
        (t) =>
          (state.project || !info.project_tools.includes(t)) &&
          (t !== "project.edit" || cfg.provider !== "Tools only"),
      );
      if (cfg.provider !== "Tools only") permitted.push("agent.model");
      const refresh = (row) => {
        selectedAgent = row?.id || a.id;
        redraw("Agent Manager");
      };
      box.innerHTML =
        '<div class="workgrid">' +
        panel(
          "Registered agents",
          "ai",
          '<div class="pad">' +
            label("Agent", agentPicker(list, a.id)) +
            facts([
              ["Type", a.builtin ? "Built-in" : "Custom"],
              ["Role", cfg.role + " · " + cfg.specialization],
              ["Provider", cfg.provider + " " + cfg.model],
              ["Policy", cfg.policy + " · " + cfg.profile],
              ["Created", stampOf(a.created)],
              ["Identity", a.id],
            ]) +
            "<p>" +
            esc(cfg.description) +
            '</p><div class="actions">' +
            agentButton("new", "New agent…", true) +
            (a.editable
              ? agentButton("edit", "Edit…") +
                agentButton("enable", cfg.enabled ? "Disable" : "Enable")
              : "") +
            agentButton("duplicate", "Duplicate") +
            agentButton("details", "Details") +
            agentButton("history", "History") +
            (a.editable && !a.builtin ? agentButton("delete", "Delete…") : "") +
            "</div>" +
            (!a.editable
              ? '<p class="muted">Edit shared definitions in Global mode or duplicate for this project.</p>'
              : "") +
            '<details class="pad"><summary>Transfer configuration</summary>' +
            label(
              "Agent JSON",
              '<input type="file" accept=".json" data-import-agent>',
              "Imports start disabled with no grants.",
            ) +
            '<div class="actions">' +
            agentButton("import", "Import") +
            agentButton("export", "Export…") +
            "</div></details></div>",
        ) +
        panel(
          "Access · " + scopeLabel(),
          "shield",
          '<div class="pad"><b>Tools granted here</b>' +
            (permitted.length
              ? agentChecks(permitted, a.grants)
              : '<p class="notice">Open a project to grant file and project tools.</p>') +
            '<p class="muted">Project and workstation policies still apply. Model requests and edits each require review. Changing grants stops active work for this agent here.</p>' +
            '<div class="actions">' +
            agentButton("grant", "Apply grants", true) +
            agentButton("clear", "Revoke all") +
            "</div><hr>" +
            "<p>Available here · " +
            esc(a.available.join(", ") || "No tools granted") +
            "</p>" +
            '<div class="actions">' +
            agentButton("test", "Limited test…") +
            agentButton("monitor", "Agent Monitor…") +
            "</div>" +
            '<p class="muted">Limited tests run one local tool without contacting a provider or changing files.</p></div>',
        ) +
        '</div><div data-builder class="spaced"></div>';
      $("[name=agent_id]", box).onchange = (e) => refresh({ id: e.target.value });
      agentClick(box, "new", () => agentBuilder(box, info, null, refresh));
      if(selectedTools["Agent Manager"]==="builder" && p===activePage){
        delete selectedTools["Agent Manager"];
        agentBuilder(box,info,null,refresh);
        $("[data-builder]",box).scrollIntoView({block:"start"});
      }
      agentClick(box, "edit", () => agentBuilder(box, info, a, refresh));
      agentClick(box, "duplicate", async () => refresh(await agentRPC("duplicate", ref)));
      agentClick(box, "details", () => modal("Agent details", resultView(a)));
      agentClick(box, "history", async () =>
        modal("Agent history", resultView(await agentRPC("history", ref))),
      );
      agentClick(box, "enable", async () =>
        refresh(await agentRPC("enable", { ...ref, enabled: !cfg.enabled })),
      );
      agentClick(box, "delete", async () => {
        if (
          await ask(
            "Delete custom agent",
            "Retire " + cfg.name + " and revoke access? Execution and audit history are kept.",
            "Retire agent",
          )
        ) {
          await agentRPC("delete", { ...ref, confirm: a.id });
          refresh(list[0]);
        }
      });
      async function grant(tools) {
        const saved = await agentRPC("grant", { ...ref, tools });
        if (state.project) state.project = await projectAction("show", { id: state.project.id });
        refresh(saved);
      }
      agentClick(box, "grant", () => grant(checkedTools($(".panel:nth-child(2)", box))));
      agentClick(box, "clear", () => grant([]));
      agentClick(box, "test", () => agentTaskForm([a], true));
      agentClick(box, "monitor", () => openPage("Agent Monitor"));
      agentClick(box, "export", async () =>
        exportFile("pascal-agent.json", await agentRPC("export", ref)),
      );
      agentClick(box, "import", async () => {
        const file = $("[data-import-agent]", box).files[0];
        if (!file || file.size > 100000) throw Error("Select an agent JSON file under 100 KB.");
        refresh(await agentRPC("import", { config: jsonValue(await file.text()) }));
      });
    })
    .catch((e) => (box.innerHTML = errorBox(e)));
}

function agentBuilder(box, info, a, refresh) {
  const cfg = a?.config || info.default;
  const b = $("[data-builder]", box);
  const kinds = [...new Set(["Tools only", ...Object.keys(info.provider_models), info.provider, cfg.provider].filter(Boolean))];
  b.innerHTML = panel(
    "Agent Builder",
    "tools",
    '<form class="pad"><div class="workgrid"><div>' +
      label("Name", inp("name", cfg.name, "text", true)) +
      label("Description", area("description", cfg.description, 2)) +
      label("Role", inp("role", cfg.role)) +
      label("Specialization", inp("specialization", cfg.specialization)) +
      label(
        "Task categories",
        inp("categories", cfg.categories.join(", ")),
        "Separate categories with commas.",
      ) +
      label(
        "System instructions",
        area("instructions", cfg.instructions, 4),
        "Keep credentials out of instructions and labels.",
      ) +
      "</div><div>" +
      label(
        "Provider",
        sel("provider", kinds, cfg.provider),
        "Configure a provider under AI Providers. Tools only records local evidence without model analysis.",
      ) +
      label("Model", inp("model", cfg.model)) +
      label(
        "Fallback model",
        inp("fallback", cfg.fallback),
        "Optional, on the same configured endpoint.",
      ) +
      label("Permission profile", sel("profile", ["Read only", "Reviewed edits"], cfg.profile)) +
      label(
        "Autonomy",
        sel("policy", ["Supervised", "Manual"], cfg.policy),
        "Autonomous mode is unavailable.",
      ) +
      label("Output", sel("output", ["Concise", "Detailed", "Checklist"], cfg.output)) +
      label(
        "Status",
        sel("enabled", ["Enabled", "Disabled"], cfg.enabled ? "Enabled" : "Disabled"),
      ) +
      "</div></div><b>Available tools</b>" +
      agentChecks(info.tools, cfg.tools) +
      "<p>After saving, select explicit grants for this scope. Updating a definition clears prior grants across all scopes.</p>" +
      '<div class="actions">' +
      agentButton("preview", "Validate and preview") +
      agentButton("save", "Save agent", true) +
      agentButton("discard", "Cancel") +
      "</div><div data-validation></div></form>",
  );
  b.scrollIntoView({ block: "start" });
  const form = $("form", b);
  form.onsubmit = (e) => e.preventDefault();
  if (a?.builtin) form.elements.role.readOnly = true;
  form.elements.provider.onchange = () => {
    form.elements.model.value =
      form.elements.provider.value === "Tools only" ? "" : info.provider_models[form.elements.provider.value] || "";
    form.elements.fallback.value = "";
  };
  function config() {
    const v = dataOf(form);
    delete v.chosen;
    return {
      ...v,
      tools: checkedTools(form),
      categories: v.categories
        .split(",")
        .map((t) => t.trim())
        .filter(Boolean),
      enabled: v.enabled === "Enabled",
    };
  }
  agentClick(b, "preview", async () => {
    $("[data-validation]", b).innerHTML = resultView(
      await agentRPC("preview", { config: config() }),
    );
  });
  agentClick(b, "discard", () => (b.innerHTML = ""));
  agentClick(b, "save", async () =>
    refresh(
      await agentRPC(a ? "save" : "create", { id: a?.id, version: a?.version, config: config() }),
    ),
  );
}

function agentTaskForm(agents, test, onAdd) {
  const allowed = (a) =>
    a.available.filter(
      (t) =>
        t !== "agent.model" &&
        (!test || !t.startsWith("security.") && !["remote.run", "project.edit", "dns.lookup", "tls.inspect", "lab.dns", "lab.interfaces", "lab.subnet", "lab.tls"].includes(t)),
    );
  const usable = agents.filter((a) => a.config.enabled && allowed(a).length);
  if (!usable.length)
    throw Error("Grant an eligible tool to an enabled agent in this scope first.");
  const box = modal(
    test ? "Limited test" : "Add assignment",
    "<form>" +
      label("Assigned agent", agentPicker(usable)) +
      "<div data-tools></div><div data-args></div><div data-context></div>" +
      (test
        ? ""
        : label("Task description", inp("description")) +
          label("Expected output", inp("expected")) +
          label(
            "Prerequisite numbers",
            inp("depends"),
            "Separate task numbers with commas. Leave blank for independent work.",
          ) +
          label("Assignment", sel("kind", ["Inspection or action", "Review"])) +
          label("Priority", inp("priority", "5", "number"), "1–10, highest runs first.") +
          label("Timeout in seconds", inp("timeout", "600", "number"))) +
      '<div class="actions">' +
      agentButton("add", test ? "Run limited test" : "Add to plan", true) +
      "</div><div data-error></div></form>",
  );
  const f = $("form", box);
  f.onsubmit = (e) => e.preventDefault();
  function tools() {
    const agent = usable.find((a) => a.id === f.elements.agent_id.value);
    $("[data-tools]", box).innerHTML = label("Registry tool", sel("tool", allowed(agent)));
    f.elements.tool.onchange = args;
    args();
  }
  function args() {
    const t = f.elements.tool.value;
    const a = usable.find((item) => item.id === f.elements.agent_id.value);
    $("[data-context]", box).innerHTML = !test && t !== "knowledge.search" && a.available.includes("knowledge.search")
      ? label("Optional knowledge query", inp("knowledge_query"), "Retrieve permitted references and include excerpts in reviewed analysis.") : "";
    if(t==="remote.run"){
      $("[data-args]",box).innerHTML=label("Machine ID",inp("machine","auto"),"Use auto to pin a permitted online worker while planning.")+
      label("Read-only operation",sel("operation",a.available.filter(x=>["system.info","files.hash","hash.text","machine.sample"].includes(x))))+
      label("Relative file, test label or sample seconds",inp("resource"));
      return;
    }
    $("[data-args]", box).innerHTML =
      toolBy(t)
        ?.fields.map((field) => fieldHtml(field, field.default))
        .join("") ?? label("Project-relative path", inp("path"));
  }
  f.elements.agent_id.onchange = tools;
  tools();
  agentClick(box, "add", async () => {
    try {
      const v = dataOf(f);
      const args = Object.fromEntries(
        $$("input,textarea,select", $("[data-args]", box)).map((el) => [el.name, el.value]),
      );
      const task = { agent_id: v.agent_id, tool: v.tool, args };
      if (test) {
        selectedObjective = await graphRPC("test", {
          title: "Limited test · " + v.tool,
          tasks: [task],
        });
        openPage("Agent Monitor");
      } else {
        onAdd({
          ...task,
          knowledge_query: v.knowledge_query || "",
          description: v.description,
          expected: v.expected,
          review: v.kind === "Review",
          priority: Number(v.priority),
          timeout: Number(v.timeout),
          depends: v.depends.trim() ? v.depends.split(",").map(Number) : [],
        });
        closeDialog();
      }
    } catch (e) {
      $("[data-error]", box).innerHTML = errorBox(e);
    }
  });
}

function monitorPage(p) {
  setPage(
    p,
    heading(
      "Agent Monitor",
      "Plan work in " +
        scopeLabel() +
        ". Inspect assignments before starting. Pausing holds new operations at the next tool boundary.",
    ) +
      '<div class="workgrid">' +
      panel(
        "New objective",
        "workflow",
        '<form class="pad" data-plan>' +
          label(
            "Technical objective",
            area("title", "", 2),
            state.project
              ? "Try “Review project structure and dependencies”."
              : "Try “Diagnose system and network” with System and Network access.",
          ) +
          label(
            "Selected resource",
            inp("path"),
            "Optional project-relative file or diagnostic hostname.",
          ) +
          label("Mode", sel("mode", ["Supervised", "Manual"])) +
          '<div class="actions">' +
          agentButton("plan", "Plan objective", true) +
          agentButton("add", "Add assignment…") +
          agentButton("manage", "Agent Manager…") +
          "</div><div data-draft></div></form>",
      ) +
      panel(
        "Objectives",
        "clock",
        '<div data-objectives class="pad">Loading…</div>',
        agentButton("refresh", "Refresh"),
      ) +
      '</div><div class="spaced" data-graph></div>',
  );
  const form = $("[data-plan]", p),
    draft = $("[data-draft]", p),
    list = $("[data-objectives]", p),
    graph = $("[data-graph]", p);
  let tasks = [],
    timer,
    last = "";
  form.onsubmit = (e) => e.preventDefault();
  function showDraft() {
    draft.innerHTML = tasks.length
      ? "<p>Custom plan · " +
        tasks.length +
        " tasks</p>" +
        resultView(tasks) +
        agentButton("undo", "Remove last")
      : "";
    agentClick(draft, "undo", () => {
      tasks.pop();
      showDraft();
    });
  }
  agentClick(p, "manage", () => openPage("Agent Manager"));
  agentClick(p, "refresh", () => refresh());
  agentClick(p, "add", async () =>
    agentTaskForm((await agentRPC("list")).agents, false, (t) => {
      tasks.push(t);
      showDraft();
    }),
  );
  agentClick(p, "plan", async () => {
    const data = dataOf(form);
    if (tasks.length) data.tasks = tasks;
    selectedObjective = await graphRPC("plan", data);
    tasks = [];
    showDraft();
    await refresh();
    graph.scrollIntoView({ block: "nearest" });
  });
  let sequence = 0;
  async function refresh() {
    clearTimeout(timer);
    const marker = ++sequence;
    try {
      const rows = await graphRPC("inspect");
      if (marker !== sequence || !p.isConnected) return;
      if (!rows.find((r) => r.id === selectedObjective)) selectedObjective = rows[0]?.id || "";
      const options = rows
        .map(
          (r) =>
            '<option value="' +
            r.id +
            '" ' +
            (r.id === selectedObjective ? "selected" : "") +
            ">" +
            esc(r.state + " · " + r.title.slice(0, 90)) +
            "</option>",
        )
        .join("");
      if (!rows.length) {
        list.innerHTML = "<p>No objectives in this scope.</p>";
        graph.innerHTML = "";
        return;
      }
      const summary =
        label("Active and recent", '<select name="objective">' + options + "</select>") +
        facts([
          ["Active", rows.filter((r) => !r.finished && r.state !== "planned").length],
          ["Awaiting start", rows.filter((r) => r.state === "planned").length],
        ]) +
        '<p class="muted">Manual agents wait for Run task. Review the exact inputs for model requests and file edits. In-flight operations may finish after cancellation.</p>';
      if (last !== summary) {
        list.innerHTML = summary;
        last = summary;
        $("select", list).onchange = (e) => {
          selectedObjective = e.target.value;
          refresh();
        };
      }
      const o = await graphRPC("inspect", { id: selectedObjective });
      if (marker !== sequence || !p.isConnected) return;
      display(o);
      if (!o.finished || rows.some((r) => !r.finished && r.state !== "planned"))
        timer = setTimeout(refresh, 1100);
    } catch (e) {
      graph.innerHTML = errorBox(e);
    }
  }
  function display(o) {
    const index = (id) => o.tasks.find((t) => t.id === id)?.position;
    const controls =
      (o.state === "planned" ? agentButton("start", "Start objective", true) : "") +
      (o.state === "running" ? agentButton("pause", "Pause") : "") +
      (!o.finished && ["paused", "interrupted"].includes(o.state)
        ? agentButton("resume", "Resume")
        : "") +
      (!o.finished ? agentButton("cancel", "Cancel objective") : "") +
      (["review", "conflict"].includes(o.state) ? agentButton("resolve", "Record decision…") : "");
    const lines = o.tasks
      .map((t) => {
        const pending = t.runs.find((r) => r.approval === "pending");
        const currentRun = t.runs.at(-1);
        const progress =
          currentRun?.total != null
            ? " · " + currentRun.progress + " / " + currentRun.total + " " + esc(currentRun.unit)
            : "";
        const ready =
          t.state === "waiting" &&
          o.state === "running" &&
          t.dependencies.every((d) => o.tasks[index(d) - 1].state === "completed");
        return (
          '<tr data-assignment="' +
          t.id +
          '"><td>' +
          t.position +
          (t.payload.review ? " · Review" : "") +
          "</td><td>" +
          esc(t.name) +
          " · v" +
          t.version +
          "<br>" +
          esc(t.tool) +
          "</td><td>" +
          esc(t.dependencies.map(index).join(", ") || "—") +
          "</td><td>" +
          esc(t.state) +
          progress +
          (t.error ? "<br>" + esc(t.error) : "") +
          '</td><td><div class="actions">' +
          agentButton("details", "Inspect") +
          (ready ? agentButton("initiate", "Run task") : "") +
          (pending ? agentButton("approve", "Review…", true) : "") +
          (t.retryable
            ? agentButton("retry", t.state === "clarification" ? "Clarify…" : "Retry")
            : "") +
          (t.retryable || t.state === "waiting" ? agentButton("reassign", "Reassign…") : "") +
          (["waiting", "running", "queued", "awaiting_approval"].includes(t.state)
            ? agentButton("stop", "Cancel task")
            : "") +
          "</div></td></tr>"
        );
      })
      .join("");
    graph.innerHTML =
      panel(
        "Objective · " + o.state,
        "workflow",
        '<div class="pad"><b>' +
          esc(o.title) +
          '</b><p class="muted">' +
          esc(o.mode) +
          " · " +
          esc(o.id) +
          '</p><div class="actions">' +
          controls +
          "</div></div>" +
          '<div class="table-wrap"><table><thead><tr><th>Task</th><th>Agent / tool</th><th>Requires</th><th>State</th><th>Controls</th></tr></thead><tbody>' +
          lines +
          "</tbody></table></div>",
      ) +
      (o.result
        ? '<div class="spaced">' +
          panel(
            "Consolidated result",
            "activity",
            '<p class="pad">' +
              o.result.completed +
              " of " +
              o.result.total +
              " tasks completed. Findings from a model are advisory. Check the execution evidence.</p>" +
              resultView(o.result),
          ) +
          "</div>"
        : "") +
      '<div class="spaced">' +
      panel(
        "Activity and delegation",
        "clock",
        gridTable(
          o.events.map((e) => ({
            time: timeOf(e.time),
            task: index(e.task) || "—",
            event: e.kind,
            detail: e.detail,
          })),
          ["time", "task", "event", "detail"],
        ),
      ) +
      "</div>";
    const update = async (action, task, extra = {}) => {
      await graphRPC(action, { id: o.id, task, ...extra });
      await refresh();
    };
    for (const key of ["start", "pause", "resume", "cancel"])
      agentClick(graph, key, () => update(key));
    agentClick(graph, "resolve", async () => {
      const answer = await askText(
        "Resolve findings",
        "Record your assessment. All original findings will be retained.",
      );
      if (answer) await update("resolve", null, { answer });
    });
    for (const t of o.tasks) {
      const row = $('[data-assignment="' + t.id + '"]', graph);
      agentClick(row, "details", () => modal("Task " + t.position + " · " + t.name, resultView(t)));
      agentClick(row, "initiate", () => update("initiate", t.id));
      agentClick(row, "stop", () => update("cancel", t.id));
      agentClick(row, "approve", async () => {
        await reviewApproval(t.runs.find((r) => r.approval === "pending").approval_id);
        await refresh();
      });
      agentClick(row, "retry", async () => {
        const answer =
          t.state === "clarification"
            ? await askText("Clarification", t.result?.analysis?.finding || "Provide more detail.")
            : "";
        if (t.state === "clarification" && !answer) return;
        await update("retry", t.id, { answer });
      });
      agentClick(row, "reassign", async () => {
        const available = (await agentRPC("list")).agents.filter(
          (a) => a.config.enabled && a.available.includes(t.tool),
        );
        if (!available.length) throw Error("Grant access to a compatible agent first.");
        const m = modal(
          "Reassign task",
          label("New assignment", agentPicker(available, t.agent_id)) +
            (t.state === "clarification" ? label("Clarification", area("answer")) : "") +
            agentButton("confirm", "Assign", true),
        );
        agentClick(m, "confirm", async () => {
          const agent_id = $("select", m).value,
            answer = $("textarea", m)?.value;
          closeDialog();
          await update("reassign", t.id, { agent_id, answer });
        });
      });
    }
  }
  refresh();
}

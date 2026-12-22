"use strict";

const infrastructureModules = {
  Dashboard: "Infrastructure Dashboard",
  Docker: "Docker Manager",
  Kubernetes: "Kubernetes Manager",
  AWS: "Cloud Infrastructure Manager",
  Servers: "Remote Server Manager",
  SSH: "SSH and Remote Access Manager",
  Database: "Database Infrastructure Manager",
  Configuration: "Infrastructure Configuration Manager",
  Deployments: "Deployment and Rollback Manager",
  Monitoring: "Logs and Monitoring Center",
};
async function infrastructurePage(page, initial) {
  const modules = infrastructureModules,
    remembered = new Map();
  const q = (s) => $(s, page),
    val = (k) => q('[name="' + k + '"]')?.value || "";
  const button = (id, label, value = "", primary = false) =>
    '<button type="button" data-infra="' +
    id +
    '" data-value="' +
    esc(value) +
    '" class="' +
    (primary ? "primary" : "") +
    '">' +
    esc(label) +
    "</button>";
  const box = (title, body, ico = "box", right = "") => panel(title, ico, kbBlock(body), right);
  const note = (t) => '<p class="note-line">' + esc(t) + "</p>";
  const bar = (html) => '<div class="dev-bar">' + html + "</div>";
  const fields = (html) => '<div class="infra-fields">' + html + "</div>";
  const code = (x) => '<pre class="infra-code">' + esc(pretty(x)) + "</pre>";
  const named = (name, list, selected, empty) =>
    kbSelect(
      name,
      list.map((x) => ({ id: x.name, name: x.name + " · " + x.provider + " / " + x.environment })),
      selected,
      empty,
    );
  const table = (names, rows) =>
    rows.length
      ? '<div class="table-wrap"><table><thead><tr>' +
        names.map((c) => "<th>" + esc(c) + "</th>").join("") +
        "</tr></thead><tbody>" +
        rows
          .map((row) => "<tr>" + row.map((x) => "<td>" + x + "</td>").join("") + "</tr>")
          .join("") +
        "</tbody></table></div>"
      : note("No matching records.");
  const shortcuts = {
    "infra.contexts": "Kubernetes",
    "infra.apply": "Deployments",
    "infra.plan": "Deployments",
    "infra.report": "Monitoring",
    "infra.evidence": "Monitoring",
    "infra.publish": "Monitoring",
    "infra.profile": "Docker",
    "infra.revoke": "SSH",
  };
  const moduleFor = (id) => (Object.hasOwn(modules, id) ? id : shortcuts[id] || "Dashboard");
  let h,
    zone = moduleFor(initial),
    profile = "Local",
    machine = "",
    environment = "",
    running = "",
    editor,
    source,
    record,
    latest = "",
    busy = false;
  const chosen = () => h.profiles.find((x) => x.name === profile);
  const dirty = () => !!editor && editor.text() !== source.editor;
  page.classList.add("infra", "dev");
  page.dirty = () => dirty() || busy;
  page.dispose = () => editor?.destroy();
  const err = (e) => {
    q("[data-infra-error]").innerHTML = errorBox(e);
    status(e.message);
  };
  setPage(
    page,
    heading("Infrastructure Workspace", scopeLabel()) +
      '<div data-infra-nav class="dev-bar dev-nav"></div><div data-live-infra role="status"></div><div data-infra-error role="alert"></div><div data-infra-body>Reading scoped records…</div><div data-infra-result></div>',
  );
  function observe(id, run) {
    running = id;
    q("[data-live-infra]").innerHTML = bar(
      "<b>" +
        esc(run.tool_id + " · " + run.state + " · " + runProgress(run)) +
        "</b>" +
        button("cancel", "Cancel execution"),
    );
  }
  const run = (op, args = {}) =>
    api("run", { id: op.includes(".") ? op : "infra." + op, args }, observe);
  async function reload() {
    h = await run("home");
    if (!chosen()) profile = "Local";
    if (!h.machines.some((x) => x.id === machine)) machine = "";
  }
  async function task(fn) {
    if (busy) return;
    busy = true;
    q("[data-infra-error]").innerHTML = "";
    try {
      await fn();
    } catch (e) {
      err(e);
    } finally {
      running = "";
      busy = false;
      q("[data-live-infra]").innerHTML = "";
    }
  }
  function closeEditor() {
    editor?.destroy();
    editor = null;
    source = null;
  }
  async function navigate(dest, refresh = false) {
    if (dirty() && !(await ask("Unsaved configuration", "Discard the current edits?", "Discard")))
      return;
    closeEditor();
    if (refresh) await reload();
    zone = dest;
    record = null;
    q("[data-infra-result]").innerHTML = "";
    render();
  }
  page.selectTool = (id) => task(() => navigate(moduleFor(id), true));
  page.reloadWorkbench = () => task(() => navigate(zone, true));

  function registry() {
    const rows = Object.entries(h.providers).map(([id, p]) => [
      button("zone", id, id === "Workstation" ? "Servers" : id),
      p.installed ? "Detected" : "Unavailable",
      esc(h.profiles.filter((x) => x.provider === id).length),
      esc(p.authentication),
      esc(Object.keys(p.inspect).length + " reads / " + Object.keys(p.plan).length + " changes"),
    ]);
    return box(
      "Provider capabilities",
      table(["Provider", "Client", "Profiles", "Access required", "Supported"], rows) +
        note(
          "A detected client or registered profile is not proof of access. Samples reflect the indicated time only. Each live request checks permissions.",
        ),
      "plug",
    );
  }
  function dashboard() {
    const environments = [...new Set(h.profiles.map((x) => x.environment))];
    return (
      bar(
        button("sample", "Sample local health", "", true) +
          button("refresh", "Refresh records") +
          goBtn("Machine Manager") +
          goBtn("Network Laboratory") +
          goBtn("Security Laboratory") +
          goBtn("Development Workbench"),
      ) +
      fields(
        label(
          "Environment",
          sel("environment", ["", ...environments], environment),
          "Blank includes all environments",
        ) +
          label("Group", sel("group", ["Provider", "Environment"])) +
          label("Search profiles and resources", inp("search")),
      ) +
      (h.active.length
        ? box(
            "Active changes and recovery",
            gridTable(h.active, ["run_id", "tool_id", "state", "progress", "total"]),
            "clock",
            goBtn("Execution History"),
          )
        : "") +
      "<div data-resources></div>" +
      registry() +
      remote(false) +
      historyControls(false)
    );
  }
  function resources() {
    if (!q("[data-resources]")) return;
    const profiles = h.profiles.filter((x) => !environment || x.environment === environment);
    const key = val("group").toLowerCase();
    const list = profiles
      .sort((a, b) => a[key].localeCompare(b[key]))
      .map((x) => {
        const samples = h.history.filter((r) => r.profile === x.name && r.revision === x.revision);
        const latest = samples.find(
          (r) =>
            (r.kind === "inspect" || r.kind === "apply") &&
            ![
              "Database log",
              "Open configuration",
              "Application log",
              "Environment names",
              "Project configurations",
            ].includes(r.operation),
        );
        const available = h.providers[x.provider].installed;
        return { x, latest, available, samples };
      })
      .filter((t) => matches(t));
    const active = list.map(({ x, latest, available, samples }) => [
      button("connect", x.name, x.name),
      esc(x.provider),
      esc(x.environment),
      !available
        ? "Missing client"
        : !latest
          ? "Configured · untested"
          : latest.outcome === "completed"
            ? (x.provider === "Workstation"
                ? "Sampled "
                : x.provider === "Docker"
                  ? "Engine responded "
                  : "Verified response ") + esc(kbDate(latest.time))
            : esc(latest.outcome + " · " + kbDate(latest.time)),
      latest ? button("report", latest.operation, latest.run) : "—",
      esc(samples.filter((r) => r.outcome === "failed" || r.outcome === "unconfirmed").length),
    ]);
    const counts = list.flatMap(({ x, samples }) => {
      const seen = new Set();
      return samples
        .filter(
          (s) =>
            s.sample &&
            s.outcome === "completed" &&
            !seen.has(s.operation) &&
            seen.add(s.operation),
        )
        .map((s) => [
          esc(x.name),
          button("report", s.operation, s.run),
          esc(s.sample),
          esc(kbDate(s.time)),
        ]);
    });
    q("[data-resources]").innerHTML =
      box(
        "Configured targets · " + h.machine,
        table(
          ["Profile", "Provider", "Environment", "Last observation", "Details", "Warnings"],
          active,
        ) +
          note(
            "Network policy " +
              (h.network ? "enabled" : "disabled") +
              " · changes " +
              (h.modifications ? "require review" : "disabled") +
              " · provider authorization checked on request.",
          ),
        "network",
      ) +
      (counts.length
        ? box(
            "Latest resource samples",
            table(["Source", "Inspect", "Sample", "Collected"], counts),
            "activity",
          )
        : "");
  }
  function remote(show) {
    const machines = h.machines.filter((x) => !machine || x.id === machine);
    const selector = kbSelect(
      "machine",
      h.machines.map((x) => ({ id: x.id, name: x.label })),
      machine,
      "All registered machines",
    );
    const rows = machines.map((x) => [
      esc(x.label),
      esc(x.caps?.os),
      esc(x.status),
      esc(kbDate(x.seen)),
      esc((x.usable || []).join(", ") || "No grants"),
      ["system.info", "machine.sample"]
        .filter((op) => x.usable.includes(op) && x.status === "connected")
        .map((op) => button("remote", op, x.id + "|" + op))
        .join(""),
    ]);
    return box(
      "Remote machines",
      bar(
        goBtn("Machine Manager") + goBtn("Remote Worker Monitor") + button("refresh", "Refresh"),
      ) +
        label("Machine", selector) +
        table(
          ["Name", "OS", "mTLS worker", "Last contact", "Granted capabilities", "Inspect"],
          rows,
        ) +
        (show
          ? machines
              .map(
                (x) =>
                  "<details><summary>" +
                  esc(x.label + " · " + x.id) +
                  "</summary>" +
                  code(x) +
                  code(h.remote_operations.filter((r) => r.machine === x.id)) +
                  "</details>",
              )
              .join("")
          : "") +
        note(
          "Remote operations use the enrolled worker and current grants. Services, processes and network interfaces below are local only.",
        ),
      "monitor",
    );
  }

  function manage(kind) {
    const spec = h.providers[kind];
    const available = h.profiles.filter((x) => x.provider === kind);
    if (chosen()?.provider !== kind)
      profile =
        available.find((x) => x.name === remembered.get(kind))?.name || available[0]?.name || "";
    if (profile) remembered.set(kind, profile);
    const p = chosen();
    const controls = Object.entries(spec.fields)
      .map(([k, title]) =>
        label(
          title,
          k === "database"
            ? sel("ref_" + k, h.databases)
            : inp("ref_" + k, k === "port" ? "22" : ""),
        ),
      )
      .join("");
    return box(
      kind + " connections",
      note(
        spec.authentication + " · " + (spec.installed ? "Client detected" : "Client unavailable"),
      ) +
        (kind === "Kubernetes"
          ? bar(
              button("contexts", "Read context names") +
                note(
                  "Select a registered context and namespace below. The global context is unchanged.",
                ),
            )
          : "") +
        (kind === "Database"
          ? bar(goBtn("Development Workbench", "Profiles, vault and reviewed SQL"))
          : "") +
        (kind === "SSH"
          ? note(
              "Verify both SHA256 fingerprints independently. Load the selected identity in your SSH agent. Only pinned public-key sessions are supported.",
            )
          : "") +
        (p
          ? fields(
              label("Active profile", named("profile", available, profile)) +
                label("Active target", code(p.settings)),
            ) + bar(button("revoke", "Revoke profile", p.name))
          : "") +
        "<details " +
        (!p ? "open" : "") +
        "><summary>Register a profile</summary>" +
        fields(
          label("New profile name", inp("newName")) +
            label("Environment", inp("envName")) +
            controls,
        ) +
        bar(button("register", "Review registration", kind, true)) +
        "</details>",
      "network",
      button("refresh", "Refresh"),
    );
  }
  function operations(provider, mode) {
    const spec = h.providers[provider];
    let list = { ...spec.inspect, ...spec.plan };
    if (mode === "server")
      list = Object.fromEntries(
        Object.entries(spec.inspect).filter(([k]) =>
          ["Health", "Services", "Processes", "Network interfaces"].includes(k),
        ),
      );
    if (mode === "config")
      list = Object.fromEntries(
        [
          "Open configuration",
          "Project configurations",
          "Environment names",
          "Application log",
        ].map((k) => [k, spec.inspect[k]]),
      );
    if (mode === "deploy")
      list = Object.fromEntries(
        Object.entries(spec.plan).filter(([k]) => k !== "Save configuration"),
      );
    if (mode === "monitor") list = spec.inspect;
    if (!Object.keys(list).length)
      return note(
        "Choose a supported provider profile. Use Configuration to change a project file.",
      );
    return box(
      "Operations · " + profile,
      fields(
        label("Operation", sel("action", Object.keys(list))) +
          '<div data-arguments class="infra-args"></div>',
      ) + "<div data-execute></div><div data-configuration></div>",
      "workflow",
    );
  }
  function operationFields() {
    if (!q("[data-arguments]") || !chosen()) return;
    const p = chosen(),
      s = h.providers[p.provider],
      a = val("action");
    const write = Object.hasOwn(s.plan, a);
    const args = (s.plan[a] ?? s.inspect[a] ?? "").split("|");
    q("[data-arguments]").innerHTML = args
      .map((title, i) => (title ? label(title, inp(["resource", "option", "file"][i])) : ""))
      .join("");
    q("[data-execute]").innerHTML = bar(
      button("execute", write ? "Preview change" : "Inspect", write ? "plan" : "inspect", true) +
        (p.provider === "AWS"
          ? note(
              "Active account " +
                p.settings.account +
                " · " +
                p.settings.region +
                " · requests may incur charges.",
            )
          : "") +
        (write ? note("Preflight only. Applying requires a second exact review.") : ""),
    );
  }
  function historyControls(monitor) {
    return box(
      zone === "Deployments" ? "Deployment history" : "Operations and samples",
      fields(
        (monitor ? label("Search resource or operation", inp("search")) : "") +
          label(
            "Collected within",
            sel("range", ["All retained", "1 hour", "24 hours", "7 days"]),
          ) +
          label(
            "Outcome",
            sel("outcome", [
              "All",
              "completed",
              "review",
              "failed",
              "cancelled",
              "timeout",
              "unconfirmed",
            ]),
          ) +
          label("Source", named("source", h.profiles, "", "All profiles")),
      ) + "<div data-records></div>",
      "clock",
      goBtn("Execution History"),
    );
  }
  function matches(x) {
    return JSON.stringify(x).toLowerCase().includes(val("search").toLowerCase());
  }
  function history() {
    if (!q("[data-records]")) return;
    const range = { "1 hour": 3600, "24 hours": 86400, "7 days": 604800 }[val("range")] || Infinity;
    const rows = h.history.filter(
      (r) =>
        (zone !== "Deployments" || r.kind !== "inspect") &&
        (!val("source") || val("source") === r.profile) &&
        (zone !== "Dashboard" || !environment || r.environment === environment) &&
        Date.now() / 1000 - r.time <= range &&
        (val("outcome") === "All" || val("outcome") === r.outcome) &&
        matches(r),
    );
    q("[data-records]").innerHTML = table(
      ["Collected", "Source", "Operation", "Resource", "Status", "Review"],
      rows.map((r) => [
        esc(kbDate(r.time)),
        esc(r.profile + " / " + r.environment),
        esc(r.kind + " · " + r.operation),
        esc(r.resource || r.file || r.provider),
        esc(r.consumed ? "used" : r.outcome),
        button("report", "Details", r.run),
      ]),
    );
  }
  function render() {
    q("[data-infra-nav]").innerHTML = Object.entries(modules)
      .map(([k, v]) => button("zone", v, k, k === zone))
      .join("");
    let body = "";
    if (zone === "Dashboard") body = dashboard();
    else if (zone === "Servers") {
      profile = "Local";
      body = remote(true) + operations("Workstation", "server");
    } else if (zone === "Configuration") {
      profile = "Local";
      body =
        bar(goBtn("Projects") + goBtn("Development Workbench", "Create files or inspect source")) +
        note(
          "Open an existing project file to validate, edit and review a change. Sensitive content is withheld.",
        ) +
        operations("Workstation", "config");
    } else if (["Deployments", "Monitoring"].includes(zone)) {
      if (!chosen()) profile = "Local";
      body =
        box(
          "Target",
          fields(
            label("Profile and environment", named("profile", h.profiles, profile)) +
              label("Endpoint", code(chosen().settings)),
          ) +
            (zone === "Deployments"
              ? note(
                  "Choose a Docker, Kubernetes or AWS profile for supported changes. Workers have no deployment grant.",
                )
              : ""),
          "network",
          button("refresh", "Refresh records"),
        ) +
        operations(chosen().provider, zone === "Monitoring" ? "monitor" : "deploy") +
        historyControls(true);
      if (zone === "Monitoring") body += remote(false);
    } else {
      body = manage(zone);
      if (chosen()) body += operations(zone) + historyControls(true);
    }
    q("[data-infra-body]").innerHTML = body;
    resources();
    history();
    operationFields();
  }

  function editorView(row) {
    closeEditor();
    source = row;
    const host = q("[data-configuration]");
    host.innerHTML =
      note(row.file + " · " + row.data.validation) +
      '<div class="dev-source" data-infra-editor></div>' +
      bar(button("preview", "Preview changes", "", true) + button("discard", "Close editor"));
    editor = PascalEditor.create(
      q("[data-infra-editor]"),
      row.editor,
      row.data.format,
      {},
      () => {},
      () => task(preview),
    );
  }
  async function preview() {
    if (!dirty()) throw Error("No configuration changes.");
    latest = editor.text();
    await execute("plan", {
      profile: "Local",
      action: "Save configuration",
      file: source.file,
      text: editor.text(),
      baseline: source.artifact,
    });
  }
  function lines() {
    const text = pretty(record.data || {});
    const level = val("severity").toLowerCase(),
      needle = val("needle").toLowerCase();
    const selected = text
      .split("\n")
      .filter(
        (line) =>
          line.toLowerCase().includes(needle) &&
          (level === "all" || line.toLowerCase().includes(level)),
      );
    q("[data-output]").textContent = selected.join("\n") || "No matching lines.";
  }
  function show(row) {
    record = row;
    const out = q("[data-infra-result]");
    const meta = { ...row };
    delete meta.editor;
    delete meta.data;
    delete meta.rollback;
    const extras = row.run
      ? bar(
          button("export", "Export report") +
            button("compare", "Compare previous") +
            button("share", "Knowledge and agents"),
        )
      : "";
    const review =
      row.kind === "plan" &&
      !row.consumed &&
      row.outcome === "review" &&
      row.expires > Date.now() / 1000;
    const action = review
      ? note("Expires " + kbDate(row.expires) + " · Type exactly " + row.confirmation) +
        fields(label("Exact confirmation", inp("confirm"))) +
        bar(button("apply", "Review and apply", row.run, true))
      : "";
    out.innerHTML = box(
      row.operation || "Provider response",
      note(row.target || "") +
        (row.impact ? "<p><b>" + esc(row.impact) + "</b></p>" : "") +
        (row.failure ? note(row.failure) : "") +
        (row.data?.diff ? code(row.data.diff) : "") +
        (row.run ? note(kbDate(row.time) + " · " + row.outcome + " · " + row.run) : "") +
        fields(
          label("Find in sample", inp("needle")) +
            label(
              "Severity contains",
              sel("severity", ["All", "Error", "Warn", "Info", "Debug", "Fatal"]),
            ),
        ) +
        '<pre data-output class="infra-code"></pre>' +
        (row.run
          ? "<details><summary>Target, artifact and execution details</summary>" +
            code(meta) +
            "</details>"
          : "") +
        action +
        (row.rollback ? bar(button("rollback", "Plan rollback", row.run)) : "") +
        extras +
        "<div data-extra></div>",
      "activity",
    );
    lines();
    if (page.isConnected) out.scrollIntoView({ block: "nearest" });
  }
  async function execute(op, args) {
    const row = await run(op, args);
    await reload();
    if (row.editor !== undefined) {
      editorView(row);
      q("[data-infra-result]").innerHTML = "";
      return;
    }
    if (op === "apply" && row.operation === "Save configuration" && source?.file === row.file) {
      if (editor.text() !== latest) {
        source.editor = latest;
        source.artifact = row.data.sha256;
        show(row);
        return;
      }
      closeEditor();
      q("[data-configuration]").innerHTML = "";
    }
    history();
    resources();
    show(row);
  }
  async function share() {
    const own = (await knowledgeRPC("home")).collections.filter((k) => !k.shared);
    const people = (await agentRPC("list")).agents.filter(
      (a) => a.config.enabled && a.available.includes("infra.evidence"),
    );
    q("[data-extra]").innerHTML =
      note(
        "Knowledge receives operation metadata only. Supervised agent proposals use the selected sanitized report. Check the sample before sharing.",
      ) +
      fields(
        label(
          "Knowledge collection",
          kbSelect("collection", own, "", "Choose a local collection"),
        ) +
          label(
            "Explicitly granted agent",
            kbSelect(
              "agent",
              people.map((a) => ({ id: a.id, name: a.config.name })),
              "",
              "Choose agent",
            ),
          ) +
          label(
            "Analysis request",
            inp("goal", "Investigate this sample and propose safe next steps."),
          ),
      ) +
      bar(
        button("publish", "Publish metadata") +
          button("proposal", "Plan supervised analysis") +
          goBtn("Agent Manager") +
          goBtn("Collections"),
      );
  }
  async function click(id, value) {
    switch (id) {
      case "zone":
        return navigate(value, true);
      case "refresh":
        return navigate(zone, true);
      case "connect":
        profile = value;
        return navigate(chosen().provider === "Workstation" ? "Servers" : chosen().provider);
      case "register": {
        const settings = Object.fromEntries(
          Object.keys(h.providers[value].fields).map((k) => [k, val("ref_" + k)]),
        );
        const p = await run("profile", {
          provider: value,
          name: val("newName"),
          environment: val("envName"),
          settings: JSON.stringify(settings),
        });
        profile = p.name;
        return navigate(zone, true);
      }
      case "revoke":
        await run("revoke", { name: value, revision: chosen().revision });
        return navigate(zone, true);
      case "contexts":
        return show({ operation: "Kubernetes contexts", data: await run("contexts") });
      case "sample":
        return execute("inspect", { action: "Health", profile: "Local" });
      case "remote": {
        const [id, operation] = value.split("|");
        return show({
          operation,
          data: await run("remote.run", {
            machine: id,
            operation,
            resource: operation === "machine.sample" ? "1" : "",
          }),
        });
      }
      case "execute":
        if (editor) throw Error("Close the current configuration editor first.");
        return execute(value, {
          profile,
          action: val("action"),
          resource: val("resource"),
          option: val("option"),
          file: val("file"),
          revision: chosen().revision,
        });
      case "preview":
        return preview();
      case "discard":
        if (
          dirty() &&
          !(await ask("Unsaved configuration", "Discard the current edits?", "Discard"))
        )
          return;
        closeEditor();
        q("[data-configuration]").innerHTML = "";
        q("[data-infra-result]").innerHTML = "";
        return;
      case "report":
        return show(await run("report", { report: value }));
      case "apply":
        if (editor && record.operation === "Save configuration" && latest !== editor.text())
          throw Error("Configuration changed. Preview again.");
        return execute("apply", { report: value, confirm: val("confirm") });
      case "rollback":
        return execute("plan", { ...record.rollback, origin: value });
      case "export":
        return exportFile("infrastructure-" + record.run + ".json", record);
      case "compare": {
        const prev = h.history.find(
          (x) =>
            x.time < record.time &&
            x.revision === record.revision &&
            x.operation === record.operation &&
            x.resource === record.resource &&
            x.file === record.file &&
            x.kind === record.kind,
        );
        if (!prev) throw Error("No earlier matching observation.");
        const earlier = await run("report", { report: prev.run });
        q("[data-extra]").innerHTML =
          note("Previous · " + kbDate(prev.time) + " · " + prev.run) +
          code(earlier.data || earlier.failure);
        return;
      }
      case "share":
        return share();
      case "publish":
        await run("publish", { report: record.run, collection: val("collection") });
        q("[data-extra]").innerHTML = note("Indexed metadata in the selected collection.");
        return;
      case "proposal":
        selectedObjective = await graphRPC("plan", {
          title: val("goal"),
          mode: "Supervised",
          tasks: [
            {
              agent_id: val("agent"),
              tool: "infra.evidence",
              args: { report: record.run },
              description: val("goal"),
              expected: "Recommendations only, with supporting evidence",
              knowledge_query: "",
            },
          ],
        });
        return openPage("Agent Monitor");
    }
  }
  page.addEventListener("click", (e) => {
    const b = e.target.closest("[data-infra]");
    if (!b) return;
    if (b.dataset.infra === "cancel") {
      if (running) api("run_cancel", { run_id: running }).catch(err);
      return;
    }
    task(() => click(b.dataset.infra, b.dataset.value));
  });
  page.addEventListener("change", (e) => {
    const k = e.target.name;
    if (busy) {
      if (k === "profile") e.target.value = profile;
      return;
    }
    if (k === "profile") {
      profile = e.target.value;
      remembered.set(chosen().provider, profile);
      record = null;
      q("[data-infra-result]").innerHTML = "";
      render();
    }
    if (k === "action") operationFields();
    if (k === "machine") {
      machine = e.target.value;
      render();
    }
    if (k === "environment") environment = e.target.value;
    if (k === "severity") lines();
    resources();
    history();
  });
  page.addEventListener("input", (e) => {
    if (e.target.name === "search") {
      resources();
      history();
    }
    if (e.target.name === "needle") lines();
  });
  await task(async () => {
    await reload();
    render();
  });
}

"use strict";

const knowledgeRPC = (action, data = {}) => api("knowledge", { ...data, action });
const knowledgeRun = (id, args = {}) => api("run", { id: "knowledge." + id, args });
const kbDate = (stamp) => (stamp ? stampOf(stamp) : "Never");
const kbButton = (op, label, id = "", primary = false) =>
  '<button type="button" data-kb="' +
  esc(op) +
  '" data-id="' +
  esc(id) +
  '"' +
  (primary ? ' class="primary"' : "") +
  ">" +
  esc(label) +
  "</button>";
const kbActions = (body) => '<div class="actions">' + body + "</div>";
const kbBlock = (body) => '<div class="pad">' + body + "</div>";
const kbSelect = (name, list, id = "", empty = "") =>
  '<select name="' +
  esc(name) +
  '">' +
  (empty ? '<option value="">' + esc(empty) + "</option>" : "") +
  list
    .map(
      (x) =>
        '<option value="' +
        esc(x.id) +
        '" ' +
        (id === x.id ? "selected" : "") +
        ">" +
        esc(x.name) +
        "</option>",
    )
    .join("") +
  "</select>";
const kbCheck = (key, title, on, value = "yes") =>
  '<label><input type="checkbox" style="width:auto" name="' +
  esc(key) +
  '" value="' +
  esc(value) +
  '" ' +
  (on ? "checked" : "") +
  "> " +
  esc(title) +
  "</label>";
const kbForm = (title, body, button, submit) => {
  const m = modal(
    title,
    "<form>" +
      body +
      "<div data-kb-error></div>" +
      kbActions('<button class="primary">' + esc(button) + "</button>") +
      "</form>",
  );
  const f = $("form", m);
  f.onsubmit = async (e) => {
    e.preventDefault();
    const save = $("button.primary", f);
    save.disabled = true;
    try {
      await submit(dataOf(f), new FormData(f));
      closeDialog();
    } catch (err) {
      $("[data-kb-error]", f).innerHTML = errorBox(err);
    } finally {
      save.disabled = false;
    }
  };
  return f;
};
async function knowledgePage(p, name) {
  const title = heading(name, scopeLabel() + " · Local knowledge and memory");
  setPage(p, title + '<p class="pad">Reading the local index…</p>');
  try {
    const h = await knowledgeRPC("home");
    const own = h.collections.filter((k) => !k.shared);
    const active = h.embedding.find((x) => x.active),
      selected = h.embedding.find((x) => x.selected);
    const memory = name === "Memory Manager" ? await knowledgeRPC("memories") : [];
    const scope = state.project ? "Project" : "Global";
    const owners = async () => {
      const agents = (await agentRPC("list")).agents.map((a) => ({
        id: a.id,
        name: a.config.name + " · " + a.id.slice(0, 6),
      }));
      const projects = state.project ? [] : (await api("project_list")).filter((x) => !x.archived);
      return { agents, projects };
    };
    const shares = (lists, v) =>
      "<details><summary>Access and sharing</summary><p>Agents also need an explicit knowledge.search grant here. Project sharing makes Global items readable in each selected project.</p>" +
      ["agents", "projects"]
        .map((k) =>
          lists[k].length
            ? "<strong>" +
              (k === "agents" ? "Permitted agents" : "Projects") +
              "</strong>" +
              kbActions(
                lists[k].map((a) => kbCheck(k, a.name, (v[k] || []).includes(a.id), a.id)).join(""),
              )
            : "",
        )
        .join("") +
      "</details>";
    const grants = (f) => ({ agents: f.getAll("agents"), projects: f.getAll("projects") });
    const refresh = () => {
      if (p === activePage) redraw(name);
    };
    const collections = () =>
      h.collections
        .map((k) =>
          kbBlock(
            "<strong>" +
              esc(k.name) +
              "</strong> · " +
              esc(k.kind) +
              (k.shared ? " · shared from Global" : " · priority " + k.priority) +
              "<p>" +
              esc(k.description) +
              "</p>" +
              kbActions(
                kbButton("find", "Search", k.id) +
                  (k.shared
                    ? ""
                    : kbButton("contents", "Contents", k.id) +
                      kbButton("collection", "Edit access and details", k.id) +
                      kbButton("metadata", "Export metadata", k.id)),
              ),
          ),
        )
        .join("") || kbBlock("Create a collection before registering sources.");
    const sourceCard = (s) =>
      kbBlock(
        "<strong>" +
          esc(s.name) +
          "</strong> · " +
          esc(s.kind) +
          " · " +
          esc(own.find((k) => k.id === s.collection)?.name) +
          facts([
            ["Status", s.status + (s.paused ? " · paused" : "")],
            ["Last sync", kbDate(s.synced)],
            ["Schedule", s.interval ? "Every " + s.interval + " s" : "Manual"],
            ["Index", s.documents + " files · " + s.chunks + " chunks · v" + s.version],
          ]) +
          (s.error ? '<p class="notice">' + esc(s.error) + "</p>" : "") +
          kbActions(
            kbButton("inspect", "Inspect", s.id) +
              (s.run
                ? goBtn("Execution History")
                : (s.paused
                    ? ""
                    : kbButton("sync", "Synchronize", s.id, true) +
                      kbButton("rebuild", "Reprocess", s.id)) +
                  kbButton("source", "Configure", s.id) +
                  kbButton("pause", s.paused ? "Resume" : "Pause", s.id) +
                  kbButton("remove", "Remove", s.id)),
          ),
      );
    const sources = (list) => list.map(sourceCard).join("") || kbBlock("No registered sources.");
    const memories = () =>
      memory
        .map((m) =>
          kbBlock(
            "<strong>" +
              esc(m.subject) +
              "</strong> · " +
              esc(m.scope) +
              " · " +
              esc(m.category) +
              " · " +
              esc(m.status) +
              (m.expired ? " · expired" : "") +
              " · " +
              esc(m.reliability) +
              " · v" +
              m.version +
              "<p>" +
              esc(m.content) +
              "</p>" +
              facts([
                ["Source", m.provenance],
                ["Reason", m.reason || "—"],
                ["Agent", m.agent || "—"],
                ["Potential conflicts", m.conflicts.join(", ") || "None"],
              ]) +
              kbActions(
                (m.status === "pending"
                  ? kbButton("accept", "Review suggestion", m.id, true)
                  : kbButton("toggle", m.status === "active" ? "Disable" : "Enable", m.id)) +
                  kbButton("memory", "Edit", m.id) +
                  kbButton("versions", "Versions", m.id) +
                  kbButton("export", "Export", m.id) +
                  kbButton("forget", "Delete", m.id),
              ),
          ),
        )
        .join("") || kbBlock("No saved memories or pending suggestions here.");
    const embedding = () =>
      panel(
        "Embedding provider",
        "database",
        kbBlock(
          (active
            ? "Active model · " +
              esc(active.model) +
              " / " +
              esc(active.version) +
              " · " +
              active.vectors +
              " vectors · " +
              active.dimension +
              " dimensions"
            : "Semantic and hybrid search unavailable until a vector index is built.") +
            (selected
              ? "<p>Selected for next build · " +
                esc(selected.endpoint) +
                " · " +
                esc(selected.model) +
                " / " +
                esc(selected.version) +
                "</p>"
              : "") +
            "<p>A reviewed build sends all indexed text and active memories owned by this scope, including agent entries. Rebuild after changes. Semantic queries send the search text.</p>" +
            kbActions(
              kbButton("provider", "Configure…") +
                (selected
                  ? kbButton("embed", "Review vector build…") + kbButton("disconnect", "Disconnect")
                  : ""),
            ),
        ),
      );
    let body;
    if (name === "Knowledge Home") {
      body =
        '<div class="workgrid">' +
        panel(
          "Local index",
          "database",
          kbBlock(
            facts([
              ["Collections", h.collections.length],
              ["Sources", h.sources.length],
              ["Documents", h.stats.documents],
              ["Source bytes", h.stats.bytes],
              ["Text chunks", h.stats.chunks],
              ["Active memories", h.stats.active_memories],
            ]) + kbActions(kbButton("check", "Check index") + goBtn("Execution History")),
          ),
        ) +
        panel("Recent sources", "clock", sources(h.sources.slice(0, 4))) +
        "</div>" +
        panel("Collections", "folder", collections()) +
        panel(
          "Retrieval history",
          "clock",
          gridTable(
            h.history.map((v) => ({ ...v, stamp: kbDate(v.stamp) })),
            ["stamp", "mode", "agent", "task", "run", "refs"],
          ),
        );
    } else if (name === "Collections") {
      body = panel(
        "Collections",
        "folder",
        kbBlock(kbButton("collection", "New collection…", "", true)) + collections(),
      );
    } else if (name === "Knowledge Sources") {
      body = panel(
        "Registered sources",
        "folder",
        kbBlock(
          (own.length
            ? kbButton("source", "Add source…", "", true)
            : goBtn("Collections", "Create a collection…")) +
            " Local sources are read only when synchronized. Use Execution History to monitor or cancel." +
            kbActions(goBtn("Execution History")),
        ) + sources(h.sources),
      );
    } else if (name === "Memory Manager") {
      body = panel(
        "Memories and suggestions",
        "database",
        kbBlock(
          kbButton("memory", "New memory…", "", true) +
            " Review proposed lessons before they become searchable.",
        ) + memories(),
      );
    } else {
      body =
        panel(
          "Search authorized sources and memory",
          "search",
          '<form class="pad" data-kb-search>' +
            label(
              "Search terms",
              inp("text", "", "text", true),
              "Use double quotes for an exact phrase.",
            ) +
            '<div class="workgrid">' +
            label("Mode", sel("mode", active ? ["Keyword", "Semantic", "Hybrid"] : ["Keyword"])) +
            label(
              "Collection",
              kbSelect("collection", h.collections, "", "All permitted collections and memory"),
            ) +
            "</div>" +
            "<details><summary>Filters and context limits</summary>" +
            label("Source", kbSelect("source", h.sources, "", "All sources")) +
            label("Path contains", inp("path")) +
            label("Section contains", inp("section")) +
            label("File extension or memory category", inp("format")) +
            label("Results", inp("limit", "10", "number")) +
            label("Excerpt budget in characters", inp("budget", "6000", "number")) +
            "</details>" +
            kbActions('<button class="primary">Search</button>') +
            '</form><div class="pad" data-hits></div>',
        ) + embedding();
    }
    setPage(
      p,
      title +
        kbActions(
          NAV.Knowledge.filter((n) => n !== name)
            .map((n) => goBtn(n))
            .join("") + kbButton("refresh", "Refresh"),
        ) +
        body,
    );
    const search = $("[data-kb-search]", p);
    if (search) {
      const selectedCollection = p.dataset.filter;
      if (selectedCollection) search.elements.collection.value = selectedCollection;
      search.onsubmit = async (e) => {
        e.preventDefault();
        const { mode, ...args } = dataOf(search);
        const hits = $("[data-hits]", p);
        hits.textContent = "Searching…";
        try {
          const result = await (mode === "Keyword"
            ? knowledgeRun("search", args)
            : knowledgeRun("semantic", { ...args, mode }));
          const highlight = (text) =>
            text
              .split(/(\s+)/)
              .map((v) =>
                v.trim() &&
                args.text
                  .toLowerCase()
                  .split(/[\s"]+/)
                  .includes(v.toLowerCase())
                  ? "<mark>" + esc(v) + "</mark>"
                  : esc(v),
              )
              .join("");
          hits.innerHTML =
            result.results
              .map((hit) => {
                const r = hit.reference;
                return panel(
                  hit.title,
                  "folder",
                  kbBlock(
                    "<p>" +
                      esc(hit.collection) +
                      " · " +
                      esc(hit.format) +
                      " · " +
                      esc(hit.reason) +
                      " · " +
                      hit.score +
                      "</p><pre>" +
                      highlight(hit.excerpt) +
                      "</pre>" +
                      facts([
                        ["Reference", r.path || r.memory],
                        ["Section", r.section || "—"],
                        ["Page", r.page || "—"],
                        ["Offset", r.offset],
                        ["Version", r.version],
                      ]) +
                      "<details><summary>Citation</summary>" +
                      resultView(r) +
                      "</details>",
                  ),
                );
              })
              .join("") || esc(result.message);
        } catch (err) {
          hits.innerHTML = errorBox(err);
        }
      };
    }
    async function operation(op, id) {
      const k = own.find((x) => x.id === id),
        s = h.sources.find((x) => x.id === id),
        m = memory.find((x) => x.id === id);
      const edit = { id, revision: s?.revision },
        rev = { id, version: m?.version };
      switch (op) {
        case "refresh":
          return refresh();
        case "check":
          return modal("Index consistency", resultView(await knowledgeRPC("check")));
        case "find":
          openPage("Knowledge Search");
          activePage.dataset.filter = id;
          return;
        case "contents":
          return modal(
            k.name,
            gridTable(
              h.sources.filter((v) => v.collection === id),
              ["name", "kind", "location", "status", "version", "chunks"],
            ),
          );
        case "metadata":
          return exportFile("collection.json", await knowledgeRPC("export", { id }));
        case "collection": {
          const lists = await owners();
          return kbForm(
            k ? "Edit collection" : "New collection",
            label("Name", inp("name", k?.name, "text", true)) +
              label(
                "Type",
                sel("kind", k ? [k.kind] : [scope, "Custom", "Agent"]),
                "For Agent, select exactly one permanent agent under access.",
              ) +
              label("Description", area("description", k?.description, 3)) +
              label("Priority (1–5)", inp("priority", k?.priority || 3, "number")) +
              shares(lists, k || {}),
            "Save collection",
            async (v, f) => {
              await knowledgeRPC("collection", { ...v, id, revision: k?.revision, ...grants(f) });
              refresh();
            },
          );
        }
        case "inspect": {
          const x = await knowledgeRPC("inspect", { id });
          const { documents, errors, sync, ...meta } = x;
          return modal(
            "Source details",
            resultView(meta) +
              "<h3>Issues</h3>" +
              gridTable(errors, ["path", "status", "reason"]) +
              "<h3>Synchronization</h3>" +
              gridTable(
                sync.map((j) => ({ ...j, started: kbDate(j.started) })),
                ["started", "status", "changed", "retained", "removed", "run"],
              ) +
              "<h3>Documents</h3>" +
              gridTable(documents, ["path", "mime", "size", "version", "digest"]),
          );
        }
        case "source": {
          const o = s?.options || h.defaults;
          const kinds = state.project
            ? ["Project", "Directory", "File", "Git", "URL"]
            : ["File", "Directory", "URL"];
          const limits = {
            size: "Chunk characters",
            overlap: "Overlap",
            max_files: "File limit",
            max_mb: "MiB per file",
            depth: "Recursion depth",
          };
          const form = kbForm(
            s ? "Configure source" : "Add source",
            label(
              "Display name",
              inp("name", s?.name),
              "Leave blank to use the file or host name.",
            ) +
              (s
                ? facts([
                    ["Location", s.location],
                    ["Version", s.version],
                  ]) +
                  label(
                    "Sync interval in seconds",
                    inp("interval", s.interval, "number"),
                    "0 for manual. Local schedules start at 300 seconds.",
                  )
                : label("Collection", kbSelect("collection", own)) +
                  label("Source type", sel("kind", kinds)) +
                  label(
                    "Location",
                    inp("location", state.project ? "." : "", "text", true),
                    "Use a local path, the project root (.) or a single public HTTPS page you may index.",
                  ) +
                  (state.native
                    ? kbActions('<button type="button" data-pick>Browse…</button>')
                    : "")) +
              label(
                "Extensions",
                inp("extensions", o.extensions.join(", ")),
                "Comma separated. Blank includes all supported types.",
              ) +
              label(
                "Excluded paths",
                area("exclude", o.exclude.join("\n"), 3),
                "One Git ignore pattern per line. Hidden entries and suspected secrets are excluded.",
              ) +
              "<details><summary>Processing limits and formats</summary>" +
              Object.entries(limits)
                .map(([key, text]) => label(text, inp(key, o[key], "number")))
                .join("") +
              "<p>" +
              esc(h.extensions.join(", ")) +
              "</p></details>",
            s ? "Save configuration" : "Register source",
            async (v) => {
              const options = {
                extensions: v.extensions
                  .split(",")
                  .map((x) => x.trim())
                  .filter(Boolean),
                exclude: v.exclude
                  .split("\n")
                  .map((x) => x.trim())
                  .filter(Boolean),
              };
              for (const key of Object.keys(limits)) options[key] = Number(v[key]);
              await knowledgeRPC(s ? "configure" : "register", {
                ...edit,
                name: v.name || s?.name,
                options,
                interval: v.interval,
                collection: v.collection,
                kind: v.kind,
                location: v.location,
              });
              refresh();
            },
          );
          if (!s) {
            form.elements.kind.onchange = () => {
              form.elements.location.value = form.elements.kind.value === "Project" ? "." : "";
            };
            bind(form, "[data-pick]", async () => {
              const kind = form.elements.kind.value;
              if (!["File", "Directory", "Git"].includes(kind))
                throw Error("Choose File, Directory or Git to browse.");
              const value = await api("browse", { mode: kind === "File" ? "file" : "folder" });
              if (value) form.elements.location.value = value;
            });
          }
          return;
        }
        case "sync":
        case "rebuild":
          status("Pending synchronization");
          try {
            await knowledgeRun("sync", { source: id, force: op === "sync" ? "no" : "yes" });
          } finally {
            refresh();
          }
          return;
        case "pause":
          await knowledgeRPC("configure", { ...edit, paused: !s.paused });
          break;
        case "remove":
          if (
            await ask(
              "Remove source",
              "Delete this index and its history? The original files remain unchanged.",
              "Remove source",
            )
          )
            await knowledgeRPC("remove", edit);
          break;
        case "provider":
          return kbForm(
            "Embedding provider",
            label("Service", sel("kind", ["Local", "Compatible"], selected?.kind)) +
              label(
                "API base URL",
                inp("endpoint", selected?.endpoint || "http://127.0.0.1:11434/v1", "url", true),
                "PASCAL appends /embeddings. Choose a trusted endpoint.",
              ) +
              label("Embedding model", inp("model", selected?.model, "text", true)) +
              label("Model version", inp("version", selected?.version, "text", true)) +
              label(
                "API key",
                inp("key", "", "password"),
                "Required for Compatible. Saved in the system credential vault.",
              ),
            "Select provider",
            async (v) => {
              await knowledgeRPC("provider", v);
              refresh();
            },
          );
        case "embed":
          await knowledgeRun("embed");
          break;
        case "disconnect":
          if (
            await ask(
              "Disconnect embeddings",
              "Remove embedding credentials and vector indexes here? Local text search remains available.",
              "Disconnect",
            )
          )
            await knowledgeRPC("disconnect");
          break;
        case "memory": {
          const lists = await owners();
          const f = kbForm(
            m ? "Review memory" : "New memory",
            label("Scope", sel("scope", m ? [m.scope] : [scope, "Agent"])) +
              "<div data-private>" +
              label("Private agent", kbSelect("agent", lists.agents, m?.agent)) +
              "</div>" +
              label("Subject", inp("subject", m?.subject, "text", true)) +
              label("Category", inp("category", m?.category || "Decision", "text", true)) +
              label(
                "Content",
                area("content", m?.content),
                "Keep passwords, tokens and private keys in the credential vault.",
              ) +
              label("Provenance", inp("provenance", m?.provenance || "Operator", "text", true)) +
              label("Retention reason", inp("reason", m?.reason)) +
              label(
                "Reliability",
                sel("reliability", ["Verified", "Inferred", "Temporary"], m?.reliability),
              ) +
              label("Importance (1–5)", inp("importance", m?.importance || 3, "number")) +
              label(
                "Expiry in UTC",
                inp(
                  "expires",
                  m?.expires ? new Date(m.expires * 1000).toISOString().slice(0, 16) : "",
                  "datetime-local",
                ),
                "Required for temporary memory.",
              ) +
              "<div data-share>" +
              shares(lists, m?.access || {}) +
              "</div>" +
              (!m
                ? "<details><summary>Link a completed task</summary>" +
                  label("Objective ID", inp("objective")) +
                  label("Task ID", inp("task")) +
                  "</details>"
                : "") +
              kbActions(kbCheck("confirm", "I reviewed conflicting or important changes", false)),
            "Save memory",
            async (v, data) => {
              await knowledgeRPC("remember", {
                ...v,
                ...rev,
                ...grants(data),
                agent: v.scope === "Agent" ? v.agent : "",
                expires: v.expires ? Date.parse(v.expires + "Z") / 1000 : null,
                confirm: v.confirm === "yes",
              });
              refresh();
            },
          );
          f.elements.scope.onchange = () => {
            const priv = f.elements.scope.value === "Agent";
            $("[data-private]", f).hidden = !priv;
            $("[data-share]", f).hidden = priv;
          };
          f.elements.scope.onchange();
          return;
        }
        case "accept":
          await knowledgeRun("accept", {
            memory: id,
            version: String(m.version),
            subject: m.subject,
            content: m.content,
            reason: m.reason,
            provenance: m.provenance,
          });
          break;
        case "versions":
          return modal("Memory history", resultView(await knowledgeRPC("versions", { id })));
        case "export":
          return exportFile("memory.json", {
            memory: m,
            versions: await knowledgeRPC("versions", { id }),
          });
        case "forget":
          if (
            await ask(
              "Delete memory",
              "Delete this entry, its versions and its index? Backups, exports and prior execution records may still contain copies.",
              "Delete memory",
            )
          )
            await knowledgeRPC("forget", rev);
          break;
        case "toggle": {
          const confirm =
            m.status === "disabled" && m.conflicts.length
              ? await ask("Potential conflict", "Enable alongside the listed conflicting entries?")
              : true;
          if (confirm) await knowledgeRPC("toggle", { ...rev, confirm });
          break;
        }
      }
      refresh();
    }
    $$("[data-kb]", p).forEach((button) =>
      projectCommand(button, () => operation(button.dataset.kb, button.dataset.id)),
    );
  } catch (err) {
    setPage(p, title + errorBox(err));
  }
}

"use strict";
const selectedTools = {},
  requestHistory = [];
function setPage(p, html) {
  p.innerHTML = crumb(p.dataset.page) + html;
}
function label(text, control, hint = "") {
  return (
    '<label class="field"><span>' +
    esc(text) +
    "</span>" +
    control +
    (hint ? "<small>" + esc(hint) + "</small>" : "") +
    "</label>"
  );
}
function opts(list, value) {
  return list
    .map(
      (x) =>
        "<option " +
        (x === value ? "selected" : "") +
        ' value="' +
        esc(x) +
        '">' +
        esc(x) +
        "</option>",
    )
    .join("");
}
function sel(name, list, value) {
  return '<select name="' + esc(name) + '">' + opts(list, value) + "</select>";
}
function inp(name, value = "", type = "text", required = false) {
  return (
    '<input name="' +
    esc(name) +
    '" type="' +
    type +
    '" value="' +
    esc(value) +
    '" ' +
    (required ? "required" : "") +
    ' autocomplete="off">'
  );
}
function area(name, value = "", rows = 4) {
  return (
    '<textarea rows="' +
    rows +
    '" name="' +
    esc(name) +
    '" spellcheck="false">' +
    esc(value) +
    "</textarea>"
  );
}
function fieldHtml(f, v) {
  let c;
  v = v ?? f.default;
  if (f.kind === "select") c = sel(f.key, f.choices, v);
  else if (f.kind === "area") c = area(f.key, v, f.key === "text" ? 6 : 3);
  else c = inp(f.key, v, f.kind === "password" ? "password" : "text", f.required);
  const browse = state.native && ["repo", "path"].includes(f.key) && f.kind === "text";
  if (browse)
    c =
      '<span class="path-field">' +
      c +
      '<button type="button" data-browse="' +
      f.key +
      '" data-mode="' +
      (f.key === "repo" || f.label === "Directory" ? "folder" : "file") +
      '">Browse…</button></span>';
  return label(f.label, c, f.hint);
}
function jsonValue(v) {
  try {
    return JSON.parse(v);
  } catch (e) {
    throw Error("Invalid JSON: " + e.message);
  }
}
function dataOf(form) {
  return Object.fromEntries(new FormData(form));
}
function bind(p, selector, handler) {
  const el = $(selector, p);
  if (!el) return;
  el.addEventListener("click", async (e) => {
    e.preventDefault();
    try {
      await handler(e);
    } catch (err) {
      status(err.message);
      modal("Operation failed", errorBox(err));
    }
  });
}
function one(p, selector, event, handler) {
  const el = $(selector, p);
  if (el) el.addEventListener(event, handler);
}
function saveOptions(kind, placeholder) {
  return (
    '<option value="">' + esc(placeholder) + "</option>" + opts(Object.keys(state.docs[kind]), null)
  );
}
async function saveDoc(kind, name, value) {
  if (
    name in state.docs[kind] &&
    !(await ask(
      "Replace saved item",
      "Replace “" + name + "” with the current version?",
      "Replace",
    ))
  )
    return false;
  state.docs[kind] = await api("save", { kind, name, value });
  status("Saved " + name);
  return true;
}
async function removeDoc(kind, name) {
  if (!name) throw Error("Select a saved item first.");
  if (!(await ask("Remove saved item", "Remove “" + name + "” from local storage?", "Remove")))
    return false;
  state.docs[kind] = await api("remove", { kind, name });
  return true;
}
function toolGroup(name) {
  if (name === "HTTP") return [toolBy("api.send"), toolBy("headers.inspect")];
  if (name === "Network Security")
    return [...state.tools.filter((t) => t.group === name), toolBy("network.listeners")];
  if (name === "Programming")
    return [...state.tools.filter((t) => t.group === name), toolBy("encoding.convert")];
  if (name === "Cryptography")
    return [...state.tools.filter((t) => t.group === name), toolBy("files.hash")];
  return state.tools.filter((t) => t.group === name);
}
function workspace(p, name) {
  if (["Plugin Manager", "Plugin Marketplace", "Plugin Workbench"].includes(name)) return extensionPage(p, name);
  if (name.startsWith("Plugin / ")) return extensionPanel(p, name);
  if (name === "Plugin Tools" && !toolGroup(name).length) return setPage(p,heading(name,"Enable a plugin and grant its tools to use them here.") + goBtn("Plugin Manager"));
  if (name==="Automation Studio") return studioPage(p);
  if (name==="Getting Started Center") return guidePage(p);
  if (name==="AI Provider Setup Center") return providerPage(p);
  if (name === "Infrastructure Workspace") return infrastructurePage(p,selectedTools[name]);
  if (name === "Development Workbench") return devPage(p,selectedTools[name]);
  if (name === "Security Laboratory") return securityPage(p, selectedTools[name]);
  if (name === "Network Laboratory") return labPage(p, selectedTools[name]);
  if (NAV.Machines.includes(name)) return machinePage(p, name);
  if (NAV.Knowledge.includes(name)) return knowledgePage(p, name);
  if (name === "Agent Manager") return managerPage(p);
  if (name === "Agent Monitor") return monitorPage(p);
  if (name === "Projects") return projectPage(p);
  if (name === "Project checks" && !state.project)
    return setPage(p,heading(name) + panel("Engineering","folder",'<div class="pad">Open a project to inspect dependencies, test tools and diagnose source files. ' + goBtn("Projects","Open Projects") + '</div>'));
  if (name === "Workflow Builder") return workflowPage(p);
  if (["Scripts", "Custom Scripts"].includes(name)) return scriptPage(p);
  if (name === "Scheduled Tasks") return schedulePage(p);
  if (["AI Providers", "Model Configuration", "Third-party Integrations"].includes(name))
    return providerPage(p);
  if (["AI Assistant", "Tool Operator"].includes(name)) return aiPage(p);
  if (name === "Community Plugins") return pluginsPage(p);
  if (name === "Built-in Tools") return catalogPage(p);
  if (parentOf(name) === "Settings") return settingsPage(p);
  toolPage(p, name);
}
function toolPage(p, name) {
  const group = toolGroup(name),
    spec = group.find((t) => t.id === selectedTools[name]) || group[0];
  if (!spec) {
    setPage(p, heading(name) + sectionLinks(NAV[parentOf(name)]));
    return;
  }
  const isAPI = spec.id === "api.send",
    single = group.length === 1,
    dep = state.deps.find((d) =>
      name === "Kubernetes"
        ? d.binary === "kubectl"
        : name.includes("Docker") || name === "Container Inspection"
          ? d.binary === "docker"
          : name === "Git"
            ? d.binary === "git"
            : false,
    );
  const bookmark = name === "Git" ? "repository" : name === "Databases" ? "database" : null;
  setPage(
    p,
    heading(name, single ? spec.description : "") +
      (dep && dep.status !== "Ready"
        ? '<div class="notice">' +
          esc(dep.name) +
          " is " +
          esc(dep.status.toLowerCase()) +
          ". Install the client, then refresh detection. " +
          btn("Installation guide", "guide", 'data-binary="' + dep.binary + '"') +
          "</div>"
        : "") +
      (!single
        ? '<div class="switches">' +
          group
            .map(
              (t) =>
                '<button data-switch="' +
                t.id +
                '" class="' +
                (t === spec ? "chosen" : "") +
                '">' +
                esc(t.name) +
                "</button>",
            )
            .join("") +
          (name === "Programming" ? "<button data-snippets>Code snippets</button>" : "") +
          "</div>"
        : "") +
      '<div class="workgrid">' +
      panel(
        isAPI ? "Request" : spec.name,
        mark(name),
        '<form class="formbody tool-form">' +
          (!single ? '<p class="note-line">' + esc(spec.description) + "</p>" : "") +
          (isAPI
            ? label(
                "Saved collection",
                "<select data-collection>" +
                  saveOptions("request", "Choose a saved request…") +
                  "</select>",
              )
            : "") +
          (bookmark
            ? label(
                "Saved " + (bookmark === "repository" ? "repositories" : "connections"),
                "<select data-bookmark>" +
                  saveOptions(bookmark, "Choose a saved " + bookmark + "…") +
                  "</select>",
              )
            : "") +
          spec.fields.map((f) => fieldHtml(f)).join("") +
          '<div class="actions"><button class="primary" type="submit">' +
          (isAPI ? "Send request" : "Run tool") +
          "</button>" +
          (isAPI ? '<button type="button" data-save-request>Save request…</button>' : "") +
          (bookmark ? '<button type="button" data-save-path>Save location…</button>' : "") +
          "</div></form>",
        spec.network
          ? "NETWORK ACCESS"
          : spec.permission === "modify"
            ? "APPROVAL REQUIRED"
            : "LOCAL",
      ) +
      panel(
        isAPI ? "Response inspector" : "Result inspector",
        "list",
        '<div data-output><p class="empty">Run ' +
          esc(spec.name.toLowerCase()) +
          ' to inspect its output.</p></div><div class="actions pad" data-result-actions hidden><button data-copy>Copy</button><button data-export>Export…</button></div>',
        "<span data-duration></span>",
      ) +
      "</div>" +
      (isAPI ? '<div class="spaced" data-requests></div>' : ""),
  );
  $$("[data-switch]", p).forEach(
    (b) =>
      (b.onclick = () => {
        selectedTools[name] = b.dataset.switch;
        toolPage(p, name);
      }),
  );
  bind(p, "[data-snippets]", () => snippetPage(p));
  const form = $("form", p),
    out = $("[data-output]", p),
    run = $('[type="submit"]', p);
  let result;
  form.insertAdjacentHTML("afterbegin",'<p class="simple-guide">'+
      (spec.network?"This action uses the selected service. ":"This tool processes the values you supply. ")+
      (spec.permission==="local"?"Check the input, then run to see the result.":"Review the target and requested access before approving.")+
      '</p><div class="tool-meta advanced-only">'+esc(spec.id+" / "+spec.permission+" / v"+spec.version)+'</div>');
  $(".heading",p)?.insertAdjacentHTML("beforeend",pinButton(spec));
  $$("[data-browse]", p).forEach((b) =>
    bind(p, '[data-browse="' + b.dataset.browse + '"]', async () => {
      const path = await api("browse", { mode: b.dataset.mode });
      if (path) form.elements[b.dataset.browse].value = path;
    }),
  );
  if (bookmark) {
    const path = form.elements[name === "Git" ? "repo" : "path"],
      select = $("[data-bookmark]", p);
    select.onchange = () => {
      if (select.value) path.value = state.docs[bookmark][select.value];
    };
    bind(p, "[data-save-path]", async () => {
      if (!path.value.trim()) throw Error("Choose a location first.");
      const key = await askText("Save location", "Name this " + bookmark);
      if (key && (await saveDoc(bookmark, key, path.value))) {
        select.innerHTML = saveOptions(bookmark, "Choose a saved " + bookmark + "…");
        select.value = key;
      }
    });
  }
  function loadRequest(values) {
    for (const f of spec.fields) form.elements[f.key].value = values[f.key] ?? f.default;
  }
  function drawRequests() {
    const box = $("[data-requests]", p);
    if (!box) return;
    box.innerHTML = panel(
      "Request history",
      "clock",
      requestHistory.length
        ? '<div class="pad actions">' +
            requestHistory
              .map(
                (r, i) =>
                  '<button data-restore="' + i + '">' + esc(r.method + " " + r.url) + "</button>",
              )
              .join("") +
            "</div>"
        : '<p class="empty">Requests sent in this session appear here.</p>',
    );
    $$("[data-restore]", box).forEach(
      (b) => (b.onclick = () => loadRequest(requestHistory[Number(b.dataset.restore)])),
    );
  }
  if (isAPI) {
    drawRequests();
    one(p, "[data-collection]", "change", (e) => {
      if (e.target.value) loadRequest(state.docs.request[e.target.value]);
    });
    bind(p, "[data-save-request]", async () => {
      const key = await askText("Save request", "Collection entry name");
      if (key && (await saveDoc("request", key, dataOf(form)))) {
        $("[data-collection]", p).innerHTML = saveOptions("request", "Choose a saved request…");
        $("[data-collection]", p).value = key;
      }
    });
  }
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
      $("[data-result-actions]", p).hidden = false;
      if (isAPI) {
        const saved = { ...args };
        delete saved.token;
        saved.headers = saved.headers
          .split("\n")
          .filter(
            (line) => !/^(\s*(authorization|proxy-authorization|cookie|x-api-key)\s*:)/i.test(line),
          )
          .join("\n");
        requestHistory.unshift(saved);
        requestHistory.splice(20);
        drawRequests();
      }
      if (spec.id === "files.list" && Array.isArray(result))
        $$("tbody tr", out).forEach((row, i) => {
          if (result[i].type === "Directory") {
            const cell = row.firstElementChild;
            cell.innerHTML = '<button class="table-button">' + esc(result[i].name) + "</button>";
            $("button", cell).onclick = () => {
              form.elements.path.value = result[i].path;
              form.requestSubmit();
            };
          }
        });
      status(spec.name + " completed");
    } catch (err) {
      out.innerHTML = errorBox(err);
      status(spec.name + " failed");
    } finally {
      run.disabled = false;
      $("[data-duration]", p).textContent = Math.round(performance.now() - start) + " ms";
      await afterRun().catch((err) => status(err.message));
    }
  };
  bind(p, "[data-copy]", async () => {
    await navigator.clipboard.writeText(pretty(result));
    status("Result copied");
  });
  bind(p, "[data-export]", () =>
    exportFile(spec.id + (typeof result === "string" ? ".txt" : ".json"), result),
  );
  if (!spec.fields.length && (!dep || dep.status === "Ready")) form.requestSubmit();
}
function snippetPage(p) {
  setPage(
    p,
    heading("Code snippets", "Save reusable source text in the local workspace.") +
      '<div class="workgrid">' +
      panel(
        "Snippet editor",
        "code",
        '<div class="pad">' +
          label(
            "Saved snippets",
            "<select data-saved>" + saveOptions("snippet", "New snippet…") + "</select>",
          ) +
          label("Name", inp("name")) +
          label("Source", area("source", "", 12)) +
          '<div class="actions"><button data-save class="primary">Save snippet</button><button data-remove>Remove</button><button data-back>Programming tools</button></div></div>',
      ) +
      "</div>",
  );
  const saved = $("[data-saved]", p),
    n = $('[name="name"]', p),
    source = $('[name="source"]', p);
  saved.onchange = () => {
    n.value = saved.value;
    source.value = state.docs.snippet[saved.value] || "";
  };
  bind(p, "[data-save]", async () => {
    if (await saveDoc("snippet", n.value, source.value)) {
      saved.innerHTML = saveOptions("snippet", "New snippet…");
      saved.value = n.value;
    }
  });
  bind(p, "[data-remove]", async () => {
    if (await removeDoc("snippet", saved.value)) snippetPage(p);
  });
  bind(p, "[data-back]", () => toolPage(p, "Programming"));
}
function catalogPage(p) {
  setPage(
    p,
    heading(
      "Built-in Tools",
      state.tools.length + " registered operations shared by the desktop and CLI.",
    ) +
      label("Filter tools", inp("filter")) +
      "<div data-catalog></div>",
  );
  const draw = () => {
    const q = $('[name="filter"]', p).value.toLowerCase(),
      rows = state.tools.filter((t) => (t.name + t.group + t.id).toLowerCase().includes(q));
    $("[data-catalog]", p).innerHTML =
      "<table><thead><tr><th>Tool</th><th>Command</th><th>Workspace</th><th>Access</th><th>Pin</th></tr></thead><tbody>" +
      rows
        .map(
          (t) =>
            "<tr><td>" +
            btn(esc(t.name), "tool", 'data-id="' + esc(t.id) + '"' + (state.unavailable[t.id]?" disabled":""), "table-button") +
            "</td><td><code>" +
            esc(t.id) +
            "</code></td><td>" +
            esc(t.group) +
            "</td><td>" +
            esc(state.unavailable[t.id] || (t.network ? "Network" : t.permission !== "local" ? "Review" : "Local")) + "</td><td>"+pinButton(t)+
            "</td></tr>",
        )
        .join("") +
      "</tbody></table>";
  };
  draw();
  $('[name="filter"]', p).oninput = draw;
}
const baseSteps = () => [
  { tool: "json.format", args: { text: "$input", mode: "Compact" } },
  { tool: "hash.text", args: { text: "$previous", algorithm: "sha256" } },
];
function workflowPage(p) {
  let steps = baseSteps();
  setPage(
    p,
    heading(
      "Workflow Builder",
      "Connect local tools in sequence. Each step can use the preceding result.",
    ) +
      '<div class="workgrid">' +
      panel(
        "Workflow definition",
        "workflow",
        '<div class="pad">' +
          label(
            "Saved workflows",
            "<select data-saved>" + saveOptions("workflow", "New workflow…") + "</select>",
          ) +
          label("Workflow name", inp("name", "JSON checksum")) +
          '<div data-steps></div><div class="actions"><button data-add>+ Add step</button><button data-save>Save workflow</button><button data-remove>Remove</button><button data-export>Export…</button></div></div>',
      ) +
      panel(
        "Run workflow",
        "terminal",
        '<div class="pad">' +
          label("Input", area("text", '{"project":"PASCAL"}')) +
          '<button class="primary" data-run>Save and run</button></div><div data-output></div>',
      ) +
      "</div>",
  );
  const name = $('[name="name"]', p),
    saved = $("[data-saved]", p),
    list = $("[data-steps]", p),
    out = $("[data-output]", p),
    allowed = state.tools.filter((t) => t.automated);
  function read() {
    return $$(".step", list).map((row) => ({
      tool: $("select", row).value,
      args: jsonValue($("textarea", row).value),
      contains: $('[name="when"]', row).value,
      on_error: $('[name="policy"]', row).value,
    }));
  }
  function draw() {
    list.innerHTML = steps
      .map(
        (s, i) =>
          '<div class="step"><div class="step-head"><b>' +
          String(i + 1).padStart(2, "0") +
          '</b><select aria-label="Step ' +
          (i + 1) +
          ' tool">' +
          opts(
            allowed.map((t) => t.id),
            s.tool,
          ) +
          '</select><button data-del="' +
          i +
          '" aria-label="Remove step ' +
          (i + 1) +
          '">×</button></div>' +
          label("Arguments (JSON)", area("args", JSON.stringify(s.args, null, 2), 4)) +
          "<details><summary>Conditions and error handling</summary>" +
          label("Run if previous output contains", inp("when", s.contains || "")) +
          label("On failure", sel("policy", ["stop", "continue"], s.on_error || "stop")) +
          "</details></div>",
      )
      .join("");
    $$(".step", list).forEach((row, i) => {
      $("select", row).onchange = (e) => {
        const t = toolBy(e.target.value);
        $("textarea", row).value = JSON.stringify(
          Object.fromEntries(
            t.fields.map((f) => [f.key, f.key === "text" ? "$previous" : f.default]),
          ),
          null,
          2,
        );
      };
      $("[data-del]", row).onclick = () => {
        try {
          steps = read();
          steps.splice(i, 1);
          draw();
        } catch (err) {
          out.innerHTML = errorBox(err);
        }
      };
    });
  }
  draw();
  saved.onchange = () => {
    name.value = saved.value || "Untitled workflow";
    steps = saved.value ? structuredClone(state.docs.workflow[saved.value]) : baseSteps();
    draw();
  };
  bind(p, "[data-add]", () => {
    steps = read();
    steps.push({ tool: "hash.text", args: { text: "$previous" } });
    draw();
  });
  async function save() {
    steps = read();
    const existing = state.docs.workflow[name.value];
    if (existing && JSON.stringify(existing) === JSON.stringify(steps)) return true;
    if (!(await saveDoc("workflow", name.value, steps))) return false;
    saved.innerHTML = saveOptions("workflow", "New workflow…");
    saved.value = name.value;
    pages.delete("Scheduled Tasks");
    return true;
  }
  bind(p, "[data-save]", save);
  bind(p, "[data-remove]", async () => {
    if (await removeDoc("workflow", saved.value)) {
      pages.delete("Scheduled Tasks");
      workflowPage(p);
    }
  });
  bind(p, "[data-export]", () => exportFile((name.value || "workflow") + ".json", read()));
  bind(p, "[data-run]", async () => {
    if (!(await save())) return;
    out.innerHTML = '<p class="empty">Running workflow…</p>';
    try {
      out.innerHTML = resultView(
        await api("run", {
          id: "workflow.run",
          args: { name: name.value, text: $('[name="text"]', p).value },
        }),
      );
    } catch (err) {
      out.innerHTML = errorBox(err);
    }
    await afterRun();
  });
}
function scriptPage(p) {
  setPage(
    p,
    heading("Scripts", "Write one PASCAL tool ID and one JSON argument object per line.") +
      '<div class="workgrid">' +
      panel(
        "Script editor",
        "code",
        '<div class="pad">' +
          label(
            "Saved scripts",
            "<select data-saved>" + saveOptions("script", "New script…") + "</select>",
          ) +
          label("Name", inp("name", "Encode text")) +
          label(
            "Script",
            area(
              "script",
              'encoding.convert {"text":"$input","format":"Base64","mode":"Encode"}',
              8,
            ),
          ) +
          '<div class="actions"><button data-save>Save script</button><button data-remove>Remove</button><button data-export>Export…</button></div></div>',
      ) +
      panel(
        "Script execution",
        "terminal",
        '<div class="pad">' +
          label("Input", area("text", "PASCAL")) +
          '<button data-run class="primary">Save and run</button></div><div data-output></div>',
      ) +
      "</div>",
  );
  const n = $('[name="name"]', p),
    body = $('[name="script"]', p),
    saved = $("[data-saved]", p),
    out = $("[data-output]", p);
  saved.onchange = () => {
    n.value = saved.value;
    body.value = state.docs.script[saved.value] || "";
  };
  async function save() {
    if (state.docs.script[n.value] === body.value) return true;
    if (!(await saveDoc("script", n.value, body.value))) return false;
    saved.innerHTML = saveOptions("script", "New script…");
    saved.value = n.value;
    return true;
  }
  bind(p, "[data-save]", save);
  bind(p, "[data-remove]", async () => {
    if (await removeDoc("script", saved.value)) scriptPage(p);
  });
  bind(p, "[data-export]", () => exportFile((n.value || "script") + ".pascal", body.value));
  bind(p, "[data-run]", async () => {
    if (!(await save())) return;
    try {
      out.innerHTML = resultView(
        await api("run", {
          id: "script.run",
          args: { name: n.value, text: $('[name="text"]', p).value },
        }),
      );
    } catch (e) {
      out.innerHTML = errorBox(e);
    }
    await afterRun();
  });
}
function schedulePage(p) {
  setPage(
    p,
    heading(
      "Scheduled Tasks",
      "Recurring workflows run while the workstation is open. Missed intervals are coalesced into one run.",
    ) +
      panel(
        "New schedule",
        "clock",
        '<form class="pad">' +
          label("Task name", inp("name", "", "text", true)) +
          label("Workflow", sel("recipe", Object.keys(state.docs.workflow))) +
          label("Interval in seconds", inp("seconds", "3600", "number", true)) +
          '<div class="actions"><button class="primary" ' +
          (Object.keys(state.docs.workflow).length ? "" : "disabled") +
          ">Create schedule</button>" +
          goBtn("Workflow Builder", "Open workflow builder") +
          "</div></form>",
      ) +
      '<div class="spaced">' +
      panel(
        "Scheduled workflows",
        "list",
        state.schedules.length
          ? "<table><thead><tr><th>Task</th><th>Workflow</th><th>Next run</th><th>Actions</th></tr></thead><tbody>" +
              state.schedules
                .map(
                  (j, i) =>
                    "<tr><td>" +
                    esc(j.name) +
                    "</td><td>" +
                    esc(j.recipe) +
                    "</td><td>" +
                    esc(j.enabled ? stampOf(j.due) : "Paused") +
                    '</td><td><button data-toggle="' +
                    i +
                    '">' +
                    (j.enabled ? "Pause" : "Resume") +
                    '</button> <button data-remove="' +
                    i +
                    '">Remove</button></td></tr>',
                )
                .join("") +
              "</tbody></table>"
          : '<p class="empty">No workflows scheduled.</p>',
      ) +
      "</div>",
  );
  $(".actions", p).insertAdjacentHTML(
    "beforebegin",
    label("Workflow input", area("text", "", 3), "This input is saved with the recurring task."),
  );
  $("form", p).onsubmit = async (e) => {
    e.preventDefault();
    try {
      const v = dataOf(e.target);
      if (
        state.schedules.some((j) => j.name === v.name) &&
        !(await ask(
          "Replace schedule",
          "Replace the existing schedule with these settings?",
          "Replace",
        ))
      )
        return;
      state.schedules = await api("schedule", v);
      schedulePage(p);
    } catch (err) {
      modal("Schedule error", errorBox(err));
    }
  };
  $$("[data-toggle],[data-remove]", p).forEach((b) =>
    bind(
      p,
      b.hasAttribute("data-toggle")
        ? '[data-toggle="' + b.dataset.toggle + '"]'
        : '[data-remove="' + b.dataset.remove + '"]',
      async () => {
        const remove = b.hasAttribute("data-remove"),
          j = state.schedules[Number(b.dataset.toggle ?? b.dataset.remove)];
        if (remove && !(await ask("Remove schedule", "Remove " + j.name + "?", "Remove"))) return;
        state.schedules = await api("schedule_edit", {
          name: j.name,
          enabled: !j.enabled,
          delete: remove,
        });
        schedulePage(p);
      },
    ),
  );
}
function aiPage(p) {
  const operator = p.dataset.page === "Tool Operator";
  setPage(
    p,
    heading(
      p.dataset.page,
      operator
        ? "Review a proposed sequence before running local tools."
        : "Ask your configured model a technical question or paste a result for explanation.",
    ) +
      (!state.provider
        ? '<div class="notice">Configure a model to use this workspace. ' +
          goBtn("AI Providers", "Configure provider…") +
          "</div>"
        : "") +
      '<div class="workgrid">' +
      panel(
        operator ? "Operation request" : "Message",
        "ai",
        '<form class="pad">' +
          label("Message", area("message", "", 7)) +
          '<p class="note-line">' +
          esc(
            state.provider
              ? "Sends this message to " + state.provider.kind + " / " + state.provider.model + "."
              : "A provider connection is optional.",
          ) +
          '</p><button class="primary" ' +
          (state.provider ? "" : "disabled") +
          ">" +
          (operator ? "Generate plan" : "Send message") +
          "</button></form>",
      ) +
      panel(
        operator ? "Plan and results" : "Response",
        "list",
        '<div data-output><p class="empty">' +
          (operator ? "Generated steps appear here for review." : "The model reply appears here.") +
          "</p></div>",
      ) +
      "</div>",
  );
  const form = $("form", p),
    out = $("[data-output]", p);
  form.onsubmit = async (e) => {
    e.preventDefault();
    const button = $("button", form);
    button.disabled = true;
    out.innerHTML = '<p class="empty">Waiting for provider…</p>';
    try {
      const r = await api("ai", { message: form.elements.message.value, operator });
      if (!operator) out.innerHTML = resultView(r.reply);
      else {
        out.innerHTML =
          resultView(r.steps) +
          '<div class="pad"><button data-approve class="primary">Review these steps…</button></div>';
        bind(out, "[data-approve]", async () => {
          out.innerHTML = resultView(await api("ai_run", { ticket: r.ticket }));
          await afterRun();
        });
      }
    } catch (err) {
      out.innerHTML = errorBox(err);
      await offerFallback(out);
    } finally {
      button.disabled = false;
    }
  };
}
function pluginsPage(p) {
  const example = {
    id: "text.checksum",
    name: "Text checksum",
    author: "Local",
    version: "1.0.0",
    permissions: ["transform"],
    steps: [{ tool: "hash.text", args: { text: "$input", algorithm: "sha256" } }],
  };
  setPage(
    p,
    heading(
      "Plugin Manager",
      "Install a local declarative manifest and review its requested permissions.",
    ) +
      '<div class="workgrid">' +
      panel(
        "Extension manifest",
        "plug",
        '<div class="pad">' +
          label(
            "Installed extensions",
            "<select data-saved>" + saveOptions("plugin", "New manifest…") + "</select>",
          ) +
          label("Manifest JSON", area("manifest", JSON.stringify(example, null, 2), 12)) +
          label(
            "Import manifest file",
            '<input type="file" accept=".json,application/json" data-file>',
          ) +
          '<div class="actions"><button data-save>Install / update</button><button data-enable>Enable / disable</button><button data-remove>Remove</button></div></div>',
      ) +
      panel(
        "Run extension",
        "terminal",
        '<div class="pad"><p data-state class="note-line">Choose an installed extension.</p>' +
          label("Input", area("text", "")) +
          '<button data-run class="primary">Run selected extension</button></div><div data-output></div>',
      ) +
      "</div>",
  );
  const saved = $("[data-saved]", p),
    body = $('[name="manifest"]', p),
    out = $("[data-output]", p);
  saved.onchange = () => {
    const v = state.docs.plugin[saved.value];
    body.value = JSON.stringify(v || example, null, 2);
    $("[data-state]", p).textContent = v
      ? (v.enabled ? "Enabled" : "Disabled") + " · " + v.version + " · " + v.permissions.join(", ")
      : "Choose an installed extension.";
  };
  one(p, "[data-file]", "change", async (e) => {
    if (e.target.files[0]) body.value = await e.target.files[0].text();
  });
  bind(p, "[data-save]", async () => {
    const v = jsonValue(body.value);
    v.enabled = false;
    if (await saveDoc("plugin", v.id, v)) {
      saved.innerHTML = saveOptions("plugin", "New manifest…");
      saved.value = v.id;
      saved.onchange();
    }
  });
  bind(p, "[data-enable]", async () => {
    const v = state.docs.plugin[saved.value];
    if (!v) throw Error("Choose an installed extension.");
    state.docs.plugin = await api("save", {
      kind: "plugin",
      name: v.id,
      value: { ...v, enabled: !v.enabled },
    });
    saved.onchange();
  });
  bind(p, "[data-remove]", async () => {
    if (await removeDoc("plugin", saved.value)) pluginsPage(p);
  });
  bind(p, "[data-run]", async () => {
    out.innerHTML = resultView(
      await api("run", {
        id: "extension.run",
        args: { name: saved.value, text: $('[name="text"]', p).value },
      }),
    );
    await afterRun();
  });
}

async function reviewApproval(id, inline = false) {
  const view = await api("approval_inspect", { approval_id: id });
  const pending = view.status === "pending";
  const open = pending || view.status === "approved";
  const when = (value) => (value ? stampOf(value) : "—");
  const labels = {
    "shell.open": "Open shell",
    "history.clear": "Clear history",
  };
  const explanation = {
    "shell.open":
      "Commands typed in this shell act directly on the machine with your account permissions.",
    "history.clear":
      "Clear activity, development reports, local security assessments with triage history and Network Laboratory reports for this workspace. The approval ledger, recovery timeline and published snapshots remain.",
    "ai.plan": "Check every tool, argument and saved workflow in the proposed plan.",
  };
  const label = inline ? labels[view.tool_id] || "Approve and run" : "Approve once";
  const buttons =
    (pending
      ? '<button class="primary" data-choice="approved">' +
        label +
        '</button><button data-choice="rejected">Reject</button>'
      : "") +
    (open ? '<button data-choice="cancelled">Cancel request</button>' : "") +
    (!inline ? btn("Close", "dialog-close") : "");
  const body = modal(
    open ? "Review operation" : "Approval details",
    facts([
      ...(view.assignment ? [
        ["Agent", view.assignment.name + " · v" + view.assignment.version],
        ["Project", view.assignment.project_id || "Global"],
        ["Objective", view.assignment.objective],
        ["Task", view.assignment.task],
        ["Reason", view.assignment.reason],
      ] : []),
      ["Operation", view.tool_id + " · v" + view.tool_version],
      ["Caller", view.caller_type + " · " + view.caller_id],
      ["Target", view.target],
      ["Capabilities", view.capabilities.join(", ")],
      ["Status", view.status],
      ["Expires", when(view.expires_at)],
    ]) +
      (open
        ? '<p class="notice">' +
          esc(
            explanation[view.tool_id] || "This operation requires your approval for one execution.",
          ) +
          "</p>" +
          (view.diff?"<b>Proposed changes</b>"+resultView(view.diff):"") +
          "<b>Arguments</b>" +
          resultView(view.arguments)
        : "") +
      '<details class="pad"><summary>Audit details</summary>' +
      facts([
        ["Approval ID", id],
        ["Requested", when(view.created_at)],
        ["Request run", view.run_id],
        ["Policy", view.policy_version],
        ["Approved by", view.approved_by || "—"],
        ["Decision by", view.decided_by || "—"],
        ["Decision time", when(view.decided_at)],
        ["Consumed", when(view.consumed_at)],
        ["Execution run", view.execution_run_id || "—"],
        ["Outcome", view.outcome || "—"],
        ["Finished", when(view.finished_at)],
        ["Fingerprint", view.fingerprint],
      ]) +
      '</details><div class="actions">' +
      buttons +
      "</div>",
  );
  const decision = await new Promise((resolve) => {
    let selected = inline && pending ? "cancelled" : null;
    $("#dialog").addEventListener("close", () => resolve(selected), { once: true });
    $$("[data-choice]", body).forEach((button) => {
      button.onclick = () => {
        selected = button.dataset.choice;
        closeDialog();
      };
    });
  });
  if (!decision) return view.status;
  const updated = await api("approval_decide", {
    approval_id: id,
    decision,
    review_token: view.review_token,
  });
  return updated.status;
}

async function loadApprovals(p) {
  const container = $("[data-approvals]", p);
  try {
    const rows = await api("approvals");
    const content = rows.length
      ? '<div class="table-wrap"><table><thead><tr><th>Requested</th><th>Operation</th>' +
        "<th>Caller</th><th>Target</th><th>Status</th><th>Outcome</th><th>Review</th></tr></thead><tbody>" +
        rows
          .map(
            (row) =>
              "<tr><td>" +
              esc(stampOf(row.created_at)) +
              "</td><td>" +
              esc(row.tool_id) +
              "</td><td>" +
              esc(row.caller_type) +
              "</td><td>" +
              esc(row.target) +
              "</td><td>" +
              esc(row.status) +
              "</td><td>" +
              esc(row.outcome || "—") +
              '</td><td><button data-inspect="' +
              esc(row.approval_id) +
              '">' +
              (row.status === "pending" ? "Review…" : "Details…") +
              "</button></td></tr>",
          )
          .join("") +
        "</tbody></table></div>"
      : '<p class="empty">No approval requests recorded.</p>';
    container.innerHTML = panel(
      "Approval requests and outcomes",
      "keys",
      content,
      '<button class="flat" data-reload>Refresh</button>',
    );
    bind(container, "[data-reload]", () => loadApprovals(p));
    $$("[data-inspect]", container).forEach((button) => {
      button.onclick = async () => {
        try {
          const result = await reviewApproval(button.dataset.inspect);
          status(
            result === "approved"
              ? "Approved once. Repeat the original command with its approval ID."
              : "Review closed",
          );
        } catch (err) {
          modal("Review unavailable", errorBox(err));
        }
        await loadApprovals(p);
      };
    });
  } catch (err) {
    container.innerHTML = errorBox(err);
  }
}

function settingsPage(p) {
  const name = p.dataset.page,
    pref = state.prefs;
  let controls = "",
    extra = "";
  const pick = (key, title, choices, def) => label(title, sel(key, choices, pref[key] ?? def));
  const flag = (key, title) =>
    label(
      title,
      '<select name="' +
        key +
        '">' +
        opts(["Enabled", "Disabled"], pref[key] === false ? "Disabled" : "Enabled") +
        "</select>",
    );
  if(["Appearance","Themes","General Preferences"].includes(name)){
    setPage(p,heading("Settings")+'<div data-pref-area></div>');
    preferenceEditor(name==="General Preferences"?"Experience":"Appearance",$("[data-pref-area]",p));
    return;
  }
  if (name === "Permissions")
    controls =
      flag("modifications", "Allow individually approved system modifications") +
      flag("network", "Allow network tools");
  if (name === "Network") controls = flag("network", "Network tools and cloud AI");
  if (name === "Storage") {
    controls = flag("history", "Keep optional activity log");
    extra = panel(
      "Local storage",
      "disk",
      facts([
        ["Location", state.storage],
        ["Database", "workstation.sqlite3"],
        ["Activity log", "Latest 2,000 entries"],
        ["Run retention", "Configured in Execution History → Execution limits"],
      ]) + '<div class="pad"><button data-clear>Clear history…</button></div>',
    );
  }
  if (name === "Keyboard Shortcuts") {
    controls = flag("shortcuts", "Application shortcuts");
    extra = panel(
      "Shortcut reference",
      "list",
      facts([
        [pref.paletteKey, "Find a tool or workspace"],
        ["Ctrl + ,", "Settings"],
        ["Ctrl + \u0060", "Toggle terminal"],
        ["F5", "Refresh workspace"],
        ["Tab", "Navigate controls / complete a CLI command"],
        ["Up / Down", "CLI session history"],
        ["Escape", "Close a menu or dialog"],
      ]),
    );
  }
  if (state.project && ["Permissions","Network","Storage"].includes(name)) {
    controls = "";
    extra = panel("Project access","keys",
      '<div class="pad">Change network and file access for ' + esc(state.project.name) +
      ' in Project settings. Global settings remain the upper limit.<div class="actions">' +
      goBtn("Projects","Open project settings") + '</div></div>') + extra;
  }
  if (name === "Updates")
    extra = panel(
      "Installed release",
      "info",
      facts([
        ["PASCAL version", state.version],
        ["Distribution", "Local desktop build"],
        [
          "Update method",
          "Replace the application with a newer build. Preferences are stored separately.",
        ],
      ]),
    );
  setPage(
    p,
    heading(name) +
      '<div class="workgrid">' +
      (controls
        ? panel(
            "Preferences",
            "settings",
            '<form class="pad">' +
              controls +
              '<button class="primary">Apply settings</button></form>',
          )
        : "") +
      extra +
      "</div>",
  );
  if (name === "Permissions") {
    p.insertAdjacentHTML("beforeend", '<div class="spaced" data-approvals></div>');
    loadApprovals(p);
  }
  const form = $("form", p);
  if (form)
    form.onsubmit = async (e) => {
      e.preventDefault();
      try {
        const values = dataOf(form);
        for (const key of ["history", "network", "modifications", "shortcuts"])
          if (key in values) values[key] = values[key] === "Enabled";
        await preferences(values);
        if (name === "Permissions") await loadApprovals(p);
        for (const tab of Object.values(NAV.Settings)) pages.delete(tab);
        status("Preferences saved");
      } catch (err) {
        modal("Settings error", errorBox(err));
      }
    };
  bind(p, "[data-clear]", async () => {
    await api("clear_history");
    await afterRun();
    status("Activity log cleared");
  });
}
function wizard() {
  let index = 0;
  const config = {
    experience: state.prefs.experience || "Simple",
    mode: state.prefs.mode || "GUI-first",
    ai: "Skip for now",
  };
  const titles = [
    "Welcome to PASCAL",
    "Choose your experience",
    "Detected environment",
    "Choose an interface",
    "Optional AI provider",
    "Finish setup",
  ];
  function step() {
    let html = "";
    if (index === 0)
      html =
        "<p>Set up the local workstation for this machine. You can change these choices in Settings.</p>";
    if (index === 1)
      html = label(
        "Experience",
        sel("experience", ["Simple", "Advanced"], config.experience),
        {
          Simple: "Guidance, common actions and links to every tool.",
          Advanced: "All destinations and technical details. Permissions stay the same.",
        }[config.experience],
      );
    if (index === 2) html = depsTable();
    if (index === 3)
      html = label(
        "Startup interface",
        sel("mode", ["GUI-first", "CLI-first", "Hybrid"], config.mode),
        "CLI-first opens a larger terminal. Hybrid shares space between tools and commands.",
      );
    if (index === 4)
      html = label(
        "Provider setup",
        sel("ai", ["Skip for now", "Configure after setup"], config.ai),
        "Local utilities are available without a model.",
      );
    if (index === 5)
      html = facts([
        ["Experience", config.experience],
        ["Interface", config.mode],
        ["AI configuration", config.ai],
      ]);
    const m = modal(
      "Workstation setup · " + (index + 1) + " of 6",
      "<h2>" +
        titles[index] +
        "</h2>" +
        html +
        '<div class="actions">' +
        (index ? "<button data-back>Back</button>" : "") +
        '<button class="primary push" data-next>' +
        (index === 5 ? "Finish" : "Next ›") +
        "</button></div>",
    );
    if (index === 0) {
      $(".actions", m).insertAdjacentHTML(
        "afterbegin",
        "<button data-defaults>Use defaults</button><button data-tour>Take a guided tour</button>",
      );
      bind(m,"[data-tour]",async()=>{
        await preferences({setup:true,experience:"Simple",mode:config.mode});
        clearWorkspaceCache();
        openPage("Getting Started Center");
      });
      bind(m, "[data-defaults]", async () => {
        await preferences({ setup: true, experience: config.experience, mode: config.mode });
        clearWorkspaceCache();
        openPage("Command Center");
      });
    }
    const input = $("select", m);
    if (input)
      input.onchange = () => {
        config[input.name] = input.value;
        if (index === 1) step();
      };
    bind(m, "[data-back]", () => {
      index--;
      step();
    });
    bind(m, "[data-next]", async () => {
      if (index < 5) {
        index++;
        step();
        return;
      }
      await preferences({
        experience: config.experience,
        mode: config.mode,
        setup: true,
        terminalSize: config.mode === "CLI-first" ? Math.round(innerHeight * 0.49) : 215,
      });
      clearWorkspaceCache();
      openPage(config.ai === "Configure after setup" ? "AI Provider Setup Center" : "Getting Started Center");
      setTerminal(config.mode !== "GUI-first");
      status("Workstation setup complete");
    });
  }
  step();
}

function runProgress(r) {
  return r.progress == null ? "—" : r.progress + " / " + r.total + " " + r.unit;
}

async function executionLimits() {
  const values = await api("execution_limits");
  const names = {
    workers: "Concurrent jobs (1–16)", queue: "Waiting jobs (0–256)",
    timeout: "Time limit in seconds (1–86400)", retries: "Automatic safe retries (0–5)",
    backoff_ms: "Initial delay in ms (10–10000)", retention: "Completed run trees (10–50000)",
  };
  const m = modal("Execution limits", '<form class="pad">' +
    Object.entries(names).map(([key, name]) =>
      label(name, '<input type="number" required name="' + key + '" value="' + values[key] + '">')
    ).join("") + '<p>Retry applies to eligible reads and transforms only. Limits apply to new jobs.</p>' +
    '<div role="alert"></div><button class="primary">Apply limits</button></form>');
  $("form", m).onsubmit = async (e) => {
    e.preventDefault();
    const options = dataOf(e.currentTarget);
    try {
      for (const key of Object.keys(options)) options[key] = Number(options[key]);
      await api("execution_limits", options);
      closeDialog();
      status("Execution limits saved");
    } catch (err) {
      $('[role="alert"]', m).textContent = err.message;
    }
  };
}

async function runDetails(r) {
  const id = r.run_id;
  const when = (t) => t ? stampOf(t) : "—";
  let live = ["queued","validating","awaiting_approval","approved","running","cancelling"].includes(r.state);
  const actions =
    (live && r.state !== "cancelling" ? '<button data-stop>Cancel execution</button>' : "") +
    (r.approval_id ? '<button data-inspect-approval>Approval details…</button>' : "") +
    (r.can_retry ? '<button data-retry>Retry once</button>' : "") +
    (r.state === "recovery_required" ?
      '<p class="notice">Check the target independently before recording the outcome. No operation will be rerun.</p>' +
      '<button data-resolve="applied">Confirmed applied</button>' +
      '<button data-resolve="not_applied">Confirmed not applied</button>' : "");
  const snapshot = (r) => facts([
    ["Operation", r.tool_id + " · v" + r.tool_version], ["Run", id],
    ["State", r.state.replaceAll("_", " ")], ["Progress", runProgress(r)],
    ["Caller", r.caller_type + " · " + r.caller_id], ["Parent", r.parent_run_id || "—"],
    ["Step", r.step || "—"], ["Previous child", r.depends_on || "—"],
    ["Created", when(r.created)], ["Started", when(r.started)], ["Finished", when(r.finished)],
    ["Duration", r.duration_ms + " ms"], ["Time limit", r.timeout + " s"],
    ["Worker CPU", r.cpu_ms == null ? "—" : r.cpu_ms.toFixed(1) + " ms"],
    ["Attempt", r.attempt], ["Retry of", r.retry_of || "—"],
    ["Approval", r.approval_id ? r.approval_id + " · " + r.approval_status : "—"],
    ["Execution attempt", r.execution_id || "—"], ["Error", r.error || "—"],
    ["Stop reason", r.reason || "—"], ["Recovery", r.recovery || "—"],
    ["Resolved by", r.resolved_by || "—"], ["Result", r.result || "—"],
  ]);
  const m = modal("Execution details", '<div data-run-facts>' + snapshot(r) +
    '</div><div class="actions">' + actions + '</div><h3>Execution and child events</h3><div data-events></div>');
  bind(m, "[data-inspect-approval]", () => reviewApproval(r.approval_id));
  bind(m, "[data-stop]", async () => {
    await api("run_cancel", {run_id:id});
    closeDialog();
    status("Cancellation requested");
  });
  bind(m, "[data-retry]", async () => {
    const next = await api("run_retry", {run_id:id});
    closeDialog();
    const reply = await collectRun(next);
    if (!reply.ok) throw Error(reply.error);
    modal("Retry result", resultView(reply.result));
  });
  for (const outcome of ["applied","not_applied"]) {
    bind(m, '[data-resolve="' + outcome + '"]', async () => {
      if (!await ask("Record verified outcome", "Confirm " + outcome.replace("_"," ") + " for " + id + "?")) return;
      await api("run_reconcile", {run_id:id, outcome});
      status("Verified outcome recorded");
    });
  }
  const target = $("[data-events]", m);
  let after = 0, rows = [];
  while (target.isConnected && $("#dialog").open) {
    const batch = await api("run_events", {run_id:id, after});
    if (live) {
      const now = await api("run_show", {run_id:id});
      if (!target.isConnected) return;
      $("[data-run-facts]", m).innerHTML = snapshot(now);
      if (["completed","failed","cancelled","interrupted","recovery_required"].includes(now.state)) {
        live = false;
        $("[data-stop]", m)?.remove();
      }
    }
    if (batch.length) {
      after = batch[batch.length - 1].cursor;
      rows = rows.concat(batch.map((e) => ({
        Time: timeOf(e.time), Operation: e.tool_id, Step: e.step || "—",
        Event: e.kind.replaceAll("_"," "), Progress: runProgress(e), Run: e.run_id
      }))).slice(-300);
      target.innerHTML = gridTable(rows, Object.keys(rows[0]));
    }
    if (!live && batch.length < 300) break;
    await new Promise((resolve) => setTimeout(resolve, 600));
  }
}

async function watchRuns(p) {
  const box = $("[data-runs]", p);
  box.innerHTML = panel("Execution monitor", "activity", '<div data-live></div>',
    '<button class="flat" data-limits>Execution limits…</button>');
  bind(box, "[data-limits]", executionLimits);
  const live = $("[data-live]", box);
  let last = "";
  do {
    try {
      const rows = await api("runs");
      const body = rows.length ?
        '<div class="table-wrap"><table class="compact"><thead><tr><th>Time</th><th>Operation</th>' +
        '<th>Caller</th><th>State</th><th>Progress</th><th>Duration</th><th>Attempt</th><th>Inspect</th></tr></thead><tbody>' +
        rows.map((r, index) => "<tr><td>" + esc(timeOf(r.created)) + "</td><td>" +
          (r.parent_run_id ? "↳ " : "") + esc(r.tool_id) + "</td><td>" + esc(r.caller_type) +
          "</td><td>" + esc(r.state.replaceAll("_", " ")) + "</td><td>" + esc(runProgress(r)) +
          "</td><td>" + r.duration_ms + " ms</td><td>" + r.attempt +
          '</td><td><button data-run="' + index + '">Details…</button></td></tr>').join("") +
        "</tbody></table></div>" : '<p class="empty">No executions recorded.</p>';
      const signature = body + rows.map(r => r.run_id + r.seq + r.can_retry).join();
      if (last !== signature) {
        last = signature;
        live.innerHTML = body;
        for (const button of $$("[data-run]", live))
          button.onclick = () => runDetails(rows[Number(button.dataset.run)]).catch((err) => status(err.message));
      }
    } catch (err) {
      live.innerHTML = errorBox(err);
      last = "";
    }
    await new Promise((resolve) => setTimeout(resolve, 800));
  } while (p.isConnected && activePage === p);
}


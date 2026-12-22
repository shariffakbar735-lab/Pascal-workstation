"use strict";
const $ = (s, p = document) => p.querySelector(s);
const $$ = (s, p = document) => Array.from(p.querySelectorAll(s));
const esc = (x) =>
  String(x ?? "").replace(
    /[&<>"']/g,
    (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[c],
  );
const pretty = (x) => (typeof x === "string" ? x : JSON.stringify(x, null, 2));
const sizeGb = (n) => (n / 1073741824).toFixed(1) + " GB";
const timeOf = (t) =>
  new Date(t * 1000).toLocaleTimeString("en-GB", { hour: "2-digit", minute: "2-digit" });
const NAV = {
  Home: ["Command Center", "Operations", "Projects", "Execution History", "Diagnostics", "Getting Started Center"],
  Development: ["Development Workbench", "AI Engineering", "Programming", "Git", "API Development", "Databases", "Project checks"],
  Cybersecurity: ["Security Laboratory", "Encoding", "Cryptography", "Network Security", "Web Security"],
  Networking: ["Network Laboratory", "DNS", "IP Utilities", "HTTP", "Network Diagnostics"],
  Containers: ["Infrastructure Workspace", "Docker", "Kubernetes", "Container Inspection"],
  Automation: ["Automation Studio", "Scripts", "Workflow Builder", "Scheduled Tasks"],
  System: ["Processes", "File Management", "Environment Variables", "System Information"],
  AI: ["AI Provider Setup Center", "AI Providers", "Model Configuration", "AI Assistant", "Tool Operator", "Agent Manager", "Agent Monitor"],
  Machines: ["Machine Manager", "Remote Worker Monitor"],
  Knowledge: ["Knowledge Home", "Collections", "Knowledge Sources", "Knowledge Search", "Memory Manager"],
  Extensions: ["SDK Documentation", "Plugin Manager", "Plugin Marketplace", "Plugin Workbench", "Plugin Tools", "Built-in Tools", "Community Plugins", "Custom Scripts", "Third-party Integrations"],
  Settings: [
    "Appearance",
    "Themes",
    "Keyboard Shortcuts",
    "Permissions",
    "Storage",
    "Network",
    "Updates",
    "General Preferences",
  ],
};
const marks = {
  Systems:"chip", "SDK Documentation":"list",
  Home: "monitor",
  "Command Center": "monitor",
  Projects: "folder",
  "Project checks": "code",
  Development: "code",
  "Development Workbench": "code",
  Cybersecurity: "shield",
  Networking: "network",
  "Network Laboratory": "network",
  "Security Laboratory": "shield",
  "Security Overview": "shield",
  "Security Configuration": "settings",
  "Security Reports": "list",
  "Assessment History": "clock",
  Containers: "box",
  "Infrastructure Workspace": "box",
  Automation: "workflow",
  System: "chip",
  AI: "ai",
  Machines: "network",
  "Machine Manager": "monitor",
  "Remote Worker Monitor": "activity",
  Knowledge: "folder",
  "Knowledge Search": "search",
  "Memory Manager": "database",
  Extensions: "plug",
  Settings: "settings",
  "Execution History": "clock",
  Diagnostics: "activity",
  Git: "git",
  Databases: "database",
  Cryptography: "hash",
  Encoding: "code",
  DNS: "network",
  "Workflow Builder": "workflow",
  "File Management": "folder",
  Processes: "activity",
  Storage: "disk",
  "Built-in Tools": "tools",
  "Scheduled Tasks": "clock",
  "AI Providers": "keys",
  "Automation Studio":"workflow", "Getting Started Center":"list", "AI Provider Setup Center":"keys",
};
function mark(name) {
  return marks[name] || marks[parentOf(name)] || "folder";
}
function parentOf(name) {
  return Object.keys(NAV).find((key) => NAV[key].includes(name)) || name;
}
const pages = new Map(),
  openGroups = new Set(["Home"]),
  tabs = ["Command Center"];
let current = "Command Center",
  state,
  activePage,
  termHistory = [],
  termIndex = 0,
  nativeTerm,
  nativeTimer,
  nativeActive = false;
let token = location.hash.slice(1) || sessionStorage.getItem("pascal.session");
if (token) {
  sessionStorage.setItem("pascal.session", token);
  history.replaceState(null, "", location.pathname);
}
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
  return response.json();
}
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
let slowRequests=0;
async function api(op, data = {}, observe) {
  let busy=false;
  const timer=setTimeout(()=>{
    busy=true;
    slowRequests++;
    document.body.classList.add("waiting");
  },450);
  try{return await requestDesktop(op,data,observe);}
  finally{
    clearTimeout(timer);
    if(busy&&!--slowRequests)document.body.classList.remove("waiting");
  }
}
async function requestDesktop(op, data, observe) {
  let message = await rpc(op === "run" ? "submit_run" : op, data);
  if (op === "run" && message.ok) message = await collectRun(message.result, observe);
  if (
    message.code === "approval_required" &&
    ["run", "ai_run", "shell_open", "clear_history", "export","provider_guide"].includes(op) &&
    !data.approval_id
  ) {
    const decision = await reviewApproval(message.approval_id, true);
    if (decision !== "approved") throw Error("Operation " + decision + ".");
    return api(op, { ...data, approval_id: message.approval_id }, observe);
  }
  if (!message.ok) throw Object.assign(Error(message.error),{result:message.result});
  return message.result;
}
function status(s) {
  $("#statusText").textContent = s;
}
function btn(label, action, attrs = "", cls = "") {
  return (
    '<button type="button" class="' +
    cls +
    '" data-act="' +
    action +
    '" ' +
    attrs +
    ">" +
    label +
    "</button>"
  );
}
function goBtn(name, label = name, cls = "") {
  return btn(label, "open", 'data-name="' + esc(name) + '"', cls);
}
function panel(name, ico, body, right = "") {
  return (
    '<section class="panel"><div class="panel-head">' +
    icon(ico, 16) +
    "<h2>" +
    esc(name) +
    '</h2><span class="right">' +
    right +
    "</span></div>" +
    body +
    "</section>"
  );
}
function heading(name, description = "") {
  return (
    '<div class="heading">' +
    icon(mark(name), 32) +
    "<div><h1>" +
    esc(name) +
    "</h1>" +
    (description ? "<p>" + esc(description) + "</p>" : "") +
    "</div>"+contextHelp(name)+"</div>"
  );
}
function facts(rows) {
  return (
    '<dl class="facts">' +
    rows
      .map(([k, v]) => '<div class="fact"><dt>' + esc(k) + "</dt><dd>" + esc(v) + "</dd></div>")
      .join("") +
    "</dl>"
  );
}
function gridTable(rows, columns) {
  if (!rows.length) return '<p class="empty">No entries returned.</p>';
  return (
    '<div class="table-wrap"><table><thead><tr>' +
    columns.map((k) => "<th>" + esc(k) + "</th>").join("") +
    "</tr></thead><tbody>" +
    rows
      .map(
        (row) =>
          "<tr>" +
          columns
            .map(
              (k) => "<td>" + esc(typeof row[k] === "object" ? pretty(row[k]) : row[k]) + "</td>",
            )
            .join("") +
          "</tr>",
      )
      .join("") +
    "</tbody></table></div>"
  );
}
function resultView(value) {
  if (
    Array.isArray(value) &&
    value.length &&
    value.every((x) => x && typeof x === "object" && !Array.isArray(x))
  )
    return gridTable(value, Object.keys(value[0]));
  if (value && Array.isArray(value.columns) && value.columns.length)
    return (
      '<div class="table-wrap"><table><thead><tr>' +
      value.columns.map((k) => "<th>" + esc(k) + "</th>").join("") +
      "</tr></thead><tbody>" +
      value.rows
        .map((row) => "<tr>" + row.map((x) => "<td>" + esc(x) + "</td>").join("") + "</tr>")
        .join("") +
      '</tbody></table></div><p class="note-line">' +
      value.rows.length +
      " rows" +
      (value.truncated ? " (truncated)" : "") +
      "</p>"
    );
  if (value?.status && value.elapsed_ms !== undefined)
    return (
      facts([
        ["Status", value.status + " " + value.reason],
        ["Response time", value.elapsed_ms + " ms"],
      ]) +
      '<details class="pad"><summary>Response headers</summary><pre class="output">' +
      esc(value.headers.map((h) => h.join(": ")).join("\n")) +
      '</pre></details><pre class="output">' +
      esc(value.body || "(Empty body)") +
      "</pre>"
    );
  return '<pre class="output">' + esc(pretty(value) || "(Empty result)") + "</pre>";
}
function errorBox(e) {
  return '<div role="alert" class="error">' + esc(e.message || e) + "</div>";
}
function modal(title, html) {
  const d = $("#dialog");
  if (d.open) d.close();
  $("#dialogTitle").innerHTML = esc(title) + btn("×", "dialog-close", 'aria-label="Close dialog"');
  $("#dialogBody").innerHTML = html;
  d.showModal();
  return $("#dialogBody");
}
function closeDialog() {
  if ($("#dialog").open) $("#dialog").close();
}
function ask(title, message, label = "Continue") {
  return new Promise((resolve) => {
    const m = modal(
      title,
      "<p>" +
        esc(message) +
        '</p><div class="actions">' +
        btn(esc(label), "accept", "", "primary") +
        btn("Cancel", "dialog-close") +
        "</div>",
    );
    let accepted = false;
    $("#dialog").addEventListener("close", () => resolve(accepted), { once: true });
    $('[data-act="accept"]', m).onclick = () => {
      accepted = true;
      closeDialog();
    };
  });
}
function askText(title, label, initial = "") {
  return new Promise((resolve) => {
    const m = modal(
      title,
      '<form><label class="field"><span>' +
        esc(label) +
        '</span><input name="name" maxlength="100" required value="' +
        esc(initial) +
        '"></label><div class="actions"><button class="primary">Save</button>' +
        btn("Cancel", "dialog-close") +
        "</div></form>",
    );
    let value = null;
    $("#dialog").addEventListener("close", () => resolve(value), { once: true });
    $("form", m).onsubmit = (e) => {
      e.preventDefault();
      value = e.target.elements.name.value.trim();
      closeDialog();
    };
  });
}
function applyPrefs() {
  const p = state.prefs,
    r = document.documentElement;
  r.classList.toggle("dark", p.theme === "Classic dark");
  r.classList.toggle("dense", p.density === "Compact");
  const colors = { Navy: "#233c6a", Cobalt: "#244c86", Slate: "#3e4b62", Plum: "#544060" };
  r.style.setProperty("--navy", colors[p.accent] || colors.Navy);
  r.style.setProperty("--accent", colors[p.accent] || "#344f82");
  r.style.setProperty(
    "--font",
    p.font === "Arial"
      ? "Arial,sans-serif"
      : p.font === "System"
        ? "system-ui,sans-serif"
        : 'Tahoma,"Segoe UI",Arial,sans-serif',
  );
  if (p.sidebar) r.style.setProperty("--sidebar", Math.max(145, Math.min(370, p.sidebar)) + "px");
  if (p.terminalSize)
    r.style.setProperty(
      "--terminal",
      Math.max(100, Math.min(rightDock()?innerWidth*0.45:innerHeight * 0.65, p.terminalSize)) + "px",
    );
  r.style.setProperty("--termfont", (Number(p.terminalFont) || 13) + "px");
  standardView();
}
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
}
function drawTabs() {
  $("#tabs").innerHTML = tabs
    .map(
      (name) =>
        '<div class="tab ' +
        (name === current ? "sel" : "") +
        '">' +
        icon(mark(name), 14) +
        btn(
          esc(name==="Command Center"?"Home":name),
          "open",
          'role="tab" aria-selected="' + (name === current) + '" data-name="' + esc(name) + '"',
          "tabname",
        ) +
        (name !== "Command Center"
          ? btn(
              "×",
              "close-tab",
              'data-name="' + esc(name) + '" aria-label="Close ' + esc(name) + '"',
              "tabclose",
            )
          : "") +
        "</div>",
    )
    .join("");
}
function openPage(name, toolId) {
  closeDialog();
  hideMenu();
  document.body.classList.remove("nav-visible");
  if (toolId) {
    selectedTools[name] = toolId;
    if (pages.get(name)?.selectTool) pages.get(name).selectTool(toolId);
    else pages.delete(name);
  }
  if (current !== name) activePage?.leave?.();
  current = name;
  if (NAV.Machines.includes(name) || NAV.Knowledge.includes(name) || ["Permissions","Execution History","Projects","Agent Manager","Agent Monitor","Security Laboratory"].includes(name)) pages.delete(name);
  const group=destination(name);
  if(state.prefs.navigation==="Contextual" && !openGroups.has(group)){
    openGroups.clear();
    openGroups.add(group);
  }
  if (!tabs.includes(name)) tabs.push(name);
  drawTree();
  drawTabs();
  let page = pages.get(name);
  if (!page) {
    page = document.createElement("article");
    page.dataset.page = name;
    pages.set(name, page);
    render(page, name);
  }
  $("#content").replaceChildren(page);
  activePage = page;
  page.resumeStudio?.();
  if(name==="Command Center")syncHome(page);
  $("#content").scrollTop = 0;
  $(".tab.sel")?.scrollIntoView({ block: "nearest", inline: "nearest" });
  status("Ready");
}
function redraw(name = current) {
  if (pages.get(name)?.reloadWorkbench) return pages.get(name).reloadWorkbench();
  pages.delete(name);
  if (name === current) openPage(name);
}
function closeTab(name) {
  if (pages.get(name)?.dirty?.()) return status("Save or close edited files and finish active tasks before closing this workspace.");
  pages.get(name)?.dispose?.();
  if (name === "Command Center") return;
  const index = tabs.indexOf(name);
  tabs.splice(index, 1);
  pages.delete(name);
  if (current === name) openPage(tabs[Math.max(0, index - 1)]);
  else drawTabs();
}
function toolBy(id) {
  return state.tools.find((t) => t.id === id);
}
function openTool(id) {
  const t = toolBy(id);
  if(!t) return status("This tool is no longer available. Refresh the workspace.");
  if(t.group==="Automation Studio")return openPage(t.group,["studio.health","studio.timeline","studio.durable"].includes(id)?"studio:10":"studio:0");
  openPage(t.group, id);
}
function crumb(name) {
  return name==="Command Center"?"":'<div class="breadcrumb">'+icon(mark(destination(name)),14)+esc(destination(name))+'</div>';
}
function render(p, name) {
  p.innerHTML = crumb(name);
  if (name === "Command Center") {
    home(p);
    return;
  }
  if (name === "Execution History" || name === "Diagnostics") {
    activityPage(p, name);
    return;
  }
  if(name==="Operations")return operationsPage(p,selectedTools[name]);
  if(name==="AI Engineering")return aiEngineeringPage(p,selectedTools[name]);
  if(name==="SDK Documentation")return sdkReference(p);
  if(groupMap[name]){
    p.insertAdjacentHTML("beforeend",heading(name)+'<div class="section-list">'+groupPages(name).map(n=>sideLink(n)).join("")+'</div>');
    return;
  }
  if (NAV[name]) {
    p.insertAdjacentHTML("beforeend", heading(name) + sectionLinks(NAV[name]));
    return;
  }
  workspace(p, name);
}
function sectionLinks(names) {
  return (
    '<div class="section-list">' +
    names
      .map((n) => goBtn(n, icon(mark(n), 24) + "<span><b>" + esc(n) + "</b></span>", "launch"))
      .join("") +
    "</div>"
  );
}
function depsTable() {
  return (
    '<div class="table-wrap"><table class="compact"><thead><tr><th>Component</th><th>Status</th><th>Details</th></tr></thead><tbody>' +
    [
      ["Local engine", "Ready", "v" + state.version, "chip"],
      ...state.deps.map((d) => [
        d.name,
        d.status,
        d.version?.replace(/^(git version |Python |Docker version )/i, "").split(",")[0] || "",
        d.binary === "git" ? "git" : d.binary === "python" ? "code" : "box",
        d.binary,
      ]),
      [
        "AI provider",
        state.provider ? "Configured" : "Optional",
        state.provider?.kind || "Configure",
        "ai",
        "ai",
      ],
    ]
      .map(
        ([name, st, ver, ic, binary]) =>
          '<tr><td><span class="cell-icon">' +
          icon(ic, 15) +
          esc(name) +
          '</span></td><td><span class="state ' +
          (st === "Ready" || st === "Configured" ? "" : st === "Optional" ? "off" : "missing") +
          '">' +
          esc(st) +
          "</span></td><td>" +
          (binary === "ai"
            ? goBtn("AI Providers", esc(ver), "guide")
            : ver
              ? "<code>" + esc(ver) + "</code>"
              : btn("Install guide", "guide", 'data-binary="' + esc(binary) + '"', "guide")) +
          "</td></tr>",
      )
      .join("") +
    "</tbody></table></div>"
  );
}
function activityPage(p, name) {
  const rows = state.history
    .filter((r) => name !== "Diagnostics" || !r.ok)
    .map((r) => ({
      Time: stampOf(r.time),
      Operation: r.tool,
      Interface: r.source,
      Result: r.ok ? "Completed" : r.detail === "PendingApproval" ? "Review requested" :
        r.error_code === "cancelled" ? "Cancelled" : r.error_code === "timeout" ? "Timed out" :
        r.error_code === "interrupted" ? "Interrupted" : "Failed",
      Duration: r.ms + " ms",
      Details: r.detail,
      Run: r.run_id || "—",
      Approval: r.approval_id || "—",
    }));
  p.insertAdjacentHTML(
    "beforeend",
    heading(
      name,
      name === "Diagnostics"
        ? "Recorded tool failures in this local workspace."
        : "Local execution records, newest first.",
    ) +
      (name === "Execution History" ? '<div data-runs class="spaced"></div>' : "") +
      panel(
        "Execution log",
        "list",
        rows.length
          ? gridTable(rows, Object.keys(rows[0]))
          : '<p class="empty">' +
              (name === "Diagnostics"
                ? "No tool failures recorded."
                : "No execution history recorded.") +
              "</p>",
        btn("Refresh", "refresh", "", "flat"),
      ),
  );
  if (name === "Execution History") watchRuns(p);
}
function showMenu(anchor, items, x = null, y = null) {
  const menu = $("#menu");
  menu.innerHTML = items
    .map(([label, action, name, key]) =>
      btn(
        esc(label) + (key && state.prefs.shortcuts!==false ? "<kbd>" + esc(action==="palette"?state.prefs.paletteKey:key) + "</kbd>" : ""),
        action,
        'data-name="' + esc(name || "") + '"',
      ),
    )
    .join("");
  menu.hidden = false;
  const rect = anchor?.getBoundingClientRect();
  menu.style.left = Math.max(0, Math.min(x ?? rect.left, innerWidth - menu.offsetWidth - 3)) + "px";
  menu.style.top =
    Math.max(0, Math.min(y ?? rect.bottom, innerHeight - menu.offsetHeight - 3)) + "px";
  $("button", menu)?.focus();
}
function hideMenu() {
  $("#menu").hidden = true;
}
const MENUS = {
  File: [
    ["Command Center", "open", "Command Center"],
    ["First-launch setup…", "setup"],
    ["Preferences…", "open", "General Preferences"],
  ],
  Workspace: Object.keys(groupMap).map((n) => [n, "open", n]),
  Tools: [
    ["Find a tool…", "palette", "", "Ctrl K"],
    ["Built-in tools", "open", "Built-in Tools"],
    ["Workflow builder", "open", "Workflow Builder"],
    ["Dependency detection", "open", "Environment Variables"],
  ],
  View: [
    ["Toggle terminal", "terminal", "", "Ctrl \u0060"],
    ["Refresh workspace", "refresh", "", "F5"],
    ["Appearance", "open", "Appearance"],
    ["Execution history", "open", "Execution History"],
  ],
  Help: [
    ["Getting Started Center", "open", "Getting Started Center"],
    ["CLI reference", "help"],
    ["Keyboard shortcuts", "open", "Keyboard Shortcuts"],
    ["About PASCAL", "about"],
  ],
};
async function refresh() {
  const saved = current;
  status("Reading local workstation…");
  const next = await api("state");
  if (state.epoch !== next.epoch) return location.reload();
  state = next;
  syncExtensionNav();
  pages.delete("Command Center");
  pages.delete("Execution History");
  pages.delete("Diagnostics");
  if (current === saved) redraw(saved);
  status("Workspace refreshed");
}
async function afterRun() {
  state.history = await api("history");
  pages.delete("Execution History");
  pages.delete("Diagnostics");
  const h = pages.get("Command Center");
  if (h && h.isConnected) syncHome(h);
}
async function exportFile(filename, value) {
  const text = pretty(value);
  if (state.native) {
    const r = await api("export", { name: filename, text });
    if (r.saved) status("File exported");
    return;
  }
  const url = URL.createObjectURL(new Blob([text], { type: "text/plain;charset=utf-8" }));
  const a = document.createElement("a");
  a.href = url;
  a.download = filename;
  a.click();
  setTimeout(() => URL.revokeObjectURL(url), 2000);
}
function setTerminal(open) {
  $("#terminal").hidden = !open;
  $("#termSplit").hidden = !open;
  if (open) {
    if (nativeActive) nativeTerm?.focus();
    else $("#command").focus();
  }
}
function showCli() {
  nativeActive = false;
  $("#nativePane").hidden = true;
  $("#cliPane").hidden = false;
  $("#cliMode").classList.add("chosen");
  $("#nativeMode").classList.remove("chosen");
  $("#command").focus();
}
async function showNative() {
  if (!nativeTerm) {
    await api("shell_open");
    nativeTerm = new Terminal({
      fontFamily: "Courier New",
      fontSize: 13,
      theme: { background: "#000000", foreground: "#49ed69", cursor: "#49ed69" },
      cursorBlink: true,
      convertEol: false,
      scrollback: 1000,
    });
    nativeTerm.open($("#nativePane"));
    let writes = Promise.resolve();
    nativeTerm.onData((text) => {
      writes = writes.then(() => api("shell_write", { text })).catch((e) => status(e.message));
    });
    const poll = async () => {
      try {
        const r = await api("shell_poll");
        if (r.output) nativeTerm.write(r.output);
        if (r.closed) {
          nativeTerm.writeln("\r\n[Shell exited]");
          nativeTimer = null;
          return;
        }
        nativeTimer = setTimeout(poll, 100);
      } catch (e) {
        status(e.message);
      }
    };
    poll();
  } else if (nativeTimer === null) {
    nativeTerm.dispose();
    nativeTerm = null;
    return showNative();
  }
  nativeActive = true;
  $("#nativePane").hidden = false;
  $("#cliPane").hidden = true;
  $("#cliMode").classList.remove("chosen");
  $("#nativeMode").classList.add("chosen");
  resizeNative();
  nativeTerm.focus();
}
function resizeNative() {
  if (!nativeTerm || !nativeActive) return;
  const r = $("#nativePane").getBoundingClientRect();
  if (!r.width) return;
  const cols = Math.max(12, Math.floor((r.width - 28) / 7.9)),
    rows = Math.max(3, Math.floor((r.height - 15) / 15));
  nativeTerm.resize(cols, rows);
  api("shell_resize", { rows, cols }).catch((e) => status(e.message));
}
function split(handle, horizontal) {
  const set = (v) => {
    const key = horizontal ? "--sidebar" : "--terminal";
    document.documentElement.style.setProperty(key, v + "px");
    return v;
  };
  const clamp = (v) =>
    horizontal ? Math.max(185, Math.min(370, v)) : Math.max(105, Math.min(rightDock()?innerWidth*0.45:innerHeight * 0.65, v));
  const save = (v) =>
    preferences(horizontal ? { sidebar: v } : { terminalSize: v }).catch((e) => status(e.message));
  handle.onpointerdown = (e) => {
    e.preventDefault();
    handle.setPointerCapture(e.pointerId);
    let last;
    handle.onpointermove = (ev) => {
      last = set(clamp(horizontal ? ev.clientX - 4 : rightDock()?innerWidth-ev.clientX:innerHeight - ev.clientY - 25));
    };
    handle.onpointerup = () => {
      handle.onpointermove = null;
      handle.onpointerup = null;
      if (last) save(last);
      resizeNative();
    };
  };
  handle.onkeydown = (e) => {
    if (!["ArrowLeft", "ArrowRight", "ArrowUp", "ArrowDown"].includes(e.key)) return;
    e.preventDefault();
    const val =
      (horizontal ? $("#sidebar").offsetWidth : rightDock()?$("#terminal").offsetWidth:$("#terminal").offsetHeight) +
      ((!horizontal&&rightDock()?e.key==="ArrowLeft":["ArrowRight", "ArrowUp"].includes(e.key)) ? 12 : -12);
    save(set(clamp(val)));
    resizeNative();
  };
}
function bindShell() {
  $("#menubar").innerHTML = Object.keys(MENUS)
    .map((k) => btn(esc(k), "menu", 'data-name="' + k + '" aria-haspopup="menu"'))
    .join("");
  $("#toolbar").innerHTML =
    btn(icon("list"),"toggle-nav",'id="navToggle" aria-label="Toggle sidebar" title="Toggle sidebar"')+
    goBtn("Command Center",icon("home")+"<span>Home</span>","home-action")+
    goBtn("Projects",icon("folder")+"<span>Projects</span>","project-action")+
    btn(icon("terminal")+"<span>Terminal</span>","terminal",'aria-label="Terminal" title="Terminal"')+
    goBtn("Workflow Builder",icon("workflow")+"<span>Workflows</span>","optional")+
    goBtn("Execution History",icon("clock")+"<span>History</span>","optional")+
    btn(icon("refresh"),"refresh",'aria-label="Refresh" title="Refresh (F5)"',"low")+
    btn(icon("search")+'<span>Find a tool…</span><kbd id="paletteShortcut"></kbd>',"palette",'aria-label="Command palette" title="Command palette"',"search-trigger push")+
    btn(icon("settings")+"<span>Settings</span>","settings",'aria-label="Settings" title="Settings"');
  for(const el of $$("#toolbar button[data-act=open]")){
    el.setAttribute("aria-label",el.textContent);
    el.title=el.textContent;
  }
  installInterface();
  $("#collapseTree").onclick = () => {
    openGroups.clear();
    drawTree();
  };
  $("#termClose").onclick = () => setTerminal(false);
  $("#cliMode").onclick = showCli;
  $("#nativeMode").onclick = () => showNative().catch((e) => status(e.message));
  if (state.project) {
    $(".titlebar small").textContent = state.project.name.slice(0,40);
    $("#nativeMode").disabled = true;
    $("#nativeMode").title = "Native shells require Global mode";
  }
  $("#termOut").textContent = "PASCAL CLI " + state.version + "   Type 'help' for commands.\n";
  showCli();
  $("#commandLine").onsubmit = async (e) => {
    e.preventDefault();
    const input = $("#command"),
      line = input.value.trim();
    if (!line || input.readOnly) return;
    input.value = "";
    input.readOnly = true;
    termHistory.push(line);
    termIndex = termHistory.length;
    const out = $("#termOut");
    out.textContent += "pascal> " + line + "\n";
    try {
      if (line === "clear") out.textContent = "";
      else out.textContent += pretty(await api("terminal", { line })) + "\n";
    } catch (err) {
      out.textContent += "Error: " + err.message + "\n";
    } finally {
      input.readOnly = false;
      out.textContent = out.textContent.slice(-80000);
      $("#cliPane").scrollTop = $("#cliPane").scrollHeight;
      afterRun().catch((e) => status(e.message));
    }
  };
  $("#command").onkeydown = (e) => {
    const i = e.target;
    if (["ArrowUp", "ArrowDown"].includes(e.key)) {
      e.preventDefault();
      termIndex = Math.min(
        termHistory.length,
        Math.max(0, termIndex + (e.key === "ArrowUp" ? -1 : 1)),
      );
      i.value = termHistory[termIndex] || "";
    }
    if (e.key === "Tab" && i.value) {
      const words = i.value.split(" "),
        last = words.pop(),
        hits = state.tools.map((t) => t.id).filter((id) => id.startsWith(last));
      if (hits.length) {
        e.preventDefault();
        i.value = [...words, hits[0]].join(" ") + " ";
      }
    }
  };
  split($("#sideSplit"), true);
  split($("#termSplit"), false);
  document.addEventListener("click", async (e) => {
    const b = e.target.closest("[data-act],[data-group]");
    if (!e.target.closest("#menu,#menubar")) hideMenu();
    if (!b) return;
    if (b.dataset.group) {
      const g = b.dataset.group;
      if (openGroups.has(g)) openGroups.delete(g);
      else openGroups.add(g);
      drawTree();
      $('[data-group="'+g+'"]')?.focus();
      return;
    }
    const a = b.dataset.act,
      n = b.dataset.name;
    if (a !== "menu") hideMenu();
    if(a==="context-help") return showHelp(n);
    try {
      if(["settings","navigate","toggle-nav","more","open-project","switch-scope"].includes(a))handleInterfaceAction(a,b);
      else if (a === "open") openPage(n);
      else if (a === "infra-module") openPage("Infrastructure Workspace",b.dataset.id);
      else if (a === "tool") openTool(b.dataset.id);
      else if (a === "close-tab") closeTab(n);
      else if (a === "menu") showMenu(b, MENUS[n]);
      else if (a === "palette") palette();
      else if (a === "refresh") await refresh();
      else if (a === "terminal") setTerminal($("#terminal").hidden);
      else if (a === "dialog-close") closeDialog();
      else if (a === "setup") wizard();
      else if (a === "guide") await api("install_guide", { binary: b.dataset.binary });
      else if (a === "help") await showCliReference();
      else if (a === "about")
        modal(
          "About PASCAL",
          "<h2>PASCAL Workstation</h2><p>Version " +
            esc(state.version) +
            " · Local technical tools for development, system inspection and automation.</p>" +
            facts([
              ["Engine", "Python"],
              ["Storage", "SQLite"],
              ["License", "MIT"],
            ]),
        );
    } catch (err) {
      status(err.message);
      modal("Workstation error", errorBox(err));
    }
  });
  document.addEventListener("contextmenu", (e) => {
    const node = e.target.closest("[data-group],.tree-child,.tab");
    if (!node) return;
    e.preventDefault();
    const n = node.dataset.group || node.dataset.name || $(".tabname", node)?.dataset.name;
    const items = [["Open " + n, "navigate", n]];
    if (tabs.includes(n) && n !== "Command Center") items.push(["Close workspace", "close-tab", n]);
    showMenu(null, items, e.clientX, e.clientY);
  });
  window.addEventListener("keydown", (e) => {
    if(e.key==="Escape"){hideMenu();document.body.classList.remove("nav-visible");}
    if($("#dialog").open||e.defaultPrevented)return;
    if (state.prefs.shortcuts === false) return;
    if((e.ctrlKey||e.metaKey)&&e.key===","){e.preventDefault();preferenceEditor();return;}
    if ((e.ctrlKey || e.metaKey) && (state.prefs.paletteKey==="Ctrl+K"?
        e.key.toLowerCase()==="k"&&!e.shiftKey:e.key.toLowerCase()==="p"&&e.shiftKey)) {
      e.preventDefault();
      palette();
    }
    if (e.ctrlKey && e.code === "Backquote") {
      e.preventDefault();
      setTerminal($("#terminal").hidden);
    }
    if (e.key === "F5") {
      e.preventDefault();
      refresh().catch((err) => status(err.message));
    }
  });
  window.addEventListener("resize", standardView);
}
async function boot() {
  try {
    state = await api("state");
    syncExtensionNav();
    bindShell();
    applyPrefs();
    resetTree();
    const preferred=state.project?state.prefs.projectStart:sessionStorage.getItem("pascal.projects")?"Projects":state.prefs.startup;
    openPage(state.prefs.setup&&Object.values(NAV).flat().includes(preferred)?preferred:"Command Center");
    sessionStorage.removeItem("pascal.projects");
    $("#footTools").textContent = state.tools.length + " registered tools";
    if (["CLI-first", "Hybrid"].includes(state.prefs.mode)) setTerminal(true);
    if (!state.prefs.setup) wizard();
    const clock = () =>
      ($("#clock").textContent = new Date().toLocaleTimeString("en-GB", { hour12: false }));
    clock();
    setInterval(clock, 1000);
    let polling = false;
    setInterval(async () => {
      if (document.hidden || current !== "Command Center" || polling) return;
      polling = true;
      try {
        Object.assign(state.system, await api("metrics"));
        const box = $("[data-metrics]", activePage);
        if(box && current==="Command Center"){
          box.innerHTML = meters(state.system);
          await syncHome(activePage);
        }
      } catch (e) {
        status(e.message);
      } finally {
        polling = false;
      }
    }, 5000);
  } catch (e) {
    $("#content").innerHTML = errorBox(e);
    status("Startup failed");
  }
}
document.addEventListener("DOMContentLoaded", boot);

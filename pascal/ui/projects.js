"use strict";

function projectAction(action, data = {}) {
  return api("project", { action, ...data });
}

async function switchProject(id) {
  if (pages.get("Development Workbench")?.dirty?.()) throw Error("Save or close edited files and finish active tasks in Development Workbench first.");
  if (pages.get("Infrastructure Workspace")?.dirty?.()) throw Error("Finish infrastructure operations and save or discard configuration changes first.");
  await api("project_switch", { id });
  // A new document clears request buffers, previews, console and editor state.
  sessionStorage.setItem("pascal.projects", "1");
  location.reload();
}

function projectCommand(el, handler) {
  el.onclick = async (e) => {
    e.preventDefault();
    el.disabled = true;
    try {
      await handler();
    } catch (error) {
      modal("Project operation", errorBox(error));
    } finally {
      el.disabled = false;
    }
  };
}

function projectPage(p) {
  if (state.project) return engineeringPage(p, state.project);
  const directory = '<span class="path-field">' + inp("root", "", "text", true) +
    (state.native ? '<button type="button" data-folder>Browse…</button>' : "") + "</span>";
  setPage(p, heading("Projects", "Register a local directory or open an existing project. Global tools remain available.") +
    '<div class="workgrid">' +
    panel("Project directory", "folder", '<form class="pad" data-register>' +
      label("Project name", inp("name"), "Leave blank to use the folder name.") +
      label("Project directory", directory, "Use an existing folder, including an empty folder for a new project.") +
      '<div class="actions"><button class="primary">Create project</button>' +
      '<button type="button" data-discover>Discover…</button></div>' +
      '<details class="pad"><summary>Import project profile</summary>' +
      label("Portable JSON file", '<input type="file" accept=".json" data-manifest>') +
      '<button type="button" data-import>Import into selected directory</button></details></form>') +
    panel("Recent projects", "clock", '<div data-recent></div>') + "</div>" +
    '<div class="spaced" data-found></div>');
  const form = $("[data-register]", p);
  bind(p,"[data-folder]",async () => {
    const path = await api("browse",{mode:"folder"});
    if (path) form.elements.root.value = path;
  });
  form.onsubmit = async (e) => {
    e.preventDefault();
    try {
      const entry = await projectAction("create",dataOf(form));
      await switchProject(entry.id);
    } catch (err) { modal("Project registration", errorBox(err)); }
  };
  bind(p, "[data-import]", async () => {
    const file = $("[data-manifest]", p).files[0];
    if (!file || file.size > 1000000) throw Error("Choose a project JSON file up to 1 MB.");
    const entry = await projectAction("import", { ...dataOf(form), manifest: jsonValue(await file.text()) });
    await switchProject(entry.id);
  });
  bind(p, "[data-discover]", async () => {
    const box = $("[data-found]", p);
    box.innerHTML = '<p class="empty">Reading project markers…</p>';
    const found = await projectAction("discover", {root:form.elements.root.value});
    box.innerHTML = panel("Discovered projects","folder",found.length ?
      '<div class="table-wrap"><table><thead><tr><th>Directory</th><th>Technology</th><th>Markers</th><th>Register</th></tr></thead><tbody>' +
      found.map((item,i) => '<tr><td>' + esc(item.root) + '</td><td>' + esc(item.technologies.join(", ")) +
        '</td><td>' + esc(item.markers.join(", ")) + '</td><td><button data-found-id="' + i + '">Import</button></td></tr>').join("") +
      "</tbody></table></div>" : '<p class="empty">No recognized markers in the search area.</p>',"READ ONLY");
    for (const b of $$("[data-found-id]",box)) projectCommand(b,async () => {
      const match = found[Number(b.dataset.foundId)];
      const entry = await projectAction("import",{root:match.root,name:match.name});
      await switchProject(entry.id);
    });
  });
  loadProjects(p);
}

async function loadProjects(p) {
  const box = $("[data-recent]", p);
  try {
    const items = await api("project_list");
    box.innerHTML = items.length ?
      '<div class="table-wrap"><table class="compact"><thead><tr><th>Project</th><th>Last opened</th><th>Actions</th></tr></thead><tbody>' +
      items.map((item,i) => '<tr><td>' + esc(item.name) + (item.archived ? " (archived)" : "") +
        "</td><td>" + esc(item.opened ? stampOf(item.opened) : "—") +
        '</td><td><div class="actions">' + (item.archived ? ["Restore","Remove"] : ["Open","Export","Archive"]).map(action =>
          '<button data-index="' + i + '" data-project-action="' + action + '">' + action + '</button>').join("") +
        "</div></td></tr>").join("") + "</tbody></table></div>" :
      '<p class="empty">No registered projects. Choose a directory to begin.</p>';
    for (const b of $$("[data-project-action]",box)) projectCommand(b,async () => {
      const action = b.dataset.projectAction.toLowerCase();
      const entry = items[Number(b.dataset.index)];
      const id = entry.id;
      if (action === "open") return switchProject(id);
      if (action === "export") return exportFile("pascal-project.json", await projectAction("export",{id}));
      if (action === "remove") {
        const confirmation = await askText("Remove archived registration",
          "This removes project settings, saved workflows and credentials. Files on disk are kept. Enter the project ID " + id);
        if (!confirmation) return;
        await projectAction(action,{id,confirmation});
      } else {
        if (action === "archive" && !await ask("Archive project","Suspend " + entry.name + " and cancel open approvals? Files remain in place.","Archive")) return;
        await projectAction(action,{id});
      }
      await loadProjects(p);
    });
  } catch (err) { box.innerHTML = errorBox(err); }
}

function engineeringPage(p, item) {
  const profile = item.profile;
  const launch = (id,name) => btn(esc(name),"tool",'data-id="' + id + '"');
  const current = profile.network && state.prefs.network !== false ? "Enabled" : "Disabled";
  const writes = profile.modifications && state.prefs.modifications !== false ? "Approval required" : "Disabled";
  setPage(p, heading("Engineering · " + item.name, item.root) +
    '<div class="actions"><button data-global>Global mode</button>' +
    '<button data-switch-project>Switch project…</button><button data-config>Project settings…</button>' +
    '<button data-keys>Project tokens…</button></div><div class="workgrid">' +
    panel("Project profile","folder", facts([
      ["Project ID",item.id], ["Description",profile.description || "—"],
      ["Environment",profile.environment || "Unspecified"], ["Git repository",profile.repository],
      ["GitHub",profile.github || "Unassociated"], ["GitHub account",profile.github_account || "—"],
      ["Network",current], ["Modifications",writes],
      ["Read review",profile.review_reads ? "Enabled" : "Standard"], ["Revision",item.revision],
    ])) +
    panel("Engineering tools","code",'<div class="pad"><div class="actions">' +
      goBtn("Development Workbench","Open workbench","primary") + goBtn("AI Engineering") + goBtn("Operations") + goBtn("Infrastructure Workspace") + launch("files.list","File explorer") + goBtn("Programming","Development") +
      btn("PASCAL terminal","terminal") + goBtn("Git","Git Manager") +
      launch("project.tests","Testing") + launch("project.debug","Diagnostics") +
      launch("project.dependencies","Dependencies") + goBtn("API Development","API testing") +
      goBtn("Databases","Database Explorer") + goBtn("Workflow Builder","Workflows") +
      goBtn("Execution History","Execution history") + goBtn("Permissions","Approvals") +
      goBtn("AI Providers","AI Providers") + goBtn("AI Assistant","AI Assistant") +
      goBtn("Machine Manager","Machines") + goBtn("Knowledge Home","Knowledge") + goBtn("Agent Manager","Agent Manager") + goBtn("Agent Monitor","Agent Monitor") +
      '</div><p>Relative paths start at the project root. Machine-wide tools and native shells require Global mode.</p>' +
      '<p>Testing reads a local JSON assertion suite. Diagnostics checks Python, JSON and TOML without executing source.</p></div>') +
    '</div><div class="workgrid spaced">' +
    panel("Pinned paths","folder",'<div class="pad" data-pins></div>') +
    panel("Project activity","clock",'<div data-project-events></div>') + "</div>");
  bind(p,"[data-global]",()=>switchProject(""));
  bind(p,"[data-switch-project]",async () => {
    const projects = (await api("project_list")).filter(r => !r.archived && r.id !== item.id);
    const m = modal("Switch project", '<div class="actions">' +
      projects.map((row,i)=>'<button data-select="' + i + '">' + esc(row.name) + '</button>').join("") +
      '<button data-global>Global mode</button></div>');
    bind(m,"[data-global]",()=>switchProject(""));
    for (const b of $$("[data-select]",m)) projectCommand(b,()=>switchProject(projects[Number(b.dataset.select)].id));
  });
  bind(p,"[data-config]",()=>projectSettings(item));
  bind(p,"[data-keys]",projectKeys);
  const pins = $("[data-pins]",p);
  pins.innerHTML = profile.references.length ? profile.references.map((path,i) =>
    '<div class="actions"><button data-pin="' + i + '">Open</button><span>' + esc(path) + '</span></div>').join("") :
    '<p class="empty">Add files and directories in Project settings.</p>';
  for (const b of $$("[data-pin]",pins)) projectCommand(b,async () => {
    const path=profile.references[Number(b.dataset.pin)];
    const id = await api("project_reference",{path});
    openTool(id);
    $("form",activePage).elements.path.value=path;
  });
  const events = $("[data-project-events]",p);
  projectAction("activity",{id:item.id}).then(rows => {
    events.innerHTML = gridTable(rows.map(r => ({
      Time:stampOf(r.time), Action:r.event, User:r.actor
    })),["Time","Action","User"]);
  }).catch(err => events.innerHTML = errorBox(err));
}

function projectSettings(item) {
  const cfg = item.profile;
  const flag = (key,title) => label(title, sel(key,["Disabled","Enabled"],cfg[key] ? "Enabled" : "Disabled"));
  const m=modal("Project settings", '<form>' +
    label("Project name",inp("name",item.name)) + label("Description",inp("description",cfg.description)) +
    label("Environment",inp("environment",cfg.environment),"Local runtime or environment label. Do not enter secrets.") +
    label("Environment directory",inp("environment_dir",cfg.environment_dir || ""),"Optional project-relative folder such as .venv. Package inspection does not run environment code.") +
    label("Dependencies",area("dependencies",cfg.dependencies.join("\n"),2),"One package name per line.") +
    label("Pinned files and directories",area("references",cfg.references.join("\n"),3),"One project-relative path per line.") +
    label("Git repository directory",inp("repository",cfg.repository)) +
    label("GitHub repository",inp("github",cfg.github),"Use owner/repository.") +
    label("GitHub account",inp("github_account",cfg.github_account)) +
    flag("network","Project network access") + flag("modifications","Allow individually approved modifications") +
    flag("review_reads","Require approval for file and network reads") +
    label("AI context",area("ai_context",cfg.ai_context,3),"Sent to this project's configured provider with your requests.") +
    label("Agent tool grants",area("agents",JSON.stringify(cfg.agents),2),'Explicit local tools only. Example {"operator":["hash.text"]}') +
    '<div role="alert"></div><div class="actions"><button class="primary">Save project</button>' +
    btn("Cancel","dialog-close") + '</div></form>');
  $("form",m).onsubmit=async (e)=>{
    e.preventDefault();
    try {
      const {name,...profile}=dataOf(e.currentTarget);
      for (const f of ["network","modifications","review_reads"]) profile[f]=profile[f]==="Enabled";
      for (const f of ["references","dependencies"]) profile[f]=profile[f].split("\n").map(v=>v.trim()).filter(Boolean);
      profile.agents=jsonValue(profile.agents);
      state.project=await projectAction("configure",{id:item.id,name,profile,revision:item.revision});
      closeDialog();
      $(".titlebar small").textContent = state.project.name.slice(0,40);
      redraw("Projects");
      pages.get("Development Workbench")?.reloadWorkbench?.();
      status("Project settings saved");
    } catch(err) { $('[role="alert"]',m).textContent=err.message; }
  };
}

async function projectKeys() {
  const keys = await api("project_tokens");
  const m=modal("Project tokens",'<p>Use @project:name in the API tester’s bearer token field. Values stay in the OS credential store.</p>' +
    gridTable(Object.entries(keys).map(([Name,Origin])=>({Name,Origin})),["Name","Origin"]) +
    '<form>' + label("Token name",inp("name")) + label("HTTPS service URL",inp("origin")) +
    label("Bearer token",inp("value","","password")) +
    '<div class="actions"><button type="button" class="primary" data-store>Store token</button>' +
    '<button type="button" data-forget>Forget token</button></div></form>');
  for (const action of ["store","forget"]) bind(m,"[data-"+action+"]",async ()=>{
    const data=dataOf($("form",m));
    if (action==="forget" && !await ask("Forget token","Remove " + data.name + " from this project?","Forget")) return;
    await api("project_secret",{action,...data});
    state = await api("state");
    closeDialog();
    redraw("Projects");
  });
}


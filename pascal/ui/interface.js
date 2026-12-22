"use strict";
// Existing page IDs remain the routing contract for workflows and plugin panels.
const groupMap = {
  Home: ["Home"], AI:["AI","Knowledge"], Development:["Development"],
  Cybersecurity:["Cybersecurity"], Automation:["Automation"],
  Systems:["Machines","Networking","Containers","System"], Extensions:["Extensions"]
};
const simplePages = {
  Home:["Command Center","Operations","Projects","Execution History","Getting Started Center"],
  AI:["AI Assistant","AI Engineering","Agent Manager","AI Provider Setup Center","Knowledge Home","Memory Manager"],
  Development:["Projects","Development Workbench","AI Engineering","Git","API Development","Databases"],
  Cybersecurity:["Security Overview","Security Laboratory","Findings","Security Reports","Network Security","Web Security","Cryptography"],
  Automation:["Automation Studio","Workflow Builder","Scheduled Tasks","Execution History"],
  Systems:["Machine Manager","Network Laboratory","Infrastructure Workspace","Diagnostics"],
  Extensions:["Plugin Manager","Plugin Marketplace","Plugin Workbench","Plugin Tools","SDK Documentation"]
};
const shortcutRoutes={
  "Prompt Studio":["AI Engineering","Prompt Studio"],
  "RAG Studio":["AI Engineering","RAG Studio"],
  "Agent Engineering":["AI Engineering","Agent Engineering"],
  "Evaluation":["AI Engineering","Evaluation"],
  "Project Tooling":["Development Workbench","dev.tools"],
  "Platform Health":["Operations","Platform Health"],
  "Execution Traces":["Operations","Execution Traces"],
  "Backup and Restore":["Operations","Backup and Restore"],
  "Agent Builder":["Agent Manager","builder"],
  "File Explorer":["Development Workbench","dev.tree"],
  "Code Editor":["Development Workbench","dev.open"],
  "Git and GitHub":["Development Workbench","dev.github"],
  "Build and Testing":["Development Workbench","dev.run"],
  "Debugging":["Development Workbench","dev.debug"],
  "File Analysis":["Security Laboratory","security.files"],
  "Security Overview":["Security Laboratory","security.overview"],
  "Assessment History":["Security Laboratory","security.history"],
  "Findings":["Security Laboratory","security.history"],
  "Security Reports":["Security Laboratory","security.reports"],
  "Security Configuration":["Security Laboratory","security.config"],
  "Authentication":["Security Laboratory","security.jwt"],
  "Vulnerability Assessment":["Security Laboratory","security.assess"],
  "Cloud Management":["Infrastructure Workspace","AWS"],
  "Durable Engine":["Automation Studio","studio:10"],
  "Workflow Monitor":["Automation Studio","studio:3"],
  "Schedules and Triggers":["Automation Studio","studio:5"],
  "Event Triggers":["Automation Studio","studio:6"],
  "Workflow Debugger":["Automation Studio","studio:9"],
  "Visual Builder":["Automation Studio","studio:1"]
};
const primaryContext = {
  AI:["Agent Builder","Agent Monitor","AI Provider Setup Center","Knowledge Search","Execution History"],
  Development:["File Explorer","Code Editor","Prompt Studio","RAG Studio","Agent Engineering","Evaluation","Project Tooling","Git and GitHub","Build and Testing","Debugging","AI Assistant"],
  Cybersecurity:["Vulnerability Assessment","Assessment History","File Analysis","Authentication","Security Configuration","Network Laboratory"],
  Automation:["Visual Builder","Workflow Monitor","Durable Engine","Schedules and Triggers","Event Triggers","Workflow Debugger"],
  Systems:["Remote Worker Monitor","Cloud Management","Docker","Kubernetes","Diagnostics"],
  Extensions:["SDK Documentation","Plugin Tools","Built-in Tools"]
};
const titles = {"Command Center":"Overview","AI Provider Setup Center":"Models and providers","AI Assistant":"AI Chat",
  "Built-in Tools":"Tool registry","Getting Started Center":"Getting started","Workflow Builder":"Workflow Manager",
  "Remote Worker Monitor":"Remote workers","Knowledge Home":"Knowledge","SDK Documentation":"SDK documentation"};
const advanced = () => state.prefs.experience==="Advanced";
const modern = () => state.prefs.interface==="Modern Workstation";
const destination = name => {
  if(name==="Projects") return "Development";
  if(name==="Execution History") return "Automation";
  const p=parentOf(name);
  return Object.keys(groupMap).find(g=>groupMap[g].includes(p)) || p;
};
const unique = rows => [...new Set(rows)];
function groupPages(g) {
  const routes=groupMap[g].flatMap(k=>NAV[k]||[]);
  return unique([...simplePages[g],...routes,...(primaryContext[g]||[])]);
}
const expandedGroups=new Set();
function resetTree() {
  openGroups.clear();
  if(state.prefs.navigation==="Expanded") Object.keys(groupMap).forEach(g=>openGroups.add(g));
  if(state.prefs.navigation==="Contextual") openGroups.add(destination(current));
}
function sideLink(n){
  const name=titles[n]||pluginPanels.get(n)?.name||n;
  const target=shortcutRoutes[n]?.[0]||n;
  const laboratoryView=({"security.overview":"Security Overview","security.history":"Findings",
    "security.reports":"Security Reports","security.config":"Security Configuration"})[selectedTools["Security Laboratory"]];
  const selected=(current==="Security Laboratory"&&laboratoryView?laboratoryView:current)===n;
  return `<button data-act="navigate" data-name="${esc(n)}" aria-label="Open ${esc(name)}" title="${esc(n)}"
    class="tree-child ${selected?"active":""}" ${selected?'aria-current="page"':""}>${icon(mark(target),15)}<span>${esc(name)}</span></button>`;
}
function drawTree(){
  const tree=$("#tree"),position=tree.scrollTop,g=destination(current);
  const inside=state.project?"Project":"Local workstation";
  $("#tree").innerHTML=`<div class="tree-root">${icon(state.project?"folder":"monitor",17)}<span>${esc(state.project?.name||inside)}</span></div>`+
    Object.keys(groupMap).map(group=>{
      const all=groupPages(group),open=openGroups.has(group),more=expandedGroups.has(group)||advanced();
      const primary=unique([...simplePages[group],...all.filter(n=>pluginPanels.has(n)||n===current),
        ...(group==="Automation"?["Durable Engine"]:[]),...(group==="AI"?["Agent Builder"]:[])]);
      const display=more?all:primary;
      return `<div class="tree-node"><button class="node-group ${g===group?"here":""}" data-group="${group}" aria-expanded="${open}"
         aria-controls="tree-${group}"><span class="exp">${open?"−":"+"}</span>${icon(mark(group),18)}<span>${group}</span></button>
        <div id="tree-${group}" ${open?"":"hidden"}>${open?display.map(n=>sideLink(n)).join(""):""}
        ${open&&!advanced()&&all.length>primary.length?`<button class="more-links" data-act="more" data-name="${group}" aria-expanded="${more}">${more?"Show fewer":"All "+group.toLowerCase()+" tools"}</button>`:""}</div></div>`;
    }).join("");
  const context=primaryContext[g] || (state.project?primaryContext.Development:[]);
  const recommended=context.filter(n=>n!=="Built-in Tools"&&n!==current && (!openGroups.has(g)||!(advanced()||expandedGroups.has(g)||simplePages[g]?.includes(n))));
  if(recommended.length) tree.insertAdjacentHTML("beforeend",`<div class="context-links"><strong>${state.project&&g==="Home"?"Project tools":"Related tools"}</strong>${recommended.map(n=>sideLink(n)).join("")}</div>`);
  tree.scrollTop=position;
  $("#sidebarFoot").innerHTML=`<button data-act="open" data-name="Built-in Tools">${icon("tools",16)}Tool registry</button>
    <button data-act="settings" aria-label="Workstation settings">${icon("settings",16)}Settings</button>`;
}
function navigate(name){
  if(name==="Security Laboratory")return openPage(name,"security.home");
  const route=Object.hasOwn(shortcutRoutes,name)?shortcutRoutes[name]:null;
  if(route){
    if(route[0]==="Development Workbench"&&!state.project){
      openPage("Projects");
      status("Open a project to use "+name+".");
      return;
    }
    openPage(...route);
  } else openPage(name);
}
function standardView(){
  const p=state.prefs,r=document.documentElement;
  r.classList.toggle("modern",modern());
  r.classList.toggle("advanced",advanced());
  r.classList.toggle("still",p.motion==="Reduced");
  r.classList.toggle("terminal-right",p.terminalPlacement==="Right");
  r.dataset.layout=p.panelLayout;
  r.style.setProperty("--base-size",p.fontSize+"px");
  if(modern()&&!p.font) r.style.setProperty("--font",'"Segoe UI",system-ui,sans-serif');
  if(modern()&&(!p.accent||p.accent==="Navy"))r.style.setProperty("--accent","#2353a7");
  const menu=$("#menubar");
  if(modern() && menu.parentElement!==$("#toolbar")) $("#toolbar").prepend(menu);
  if(!modern() && menu.parentElement!==$(".titlebar")) $(".titlebar").append(menu);
  const toggle=$("#termSplit");
  const right=rightDock();
  toggle.setAttribute("aria-orientation",right?"vertical":"horizontal");
  toggle.setAttribute("aria-label",right?"Terminal width":"Terminal height");
  $("#statusMode").textContent=state.prefs.network===false||state.project?.profile.network===false?"Network restricted":"Local engine ready";
  $("#experienceState").textContent=p.experience+" mode";
  $("#paletteShortcut").textContent=p.shortcuts===false?"":p.paletteKey;
  $("#navToggle").setAttribute("aria-expanded",String(getComputedStyle($("#sidebar")).display!=="none"));
  requestAnimationFrame(resizeNative);
}
const rightDock=()=>state.prefs.terminalPlacement==="Right"&&innerWidth>=1000;

function updatePins(){
  for(const b of $$("[data-pin-tool]")){
    const id=b.dataset.pinTool,t=toolBy(id),on=state.pins.includes(id);
    b.setAttribute("aria-pressed",String(on));
    b.title=(on?"Unpin ":"Pin ")+(t?.name||id);
    b.setAttribute("aria-label",b.title);
    b.innerHTML=icon("pin",15);
  }
}
function pinButton(t){
  const pinned=state.pins.includes(t.id),a=(pinned?"Unpin ":"Pin ")+t.name;
  return `<button type="button" class="pin-tool flat" data-pin-tool="${esc(t.id)}" title="${esc(a)}" aria-label="${esc(a)}"
    aria-pressed="${pinned}">${icon("pin",15)}</button>`;
}
async function togglePin(b){
  const id=b.dataset.pinTool, pinned=!state.pins.includes(id);
  b.disabled=true;
  try{
    state.pins=await api("pin_tool",{tool:id,pinned});
    updatePins();
    const homePage=pages.get("Command Center");
    if(homePage) renderLaunchers(homePage);
    const picker=b.closest(".preference-editor");
    if(picker) pinSettings(picker,id);
    status(pinned?"Pinned to Command Center":"Removed from pinned tools");
  } finally {b.disabled=false;}
}
function pinSettings(el,focus){
  const q=$("[name=pinFilter]",el).value.toLowerCase();
  const items=state.tools.filter(t=>(t.name+" "+t.id+" "+t.group).toLowerCase().includes(q))
    .sort((a,b)=>Number(state.pins.includes(b.id))-Number(state.pins.includes(a.id))||a.name.localeCompare(b.name));
  $("[data-pin-settings]",el).innerHTML=items.map(t=>`<div>${pinButton(t)}<span>${esc(t.name)}</span><small>${esc(t.group)}</small></div>`).join("")||"No matching tools";
  if(focus) $$("[data-pin-tool]",el).find(b=>b.dataset.pinTool===focus)?.focus();
}
function preferenceFields(panelName) {
  const p=state.prefs;
  const pick=(key,title,options,def,help="")=>label(title,sel(key,options,p[key]??def),help);
  const flag=(key,title)=>label(title,sel(key,["Enabled","Disabled"],p[key]===false?"Disabled":"Enabled"));
  switch(panelName) {
    case "Appearance":
      return pick("interface","Interface Appearance",["Classic Workstation","Modern Workstation"])+
        '<div class="choice-info"><b>Classic Workstation</b> uses the original blue title bar and raised controls. <b>Modern Workstation</b> uses a dark navigation rail, a compact toolbar and flat controls.</div>'+
        '<div class="pref-grid">'+pick("theme","Light or dark",["Classic light","Classic dark"],"Classic light")
          .replace('>Classic light<','>Light<').replace('>Classic dark<','>Dark<')+
          pick("accent","Accent colour",["Navy","Cobalt","Slate","Plum"],"Navy")+
          pick("font","Interface font",["System","Tahoma","Arial"],modern()?"System":"Tahoma")+
          pick("fontSize","Text size",["13","14","15","16"])+
          pick("density","Interface density",["Standard","Compact"],"Standard")+
          pick("motion","Motion",["System","Reduced"])+'</div>';
    case "Experience":
      return pick("experience","Experience mode",["Simple","Advanced"],null,"Simple adds guidance and shorter lists. Advanced exposes all destinations and technical details. Both use the same permissions.")+
        '<div class="pref-grid">'+pick("navigation","Sidebar groups",["Contextual","Expanded","Collapsed"])+
        pick("mode","Startup behaviour",["GUI-first","Hybrid","CLI-first"],"GUI-first")+
        pick("startup","Default workspace",["Command Center","Projects","AI Assistant","Automation Studio","Development Workbench","Security Laboratory","Network Laboratory","Infrastructure Workspace","Plugin Manager","Getting Started Center"])+
        pick("projectStart","When opening a project",["Projects","Development Workbench","Command Center","Git"])+
        flag("shortcuts","Application shortcuts")+pick("paletteKey","Command palette shortcut",["Ctrl+K","Ctrl+Shift+P"])+'</div>';
    case "Workspace":
      return '<div class="pref-grid">'+pick("panelLayout","Command Center panels",["Balanced","Activity first","Single column"])+
        pick("terminalPlacement","Terminal placement",["Bottom","Right"],null,"Right docks below the workspace on narrow windows.")+
        pick("terminalFont","CLI font size",["12","13","14","16"],String(p.terminalFont||13))+
        pick("editorSize","Editor font size",["12","13","14","16","18","20"])+
        pick("editorTab","Editor indent width",["2","4","8"])+pick("editorWrap","Word wrap",["Off","On"])+'</div>'+
        '<p>Editor defaults apply to newly opened files without project overrides. Drag the sidebar or terminal divider to save its size.</p>';
    case "Pinned tools":
      return label("Filter tools",inp("pinFilter"))+
        '<p>Pin up to 24 tools in '+esc(scopeLabel())+'. Pinning never grants access.</p><div data-pin-settings></div>';
  }
}
const prefTabs=["Appearance","Experience","Workspace","Pinned tools"];
function preferenceEditor(section="Appearance",area=null){
  const settings=area||modal("Settings", "");
  const display=name=>{
    settings.innerHTML=`<div class="preference-editor"><div class="switches">${prefTabs.map(t=>`<button data-pref="${t}" aria-pressed="${t===name}" class="${t===name?"chosen":""}">${t}</button>`).join("")}</div>
        <form class="pref-form">${preferenceFields(name)}<div class="actions"><span role="status" data-confirm></span>
        ${name!=="Pinned tools"?'<button class="primary push" type="submit">Apply settings</button>':""}</div></form>
        <div class="actions pref-links">${["Permissions","Storage","Network","Keyboard Shortcuts","Updates"].map(n=>goBtn(n,n,"flat")).join("")}</div></div>`;
    for(const t of $$("[data-pref]",settings)) t.onclick=()=>display(t.dataset.pref);
    if(name==="Pinned tools"){
      $('[name=pinFilter]',settings).oninput=()=>pinSettings(settings);
      pinSettings(settings);
    }
    const f=$(".pref-form",settings);
    const initial=dataOf(f);
    f.onsubmit=async e=>{
      e.preventDefault();
      const values=dataOf(f),b=$("[type=submit]",f);
      if(!b) return;
      for(const k in values) if(values[k]===initial[k]) delete values[k];
      if("shortcuts" in values)values.shortcuts=values.shortcuts==="Enabled";
      b.disabled=true;
      try{
        await preferences(values);
        if("navigation" in values)resetTree();
        drawTree();
        if(current==="Command Center")renderLaunchers(activePage);
        if("interface" in values && !state.prefs.font)f.elements.font.value=modern()?"System":"Tahoma";
        Object.assign(initial,dataOf(f));
        for(const n of ["Appearance","Themes","General Preferences","Keyboard Shortcuts"])if(n!==current) pages.delete(n);
        status("Preferences saved");
        $("[data-confirm]",f).textContent="Preferences saved";
      }catch(err){$("[data-confirm]",f).textContent=err.message;}
      finally{b.disabled=false;}
    };
  };
  display(section);
}

function recentTools(){
  return unique(state.history.filter(row=>row.ok&&toolBy(row.tool)).map(row=>row.tool));
}
function commandItems() {
  const items=[],prefs=state.prefs,recent=recentTools();
  function item(label,detail,kind,select,terms="",key="",disabled="",rank=0){
    items.push({label,detail,kind,select,key,disabled,rank,haystack:[label,detail,terms,kind].join(" ").toLowerCase()});
  }
  for(const t of state.tools){
    const pinned=state.pins.includes(t.id),i=recent.indexOf(t.id);
    const detail=t.description+" · "+t.id+" · "+(t.permission==="local"?"Open tool":"Review may be required");
    item(t.name,detail,pinned?"Pinned":i>=0?"Recent":"Tool",()=>openTool(t.id),
      t.group+" "+destination(t.group),"",state.unavailable[t.id],pinned?70:i>=0?60-i:0);
  }
  for(const group of Object.keys(groupMap))
    item(group,"Browse all "+group+" destinations","Navigation",()=>openPage(group));
  for(const name of unique([...Object.values(NAV).flat(),...Object.keys(shortcutRoutes)])){
    const g=destination(shortcutRoutes[name]?.[0]||name);
    let terms=titles[name]||name;
    if(name==="AI Provider Setup Center")terms+=" openrouter provider setup";
    if(name==="Execution History")terms+=" activity runs logs cancel";
    if(name==="Permissions")terms+=" approvals review";
    if(name==="Command Center")terms+=" overview health home resources recent pinned";
    if(name==="Projects")terms+=" recent projects open import";
    item(name,"Open "+terms+" in "+g,"Workspace",()=>navigate(name),terms+" "+g,"","",g===destination(current)?9:2);
  }
  for(const [id,name] of Object.entries(infrastructureModules))
    item(name,"Open Infrastructure Workspace","Systems",()=>openPage("Infrastructure Workspace",id),id);
  for(const p of state.projects.filter(p=>!p.archived))
    item(p.name,"Open project in a separate scope","Project",()=>p.id===state.project?.id?openPage("Projects"):switchProject(p.id),"project recent","","",34);
  if(state.project)item("Global mode","Leave this project","Project",()=>switchProject(""));
  const shortcut=key=>prefs.shortcuts===false?"":key;
  item("Settings","Change interface, mode or workspace layout","Action",()=>preferenceEditor(),"personalisation settings",shortcut("Ctrl+,"),"",31);
  item("Pinned tools","Choose Command Center shortcuts","Action",()=>preferenceEditor("Pinned tools"),"configure");
  item("Terminal","Show or hide the current terminal","Action",()=>setTerminal($("#terminal").hidden),"shell cli",shortcut("Ctrl+\u0060"),"",32);
  item("Refresh","Reload the current workspace","Action",refresh,"refresh",shortcut("F5"));
  item("CLI reference","List workstation commands","Action",showCliReference,"help");
  item("First-launch setup","Revisit the setup guide","Action",wizard,"wizard");
  return items;
}
function palette(){
  const m=modal("Command palette",`<label class="field"><span>Find a tool or workspace</span>
    <input id="paletteInput" role="combobox" aria-autocomplete="list" aria-controls="paletteResults" aria-expanded="true"
    placeholder="Search tools, actions, projects and commands" autocomplete="off"></label>
    <div id="paletteResults" role="listbox" aria-label="Matches"></div>
    <div class="palette-foot"><span id="matchCount" role="status"></span>Up / Down to select &nbsp; Enter to open &nbsp; Esc to close</div>`);
  const items=commandItems(), input=$("#paletteInput",m), list=$("#paletteResults",m);
  let results=[],i=-1;
  function choose(n) {
    list.children[i]?.setAttribute("aria-selected","false");
    i=n;
    const opt=list.children[i];
    if(!opt){input.removeAttribute("aria-activedescendant");return;}
    input.setAttribute("aria-activedescendant",opt.id);
    opt.setAttribute("aria-selected","true");
    opt.scrollIntoView({block:"nearest"});
  }
  function draw(){
    const q=input.value.trim().toLowerCase();
    const score=a=>q?((a.label.toLowerCase()===q?1000:a.label.toLowerCase().startsWith(q)?540:a.label.toLowerCase().includes(q)?280:0)+a.rank):a.rank;
    results=items.filter(row=>q.split(/\s+/).every(word=>row.haystack.includes(word)))
      .sort((a,b)=>score(b)-score(a));
    list.innerHTML=results.map((r,k)=>`<button type="button" id="match-${k}" tabindex="-1" role="option" class="palette-row"
      data-result="${k}" aria-selected="false" ${r.disabled?'disabled aria-disabled="true"':""}>
      ${icon(({Project:"folder",Action:"terminal",Pinned:"pin",Tool:"tools",Recent:"clock"})[r.kind]||"monitor",18)}
      <span><b>${esc(r.label)}</b><small>${esc(r.disabled||r.detail)}</small></span>
      <small>${esc(r.kind)}</small>${r.key?`<kbd>${esc(r.key)}</kbd>`:""}</button>`).join("")||'<p class="empty">No matching commands.</p>';
    $("#matchCount").textContent=results.length+" matches";
    list.scrollTop=0;
    const best=results[0];
    const unavailable=q && (Object.hasOwn(state.unavailable,q) || (best?.disabled && best.label.toLowerCase()===q));
    choose(unavailable?-1:results.findIndex(r=>!r.disabled));
  }
  async function activate(index){
    const r=results[index];
    if(!r||r.disabled)return;
    closeDialog();
    try{await r.select();}catch(err){modal("Command unavailable",errorBox(err));}
  }
  list.onclick=e=>{
    const b=e.target.closest("[data-result]");
    if(b)activate(Number(b.dataset.result));
  };
  input.oninput=draw;
  input.onkeydown=e=>{
    if(e.isComposing)return;
    if(e.key==="Enter"){e.preventDefault();activate(i);return;}
    if(!["ArrowDown","ArrowUp","PageDown","PageUp"].includes(e.key))return;
    e.preventDefault();
    const dir=e.key.endsWith("Down")?1:-1;
    const active=results.map((r,k)=>r.disabled?-1:k).filter(k=>k>=0);
    if(!active.length)return;
    const delta=e.key.startsWith("Page")?Math.min(6,active.length-1):1;
    choose(active[(active.indexOf(i)+dir*delta+active.length)%active.length]);
  };
  draw();
  input.focus();
}

function handleInterfaceAction(action,b){
  const name=b.dataset.name;
  if(action==="settings")preferenceEditor(name||"Appearance");
  else if(action==="navigate")navigate(name);
  else if(action==="toggle-nav"){
    const cls=innerWidth<=700?"nav-visible":"nav-hidden";
    document.body.classList.toggle(cls);
    standardView();
  }else if(action==="more"){
    expandedGroups.has(name)?expandedGroups.delete(name):expandedGroups.add(name);
    drawTree();
    $('[data-act="more"][data-name="'+name+'"]')?.focus();
  }else if(action==="open-project"){
    if(name===state.project?.id) openPage("Projects");
    else switchProject(name).catch(e=>modal("Project switch",errorBox(e)));
  }else if(action==="switch-scope"){
    openPage("Projects");
    $("[data-switch-project]",activePage)?.click();
  }
}
async function showCliReference(){
  modal("CLI reference",'<pre class="output">'+esc(await api("terminal",{line:"help"}))+"</pre>");
}
function installInterface(){
  const bar=$(".titlebar");
  bar.append($("#menubar"));
  document.addEventListener("click",e=>{
    const pin=e.target.closest("[data-pin-tool]");
    if(pin)togglePin(pin).catch(err=>status(err.message));
  });
  $("#tabs").addEventListener("keydown",e=>{
    if(!e.target.matches('[role="tab"]'))return;
    if(!["ArrowLeft","ArrowRight","Home","End","Delete"].includes(e.key))return;
    e.preventDefault();
    const n=tabs.indexOf(e.target.dataset.name);
    if(e.key==="Delete") closeTab(tabs[n]);
    else openPage(tabs[e.key==="Home"?0:e.key==="End"?tabs.length-1:(n+(e.key==="ArrowRight"?1:-1)+tabs.length)%tabs.length]);
    $(".sel .tabname")?.focus();
  });
  $("#menu").addEventListener("keydown",e=>{
    const nodes=$$("button",$("#menu"));
    if(["ArrowDown","ArrowUp"].includes(e.key)){
      e.preventDefault();
      nodes[(nodes.indexOf(e.target)+(e.key==="ArrowDown"?1:-1)+nodes.length)%nodes.length]?.focus();
    }
  });
  $("#sideSplit").addEventListener("dblclick",()=>preferences({sidebar:226}));
}
async function sdkReference(p){
  setPage(p,heading("SDK Documentation","Offline developer guide")+goBtn("Plugin Workbench")+'<div data-manual></div>');
  const area=$("[data-manual]",p);
  try{
    const text=await api("sdk_manual");
    const parts=text.split(/^## /m);
    area.innerHTML=parts.map((s,i)=>{
      const [title,...lines]=s.split("\n");
      return `<details ${i===0?"open":""}><summary>${esc(title.replace(/^# /,""))}</summary><pre>${esc(lines.join("\n").trim())}</pre></details>`;
    }).join("");
  }catch(e){area.innerHTML=errorBox(e);}
}

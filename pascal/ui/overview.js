"use strict";
const toolMarks={"json.format":"code","encoding.convert":"keys","hash.text":"hash",
  "dns.lookup":"network","api.send":"network","regex.test":"search"};
function meters(s){
  return [["CPU","cpu","chip",s.threads+" logical CPUs"],
    ["Memory","memory","memory",sizeGb(s.memory_used)+" of "+sizeGb(s.memory_total)],
    ["Storage","disk","disk",sizeGb(s.disk_total-s.disk_used)+" free"]].map(([name,k,ic,detail])=>{
      const value=Number(s[k]), ok=Number.isFinite(value),v=Math.max(0,Math.min(value,100));
      const severity=!ok?"Unavailable":v>=95?"Critical":v>=85?"High":"";
      return `<div class="measure ${severity?"attention":""}" data-measure="${k}">
        <div>${icon(ic,17)}<b>${name}</b><strong>${severity}</strong><output>${ok?Math.round(v)+"%":"—"}</output></div>
        <meter min="0" max="100" value="${ok?v:0}" aria-label="${name} utilisation" ${ok?"":"hidden"}></meter>
        <small>${esc(detail)}</small></div>`;
    }).join("")+`<div class="measure monitor-time"><b>${esc(s.processes)} processes</b>
      <span>Updated ${timeOf(Date.now()/1000)}</span></div>`;
}
function renderLaunchers(p){
  const pins=$("[data-pinned]",p);
  if(!pins)return;
  const ids=state.pins.filter(toolBy);
  pins.innerHTML=ids.map(id=>{
    const t=toolBy(id),reason=state.unavailable[id];
    return `<div class="pin-line"><button data-act="tool" data-id="${esc(id)}" title="${esc(reason||t.description)}" ${reason?"disabled":""}>
      ${icon(toolMarks[id]||mark(t.group),19)}<span>${esc(t.name)}<small class="${reason?"":"advanced-only"}">${esc(reason||id)}</small></span></button>${pinButton(t)}</div>`;
  }).join("")||'<p class="empty">Choose tools to keep here using Manage pins.</p>';
  const workspace=tabs.filter(n=>n!=="Command Center").reverse().slice(0,4);
  const recent=recentTools().filter(id=>!ids.includes(id)).slice(0,5);
  const entries=[...recent.map(id=>btn(esc(toolBy(id).name),"tool",'data-id="'+esc(id)+'" '+(state.unavailable[id]?'disabled title="'+esc(state.unavailable[id])+'"':""),"flat")),
    ...workspace.map(n=>goBtn(n,esc(n),"flat"))];
  $("[data-used]",p).innerHTML=entries.length?'<span>Recent</span>'+entries.join(""):'<span>Browse</span>'+goBtn("Built-in Tools","All tools","flat")+goBtn("Getting Started Center","Quick guides","flat");
}
function renderActivity(p,summary){
  const history=summary.history.filter(row=>row.tool!=="session.open").slice(0,4);
  const historyBody=history.map(row=>{
    const result=row.ok?"Completed":row.detail==="PendingApproval"?"Review requested":({cancelled:"Cancelled",timeout:"Timed out",interrupted:"Interrupted"})[row.error_code]||"Failed";
    return `<div class="op-row"><time>${timeOf(row.time)}</time><span>${esc(toolBy(row.tool)?.name||row.tool)}</span>
      <b class="${row.ok?"success":"warning"}">${result}</b></div>`;
  }).join("");
  const runs=summary.active.map(row=>`<div class="op-row"><b>Live</b>
    <span>${esc(toolBy(row.tool)?.name||row.tool)}</span><b>${esc(row.state.replaceAll("_"," "))}</b></div>`).join("");
  const updates=`<div class="ops-counts">
    ${goBtn("Execution History",`<b>${summary.executions}</b> Active runs`,"flat")}
    ${goBtn("Agent Monitor",`<b>${summary.objectives}</b> Open objectives`,"flat")}
    ${goBtn("Permissions",`<b>${summary.pending}</b> Pending reviews`,"flat "+(summary.pending?"warning":""))}</div>
    ${runs}${historyBody||(!runs?'<p class="empty">No recent operations in this workspace.</p>':"")}
    <div class="live-links"><button data-act="navigate" data-name="Workflow Monitor">${icon("workflow",16)}
    <span>Workflows</span><small>${summary.workflow?esc(summary.workflow.mode)+" submitted "+stampOf(summary.workflow.stamp):"No Studio submissions"} / ${summary.triggers} triggers</small></button>
    <button data-act="open" data-name="Machine Manager">${icon("monitor",16)}<span>Workers</span><small>${summary.machines?summary.connected+" of "+summary.machines+" connected":"None enrolled in scope"}</small></button></div>`;
  const box=$("[data-operations]",p);
  if(!box.contains(document.activeElement)&&box.lastView!==updates){box.innerHTML=updates;box.lastView=updates;}
}
const stampFormat=new Intl.DateTimeFormat("en-GB",{day:"2-digit",month:"short",year:"numeric",hour:"2-digit",minute:"2-digit",second:"2-digit",hourCycle:"h23"});
function stampOf(t){return Number.isFinite(Number(t))?stampFormat.format(new Date(Number(t)*1000)):"—";}
async function syncHome(p){
  if(p.loading)return;
  p.loading=true;
  try{
    const data=await api("overview");
    if(!p.isConnected)return;
    state.history=data.history;
    renderActivity(p,data);
    const key=JSON.stringify([state.pins, tabs, recentTools().slice(0,5)]);
    if(key!==p.launchKey&&!p.contains(document.activeElement)){renderLaunchers(p);p.launchKey=key;}
  }catch(e){
    const box=$("[data-operations]",p);
    if(box){box.innerHTML=errorBox(e);box.lastView=null;}
  }finally{p.loading=false;}
}
function home(p){
  const s=state.system;
  const factsList=facts([["Hostname",s.hostname],["Operating system",s.os],["Processor",s.processor],
      ["Architecture",s.architecture+" / "+s.threads+" logical CPUs"],["Memory",sizeGb(s.memory_total)+" installed"],["Storage",sizeGb(s.disk_total)+" capacity"]]);
  const recent=state.projects.filter(row=>!row.archived).slice(0,4);
  const projects=recent.map(row=>`<button class="project-row" data-act="open-project" data-name="${esc(row.id)}">
    ${icon("folder",16)}<span>${esc(row.name)}</span><small>${row.id===state.project?.id?"Current":row.opened?stampOf(row.opened):"Registered"}</small></button>`).join("");
  const common=`<div class="common-actions">${goBtn("Projects","Open project","primary")}
    ${goBtn("Automation Studio","Build a workflow")}${goBtn("Getting Started Center","Getting started","simple-guide")}
    ${goBtn("Permissions","Permission policies","advanced-only")}${goBtn("Diagnostics","Diagnostics","advanced-only")}</div>`;
  const title=`<div class="overview-title"><div><h1>Command Center</h1><p>${esc(state.project?.name||s.hostname)} / ${esc(s.os)} / ${state.project?"Project":"Global workspace"}</p></div>
     <img src="workstation.svg" alt="">${common}</div>`;
  p.innerHTML=title+`<section class="resources" aria-label="Resource monitor" data-metrics>${meters(s)}</section>
    <div class="operations-grid"><div class="column launch-column">${
      panel("Pinned tools","pin",'<div class="pin-lines" data-pinned></div><div class="used-actions" data-used></div>',
        btn("Manage pins","settings",'data-name="Pinned tools"',"flat"))}
      ${panel("Recent projects","folder",projects||'<p class="empty">No projects registered. Open Projects to create one or import a directory.</p>',goBtn("Projects","Manage","flat"))}
      ${panel("System information","monitor",factsList,goBtn("System Information","Inspect","flat"))}</div>
      <div class="column activity-column">
      ${panel("Activity","activity",'<div data-operations aria-label="Execution and review status"></div>',goBtn("Execution History","View history","flat"))}
      ${panel("Environment status","plug",depsTable(),goBtn("Environment Variables","Details","flat"))}
      <div class="advanced-only">${goBtn("Agent Monitor")} ${goBtn("Remote Worker Monitor")} ${goBtn("Built-in Tools","Tool registry")}</div></div></div>`;
  renderLaunchers(p);
}

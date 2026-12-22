"use strict";
// One scoped workbench tab. Evidence always comes from a dispatched operation.
function labPage(page, initial) {
  const epoch = state.epoch;
  const specs = state.tools.filter(t => t.group === "Network Laboratory");
  const tools = specs.filter(t => !["lab.history","lab.report","lab.publish"].includes(t.id));
  const button = (id, title, primary=false) =>
    '<button type="button" data-lab="'+esc(id)+'"'+(primary?' class="primary"':'')+'>'+esc(title)+'</button>';
  const view = selector => $(selector, page);
  const run = (id,args={},observe) => api("run",{id,args},observe);
  const action = kbActions, block = kbBlock;
  const machine = () => workers.find(x=>x.id===context.machine);
  const context = {host:"",interface:"",network:"",machine:""};
  let workers=[], adapters=[], prior={}, records=[], selected="", busy=false, currentRun="", capture=false;
  let filter="", captureAvailable=false, last=null, transient={};
  const switchTo = id => {
    if (busy) return;
    remember();
    selected = id;
    last = null;
    transient = {};
    render();
  };
  function remember() {
    const form=view("[data-lab-form]");
    if (!form) return;
    const v=dataOf(form);
    for(const k of ["host","interface","network"]) if(k in v) context[k]=v[k];
    if (v.url) { try {context.host = new URL(v.url).hostname.replace(/^\[|\]$/g,"");} catch {} }
    if (v.address) context.host=v.address.split("/")[0];
  }
  function placeholder(message) {
    view("[data-evidence]").innerHTML=block(esc(message));
  }
  function error(e) {
    if (view("[data-evidence]")) view("[data-evidence]").innerHTML=errorBox(e);
    status(e.message || "Diagnostic failed");
  }
  function nav() {
    const items=[["","Home"],...tools.filter(t=>t.id!=="lab.bandwidth").map(t=>[t.id,t.id==="lab.ping"?"Latency & bandwidth":t.name]),["lab.history","Diagnostic history"]];
    return '<div class="switches">'+items.map(([k,v])=>
      '<button type="button" data-module="'+k+'" class="'+((selected==="lab.bandwidth"?"lab.ping":selected)===k?"chosen":"")+'">'+esc(v)+'</button>').join("")+'</div>';
  }
  function picker() {
    return '<div class="workgrid">'+label("Execution machine",kbSelect("machine",workers.map(w=>({id:w.id,name:w.label+" · "+w.status})),context.machine,"Local workstation"))+
      label("Search modules and evidence",inp("labFilter",filter))+'</div>';
  }
  function home() {
    const icons={interfaces:"activity",subnet:"code",dns:"search",sockets:"plug",capture:"list",http:"monitor",tls:"shield",routes:"workflow",discovery:"search",ping:"clock",wifi:"activity",topology:"network"};
    return panel("Local diagnostics","network",block('<div class="section-list" data-lab-home>'+
      tools.filter(t=>t.id!=="lab.bandwidth").map(t=>'<button class="launch" data-module="'+t.id+'">'+
      icon(icons[t.id.slice(4)],22)+'<span><b>'+esc(t.id==="lab.ping"?"Bandwidth and Latency Monitor":t.name)+'</b><small>'+esc(t.description)+'</small></span></button>').join("")+
      '</div><p class="note-line">Local diagnostics work without AI. Select an enrolled worker to see its approved operations.</p>'));
  }
  function workerView(w) {
    const caps=w.caps || {};
    return panel("Enrolled worker · "+w.label,"network",block(
      facts([["Machine",w.id],["Status",w.status],["OS",[caps.os,caps.architecture].filter(Boolean).join(" ") || "Unavailable"],
        ["Reported tools",Object.keys(caps.tools||{}).join(", ")||"None"],["Authorized now",w.usable.join(", ")||"None"]])+
      '<p class="notice">Network Laboratory operations are local only. Worker operations use Phase 6 review. Cross-computer connectivity is unverified.</p>'+
      (w.usable.length?'<form class="formbody" data-lab-form>'+label("Reviewed worker operation",sel("operation",w.usable))+
        label("Resource",inp("resource"),"Blank for system information. Otherwise use seconds, a test label or an authorized project file.")+
        '<button class="primary">Request review</button></form>':'')+
      action(goBtn("Machine Manager")+goBtn("Remote Worker Monitor")+button("refresh","Refresh workers"))));
  }
  function formFor(t) {
    const fields=t.fields.map(f=>{
      if(f.key==="interface" && adapters.length)
        return label("Local interface",sel("interface",["",...adapters.map(a=>a.interface)],context.interface),"Select an adapter for capture, discovery and topology.");
      let value=context[f.key];
      if(f.key==="url" && context.host) value="https://"+(context.host.includes(":")?"["+context.host+"]":context.host)+"/";
      if(f.key==="address" && context.host) value=context.host;
      return fieldHtml(f,value||undefined);
    }).join("");
    let extra="";
    if(["lab.ping","lab.bandwidth"].includes(t.id))
      extra=action(button("latency","Latency",t.id==="lab.ping")+button("speed","Bandwidth",t.id==="lab.bandwidth"));
    if(t.id==="lab.capture")
      extra+='<p class="notice">'+(captureAvailable?"Npcap detected. OS access is still required.":"Npcap unavailable. No capture driver is installed by PASCAL.")+" Only fixed IP headers and endpoint metadata are retained. Capture stops on leaving this view.</p>";
    if(t.id==="lab.http")
      extra+='<p class="notice">Inspect the live response privately. Saved reports exclude headers, bodies, paths and query parameters.</p>';
    if(state.project && ["lab.sockets","lab.topology","lab.wifi","lab.discovery","lab.capture"].includes(t.id))
      extra+='<p class="notice">Machine-wide observation requires Global mode.</p>';
    return panel(t.name,"network",'<form class="formbody" data-lab-form><p class="note-line">'+esc(t.description)+'</p>'+extra+fields+
      action('<button type="submit" class="primary" data-diagnose>'+(t.id==="lab.capture"?"Start capture…":t.permission==="review"?"Request review":"Run diagnostic")+'</button>'+
      (t.fields.some(f=>f.key==="interface")?button("adapters","Refresh adapters"):""))+'</form>');
  }
  function render() {
    const w=machine(), t=tools.find(t=>t.id===selected);
    setPage(page,heading("Network Laboratory",scopeLabel()+" · "+(w?w.label:"Local workstation"))+
      picker()+(w?"":selected?nav():action('<button data-module="lab.history">Diagnostic history ('+records.length+')</button>'+button("refresh","Refresh workers")+'<small>'+(captureAvailable?"Npcap detected · permission required":"Packet capture requires Npcap")+'</small>')+'<br>')+
      (w?workerView(w):t?formFor(t):selected==="lab.history"?panel("Diagnostic history","clock",block('<div data-reports></div>'+action(button("refresh","Refresh history")))):home())+
      '<div class="actions" data-lab-controls hidden><strong data-lab-progress></strong>'+button("cancel","Cancel execution")+
      '<span data-packet-controls hidden>'+button("pause","Pause")+button("resume","Resume")+button("stop","Stop and inspect")+'</span></div>'+
      '<div style="margin-top:10px">'+panel("Measured evidence","activity",'<div data-evidence></div>')+'</div>'+
      action(goBtn("Execution History")+goBtn("Machine Manager")+goBtn("Knowledge Home")));
    placeholder(w?"No operation requested.":"Run a diagnostic or open a saved report. No automatic probes are sent.");
    const form=view("[data-lab-form]");
    if(form) form.onsubmit=e=>{e.preventDefault(); execute(w?"remote.run":selected,dataOf(form));};
    view('[name="machine"]').onchange=e=>{remember();context.machine=e.target.value;switchTo("");};
    view('[name="labFilter"]').oninput=e=>{filter=e.target.value;applyFilter();};
    if(form?.elements.interface) form.elements.interface.onchange=()=>{
      const a=adapters.find(x=>x.interface===form.elements.interface.value);
      context.interface=form.elements.interface.value;
      context.network=a?.addresses.find(x=>x.family==="IPv4")?.network||"";
      if(form.elements.network) form.elements.network.value=context.network;
    };
    if(view("[data-reports]")) drawReports();
    if(!selected && !w) status("Network Laboratory ready");
    applyFilter();
  }
  function drawReports(){
    view("[data-reports]").innerHTML=records.map(r=>'<div class="actions" data-searchable>'+
      button("read:"+r.run,kbDate(r.stamp)+" · "+r.operation)+"<small>"+esc(r.run)+"</small></div>").join("")||
      '<p class="note-line">No saved reports in this scope. History follows the activity preference.</p>';
  }
  const matches=s=>s.toLowerCase().includes(filter.toLowerCase());
  function applyFilter(){
    $$("[data-lab-home] button, [data-searchable], [data-evidence] tbody tr",page).forEach(el=>el.hidden=!matches(el.textContent));
    if(view("[data-graph]") && last) graph(last.measurements);
  }
  function graph(data) {
    const target=view("[data-graph]");
    const root=data.nodes[0];
    const nodes=data.nodes.slice(1).filter(n=>matches(pretty(n)));
    const shown=nodes.slice(0,30);
    const h=Math.max(110,shown.length*38+24);
    function node(n,x,y) {
      return '<g role="button" tabindex="0" data-node="'+data.nodes.indexOf(n)+'" style="cursor:pointer"><rect x="'+x+'" y="'+y+'" width="212" height="30" fill="var(--wash)" stroke="var(--edge)"/><text x="'+(x+9)+'" y="'+(y+19)+'" fill="var(--accent)" font-size="12">'+esc((n.kind+" · "+n.id).slice(0,32))+'</text></g>';
    }
    target.innerHTML='<p class="note-line">'+shown.length+' of '+nodes.length+' matching relationships. Select a node to inspect it.</p>'+
      '<div class="table-wrap"><svg width="655" height="'+h+'" aria-label="Observed network relationships">'+
      shown.map((n,i)=>'<path stroke="var(--edge)" fill="none" d="M 224 '+h/2+' H 273 V '+(27+38*i)+' H 432"/><text x="282" y="'+(22+38*i)+'" font-size="11" fill="var(--accent)">'+esc(data.links.filter(x=>x[1]===n.id).map(x=>x[2]).join(", "))+'</text>'+node(n,432,12+38*i)).join("")+node(root,12,h/2-15)+'</svg></div>';
    $$("[data-node]",target).forEach(g=>{
      g.onclick=()=>modal("Node details",resultView(data.nodes[Number(g.dataset.node)]));
      g.onkeydown=e=>{if(e.key==="Enter"||e.key===" ")g.onclick();};
    });
  }
  function show(value) {
    last=value.report; transient=value.live||{};
    const m=last.measurements||{}, rows=m.rows||[];
    const info=Object.entries(m).filter(([k,v])=>!["raw","rows","note","nodes","links"].includes(k)&&typeof v!=="object");
    let html=facts([["Operation",last.operation],["Target",last.target],["Machine",last.hostname || last.machine],["Outcome",last.outcome],["Measured",kbDate(last.time)],["Run",last.run],...info]);
    if(last.error) html+=errorBox(last.error);
    if(m.note) html+='<p class="notice">'+esc(m.note)+'</p>';
    if(m.nodes) html+='<div data-graph></div>';
    if(rows.length){
      const keys=[...new Set(rows.flatMap(x=>Object.keys(x)))].filter(k=>!["header","output"].includes(k));
      html+=gridTable(rows,keys);
    }
    if(last.operation==="lab.interfaces"){
      html+=action(rows.map((r,i)=>button("use:"+i,"Use "+r.interface)).join(""));
      const points=m.samples||[];
      if(points.length>1) html+=gridTable(points.flatMap((s,i)=>Object.entries(s.counters).map(([name,[rx,tx]])=>{
        const prev=points[i-1]?.counters[name];
        const rate=(a,j)=>prev && a!=null && prev[j]!=null && a>=prev[j]?Math.round((a-prev[j])/(s.at-points[i-1].at)):null;
        return {interface:name,time:timeOf(s.at),"RX bytes/s":rate(rx,0),"TX bytes/s":rate(tx,1)};
      })),["interface","time","RX bytes/s","TX bytes/s"]);
    }
    if(last.operation==="lab.ping" || last.operation==="lab.bandwidth"){
      const points=(prior[last.operation]||[]).filter(r=>r.run!==last.run);
      points.unshift(last);
      prior[last.operation]=points.slice(0,12);
      if(points.length>1) html+='<h3>Recent measurements viewed</h3>'+gridTable(points.slice(0,12).map(r=>({
        time:timeOf(r.time),target:r.target,mean_ms:r.measurements?.mean_ms,jitter_ms:r.measurements?.jitter_ms,
        loss_percent:r.measurements?.loss_percent,download_Mbps:r.measurements?.download_Mbps
      })),last.operation==="lab.ping"?["time","target","mean_ms","jitter_ms","loss_percent"]:["time","target","download_Mbps"]);
    }
    if(last.operation==="lab.routes" && prior.routes){
      const delta=(a,b)=>a.filter(x=>!b.some(y=>pretty(y)===pretty(x)));
      html+='<details open><summary>Changes since previous snapshot</summary>'+resultView({added:delta(rows,prior.routes),removed:delta(prior.routes,rows)})+'</details>';
    }
    if(last.operation==="lab.routes") prior.routes=rows;
    if(transient.body!==undefined) html+='<h3>Live response</h3>'+resultView(transient.headers)+resultView(transient.body);
    if(transient.responses) html+='<details open><summary>Resolver responses</summary>'+resultView(transient.responses)+'</details>';
    if(m.certificate) html+=resultView(m.certificate);
    if(m.observations?.length) html+=block(esc(m.observations.join(" ")));
    if(m.nearby) html+='<h3>Visible wireless networks</h3>'+resultView(m.nearby)+'<h3>Drivers</h3>'+resultView(m.drivers);
    html+='<details><summary>Report and supporting evidence</summary>'+resultView(last)+'</details>'+
      action(button("export","Export report…") + (state.prefs?.history===false?"":button("publish","Add to knowledge…"))+
        (last.operation==="lab.capture" && rows.length && state.native?button("pcap","Export header PCAP…"):""));
    view("[data-evidence]").innerHTML=block(html);
    applyFilter();
  }
  async function refresh() {
    const [h,list]=await Promise.all([run("lab.history"),machinesRPC("list")]);
    if(state.epoch!==epoch) return;
    workers=list;records=h.rows;captureAvailable=h.capture_available;
    if(context.machine && !machine()) context.machine="";
    render();
  }
  async function execute(id,args){
    if(busy) return;
    remember();
    busy=true;currentRun="";capture=id==="lab.capture";
    const controls=view("[data-lab-controls]");
    controls.hidden=false;view("[data-packet-controls]").hidden=!capture;
    view("[data-lab-progress]").textContent="Requesting execution…";
    $$("button,select",page).forEach(x=>{if(!controls.contains(x)) x.disabled=true;});
    placeholder("Waiting for the shared execution service…");
    try {
      const result=await run(id,args,async (rid,r)=>{
        currentRun=rid;
        const visible=page.isConnected && state.epoch===epoch && !document.hidden;
        if(capture && !visible) {await api("run_cancel",{run_id:rid});return;}
        let msg=r.state+" · "+runProgress(r);
        if (r.sample) view("[data-evidence]").innerHTML=block("<b>Live counters · "+esc(timeOf(r.sample.at))+"</b>"+gridTable(
            Object.entries(r.sample.counters).map(([name,[rx,tx]])=>({adapter:name,received:rx,sent:tx})),["adapter","received","sent"]));
        if(capture){
          const data=await api("capture_control",{run_id:rid,command:"watch"});
          if(data.state!=="inactive") msg+=" · "+data.state+" · "+data.count+" headers";
        }
        view("[data-lab-progress]").textContent=msg;
      });
      if(state.epoch!==epoch) return;
      if(id==="remote.run") view("[data-evidence]").innerHTML=block(resultView(result));
      else if(id==="lab.interfaces" && !args.interface && selected!==id){
        adapters=result.report.measurements.rows;
        render();show(result);
      } else {
        if(id==="lab.interfaces" && !args.interface) adapters=result.report.measurements.rows;
        show(result);
      }
      if(result.report && state.prefs?.history!==false){
        const {run:rid,time:stamp,operation}=result.report;
        records=[{run:rid,stamp,operation},...records].slice(0,80);
      }
      status("Diagnostic finished");
    } catch(e){error(e);}
    finally{
      busy=false;capture=false;currentRun="";controls.hidden=true;
      $$("button,select",page).forEach(x=>x.disabled=false);
    }
  }
  page.onclick=async e=>{
    const b=e.target.closest("button");
    if(!b || b.disabled) return;
    if(b.hasAttribute("data-module")) return switchTo(b.dataset.module);
    const [op,id]=(b.dataset.lab||"").split(":");
    try {
      if(op==="cancel"&&currentRun) await api("run_cancel",{run_id:currentRun});
      if(["pause","resume","stop"].includes(op)&&capture&&currentRun) await api("capture_control",{run_id:currentRun,command:op});
      if(op==="adapters") await execute("lab.interfaces",{});
      if(op==="refresh") await refresh();
      if(op==="latency"||op==="speed") switchTo(op==="speed"?"lab.bandwidth":"lab.ping");
      if(op==="read") show({report:await run("lab.report",{report:id})});
      if(op==="use"){
        const a=last.measurements.rows[Number(id)];
        remember();context.interface=a.interface;context.network=a.addresses.find(x=>x.family==="IPv4")?.network||"";
        selected="lab.interfaces";render();show({report:last,live:transient});status("Selected "+a.interface);
      }
      if(op==="export") await exportFile(last.operation+"-"+last.run+".json",last);
      if(op==="pcap") await api("export",{capture:last.run,name:last.run+".pcap"});
      if(op==="publish"){
        const report=last.run;
        const collections=(await knowledgeRPC("home")).collections.filter(k=>!k.shared);
        const dialog=modal("Add a diagnostic snapshot",collections.length?block(label("Collection",kbSelect("collection",collections))+
          "<p>Devices, addresses and observations will be searchable by authorized collection readers.</p>"+button("save","Review publication",true)):
          block("Create a collection in this workspace first."+action(goBtn("Collections"))));
        const save=$('[data-lab="save"]',dialog);
        if(save) save.onclick=async ()=>{
          const collection=$('[name="collection"]',dialog).value;
          closeDialog();
          try {modal("Indexed diagnostic",resultView(await run("lab.publish",{report,collection})));} catch(e){modal("Publication failed",errorBox(e));}
        };
      }
    } catch(e){error(e);}
  };
  if(initial) selected=tools.find(t=>t.id===initial)?.id||"lab.history";
  setPage(page,heading("Network Laboratory")+"<p>Opening local workbench…</p>");
  refresh().catch(e=>setPage(page,heading("Network Laboratory")+errorBox(e)));
}

"use strict";

// Per-tab state. Only durable, scoped assessments can enter the dashboard or knowledge index.
function securityPage(page, initial) {
  const epoch=state.epoch, view=s=>$(s,page), act=kbActions, pad=kbBlock;
  const buttons=(op,title,primary=false)=>'<button type="button" data-sec="'+esc(op)+'"'+(primary?' class="primary"':'')+'>'+esc(title)+'</button>';
  const run=(id,args={},observe)=>api("run",{id:"security."+id,args},observe);
  const specs=state.tools.filter(x=>x.group==="Security Laboratory");
  const spec=k=>specs.find(t=>t.id==="security."+k);
  const modules=["assess","web","network","files","jwt","crypto","forensics","audit","dependencies","compare"];
  const labels={jwt:"Authentication and JWT",files:"File and Malware Analysis",compare:"Hardening and Remediation"};
  const name=k=>labels[k]||spec(k)?.name||k;
  let selected=(initial||"").replace(/^security\./,""), history, busy=false, rid="", last=null, pageNumber=0;
  if(["verify","status","report","publish"].includes(selected))selected="history";
  if(selected==="brief")selected="reports";
  if(![...modules,"osv","auth","history","overview","reports","config"].includes(selected)) selected="";
  const reviewing=()=>["overview","history","reports","config"].includes(selected);
  const active=()=>page.isConnected && epoch===state.epoch;
  const note=s=>'<p class="note-line">'+esc(s)+'</p>';
  const output=()=>view("[data-sec-result]");
  const fail=e=>{if(active()) {output().innerHTML=errorBox(e);status(e.message||"Assessment failed");}};
  function nav(){
    const list=[["","Laboratory"],["overview","Overview"],["history","Findings and history"],["reports","Reports"],["config","Review settings"],...(reviewing()&&selected!=="history"?[["compare","Compare assessments"]]:modules.map(k=>[k,name(k)]))];
    return '<div class="switches">'+list.map(([k,v])=>'<button type="button" data-sec="go:'+k+'" class="'+
      (({auth:"jwt",osv:"assess"}[selected]||selected)===k?"chosen":"")+'">'+esc(v)+'</button>').join("")+'</div>';
  }
  function home(){
    const icons=["shield","monitor","network","search","shield","code","clock","list","workflow","activity"];
    return panel("Defensive assessments","shield",pad('<div class="section-list" data-sec-home>'+
      modules.map((k,i)=>'<button class="launch" data-sec="go:'+k+'">'+icon(icons[i],22)+'<span><b>'+esc(name(k))+'</b><small>'+esc(spec(k).description)+'</small></span></button>').join("")+
      '</div>'+note("Analysis runs locally without AI. Web review and OSV use separate approved connections. Workers retain their existing operation limits.")));
  }
  function summary(){
    const observed=history.findings, count=(key,value)=>observed.filter(row=>row[key]===value).length;
    const stats=[["Saved assessments",history.total],["Critical",count("severity","Critical")],
      ["High",count("severity","High")],["Awaiting review",count("verification","Needs Manual Review")]];
    return '<section class="resources sec-review" aria-label="Assessment overview" data-review-overview>'+
      stats.map(([label,value],i)=>'<div class="measure '+(i>0&&i<3&&value?"attention":"")+'"><div><b>'+esc(label)+'</b><output>'+value+'</output></div><small>'+(i?"This page":"Current scope")+'</small></div>').join("")+'</section>';
  }
  function reviewPage(){
    if(selected==="config"){
      const docker=state.deps.find(d=>d.binary==="docker");
      return panel("Review settings","settings",pad(facts([
        ["Workspace",scopeLabel()],["Saved activity",state.prefs.history===false?"Disabled":"Enabled"],
        ["Evidence store","Local encrypted Security Laboratory records"],["Report destination","Choose a new file for each export"],
        ["Network","No connections during evidence review"],["Models and agents","Off for evidence review"],
        ["Docker CLI",docker?.status||"Unknown"],["Sandbox execution","Unavailable"],["Apex","Not integrated"]])+
        note("Docker command detection does not establish isolation. This edition cannot run a target or start an autonomous assessment.")+
        act(goBtn("Storage")+goBtn("Permissions")+goBtn("Projects"))));
    }
    if(selected==="history")return dashboard();
    const overview=selected==="overview";
    return (overview?summary():"")+panel(overview?"Recent assessments":"Saved reports","list",pad(
      note(overview?"Select a saved assessment to review its evidence and record a decision. All counts reflect the current operator, workspace and machine.":"Open an assessment to choose a severity and request a redacted PDF or JSON. Original evidence stays in the local laboratory.")+
      act((pageNumber?buttons("prev","Newer"):"")+buttons("refresh","Refresh")+(history.more?buttons("next","Older"):"")+goBtn("Execution History")+"<small>Page "+(pageNumber+1)+"</small>")+
      '<div data-review-records>'+(history.rows.length?'<div class="table-wrap"><table><thead><tr><th>Acquired</th><th>Method</th><th>Target</th><th>Observations</th><th>Report</th></tr></thead><tbody>'+
      history.rows.map(r=>'<tr><td>'+esc(stampOf(r.time))+'</td><td>'+esc(name(r.operation.split(".")[1]))+'</td><td>'+esc(r.target)+'</td><td>'+history.findings.filter(i=>i.assessment===r.run).length+'</td><td>'+buttons("open:"+r.run,"Open")+'</td></tr>').join("")+
      '</tbody></table></div>':note("No saved assessments in this scope. Use the Security Laboratory to review a declared configuration or choose another project."))+'</div>'+
      act(buttons("go:auth","Review declared settings",true)+buttons("go:history","Findings and history")+goBtn("Projects"))));
  }
  function dashboard(){
    return panel("Findings and assessment history","list",pad(
      '<div class="workgrid">'+label("Search this page",inp("filter"))+
      label("Severity",sel("severity",["All",...history.levels]))+label("Status",sel("status",["All",...history.states]))+label("Verification",sel("verification",["All",...history.verification]))+'</div>'+
      act((pageNumber?buttons("prev","Newer"):"")+buttons("refresh","Refresh")+(history.more?buttons("next","Older"):"")+"<small>Page "+(pageNumber+1)+" · up to 20 assessments</small>")+
      '<div data-sec-list></div><h3>Assessment history</h3><div data-sec-history></div>'));
  }
  function filter(){
    const val=k=>view('[name="'+k+'"]').value;
    const term=val("filter").toLowerCase(), match=x=>pretty(x).toLowerCase().includes(term);
    const rows=history.findings.filter(x=>match(x)&&["severity","status","verification"].every(k=>val(k)==="All"||x[k]===val(k)));
    rows.sort((a,b)=>history.levels.indexOf(a.severity)-history.levels.indexOf(b.severity));
    view("[data-sec-list]").innerHTML=rows.length?'<div class="table-wrap"><table><thead><tr><th>Severity</th><th>Finding</th><th>Component</th><th>Verification</th><th>Status</th></tr></thead><tbody>'+
      rows.map(x=>"<tr><td>"+esc(x.severity)+"</td><td>"+buttons("open:"+x.assessment+":"+x.id,x.title)+"</td><td>"+esc(x.component)+"</td><td>"+esc(x.verification)+"</td><td>"+esc(x.status)+"</td></tr>").join("")+"</tbody></table></div>":note("No matching findings in this scope.");
    view("[data-sec-history]").innerHTML=history.rows.filter(match).map(r=>act(buttons("open:"+r.run,kbDate(r.time)+" · "+name(r.operation.split(".")[1]))+"<small>"+esc(r.target)+" · "+esc(r.run)+"</small>")).join("")||note("No matching assessments.");
  }
  function form(k){
    const t=spec(k);
    let extra="";
    if(["jwt","auth"].includes(k)) extra=act(buttons("go:jwt","Token inspection",k==="jwt")+buttons("go:auth","Authentication configuration",k==="auth"));
    if(["assess","osv"].includes(k)) extra=act(buttons("go:assess","Offline inventory",k==="assess")+buttons("go:osv","OSV lookup",k==="osv")+buttons("go:network","Network evidence")+buttons("go:audit","Local audit"))+
      note("Offline coverage includes two advisories for requests, lodash and lodash-es. Check current vendor guidance.");
    if(k==="network") extra=act(buttons("sources","Choose network reports…")+goBtn("Network Laboratory"));
    if(k==="audit") extra=note("Review authentication and service exposure separately.")+act(buttons("go:auth","Application configuration")+buttons("go:network","Service exposure"));
    if(k==="dependencies") extra=act(goBtn("Projects")+goBtn("Git")+buttons("go:compare","Compare inventories"));
    const fields=t.fields.map(f=>{
      if(k==="compare") return label(f.label,kbSelect(f.key,history.rows.map(r=>({id:r.run,name:kbDate(r.time)+" · "+r.operation+" · "+r.target+" · "+r.run.slice(0,8)})),"","Choose from this history page"))+
        label("Or enter "+f.key+" ID",inp(f.key+"ID"));
      return '<div data-sec-field="'+f.key+'">'+fieldHtml(f,f.key==="path"&&k==="dependencies"&&state.project?".":undefined)+'</div>';
    }).join("");
    return panel(t.name,"shield",'<form data-sec-form class="formbody" autocomplete="off">'+note(t.description)+extra+fields+
      act('<button class="primary" data-sec-run type="submit">'+(t.permission==="review"?"Request review":k==="compare"?"Compare evidence":"Run inspection")+"</button>"+
        (state.native&&t.fields.some(f=>f.key==="path")?buttons("folder","Browse directory…"):""))+"</form>");
  }
  function render(){
    last=null;
    selectedTools["Security Laboratory"]="security."+(selected||"home");
    if(active())drawTree();
    const headline=heading(({overview:"Security Overview",reports:"Security Reports",history:"Assessment History",config:"Security Configuration"})[selected]||"Security Laboratory",scopeLabel()+" · "+history.machine);
    setPage(page,headline+(selected?nav():act(buttons("go:overview","Security overview",true)+buttons("go:history","Findings and history")+buttons("go:reports","Reports")+buttons("refresh","Refresh")+"<small>"+history.rows.length+" recent assessments · "+history.findings.filter(x=>x.status==="Open").length+" open observations</small>"))+
      (state.prefs?.history===false?note("Activity history is off. New reports are transient."):"")+
      (reviewing()?reviewPage():selected?form(selected):home())+
      '<div class="actions" data-sec-controls hidden><strong data-sec-progress></strong>'+buttons("cancel","Cancel execution")+'</div>'+
      '<div style="margin-top:10px">'+panel("Assessment and evidence","activity",'<div data-sec-result>'+pad("Select a module or inspect a saved assessment.")+"</div>")+"</div>"+
      (reviewing()?"":act(goBtn("Execution History")+goBtn("Agent Manager")+goBtn("Machine Manager")+goBtn("Knowledge Home"))));
    if(selected==="history"){
      for(const k of ["filter","severity","status","verification"]) view('[name="'+k+'"]').oninput=filter;
      filter();
    }
    const f=view("[data-sec-form]");
    if(!f) return;
    if(selected==="crypto"){
      const update=()=>{
        const op=f.elements.action.value;
        const keys=["action",...(op==="Review algorithm"?["algorithm"]:op==="Secure random"?["length"]:op.startsWith("Inspect")?["public_key"]:
          op.startsWith("Verify")?["text","public_key","expected"]:op.startsWith("HMAC")?["key","text",...(op.endsWith("verify")?["expected"]:[])]:["text"])];
        $$("[data-sec-field]",f).forEach(x=>{x.hidden=!keys.includes(x.dataset.secField);f.elements.namedItem(x.dataset.secField).disabled=x.hidden;});
      };
      f.elements.action.onchange=update;update();
    }
    f.onsubmit=e=>{
      e.preventDefault();
      const args=dataOf(f);
      if(selected==="compare") for(const k of ["before","after"]){args[k]=args[k+"ID"]||args[k];delete args[k+"ID"];}
      if(["jwt","crypto"].includes(selected)) for(const x of ["token","key","text","public_key","expected"]) if(f.elements[x]) f.elements[x].value="";
      execute(selected,args);
    };
  }
  async function load(){
    const h=await run("history",{page:String(pageNumber)});
    if(active()) history=h;
  }
  function show(r,live={},focus=""){
    last=r;
    const info=facts([["Assessment",r.run],["Tool",r.operation],["Target",r.target],["Machine",r.machine],["Project",r.project||"Global"],["Acquired",kbDate(r.time)]]);
    const actions=r.saved?buttons("publish","Add to knowledge…")+buttons("go:compare","Compare evidence"):"";
    const download=r.saved?'<div data-review-export>'+act(label("Include severity",sel("exportSeverity",["All",...history.levels]))+buttons("brief:PDF","Export redacted PDF…",true)+buttons("brief:JSON","Export redacted JSON…"))+
      note("Exports omit original labels, raw evidence, addresses and file paths. Evidence fingerprints can still be sensitive. A completed review cannot certify software security.")+'<div role="status" data-export-state></div></div>':"";
    const detail=r.findings.map(i=>'<details data-fid="'+i.id+'" '+((focus?focus===i.id:i===r.findings[0])?"open":"")+'><summary>'+esc(i.severity+" · "+i.title+" · "+i.status)+'</summary>'+
      facts([["Verification",i.verification],["Component",i.component],["Confidence",i.confidence],["Classification",i.classification],["Source",i.source],["Advisories",i.advisories.join(", ")||"—"]])+
      resultView(i.evidence)+"<p>"+esc(i.remediation)+"</p>"+
      (r.saved?act(label("Remediation",sel("triage",history.states,i.status))+buttons("status:"+i.id,"Record status…"))+act(label("Verification",sel("evidenceDecision",history.verification,i.verification))+buttons("verify:"+i.id,"Review evidence…")):"")+"</details>").join("");
    output().innerHTML=pad(info+download+act(actions)+note("Verification records your judgment. It does not rerun tests or change any configuration.")+
      (Object.keys(live).length?"<h3>Live output · excluded from reports</h3>"+resultView(live)+buttons("clear","Clear live output"):"")+
      "<h3>Findings</h3>"+detail+"<h3>Supporting evidence</h3>"+resultView(r.evidence)+
      (r.decisions.length?"<h3>Decision history</h3>"+resultView(r.decisions):"")+
      "<details><summary>Full local assessment</summary>"+note("Full evidence may contain local paths and machine identifiers. Keep the original file private.")+buttons("export","Export full local JSON…")+resultView(r)+"</details>");
    (focus?view('[data-fid="'+focus+'"]'):output())?.scrollIntoView({block:"nearest"});
  }
  async function execute(key,args,focus=""){
    if(busy) return;
    busy=true;rid="";
    const controls=view("[data-sec-controls]");
    controls.hidden=false;
    view("[data-sec-progress]").textContent="Requesting execution…";
    output().innerHTML="";
    const disabled=$$("button,select,input,textarea",page).filter(b=>!controls.contains(b)&&!b.disabled);
    disabled.forEach(b=>b.disabled=true);
    try {
      const value=await run(key,args,(id,r)=>{rid=id;if(active())view("[data-sec-progress]").textContent=r.state+" · "+runProgress(r);});
      if(!active())return;
      if(key==="compare"){
        last=value;
        output().innerHTML=pad(act(buttons("export","Export comparison…"))+resultView(value));
      } else {
        if(key!=="report"){
          await load();if(!active()) return;
          if(selected==="history")filter();
          if(selected==="overview")view("[data-review-overview]").outerHTML=summary();
        }
        show(value.report||value,value.live,focus);
      }
      status("Security review finished");
    } catch(e){fail(e);}
    finally{busy=false;controls.hidden=true;disabled.forEach(b=>b.disabled=false);}
  }
  page.onclick=async e=>{
    const b=e.target.closest("button");
    if(!b||b.disabled)return;
    const [op,id,focus]=(b.dataset.sec||"").split(":");
    try{
      if(op==="cancel"&&rid) return await api("run_cancel",{run_id:rid});
      if(busy)return;
      if(op==="folder"||b.dataset.browse){const path=await api("browse",{mode:op==="folder"?"folder":"file"});if(active()&&path)view('[name="path"]').value=path;}
      if(op==="go"){selected=id;render();}
      if(["next","prev","refresh"].includes(op)){pageNumber=op==="next"?pageNumber+1:op==="prev"?Math.max(0,pageNumber-1):0;await load();if(active())render();}
      if(op==="open") await execute("report",{report:id},focus);
      if(op==="clear")show(last);
      if(op==="export")await exportFile("security-"+(last.run||last.after)+".json",last);
      if(op==="brief"){
        busy=true;
        const area=view("[data-export-state]");
        const controls=$$("button",view("[data-review-export]"));
        controls.forEach(button=>button.disabled=true);
        try{
          const brief={report:last.run,revision:String(last.decisions.length),format:id,severity:view('[name="exportSeverity"]').value};
          const filename="review-"+last.run.slice(0,12)+"-"+brief.severity.toLowerCase()+"."+id.toLowerCase();
          area.textContent="Waiting for report approval…";
          if(state.native){
            const result=await api("export",{name:filename,brief});
            area.textContent=result.saved?"Saved "+result.bytes+" bytes.":"Export cancelled.";
          }else{
            const reply=await run("brief",brief);
            if(!active())return;
            const data=Uint8Array.from(atob(reply.base64),ch=>ch.charCodeAt(0));
            const url=URL.createObjectURL(new Blob([data],{type:id==="PDF"?"application/pdf":"application/json"}));
            const anchor=document.createElement("a");
            anchor.download=filename;anchor.href=url;anchor.click();
            setTimeout(()=>URL.revokeObjectURL(url),4000);
            area.textContent="Sent "+data.length+" bytes to browser downloads.";
          }
        }catch(err){area.textContent=err.message;}
        finally{busy=false;controls.forEach(button=>button.disabled=false);}
      }
      if(op==="verify"){
        const finding=last.findings.find(i=>i.id===id);
        const chosen=$('[name="evidenceDecision"]',b.closest("details")).value;
        if(chosen===finding.verification){status("Choose a different evidence decision first.");return;}
        await execute("verify",{report:last.run,finding:id,revision:String(finding.revision),verification:chosen},id);
      }
      if(op==="status"){
        const finding=last.findings.find(i=>i.id===id);
        const chosen=$('[name="triage"]',b.closest("details")).value;
        if(chosen===finding.status){status("Choose a different status first.");return;}
        await execute("status",{report:last.run,finding:id,revision:String(finding.revision),status:chosen},id);
      }
      if(op==="sources"){
        const h=await api("run",{id:"lab.history",args:{}});
        if(!active())return;
        const rows=h.rows.filter(r=>!["lab.subnet","lab.ping","lab.capture","lab.bandwidth"].includes(r.operation));
        const d=modal("Network Laboratory evidence",pad(rows.map(r=>'<p><label><input type="checkbox" value="'+esc(r.run)+'"> '+esc(kbDate(r.stamp)+" · "+r.operation+" · "+r.run)+'</label></p>').join("")||"No compatible reports. Collect diagnostics first.")+act(buttons("choose","Use selected reports")));
        $('[data-sec="choose"]',d).onclick=()=>{view('[name="reports"]').value=$$("input:checked",d).map(x=>x.value).join(" ");closeDialog();};
      }
      if(op==="publish"){
        const report=last.run, list=(await knowledgeRPC("home")).collections.filter(k=>!k.shared);
        if(!active())return;
        const d=modal("Add security evidence",pad(list.length?label("Collection",kbSelect("collection",list))+note("This snapshot makes identifiers, paths and technical evidence searchable by authorized collection readers.")+buttons("save","Review publication",true):"Create a local collection first."+act(goBtn("Collections"))));
        const save=$('[data-sec="save"]',d);
        if(save) save.onclick=async()=>{
          const collection=$("select",d).value;closeDialog();
          try{const result=await run("publish",{report,collection});if(active())modal("Indexed assessment",resultView(result));}
          catch(e){if(active())modal("Publication failed",errorBox(e));}
        };
      }
    }catch(e){fail(e);}
  };
  setPage(page,heading("Security Laboratory")+note("Opening scoped evidence…"));
  load().then(()=>{if(active())render();}).catch(e=>setPage(page,heading("Security Laboratory")+errorBox(e)));
}

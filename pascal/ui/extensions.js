"use strict";
const pluginPanels = new Map();
function syncExtensionNav() {
  for (const [key,value] of pluginPanels) {
    NAV[value.workspace]=NAV[value.workspace].filter(n=>n!==key);
    pages.delete(key);
  }
  pluginPanels.clear();
  for(const row of state.extensionPanels || []) {
    const key="Plugin / "+row.plugin+" / "+row.name;
    if(!NAV[row.workspace] || pluginPanels.has(key)) continue;
    pluginPanels.set(key,row);
    NAV[row.workspace].push(key);
  }
}
function extensionPanel(p,name) {
  const row=pluginPanels.get(name);
  if(!row || !toolBy(row.id)) return setPage(p,heading("Extension unavailable")+goBtn("Plugin Manager"));
  setPage(p,heading(row.name,row.plugin)+panel("Workspace tool","plug",
    '<div class="pad"><p>'+esc(row.text)+'</p><button data-launch class="primary">'+esc(toolBy(row.id).name)+'</button></div>'));
  $("[data-launch]",p).onclick=()=>openTool(row.id);
}
function extensionPage(p,pageName){
  const q=s=>$(s,p), value=n=>q('[name="'+n+'"]')?.value || "",
    rpc=(action,data={})=>api("extensions",{action,...data}),
    btn=(action,text,idx="",primary=false)=>'<button type="button" data-px="'+action+'" data-idx="'+esc(String(idx))+'" class="'+(primary?"primary":"")+'">'+esc(text)+'</button>',
    row=(...a)=>'<div class="actions">'+a.join("")+'</div>',
    box=(title,body)=>panel(title,"plug",'<div class="pad">'+body+'</div>'),
    json=o=>JSON.stringify(o,null,2),
    pre=o=>'<pre>'+esc(typeof o==="string"?o:json(o))+'</pre>',
    pair=(k,v)=>'<dt>'+esc(k)+'</dt><dd>'+esc(String(v||"None"))+'</dd>',
    select=(n,items,choice="")=>'<select name="'+n+'">'+items.map(x=>'<option '+(x===choice?"selected":"")+'>'+esc(x)+'</option>').join("")+'</select>',
    tabs=["Installed","Available","Updates","Disabled","Permissions","Logs","Sources","Import and export","Developer mode"];
  let info,tab=pageName==="Plugin Marketplace"?1:pageName==="Plugin Workbench"?8:0,
    selected="",search="",category="All categories",trust="All publishers",source="Bundled",remote=[],list=[],chosen=null,busy=false,notice="",draft="",scratch="",config="{}",testInput="Example text",activeTemplate="Basic";
  function remember(){
    if(!q('[name="manifest"]'))return;
    draft=value("manifest");config=value("defaults");testInput=value("sample");
  }
  function message(s){notice=s;if(q("[role=status]"))q("[role=status]").textContent=s;}
  async function load(update=false){
    info=await rpc("list");
    if(update){
      const next=await api("state");
      if(next.epoch!==state.epoch)return location.reload();
      state=next;syncExtensionNav();drawTree();
      for(const key of ["Plugin Tools","Plugin Manager","Plugin Marketplace","Plugin Workbench","AI Provider Setup Center","Agent Manager","Built-in Tools"])
        if(key!==pageName)pages.delete(key);
      $("#footTools").textContent=state.tools.length+" registered tools";
    }
    if(remote.length && update)remote=await rpc("validate",{text:JSON.stringify({format:"pascal.registry/1",packages:remote.map(i=>i.manifest)})});
    if(!draft)draft=json(info.templates[activeTemplate]);
    draw();
  }
  async function change(action,data){
    await api("run",{id:"plugins.change",args:{action,data:JSON.stringify(data),revision:String(info.revision)}});
    message("Saved. Review the current status and grants.");
    if(["install","update","repair","rollback","enable","disable","revoke","uninstall"].includes(action)){
      tab=action==="install" || action==="update" ? 4 : 0;
      selected=data.id || data.manifest.id;
    }
    await load(true);
  }
  function toolbar(){
    return '<div class="switches">'+tabs.map((name,i)=>'<button data-px="tab" data-idx="'+i+'" class="'+(tab===i?"chosen":"")+'">'+name+'</button>').join("")+'</div>';
  }
  function sorted(){
    let choices=Object.values(info.installed);
    if(tab===1 || tab===2)choices=source==="Bundled"?info.packages:remote;
    const newer=(a,b)=>a.split(".").reduce((n,x,i)=>n || +x-Number(b.split(".")[i]),0)>0;
    return choices.filter(x=>{
      const m=x.manifest,r=info.installed[m.id];
      return (tab!==3 || !x.active) && (tab!==2 || (r && newer(m.version,r.manifest.version))) &&
        (category==="All categories" || m.category===category) &&
        (trust==="All publishers" || x.trust===trust || (trust==="Featured" && x.featured)) &&
        [m.id,m.name,m.publisher,m.description].join(" ").toLowerCase().includes(search.toLowerCase());
    }).sort((a,b)=>a.manifest.name.localeCompare(b.manifest.name) || b.manifest.version.localeCompare(a.manifest.version,undefined,{numeric:true}));
  }
  function collection(){
    const browse=[1,2].includes(tab);
    list=sorted();
    chosen=list.find(x=>x.digest===selected || x.manifest.id===selected)||list[0];
    const filter=label("Search",inp("filter",search))+
      label("Category",select("category",["All categories",...info.categories],category))+
      label("Trust",select("trust",["All publishers","Featured","Official","Verified publisher","Community","Unverified"],trust))+
      (browse?label("Repository",select("source",["Bundled",...(remote.length?["Imported"]:[]),...Object.keys(info.sources)],source))+
        row(btn("fetch","Refresh repository"),btn("tab","Manage sources",6)):"");
    return '<div class="px-grid">'+box(browse?"Available plugins":"Installed plugins",filter+
      '<div class="px-list">'+list.map((x,i)=>'<button data-px="select" data-idx="'+i+'" aria-pressed="'+(chosen===x)+'">'+
      esc(x.manifest.name)+'<small>'+esc(x.manifest.version+" / "+(browse?x.trust:x.active?"Enabled":"Disabled"))+'</small></button>').join("")+
      (list.length?"":'<p class="empty">No matching plugins</p>')+'</div>')+
      (chosen?details(chosen,browse):box("Plugin details","<p>"+(tab===2?"No newer version in this source.":"Select an available package or import a local file.")+"</p>"+row(btn("tab","Browse marketplace",1),btn("tab","Import package",7))))+'</div>';
  }
  function details(item,browse){
    const m=item.manifest,r=info.installed[m.id],same=r?.digest===item.digest;
    const deps=Object.entries(m.dependencies).map(([k,b])=>k+" "+b.min+" to "+(b.max||"latest")+" / "+(info.installed[k]?.manifest.version||"missing")).join(", ");
    const tools=m.tools.map(t=>[t,"ext."+m.id+"."+t.id+".v"+m.version.split(".")[0]]);
    const warning=item.trust==="Unverified"?"Unsigned package. Check its source before granting access.":item.trust==="Community"?"Signed by an unpinned publisher. Verify the fingerprint independently.":"Trust identifies a source. Review all requested access.";
    let body='<p>'+esc(m.description)+'</p><dl>'+
      pair("Package",m.id+" / "+m.version+" / "+m.category)+pair("Publisher",m.publisher+" / "+item.trust)+
      pair("License",m.license)+pair("Compatibility",item.compatible?"Compatible with this workstation":"Incompatible with this version")+
      pair("Dependencies",deps)+pair("Requested permissions",m.permissions.join(", "))+
      (m.provider?pair("Provider endpoint",m.provider.endpoint):"")+
      (r?pair("Installed",r.manifest.version+" / "+(r.active?"Enabled":"Disabled"))+pair("Required by",r.required_by.join(", ")):"")+'</dl>';
    body+='<p>'+esc(warning)+'</p>';
    if(browse){
      if(item.compatible)body+=row(btn(!r?"install":same?"repair":"update",!r?"Review installation":same?"Repair from this package":"Review update","",true),btn("inspect","Inspect manifest"));
      if(r && same)body+=row(btn("installed","Manage installed copy"));
    } else {
      if(tab===4){
        body+='<p>Only selected capabilities are available. Changing grants retires contributed agent identities and removes their timers. Saved workflows remain.</p>'+
        m.permissions.map(k=>'<label class="px-grant"><input type="checkbox" data-grant value="'+esc(k)+'" '+(r.grants.includes(k)?"checked ":"")+(k==="admin.request"?"disabled":"")+'>'+esc(k)+'</label>').join("")+
        label("Grant duration in minutes (0 keeps grants)",inp("minutes","0","number"))+
        '<label class="px-grant"><input type="checkbox" name="ack">I reviewed this package, publisher and selected access</label>'+
        row(btn("enable","Review and enable","",true),btn("revoke","Revoke all grants"));
        if(r.expires)body+="<p>Grant expiry "+esc(stampOf(r.expires))+"</p>";
      }else{
        body+=row(btn("grants","Permissions","",true),r.enabled?btn("disable","Disable"):"",btn("inspect","Inspect manifest"),btn("uninstall","Uninstall"));
        body+=row(...tools.filter(([,id])=>toolBy(id)).map(([t,id])=>btn("run",t.name,id)),m.agents.length?goBtn("Agent Manager"):"",m.provider?goBtn("AI Provider Setup Center"):"",m.triggers.length||m.tools.some(t=>t.node)?goBtn("Automation Studio"):"");
        if(Object.keys(m.config).length)body+=label("Plugin settings (JSON)",area("settings",json(r.config),4))+btn("configure","Review configuration");
        body+=row(btn("export","Export package"),btn("backup","Back up settings and data"));
        if(r.history.length)body+=row(btn("rollback","Roll back to "+r.history.at(-1).manifest.version));
        body+='<details><summary>Stored data and versions</summary>'+pre({data:r.data,previous:r.history.map(x=>x.manifest.version),agents:r.agents,timers:r.timers})+'</details>';
      }
    }
    body+='<details><summary>Publisher and integrity</summary><dl>'+pair("Author",m.author)+pair("SHA-256",item.digest)+pair("Signing fingerprint",item.fingerprint)+pair("Repository",m.repository)+pair("Homepage",m.homepage)+'</dl>'+
      (item.fingerprint?row(btn(item.trust==="Verified publisher"?"unpin":"pin",item.trust==="Verified publisher"?"Remove publisher trust":"Pin reviewed publisher key")):"")+'</details>';
    body+='<details><summary>Documentation and changelog</summary><p>'+esc(m.documentation||m.description)+'</p>'+pre(m.changelog||"No changelog supplied.")+
      '<p>Review the package, install it, then select the minimum permissions you need. Upgrades start disabled.</p></details>'+
      '<details><summary>Entry points and access</summary>'+pre({tools:m.tools,agents:m.agents,provider:m.provider,triggers:m.triggers,panels:m.panels,events:m.events})+'</details>';
    return box(m.name,body);
  }
  function sources(){
    return '<div class="px-grid">'+box("Repository sources",'<p>Bundled packages work offline. Your sources are private to this project and controller.</p>'+
      Object.entries(info.sources).map(([id,d])=>'<p><b>'+esc(id)+'</b><br>'+esc(d.location)+'</p>'+row(btn("read","Browse",id),btn("remove","Remove",id))).join("")+
      '<p>Official packages match the bundled content. Verified publishers match your pinned keys. Community signatures are unpinned. Unsigned releases are unverified.</p>')+
      box("Add a repository",label("Short lowercase name",inp("alias","team"))+
      label("Absolute path, HTTPS address or github:owner/repository@ref",inp("location",""))+
      label("Project bearer token alias (optional)",inp("credential",""))+
      '<p>Use a JSON package, an index or a directory. Private HTTPS repositories require a project credential bound to the same origin. Never enter a key here.</p>'+
      row(btn("add","Save source","",true),btn("browse","Inspect once"))+
      '<details><summary>Reviewed publisher keys</summary>'+pre(info.publishers)+Object.keys(info.publishers).map(k=>btn("forget","Remove "+k.slice(0,12),k)).join("")+'</details>')+'</div>';
  }
  function workbench(){
    return '<div class="px-grid">'+box("Plugin project",label("Starter",select("starter",Object.keys(info.templates),activeTemplate))+
      row(btn("new","Create project"),btn("tab","Open package",7))+
      '<p>Workspace files</p>'+row(btn("source","plugin.json"),btn("sdk","SDK reference"),btn("bindings","Host bindings"))+
      '<p>Drafts stay in this editor until exported. The local runner accepts pure transforms and does not install a package.</p>'+
      label("Settings overrides",area("defaults",config,3))+label("Test input",area("sample",testInput,3))+label("Transform ID (blank uses first)",inp("testtool",""))+
      row(btn("test","Run local test","",true),btn("debug","Trace steps")))+
      box("Manifest editor",area("manifest",draft,19)+row(btn("validate","Validate and verify","",true),btn("build","Build package"),btn("publish","Export registry index"),btn("stage","Review installation"))+
      '<p>Use the offline SDK to sign packages. Publish the exported index to your own repository after review.</p><div data-console>'+pre(scratch||"Validation and test results appear here.")+'</div>')+'</div>';
  }
  function body(){
    if(tab===5)return box("Lifecycle and execution logs",'<div class="table-wrap"><table><thead><tr><th>Time</th><th>Plugin</th><th>Version</th><th>Event</th><th>Message / execution</th></tr></thead><tbody>'+
      info.logs.map(v=>'<tr>'+[stampOf(v.stamp),v.plugin,v.version,v.event,v.message+" "+v.run].map(x=>'<td>'+esc(x)+'</td>').join("")+'</tr>').join("")+'</tbody></table></div>'+goBtn("Execution History"));
    if(tab===6)return sources();
    if(tab===7)return box("Import and export",label("Local JSON package, index or settings backup",'<input type="file" data-import accept=".json">')+
      area("package","",10)+row(btn("import","Inspect package","",true),btn("restore","Restore settings"),btn("backupAll","Export scoped backup"))+
      '<p>Export one plugin in Installed. Backups exclude vault values, approval receipts and grants. Restore settings only after reinstalling the same package version.</p>'+
      Object.keys(info.retained).map(k=>row(btn("retained","Export retained data for "+k,k))).join(""));
    if(tab===8)return workbench();
    return collection();
  }
  function draw(){
    setPage(p,heading(pageName,"Scope: "+scopeLabel()+" / Declarative packages only")+ '<div class="px-main">'+toolbar()+'<div role="status">'+esc(notice)+'</div>'+body()+'</div>');
    if(q("[data-import]"))q("[data-import]").onchange=async e=>{
      const f=e.target.files[0];if(f && f.size<=1000000)q("[name=package]").value=await f.text();else message("Choose a JSON file up to 1 MB.");
    };
    if(q("[name=filter]")){
      q("[name=filter]").oninput=e=>{search=e.target.value;draw();q("[name=filter]").focus();};
      q("[name=category]").onchange=e=>{category=e.target.value;draw();};
      q("[name=trust]").onchange=e=>{trust=e.target.value;draw();};
      q("[name=source]")?.addEventListener("change",e=>{source=e.target.value;if(source!=="Imported")remote=[];draw();});
    }
  }
  function browse(packages,repo){
    remote=packages;source=repo;tab=1;selected="";search="";category="All categories";trust="All publishers";draw();
  }
  async function command(a,k){
    remember();
    const m=chosen?.manifest,id=m?.id,r=info.installed[id];
    if(a==="tab"){tab=+k;selected="";notice="";search="";category="All categories";trust="All publishers";await load();return;}
    if(a==="select"){selected=list[+k].digest;return draw();}
    if(a==="grants"||a==="installed"){selected=id;tab=a==="grants"?4:0;return draw();}
    if(["install","update","repair"].includes(a))return change(a,{manifest:m});
    if(["disable","revoke","rollback","uninstall"].includes(a))return change(a,{id});
    if(a==="enable")return change(a,{id,grants:$$("[data-grant]:checked",p).map(n=>n.value),minutes:Number(value("minutes")),acknowledge:q("[name=ack]").checked});
    if(a==="configure")return change(a,{id,config:JSON.parse(value("settings"))});
    if(a==="pin"||a==="unpin"||a==="forget")return change(a==="forget"?"unpin":a,{fingerprint:k||chosen.fingerprint,publisher:m?.publisher||""});
    if(a==="run")return openTool(k);
    if(a==="export")return exportFile(id+".pascal.json",m);
    if(a==="backup"||a==="retained")return exportFile((k||id)+".settings.json",k?info.retained[k]:r.backup);
    if(a==="backupAll")return exportFile("plugin-backup.json",{packages:Object.values(info.installed).map(x=>x.manifest),settings:Object.values(info.installed).map(x=>x.backup),retained:info.retained});
    if(a==="restore"){
      const parsed=JSON.parse(value("package"));
      if(parsed.settings){
        const key=await askText("Restore one plugin","Installed plugin ID",parsed.settings[0]?.id||"");
        if(!key)return;
        const match=parsed.settings.find(x=>x.id===key)||parsed.retained?.[key];
        if(!match)throw Error("No matching settings in this backup.");
        return change("restore",match);
      }
      return change("restore",parsed);
    }
    if(a==="remove")return change("remove_source",{id:k});
    if(a==="add")return change("add_source",{id:value("alias"),location:value("location"),credential:value("credential")});
    if(["read","browse","fetch"].includes(a)){
      if(a==="fetch" && ["Bundled","Imported"].includes(source))return load();
      const data=a==="browse"?{location:value("location"),credential:value("credential")}:info.sources[k||source];
      const result=await api("run",{id:"plugins.discover",args:data});
      return browse(result.packages,a==="browse"?"Imported":k||source);
    }
    if(a==="import"){
      const text=value("package"),data=JSON.parse(text);
      return browse(await rpc("validate",{text:data.settings&&data.packages?JSON.stringify({format:"pascal.registry/1",packages:data.packages}):text}),"Imported");
    }
    if(a==="inspect"||a==="new"){
      if(a==="new")activeTemplate=value("starter");
      const d=a==="new"?{...info.templates[activeTemplate],id:"local-"+info.templates[activeTemplate].id,publisher:"Local developer",author:"Local developer"}:m;
      draft=json(d);config="{}";scratch="";tab=8;return draw();
    }
    if(a==="source")return q("[name=manifest]").focus();
    if(a==="bindings")scratch=info.bindings;
    else if(a==="sdk")scratch="Install: python -m pip install ./pascal_sdk\nCreate: python -m pascal_sdk new \"Custom tool\" my-plugin\nValidate: python -m pascal_sdk check my-plugin/plugin.json\nSee PLUGIN-SDK.md for signing, packaging and API details.\nPrograms support trim, lower, upper, slug, sort, unique, prefix, suffix, replace, sha256, count, lines, json, title and reverse.";
    else {
      const items=await rpc("validate",{text:draft}),pkg=items[0].manifest;
      if(a==="stage")return browse(items,"Imported");
      if(a==="build")return exportFile(pkg.id+".pascal.json",pkg);
      if(a==="publish")return exportFile("index.json",{format:"pascal.registry/1",packages:items.map(i=>i.manifest)});
      if(a==="test"||a==="debug")scratch=await rpc(a,{text:draft,tool:value("testtool")||pkg.tools[0]?.id,input:testInput,config:JSON.parse(config)});
      else scratch={validated:true,digest:items[0].digest,trust:items[0].trust,compatible:items[0].compatible,permissions:pkg.permissions};
    }
    q("[data-console]").innerHTML=pre(scratch);
  }
  p.addEventListener("click",async e=>{
    const b=e.target.closest("[data-px]");if(!b || busy)return;
    busy=true;
    try{await command(b.dataset.px,b.dataset.idx);}
    catch(err){message(err.message||String(err));}
    finally{busy=false;}
  });
  load().catch(e=>setPage(p,errorBox(e)));
}

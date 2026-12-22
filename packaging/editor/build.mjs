import {build} from "esbuild";
import fs from "node:fs";
import path from "node:path";
const dest=path.resolve(process.argv[2]);
const out=await build({entryPoints:["editor.js"],bundle:true,minify:true,metafile:true,format:"iife",target:"es2021",outfile:path.join(dest,"editor.js")});
const notices=new Map();
for(const input of Object.keys(out.metafile.inputs)){
 if(!input.includes("node_modules"))continue;
 let p=path.dirname(path.resolve(input));
 while(p!==path.dirname(p)){
  const lic=fs.readdirSync(p).find(s=>/^licen[sc]e(?:\.md|\.txt)?$/i.test(s));
  if(lic&&fs.existsSync(path.join(p,"package.json"))){
   const {name,version}=JSON.parse(fs.readFileSync(path.join(p,"package.json")));
   notices.set(name+" "+version,fs.readFileSync(path.join(p,lic),"utf8"));
   break;
  }
  p=path.dirname(p);
 }
 if(p===path.dirname(p))throw Error("Missing license "+input);
}
fs.writeFileSync(path.join(dest,"EDITOR-LICENSES"),[...notices].sort().map(([k,v])=>k+"\n"+v).join("\n\n"));
console.log("Bundled packages with notices",notices.size);

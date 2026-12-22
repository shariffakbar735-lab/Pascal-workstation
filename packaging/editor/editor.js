// CodeMirror 6, locally bundled with no external scripts, language servers or telemetry.
import {basicSetup} from "codemirror";
import {EditorState,Compartment} from "@codemirror/state";
import {EditorView,keymap} from "@codemirror/view";
import {indentWithTab} from "@codemirror/commands";
import {openSearchPanel,gotoLine} from "@codemirror/search";
import {StreamLanguage,indentUnit,foldAll,unfoldAll,syntaxTree,HighlightStyle,syntaxHighlighting} from "@codemirror/language";
import {tags} from "@lezer/highlight";
import {completeAnyWord,startCompletion} from "@codemirror/autocomplete";
import {setDiagnostics,linter,lintGutter} from "@codemirror/lint";
import {python} from "@codemirror/lang-python";
import {javascript} from "@codemirror/lang-javascript";
import {cpp} from "@codemirror/lang-cpp";
import {rust} from "@codemirror/lang-rust";
import {java} from "@codemirror/lang-java";
import {go} from "@codemirror/lang-go";
import {html} from "@codemirror/lang-html";
import {css} from "@codemirror/lang-css";
import {sql} from "@codemirror/lang-sql";
import {json,jsonParseLinter} from "@codemirror/lang-json";
import {yaml} from "@codemirror/lang-yaml";
import {markdown} from "@codemirror/lang-markdown";
import {csharp,c} from "@codemirror/legacy-modes/mode/clike";
import {powerShell} from "@codemirror/legacy-modes/mode/powershell";
import {shell} from "@codemirror/legacy-modes/mode/shell";

const stream=p=>()=>StreamLanguage.define(p);
const modes={Python:python,JavaScript:()=>javascript({jsx:true}),TypeScript:()=>javascript({typescript:true}),TSX:()=>javascript({typescript:true,jsx:true}),C:stream(c),"C++":cpp,Rust:rust,Java:java,"C#":stream(csharp),Go:go,HTML:html,CSS:css,SQL:sql,JSON:json,YAML:yaml,Markdown:markdown,PowerShell:stream(powerShell),Bash:stream(shell)};
const theme=HighlightStyle.define([
  {tag:[tags.keyword,tags.modifier,tags.heading],color:"var(--navy)",fontWeight:"bold"},
  {tag:[tags.string,tags.regexp,tags.link],color:"var(--accent)",fontStyle:"italic"},
  {tag:[tags.comment,tags.meta],color:"var(--muted)",fontStyle:"italic"},
  {tag:[tags.number,tags.bool,tags.typeName,tags.tagName,tags.propertyName],color:"var(--accent)",fontWeight:"bold"},
  {tag:tags.invalid,textDecoration:"underline wavy"}
]);
function parserHints(view){
  const hints=[];
  syntaxTree(view.state).iterate({enter(n){
    if(n.type.isError && hints.length<40) hints.push({from:n.from,to:n.to,severity:"warning",message:"Check syntax near this position (editor parser)."});
  }});
  return hints;
}
function options(o){
  const tab=Number(o.tab)||4;
  return [EditorState.tabSize.of(tab),indentUnit.of(" ".repeat(tab)),EditorView.theme({"&":{fontSize:(Number(o.size)||14)+"px"}}),o.wrap==="On"?EditorView.lineWrapping:[]];
}
function create(parent,doc,language,opts={},update=()=>{},save=()=>{},readonly=false){
  const config=new Compartment();
  const view=new EditorView({parent,state:EditorState.create({doc,extensions:[
    keymap.of([{key:"Mod-s",run(){save();return true;}},indentWithTab]),basicSetup,syntaxHighlighting(theme),
    modes[language]?.()||[],EditorState.languageData.of(()=>[{autocomplete:completeAnyWord}]),
    lintGutter(),linter(language==="JSON"?jsonParseLinter():parserHints,{delay:550}),
    EditorState.readOnly.of(readonly),EditorView.editable.of(!readonly),
    EditorView.contentAttributes.of({"aria-label":language+" source",spellcheck:"false"}),
    config.of(options(opts)),EditorView.updateListener.of(u=>{if(u.docChanged||u.selectionSet)update(u.docChanged);})
  ]})});
  const line=n=>view.state.doc.line(Math.max(1,Math.min(view.state.doc.lines,Number(n)||1)));
  return {view,language,text:()=>view.state.doc.toString(),selection:()=>{
    const s=view.state.selection.main;
    return {start:view.state.doc.lineAt(s.from).number,end:view.state.doc.lineAt(s.to).number,from:s.from,to:s.to,text:view.state.sliceDoc(s.from,s.to)};
  },focus:()=>view.focus(),destroy:()=>view.destroy(),options:o=>view.dispatch({effects:config.reconfigure(options(o))}),
    find:()=>openSearchPanel(view),goto:()=>gotoLine(view),fold:()=>foldAll(view),unfold:()=>unfoldAll(view),complete:()=>startCompletion(view),
    jump(n){view.dispatch({selection:{anchor:line(n).from},scrollIntoView:true});view.focus();},
    diagnostics(rows){view.dispatch(setDiagnostics(view.state,rows.map(r=>({from:line(r.line).from,to:line(r.line).to,severity:r.severity==="Error"?"error":"warning",message:r.message}))));},
    replace(text){if(!readonly)view.dispatch({changes:{from:0,to:view.state.doc.length,insert:text}});}
  };
}
window.PascalEditor={create,languages:Object.keys(modes)};

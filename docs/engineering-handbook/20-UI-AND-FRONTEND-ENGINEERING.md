# 20 UI and Frontend Engineering

[Handbook](README.md) · [Previous](19-DATABASE-AND-PERSISTENCE.md) · [Next](21-COMMAND-AND-SCRIPT-REFERENCE.md)

[SOURCE VERIFIED] The desktop loads one HTML shell. Deferred scripts share names and DOM helpers in load order. CSS order affects overrides. The document supplies menu, tabs, navigation, content, terminal, status and dialog targets. app.js owns state, current page, cached pages and the backend client. interface.js supplies presentation, palette and responsive layout. Workspaces add renderers and action handlers. The website is a separate static application. [pascal/ui/index.html](../../pascal/ui/index.html) [pascal/ui/app.js L381](../../pascal/ui/app.js#L381) [pascal/ui/interface.js L120](../../pascal/ui/interface.js#L120) [pascal/ui/workspaces.js](../../pascal/ui/workspaces.js).

### Classic and Modern

Classic uses navy #233c6a, desk #d4d2cc, face #e5e3dc and paper #fafaf7. Tahoma leads the font stack. Highlight and edge borders create raised controls and inset fields. Inspect the base selectors before changing the title bar. Modern uses a root class with alternate glyphs, spacing and control styling. Dark, accent, font, density, reduced motion and terminal placement are separate state. Simple exposes guidance while Advanced hides simple-guide. Experience level never grants authority. [pascal/ui/workstation.css L1](../../pascal/ui/workstation.css#L1) [pascal/ui/interface.css L6](../../pascal/ui/interface.css#L6) [pascal/ui/interface.js L120](../../pascal/ui/interface.js#L120) [pascal/presentation.py L55](../../pascal/presentation.py#L55).

### Interaction model

openPage and drawTabs reuse pages. Tool forms follow the schema. Event delegation reads data-act. A dialog closes through a Promise and errors go to the current view or status area. Use textContent or escaped interpolation for untrusted output. Pins and unavailable tools need scope-aware lookup. The palette builds options from commandItems and supports keyboard selection. Ctrl+comma opens preferences, Ctrl+K or Ctrl+Shift+P opens the palette, Ctrl+backtick toggles terminal and F5 refreshes. Dialog focus and disabled shortcuts change behavior. The resize listener reapplies layout. Check focus visibility, tab roles, labels, clipping, contrast and reduced motion separately. [pascal/ui/app.js L355](../../pascal/ui/app.js#L355) [pascal/ui/app.js L817](../../pascal/ui/app.js#L817) [pascal/ui/app.js L873](../../pascal/ui/app.js#L873) [pascal/ui/interface.js L255](../../pascal/ui/interface.js#L255) [pascal/presentation.py L82](../../pascal/presentation.py#L82).

### Background state

api delays the waiting indicator 450 ms and counts concurrent requests. collectRun polls while a job is incomplete. The Command Center refreshes visible metrics every five seconds, skipping overlapping polls. A response for a previous project is a stale-view risk. Navigation settings, selected scope, transient DOM and the SQLite profile have different lifetimes. [pascal/ui/app.js L129](../../pascal/ui/app.js#L129) [pascal/ui/app.js L912](../../pascal/ui/app.js#L912) [pascal/desktop.py L91](../../pascal/desktop.py#L91).

### Maintenance exercise

[INFERRED] Use appendix G to wire a button to an existing read-only handler. Test with both interface classes, both experience levels, a narrow view and keyboard only. Check that rerendering does not duplicate listeners and that operation errors leave the button usable.

**Tests to read**  [tests/test_presentation.py](../../tests/test_presentation.py), [tests/contrast_smoke.py](../../tests/contrast_smoke.py), [tests/interface_smoke.py](../../tests/interface_smoke.py). See [22 Testing And Verification](22-TESTING-AND-VERIFICATION.md) for execution status.


## Walkthrough 2 · Switch Classic to Modern

[SOURCE VERIFIED] Representative path. [Diagram source](diagrams/interface-switch.mmd)

```mermaid
sequenceDiagram
    autonumber
    User->>Preferences: Choose Modern Workstation
    Preferences->>Desktop: Send prefs
    Desktop->>Profile: Validate and save
    Profile->>Page: Apply returned preferences
    Page->>Layout: Toggle modern class
```

1. **Choose Modern Workstation**. The preference editor offers both appearances independently of experience. [pascal/ui/interface.js L185](../../pascal/ui/interface.js#L185)
2. **Send prefs**. Pass selected values to the authenticated session. The bridge filters permitted keys and rejects global permission changes from projects. [pascal/desktop.py L286](../../pascal/desktop.py#L286)
3. **Validate and save**. Use the allowed presentation choices. Update persisted preferences. Invalid values must not create another tool registry. [pascal/presentation.py L64](../../pascal/presentation.py#L64)
4. **Apply returned preferences**. Refresh state when access settings changed. Reapply presentation to the same shell. No model or external request is required. [pascal/ui/app.js L344](../../pascal/ui/app.js#L344)
5. **Toggle modern class**. Recalculate layout and glyph selection. Navigation, cached views and execution client remain shared. [pascal/ui/interface.js L120](../../pascal/ui/interface.js#L120)


## Walkthrough 2a · The shared request boundary

[SOURCE VERIFIED] Representative path. [Diagram source](diagrams/frontend-backend-communication.mmd)

```mermaid
sequenceDiagram
    autonumber
    View->>Client: Call api with operation and data
    Client->>Server: POST /api
    Server->>Desktop: Validate host, origin and token
    Desktop->>View: Handle structured result
```

1. **Call api with operation and data**. Bind progress and waiting state. [pascal/ui/app.js L129](../../pascal/ui/app.js#L129)
2. **POST /api**. Transmit op, data and epoch with the session header. Avoid recording session-bearing URLs. [pascal/ui/app.js L103](../../pascal/ui/app.js#L103)
3. **Validate host, origin and token**. Enforce the 2000000-byte request bound. Check project selection and route under the caller context. [pascal/desktop.py L604](../../pascal/desktop.py#L604)
4. **Handle structured result**. Distinguish transport errors, ok false, approval requests and normal results. The selected branch determines storage and authorization. [pascal/desktop.py L625](../../pascal/desktop.py#L625)


[pascal/ui/index.html L8-L33](../../pascal/ui/index.html#L8-L33)

```html
    <link rel="stylesheet" href="vendor/xterm.css" />
    <link rel="stylesheet" href="workstation.css" />
    <link rel="stylesheet" href="development.css" />
    <script defer src="vendor/editor.js"></script>
    <script defer src="vendor/xterm.js"></script>
    <script defer src="icons.js"></script>
    <script defer src="interface.js"></script>
    <script defer src="app.js"></script>
    <script defer src="workspaces.js"></script>
    <script defer src="projects.js"></script>
    <script defer src="agents.js"></script>
    <script defer src="knowledge.js"></script>
    <script defer src="machines.js"></script>
    <script defer src="laboratory.js"></script>
    <script defer src="security.js"></script>
    <script defer src="development.js"></script>
    <script defer src="infrastructure.js"></script>
    <link rel="stylesheet" href="infrastructure.css" />
    <link rel="stylesheet" href="studio.css" />
    <link rel="stylesheet" href="extensions.css" />
    <script defer src="extensions.js"></script>
    <script defer src="guide.js"></script>
    <script defer src="providers.js"></script>
    <script defer src="studio.js"></script>
    <script defer src="intelligence.js"></script>
    <script defer src="overview.js"></script>
```

[pascal/ui/interface.js L120-L144](../../pascal/ui/interface.js#L120-L144)

```javascript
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
```

[J Ui Bindings](appendices/J-UI-BINDINGS.md) maps workspace scripts and callbacks. [G Change And Extension Examples](appendices/G-CHANGE-AND-EXTENSION-EXAMPLES.md) contains a worked UI change.


## Preference implementation

[SOURCE VERIFIED] The base application sets theme and preferences before the interface layer applies root layout flags. Read these together with the token excerpts below. Changes to the shared styles can affect cached views and both modes. [pascal/ui/app.js L344](../../pascal/ui/app.js#L344) [pascal/ui/interface.js L120](../../pascal/ui/interface.js#L120).

[pascal/ui/app.js L319-L343](../../pascal/ui/app.js#L319-L343)

```javascript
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
```

[pascal/ui/workstation.css L1-L19](../../pascal/ui/workstation.css#L1-L19)

```css
:root {
  --desk: #d4d2cc;
  --face: #e5e3dc;
  --paper: #fafaf7;
  --ink: #20242a;
  --muted: #585e66;
  --edge: #8d918f;
  --line: #c5c6c2;
  --hi: white;
  --navy: #233c6a;
  --accent: #344f82;
  --wash: #e4eaf2;
  --sidebar: 226px;
  --terminal: 225px;
  --font: Tahoma, "Segoe UI", Arial, sans-serif;
  font: 13px var(--font);
  color: var(--ink);
  background: var(--desk);
}
```

---

[Handbook](README.md) · [Previous](19-DATABASE-AND-PERSISTENCE.md) · [Next](21-COMMAND-AND-SCRIPT-REFERENCE.md)

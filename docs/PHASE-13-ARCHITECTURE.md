# Phase 13 source and desktop audit

The current source matches the archived Phase 12 workstation, including the 60 compiled module comparisons in each executable, both debugger adapters, all 28 UI assets and the 12 starter packages. No separate Phase 12.1 release is present. The audit covered the desktop entry points, backend package, SDK, assets, tests and packaging tree. The existing Chrome desktop was opened against an isolated store at 1300 by 840.

## Findings and decisions before implementation

* index.html and app.js stack a brand strip, menu, toolbar, tab, breadcrumb and banner. Command Center appears four times, six quick-launch targets are fixed and the 12 tree groups push later destinations offscreen. The palette stops at 30 results. It lacks project discovery and has incomplete keyboard navigation. The settings form exposes old level and terminal startup controls but no separate interface choice.
* Desktop.serve and its authenticated RPC session, project epoch, page cache, jobs, terminal and CLI already share one platform. Keep the existing document and all workspace instances mounted when applying appearance. Project changes must still use the deliberate isolated switch and reload. Keep the wizard, established classic controls and keyboard paths. A settings dialog changes presentation without leaving a live workspace.
* Keep the old workspace IDs as the service routing vocabulary, including extension panel targets. Project them into seven groups, contextual shortcuts, search and settings. Reuse manager, editor, security, infrastructure, Studio and tool form handlers. The palette navigates to a form or workspace. Any action still needs the existing policy and review at execution. Respect scope, optional dependencies and known disabled operations before launch.
* Keep the original registry, engine, lifecycle, permission reviewer, agent coordinator, provider vault, plugin catalog, project and knowledge scopes, machine service and Studio/Durable path. Summarize activity from scoped services. Never probe external accounts or submit operations to fill a dashboard. Include explicit missing and unknown states.
* Use the existing SQLite profile merge for validated display settings. Treat the original level and theme as legacy defaults. Persist favorites under the current project and operator in existing documents. No schema change, credential migration or second settings database. Derive recent tools from the existing history and never store arguments for personalization.
* Use shared markup and design tokens with appearance-specific layout and graphics. Keep experience independent of appearance and authorization. Preserve interactive state on changes. Respect reduced motion and use delayed busy feedback. Verify actual command dispatch, persistence, project changes and review behavior in isolated profiles in addition to layout checks.

## Shipped design

The Windows WebView2 host and the browser still load the same index.html from Desktop. The CLI has no visual preference dependency. The desktop adapter calls the existing engine, reviewer, lifecycle and workspace APIs. No desktop-specific approval token, model connection, worker session or alternate tool dispatch path was added.

| Component | Responsibility |
| --- | --- |
| pascal/presentation.py | Resolve missing defaults, validate new enumerated choices, filter project pins, derive availability and assemble scoped activity. Read the offline SDK manual from the source documentation or installed portable folder. |
| pascal/desktop.py | Reuse authenticated dispatch, project epoch and operator checks. Extend state and handle prefs, pin_tool, overview and sdk_manual. |
| pascal/ui/interface.js | Project existing NAV pages and extension panels into seven groups. Keep sidebar, contextual navigation, settings and keyboard palette on a shared route table. |
| pascal/ui/interface.css and icons.js | Shared controls, classic artwork, modern line symbols, appearance tokens, density, focus, adaptive navigation and docking, reduced motion and language-aware editor styling. |
| pascal/ui/overview.js | Measured CPU, memory and disk, recent activity, jobs, review count, agent objectives, Studio receipt, triggers, enrolled workers, recent projects and launchers. |
| pascal/ui/app.js and workspace scripts | Retain existing page instances, session state, editor, commands, reviews, project switching and service calls. Handle the new deep links in the existing managers. |

### Preference and scope boundaries

Display preferences are merged into the existing global settings document. A legacy level of Advanced supplies the experience default until the user saves an explicit selection. No preference is written just to supply a default. The desktop submits changed fields only, so an appearance edit cannot replay an old network setting. Global-only policy fields remain protected in a project. The earlier theme values remain valid. A project-specific editor preference takes precedence over the workstation default.

The pins document uses kind `workstation.pins`, the local operator as its name and the current project ID, including the Global empty ID. A transaction checks the scope and updates an ordered list of at most 24 catalog IDs. An empty list stays empty. Pins and recent entries store no additional arguments, paths, model requests or credentials. A pin cannot approve or dispatch a tool. The Recent row excludes pinned IDs. Project history continues to use existing project metadata.

The activity projection reads the same bounded lifecycle and review windows as the monitors. It shows at most four active run rows and four recent activity rows. It summarizes the latest Studio submission and trigger count without probing Durable or third-party providers. Machine state comes from the enrolled worker service. No live connectivity test is implied by saved configuration. Resource warnings use explicit High at 85% and Critical at 95%. No synthetic progress is generated.

### Interaction and extension compatibility

A normal settings change restyles the current document and redraws navigation and launchers. It does not call the project switch, discard workspace caches or restart a terminal. Opening another project deliberately retains the prior isolation behavior. Narrow windows can overlay the sidebar. At widths below 1000 CSS pixels the right terminal moves below the workspace.

Typing in the palette filters an in-memory list immediately. Known unavailable tools display a reason. An exact query for a disabled tool cannot trigger a different selection on Enter. Workspace entries may still open management and setup screens. Argument-dependent policy checks stay at dispatch. Plugin-provided tool and panel identifiers retain their original route targets. Editor syntax tokens come from the existing language parsers. They use theme-specific foregrounds independent of the user's accent selection.

### Upgrade and rollback

SQLite remains at user_version 12 and extension schema 1. No new tables, columns, background migration or credential copies are required. The pre-existing transaction handles older databases. Retain the previous program directory, the controller and each worker store, project files and the independent Durable database. Use the verified backup and recovery steps in [the operator guide](AUTOMATION-STUDIO.md).

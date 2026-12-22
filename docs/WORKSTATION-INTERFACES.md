# PASCAL workstation guide

## Before the first launch

Close earlier desktop, CLI and worker processes once outstanding work has settled. Follow the complete backup and rollback procedure in [the operator guide](AUTOMATION-STUDIO.md). Extract the entire portable ZIP into an empty folder. On Windows x64 with Edge WebView2 installed, open **PASCAL Workstation.exe** alongside **pascal.exe** and **_internal**. The two programs share the current user's store. A new copy of the program does not create a separate data profile.

## Choose your interface

Open **Settings** on the toolbar or use **Ctrl+,** with shortcuts enabled. Select **Appearance → Interface Appearance**, choose **Classic Workstation** or **Modern Workstation**, then **Apply settings**. Check for **Preferences saved** and press Escape. Apply changes in each section before changing sections.

Classic keeps PASCAL's blue title strip and raised controls. Modern has a dark navigation rail and flatter controls. Both offer light and dark themes, Standard and Compact density, 13–16 pixel interface text, four accents and a reduced motion option. System motion follows your operating system. The initial appearance is Classic. Switching appearance updates the open desktop in place. The current project, open tabs, unsaved text, active jobs and CLI session stay in the same desktop. Already open secondary windows may need a refresh to see preferences saved elsewhere.

Under **Experience**, choose **Simple** for guidance and short lists or **Advanced** for expanded tools and technical details. New users start in Simple. An existing Advanced profile keeps its preference. In Simple, use **All … tools** in any shorter group, the tool registry, or the palette to reach specialist controls. Switching never grants access. Project grants, approvals and credentials keep their existing scope.

## Find your way around

| Group | Common destinations |
| --- | --- |
| Home | Overview, current activity, recent projects, pinned tools, execution history and Getting started |
| AI | Chat, agents, models and providers, knowledge and memory |
| Development | Projects, explorer, editor, Git, testing, debugging, APIs and databases |
| Cybersecurity | Security Laboratory, assessments, file analysis, evidence and reports |
| Automation | Studio, workflow management, Durable, schedules, triggers and monitoring |
| Systems | Machines, remote workers, Network Laboratory, infrastructure, cloud and diagnostics |
| Extensions | Manager, Marketplace, Workbench, plugin tools and offline SDK documentation |

Expand a group to see its pages. Contextual links change with the active workspace. Toggle the sidebar on narrow screens. Use **Ctrl+K** to find a tool, command, workspace or registered project. Use the arrow keys to choose a result, Enter to open it and Escape to dismiss. Change the shortcut to **Ctrl+Shift+P** in Experience or use the toolbar search control. When a workspace tab has focus, use Left, Right, Home or End to move between tabs. **Ctrl+backtick** toggles the PASCAL terminal.

Known restrictions appear in search. Opening a form does not run the operation. Review the actual target and arguments before authorizing a sensitive action. Tool availability can change after discovery. Refresh the desktop after external changes once drafts are saved. AI and external services remain optional.

Use **Settings → Pinned tools** to filter and toggle up to 24 tools for this operator in the current project or Global. Pins save immediately. Recently used tools come from execution history. The overview uses local measurements and the last recorded machine and job states. A recorded worker status is no guarantee of current connectivity.

## Arrange the workspace

* Under **Experience**, choose Contextual, Expanded or Collapsed sidebar groups, GUI-first, Hybrid or CLI-first startup, a default workspace and the landing page for an opened project.
* Under **Workspace**, choose Balanced, Activity first or Single column for the Command Center. Dock the CLI below or on the right. Narrow windows use the bottom dock. Drag the sidebar and terminal dividers to save sizes. Set terminal text size and the default editor size, indentation and wrap for newly opened files. Project overrides take precedence.
* Changing projects is a separate action. Save edits and close any native shell first. The existing project switch reloads the desktop for isolation. Work already submitted stays in its original scope.
* **Settings → Storage** shows the data location. Display choices are merged into the existing profile. This release keeps SQLite schema 12 and extension schema 1. Opening a pre-extension database can still run the existing upgrade. Always keep a closed, verified backup.

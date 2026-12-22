# 00 Project Overview

[Handbook](README.md) · [Previous](README.md) · [Next](01-PROJECT-HISTORY.md)

[SOURCE VERIFIED] PASCAL is a local-first Python workstation with a native desktop webview, a CLI and a common tool catalogue. A user can inspect local data, work inside a project, review proposed actions and keep execution evidence. Service integrations, worker enrollment and installation are separate trust decisions. Start with [pyproject.toml](../../pyproject.toml), [pascal/desktop.py L41](../../pascal/desktop.py#L41), [pascal/cli.py L251](../../pascal/cli.py#L251) and [pascal/engine.py L147](../../pascal/engine.py#L147).

### Find the editable system

The root containing workstation.py, command.py and pyproject.toml is the source root. pascal/ui contains the browser frontend. The Python modules directly under pascal implement the backend. packaging contains build inputs, pascal_sdk the plugin authoring package, tests the verification programs, examples a sample project and docs the engineering record. website contains the generator. dist contains outputs. Editing a frozen _internal copy or a generated HTML file will not update the build inputs.

### Define success narrowly

A working hash command proves imports, admission and one handler. A browser check adds HTTP and DOM coverage. A packaged native test adds asset discovery, WebView2 and runtime dependencies. An installer trial adds shortcuts, upgrade and removal. None of these establishes a current external provider account or cross-host reliability. Use the verification ledger before making a release claim.

---

[Handbook](README.md) · [Previous](README.md) · [Next](01-PROJECT-HISTORY.md)

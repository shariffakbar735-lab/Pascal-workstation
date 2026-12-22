# 02 Tech Stack

[Handbook](README.md) · [Previous](01-PROJECT-HISTORY.md) · [Next](03-SYSTEM-ARCHITECTURE.md)

[SOURCE VERIFIED] Python 3.11 or later and setuptools define the package. Runtime dependencies come from requirements.txt. pywebview hosts the HTML, CSS and JavaScript in pascal/ui. The private editor bundle has a separate Node dependency graph. SQLite, urllib, HTTP, JSON, threading, futures and subprocess are standard-library components. External programs are discovered at runtime. Their absence can break an individual integration even on a healthy desktop. [pyproject.toml](../../pyproject.toml) [requirements.txt](../../requirements.txt) [packaging/editor/package.json](../../packaging/editor/package.json) [pascal/dev_process.py L129](../../pascal/dev_process.py#L129).

### Local versus optional

Windows requires a suitable WebView2 runtime for the native view. The CLI and browser branch are diagnostic alternatives. Git, Python project interpreters, Node, Docker, kubectl, database servers, AI endpoints, workers and Durable are separate capability dependencies. Test tools such as Playwright and PyInstaller do not have to ship to the end user. [website/release.json](../../website/release.json) [PASCAL.spec](../../PASCAL.spec) [README.md L276](../../README.md#L276).


[E Dependency Inventory](appendices/E-DEPENDENCY-INVENTORY.md) · [D Environment Configuration](appendices/D-ENVIRONMENT-CONFIGURATION.md)

---

[Handbook](README.md) · [Previous](01-PROJECT-HISTORY.md) · [Next](03-SYSTEM-ARCHITECTURE.md)

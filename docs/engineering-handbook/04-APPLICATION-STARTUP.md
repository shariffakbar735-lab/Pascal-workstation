# 04 Application Startup

[Handbook](README.md) · [Previous](03-SYSTEM-ARCHITECTURE.md) · [Next](05-CORE-EXECUTION-ENGINE.md)

[SOURCE VERIFIED] Start with the executable name. Both frozen applications contain the same entry script. A console executable whose stem is pascal selects main. Renaming it can change what starts. The source equivalents are [command.py](../../command.py), [workstation.py](../../workstation.py) and the installed scripts in [pyproject.toml L13](../../pyproject.toml#L13). No separately installed web service is required. Importing [pascal/cli.py L9](../../pascal/cli.py#L9) also evaluates registration decorators. A dependency import failure here can precede all desktop error reporting.

### Three lifetimes

The process owns a Desktop, a random session secret, a different session ID, a reviewer, locks, job tracking, a coordinator and a stop signal. The view has disposable DOM and session state. The profile outlives both. [pascal/desktop.py L41](../../pascal/desktop.py#L41) [pascal/desktop.py L67](../../pascal/desktop.py#L67) [pascal/store.py L13](../../pascal/store.py#L13). Native file dialogs require a window. A PTY is a separate local process with the account's authority. Treat shell input as powerful even after authorization to open the session. [pascal/desktop.py L432](../../pascal/desktop.py#L432) [pascal/native.py](../../pascal/native.py).

### Closing

The launch wrapper attempts a session.startup activity error on exception and rethrows. Native exit or Ctrl+C enters finally, closes the desktop, shuts down the HTTP server and releases its socket. Browser mode waits on the stop event. Closing a browser tab alone is an unreliable shutdown mechanism. Read [pascal/desktop.py L551](../../pascal/desktop.py#L551) and [pascal/desktop.py L669](../../pascal/desktop.py#L669) before adding any background worker. Register a stop signal and settle owned work before closing its resources.

### Maintenance exercise

[INFERRED] Trace a blank view backwards. Break at boot, do_POST, serve and Desktop.__init__ in that order. A server answering GET with a failing state request points downstream of asset discovery. Never put the launch fragment into a bug report.

**Tests to read**  [tests/desktop_smoke.py](../../tests/desktop_smoke.py), [tests/windows_package_smoke.py](../../tests/windows_package_smoke.py). See [22 Testing And Verification](22-TESTING-AND-VERIFICATION.md) for execution status.


## Walkthrough 1 · Double-click to the first usable page

[SOURCE VERIFIED] Representative path. [Diagram source](diagrams/application-startup.mmd)

```mermaid
sequenceDiagram
    autonumber
    Windows->>Launcher: Start the GUI bootloader
    Launcher->>Desktop: Construct the application
    Desktop->>Server: Bind a private endpoint
    Desktop->>WebView: Create a private window
    WebView->>Server: Read assets and request state
    Server->>WebView: Render navigation and start screen
```

1. **Start the GUI bootloader**. Analysis bundles adapters and UI under their package paths. The windowed entry takes the launch branch. [PASCAL.spec L13](../../PASCAL.spec#L13)
2. **Construct the application**. Initialize the selected SQLite profile before accepting a request. A future schema aborts initialization. [pascal/desktop.py L42](../../pascal/desktop.py#L42)
3. **Bind a private endpoint**. The threaded handler binds IPv4 loopback with port zero. Start scheduler work and return a session URL. No cloud sign-in is required. [pascal/desktop.py L563](../../pascal/desktop.py#L563)
4. **Create a private window**. Use 1350 by 880, minimum 780 by 560. The alternative browser branch opens the URL and waits. [pascal/desktop.py L680](../../pascal/desktop.py#L680)
5. **Read assets and request state**. Resolve UI files under the served root. Send the session header, never a caller supplied grant. A rejected transport returns 403. [pascal/desktop.py L588](../../pascal/desktop.py#L588)
6. **Render navigation and start screen**. Boot loads state, syncs extension navigation, applies preferences and chooses the configured page or Command Center. First use opens the wizard. Failures populate the content error box. [pascal/ui/app.js L894](../../pascal/ui/app.js#L894)

---

[Handbook](README.md) · [Previous](03-SYSTEM-ARCHITECTURE.md) · [Next](05-CORE-EXECUTION-ENGINE.md)

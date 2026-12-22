# PASCAL workstation

## Product and audience

PASCAL brings everyday development, defensive inspection and system administration into one offline-capable desktop application. Students can discover tools through labeled forms. Developers and operators can repeat the same operation from a shell, compose a workflow, or review a model's proposed tool calls. Success means getting a reproducible result from the user's machine.

## Requirements and acceptance

| Area | Required behavior | Acceptance |
|---|---|---|
| Foundation | Store preferences, collections, recipes, schedules and activity locally in SQLite. Dispatch typed tool inputs through a single registry. | Two independent processes can read saved settings. Failures include actionable errors. History excludes raw inputs and output. |
| Development | Format and validate JSON, test regex, keep snippets, inspect and modify Git repositories, test HTTP requests and query SQLite files. | A temporary repository can be inspected and committed. A local HTTP fixture and SQLite database return real responses and rows. |
| Defensive security | Encode and decode text, hash text and files, inspect JWTs, URLs, cookies, response headers and TLS certificates. | Known vectors round-trip. Decoding a token never represents verification. Reports carry evidence. |
| Networking | Inspect DNS records, calculate IPv4/IPv6 subnets, show interfaces, routes and local listeners. | Subnet boundaries match known vectors. Remote actions are labeled. Local diagnostics work offline. |
| Containers | Discover Docker and kubectl, inspect resources and logs, request consent for state changes. | Missing binaries have actionable messages. Installed clients return actual command output or a connection error. |
| Automation | Save and execute registered tools as sequences with explicit inputs, prior results, conditions and failure policy. Schedule repeatable local work. | An encoding/hash pipeline produces the same digest as individual runs. A failed step can halt the sequence. |
| System | Show measured utilization, processes, runtime paths, safe file inspection and system information. | Unavailable metrics have an unavailable state. Monitoring refreshes from the OS. |
| AI | Use optional user-configured cloud or local providers. Present a bounded proposed sequence for review and dispatch approved local analysis tools. | A rejected plan runs nothing. Returned results come from the registry. Keys are kept in the OS credential store. |
| Extensions | Import, inspect, update, enable and remove declarative tool manifests. | A manifest cannot execute host code or request permissions outside its supported contract. |
| CLI | Provide help, listing, named commands, explicit input, shell pipes, exit codes and an interactive console. | The CLI starts independently of the desktop and returns the same result as the GUI. |

## Architecture and privacy

GUI / CLI / reviewed AI plan / workflow → registry → validation and permission checks → tool handler → bounded result and execution metadata. A tool declares an ID, version, input fields, output type, platform, permission, network needs and description. Local execution is the default. Remote requests are explicit. Models receive user-entered prompts. Sending tool results to a model requires a separate user action. Raw prompts, keys and payloads stay out of execution logs. User-named documents persist only on save.

Python provides portable SQLite, hashing, TLS and IP networking and can use the installed command-line clients. The desktop hosts a bundled HTML/CSS/JavaScript interface in a native webview. PyInstaller can package the GUI and CLI with their shared engine. This implementation trades the proposed Rust/Tauri compilation pipeline for a Python runtime and system webview dependency. Tool code stays independent of the renderer. Cross-platform release qualification requires native Windows, macOS Intel/ARM and Linux builds and smoke tests on each target.

## Interaction design

~~~mermaid
flowchart LR
  GUI[Desktop workspaces] --> E[Execution engine]
  CLI[Standalone and embedded CLI] --> E
  AI[Reviewed AI tool plan] --> E
  W[Workflows and scheduler] --> E
  X[Declarative extensions] --> W
  E --> R[Registry and permissions]
  R --> T[Local transformations]
  R --> H[OS and dependency adapters]
  R --> N[Network clients]
  E --> D[(SQLite metadata)]
  GUI --> P[Provider adapter]
  P --> K[OS credential store]
  GUI --> S[Interactive native shell]
~~~

The shell contains a title strip, menus, tool shortcuts, expandable workspace tree, document tabs, a resizable content area, optional console and status line. Raised controls, inset document areas, square borders, compact system fonts and navy selection carry through the application. Green is specific to terminal output.

The Command Center combines live system measurements, dependency discovery, launches and recent activity. First launch offers guided configuration there. Development and inspection workspaces pair labeled inputs with a result viewer. HTTP adds a method selector, header/query editors and saved requests. Git, containers and clusters expose operations on an explicit repository, container or context. The workflow workspace exposes ordered steps and the scheduler. System views use tables and structured output. The AI workspace separates provider settings, conversation and reviewed execution. Settings cover display, terminal mode, history, network access and permissions. Failures appear at the point of execution and in diagnostics.

## Delivery and release gates

1. Foundation and registry, storage, permissions, logging and dependency discovery.
2. Local toolkit plus DNS and HTTP with known-vector and local-server tests.
3. Development, defensive inspection, system and container adapters.
4. Workflows, scheduling, AI adapters and declarative extensions.
5. Native packaging and independent platform qualification.

Remaining release decisions include signing identities, distribution channels, a public extension catalog and automatic OS service registration for the standalone scheduler. Servers, model availability, OS credential services, repository configuration and runtime permissions differ by machine. Missing dependencies must be visible and installation must be user initiated.

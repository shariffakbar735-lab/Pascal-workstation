# 11 Development Workbench

[Handbook](README.md) · [Previous](10-KNOWLEDGE-MEMORY-AND-RAG.md) · [Next](12-NETWORK-LABORATORY.md)

[SOURCE VERIFIED] A project supplies root, environment and saved profiles. dev.tree and dev.open classify paths, decode bounded files and return metadata. The CodeMirror source imports language extensions and editor state. The built asset is served locally. Search and navigation over saved files can miss unsaved changes. Changes, diff and save must preserve the original digest check. A syntax mode is not a language server. [pascal/dev_files.py L79](../../pascal/dev_files.py#L79) [pascal/dev_files.py L181](../../pascal/dev_files.py#L181) [pascal/dev_files.py L296](../../pascal/dev_files.py#L296) [packaging/editor/editor.js](../../packaging/editor/editor.js) [packaging/editor/build.mjs](../../packaging/editor/build.mjs).

### Process and service boundaries

Toolchain discovery resolves the environment and executable. Recipes turn selections into an argument vector. Python and Node adapters handle debugging and breakpoints. Debug control requires the matching session. Tests and builds can execute project or package code even with shell=False. The interactive terminal is separate. [pascal/dev_process.py L129](../../pascal/dev_process.py#L129) [pascal/dev_process.py L336](../../pascal/dev_process.py#L336) [pascal/dev_debug.py L43](../../pascal/dev_debug.py#L43) [pascal/desktop.py L158](../../pascal/desktop.py#L158) [pascal/native.py](../../pascal/native.py).

Git operations, GitHub association, API requests, OpenAPI parsing and SQL have separate handlers and validation. Resolve a credential by name in scope. Inspect the bound target before granting writes. Reports can survive exit while an attached debugger cannot. [pascal/dev_services.py L448](../../pascal/dev_services.py#L448) [pascal/dev_services.py L129](../../pascal/dev_services.py#L129) [pascal/dev_services.py L357](../../pascal/dev_services.py#L357) [pascal/dev_services.py L461](../../pascal/dev_services.py#L461) [pascal/dev_state.py L173](../../pascal/dev_state.py#L173).

### Maintenance exercise

[INFERRED] Follow a Python syntax recipe from the workspace to plan without running untrusted code. For a stale save, compare the opened digest with current bytes and design a merge prompt before changing save. Test encoding and line endings as well as conflict rejection.

**Tests to read**  [tests/test_development.py](../../tests/test_development.py), [tests/development_editor_smoke.py](../../tests/development_editor_smoke.py), [tests/development_toolchain_smoke.py](../../tests/development_toolchain_smoke.py). See [22 Testing And Verification](22-TESTING-AND-VERIFICATION.md) for execution status.


## Walkthrough 11 · Run a local development recipe

[SOURCE VERIFIED] Representative path. [Diagram source](diagrams/development-build.mmd)

```mermaid
sequenceDiagram
    autonumber
    User->>Workbench: Choose dev.run
    Workbench->>Policy: Bind the selected project and target
    Policy->>Runner: Build a checked argument list
    Runner->>Process: Start and observe the child
    Process->>Workbench: Return exit data and diagnostics
```

1. **Choose dev.run**. Supply the project file and recipe. The UI uses the shared tool bridge. [pascal/ui/development.js](../../pascal/ui/development.js)
2. **Bind the selected project and target**. Resolve execution inputs and permissions. Reject an unavailable toolchain or an invalid path. Obtain review when required. [pascal/development.py L339](../../pascal/development.py#L339)
3. **Build a checked argument list**. Use the discovered executable, scoped working directory and selected environment. Check again before launch. [pascal/dev_process.py L336](../../pascal/dev_process.py#L336)
4. **Start and observe the child**. Start without shell interpretation and drain output. Cancellation and deadlines can require process termination. [pascal/dev_process.py L499](../../pascal/dev_process.py#L499)
5. **Return exit data and diagnostics**. Capture results for reports and history. CommandFailure can carry usable structured output back to the view. A failing build can leave artifacts. [pascal/dev_process.py L679](../../pascal/dev_process.py#L679)


## Recipe and language maintenance

[SOURCE VERIFIED] The process planner uses this actual recipe map. Treat command tuples as implementation data. A detected executable does not establish the presence of a framework or working project. Compare the environment passed to the child with the selected profile. On a nonzero exit, read diagnostics and test result parsing before proposing a retry. References and Definitions operate on saved text. A stale language bundle needs the separate editor build, not a change to the desktop host. [pascal/dev_process.py L431](../../pascal/dev_process.py#L431) [pascal/dev_process.py L554](../../pascal/dev_process.py#L554) [pascal/dev_process.py L586](../../pascal/dev_process.py#L586) [docs/PHASE-15-16-REPORT.md L17](../../docs/PHASE-15-16-REPORT.md#L17).

[pascal/dev_process.py L46-L104](../../pascal/dev_process.py#L46-L104)

```python
RECIPES = {
    "Python lint": ("ruff", ["check", "{file}"]),
    "Python format check": ("ruff", ["format", "--check", "{file}"]),
    "Web format check": ("prettier", ["--check", "{file}"]),
    "Bash syntax": ("bash", ["-n", "{file}"]),
    "Python coverage": (
        "python",
        ["-m", "pytest", "--cov", "--cov-report=term-missing"],
    ),
    "Python syntax": ("python", ["-m", "py_compile", "{file}"]),
    "Python wheel": (
        "python",
        ["-m", "pip", "wheel", "--no-deps", "--no-build-isolation", "-w", "dist", "."],
    ),
    "Python run": ("python", ["{file}"]),
    "unittest": ("python", ["-m", "unittest", "-v"]),
    "pytest": ("python", ["-m", "pytest", "-v", "--tb=short", "--color=no"]),
    "Node run": ("node", ["{file}"]),
    "Node check": ("node", ["--check", "{file}"]),
    "Node tests": ("node", ["--test", "--test-reporter=tap"]),
    "TypeScript": ("tsc", ["--pretty", "false"]),
    "Vite": ("npm", ["run", "build"]),
    "Cargo build": ("cargo", ["build"]),
    "Cargo test": ("cargo", ["test"]),
    "Cargo clean": ("cargo", ["clean"]),
    "Cargo dependencies": ("cargo", ["tree", "--offline"]),
    "CMake configure": ("cmake", ["-S", ".", "-B", "build"]),
    "CMake build": ("cmake", ["--build", "build"]),
    "CMake clean": ("cmake", ["--build", "build", "--target", "clean"]),
    "CMake rebuild": ("cmake", ["--build", "build", "--clean-first"]),
    "CTest": ("ctest", ["--test-dir", "build", "--output-on-failure"]),
    "Make": ("make", []),
    "Make clean": ("make", ["clean"]),
    "Make test": ("make", ["test"]),
    "Maven": ("mvn", ["package"]),
    "Maven test": ("mvn", ["test"]),
    "Maven rebuild": ("mvn", ["clean", "package"]),
    "Maven dependencies": ("mvn", ["dependency:tree"]),
    "Gradle": ("gradle", ["build"]),
    "Gradle test": ("gradle", ["test"]),
    "Gradle dependencies": ("gradle", ["dependencies"]),
    "Go build": ("go", ["build", "./..."]),
    "Go test": ("go", ["test", "-v", "./..."]),
    ".NET build": ("dotnet", ["build"]),
    ".NET test": ("dotnet", ["test", "--logger", "console;verbosity=normal"]),
    ".NET clean": ("dotnet", ["clean"]),
    "Gradle clean": ("gradle", ["clean"]),
    "Gradle rebuild": ("gradle", ["clean", "build"]),
    "Maven clean": ("mvn", ["clean"]),
    ".NET rebuild": ("dotnet", ["build", "--no-incremental"]),
    "C compile": ("gcc", ["{file}", "-o", "program"]),
    "C++ compile": ("g++", ["{file}", "-o", "program"]),
    "Java compile": ("javac", ["{file}"]),
    **{
        tool + " " + task: (tool, ["run", task])
        for tool in ("npm", "pnpm", "yarn")
        for task in ("build", "test", "clean")
    },
}
```

[packaging/editor/editor.js L1-L23](../../packaging/editor/editor.js#L1-L23)

```javascript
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
```

---

[Handbook](README.md) · [Previous](10-KNOWLEDGE-MEMORY-AND-RAG.md) · [Next](12-NETWORK-LABORATORY.md)

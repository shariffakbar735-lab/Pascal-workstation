# PASCAL Workstation

PASCAL is a local-first desktop for development, AI engineering, automation and system diagnostics. Open a project, run a tool and follow its progress in Execution History. The desktop and command line share the same Python engine, project boundaries and approval rules.

[**Windows installer**](https://github.com/shariffakbar735-lab/Pascal-workstation/releases/download/v1.0.0/PASCAL-Setup-Windows-x64.exe) · [**Portable ZIP**](https://github.com/shariffakbar735-lab/Pascal-workstation/releases/download/v1.0.0/PASCAL-Windows-x64.zip) · [Release notes and checksums](https://github.com/shariffakbar735-lab/Pascal-workstation/releases/tag/v1.0.0) · [Engineering handbook](docs/engineering-handbook/README.md)

![PASCAL product preview showing the Classic desktop and Command Center](docs/images/workstation.png)

## Install on Windows x64

The native desktop requires Microsoft Edge WebView2 Runtime. Windows 11 x64 is the tested platform. Windows 10 remains unqualified. No macOS or Linux desktop release is provided.

1. If upgrading, close PASCAL and back up the entire profile folder. The default is `%LOCALAPPDATA%\PASCAL`. If you set `PASCAL_DATA_DIR`, use that location instead. Windows credentials are stored separately.
2. Choose **one** package. The installer installs for your Windows account and creates a Start menu shortcut. For portable use, extract the entire ZIP to a writable directory and open `PASCAL\PASCAL Workstation.exe`. Keep the supporting files together. Both options use a local profile.
3. The binaries are unsigned. Verify the SHA-256 against the release before running. If it differs, discard the download. GitHub's automatic source archives require the developer setup below.

To download and verify the portable build in PowerShell, start in an empty folder. For the installer, change `$file` to `'PASCAL-Setup-Windows-x64.exe'`.

```powershell
$base = 'https://github.com/shariffakbar735-lab/Pascal-workstation/releases/download/v1.0.0'
$file = 'PASCAL-Windows-x64.zip'
Invoke-WebRequest "$base/$file" -OutFile $file
Invoke-WebRequest "$base/SHA256SUMS.txt" -OutFile SHA256SUMS.txt
$hash = (Get-FileHash $file -Algorithm SHA256).Hash
if ((Get-Content SHA256SUMS.txt) -notcontains "$hash  $file") { throw 'Checksum mismatch' }
if ($file -like '*.zip') {
    Expand-Archive $file -DestinationPath .\Portable
    & '.\Portable\PASCAL\PASCAL Workstation.exe'
} else {
    & ".\$file"
}
```

## Your first session

Open **Home → Getting started**, then press **Ctrl+K** and search for **Hash generator**. Hash the text `PASCAL` and inspect its entry in **Execution History**. This works locally without an AI account. Open **Projects** to register a folder you control. Check the active project and the requested action before approving any change.

Switch Classic and Modern under **Settings → Appearance → Interface Appearance**. These product-page images show the Classic interface. Select an image to inspect it at full size.

| AI Engineering | Network Laboratory | Operations Center |
| --- | --- | --- |
| ![AI Engineering model configuration](docs/images/ai-engineering.png) | ![Network Laboratory local diagnostics](docs/images/network-laboratory.png) | ![Operations Center workstation status](docs/images/operations-center.png) |
| [Compare model responses](docs/OPERATIONS-AND-AI.md) | [Inspect adapters and DNS](docs/NETWORK-LABORATORY.md) | [Review traces and backups](docs/OPERATIONS-AND-AI.md) |

Explore the [Development Workbench](docs/DEVELOPMENT-WORKBENCH.md), [Automation Studio](docs/AUTOMATION-STUDIO.md), [Infrastructure Workspace](docs/INFRASTRUCTURE-WORKSPACE.md) and [defensive review tools](docs/SECURITY-REVIEW.md). Git, language runtimes, external model providers, Durable and remote workers are optional and need their own configuration. External providers can charge for requests. Keep credentials out of project files.

## Run from source

Use Git and 64-bit Python 3.11 on Windows. From PowerShell, create a virtual environment and a dedicated development profile.

```powershell
git clone https://github.com/shariffakbar735-lab/Pascal-workstation.git
Set-Location Pascal-workstation
py -3.11 -m venv .venv
$python = '.\.venv\Scripts\python.exe'
& $python -m pip install -e .
& $python -m pip check
$env:PASCAL_DATA_DIR = Join-Path $env:LOCALAPPDATA 'PASCAL-Dev'
& $python -m pascal tools list
& $python -m pascal run hash.text --text PASCAL
& $python -m pascal gui
```

The digest should be `541c11e447ad7beaf176d3223ca61f4f9d547b78bd0cec8b6edb590f6721d646`. For the browser interface use `& $python -m pascal gui --browser`. The editable install reads [requirements.txt](requirements.txt) through [pyproject.toml](pyproject.toml).

## Test and package

Continue in the same PowerShell session. Use a clean checkout and a disposable Windows account for integration testing. The native smoke test opens a real window and exercises the terminal and Windows credential store.

```powershell
& $python -m pip install pyinstaller playwright
& $python -m unittest discover -s tests -v
& $python -m PyInstaller PASCAL.spec
& $python packaging/portable.py
& $python tests/verify_distribution.py
& $python tests/windows_package_smoke.py
```

Look for `dist\PASCAL` and `dist\PASCAL-Windows-x64.zip`. The optional worker uses [PASCAL-Worker.spec](PASCAL-Worker.spec). The [installer builder](packaging/windows/build.py) uses Inno Setup and requires the exact approved ZIP under `dist\Phase-15-16`. Set `ISCC` to the compiler path. A new local build can differ from the published checksum. Verify it independently before approving a new pin.

## Navigate the code

| Start here | What you will find |
| --- | --- |
| [workstation.py](workstation.py) and [command.py](command.py) | Desktop and CLI launchers |
| [pascal/](pascal/) and [execution architecture](docs/EXECUTION-ARCHITECTURE.md) | Shared services, permissions, lifecycle and storage |
| [pascal/ui/](pascal/ui/) and [adapters](pascal/adapters/) | Desktop HTML, JavaScript, styles and debugger bridges |
| [pascal_sdk/](pascal_sdk/) and [SDK guide](docs/PLUGIN-SDK.md) | Extension development and examples |
| [tests/](tests/) and [packaging/](packaging/) | Regression tests, smoke checks and distribution scripts |

Read the [workstation guide](WORKSTATION-GUIDE.md) for detailed commands and the [source walkthrough](docs/engineering-handbook/PASCAL-Source-Code-Walkthrough-and-Engineering-Learning-Guide.md) for a guided code tour. Historical notes refer to local builds, screenshots and raw test logs that are excluded from this repository. Use GitHub Releases for binaries.

PASCAL is distributed under the existing [MIT license](LICENSE). See the [editor notices](pascal/ui/vendor/EDITOR-LICENSES) and [terminal license](pascal/ui/vendor/XTERM-LICENSE) for bundled components.

# 23 Build Packaging and Release

[Handbook](README.md) · [Previous](22-TESTING-AND-VERIFICATION.md) · [Next](24-WEBSITE-AND-DEPLOYMENT.md)

[SOURCE VERIFIED] A release has three distinct identities. The Python package and displayed product version are 1.0.0 here. The distribution folder labels the development milestone. A SHA-256 digest identifies exact bytes. Reusing the same displayed version cannot prove which source was frozen. [pyproject.toml L7](../../pyproject.toml#L7) [PASCAL.spec](../../PASCAL.spec) [packaging/windows/build.py L13](../../packaging/windows/build.py#L13) [website/release.json](../../website/release.json).

### Rebuild in a clean copy

1. Prepare a Windows x64 development environment, matching interpreter, runtime packages, packaging tools, optional editor toolchain and the Inno compiler. Preserve every old artifact. Inspect resolved versions in appendix E.
2. Verify source, generated editor notices, native adapters and tests. Build the worker and desktop specs. The GUI and console share an analysis and collection. The worker excludes desktop dependencies.
3. Launch the native smoke harness against the new bundle. Build the portable ZIP and worker archives. Verify the extracted CLI and desktop, CRC, licenses and member hashes. The optional PASCAL_DIST_DIR changes some inputs. Trace each reader before staging.
4. The setup builder reads a specific ZIP under dist/Phase-15-16. A new dist/PASCAL directory does not update it. Stage a separately approved candidate in a development copy, verify it, then review the target, version and expected digest. Do not simply edit the pin to bypass a failed check.
5. Inno Setup resolves ISCC from the environment or build/installer-tools/inno. The installer targets the current user's Programs folder, uses HKCU, creates Start and optional desktop shortcuts and checks for downgrades. Verify on a clean disposable account. Inspect the installed payload, launch, upgrade, refusal of unsafe targets, removal and preserved profile. [packaging/windows/workstation.iss](../../packaging/windows/workstation.iss) [packaging/windows/verify.py](../../packaging/windows/verify.py).
6. Independently verify release hashes before updating website/release.json. Keep the portable option separate. A changed binary requires renewed package qualification.

### Install, back up and recover

[DOCUMENTED] Check Settings → Storage, drain work, close all instances and copy the full profile to protected storage. Default Windows location is %LOCALAPPDATA%\PASCAL unless overridden. Handle the OS credential vault and worker homes separately. Compare the hashes below before installation. For setup, run the setup file and launch from Start. For portable use, extract the whole ZIP into an empty directory and retain _internal. Remove the installed version through Windows Installed Apps. For rollback preserve the newer profile and test an earlier compatible profile copy with its matching binary. [packaging/windows/README.md L7](../../packaging/windows/README.md#L7).

[DOCUMENTED] The Windows trial checked 2,941 files, registration, launch, shortcuts, an upgrade from a 0.9.99 fixture with the same payload and uninstall. This simulates version handling. It does not cover arbitrary old installations. [website/VERIFICATION.md L19](../../website/VERIFICATION.md#L19).


```powershell
& "$env:LOCALAPPDATA\Programs\PASCAL Workstation\PASCAL Workstation.exe"
```

[TEST VERIFIED] Local SHA-256 comparisons against [website/release.json](../../website/release.json). Commands and limitations in [33 Verification And Limitations](33-VERIFICATION-AND-LIMITATIONS.md).

| Local path | Bytes | SHA-256 | Match |
|---|---|---|---|
| dist/Phase-15-16/PASCAL-Setup-Windows-x64.exe | 63889953 | `5a26f1ff24d743fba4a303a31760c4f29f297d534e527a5242a1c622d4f3fc86` | True |
| website/dist/downloads/PASCAL-Setup-Windows-x64.exe | 63889953 | `5a26f1ff24d743fba4a303a31760c4f29f297d534e527a5242a1c622d4f3fc86` | True |
| website/publish/downloads/PASCAL-Setup-Windows-x64.exe | 63889953 | `5a26f1ff24d743fba4a303a31760c4f29f297d534e527a5242a1c622d4f3fc86` | True |
| dist/Phase-15-16/PASCAL-Windows-x64.zip | 65774073 | `222e1e1c6998a1bdcc9355390383299e04437c4bccee125d8ea10fa0cd47a752` | True |
| website/dist/downloads/PASCAL-Windows-x64.zip | 65774073 | `222e1e1c6998a1bdcc9355390383299e04437c4bccee125d8ea10fa0cd47a752` | True |
| website/publish/downloads/PASCAL-Windows-x64.zip | 65774073 | `222e1e1c6998a1bdcc9355390383299e04437c4bccee125d8ea10fa0cd47a752` | True |
| dist/Phase-15-16/PASCAL-Worker-Windows-x64.zip | 26485231 | `99c528aa21d71db53d675b84a5bf7915bd4e7bc133a6deac5355e49d175f60f1` | True |
| website/dist/downloads/PASCAL-Worker-Windows-x64.zip | 26485231 | `99c528aa21d71db53d675b84a5bf7915bd4e7bc133a6deac5355e49d175f60f1` | True |
| website/publish/downloads/PASCAL-Worker-Windows-x64.zip | 26485231 | `99c528aa21d71db53d675b84a5bf7915bd4e7bc133a6deac5355e49d175f60f1` | True |


## Walkthrough 17 · Build a Windows distribution

[SOURCE VERIFIED] Representative path. [Diagram source](diagrams/packaging-pipeline.mmd)

```mermaid
sequenceDiagram
    autonumber
    Maintainer->>PyInstaller: Analyze source and assets
    PyInstaller->>Bundle: Collect GUI and CLI
    Bundle->>Archive: Assemble the portable ZIP
    Archive->>Compiler: Check the approved release pin
    Compiler->>Maintainer: Qualify setup separately
```

1. **Analyze source and assets**. Use PASCAL.spec. Verify dependency imports and hidden Windows modules. A successful build does not prove runtime loading. [PASCAL.spec L13](../../PASCAL.spec#L13)
2. **Collect GUI and CLI**. Keep shared binaries and data beside the launchers. No user profile belongs in this tree. [PASCAL.spec L20](../../PASCAL.spec#L20)
3. **Assemble the portable ZIP**. Add licenses and verify archive contents. Retain the whole distribution. [packaging/portable.py](../../packaging/portable.py)
4. **Check the approved release pin**. Verify the staged ZIP digest and launcher before invoking Inno. Mismatch stops the build. [packaging/windows/build.py L26](../../packaging/windows/build.py#L26)
5. **Qualify setup separately**. Use the dedicated account harness. Setup touches registration, shortcuts and installed files. Publish only after separate release review. [packaging/windows/verify.py](../../packaging/windows/verify.py)


[TEST VERIFIED] Local Authenticode inspection of the setup file returned NotSigned. Hash equality cannot establish publisher identity. [SOURCE VERIFIED] The current release manifest lists Windows x64 only. macOS and Linux desktop packages are unavailable. The separate Linux worker source is not a desktop release. [website/release.json](../../website/release.json).

---

[Handbook](README.md) · [Previous](22-TESTING-AND-VERIFICATION.md) · [Next](24-WEBSITE-AND-DEPLOYMENT.md)

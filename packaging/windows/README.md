# PASCAL Workstation Windows installer

[Setup](../../dist/Phase-15-16/PASCAL-Setup-Windows-x64.exe) is a per-user x64 installation. The separate [portable archive](../../dist/Phase-15-16/PASCAL-Windows-x64.zip) remains unchanged. Both contain PASCAL 1.0.0. The product is unsigned. Windows reputation prompts may appear. Check the [release pins](../../website/dist/downloads/SHA256SUMS.txt) and follow local software policy.

## Install and launch

1. On an existing installation check Settings → Storage. Finish pending operations and close all PASCAL processes. Copy the entire closed profile to a protected private location, including hidden files and keys. The default profile is %LOCALAPPDATA%\PASCAL unless PASCAL_DATA_DIR overrides it. Keep your previous binaries. See the [complete instructions](../../website/dist/install.html).
2. Verify the package in PowerShell at the project root.

~~~powershell
Get-FileHash -LiteralPath '.\dist\Phase-15-16\PASCAL-Setup-Windows-x64.exe' -Algorithm SHA256
~~~

3. After verification open PASCAL-Setup-Windows-x64.exe. Review the optional desktop shortcut and install. Open PASCAL Workstation from Start, the optional desktop shortcut or the following path.

~~~powershell
& "$env:LOCALAPPDATA\Programs\PASCAL Workstation\PASCAL Workstation.exe"
~~~

4. Upgrade with the newer verified setup under the same account after a fresh backup. For removal choose Windows Settings → Apps → Installed apps → PASCAL Workstation → Uninstall. Application profile, Windows credentials, projects and separate portable copies remain outside the installed payload. Never store user files in the install tree.
5. The portable option needs no setup. Extract the entire ZIP into a fresh directory and run PASCAL\PASCAL Workstation.exe alongside pascal.exe and _internal. Both editions use the same profile by default. Close one before using the other.

## Build and test

The source files are [workstation.iss](workstation.iss), [build.py](build.py) and [verify.py](verify.py). Inno Setup 6.7.4 was obtained from the [official download page](https://jrsoftware.org/inno-setup/downloads) and checked with Windows Authenticode. The compiler distribution had a valid Pyrsys B.V. signature and SHA-256 A549929319F9120716677C685535CA4671E4B937B5FDC87E2585F32D8EB30E8C. The compiler signature does not sign PASCAL. The local [portable compiler](https://jrsoftware.org/inno-setup/documentation/topic_technotes.htm) lives under build/installer-tools/inno. For another environment use a verified Inno Setup 6.7.4 installation and set ISCC to its ISCC.exe path. Review the compiler licence for your distribution.

Work from the PASCAL project root using Python 3.11 and the existing desktop testing dependencies. The first command replaces the setup executable. Keep the previously qualified artifact separately before rebuilding.

~~~powershell
$python = Join-Path $env:LOCALAPPDATA 'Packages\PythonSoftwareFoundation.Python.3.11_qbz5n2kfra8p0\LocalCache\Local\PascalBuild\venv\Scripts\python.exe'
& $python packaging/windows/build.py
& $python packaging/windows/verify.py
~~~

The build pins the existing ZIP. Update TARGET, VERSION and EXPECTED deliberately for a new release. Its temporary extraction supplies every file to Setup. Keep the application identity stable. The wizard targets x64 Windows 10 and later, installs without elevation, registers an uninstaller in HKCU and uses the previous shortcut task choice on upgrade. It rejects a nonempty unregistered destination, an inconsistent existing location and a downgrade. Inno tracks installed files for uninstall. No recursive user-data deletion or desktop source changes are involved. Future releases that retire packaged files should explicitly plan and test their removal.

The test performs real per-user installation, registration and removal. Run it on a clean test account. It refuses occupied product paths, registration and shortcuts, uses a temporary PASCAL_DATA_DIR, opens native windows via the actual shortcuts and removes the test installation. It builds a disposable lower-version fixture from the same ZIP to test package upgrade behavior. It does not qualify a migration from an older application schema.

After any change to the final bytes, including signing, recalculate the hash, repeat qualification, update website/release.json and rebuild the site. See the [verification record](../../website/VERIFICATION.md).

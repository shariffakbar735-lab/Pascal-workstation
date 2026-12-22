#define AppTitle "PASCAL Workstation"
#define AppExe "PASCAL Workstation.exe"
#define Identity "PascalWorkstation.Windows.x64"
[Setup]
AppId={#Identity}
AppName={#AppTitle}
AppVersion={#Release}
AppPublisher=PASCAL
VersionInfoVersion={#Release}.0
VersionInfoDescription=PASCAL Workstation Windows Setup
ArchitecturesAllowed=x64
ArchitecturesInstallIn64BitMode=x64
PrivilegesRequired=lowest
DefaultDirName={localappdata}\Programs\PASCAL Workstation
DisableDirPage=yes
DisableProgramGroupPage=yes
UsePreviousTasks=yes
UninstallDisplayIcon={app}\{#AppExe}
UninstallDisplayName={#AppTitle}
WizardStyle=modern
SetupIconFile=..\pascal.ico
OutputDir={#Destination}
OutputBaseFilename=PASCAL-Setup-Windows-x64
Compression=lzma2/fast
SolidCompression=yes
CloseApplications=yes
RestartApplications=no
MinVersion=10.0
SetupLogging=no
[Tasks]
Name: desktopicon; Description: "Create a &desktop shortcut"; Flags: unchecked
[Files]
Source: "{#Payload}\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{userprograms}\{#AppTitle}"; Filename: "{app}\{#AppExe}"; WorkingDir: "{app}"
Name: "{userdesktop}\{#AppTitle}"; Filename: "{app}\{#AppExe}"; WorkingDir: "{app}"; Tasks: desktopicon
[Run]
Filename: "{app}\{#AppExe}"; WorkingDir: "{app}"; Description: "Launch PASCAL Workstation"; Flags: postinstall nowait skipifsilent unchecked
[Code]
const
  ProductKey = 'Software\Microsoft\Windows\CurrentVersion\Uninstall\{#Identity}_is1';

function PrepareToInstall(var NeedsRestart: Boolean): String;
var
  Installed, Location: String;
  OldVersion, NewVersion: Int64;
  Entry: TFindRec;
begin
  Result := '';
  if RegQueryStringValue(HKCU, ProductKey, 'DisplayVersion', Installed) then
  begin
    if not RegQueryStringValue(HKCU, ProductKey, 'InstallLocation', Location) or
       (CompareText(AddBackslash(Location), AddBackslash(ExpandConstant('{app}'))) <> 0) then
      Result := 'Install in the original location or uninstall the previous copy first.'
    else if not StrToVersion(Installed, OldVersion) or not StrToVersion('{#Release}', NewVersion) or
            (ComparePackedVersion(OldVersion, NewVersion) > 0) then
      Result := 'A newer or unrecognized version is installed. Setup cannot downgrade it.';
  end
  else if FindFirst(ExpandConstant('{app}\*'), Entry) then
  begin
    try
      repeat
        if (Entry.Name <> '.') and (Entry.Name <> '..') then
        begin
          Result := 'The installation folder is not empty. Move its contents to a safe location before installing.';
          Break;
        end;
      until not FindNext(Entry);
    finally
      FindClose(Entry);
    end;
  end;
end;

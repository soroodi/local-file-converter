; Inno Setup script for Local File Converter (per-user install, no admin needed)
; Compile with:  ISCC.exe build\installer.iss   (or run build\build_installer.ps1)

#define MyAppName "Local File Converter"
#define MyAppVersion "1.2.0"
#define MyAppPublisher "soroodi"
#define MyAppExeName "LocalFileConverter.exe"
#define MyAppURL "https://github.com/soroodi/local-file-converter"

[Setup]
AppId={{8E2C4B1A-7D3F-4A6B-9C2E-5F1D8A3B6C4E}
AppName={#MyAppName}
AppVersion={#MyAppVersion}
AppVerName={#MyAppName} {#MyAppVersion}
AppPublisher={#MyAppPublisher}
AppPublisherURL={#MyAppURL}
AppSupportURL={#MyAppURL}
AppUpdatesURL={#MyAppURL}
DefaultDirName={localappdata}\Programs\LocalFileConverter
DefaultGroupName={#MyAppName}
DisableProgramGroupPage=yes
PrivilegesRequired=lowest
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
OutputDir=..\dist
OutputBaseFilename=LocalFileConverter-Setup-{#MyAppVersion}
SetupIconFile=..\assets\icon.ico
UninstallDisplayIcon={app}\{#MyAppExeName}
Compression=lzma2/fast
SolidCompression=no
WizardStyle=modern
VersionInfoVersion=1.2.0.0
VersionInfoDescription=Local File Converter Setup

[Languages]
Name: "english"; MessagesFile: "compiler:Default.isl"

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"; Flags: checkedonce
Name: "webicon"; Description: "Create a Desktop shortcut for the Web (browser) version"; GroupDescription: "{cm:AdditionalIcons}"; Flags: unchecked

[Files]
Source: "..\dist\LocalFileConverter\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
; ---- Local web (browser) version: same app, runs with Python + the default browser (no .exe) ----
Source: "..\app.py"; DestDir: "{app}\web"; Flags: ignoreversion
Source: "..\server.py"; DestDir: "{app}\web"; Flags: ignoreversion
Source: "..\paths.py"; DestDir: "{app}\web"; Flags: ignoreversion
Source: "..\installer.py"; DestDir: "{app}\web"; Flags: ignoreversion
Source: "..\requirements.txt"; DestDir: "{app}\web"; Flags: ignoreversion
Source: "..\run_web.bat"; DestDir: "{app}\web"; Flags: ignoreversion
Source: "..\setup.ps1"; DestDir: "{app}\web"; Flags: ignoreversion
Source: "..\install_libreoffice.ps1"; DestDir: "{app}\web"; Flags: ignoreversion
Source: "..\converter\*.py"; DestDir: "{app}\web\converter"; Flags: ignoreversion
Source: "..\converter\engines\*.py"; DestDir: "{app}\web\converter\engines"; Flags: ignoreversion
Source: "..\web\*"; DestDir: "{app}\web\web"; Flags: ignoreversion recursesubdirs createallsubdirs
Source: "..\run_web.bat"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
Name: "{autoprograms}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"
Name: "{autoprograms}\{#MyAppName} (Web)"; Filename: "{app}\run_web.bat"; IconFilename: "{app}\{#MyAppExeName}"
Name: "{autodesktop}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"; Tasks: desktopicon
Name: "{autodesktop}\{#MyAppName} (Web)"; Filename: "{app}\run_web.bat"; IconFilename: "{app}\{#MyAppExeName}"; Tasks: webicon

[Run]
Filename: "{app}\{#MyAppExeName}"; Description: "{cm:LaunchProgram,{#StringChange(MyAppName, '&', '&&')}}"; Flags: nowait postinstall skipifsilent

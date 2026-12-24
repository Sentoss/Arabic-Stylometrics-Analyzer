; Windows installer (Inno Setup 6). Installs for the current user, so it needs no administrator.
#define AppVersion GetEnv("APP_VERSION")
[Setup]
AppId={{7B0C9A54-2C1E-4B0B-9D0E-6B6E1A5C2F31}
AppName=Al-Qaif
AppVerName=Al-Qaif {#AppVersion}
AppVersion={#AppVersion}
AppPublisher=Sentoss
AppPublisherURL=https://github.com/Sentoss/Arabic-Stylometrics-Analyzer
DefaultDirName={localappdata}\Programs\AlQaif
DefaultGroupName=Al-Qaif
DisableProgramGroupPage=yes
PrivilegesRequired=lowest
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
OutputDir=..\out
OutputBaseFilename=AlQaif-{#AppVersion}-Windows-Setup
SetupIconFile=icon.ico
UninstallDisplayIcon={app}\AlQaif.exe
LicenseFile=licence-notice.txt
Compression=lzma2/max
SolidCompression=yes
WizardStyle=modern
CloseApplications=yes
[Languages]
#ifexist "compiler:Languages\Arabic.isl"
Name: "ar"; MessagesFile: "compiler:Languages\Arabic.isl"
#endif
Name: "en"; MessagesFile: "compiler:Default.isl"
[Tasks]
Name: desktopicon; Description: "{cm:CreateDesktopIcon}"
[InstallDelete]
Type: filesandordirs; Name: "{app}\_internal"
[Files]
Source: "..\dist\AlQaif\*"; DestDir: "{app}"; Flags: recursesubdirs ignoreversion
[Icons]
Name: "{autoprograms}\القائف"; Filename: "{app}\AlQaif.exe"
Name: "{autodesktop}\القائف"; Filename: "{app}\AlQaif.exe"; Tasks: desktopicon
[Run]
Filename: "{app}\AlQaif.exe"; Description: "{cm:LaunchProgram,Al-Qaif}"; Flags: nowait postinstall skipifsilent

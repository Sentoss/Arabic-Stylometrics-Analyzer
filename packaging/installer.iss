; Windows installer (Inno Setup 6). Installs for the current user, so it needs no administrator.
#define AppVersion GetEnv("APP_VERSION")
[Setup]
AppId={{7B0C9A54-2C1E-4B0B-9D0E-6B6E1A5C2F31}
AppName=Arabic Stylometrics
AppVerName=Arabic Stylometrics {#AppVersion}
AppVersion={#AppVersion}
AppPublisher=Sentoss
AppPublisherURL=https://github.com/Sentoss/Arabic-Stylometrics-Analyzer
DefaultDirName={localappdata}\Programs\ArabicStylometrics
DefaultGroupName=Arabic Stylometrics
DisableProgramGroupPage=yes
PrivilegesRequired=lowest
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
OutputDir=..\out
OutputBaseFilename=ArabicStylometrics-{#AppVersion}-Windows-Setup
SetupIconFile=icon.ico
UninstallDisplayIcon={app}\ArabicStylometrics.exe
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
Source: "..\dist\ArabicStylometrics\*"; DestDir: "{app}"; Flags: recursesubdirs ignoreversion
[Icons]
Name: "{autoprograms}\محلّل الأسلوب العربي"; Filename: "{app}\ArabicStylometrics.exe"
Name: "{autodesktop}\محلّل الأسلوب العربي"; Filename: "{app}\ArabicStylometrics.exe"; Tasks: desktopicon
[Run]
Filename: "{app}\ArabicStylometrics.exe"; Description: "{cm:LaunchProgram,Arabic Stylometrics}"; Flags: nowait postinstall skipifsilent

#ifndef AppVersion
  #error "Set AppVersion with /DAppVersion."
#endif
#ifndef PortableExe
  #error "Set PortableExe with /DPortableExe."
#endif
#ifndef OutputPath
  #error "Set OutputPath with /DOutputPath."
#endif

[Setup]
AppId={{4F23675D-87B8-4DFA-A361-AD40230850A6}
AppName=Champs-Libre Studio
AppVersion={#AppVersion}
VersionInfoVersion={#AppVersion}
VersionInfoDescription=Champs-Libre Studio Setup
DefaultDirName={localappdata}\Programs\Champs-Libre Studio
DefaultGroupName=Champs-Libre Studio
UninstallDisplayIcon={app}\Champs-Libre.exe
PrivilegesRequired=lowest
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
DisableProgramGroupPage=yes
OutputDir={#OutputPath}
OutputBaseFilename=Champs-Libre-{#AppVersion}-Windows-x64-Setup
WizardStyle=modern
LicenseFile=..\..\LICENSE

[Tasks]
Name: "desktopicon"; Description: "Create a desktop shortcut"; Flags: unchecked

[Files]
Source: "{#PortableExe}"; DestDir: "{app}"; DestName: "Champs-Libre.exe"; Flags: ignoreversion
Source: "..\..\LICENSE"; DestDir: "{app}"; Flags: ignoreversion
Source: "..\..\NOTICE.md"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
Name: "{autoprograms}\Champs-Libre Studio"; Filename: "{app}\Champs-Libre.exe"; WorkingDir: "{app}"
Name: "{autodesktop}\Champs-Libre Studio"; Filename: "{app}\Champs-Libre.exe"; WorkingDir: "{app}"; Tasks: desktopicon

[Run]
Filename: "{app}\Champs-Libre.exe"; Description: "Open Champs-Libre Studio"; WorkingDir: "{app}"; Flags: nowait postinstall skipifsilent

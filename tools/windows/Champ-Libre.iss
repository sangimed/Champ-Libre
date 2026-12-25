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
AppName=Champ Libre Studio
AppVersion={#AppVersion}
VersionInfoVersion={#AppVersion}
VersionInfoDescription=Champ Libre Studio Setup
DefaultDirName={localappdata}\Programs\Champ Libre Studio
DefaultGroupName=Champ Libre Studio
UninstallDisplayIcon={app}\Champ-Libre.exe
PrivilegesRequired=lowest
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
DisableProgramGroupPage=yes
OutputDir={#OutputPath}
OutputBaseFilename=Champ-Libre-{#AppVersion}-Windows-x64-Setup
WizardStyle=modern
LicenseFile=..\..\LICENSE

[Tasks]
Name: "desktopicon"; Description: "Create a desktop shortcut"; Flags: unchecked

[Files]
Source: "{#PortableExe}"; DestDir: "{app}"; DestName: "Champ-Libre.exe"; Flags: ignoreversion
Source: "..\..\LICENSE"; DestDir: "{app}"; Flags: ignoreversion
Source: "..\..\NOTICE.md"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
Name: "{autoprograms}\Champ Libre Studio"; Filename: "{app}\Champ-Libre.exe"; WorkingDir: "{app}"
Name: "{autodesktop}\Champ Libre Studio"; Filename: "{app}\Champ-Libre.exe"; WorkingDir: "{app}"; Tasks: desktopicon

[Run]
Filename: "{app}\Champ-Libre.exe"; Description: "Open Champ Libre Studio"; WorkingDir: "{app}"; Flags: nowait postinstall skipifsilent

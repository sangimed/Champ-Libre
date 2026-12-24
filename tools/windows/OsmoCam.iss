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
AppName=OsmoCam Studio
AppVersion={#AppVersion}
VersionInfoVersion={#AppVersion}
VersionInfoDescription=OsmoCam Studio Setup
DefaultDirName={localappdata}\Programs\OsmoCam Studio
DefaultGroupName=OsmoCam Studio
UninstallDisplayIcon={app}\OsmoCam.exe
PrivilegesRequired=lowest
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
DisableProgramGroupPage=yes
OutputDir={#OutputPath}
OutputBaseFilename=OsmoCam-{#AppVersion}-Windows-x64-Setup
WizardStyle=modern
LicenseFile=..\..\LICENSE

[Tasks]
Name: "desktopicon"; Description: "Create a desktop shortcut"; Flags: unchecked

[Files]
Source: "{#PortableExe}"; DestDir: "{app}"; DestName: "OsmoCam.exe"; Flags: ignoreversion
Source: "..\..\LICENSE"; DestDir: "{app}"; Flags: ignoreversion
Source: "..\..\NOTICE.md"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
Name: "{autoprograms}\OsmoCam Studio"; Filename: "{app}\OsmoCam.exe"; WorkingDir: "{app}"
Name: "{autodesktop}\OsmoCam Studio"; Filename: "{app}\OsmoCam.exe"; WorkingDir: "{app}"; Tasks: desktopicon

[Run]
Filename: "{app}\OsmoCam.exe"; Description: "Open OsmoCam Studio"; WorkingDir: "{app}"; Flags: nowait postinstall skipifsilent

; =====================================================================
; Paperless Uploader · Windows-Setup (Inno Setup 6.3+)
; ---------------------------------------------------------------------
; Bauen: Windows\build.bat (lokal) oder GitHub Actions („Bauen und veröffentlichen“)
;   ISCC /DAppVersion=1.2.0 setup.iss   →  output\PaperlessUploader-Setup.exe
;
; Installiert pro Benutzer (keine Administratorrechte nötig). Dadurch laufen Updates
; aus der App heraus still durch, und die App kann den Text im Kontextmenü selbst anpassen.
;
; Parameter für Updates aus der App:
;   /VERYSILENT /SUPPRESSMSGBOXES /NORESTART /restart=1   → danach App wieder starten
; =====================================================================

#ifndef AppVersion
  #define AppVersion "0.0.0"
#endif
#define AppExe "PaperlessUploader.exe"
#define AppUserModelID "Walfrosch92.PaperlessUploader"

[Setup]
AppId={{9B5E0C4A-3F7D-4E21-A8B6-5D2C1F0E7A93}
AppName=Paperless Uploader
AppVersion={#AppVersion}
AppVerName=Paperless Uploader {#AppVersion}
AppPublisher=Walfrosch92
AppPublisherURL=https://github.com/Walfrosch92/PaperlessUploader_by_Walfrosch92
AppUpdatesURL=https://github.com/Walfrosch92/PaperlessUploader_by_Walfrosch92/releases
VersionInfoVersion={#AppVersion}
DefaultDirName={autopf}\PaperlessUploader
DefaultGroupName=Paperless Uploader
DisableProgramGroupPage=yes
PrivilegesRequired=lowest
OutputDir=output
OutputBaseFilename=PaperlessUploader-Setup
SetupIconFile=paperless.ico
UninstallDisplayIcon={app}\{#AppExe}
UninstallDisplayName=Paperless Uploader
Compression=lzma2
SolidCompression=yes
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
WizardStyle=modern
CloseApplications=force
RestartApplications=no
ShowLanguageDialog=yes
UsePreviousLanguage=yes
ChangesAssociations=yes

[Languages]
Name: "german";  MessagesFile: "compiler:Languages\German.isl"
Name: "english"; MessagesFile: "compiler:Default.isl"

[CustomMessages]
german.MenuText=Zu Paperless hochladen
english.MenuText=Upload to Paperless
german.OldVersion=Eine ältere Version von Paperless Uploader (1.0) ist installiert.%n%nSie wird jetzt entfernt, damit der Eintrag im Kontextmenü nicht doppelt erscheint. Windows fragt dafür nach Administratorrechten.%n%nDeine Einstellungen (Server und API-Schlüssel) werden übernommen.
english.OldVersion=An older version of Paperless Uploader (1.0) is installed.%n%nIt will now be removed so the context menu entry does not appear twice. Windows will ask for administrator rights.%n%nYour settings (server and API key) will be kept.
german.TaskbarTip=Tipp: Starte die App und klicke mit der rechten Maustaste auf ihr Symbol in der Taskleiste → „An Taskleiste anheften“. Dann kannst du jederzeit Dateien in das Fenster ziehen.
english.TaskbarTip=Tip: Start the app and right-click its icon in the taskbar → "Pin to taskbar". Then you can drop files into its window at any time.

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"

[Files]
Source: "dist\PaperlessUploader\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[InstallDelete]
; Reste älterer Builds (onefile-Variante)
Type: files; Name: "{app}\uploader.exe"

[Icons]
Name: "{autoprograms}\Paperless Uploader"; Filename: "{app}\{#AppExe}"; AppUserModelID: "{#AppUserModelID}"
Name: "{autodesktop}\Paperless Uploader";  Filename: "{app}\{#AppExe}"; AppUserModelID: "{#AppUserModelID}"; Tasks: desktopicon

[Registry]
; ── Kontextmenü (pro Benutzer) ───────────────────────────────────────────────
; Der Text kommt aus der Setup-Sprache (Fix für Issue #3: vorher wurde er geschrieben,
; bevor die Sprachauswahl ausgewertet war, und war deshalb immer Deutsch).
; createvalueifdoesntexist: Ein Update überschreibt nicht, was die App später selbst eingestellt hat.
Root: HKCU; Subkey: "Software\Classes\*\shell\UploadToPaperless"; ValueType: string; ValueName: ""; \
  ValueData: "{cm:MenuText}"; Flags: uninsdeletekey createvalueifdoesntexist
Root: HKCU; Subkey: "Software\Classes\*\shell\UploadToPaperless"; ValueType: string; ValueName: "Icon"; \
  ValueData: """{app}\{#AppExe}"",0"
Root: HKCU; Subkey: "Software\Classes\*\shell\UploadToPaperless"; ValueType: string; ValueName: "MultiSelectModel"; \
  ValueData: "Player"
Root: HKCU; Subkey: "Software\Classes\*\shell\UploadToPaperless\command"; ValueType: string; ValueName: ""; \
  ValueData: """{app}\{#AppExe}"" ""%1"""
; Setup-Sprache als Vorgabe für die Einrichtung in der App
Root: HKCU; Subkey: "Software\Walfrosch92\PaperlessUploader"; ValueType: string; ValueName: "InstallerLanguage"; \
  ValueData: "{language}"; Flags: uninsdeletekey

[Run]
Filename: "{app}\{#AppExe}"; Description: "{cm:LaunchProgram,Paperless Uploader}"; Flags: nowait postinstall skipifsilent
; nach einem Update aus der App heraus (/restart=1) die App wieder öffnen
Filename: "{app}\{#AppExe}"; Flags: nowait; Check: RestartRequested

[UninstallDelete]
Type: filesandordirs; Name: "{userappdata}\PaperlessUploader"
Type: filesandordirs; Name: "{%TEMP}\PaperlessUploader-Update"

[Code]
const
  OldUninstallKey = 'Software\Microsoft\Windows\CurrentVersion\Uninstall\Paperless Uploader_is1';

function RestartRequested: Boolean;
begin
  Result := ExpandConstant('{param:restart|0}') = '1';
end;

{ Version 1.0 lag in C:\Program Files und hat das Kontextmenü für alle Benutzer eingetragen.
  Damit der Eintrag nicht doppelt erscheint, wird sie entfernt – die config.json wird vorher übernommen. }
function FindOldVersion(var UninstallString, InstallDir: String): Boolean;
begin
  Result := False;
  if IsWin64 and RegQueryStringValue(HKLM64, OldUninstallKey, 'UninstallString', UninstallString) then
  begin
    RegQueryStringValue(HKLM64, OldUninstallKey, 'InstallLocation', InstallDir);
    Result := True;
  end
  else if RegQueryStringValue(HKLM32, OldUninstallKey, 'UninstallString', UninstallString) then
  begin
    RegQueryStringValue(HKLM32, OldUninstallKey, 'InstallLocation', InstallDir);
    Result := True;
  end;
end;

procedure RemoveOldVersion;
var
  UninstallString, InstallDir, OldConfig, NewDir, NewConfig: String;
  ResultCode: Integer;
begin
  if not FindOldVersion(UninstallString, InstallDir) then
    Exit;

  { Einstellungen übernehmen }
  OldConfig := AddBackslash(InstallDir) + 'config.json';
  NewDir := ExpandConstant('{userappdata}\PaperlessUploader');
  NewConfig := NewDir + '\config.json';
  if (InstallDir <> '') and FileExists(OldConfig) and not FileExists(NewConfig) then
  begin
    ForceDirectories(NewDir);
    FileCopy(OldConfig, NewConfig, True);
  end;

  if not WizardSilent then
    MsgBox(CustomMessage('OldVersion'), mbInformation, MB_OK);

  { ShellExec statt Exec: der alte Uninstaller braucht Administratorrechte (UAC-Abfrage) }
  ShellExec('', RemoveQuotes(UninstallString), '/SILENT /NORESTART', '', SW_SHOW, ewWaitUntilTerminated, ResultCode);
end;

procedure CurStepChanged(CurStep: TSetupStep);
begin
  if CurStep = ssInstall then
    RemoveOldVersion;
end;

procedure CurPageChanged(CurPageID: Integer);
begin
  if CurPageID = wpFinished then
    WizardForm.FinishedLabel.Caption := WizardForm.FinishedLabel.Caption + #13#10#13#10 + CustomMessage('TaskbarTip');
end;

; ClauGram Desktop - Windows installer (Inno Setup 6).
; Built by scripts/make-installer.bat, which passes the defines below.
;
; Deliberately NOT upstream's Telegram/build/setup.iss: that one carries
; Telegram's AppId, so an installer built from it would upgrade - and on
; uninstall remove - the official Telegram Desktop on the same machine.
;
; Data location: on Windows the app uses its own install folder as its
; working directory when writable (logs.cpp), so installing per-user into
; %APPDATA%\ClauGram Desktop keeps tdata there, apart from Telegram's
; %APPDATA%\Telegram Desktop. AppName in core/version.h matches.

#ifndef MyAppVersion
  #error MyAppVersion must be defined (e.g. /DMyAppVersion=0.1.0)
#endif
#ifndef MyBuildConfig
  #define MyBuildConfig "Release"
#endif
#ifndef SourceDir
  #error SourceDir must point at the folder holding ClauGram.exe
#endif
#ifndef OutputDir
  #define OutputDir "."
#endif

#define MyAppName "ClauGram Desktop"
#define MyAppShortName "ClauGram"
#define MyAppPublisher "Alexto Devs"
#define MyAppURL "https://github.com/alexto9090/claugram"
#define MyAppExeName "ClauGram.exe"
; Stable forever: changing it makes Windows treat a new build as a different
; program, so upgrades would install side by side instead of replacing.
#define MyAppId "16FB8F1C-7649-4630-B54A-3826E523C498"
; Must match AppUserModelIdBase in platform/win/windows_app_user_model_id.cpp.
; The app finds this Start menu shortcut and keeps it as its only one (adding
; the notification activator and the "telegram" search keyword itself), so
; Windows shows "ClauGram" instead of a second "Telegram" entry.
#define MyAppUserModelId "AlextoDevs.ClauGram"
#define MyShortcutComment "Cliente no oficial de Telegram"
#define CurrentYear GetDateTimeString('yyyy','','')

[Setup]
AppId={{{#MyAppId}}
AppName={#MyAppName}
AppVersion={#MyAppVersion}
AppVerName={#MyAppName} {#MyAppVersion} ({#MyBuildConfig}, 64-bit)
AppCopyright=Copyright (C) 2014-{#CurrentYear}
AppPublisher={#MyAppPublisher}
AppPublisherURL={#MyAppURL}
AppSupportURL={#MyAppURL}/issues
AppUpdatesURL={#MyAppURL}/releases
DefaultDirName={userappdata}\{#MyAppName}
DefaultGroupName={#MyAppName}
DisableProgramGroupPage=yes
AllowNoIcons=yes
PrivilegesRequired=lowest
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
MinVersion=10.0
OutputDir={#OutputDir}
OutputBaseFilename=ClauGram-Setup-{#MyAppVersion}-x64-{#MyBuildConfig}
SetupIconFile={#SourcePath}..\..\Telegram\Resources\art\icon256.ico
UninstallDisplayName={#MyAppName}
UninstallDisplayIcon={app}\{#MyAppExeName}
Compression=lzma2/ultra64
SolidCompression=yes
LZMAUseSeparateProcess=yes
WizardStyle=modern
CloseApplications=force
RestartApplications=no
VersionInfoVersion={#MyAppVersionNumeric}
VersionInfoProductName={#MyAppName}
VersionInfoDescription={#MyAppName} Setup

[Languages]
Name: "es"; MessagesFile: "compiler:Languages\Spanish.isl"
Name: "en"; MessagesFile: "compiler:Default.isl"

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"

[Files]
Source: "{#SourceDir}\{#MyAppExeName}"; DestDir: "{app}"; Flags: ignoreversion
; Since tdesktop 7.4.6, HTML widgets render in a separate, locked-down helper
; process. The app looks for it at modules\<arch>\TelegramWidgetHelper.exe
; next to the exe and checks its SHA-256 against the digest built into
; ClauGram.exe, so it must be the helper from the very same build.
Source: "{#SourceDir}\modules\x64\TelegramWidgetHelper.exe"; DestDir: "{app}\modules\x64"; Flags: ignoreversion

[Icons]
Name: "{group}\{#MyAppShortName}"; Filename: "{app}\{#MyAppExeName}"; Comment: "{#MyShortcutComment}"; AppUserModelID: "{#MyAppUserModelId}"
Name: "{group}\{cm:UninstallProgram,{#MyAppShortName}}"; Filename: "{uninstallexe}"
Name: "{userdesktop}\{#MyAppShortName}"; Filename: "{app}\{#MyAppExeName}"; Comment: "{#MyShortcutComment}"; Tasks: desktopicon

[Run]
Filename: "{app}\{#MyAppExeName}"; Description: "{cm:LaunchProgram,{#MyAppShortName}}"; Flags: nowait postinstall skipifsilent

[UninstallDelete]
; Same set upstream removes. Runs only on uninstall, never on an upgrade
; install, so reinstalling a newer build keeps the logged-in session.
Type: files; Name: "{app}\data"
Type: files; Name: "{app}\data_config"
Type: files; Name: "{app}\log.txt"
Type: filesandordirs; Name: "{app}\DebugLogs"
Type: filesandordirs; Name: "{app}\tupdates"
Type: filesandordirs; Name: "{app}\tdata"
Type: filesandordirs; Name: "{app}\tcache"
Type: filesandordirs; Name: "{app}\tdumps"
Type: filesandordirs; Name: "{app}\modules"
Type: dirifempty; Name: "{app}"

[Code]
procedure CurUninstallStepChanged(CurUninstallStep: TUninstallStep);
var ResultCode: Integer;
begin
  { Lets the app remove its own shortcuts and autostart entry. }
  if CurUninstallStep = usUninstall then
    Exec(ExpandConstant('{app}\{#MyAppExeName}'), '-cleanup', '', SW_HIDE,
      ewWaitUntilTerminated, ResultCode);
end;

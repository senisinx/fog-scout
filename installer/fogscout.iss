; 1.32 (.exe, stage 4): installer for Fog Scout (Inno Setup, compiled in GitHub Actions – .github/workflows/build.yml):
;     ISCC.exe /DAppVersion=<version> installer\fogscout.iss
; after PyInstaller (installer/fogscout.spec) built dist\FogScout. Result: dist\FogScout-Setup-<version>.exe.
;
; Installs to Program Files for all users (administrator rights, as the program itself runs elevated through its
; scheduled task), or since 1.57.158 to a folder the user chooses, which the setup then locks (see [Code]
; FolderProblem/SecureFolder). After copying it runs "FogScout.exe --install-tasks": the tasks "Fog Scout" / "Fog Scout
; (Autostart)" and the Start menu/desktop shortcuts now start the .exe (fogscout/autostart.py); a start.bat
; installation they started until now is noted and offered for takeover at the first start (fogscout/takeover.py,
; copy only – the old folder stays). The uninstaller runs "--remove-tasks" first (1.50.5: it also
; takes the own section out of the hosts file, so no server region stays blocked); the data folder
; %LOCALAPPDATA%\FogScout stays (settings, rounds, recordings index are the user's).
; Unsigned for now (Windows SmartScreen asks once – README).

#ifndef AppVersion
  #define AppVersion "0.0"
#endif

[Setup]
AppId={{6C1E2F4B-58A3-4D1C-9F0E-2B7A6D3C8E51}
AppName=Fog Scout
AppVersion={#AppVersion}
AppVerName=Fog Scout {#AppVersion}
AppPublisher=senisinx
AppPublisherURL=https://github.com/senisinx/fog-scout
AppSupportURL=https://github.com/senisinx/fog-scout/issues
DefaultDirName={autopf}\Fog Scout
DisableProgramGroupPage=yes
; 1.38.43 (user: no trouble if someone is banned): the own terms – unofficial, at your own risk, no liability –
; shown and accepted before installing (a silent update skips the page); 1.47: in the language chosen, see [Languages]
; 1.38.21 (audit SEC-3): a folder the user may write to would let anyone replace the .exe that the task "Fog Scout"
; starts with highest rights. 1.57.158 (user: "auswählen können wo … aktuell immer auf C"): the folder page is
; back (first installation; an update keeps its folder), but outside Program Files only a new or empty folder on a
; fixed drive with access rights is taken, and it is locked before anything is copied: owner Administrators, no
; inherited rights, writing for Administrators and SYSTEM only ([Code] FolderProblem/SecureFolder – also for /DIR=).
; What stays open: whoever owns the folder above can rename this one away. 1.57.191: every installation gets
; {app}\update made and locked the same way ([Code] SecureUpdateFolder); fogscout/paths.app_update_dir takes it
; outside Program Files only when it is there and no link.
DisableDirPage=auto
UsePreviousAppDir=yes
PrivilegesRequired=admin
ArchitecturesAllowed=x64compatible
ArchitecturesInstallIn64BitMode=x64compatible
MinVersion=10.0
OutputDir=..\dist
OutputBaseFilename=FogScout-Setup-{#AppVersion}
SetupIconFile=..\build\fogscout\fogscout.ico
UninstallDisplayIcon={app}\FogScout.exe
UninstallDisplayName=Fog Scout
; 1.57.191: the setup's own version resource (Explorer → Properties → Details), like FogScout.exe's (fogscout.spec)
VersionInfoVersion={#AppVersion}
VersionInfoCompany=senisinx
VersionInfoDescription=Fog Scout Setup
VersionInfoProductName=Fog Scout
VersionInfoProductVersion={#AppVersion}
VersionInfoProductTextVersion={#AppVersion}
VersionInfoCopyright=Copyright (c) 2026 senisinx
VersionInfoOriginalFileName=FogScout-Setup-{#AppVersion}.exe
Compression=lzma2
SolidCompression=yes
WizardStyle=modern
; 1.33.2: no AppMutex - a silent update aborted while Fog Scout was still closing. InitializeSetup in the code
; section waits for the program's mutex (fogscout/restart.py MUTEX_NAME); an installation by hand asks to close it.
CloseApplications=no

; 1.47 (user: "in allen Sprachen wie die anderen Programme"): as Fog Translate – the setup in seven languages, the
; terms in the one chosen (UTF-8 with BOM; de/en are the two halves of LICENSE, the others translations that name the
; English text as the one that applies)
[Languages]
Name: "de"; MessagesFile: "compiler:Languages\German.isl"; LicenseFile: "terms\terms_de.txt"
Name: "en"; MessagesFile: "compiler:Default.isl"; LicenseFile: "terms\terms_en.txt"
Name: "it"; MessagesFile: "compiler:Languages\Italian.isl"; LicenseFile: "terms\terms_it.txt"
Name: "ru"; MessagesFile: "compiler:Languages\Russian.isl"; LicenseFile: "terms\terms_ru.txt"
Name: "zh"; MessagesFile: "compiler:Languages\ChineseSimplified.isl"; LicenseFile: "terms\terms_zh.txt"
Name: "ja"; MessagesFile: "compiler:Languages\Japanese.isl"; LicenseFile: "terms\terms_ja.txt"
Name: "ko"; MessagesFile: "compiler:Languages\Korean.isl"; LicenseFile: "terms\terms_ko.txt"

; 1.33.2: no InstallDelete of {app}\_internal any more - Inno Setup does not bring deleted files back when the setup
; is aborted, and an update broken off midway (a file still in use) left a program without python312.dll. Every file
; of the new version replaces the old one; at worst unused files of an older version stay behind.

; 1.57.191: build-info.json is written last – the update check (fogscout/relupdate.py own_build) takes its build
; number as the installed one. Copied among the other files, an update broken off midway left the new number with
; the old libraries, and the program then thought itself up to date.
; 1.57.195: a folder outside Program Files is made by [Code] SecureFolder, not by the setup itself, so it was not in
; the uninstall log and stayed behind empty (locked for administrators). Logged here: the uninstaller removes it only
; when it is empty (after its own files, "retry later"), never anything in it.
[Dirs]
Name: "{app}"; Flags: uninsalwaysuninstall

[Files]
Source: "..\dist\FogScout\*"; DestDir: "{app}"; Excludes: "\_internal\build-info.json"; Flags: ignoreversion recursesubdirs createallsubdirs
Source: "..\dist\FogScout\_internal\build-info.json"; DestDir: "{app}\_internal"; Flags: ignoreversion skipifsourcedoesntexist

; 1.57.191: "FogScout.exe --install-tasks" runs from [Code] CurStepChanged(ssPostInstall) – before these entries, and
; there its exit code is seen: without the task the setup says so (FogScoutTasksFailed)
[Run]
; started through its task: elevated without a second Windows prompt, like every later start
Filename: "{sys}\schtasks.exe"; Parameters: "/run /tn ""{code:OwnTask}"""; Flags: runhidden nowait postinstall skipifsilent; Description: "{cm:LaunchProgram,Fog Scout}"; Check: TaskExists
; CR-015 (code review, H-4): installed with another administrator's account (UAC) there is no task (autostart only
; makes the shortcut for all users) - schtasks failed silently; the program is started as the signed-in user then
Filename: "{app}\FogScout.exe"; WorkingDir: "{app}"; Flags: nowait postinstall skipifsilent runasoriginaluser; Description: "{cm:LaunchProgram,Fog Scout}"; Check: NoTask
; 1.33: an update from the program (/update=1, relupdate.install_args) runs silently – start Fog Scout again
; 1.57.181: with /tray=1 through the autostart task (--tray) – the window was closed before the update as well
Filename: "{sys}\schtasks.exe"; Parameters: "/run /tn ""{code:OwnTask|auto}"""; Flags: runhidden nowait; Check: IsUpdateInTray
Filename: "{sys}\schtasks.exe"; Parameters: "/run /tn ""{code:OwnTask}"""; Flags: runhidden nowait; Check: IsUpdateWithTask
Filename: "{app}\FogScout.exe"; WorkingDir: "{app}"; Flags: nowait runasoriginaluser; Check: IsUpdateNoTask

[UninstallRun]
Filename: "{app}\FogScout.exe"; Parameters: "--remove-tasks"; WorkingDir: "{app}"; Flags: runhidden waituntilterminated; RunOnceId: "RemoveTasks"

; 1.34 (review S1): the program starts an update setup only from a copy in {app}\update (admins only, see
; fogscout/restart.py staged_setup). Removed with the program; only that folder, never the data folder.
[UninstallDelete]
Type: files; Name: "{app}\update\*"
Type: dirifempty; Name: "{app}\update"

[Code]
const
  MutexName = 'Local\FogScout.SingleInstance';   { fogscout/restart.py MUTEX_NAME }
  UpdateWaitMs = 60000;

  UninstallKey = 'Software\Microsoft\Windows\CurrentVersion\Uninstall\{6C1E2F4B-58A3-4D1C-9F0E-2B7A6D3C8E51}_is1';
  FogDriveFixed = 3;
  FogPersistentAcls = $8;
  { Administrators and SYSTEM: everything; Users: read and run. Names as SIDs - they are translated on Windows. }
  FolderRights = '/inheritance:r /grant:r *S-1-5-32-544:(OI)(CI)F *S-1-5-18:(OI)(CI)F *S-1-5-32-545:(OI)(CI)RX';

var
  Installed: Boolean;

function FogDriveType(lpRootPathName: String): Cardinal;
  external 'GetDriveTypeW@kernel32.dll stdcall';
function FogVolumeInformation(lpRootPathName, lpVolumeNameBuffer: String; nVolumeNameSize: DWORD;
  var lpVolumeSerialNumber, lpMaximumComponentLength, lpFileSystemFlags: DWORD;
  lpFileSystemNameBuffer: String; nFileSystemNameSize: DWORD): Integer;
  external 'GetVolumeInformationW@kernel32.dll stdcall';

{ ---- 1.57.158: a folder of the user's choice, locked before the program is copied into it ---- }

function CleanDir(Dir: String): String;
begin
  Result := RemoveBackslashUnlessRoot(ExpandFileName(Dir));
end;

function Below(Dir, Base: String): Boolean;
var
  D, B: String;
begin
  D := Uppercase(AddBackslash(CleanDir(Dir)));
  B := Uppercase(AddBackslash(CleanDir(Base)));
  Result := (Length(D) > Length(B)) and (Copy(D, 1, Length(B)) = B);
end;

{ Program Files: only administrators write there, nothing to lock }
function InProgramFiles(Dir: String): Boolean;
begin
  Result := Below(Dir, ExpandConstant('{commonpf}')) or Below(Dir, ExpandConstant('{commonpf32}'));
end;

{ the folder this setup installed to before (HKLM: written by administrators only) - an update }
function IsOwnFolder(Dir: String): Boolean;
var
  Prev: String;
begin
  Result := RegQueryStringValue(HKLM, UninstallKey, 'Inno Setup: App Path', Prev) and (Prev <> '') and
            (CompareText(CleanDir(Prev), CleanDir(Dir)) = 0) and DirExists(Dir);
end;

function HasAccessRights(Dir: String): Boolean;
var
  Root: String;
  Serial, MaxLen, Flags: DWORD;
begin
  Root := AddBackslash(ExtractFileDrive(Dir));
  Flags := 0;
  Result := False;
  if FogDriveType(Root) <> FogDriveFixed then
    Exit;
  if FogVolumeInformation(Root, '', 0, Serial, MaxLen, Flags, '', 0) = 0 then
    Exit;
  Result := (Flags and FogPersistentAcls) <> 0;
end;

function FogIsLink(Dir: String): Boolean;
var
  Rec: TFindRec;
begin
  Result := False;
  if FindFirst(Dir, Rec) then
  begin
    Result := (Rec.Attributes and FILE_ATTRIBUTE_REPARSE_POINT) <> 0;
    FindClose(Rec);
  end;
end;

function FogIsEmptyDir(Dir: String): Boolean;
var
  Rec: TFindRec;
begin
  Result := True;
  if FindFirst(AddBackslash(Dir) + '*', Rec) then
  begin
    try
      repeat
        if (Rec.Name <> '.') and (Rec.Name <> '..') then
          Result := False;
      until (not Result) or (not FindNext(Rec));
    finally
      FindClose(Rec);
    end;
  end;
end;

{ '' when the program may go to Dir, else the message for the user. Changes nothing. }
function FolderProblem(Dir: String): String;
begin
  Result := '';
  Dir := CleanDir(Dir);
  if InProgramFiles(Dir) then
    Exit;
  if (Length(Dir) <= 3) or (ExtractFileDrive(Dir) = '') then      { a drive itself, a path without one }
  begin
    Result := CustomMessage('FogScoutFolderEmpty');
    Exit;
  end;
  if not HasAccessRights(Dir) then
  begin
    Result := CustomMessage('FogScoutFolderDrive');
    Exit;
  end;
  if IsOwnFolder(Dir) then
    Exit;
  if DirExists(Dir) and (FogIsLink(Dir) or (not FogIsEmptyDir(Dir))) then
    Result := CustomMessage('FogScoutFolderEmpty');
end;

function Icacls(Params: String): Boolean;
var
  Code: Integer;
begin
  Result := Exec(ExpandConstant('{sys}\icacls.exe'), Params, '', SW_HIDE, ewWaitUntilTerminated, Code) and
            (Code = 0);
  Log('icacls ' + Params + ': ' + IntToStr(Code));
end;

{ Makes Dir a folder only administrators can write to, before any file goes there. '' when done. A new
  installation makes the folder itself (an empty one of the user's is removed first, with whatever rights it
  carried; CreateDir fails if somebody put one there in between); an update locks the folder it has again and
  lets every file in it take the folder's rights. }
function SecureFolder(Dir: String): String;
var
  Update: Boolean;
begin
  Result := '';
  Dir := CleanDir(Dir);
  if InProgramFiles(Dir) then
    Exit;
  Result := CustomMessage('FogScoutFolderRights');
  Update := IsOwnFolder(Dir);
  if not Update then
  begin
    if DirExists(Dir) and (not RemoveDir(Dir)) then
      Exit;
    if (not ForceDirectories(ExtractFileDir(Dir))) or (not CreateDir(Dir)) then
      Exit;
  end;
  if not Icacls('"' + Dir + '" /setowner *S-1-5-32-544') then
    Exit;
  if not Icacls('"' + Dir + '" ' + FolderRights) then
    Exit;
  if Update then
    Icacls('"' + AddBackslash(Dir) + '*" /reset /T /C /Q');    { a file in use stays as it is }
  Result := '';
end;

function NextButtonClick(CurPageID: Integer): Boolean;
var
  Problem: String;
begin
  Result := True;
  { a silent setup clicks through the pages too: no message box there (MsgBox is never suppressed, the
    setup would wait for ever) - PrepareToInstall refuses the folder }
  if (CurPageID = wpSelectDir) and (not WizardSilent) then
  begin
    Problem := FolderProblem(WizardDirValue);
    if Problem <> '' then
    begin
      MsgBox(Problem, mbError, MB_OK);
      Result := False;
    end;
  end;
end;

{ also runs for a silent setup and for /DIR= }
function PrepareToInstall(var NeedsRestart: Boolean): String;
begin
  Result := FolderProblem(WizardDirValue);
  if Result = '' then
    Result := SecureFolder(WizardDirValue);
end;

function IsUpdate: Boolean;
begin
  Result := ExpandConstant('{param:update|0}') = '1';
end;

{ 1.57.191: each account has its own tasks (fogscout/autostart.py task_name, USER_SEP) – "Fog Scout - <account>" and,
  with Param 'auto', "Fog Scout (Autostart) - <account>"; until 1.57.190 one pair for the whole PC (LegacyTask) }
function LegacyTask(Param: String): String;
begin
  if Param = 'auto' then
    Result := 'Fog Scout (Autostart)'
  else
    Result := 'Fog Scout';
end;

function OwnTask(Param: String): String;
begin
  Result := LegacyTask(Param);
  if GetUserNameString <> '' then
    Result := Result + ' - ' + GetUserNameString;
end;

function TaskThere(Name: String): Boolean;
var
  Code: Integer;
begin
  Result := Exec(ExpandConstant('{sys}\schtasks.exe'), '/query /tn "' + Name + '"', '', SW_HIDE,
                 ewWaitUntilTerminated, Code) and (Code = 0);
end;

{ CR-015 (code review, H-4): the task "Fog Scout" is there (made by --install-tasks for the signed-in user; not
  when another administrator's account installed) }
function TaskExists: Boolean;
begin
  Result := TaskThere(OwnTask(''));
end;

function NoTask: Boolean;
begin
  Result := not TaskExists;
end;

{ 1.57.181: Fog Scout was in the notification area and its autostart task (--tray) is there }
function IsUpdateInTray: Boolean;
begin
  Result := IsUpdate and (ExpandConstant('{param:tray|0}') = '1') and TaskThere(OwnTask('auto'));
end;

function IsUpdateWithTask: Boolean;
begin
  Result := IsUpdate and TaskExists and (not IsUpdateInTray);
end;

function IsUpdateNoTask: Boolean;
begin
  Result := IsUpdate and (not TaskExists) and (not IsUpdateInTray);
end;

{ 1.33.2: wait for Fog Scout to end - an update from the program quits it right after starting this setup; by hand
  the user is asked to close it (Retry/Cancel) }
function WaitForProgram(Interactive: Boolean): Boolean;
var
  Waited: Integer;
begin
  Waited := 0;
  while CheckForMutexes(MutexName) do
  begin
    if Interactive then
    begin
      if MsgBox(CustomMessage('FogScoutRunning'), mbError, MB_RETRYCANCEL) <> IDRETRY then
      begin
        Result := False;
        Exit;
      end;
    end
    else
    begin
      if Waited >= UpdateWaitMs then
      begin
        Result := False;
        Exit;
      end;
      Sleep(250);
      Waited := Waited + 250;
    end;
  end;
  Result := True;
end;

function InitializeSetup(): Boolean;
begin
  Installed := False;
  Result := WaitForProgram((not IsUpdate) and (not WizardSilent));
end;

function InitializeUninstall(): Boolean;
begin
  Result := WaitForProgram(not UninstallSilent);
end;

{ 1.57.191: <program folder>\update – where the program starts an update setup from (fogscout/restart.py
  staged_setup) – made for every installation and locked like the program folder (SecureFolder): owner
  Administrators, nothing inherited, only they and SYSTEM write. A link there is removed, never followed; a folder
  that cannot be locked does not stay (fogscout/paths.app_update_dir then keeps to the old way through UAC). }
procedure SecureUpdateFolder;
var
  Dir: String;
begin
  Dir := ExpandConstant('{app}\update');
  if FogIsLink(Dir) then
    RemoveDir(Dir);
  if (not DirExists(Dir)) and (not CreateDir(Dir)) then
    Exit;
  if FogIsLink(Dir) or (not Icacls('"' + Dir + '" /setowner *S-1-5-32-544')) or
     (not Icacls('"' + Dir + '" ' + FolderRights)) then
  begin
    Log('update folder not locked');
    { an update runs from this folder (and logs there) – its own files stay; a new installation removes it }
    if (not IsUpdate) and (not FogIsLink(Dir)) then
      DelTree(Dir, True, True, True);
  end;
end;

{ 1.57.191 (was a [Run] entry): tasks and shortcuts; its exit code tells whether the task could be made. Without it
  autostart.install leaves shortcuts straight to the .exe – the user hears why Windows asks at each start. }
procedure InstallTasks;
var
  Code: Integer;
begin
  WizardForm.StatusLabel.Caption := CustomMessage('FogScoutTasks');
  if Exec(ExpandConstant('{app}\FogScout.exe'), '--install-tasks', ExpandConstant('{app}'), SW_HIDE,
          ewWaitUntilTerminated, Code) and (Code = 0) then
    Exit;
  Log('--install-tasks: ' + IntToStr(Code));
  if not WizardSilent then
    MsgBox(CustomMessage('FogScoutTasksFailed'), mbError, MB_OK);
end;

procedure CurStepChanged(CurStep: TSetupStep);
begin
  if CurStep = ssPostInstall then
  begin
    SecureUpdateFolder;
    InstallTasks;
    Installed := True;
  end;
end;

{ 1.33.2 (M-6): an update that did not finish starts Fog Scout again anyway - nothing was deleted beforehand, the
  program that was there still runs }
procedure DeinitializeSetup();
var
  Code: Integer;
begin
  if IsUpdate and (not Installed) then
  begin
    { the program that is still there may carry the shared task names of before 1.57.191 }
    if IsUpdateInTray then
      Exec(ExpandConstant('{sys}\schtasks.exe'), '/run /tn "' + OwnTask('auto') + '"', '', SW_HIDE, ewNoWait, Code)
    else if TaskExists then
      Exec(ExpandConstant('{sys}\schtasks.exe'), '/run /tn "' + OwnTask('') + '"', '', SW_HIDE, ewNoWait, Code)
    else if (ExpandConstant('{param:tray|0}') = '1') and TaskThere(LegacyTask('auto')) then
      Exec(ExpandConstant('{sys}\schtasks.exe'), '/run /tn "' + LegacyTask('auto') + '"', '', SW_HIDE, ewNoWait, Code)
    else if TaskThere(LegacyTask('')) then
      Exec(ExpandConstant('{sys}\schtasks.exe'), '/run /tn "' + LegacyTask('') + '"', '', SW_HIDE, ewNoWait, Code)
    else
      ExecAsOriginalUser(ExpandConstant('{app}\FogScout.exe'), '', ExpandConstant('{app}'), SW_SHOWNORMAL,
                         ewNoWait, Code);
  end;
end;

[CustomMessages]
de.FogScoutRunning=Fog Scout läuft noch. Bitte beenden (Infobereich: Rechtsklick auf das Symbol, dann Beenden) und danach Wiederholen wählen.
en.FogScoutRunning=Fog Scout is still running. Please close it (notification area: right-click the icon, then Exit) and choose Retry.
it.FogScoutRunning=Fog Scout è ancora in esecuzione. Chiudilo (area di notifica: clic destro sull'icona, poi Esci) e scegli Riprova.
ru.FogScoutRunning=Fog Scout всё ещё запущен. Закройте его (область уведомлений: правый щелчок по значку, затем «Выход») и нажмите «Повтор».
zh.FogScoutRunning=Fog Scout 仍在运行。请先关闭它（通知区域：右键单击图标，然后选择“退出”），再选择“重试”。
ja.FogScoutRunning=Fog Scout がまだ実行中です。終了してから（通知領域でアイコンを右クリックし「終了」）、「再試行」を選んでください。
ko.FogScoutRunning=Fog Scout가 아직 실행 중입니다. 종료한 뒤(알림 영역에서 아이콘을 마우스 오른쪽 버튼으로 클릭한 다음 '종료') '다시 시도'를 선택하세요.
de.FogScoutFolderEmpty=Ausserhalb von „Programme“ braucht Fog Scout einen eigenen, leeren Ordner (kein Laufwerk selbst, keine Verknüpfung). Bitte einen neuen Ordner wählen.
en.FogScoutFolderEmpty=Outside Program Files Fog Scout needs an empty folder of its own (not a drive itself, not a link). Please choose a new folder.
it.FogScoutFolderEmpty=Fuori da Programmi Fog Scout ha bisogno di una cartella propria e vuota (non un'unità, non un collegamento). Scegli una cartella nuova.
ru.FogScoutFolderEmpty=Вне Program Files Fog Scout нужна собственная пустая папка (не сам диск и не ссылка). Выберите новую папку.
zh.FogScoutFolderEmpty=在 Program Files 之外，Fog Scout 需要一个自己的空文件夹（不能是驱动器本身，也不能是链接）。请选择一个新文件夹。
ja.FogScoutFolderEmpty=Program Files 以外では、Fog Scout 専用の空のフォルダーが必要です（ドライブそのものやリンクは不可）。新しいフォルダーを選んでください。
ko.FogScoutFolderEmpty=Program Files 밖에서는 Fog Scout 전용의 빈 폴더가 필요합니다(드라이브 자체나 링크는 안 됨). 새 폴더를 선택하세요.
de.FogScoutFolderDrive=Dieses Laufwerk kennt keine Zugriffsrechte oder ist nicht fest eingebaut (z. B. exFAT, USB- oder Netzlaufwerk). Fog Scout läuft mit Administratorrechten und braucht einen Ordner auf einem fest eingebauten NTFS-Laufwerk.
en.FogScoutFolderDrive=This drive has no access rights or is not a fixed drive (e.g. exFAT, a USB or network drive). Fog Scout runs with administrator rights and needs a folder on a fixed NTFS drive.
it.FogScoutFolderDrive=Questa unità non gestisce i diritti di accesso o non è fissa (ad es. exFAT, unità USB o di rete). Fog Scout viene eseguito con diritti di amministratore e ha bisogno di una cartella su un'unità NTFS fissa.
ru.FogScoutFolderDrive=Этот диск не поддерживает права доступа или не является встроенным (например, exFAT, USB- или сетевой диск). Fog Scout работает с правами администратора, и ему нужна папка на встроенном диске NTFS.
zh.FogScoutFolderDrive=此驱动器不支持访问权限，或不是固定驱动器（例如 exFAT、U 盘或网络驱动器）。Fog Scout 以管理员权限运行，需要位于固定 NTFS 驱动器上的文件夹。
ja.FogScoutFolderDrive=このドライブはアクセス権に対応していないか、固定ドライブではありません（exFAT、USB ドライブ、ネットワーク ドライブなど）。Fog Scout は管理者権限で動作するため、固定の NTFS ドライブ上のフォルダーが必要です。
ko.FogScoutFolderDrive=이 드라이브는 액세스 권한을 지원하지 않거나 고정 드라이브가 아닙니다(예: exFAT, USB 또는 네트워크 드라이브). Fog Scout는 관리자 권한으로 실행되므로 고정 NTFS 드라이브의 폴더가 필요합니다.
de.FogScoutFolderRights=Der Ordner liess sich nicht absichern (Schreiben nur für Administratoren). Bitte einen anderen Ordner wählen.
en.FogScoutFolderRights=The folder could not be locked (writing for administrators only). Please choose another folder.
it.FogScoutFolderRights=Non è stato possibile proteggere la cartella (scrittura solo per gli amministratori). Scegli un'altra cartella.
ru.FogScoutFolderRights=Не удалось защитить папку (запись только для администраторов). Выберите другую папку.
zh.FogScoutFolderRights=无法保护该文件夹（仅管理员可写入）。请选择其他文件夹。
ja.FogScoutFolderRights=フォルダーを保護できませんでした（書き込みは管理者のみ）。別のフォルダーを選んでください。
ko.FogScoutFolderRights=폴더를 보호할 수 없습니다(관리자만 쓰기 가능). 다른 폴더를 선택하세요.
de.FogScoutTasks=Fog Scout: Aufgabenplanung und Verknüpfungen …
en.FogScoutTasks=Fog Scout: Task Scheduler and shortcuts …
it.FogScoutTasks=Fog Scout: Utilità di pianificazione e collegamenti …
ru.FogScoutTasks=Fog Scout: планировщик заданий и ярлыки …
zh.FogScoutTasks=Fog Scout：任务计划程序和快捷方式 …
ja.FogScoutTasks=Fog Scout: タスク スケジューラとショートカット …
ko.FogScoutTasks=Fog Scout: 작업 스케줄러와 바로 가기 …
de.FogScoutTasksFailed=Die Aufgabe in der Aufgabenplanung liess sich nicht anlegen. Fog Scout ist installiert, die Verknüpfungen starten es direkt – Windows fragt dann bei jedem Start nach Administratorrechten. Abhilfe: das Setup erneut ausführen.
en.FogScoutTasksFailed=The task in Task Scheduler could not be created. Fog Scout is installed and its shortcuts start it directly – Windows then asks for administrator rights at every start. To fix it, run the setup again.
it.FogScoutTasksFailed=Non è stato possibile creare l'attività nell'Utilità di pianificazione. Fog Scout è installato e i collegamenti lo avviano direttamente: Windows chiederà i diritti di amministratore a ogni avvio. Per risolvere, esegui di nuovo il setup.
ru.FogScoutTasksFailed=Не удалось создать задание в планировщике заданий. Fog Scout установлен, ярлыки запускают его напрямую — Windows будет запрашивать права администратора при каждом запуске. Чтобы исправить это, запустите установку ещё раз.
zh.FogScoutTasksFailed=无法在任务计划程序中创建任务。Fog Scout 已安装，快捷方式会直接启动它——此后每次启动时 Windows 都会请求管理员权限。要解决此问题，请重新运行安装程序。
ja.FogScoutTasksFailed=タスク スケジューラにタスクを作成できませんでした。Fog Scout はインストールされており、ショートカットから直接起動します。その場合、起動のたびに Windows が管理者権限を求めます。解決するには、セットアップをもう一度実行してください。
ko.FogScoutTasksFailed=작업 스케줄러에 작업을 만들 수 없습니다. Fog Scout는 설치되었고 바로 가기가 프로그램을 직접 시작합니다. 이 경우 시작할 때마다 Windows가 관리자 권한을 요청합니다. 해결하려면 설치 프로그램을 다시 실행하세요.

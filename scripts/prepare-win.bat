@echo OFF
REM ClauGram - build all third-party dependencies on Windows (x64, Qt 6).
REM Run once before scripts\build-win.bat. Takes hours and ~26 GB.
REM Usage:  scripts\prepare-win.bat [debug|release]   (default: debug)
REM   debug   - Debug libraries only: enough for development builds.
REM   release - Debug AND Release libraries: required for production builds
REM             (scripts\build-win.bat Release) and the installer.
REM Completed stages are cached, so re-running resumes where it stopped.

setlocal

set "MODE=%~1"
if "%MODE%"=="" set "MODE=debug"
set "SKIP=skip-release"
if /I "%MODE%"=="release" set "SKIP="
if /I not "%MODE%"=="debug" if /I not "%MODE%"=="release" (
  echo [ClauGram] Unknown mode "%MODE%". Use debug or release.
  exit /b 1
)

for %%I in ("%~dp0..\..") do set "BUILD_PATH=%%~fI"

set "VCVARS=C:\Program Files\Microsoft Visual Studio\2022\Community\VC\Auxiliary\Build\vcvars64.bat"
if not exist "%VCVARS%" (
  echo [ClauGram] Visual Studio 2022 not found at:
  echo    %VCVARS%
  exit /b 1
)

call "%VCVARS%" -vcvars_ver=14.44
if %errorlevel% neq 0 (
  echo [ClauGram] FAILED to initialize the VS 2022 environment.
  exit /b 1
)

REM prepare.py clones ~30 repositories. A stalled HTTPS transfer otherwise hangs
REM forever, since git has no timeout on a dead socket. Abort instead when
REM throughput stays under 1 KB/s for 60s, and never block on a credential prompt.
set GIT_HTTP_LOW_SPEED_LIMIT=1000
set GIT_HTTP_LOW_SPEED_TIME=60
set GIT_TERMINAL_PROMPT=0

REM PowerShell 7 puts its own module paths into PSModulePath, and Windows
REM PowerShell 5.1 - which prepare.py calls as "powershell" - then loads the
REM incompatible 7.x Microsoft.PowerShell.Utility and loses Get-FileHash. The
REM opus stage verifies its download with that cmdlet and fails. Clearing the
REM variable makes 5.1 fall back to its built-in default module paths.
set "PSModulePath="

REM Launched from Git Bash, PATH carries Unix find/sort ahead of the Windows
REM ones, and libwebp's Makefile.vc detects the architecture with Windows
REM find.exe ("find: 'x86': No such file"). Put System32 first.
set "PATH=%SystemRoot%\System32;%PATH%"

echo [ClauGram] Platform=%Platform%
echo [ClauGram] BuildPath=%BUILD_PATH%
echo [ClauGram] prepare start %DATE% %TIME%

cd /d "%BUILD_PATH%"
if %errorlevel% neq 0 exit /b 1

REM Since tdesktop v7.5 Qt 6 is the only option (qt_version.py), so the old
REM "qt6" switch is gone; prepare.py would silently ignore it anyway.
REM "skip-release" - Debug-only dependencies (debug mode); much faster.
REM "silent"       - REQUIRED non-interactively: otherwise a stale stage asks
REM                  "(r)ebuild, rebuild (a)ll, (s)kip, (p)rint, (q)uit?" and
REM                  blocks forever in msvcrt.getch(), which reads the console
REM                  directly and ignores redirected stdin.
echo [ClauGram] Mode=%MODE%
call "%~dp0..\Telegram\build\prepare\win.bat" %SKIP% silent
set RESULT=%errorlevel%

echo [ClauGram] prepare finished %DATE% %TIME% exit=%RESULT%
if %RESULT% neq 0 (
  echo [ClauGram] If this failed in the libvpx stage with exit code -1073741819,
  echo [ClauGram] see the NASM 3.02 section in docs\BUILDING-CLAUGRAM.md.
)
exit /b %RESULT%

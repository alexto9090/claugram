@echo OFF
REM ClauGram - build the Windows installer from an already built ClauGram.exe.
REM Usage:  scripts\make-installer.bat [Debug|Release]      (default: Release)
REM Build the exe first with scripts\build-win.bat <same config>.
REM Output: out\installer\ClauGram-Setup-<version>-x64-<config>.exe

setlocal

set "CONFIG=%~1"
if "%CONFIG%"=="" set "CONFIG=Release"

for %%I in ("%~dp0..") do set "REPO_DIR=%%~fI"
set "SOURCE_DIR=%REPO_DIR%\out\%CONFIG%"
set "OUTPUT_DIR=%REPO_DIR%\out\installer"

set "ISCC=%LOCALAPPDATA%\Programs\Inno Setup 6\ISCC.exe"
if not exist "%ISCC%" set "ISCC=%ProgramFiles(x86)%\Inno Setup 6\ISCC.exe"
if not exist "%ISCC%" (
  echo [ClauGram] Inno Setup 6 not found. Install it with:
  echo    winget install --id JRSoftware.InnoSetup -e --scope user
  exit /b 1
)

if not exist "%SOURCE_DIR%\ClauGram.exe" (
  echo [ClauGram] %SOURCE_DIR%\ClauGram.exe not found.
  echo Build it first:  scripts\build-win.bat %CONFIG%
  exit /b 1
)

REM Version comes from the single source of truth in the code, so the
REM installer can never disagree with the About box.
for /f "tokens=2 delims==;" %%V in ('findstr /c:"kVersionStr =" "%REPO_DIR%\Telegram\SourceFiles\claugram\core\claugram_version.h"') do set "RAW=%%~V"
set "RAW=%RAW: =%"
set "RAW=%RAW:"=%"
if "%RAW%"=="" (
  echo [ClauGram] Could not read kVersionStr from claugram_version.h
  exit /b 1
)
REM Numeric part only (0.1.0-dev -> 0.1.0) for the PE version resource.
for /f "tokens=1 delims=-" %%N in ("%RAW%") do set "NUMERIC=%%N"

echo [ClauGram] Version:  %RAW% (%NUMERIC%.0)
echo [ClauGram] Config:   %CONFIG%
if /I "%CONFIG%"=="Debug" (
  echo [ClauGram] WARNING: Debug installer - unoptimized, debug heap and
  echo [ClauGram]          asserts. For internal testing only, never for daily use.
)
echo [ClauGram] Source:   %SOURCE_DIR%\ClauGram.exe

"%ISCC%" /Q ^
  "/DMyAppVersion=%RAW%" ^
  "/DMyAppVersionNumeric=%NUMERIC%.0" ^
  "/DMyBuildConfig=%CONFIG%" ^
  "/DSourceDir=%SOURCE_DIR%" ^
  "/DOutputDir=%OUTPUT_DIR%" ^
  "%REPO_DIR%\scripts\installer\claugram.iss"
set RESULT=%errorlevel%
if %RESULT% neq 0 (
  echo [ClauGram] INSTALLER FAILED exit=%RESULT%
  exit /b %RESULT%
)
echo [ClauGram] INSTALLER ok: %OUTPUT_DIR%
dir /b "%OUTPUT_DIR%\ClauGram-Setup-%RAW%-x64-%CONFIG%.exe"
exit /b 0

@echo OFF
REM ClauGram - configure and build on Windows (x64, Qt 6).
REM Usage:  scripts\build-win.bat [Debug|Release]      (default: Debug)
REM
REM Toolchain note: cmake/run_cmake.py passes "-T v143" for x64, and MSVC 14.44
REM (the v143 family) ships with Visual Studio 2022, not 2026. See
REM docs/BUILDING-CLAUGRAM.md for the full explanation.

setlocal

set "CONFIG=%~1"
if "%CONFIG%"=="" set "CONFIG=Debug"

for %%I in ("%~dp0..") do set "REPO_DIR=%%~fI"
for %%I in ("%~dp0..\..") do set "BUILD_PATH=%%~fI"

set "VCVARS=C:\Program Files\Microsoft Visual Studio\2022\Community\VC\Auxiliary\Build\vcvars64.bat"
if not exist "%VCVARS%" (
  echo [ClauGram] Visual Studio 2022 not found at:
  echo    %VCVARS%
  echo Install VS 2022 with the MSVC v143 toolset, or edit VCVARS in this script.
  exit /b 1
)

call "%VCVARS%" -vcvars_ver=14.44
if %errorlevel% neq 0 (
  echo [ClauGram] FAILED to initialize the VS 2022 environment.
  exit /b 1
)

REM CMake picks the newest installed Visual Studio by default. Pin the
REM generator so a future CMake that understands VS 2026 cannot silently
REM switch and then fail to find the v143 toolset. Set via the environment,
REM not -G: passing -G to configure.bat disables its own -Ax64 / -T v143.
set "CMAKE_GENERATOR=Visual Studio 17 2022"

REM API credentials, lowest priority first:
REM   1. Upstream's public TEST-ONLY pair (docs/api_credentials.md). Heavily
REM      rate limited by Telegram - fine for development, never for release.
REM   2. claugram-credentials.bat placed NEXT TO the repository (outside it,
REM      so it can never be committed). See scripts/claugram-credentials.example.bat
REM   3. CLAUGRAM_API_ID / CLAUGRAM_API_HASH already set in the environment.
set "API_ID=17349"
set "API_HASH=344583e45741c457fe1862106095a5eb"
set "API_SOURCE=upstream TEST credentials (rate limited)"

if exist "%BUILD_PATH%\claugram-credentials.bat" call "%BUILD_PATH%\claugram-credentials.bat"

if defined CLAUGRAM_API_ID (
  set "API_ID=%CLAUGRAM_API_ID%"
  set "API_HASH=%CLAUGRAM_API_HASH%"
  set "API_SOURCE=your own credentials"
)

echo [ClauGram] Repository: %REPO_DIR%
echo [ClauGram] Config:     %CONFIG%
echo [ClauGram] API:        %API_SOURCE%
echo [ClauGram] CONFIGURE start %DATE% %TIME%

cd /d "%REPO_DIR%\Telegram"
if %errorlevel% neq 0 exit /b 1

REM Call by explicit path: some environments set
REM NoDefaultCurrentDirectoryInExePath=1, which stops cmd from resolving a bare
REM "configure.bat" from the working directory ("not recognized").
REM DESKTOP_APP_DISABLE_AUTOUPDATE is already ON by default for builds from
REM source (upstream only enables the updater for its own special targets), but
REM it is passed explicitly so a change in that default cannot silently ship an
REM updater that verifies packages against Telegram's signing key.
call ".\configure.bat" x64 qt6 ^
  -D TDESKTOP_API_ID=%API_ID% ^
  -D TDESKTOP_API_HASH=%API_HASH% ^
  -D DESKTOP_APP_DISABLE_AUTOUPDATE=ON
if %errorlevel% neq 0 (
  echo [ClauGram] CONFIGURE FAILED
  exit /b 1
)
echo [ClauGram] CONFIGURE ok %DATE% %TIME%

echo [ClauGram] BUILD start %DATE% %TIME%
cmake --build "%REPO_DIR%\out" --config %CONFIG% --target Telegram --parallel
set RESULT=%errorlevel%
echo [ClauGram] BUILD finished %DATE% %TIME% exit=%RESULT%
exit /b %RESULT%

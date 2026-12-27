# Building ClauGram

ClauGram builds exactly like upstream Telegram Desktop, with the deltas below.
Read upstream's docs first: [Windows](building-win.md) · [macOS](building-mac.md) ·
[Linux](building-linux.md).

## Deltas vs upstream

1. **No Qt 5 / Windows 7 32-bit configuration.** ClauGram targets the Qt 6 build
   only (`configure.bat x64` / arm64). Windows 10 1809+ and Windows 11.
   The upstream `-vcvars_ver=14.44` Win7-compat pin is unnecessary for ClauGram —
   but keep it while `Telegram/build` scripts still apply it, to stay
   byte-compatible with upstream's build layout.
2. **Toolchain (Windows) — verified 2026-07-31.** Upstream's docs say "build in
   Visual Studio 2026", but the compiler that upstream actually tests x64 with is
   **MSVC 14.44**: `.github/workflows/win.yml` pins `toolset: 14.44` for every
   non-ARM64 job. Two consequences:

   - **VS 2026 alone is not enough.** Its default toolset is v145 (MSVC 14.51) and
     it does not ship 14.44. `vcvars64.bat -vcvars_ver=14.44` from a VS 2026
     install fails with *"Toolset directory for version '14.44' was not found."*
   - **A v143-family toolset is required**, not merely preferred: in
     `Telegram/build/prepare/prepare.py` the `lzma` stage leaves `ToolsetProp`
     empty for `win64` (it only forces `PlatformToolset=v145` for `winarm`), so
     `msbuild LzmaLib.sln` builds with the solution's own v143 toolset.

   **MSVC 14.44 ships with Visual Studio 2022 17.14.** A side-by-side
   VS 2022 17.14 + VS 2026 install covers everything: use the VS 2022 x64
   environment to build (verified compiler: `19.44.35222`), and keep VS 2026 for
   the `.slnx` solution in the IDE. Windows SDK 10.0.26100.0 is required and is
   shared between both installs.

   Moving ClauGram to v145 (dropping the v143 requirement entirely) is a
   deliberate future change tracked with the Windows 7 legacy removal — not
   something to do accidentally by opening the wrong command prompt.
3. **API credentials — they never live in the repository.** They are CMake
   arguments (`-D TDESKTOP_API_ID=... -D TDESKTOP_API_HASH=...`) resolved at
   configure time. `scripts/build-win.bat` looks for them in this order:

   1. Upstream's public **test** pair — the default. Heavily rate-limited by
      Telegram: fine for development, never for anything you distribute.
   2. **`claugram-credentials.bat` placed next to the repository** — one
      directory above it, alongside `Libraries/`:

      ```
      <BuildPath>/claugram-credentials.bat   <- your values
      <BuildPath>/tdesktop/                  <- the repository
      <BuildPath>/Libraries/
      ```

      That path is outside the git working tree, so the file cannot be
      committed by accident. Copy
      `scripts/claugram-credentials.example.bat` there and fill it in.
   3. `CLAUGRAM_API_ID` / `CLAUGRAM_API_HASH` already set in the environment,
      which is what CI uses (from encrypted secrets).

   The build prints which source it used. Get your own pair at
   [my.telegram.org](https://my.telegram.org) → *API development tools*; one
   pair per phone number. Telegram answers `API_ID_PUBLISHED_FLOOD` to every
   user of a client whose credentials leaked publicly — that is why
   `.github/workflows/claugram-guard.yml` fails any PR containing them.

   Changing credentials requires re-running configure (they are baked into the
   binary); `scripts/build-win.bat` always does.
4. **Directory layout**: same as upstream — the repo must sit next to the
   `Libraries/` tree produced by `Telegram/build/prepare/`:

   ```
   <BuildPath>/
     tdesktop/          # this repo
     Libraries/         # built by prepare scripts
   ```

5. **ClauGram sources**: everything new is under
   `Telegram/SourceFiles/claugram/`. Until the module is registered in
   `Telegram/CMakeLists.txt` (tracked in docs/PATCHES.md "Planned hooks"), the
   fork builds byte-identical to upstream.

## Quick start (Windows, x64)

`BuildPath` is the **parent** of the repository directory — `prepare.py` chdirs to
`<repo>/../..` and creates `BuildPath\Libraries\win64` and `BuildPath\ThirdParty`
itself. Expect ~50 GB and several hours for a cold dependency build.

Two helper scripts wrap everything below — they set up the VS 2022 environment,
pin the CMake generator, resolve credentials and pass the required arguments:

```bat
scripts\prepare-win.bat        REM dependencies, once, hours, ~26 GB
scripts\build-win.bat          REM configure + build (Debug by default)
```

The rest of this section explains what they do, for when you need to deviate.

Initialize the **VS 2022** x64 environment (not VS 2026 — see delta 2 above):

```bat
call "C:\Program Files\Microsoft Visual Studio\2022\Community\VC\Auxiliary\Build\vcvars64.bat" -vcvars_ver=14.44
```

Then, from `BuildPath`:

```bat
git clone --recursive https://github.com/alexto9090/claugram.git tdesktop
tdesktop\Telegram\build\prepare\win.bat skip-release silent qt6
```

- **`qt6` is required.** Without it `Telegram/build/qt_version.py` selects
  Qt **5.15.19** for x64; with it you get Qt **6.11.1**, which is what ClauGram
  targets. (Upstream keeps the Qt 5 path alive only for the legacy 32-bit
  Windows 7 build, which ClauGram does not ship.)
- `skip-release` builds dependencies in Debug only — much faster, and enough for
  development. Re-run without it when you need to produce Release artifacts.
- **`silent` is mandatory for any non-interactive run** (CI, background shells,
  agents). When a stage's cache key is stale, `prepare.py` prints
  `(r)ebuild, rebuild (a)ll, (s)kip, (p)rint, (q)uit?:` and waits on
  `msvcrt.getch()`. That reads the console directly, so it ignores redirected
  stdin and blocks **forever** with no output and no error — the build simply
  stops mid-run, looking like a very slow stage. `silent` sets `rebuildStale`
  and auto-answers "rebuild". Upstream's own CI always passes it
  (`.github/workflows/win.yml`). When automating, also add a stall detector on
  the log's modification time; a hung `getch()` produces no failure to detect.

Then configure and build:

```bat
cd tdesktop\Telegram
configure.bat x64 -D TDESKTOP_API_ID=YOUR_ID -D TDESKTOP_API_HASH=YOUR_HASH
cmake --build ..\out --config Debug --target Telegram
```

`prepare.py` requires the `Platform` environment variable, which `vcvars64.bat`
sets — running it outside a Native Tools environment fails immediately.

Note: if the checkout was made with `--filter=blob:none` (partial clone) rather
than `--recursive`, run `git submodule update --init --recursive` before building.

## Known upstream breakages

### NASM 3.02 crashes on `-gcv8` (breaks the libvpx stage) — found 2026-07-31

`prepare.py` stage 21/32 (`Libraries/libvpx`) fails with:

```
error MSB8066: Custom build for '...vp9_dct_sse2.asm;...' exited with code -1073741819
make[1]: *** [vpx.sln.mk:21: Debug_x64] Error 1
```

`-1073741819` is `0xC0000005` — an access violation. The crashing tool is
**nasm**, which msys2 now ships at version **3.02** (built 2026-07-04).

The failure is deterministic and depends on one flag. libvpx assembles the same
sources twice:

- Release: `nasm -Xvc -f win64 …` → succeeds
- Debug: `nasm -Xvc -gcv8 -f win64 …` → crashes

`-gcv8` emits CodeView debug info, so only the Debug configuration dies — which
is why the log shows "Build succeeded" from the Release half right before make
reports the error. Reproduce it directly:

```bat
cd Libraries\win64\libvpx
nasm -Xvc -gcv8 -f win64 -I"." "vp8\common\x86\dequantize_mmx.asm" -o test.obj
```

NASM **2.16.03** handles the same command fine, so this is a 3.x regression.
msys2 offers no older nasm package (every repo is at 3.02-1), so pin the
assembler by hand:

1. Download the official [NASM 2.16.03 win64 build](https://www.nasm.us/pub/nasm/releasebuilds/2.16.03/win64/nasm-2.16.03-win64.zip).
2. Back up `ThirdParty\msys64\ucrt64\bin\nasm.exe` (`mingw64` before tdesktop
   v7.5) and replace it with the 2.16.03 binary.
3. Re-run `scripts\prepare-win.bat` — completed stages are cached and skipped,
   so it resumes at libvpx.

Do this **before** the first `prepare` run to avoid the failure entirely.
Note that nasm is also used by FFmpeg and other stages, so pinning the
assembler — rather than patching libvpx's generated `.vcxproj` — is the fix that
protects the whole dependency tree.

**TODO (CI, task M5):** the Windows workflow must pin nasm the same way; a fresh
runner would otherwise install msys2's 3.02 and hit this. Remove this workaround
once msys2 ships a fixed nasm 3.x.

### Upgrading to tdesktop v7.5 (from v7.0) — found 2026-12-27

Moving the base from v7.0.6 to v7.5.4 rebuilds every dependency (Qt 6.12.1,
OpenSSL 3.5.10, FFmpeg 8.1, a Rust stage). Prepare it in a **separate build
path** (a `git worktree` with its own `Libraries/` and a copy of
`ThirdParty/`), so the working build stays usable until the new one is
verified. Four environment problems came up, all fixed or documented here:

1. **jom vanishes.** v7.5 re-runs the `jom` stage, whose download from
   `master.qt.io` can extract nothing; the script does not check, and the
   OpenSSL stage then fails with `'jom' is not recognized`. Copy
   `ThirdParty\jom\` (jom 1.1.3) from a working tree and re-run.
2. **NASM 3.02 again.** v7.5 reinstalls MSYS2 and its nasm 3.02, now in
   `ucrt64\bin`. Pin 2.16.03 there before the libvpx stage (section above).
3. **`Get-FileHash` missing.** With PowerShell 7 installed, `PSModulePath`
   makes Windows PowerShell 5.1 load the 7.x Utility module; the opus stage
   checks its download hash with that cmdlet and fails.
   `scripts/prepare-win.bat` now clears the variable.
4. **Unix `find` shadows Windows `find.exe`** when launched from Git Bash;
   libvpx/libwebp `Makefile.vc` fails with `find: 'x86': No such file`.
   `scripts/prepare-win.bat` now puts System32 first in PATH.

Two harmless messages also appear: `'vswhere.exe' is not recognized` from
vcvars64, and `'-x' is not recognized` from OpenSSL's perlasm feature probe
(it falls back to generic code for three AVX-512 IFMA routines).

v7.5 also dropped the `qt6` switch from both `prepare.py` and `run_cmake.py`;
the latter forwards unknown arguments to cmake as a source path, so our
scripts no longer pass it. Build output now includes
`modules\x64\TelegramWidgetHelper.exe`, the sandboxed HTML widget process,
which the installer must ship (see `docs/PATCHES.md`).

## CMake presets

A `CMakePresets.json` is planned but intentionally not committed yet: upstream's
`configure.py` drives CMake with generated options, and an unvalidated presets file
is worse than none. It lands together with the first verified CI build.

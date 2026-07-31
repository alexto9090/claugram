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
3. **API credentials**: pass your own via
   `configure.bat x64 -D TDESKTOP_API_ID=... -D TDESKTOP_API_HASH=...`.
   Without them the build uses upstream's public **test** credentials, which are
   heavily rate-limited — fine for development, never for distribution.
   **Never commit credentials.** CI injects them from encrypted secrets;
   `.github/workflows/claugram-guard.yml` fails any PR that leaks them.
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

Open a plain terminal and initialize the **VS 2022** x64 environment (not VS 2026 —
see delta 2 above):

```bat
call "C:\Program Files\Microsoft Visual Studio\2022\Community\VC\Auxiliary\Build\vcvars64.bat" -vcvars_ver=14.44
```

Then, from `BuildPath`:

```bat
git clone --recursive https://github.com/<you>/claugram.git tdesktop
tdesktop\Telegram\build\prepare\win.bat skip-release qt6
```

- **`qt6` is required.** Without it `Telegram/build/qt_version.py` selects
  Qt **5.15.19** for x64; with it you get Qt **6.11.1**, which is what ClauGram
  targets. (Upstream keeps the Qt 5 path alive only for the legacy 32-bit
  Windows 7 build, which ClauGram does not ship.)
- `skip-release` builds dependencies in Debug only — much faster, and enough for
  development. Re-run without it when you need to produce Release artifacts.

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

## CMake presets

A `CMakePresets.json` is planned but intentionally not committed yet: upstream's
`configure.py` drives CMake with generated options, and an unvalidated presets file
is worse than none. It lands together with the first verified CI build.

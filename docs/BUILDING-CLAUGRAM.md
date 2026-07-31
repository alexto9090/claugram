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
2. **Toolchain (Windows)**: Visual Studio 2026 with Windows SDK 10.0.26100+, per
   upstream `docs/building-win.md`. VS 2022 is not tested against current upstream
   and will likely fail on the v14.4x toolset requirement.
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

## Quick start (Windows)

```bat
git clone --recursive https://github.com/<you>/claugram.git tdesktop
tdesktop\Telegram\build\prepare\win.bat
cd tdesktop\Telegram
configure.bat x64 -D TDESKTOP_API_ID=YOUR_ID -D TDESKTOP_API_HASH=YOUR_HASH
cmake --build ..\out --config Debug --target Telegram
```

Note: this checkout may have been cloned with `--filter=blob:none` (partial clone).
Submodules still need `git submodule update --init --recursive` before building.

## CMake presets

A `CMakePresets.json` is planned but intentionally not committed yet: upstream's
`configure.py` drives CMake with generated options, and an unvalidated presets file
is worse than none. It lands together with the first verified CI build.

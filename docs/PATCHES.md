# ClauGram Patch Registry

This file is the **authoritative registry of every upstream file ClauGram modifies**.
It exists because patch invasiveness predicts fork death: the smaller and better-documented
the diff against `telegramdesktop/tdesktop`, the cheaper every upstream merge.

## Rules

1. All ClauGram logic lives in new files under `Telegram/SourceFiles/claugram/`.
   Upstream files receive only minimal hook diffs that call out into that module.
2. Every edit to an upstream file MUST carry a ClauGram marker. Use a block for
   inserted or multi-line changes:

   ```cpp
   // >>> ClauGram
   ...changed lines...
   // <<< ClauGram
   ```

   For a single replaced line, use a trailing marker instead — wrapping one line
   in two marker lines triples the diff and enlarges the conflict surface:

   ```cpp
   const auto time = ClauGram::FormatMessageTime(edited.time()); // ClauGram
   ```

3. Every touched upstream file MUST be listed in the table below, in the same
   commit that touches it (`hook(...)` commits — see CONTRIBUTING.md).
4. Budget: **< 30 upstream files, < 500 changed lines total.** If a hook
   conflicts in 3 or more consecutive upstream merges, redesign it or drop the
   feature that needs it.
5. `lib_ui`, `lib_base` and all other submodules are consumed at upstream's
   pins and are **never forked or repointed**.

## Modified upstream files

| File | Reason | Approx. size | Revert |
|---|---|---|---|
| `README.md` | Rewritten: unofficial-client disclosure, GPLv3 §5(a) modification notice, ClauGram docs links; upstream third-party notices preserved | full rewrite | `git checkout <upstream-tag> -- README.md` |
| `Telegram/CMakeLists.txt` | Register `claugram/` sources in the target manifest | one marked block between `chat_helpers/` and `core/` | Delete the marked block |
| `Telegram/SourceFiles/settings/sections/settings_main.cpp` | Add the "ClauGram" entry to the settings menu | 2 marked blocks: one `#include`, one `builder.addSectionButton(...)` after the Advanced entry | Delete both marked blocks |
| `Telegram/SourceFiles/history/view/history_view_bottom_info.cpp` | Route the message bubble time through `ClauGram::FormatMessageTime` (seconds flag) | 1 marked include block + 2 single-line replacements in `FormatEditedDate` and `layoutDateText` | Restore both lines to `QLocale().toString(..., QLocale::ShortFormat)`, delete the include block |
| `Telegram/SourceFiles/core/version.h` | `AppName` -> "ClauGram" (display name: tray, notifications, media controls) | 1 line | Restore `"Telegram Desktop"_cs` |
| `Telegram/SourceFiles/window/main_window.cpp` | Window title when no chat is open | 1 line | Restore `u"Telegram"_q` |
| `Telegram/SourceFiles/boxes/about_box.cpp` | Box title + replace the "Official free messaging app" claim a fork must not make | 1 line + 1 marked block in `Text1()` | Restore the `tr::lng_about_text1(...)` call and the title literal |
| `Telegram/SourceFiles/intro/intro_start.cpp` | Welcome screen title and description | 1 marked block | Restore `u"Telegram Desktop"_q` and `tr::lng_intro_about()` |
| `Telegram/SourceFiles/window/window_main_menu.cpp` | Main menu footer label and its link, which pointed at desktop.telegram.org | 1 include + 1 marked block | Restore the literal and the telegram.org URL |
| `Telegram/SourceFiles/window/notifications_manager_default.cpp` | Notification title used when name and photo are hidden | 1 include + 1 line | Restore `u"Telegram Desktop"_q` |
| `Telegram/SourceFiles/settings/sections/settings_notifications.cpp` | Notification preview in settings | 1 line | Restore `u"Telegram Desktop"_q` |
| `Telegram/SourceFiles/tray.cpp` | Tray menu "Open"/"Quit" entries — the cloud lang pack hardcodes "Telegram" into them | 2 single-line literals | Restore `tr::lng_open_from_tray` / `tr::lng_quit_from_tray` |
| `Telegram/SourceFiles/platform/win/integration_win.cpp` | Windows jump-list "Quit" title | 1 line | Restore `tr::lng_quit_from_tray(tr::now)...` |

**Note:** these three now read `AppName` from `core/version.h` instead of
hardcoding a name, so future renames need only that one constant.
| `Telegram/Resources/winrc/Telegram.rc` | Executable metadata: publisher, product name, copyright | 4 `VALUE` lines | Restore the upstream values |
| `.gitignore` | Fallback so a credentials file copied into the tree can never be committed | 1 marked block appended at the end | Delete the marked block |
| `Telegram/Resources/art/icon*.png`, `icon256.ico`, `logo_256*.png`, `icon_round512@2x.png` | ClauGram application icon. Telegram's terms forbid unofficial clients using the official logo | 17 binary files replaced, no code change | `git checkout <upstream-tag> -- Telegram/Resources/art` |
| `Telegram/Telegram/Images.xcassets/Icon.appiconset/*.png` | Same icon, macOS asset catalogue | 10 binary files replaced; `Contents.json` untouched | `git checkout <upstream-tag> -- Telegram/Telegram/Images.xcassets` |
| `Telegram/SourceFiles/window/themes/window_theme.cpp` | Route both theme paths through the brand module, and give light mode a real theme path where upstream had only an empty string | 1 include + 4 marked spots (`NightThemePath`/`DayThemePath`, `reapplyWithNightMode`, `ResetToSomeDefault`, `isNonDefaultThemeOrBackground`) | Restore `kNightThemeFile.utf16()`, drop `DayThemePath`, put `QString()` back in the three day branches |
| `Telegram/SourceFiles/window/themes/window_theme.h` | Declare `DayThemePath()` | 1 line | Delete it |
| `Telegram/SourceFiles/window/themes/window_themes_embedded.cpp` | `EmbeddedThemes()` hands its list to `ClauGram::ApplyBrandSchemes`; `ColorizerForTheme` falls back to the brand colorizer when the user chose no accent | 1 include + 2 marked blocks, both single call-outs | Return the vector literal directly and restore the final `return {};` |
| `Telegram/SourceFiles/core/application.cpp` | `checkSystemDarkMode` also ensures the day theme on a fresh light-mode profile | 1 include + 1 marked call | Delete both marked blocks |
| `Telegram/Resources/qrc/telegram/telegram.qrc` | Register both embedded ClauGram themes | 1 marked block | Delete the marked block |
| `Telegram/SourceFiles/platform/win/windows_app_user_model_id.cpp` | Windows identity: AppUserModelID `AlextoDevs.ClauGram`; adopt the installer's `ClauGram Desktop/ClauGram.lnk` instead of creating `Programs\Telegram.lnk` (which made Start show "Telegram"); portable link named `ClauGram.lnk`; `IsMyShortcut`/`CleanupLegacyShortcut` remove the old `Telegram.lnk` only when it targets this exe; `System.Keywords = telegram` so Start search still finds it | 1 marked block (keyword helper) + 1 marked block replacing `CleanupShortcut()` + 1 marked block in `validateShortcutAt` + 5 single-line markers | Restore the upstream `AppUserModelIdBase`, `CleanupShortcut()` and link names; delete the marked blocks |
| `Telegram/SourceFiles/platform/win/windows_app_user_model_id.h` | Declare `CleanupLegacyShortcut()` and `IsMyShortcut()` | 2 lines | Delete them |
| `Telegram/SourceFiles/platform/win/windows_toast_activator.h` | Own ToastActivator CLSID; upstream's is shared with the official Telegram | 2 lines | Restore `F11932D3-6110-4BBC-9B02-B2EC07A1BD19` |
| `Telegram/SourceFiles/platform/win/specific_win.cpp` | Autostart and Send To links named `ClauGram.lnk` (`AppFile` is still "Telegram" for the spellchecker, and the old name overwrote the official app's links); `MigrateLegacyLinks()` at `Platform::start()` renames this exe's old `Telegram.lnk` links; link descriptions | 2 marked blocks + 5 single-line markers | Restore the `AppFile.utf16()` link path and descriptions; delete the marked blocks and the `MigrateLegacyLinks()` call |

**Visual identity note:** both `Telegram/Resources/claugram-night.tdesktop-theme`
and `claugram-day.tdesktop-theme` (each a zip of a `colors.tdesktop-theme` plus a
generated `background.jpg`) are GENERATED by `scripts/gen-theme.py` from
upstream's `night.tdesktop-theme` and `day-custom-base.tdesktop-theme` — edit the
generator and rerun it (`python scripts/gen-theme.py`), never the zips. The
Charmtone palette and both wallpapers live in that one script; the brand accent
also has a C++ constant in `claugram/core/claugram_brand.cpp`. Everything is
gated by the `claugram-brand-colors` option (default ON, restart required), and
`EnsureBrandThemes()` reconciles a profile's cached theme with that option at
startup. It also clears the background "tile" flag for our own theme wallpaper,
at startup and after every later theme application: upstream defaults the night
flag to `true` (`window_theme.h`) for its 1x1-pixel night wallpaper and persists
it, which turned our 1600 px gradient into a grid. No hook was added for this;
it subscribes to `Background()->updates()` from the existing call site.

**Replacing the paper plane:** the welcome-cover plane
(`intro_plane_{trace,inner,outer,top}`), the login-QR plane (`intro_qr_plane`),
the chat-QR glyph (`plane_white.svg`), the Windows/Linux tray glyph
(`tray_monochrome*.svg`) and the macOS menu-bar icon (`mac_tray_icon`) are all
GENERATED by `scripts/gen-brand-glyphs.py` from the same 1024x1024 master as the
app icon. Same names, sizes and encoding as upstream (PNG masks are white-on-
black with opaque alpha), so no `.style`, `.qrc` or code changes. The tray glyph
keeps the corner where `tray_win.cpp` draws the unread dot clear; the generator
fails rather than overlap it. To restore upstream's plane, `git checkout` those
files from the upstream tag.

**Windows installer:** `scripts/make-installer.bat [Debug|Release]` packages
`out/<config>/ClauGram.exe` with `scripts/installer/claugram.iss` (Inno Setup 6).
Upstream's `Telegram/build/setup.iss` is deliberately not used: it carries
Telegram's AppId, so an installer built from it would replace - and on uninstall
remove - an official Telegram Desktop on the same machine.
Since tdesktop 7.4.6 the build also produces `modules/x64/TelegramWidgetHelper.exe`,
the sandboxed HTML widget process; the installer ships it next to the exe, and
it must come from the same build, since the app checks its SHA-256.

**Regenerating the icons:** all 27 assets come from a single 1024x1024 master
with an alpha channel. Sizes and filenames were read from what upstream already
shipped, so the set is a drop-in replacement — no build file, `.rc` or
`Contents.json` needs changing. `icon_green.png` and `iconbig_green.png` are
unreferenced upstream leftovers and are deliberately left alone.

**Never edit `lang.strings`** — verified 2026-08-05. Telegram serves a cloud
language pack that overrides every `lng_*` string once the app connects, so an
edit there only changes an offline fallback the user never sees. (Proof: the
binary contained our string, yet the running app displayed Telegram's.) All
ClauGram copy is therefore a literal in C++, which nothing can override. This
also keeps the fork out of the one upstream file that churns hardest.

## Added top-level files (no upstream conflict surface, tracked for awareness)

| File | Purpose |
|---|---|
| `CONTRIBUTING.md` | ClauGram contribution policy (shadows upstream's `.github/CONTRIBUTING.md`) |
| `SECURITY.md` | Vulnerability reporting (EU CRA) |
| `docs/PATCHES.md` | This registry |
| `docs/ARCHITECTURE.md` | Fork architecture |
| `docs/BUILDING-CLAUGRAM.md` | Build deltas vs upstream docs |
| `docs/RELEASE-CHECKLIST.md` | Manual release pass |
| `.github/workflows/claugram-upstream-merge.yml` | Nightly upstream merge bot |
| `.github/workflows/claugram-guard.yml` | api_id leak guard + patch-registry enforcement |
| `.github/PULL_REQUEST_TEMPLATE.md` | ClauGram PR checklist |
| `Telegram/SourceFiles/claugram/**` | The entire ClauGram module |

## Planned hooks (MVP, not yet applied)

| Upstream file | Purpose | Budget |
|---|---|---|
| `Telegram/SourceFiles/history/view/...` (timestamp formatter) | Seconds in message timestamps (flag) | ~10 lines |
| `Telegram/SourceFiles/history/view/history_view_context_menu.cpp` | Forward without quote | ~12 lines |
| `Telegram/SourceFiles/info/profile/...` | Chat/User ID display | ~15 lines |
| `Telegram/SourceFiles/dialogs/dialogs_row.cpp` | Compact chat list (flag) | ~25 lines |
| `Telegram/SourceFiles/window/main_window.cpp` | Ctrl+K palette + three-state theme | ~20 lines |

**Hook no longer needed:** `core/launcher.cpp` was budgeted for initializing a
ClauGram settings store. ClauGram instead registers its feature flags through
upstream's own `base::options` facility, which `launcher.cpp` already initializes
(`base::options::init(cWorkingDir() + "tdata/experimental_options.json")`). One
fewer upstream file to touch, and flag persistence, defaults, per-platform scope
and `rpl` change notifications come for free. Flags use `claugram-` prefixed ids;
upstream's Experimental settings page lists options from an explicit hardcoded
list, so ours do not leak into it.

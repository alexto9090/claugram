# ClauGram Architecture

ClauGram is a fork of [Telegram Desktop](https://github.com/telegramdesktop/tdesktop)
organized around one rule: **stay cheap to rebase**. Upstream ships 2–3 releases a
week; forks die when their patch set becomes too invasive to merge (Kotatogram), and
thrive when it stays additive (64Gram).

## Layers

```
Distribution (CI only): signing, notarization, SBOM, provenance, installers
────────────────────────────────────────────────────────────────
ClauGram layer — Telegram/SourceFiles/claugram/
  core/      settings sidecar (JSON) + feature-flag registry
  ui/        new widgets composing lib_ui primitives
  features/  one subdirectory per feature
  settings/  Settings > ClauGram section
  styles/    claugram.style + claugram-palette (codegen_style)
────────────────────────────────────────────────────────────────
Hook layer — ~20-30 marked micro-diffs in upstream files (docs/PATCHES.md)
────────────────────────────────────────────────────────────────
Upstream tdesktop core (untouched) + 36 submodules (never forked)
```

## Key decisions

- **Settings**: ClauGram state lives in `claugram_settings.json` (versioned schema,
  atomic write) next to upstream's `tdata`, never inside upstream's binary
  serialization stream. Zero collision surface with upstream format changes.
- **Feature flags**: every ClauGram feature has a runtime toggle. After an upstream
  merge, a broken feature can be switched off by users without a hotfix.
- **Styling**: visual identity comes from a custom palette overriding the ~20 root
  color tokens (`windowBg`, `windowFg`, `windowBgActive`, …) plus ClauGram-only
  `.style` structs inheriting upstream ones (`Struct(upstreamInstance) { … }`).
  Never edit upstream `.style` files; never fork `lib_ui`.
- **Toolchain**: track upstream's pins exactly (Qt 6.11.x, C++20, VS 2026 /
  Xcode / Rocky 8 Docker). The legacy Qt 5.15 / Windows 7 32-bit configuration is
  dropped in ClauGram.
- **Updater**: upstream's auto-updater (Telegram's servers) is disabled. MVP checks
  GitHub Releases; v1 adds stable/beta/nightly channels.
- **API credentials**: never committed. Injected at configure time
  (`-D TDESKTOP_API_ID/-D TDESKTOP_API_HASH`) from CI secrets; local builds use
  upstream's rate-limited test credentials by default.

## Branch model

| Branch | Role |
|---|---|
| `upstream-mirror` | Pristine mirror of `upstream/dev`; bot-updated, never committed to |
| `main` | ClauGram: upstream + patch set; releases tag from here |
| `merge/upstream-YYYYMMDD` | Short-lived bot branches; auto-PR into `main` |
| `feat/*`, `fix/*` | Feature branches, PR into `main` |

The nightly merge bot (`.github/workflows/claugram-upstream-merge.yml`) fetches
upstream, merges into a `merge/` branch, builds, and opens a PR. Conflicts surface
within 24 hours instead of accumulating.

## Versioning

`ClauGram MAJOR.MINOR.PATCH (based on Telegram Desktop X.Y.Z)` — the upstream base
version is always visible in the About box and every release note. 0.x = MVP,
1.x = v1 (local folders, stores, accessibility), 2.x = plugin era.

## Product boundaries

ClauGram is 100% Telegram API ToS-compliant: no ghost mode, no anti-delete, no
sponsored-message removal, ever. See CONTRIBUTING.md — such PRs are closed.

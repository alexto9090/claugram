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
| `main` | ClauGram: **latest upstream release tag** + patch set; releases tag from here |
| `merge/upstream-vX.Y.Z` | Short-lived bot branches, one per upstream release; auto-PR into `main` |
| `feat/*`, `fix/*` | Feature branches, PR into `main` |

**`main` is based on upstream release tags, never on the tip of `dev`.** `dev` is
upstream's integration branch and is regularly broken: on 2026-07-31 it failed to
link on Windows because the freshly merged WebAuthn module vendored libcbor,
whose `cbor_encode_double` collides with the TinyCBOR copy inside Qt's
`QCborStreamWriter` (`LNK2005`). That work landed after v7.0.6 and had not been
through a release. Building a fork on top of that means inheriting upstream's
work-in-progress breakage and spending our time debugging their unreleased code.

This is also the model that demonstrably works: 64Gram names its releases after
the upstream release they track ("v1.2.6 (TDesktop v7.0.6)") and ships within
days of each one.

`upstream-mirror` still follows `dev` — it costs nothing and gives early warning
about changes that will hit the next release, especially ones that would conflict
with our hooks.

The merge bot (`.github/workflows/claugram-upstream-merge.yml`) checks for a new
upstream **release tag**, merges it into a `merge/upstream-vX.Y.Z` branch, and
opens a PR. On conflict it pushes nothing and fails with the conflicting files
listed in the job summary.

## Upstream tracking is opt-in, not an obligation

**ClauGram does not have to match upstream's latest release.** The bot is a
*notifier*, not an auto-updater: it tells us a new version exists and whether it
merges cleanly. Merging is always a deliberate decision, made when the
maintainer wants it — not on a schedule.

This is a deliberate product choice. Every fork lags upstream to some degree;
pretending otherwise turns a hobby project into an obligation and is a faster
route to abandonment than being a few versions behind. The architecture already
keeps merges cheap (see the patch-size rule above), so postponing a merge costs
little: the same small conflicts wait for us later.

The one distinction worth keeping is **why** a release exists:

- **Ordinary releases** (features, fixes, refactors) — merge whenever convenient.
  Being several versions behind is fine.
- **Security releases** — merge promptly. ClauGram is a messaging client; running
  months-old code means shipping publicly documented vulnerabilities to users.
  This is also what `SECURITY.md` commits us to.

The bot therefore runs **weekly, not nightly**: often enough to know where we
stand, rare enough that ignoring a run carries no guilt and produces no noise.

## Versioning

`ClauGram MAJOR.MINOR.PATCH (based on Telegram Desktop X.Y.Z)` — the upstream base
version is always visible in the About box and every release note. 0.x = MVP,
1.x = v1 (local folders, stores, accessibility), 2.x = plugin era.

## Product boundaries

ClauGram is 100% Telegram API ToS-compliant: no ghost mode, no anti-delete, no
sponsored-message removal, ever. See CONTRIBUTING.md — such PRs are closed.

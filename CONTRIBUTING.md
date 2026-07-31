# Contributing to ClauGram

Thanks for helping! Two hard rules first — PRs that break them are closed:

1. **Telegram API ToS compliance is non-negotiable.** ClauGram will never ship
   ghost mode, read-status tampering, anti-delete/message-recall, sponsored-message
   removal, or anything else prohibited by the
   [Telegram API Terms of Service](https://core.telegram.org/api/terms).
2. **Keep the upstream diff tiny.** All logic goes in
   `Telegram/SourceFiles/claugram/`. Upstream files get only marked hook diffs
   registered in [docs/PATCHES.md](docs/PATCHES.md) — read that file's rules
   before touching anything outside `claugram/`.

## Commit convention

Conventional Commits, with scopes that separate fork work from upstream tracking:

```
feat(claugram/palette): add three-state theme switching
fix(claugram/cmdpal): fuzzy matcher crash on empty query
hook(history): add forward-without-quote menu entry     <- upstream-file edits
upstream: merge tdesktop v7.0.7                         <- merge commits only, exact form
build(ci): cache Libraries/ per toolchain hash
docs(patches): register settings_main.cpp hook
chore(release): v0.1.0
```

- `hook(...)` commits MUST update `docs/PATCHES.md` in the same commit
  (CI enforces this).
- `upstream:` commits are pure merges — never mix feature changes into them.
- Release commits carry an `Upstream-Base: vX.Y.Z` footer.

## Code style

Follow upstream's rules — `AGENTS.md` and `REVIEW.md` in the repo root are
canonical (no trivial comments, `auto`, `u"..."_q`, style values in `.style`
files, never hardcoded pixels, rpl patterns, `crl::guard` on request callbacks).

New ClauGram features must:

- live under `claugram/features/<name>/`,
- be gated behind a feature flag registered in `claugram/core/`,
- come with unit tests for any non-trivial logic (`claugram/tests/`),
- include light and dark screenshots for UI changes.

## Never commit credentials

No `api_id`/`api_hash` values anywhere in the tree. CI greps every PR
(`.github/workflows/claugram-guard.yml`) and will fail yours.

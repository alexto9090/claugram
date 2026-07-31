# ClauGram module

All ClauGram-specific code lives here. Upstream files only call into this module
through registered hooks (see [docs/PATCHES.md](../../../docs/PATCHES.md)).

| Directory | Contents |
|---|---|
| `core/` | Settings sidecar store (JSON), feature-flag registry, version constants |
| `ui/` | New widgets composing `lib_ui` primitives (command palette, onboarding, compact list helpers) |
| `features/` | One subdirectory per feature (forward options, peer IDs, timestamps, local folders…) |
| `settings/` | The Settings > ClauGram section |
| `styles/` | `claugram.style` + `claugram-palette`, compiled by upstream's `codegen_style` |
| `tests/` | GoogleTest / Qt Test suites for this module |

Rules for code in this module:

- Follow upstream style (`AGENTS.md`, `REVIEW.md` in the repo root).
- Every feature is gated by a runtime flag registered in `core/`.
- Dimensions and colors come from `styles/`, never hardcoded.
- This module may include upstream headers freely; upstream code must only
  reach ClauGram through the registered hook points.

Status: skeleton — not yet registered in `Telegram/CMakeLists.txt`. Until that
hook lands, the fork builds byte-identical to upstream.

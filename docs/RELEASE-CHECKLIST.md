# ClauGram Release Checklist

Run top to bottom for every stable release. ~2 hours. Upstream ships no test
suite, so this manual pass is the regression net for core functionality.

## Pre-tag

- [ ] `main` is green on all 3 OS CI builds
- [ ] Upstream base version in release notes matches `Telegram/build/version`
- [ ] `docs/PATCHES.md` is in sync with `git diff upstream-mirror...main --stat`
- [ ] No api_id/api_hash anywhere: `git grep -nE "api_(id|hash)" -- ':!docs' ':!*.md'` reviewed
- [ ] Legal: About box shows GPLv3 + third-party licenses + "unofficial" disclosure

## Per-OS smoke pass (Windows / macOS / Linux)

- [ ] Fresh install + portable/AppImage variant both start
- [ ] Login with test account (QR + phone code paths)
- [ ] Send/receive text, emoji, sticker, photo, file
- [ ] Voice message records and plays
- [ ] Call window opens (call connects on at least one OS pair)
- [ ] Theme: Light / Dark / System all apply live
- [ ] Every ClauGram feature flag: toggle on → behavior appears; off → stock behavior
- [ ] Settings > ClauGram opens; About shows correct version + base version
- [ ] Update check finds the previous release (staging feed)
- [ ] App quits cleanly; relaunch restores session

## Artifacts

- [ ] Windows: installer + portable ZIP signed (Azure Artifact Signing); SmartScreen clean on a fresh VM
- [ ] macOS: universal .dmg signed, notarized, stapled; `spctl -a -t open --context context:primary-signature` passes
- [ ] Linux: AppImage runs on clean Ubuntu LTS; checksums GPG-signed
- [ ] `gh attestation verify <artifact> --repo alexto9090/claugram` passes for every artifact
- [ ] CycloneDX SBOM attached per artifact

## Publish

- [ ] Draft GitHub Release: notes state ClauGram version + upstream base + changes
- [ ] Publish; verify download links
- [ ] v1+: winget PR auto-opened; Flathub bump merged; update feed switched

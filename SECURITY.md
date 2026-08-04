# Security Policy

## Reporting a vulnerability

Please report vulnerabilities **privately** via GitHub Security Advisories:
*Security* tab → *Report a vulnerability* on this repository.

Do not open public issues for security reports.

We aim to acknowledge reports within **48 hours** and to ship a fix or mitigation
for confirmed vulnerabilities within **14 days**. Actively exploited
vulnerabilities are handled immediately and disclosed responsibly in accordance
with the EU Cyber Resilience Act reporting obligations.

## Scope

- ClauGram-specific code (`Telegram/SourceFiles/claugram/`, build/release
  pipeline, installers, update mechanism).
- Vulnerabilities in upstream Telegram Desktop code should be reported to
  [Telegram's bug bounty](https://core.telegram.org/bug-reporting) as well; we
  will track and ship the upstream fix through our merge pipeline.

## Supported versions

Only the latest stable release receives security fixes.

## Verifying official builds

Every release artifact ships with:

- a code signature (Windows: Azure Artifact Signing; macOS: notarized Developer ID),
- SLSA build provenance — verify with
  `gh attestation verify <file> --repo alexto9090/claugram`,
- a CycloneDX SBOM.

If any of these are missing or fail to verify, the binary is not ours.

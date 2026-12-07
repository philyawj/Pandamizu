# Changelog

## v1.0

- Finalizes the UCI identity as `Pandamizu v1.0` and preserves the
  qualified RC1 playing behavior with the frozen 4C Neutral engine.
- Packages reproducible macOS ARM64 and static Linux AArch64 and x86-64
  builds with usage instructions, licensing and SHA-256 checksums.
- Records final native M2 verification and the platform qualification
  limits. Native Raspberry Pi testing and live OneZenPanda deployment
  remain separate milestones. Zen, Adaptive and NNUE work are deferred.

[Release notes and artifacts](docs/RELEASE.md)

## v1.0-rc1

- Ships the frozen 4C Neutral search and handcrafted evaluation with
  Fixed time management and a versioned UCI identity.
- Supports standard chess, Chess960, configurable hash, one or two search
  threads, MultiPV analysis and genuine pondering. Shared-host defaults
  are one thread, 32 MiB hash and pondering off.
- Keeps the Session 5–5C personality and clock experiments reproducible
  from their original commits. Zen remains deferred for v1.0.
- Prepares reproducible macOS ARM64 and Linux ARM64/x86-64 artifacts,
  checksums, runtime notices, and an offline Lichess-bot deployment and
  rollback procedure.

[Release notes](docs/RELEASE.md) · [Qualification results](docs/HANDOFF.md)

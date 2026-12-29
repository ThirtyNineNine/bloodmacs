---
id: "54"
title: "UI cross-OS adapters (macOS Cocoa/NS & Windows W32) & rollback verification"
priority: "P1"
status: pending
value: "Provide optional macOS Cocoa/NS and Windows W32 platform adapters (deferred while Linux parity takes priority)"
depends_on: ["G52"]
gate_out: "G54"
tz: ["FR-12", "NFR-04", "NFR-07", "NFR-08"]
scenarios: ["scenarios/54-ui-cross-os-macos-windows-adapters.feature"]
contracts: ["docs/contracts/gui-platforms.md", "docs/contracts/acceptance.md"]
files: ["core/os/platform_macos.blood", "core/os/platform_win.blood"]
integration_point: ["core/os/platform.blood", "cli/main.blood"]
verify: ["python3 scripts/judge.py run --all --strict"]
---

## Outcome

Implement platform abstraction adapters for macOS (`ns`) and Windows (`w32`) file/process/GUI subsystems and verify clean build/rollback procedures documented for release cutover.

### Paths

- Bad path: when Platform-specific path separators, missing OS display server, or failed migration/rollback, then falls back cleanly with explicit error diagnostics and verified rollback to prior binary/dump; invariant: zero Linux regressions introduced by cross-OS adapters.
- Happy path: when macOS and Windows adapters compile cleanly under target guards and rollback drill succeeds, then all Linux gates remain 100% green.

## Subtasks

1. Implement macOS and Windows OS/GUI adapter modules cleanly behind target abstractions.
2. Verify zero regressions on Linux `--all --strict` judge and document/test rollback drill.

## Exit gate G54

- Command: `python3 scripts/judge.py run --all --strict`
- Two distinct clean verification passes and an independent 6-point Zero-Trust review recorded in `ledger.jsonl`.

## Risks & Critique

- macOS and Windows adapters are deferred per owner directive while Linux parity takes priority; introducing platform guards later must not regress any Linux C-primitive or Frozen Judge suite.

## Rollback

- Revert target-guarded `platform_macos.blood` and `platform_win.blood` changes so Linux-only compilation path remains untouched.

## Verification evidence

pending

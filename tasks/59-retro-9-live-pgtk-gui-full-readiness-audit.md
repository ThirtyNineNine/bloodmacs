---
id: "59"
title: "RETRO-9 (Live PGTK GUI & Full GNU Emacs 32.0.50 Readiness Audit)"
priority: "P0"
status: pending
value: "Audit live Linux PGTK GUI and full 5-axis GNU Emacs 32.0.50 readiness before final wave exit"
depends_on: ["G53", "G54", "G58"]
gate_out: "G59"
tz: ["FR-06", "FR-11", "FR-12", "NFR-01", "NFR-02", "NFR-03", "NFR-08"]
scenarios: ["scenarios/59-retro-9-live-pgtk-gui-full-readiness-audit.feature"]
contracts: ["docs/contracts/acceptance.md", "docs/contracts/gui-platforms.md", "docs/contracts/perf.md"]
files: ["scripts/readiness_report.sh", "TODO.md"]
integration_point: ["cli/main.blood", "scripts/readiness_report.sh"]
verify: ["python3 scripts/judge.py verify-freeze", "python3 scripts/judge.py run --all --strict"]
---

## Outcome

Mandatory blocking retrospective auditing all 5 objective GNU Emacs 32.0.50 parity axes before final cutover (`WAVE-EXIT` 55): C-surface (1,516 DEFUNs, 49/49 `src-tests`), full `emacs/test/lisp/` corpus (0 unexpected vs Oracle), live native Linux PGTK GUI (Wayland/X11 window, rendering, childframe, input, clipboard, `emacsclient -c`), dynamic modules (`module-load`) & packages, and `bench_gate --strict-all` (66/66 `< 1.0x`, `RSS <= C`).

### Paths

- Bad path: when Any of the 5 readiness axes has an unproven claim, stubbed GUI path, unexpected ERT failure, or benchmark regression, then blocks `WAVE-EXIT` (55) and opens corrective tasks until fixed; invariant: zero theater or headless-only substitutes for GUI features.
- Happy path: when `./scripts/readiness_report.sh`, `judge --all --strict`, full `emacs/test/`, live PGTK GUI checks, and `bench_gate --strict-all` all pass cleanly, then clears `G59` for final cutover (`55`).

## Subtasks

1. Execute `./scripts/readiness_report.sh` and verify all 5 objective GNU Emacs 32.0.50 parity axes with live observed output.
2. Perform independent 6-point Zero-Trust audit confirming zero unwired graveyards, zero `compat/` shims, and real live PGTK GUI execution.
3. Verify `todo.py validate` and `todo.py audit-links` both exit 0.

## Exit gate G59

- Command: `python3 scripts/judge.py verify-freeze && python3 scripts/judge.py run --all --strict && ./scripts/readiness_report.sh`
- Two distinct clean verification passes and an independent 6-point Zero-Trust review recorded in `ledger.jsonl`.

## Risks & Critique

- Headless checks alone cannot guarantee live PGTK Wayland/X11 rendering, input, or clipboard fidelity; this audit must verify linked GTK3/Cairo/Pango bridges and real execution paths.

## Rollback

- Reopen any failing readiness axis task and revert `TODO.md` / `scripts/readiness_report.sh` updates until verified green.

## Verification evidence

pending

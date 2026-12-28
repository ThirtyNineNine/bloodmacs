---
id: "44"
title: "RETRO-7 (TUI Display/Window/Term): full TUI judge --strict, bench_gate & Zero-Trust audit"
priority: "P0"
status: done
depends_on: ["G41", "G42", "G43"]
gate_out: "G44"
tz: ["FR-06", "NFR-01", "NFR-03", "NFR-09", "NFR-10"]
scenarios: ["scenarios/44-retro-7-tui-display-window-term.feature"]
contracts: ["docs/contracts/display.md", "docs/contracts/perf.md", "docs/contracts/acceptance.md"]
files: ["README.md", "TODO.md"]
verify: ["python3 scripts/judge.py verify-freeze", "python3 scripts/judge.py run --wave tui --strict"]
---

## Outcome

Consolidate all 369 TUI C-primitives (`G37..G43`) on a release build, verify `scripts/judge.py run --wave tui --strict` PASS (1,296/1,296 Core+TUI DEFUNs, 43/43 suites FAIL=0), confirm `bench_gate <= 0.80x` and `RSS <= C`, and run Zero-Trust audit.

### Paths

- Bad path: when Any missing TUI DEFUN, TUI `src-tests` failure, or `bench_gate` regression, then blocks `G44` before live `-nw` integration begins; invariant: all 369 TUI DEFUNs are live and verified before removing `cli/tty_app.blood`.
- Happy path: when Release build passes `--wave core --strict`, `--wave tui --strict`, `bench_gate`, and `README.md` sync, then all exit 0 with 100% Core+TUI C-primitive coverage.

## Subtasks

1. Build release `./artifacts/tools/bloodmacs` (`BLOOD_JOBS=4 BLOOD_THREADS=4 nice -n 19 --opt 3 --lto thin`) and regenerate `.bdmp`.
2. Verify `scripts/judge.py run --wave core --strict`, `--wave tui --strict`, and honest `bench_gate`.
3. Sync `README.md` from `./scripts/parity_report.sh` and complete independent Zero-Trust review.

## Exit gate G44

- Command: `python3 scripts/judge.py verify-freeze && python3 scripts/judge.py run --wave tui --strict && ./artifacts/tools/bench_gate`
- Two distinct clean verification passes and an independent 6-point Zero-Trust review recorded in `ledger.jsonl`.

## Verification evidence


- python3 scripts/judge.py verify-freeze && python3 scripts/judge.py run --wave tui --strict && ./artifacts/tools/bench_gate | Core 927/927 + TUI 369/369 = 1296/1296 (total 1314/1516 = 86%), 43/43 Core+TUI suites FAIL=0, bench_gate 66% RSS 101<=127 MiB, planted-slow exit 2 | Live -nw command-loop, packages, and Doom -nw gate follow in Tasks 45-48

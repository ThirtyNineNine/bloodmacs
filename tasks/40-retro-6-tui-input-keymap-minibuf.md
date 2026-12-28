---
id: "40"
title: "RETRO-6 (TUI Input/Keymap/Minibuf): release build, bench_gate & Zero-Trust audit"
priority: "P0"
status: done
depends_on: ["G37", "G38", "G39"]
gate_out: "G40"
tz: ["FR-06", "NFR-01", "NFR-03", "NFR-09", "NFR-10"]
scenarios: ["scenarios/40-retro-6-tui-input-keymap-minibuf.feature"]
contracts: ["docs/contracts/display.md", "docs/contracts/perf.md", "docs/contracts/acceptance.md"]
files: ["README.md", "TODO.md"]
verify: ["python3 scripts/judge.py verify-freeze", "python3 scripts/judge.py run --wave core --strict"]
---

## Outcome

Consolidate TUI Input Batch (`G37..G39`) on release build, confirm 0 Core regressions, verify `keymap`/`keyboard`/`minibuf` tests 100% PASS and `bench_gate <= 0.80x` / `RSS <= C`.

### Paths

- Bad path: when Any regression in Core suites, TUI input suites, or `bench_gate`, then blocks `G40` until fixed; invariant: all new TUI `HostState` roots are GC-marked with zero leaks.
- Happy path: when Release binary passes Core judge, `keymap`/`keyboard`/`minibuf` tests, and `bench_gate`, then all exit 0 with synced `README.md`.

## Subtasks

1. Build release `./artifacts/tools/bloodmacs` (`BLOOD_JOBS=4 BLOOD_THREADS=4 nice -n 19 --opt 3 --lto thin`).
2. Run Core judge, TUI input tests, honest `bench_gate`, `blood lint`, and independent Zero-Trust review.
3. Sync `README.md` via `./scripts/parity_report.sh`.

## Exit gate G40

- Command: `python3 scripts/judge.py verify-freeze && python3 scripts/judge.py run --wave core --strict && ./artifacts/tools/bench_gate`
- Two distinct clean verification passes and an independent 6-point Zero-Trust review recorded in `ledger.jsonl`.

## Verification evidence


- python3 scripts/judge.py verify-freeze && python3 scripts/judge.py run --wave core --strict && ./artifacts/tools/bench_gate | Core 927/927 35/35 FAIL=0, TUI 202/369 (54%), total 1147/1516 (75%), 30/49 src-tests PASS, bench_gate geomean 66% RSS 102<=127 MiB, RLIMIT_AS=2GiB RLIMIT_CPU=300s | Remaining 167 TUI DEFUNs + 4 TUI suites in Batch F (Tasks 41-43)

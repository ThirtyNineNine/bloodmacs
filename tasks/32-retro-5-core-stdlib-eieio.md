---
id: "32"
title: "RETRO-5 (Core Stdlib & EIEIO): release build, bench_gate, Zero-Trust & regression audit"
priority: "P0"
status: done
depends_on: ["G29", "G30", "G31"]
gate_out: "G32"
tz: ["FR-01", "FR-02", "FR-11", "NFR-01", "NFR-03", "NFR-09", "NFR-10"]
scenarios: ["scenarios/32-retro-5-core-stdlib-eieio.feature"]
contracts: ["docs/contracts/acceptance.md", "docs/contracts/perf.md"]
files: ["README.md", "TODO.md"]
verify: ["python3 scripts/judge.py verify-freeze", "python3 scripts/judge.py run --wave core --strict"]
---

## Outcome

Consolidate Batch C (`G29..G31`) on a release `--opt 3 --lto thin` build, verify all Core stdlib/EIEIO/CL/macroexp/cconv/nadvice suites at 100%, confirm `bench_gate <= 0.80x` and `RSS <= C`, and run Zero-Trust review.

### Paths

- Bad path: when Any regression in Core `src-tests`, `bytecomp`, `eieio`, `cl-*`, or `bench_gate` > 0.80x, then blocks `G32` until resolved; invariant: zero regressions enter the final Core buffer/syntax batch.
- Happy path: when Release binary passes Core judge, `macroexp`, `cconv`, `nadvice`, `cl-macs`, `cl-seq`, `eieio`, and `bench_gate`, then all exit 0 within memory and speed budgets.

## Subtasks

1. Build release `./artifacts/tools/bloodmacs` (`BLOOD_JOBS=4 BLOOD_THREADS=4 nice -n 19 --opt 3 --lto thin`).
2. Verify `judge --wave core --strict`, Batch C suites, and honest `bench_gate` (+ `--planted-slow`).
3. Run `blood lint`, `todo.py validate`, `todo.py audit-links`, and independent Zero-Trust review.

## Exit gate G32

- Command: `python3 scripts/judge.py verify-freeze && python3 scripts/judge.py run --wave core --strict && ./artifacts/tools/bench_gate`
- Two distinct clean verification passes and an independent 6-point Zero-Trust review recorded in `ledger.jsonl`.

## Verification evidence


- judge verify-freeze && judge run --wave core --strict && 11 suites 378/378 && bench_gate | RETRO-5 Batch C PASS: 378/378 Core stdlib/CL/EIEIO/bytecomp/gv PASS, batch_compile_3mod 32%, geomean 66% <= 80%, RSS<=C, Auditor ACCEPT (e812b318) | rebuild bench_gate at Task 36 WAVE-EXIT

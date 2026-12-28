---
id: "28"
title: "RETRO-4 (Bytecomp 100% & gv): release build, bench_gate, README 100% & Zero-Trust audit"
priority: "P0"
status: done
depends_on: ["G27"]
gate_out: "G28"
tz: ["FR-02", "FR-11", "NFR-01", "NFR-03", "NFR-09", "NFR-10"]
scenarios: ["scenarios/28-retro-4-bytecomp-100-and-gv.feature"]
contracts: ["docs/contracts/elisp-compiler.md", "docs/contracts/perf.md", "docs/contracts/acceptance.md"]
files: ["README.md", "TODO.md"]
verify: ["python3 scripts/judge.py verify-freeze", "python3 scripts/judge.py run --wave core --strict"]
---

## Outcome

Verify `bytecomp-tests.el` 111/111 (100%) and `gv-tests.el` 10/10 (100%) on the release `--opt 3 --lto thin` binary, update `README.md` (`bytecomp.el` -> `100%`), confirm `bench_gate <= 0.80x` and `RSS <= C`, and complete Zero-Trust audit.

### Paths

- Bad path: when Any `bytecomp-tests.el` or `gv-tests.el` failure or `bench_gate` regression on release build, then blocks `G28` until fixed and re-verified; invariant: 100% bytecomp parity is verified on the optimized binary before moving to Batch C.
- Happy path: when Release binary passes `bytecomp-tests.el` 111/111, `gv-tests.el` 10/10, `judge --wave core --strict`, and `bench_gate`, then all exit 0 with `geomean <= 80%` and `RSS <= C`.

## Subtasks

1. Build release `./artifacts/tools/bloodmacs` (`BLOOD_JOBS=4 BLOOD_THREADS=4 nice -n 19 --opt 3 --lto thin`) and regenerate `.bdmp` if needed.
2. Verify `bytecomp-tests.el` 111/111, `gv-tests.el` 10/10, `judge --wave core --strict`, and `bench_gate` (+ `--planted-slow`).
3. Sync `README.md` from `./scripts/parity_report.sh` and complete independent Zero-Trust review.

## Exit gate G28

- Command: `python3 scripts/judge.py verify-freeze && python3 scripts/judge.py run --wave core --strict && ./artifacts/tools/bench_gate`
- Two distinct clean verification passes and an independent 6-point Zero-Trust review recorded in `ledger.jsonl`.

## Verification evidence


- judge verify-freeze && judge run --wave core --strict && bytecomp+gv 121/121 && bench_gate | RETRO-4 Batch B PASS: bytecomp 111/111 (100%), gv 10/10 (100%), Core Checkpoint 100%, bench_gate geomean=66% <= 80%, RSS<=C, Auditor ACCEPT (685be6cd) | Batch C (29-32) unlocked

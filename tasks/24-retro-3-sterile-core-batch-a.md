---
id: "24"
title: "RETRO-3 (Sterile Core Batch A): release build, bench_gate, Zero-Trust & regression audit"
priority: "P0"
status: done
depends_on: ["G21", "G22", "G23"]
gate_out: "G24"
tz: ["FR-01", "FR-05", "NFR-01", "NFR-03", "NFR-09", "NFR-10"]
scenarios: ["scenarios/24-retro-3-sterile-core-batch-a.feature"]
contracts: ["docs/contracts/acceptance.md", "docs/contracts/perf.md", "docs/contracts/oracle.md"]
files: ["README.md", "TODO.md"]
verify: ["python3 scripts/judge.py verify-freeze", "python3 scripts/judge.py run --wave core --strict"]
---

## Outcome

Consolidate Batch A (`G21..G23`) on a release `--opt 3 --lto thin` build, verify zero regressions across Core `src-tests`, re-run honest `bench_gate` (`<= 0.80x`, `RSS <= C`), and audit Zero-Trust links before starting Batch B (`bytecomp`).

### Paths

- Bad path: when Release build or frozen judge regresses any Core suite or `bench_gate` exceeds 0.80x / RSS cap, then blocks `G24` until the regression is isolated and fixed; invariant: no Batch B work begins on a broken or slow Core baseline.
- Happy path: when `judge --wave core --strict`, `multisession-tests.el` 5/5, `bench_gate`, and `todo.py validate`, then all exit 0 with zero regressions and updated `README.md` parity.

## Subtasks

1. Build release `./artifacts/tools/bloodmacs` (`--opt 3 --lto thin`, `BLOOD_JOBS=4 BLOOD_THREADS=4 nice -n 19`) and regenerate `.bdmp` if needed.
2. Run `scripts/judge.py verify-freeze`, `scripts/judge.py run --wave core --strict`, `multisession-tests.el`, and honest `bench_gate` (+ `--planted-slow`).
3. Run `blood lint`, `todo.py validate`, `todo.py audit-links`, and independent Zero-Trust review.

## Exit gate G24

- Command: `python3 scripts/judge.py verify-freeze && python3 scripts/judge.py run --wave core --strict && ./artifacts/tools/bench_gate`
- Two distinct clean verification passes and an independent 6-point Zero-Trust review recorded in `ledger.jsonl`.

## Verification evidence


- judge verify-freeze && judge run --wave core --strict && bench_gate && parity_report.sh | RETRO-3 Batch A PASS: 927/927 Core DEFUNs, 35/35 Core suites, eval/lread/sqlite/multisession 100/100, bytecomp 105/111 (95%), bench_gate geomean=64% <= 80%, RSS<=C, Auditor ACCEPT (b51d2106) | Batch B bytecomp 6 remaining tests next (25-28)

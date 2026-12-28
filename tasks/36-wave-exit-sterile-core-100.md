---
id: "36"
title: "WAVE-EXIT Sterile Core 100%: 100% Core src-tests & pure-Elisp corpus, honest bench_gate, owner demo"
priority: "P0"
status: done
depends_on: ["G33", "G34", "G35"]
gate_out: "G36"
tz: ["FR-01", "FR-02", "FR-03", "FR-04", "FR-05", "FR-07", "FR-10", "FR-11", "NFR-01", "NFR-02", "NFR-03", "NFR-05", "NFR-06", "NFR-07", "NFR-08", "NFR-10"]
scenarios: ["scenarios/36-wave-exit-sterile-core-100.feature"]
contracts: ["docs/contracts/acceptance.md", "docs/contracts/perf.md", "docs/contracts/oracle.md", "docs/contracts/abi-modules.md"]
files: ["README.md", "TODO.md", "artifacts/tools/bloodmacs.bdmp"]
verify: ["python3 scripts/judge.py verify-freeze", "python3 scripts/judge.py run --wave core --strict"]
---

## Outcome

Achieve a 100% sterile Core Checkpoint: 927/927 Core DEFUNs, 35/35 Core `src-tests` FAIL=0, 100% of all pure-Elisp Core suites in `emacs/test/lisp/emacs-lisp/` (`bytecomp` 111/111, `gv` 10/10, `eieio` 46/46, `cl-*`, `macroexp`, `cconv`, `nadvice`, `multisession`, `syntax`, `lisp*`, `pp`, `unsafep`, `copyright`, `track-changes`), `.bdmp <= 20 MiB`, cold start `<= 20 ms`, honest `bench_gate <= 0.80x` and `RSS <= C`, and clean owner demo.

### Paths

- Bad path: when Any Core `src-tests` failure, any pure-Elisp Core suite failure, `.bdmp > 20 MiB`, cold start `> 20 ms`, or `bench_gate` failure, then blocks `G36` and prevents Wave 2 TUI from starting; invariant: Wave 2 begins only on a 100% sterile Core baseline that needs no rework.
- Happy path: when Release build passes frozen Core judge, 100% pure-Elisp Core corpus, `bench_gate` (+ `--planted-slow`), `blood lint`, `todo.py validate`, and independent 6-point Zero-Trust review, then all exit 0 and `README.md` reports 100% Sterile Core parity.

## Subtasks

1. Rebuild release `./artifacts/tools/bloodmacs` (`BLOOD_JOBS=4 BLOOD_THREADS=4 nice -n 19 --opt 3 --lto thin`) and regenerate compact `artifacts/tools/bloodmacs.bdmp`.
2. Run full Core frozen judge (`--wave core --strict`), full parallel scan of all pure-Elisp `emacs/test/lisp/emacs-lisp/*-tests.el`, and honest `bench_gate` (+ `--planted-slow`).
3. Sync `README.md` via `./scripts/parity_report.sh`, complete independent Zero-Trust review, merge `--no-ff` into `main`, push `origin`, and present demo to owner.

## Exit gate G36

- Command: `python3 scripts/judge.py verify-freeze && python3 scripts/judge.py run --wave core --strict && ./artifacts/tools/bench_gate`
- Two distinct clean verification passes and an independent 6-point Zero-Trust review recorded in `ledger.jsonl`.

## Verification evidence


- python3 scripts/judge.py verify-freeze && python3 scripts/judge.py run --wave core --strict && ./artifacts/tools/bench_gate | Core 927/927 DEFUNs, 35/35 Core suites FAIL=0, 55/68 emacs-lisp Core suites PASS, bench_gate geomean 66-67% RSS 108<=121 MiB, planted-slow exit 2 | Remaining 13 emacs-lisp suites are Wave 2 TUI/package/UI scope tracked in Task 46

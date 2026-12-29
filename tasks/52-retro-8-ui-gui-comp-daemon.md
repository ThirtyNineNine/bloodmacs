---
id: "52"
title: "RETRO-8 (UI, Native Comp & Daemon): full 1,516 DEFUN judge --all --strict & Zero-Trust audit"
priority: "P0"
status: pending
value: "Audit full 1,516 DEFUN UI/comp/daemon parity and Zero-Trust link integrity before running full corpus cutover"
depends_on: ["G49", "G50", "G51"]
gate_out: "G52"
tz: ["FR-06", "FR-10", "FR-12", "NFR-01", "NFR-03", "NFR-09", "NFR-10"]
scenarios: ["scenarios/52-retro-8-ui-gui-comp-daemon.feature"]
contracts: ["docs/contracts/acceptance.md", "docs/contracts/perf.md", "docs/contracts/gui-platforms.md"]
files: ["README.md", "TODO.md"]
integration_point: ["cli/main.blood", "scripts/judge.py"]
verify: ["python3 scripts/judge.py verify-freeze", "python3 scripts/judge.py run --all --strict"]
---

## Outcome

Consolidate Wave 3 UI/Extensions (`G49..G51`) on release build, verify `scripts/judge.py run --all --strict` (1,516/1,516 Linux DEFUNs, 49/49 `src-tests` FAIL=0), check `bench_gate --strict-all`, and audit Zero-Trust integrity.

### Paths

- Bad path: when Any missing Linux DEFUN, `src-tests` failure, or `--strict-all` budget violation, then blocks `G52` until resolved; invariant: 100% of all 73 active Linux C-files are live and verified before full 6,914 ERT sweep.
- Happy path: when Release build passes `judge --all --strict`, `bench_gate --strict-all`, and `README.md` sync, then all exit 0 with 1,516/1,516 DEFUNs and 49/49 `src-tests` PASS.

## Subtasks

1. Build release `./artifacts/tools/bloodmacs` (`BLOOD_JOBS=4 BLOOD_THREADS=4 nice -n 19 --opt 3 --lto thin`) and regenerate `.bdmp`.
2. Run `scripts/judge.py run --all --strict`, `./artifacts/tools/bench_gate --strict-all`, and `./scripts/parity_report.sh`.
3. Complete independent Zero-Trust review.

## Exit gate G52

- Command: `python3 scripts/judge.py verify-freeze && python3 scripts/judge.py run --all --strict && ./artifacts/tools/bench_gate --strict-all`
- Two distinct clean verification passes and an independent 6-point Zero-Trust review recorded in `ledger.jsonl`.

## Risks & Critique

- Consolidating Wave 3 subsystems can expose cross-subsystem regressions between `comp.c`, `treesit.c`, `daemon`, and `pgtk`; full `--all --strict` judge verification catches any surface drift.

## Rollback

- Restore `README.md`, `TODO.md`, and the last green release binary/dump from `main` before reopening failing Wave 3 tasks.

## Verification evidence

pending

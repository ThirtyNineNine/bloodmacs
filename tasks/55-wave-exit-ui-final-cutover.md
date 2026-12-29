---
id: "55"
title: "WAVE-EXIT UI Checkpoint & Final Cutover: 6,914 ERT, --strict-all < 1.0x, rollback & release"
priority: "P0"
status: pending
value: "Close Wave 3 UI checkpoint and release cutover after all parity, readiness, and rollback gates pass"
depends_on: ["G53", "G54", "G59"]
gate_out: "G55"
tz: ["FR-01", "FR-02", "FR-03", "FR-04", "FR-05", "FR-06", "FR-07", "FR-08", "FR-09", "FR-10", "FR-11", "FR-12", "NFR-01", "NFR-02", "NFR-03", "NFR-04", "NFR-05", "NFR-06", "NFR-07", "NFR-08", "NFR-09", "NFR-10"]
scenarios: ["scenarios/55-wave-exit-ui-final-cutover.feature"]
contracts: ["docs/contracts/acceptance.md", "docs/contracts/perf.md", "docs/contracts/oracle.md", "docs/contracts/gui-platforms.md"]
files: ["README.md", "TODO.md", "card.json"]
integration_point: ["cli/main.blood", "scripts/readiness_report.sh"]
verify: ["python3 scripts/judge.py verify-freeze", "python3 scripts/judge.py run --all --strict"]
---

## Outcome

Final acceptance and release cutover of Bloodmacs: 1,516/1,516 Linux DEFUNs, 49/49 `src-tests` PASS, 6,914/6,914 unmodified `emacs/test/` ERT PASS, live `-nw` + `pgtk` GUI + `comp.c` + `treesit.c` + `--daemon`, `--strict-all` 66/66 `< 1.0x` and `RSS <= C`, verified rollback, and owner final sign-off.

### Paths

- Bad path: when Any open defect, unverified rollback path, tracker failure, or `--strict-all` violation, then blocks final release cutover until resolved and re-verified; invariant: card acceptance criteria are 100% met with machine-measured proof.
- Happy path: when Final release build passes `judge --all --strict`, 6,914 ERT, `bench_gate --strict-all`, `todo.py validate`, `audit-links`, and independent Zero-Trust final audit, then all exit 0 and release tag is pushed to `origin`.

## Subtasks

1. Run complete final acceptance battery (`judge --all --strict`, 6,914 ERT, `bench_gate --strict-all`, `--planted-slow`, `parity_report.sh`, rollback drill).
2. Complete independent 6-point Zero-Trust final audit and update `README.md`.
3. Merge `--no-ff` into `main`, tag release, push `origin`, and present final report to owner.

## Exit gate G55

- Command: `python3 scripts/judge.py verify-freeze && python3 scripts/judge.py run --all --strict && ./artifacts/tools/bench_gate --strict-all`
- Two distinct clean verification passes and an independent 6-point Zero-Trust review recorded in `ledger.jsonl`.

## Risks & Critique

- Final release cutover requires every tracker gate, readiness axis, and rollback check to be backed by fresh observed outputs rather than cached claims.

## Rollback

- Retain previous release binary (`artifacts/tools/bloodmacs`) and dump (`artifacts/tools/bloodmacs.bdmp`) backup and revert cutover commit on `main` if any post-release check fails.

## Verification evidence

pending

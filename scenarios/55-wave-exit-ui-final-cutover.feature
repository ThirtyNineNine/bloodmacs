Feature: WAVE-EXIT UI Checkpoint & Final Cutover: 6,914 ERT, --strict-all < 1.0x, rollback & release

@bad @P0
Scenario: Bad path 1 — Any open defect, unverified rollback path, tracker failure, or `--strict
  Given live ./artifacts/tools/bloodmacs with unmodified emacs/lisp and oracle
  When Any open defect, unverified rollback path, tracker failure, or `--strict-all` violation
  Then blocks final release cutover until resolved and re-verified
  And invariant: card acceptance criteria are 100% met with machine-measured proof

@happy @P0
Scenario: Happy path 1 — Final release build passes `judge --all --strict`, 6,914 ERT, `bench_gat
  Given live ./artifacts/tools/bloodmacs with unmodified emacs/lisp and oracle
  When Final release build passes `judge --all --strict`, 6,914 ERT, `bench_gate --strict-all`, `todo.py validate`, `audit-links`, and independent Zero-Trust final audit
  Then all exit 0 and release tag is pushed to `origin`

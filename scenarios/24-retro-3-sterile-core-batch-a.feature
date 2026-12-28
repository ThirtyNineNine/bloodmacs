Feature: RETRO-3 (Sterile Core Batch A): release build, bench_gate, Zero-Trust & regression audit

@bad @P0
Scenario: Bad path 1 — Release build or frozen judge regresses any Core suite or `bench_gate` e
  Given live ./artifacts/tools/bloodmacs with unmodified emacs/lisp and oracle
  When Release build or frozen judge regresses any Core suite or `bench_gate` exceeds 0.80x / RSS cap
  Then blocks `G24` until the regression is isolated and fixed
  And invariant: no Batch B work begins on a broken or slow Core baseline

@happy @P0
Scenario: Happy path 1 — `judge --wave core --strict`, `multisession-tests.el` 5/5, `bench_gate`,
  Given live ./artifacts/tools/bloodmacs with unmodified emacs/lisp and oracle
  When `judge --wave core --strict`, `multisession-tests.el` 5/5, `bench_gate`, and `todo.py validate`
  Then all exit 0 with zero regressions and updated `README.md` parity

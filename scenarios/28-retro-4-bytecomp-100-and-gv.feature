Feature: RETRO-4 (Bytecomp 100% & gv): release build, bench_gate, README 100% & Zero-Trust audit

@bad @P0
Scenario: Bad path 1 — Any `bytecomp-tests.el` or `gv-tests.el` failure or `bench_gate` regress
  Given live ./artifacts/tools/bloodmacs with unmodified emacs/lisp and oracle
  When Any `bytecomp-tests.el` or `gv-tests.el` failure or `bench_gate` regression on release build
  Then blocks `G28` until fixed and re-verified
  And invariant: 100% bytecomp parity is verified on the optimized binary before moving to Batch C

@happy @P0
Scenario: Happy path 1 — Release binary passes `bytecomp-tests.el` 111/111, `gv-tests.el` 10/10, 
  Given live ./artifacts/tools/bloodmacs with unmodified emacs/lisp and oracle
  When Release binary passes `bytecomp-tests.el` 111/111, `gv-tests.el` 10/10, `judge --wave core --strict`, and `bench_gate`
  Then all exit 0 with `geomean <= 80%` and `RSS <= C`

Feature: RETRO-5 (Core Stdlib & EIEIO): release build, bench_gate, Zero-Trust & regression audit

@bad @P0
Scenario: Bad path 1 — Any regression in Core `src-tests`, `bytecomp`, `eieio`, `cl-*`, or `ben
  Given live ./artifacts/tools/bloodmacs with unmodified emacs/lisp and oracle
  When Any regression in Core `src-tests`, `bytecomp`, `eieio`, `cl-*`, or `bench_gate` > 0.80x
  Then blocks `G32` until resolved
  And invariant: zero regressions enter the final Core buffer/syntax batch

@happy @P0
Scenario: Happy path 1 — Release binary passes Core judge, `macroexp`, `cconv`, `nadvice`, `cl-ma
  Given live ./artifacts/tools/bloodmacs with unmodified emacs/lisp and oracle
  When Release binary passes Core judge, `macroexp`, `cconv`, `nadvice`, `cl-macs`, `cl-seq`, `eieio`, and `bench_gate`
  Then all exit 0 within memory and speed budgets

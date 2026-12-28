Feature: UI native Elisp compilation (comp.c) & bench_gate --strict-all 66/66 < 1.0x

@bad @P0
Scenario: Bad path 1 — Invalid Elisp form, read-only native-comp cache directory, or interrupte
  Given live ./artifacts/tools/bloodmacs with unmodified emacs/lisp and oracle
  When Invalid Elisp form, read-only native-comp cache directory, or interrupted async native compile
  Then signals exact `native-compiler-error` or falls back to bytecode without corrupting cache
  And invariant: native compiled functions preserve exact Elisp semantics, GC roots, and unwind frames

@happy @P0
Scenario: Happy path 1 — Unmodified `comp-tests.el` and `./artifacts/tools/bench_gate --strict-al
  Given live ./artifacts/tools/bloodmacs with unmodified emacs/lisp and oracle
  When Unmodified `comp-tests.el` and `./artifacts/tools/bench_gate --strict-all`
  Then pass 100% with every single one of 66 workloads `< 1.0x` vs GNU Emacs 32.0.50

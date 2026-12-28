Feature: UI full emacs/test/ corpus (6,914 ERT unmodified) & PGO/LTO release optimization

@bad @P0
Scenario: Bad path 1 — Any unexpected ERT failure in `emacs/test/` or PGO build slowdown/RSS re
  Given live ./artifacts/tools/bloodmacs with unmodified emacs/lisp and oracle
  When Any unexpected ERT failure in `emacs/test/` or PGO build slowdown/RSS regression
  Then fixes root C-primitive defect in Blood without touching `emacs/test/` or adding `compat/` shims
  And invariant: read-only oracle corpus stays 100% unmodified

@happy @P0
Scenario: Happy path 1 — Full `emacs/test/` corpus (6,914 ERT) and PGO/LTO `bench_gate --strict-a
  Given live ./artifacts/tools/bloodmacs with unmodified emacs/lisp and oracle
  When Full `emacs/test/` corpus (6,914 ERT) and PGO/LTO `bench_gate --strict-all`
  Then pass 100% matching GNU Emacs 32.0.50 and beating C on 66/66 workloads

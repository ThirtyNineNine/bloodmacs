Feature: Core eval_spill & eval_builtin_inner parity (aliases, :success, SymWithPos, bt_frames)

@bad @P0
Scenario: Bad path 1 — Deep recursion (>= 256 frames) invoking a special-form alias (e.g. inlin
  Given live ./artifacts/tools/bloodmacs with unmodified emacs/lisp and oracle
  When Deep recursion (>= 256 frames) invoking a special-form alias (e.g. inline) or SymWithPos head
  Then eval_spill resolves alias chains, unwraps SymWithPos, and pushes bt_frames without void-function error
  And invariant: eval_spill and eval_inner share identical dispatch and backtrace semantics

@bad @P0
Scenario: Bad path 2 — Deep condition-case with :success handler or eval_builtin_inner backtrac
  Given live ./artifacts/tools/bloodmacs with unmodified emacs/lisp and oracle
  When Deep condition-case with :success handler or eval_builtin_inner backtrace capture
  Then passes live arg_base instead of 0 and executes :success cleanly on normal return
  And invariant: zero dropped backtrace frames or stale stack offsets across depth >= 256

@happy @P0
Scenario: Happy path 1 — Recursive Elisp stress test at depth 300 with inline, condition-case :su
  Given live ./artifacts/tools/bloodmacs with unmodified emacs/lisp and oracle
  When Recursive Elisp stress test at depth 300 with inline, condition-case :success, and mapbacktrace
  Then produces identical output and backtrace frames to GNU Emacs 32.0.50

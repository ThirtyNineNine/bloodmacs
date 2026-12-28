Feature: Core function-put, function-attributes, mountpoint & gv-tests.el 10/10 (bytecomp 111/111)

@bad @P0
Scenario: Bad path 1 — `function-put` / `gv` property lookup or `byte-compile` destination acro
  Given live ./artifacts/tools/bloodmacs with unmodified emacs/lisp and oracle
  When `function-put` / `gv` property lookup or `byte-compile` destination across filesystem mountpoint
  Then preserves symbol plist order, function attributes, and cross-device rename fallback (`EXDEV` -> copy+delete)
  And invariant: zero silent plist loss or failed cross-device `.elc` atomic writes

@bad @P0
Scenario: Bad path 2 — Compiling source containing unescaped character literals
  Given live ./artifacts/tools/bloodmacs with unmodified emacs/lisp and oracle
  When Compiling source containing unescaped character literals
  Then emits exact GNU Emacs 32.0.50 byte-compiler warnings without aborting compilation
  And invariant: diagnostic messages and warning locations match Emacs 32

@happy @P0
Scenario: Happy path 1 — Unmodified `bytecomp-tests.el` (111/111) and `gv-tests.el` (10/10)
  Given live ./artifacts/tools/bloodmacs with unmodified emacs/lisp and oracle
  When Unmodified `bytecomp-tests.el` (111/111) and `gv-tests.el` (10/10)
  Then pass 100% with 0 unexpected failures

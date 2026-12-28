Feature: Core bytecomp resolve_fun SymWithPos, byte-op-error-backtrace & fun-value-as-head

@bad @P0
Scenario: Bad path 1 — Calling a function or macro via a `SymWithPos` or defalias chain during 
  Given live ./artifacts/tools/bloodmacs with unmodified emacs/lisp and oracle
  When Calling a function or macro via a `SymWithPos` or defalias chain during eager macro-expansion
  Then `resolve_fun` unwraps `SymWithPos` and resolves aliases without signaling false `void-function`
  And invariant: position-wrapped symbols behave identically to bare symbols in function position

@bad @P0
Scenario: Bad path 2 — Byte-code opcode signaling `wrong-type-argument` or calling a non-functi
  Given live ./artifacts/tools/bloodmacs with unmodified emacs/lisp and oracle
  When Byte-code opcode signaling `wrong-type-argument` or calling a non-function value as head
  Then produces exact Emacs 32 error predicate and records accurate bytecode backtrace frames
  And invariant: backtrace frame arguments and error symbols match GNU Emacs 32.0.50 1:1

@happy @P0
Scenario: Happy path 1 — `test-eager-load-macro-expand-defalias`, `bytecomp--byte-op-error-backtr
  Given live ./artifacts/tools/bloodmacs with unmodified emacs/lisp and oracle
  When `test-eager-load-macro-expand-defalias`, `bytecomp--byte-op-error-backtrace`, and `bytecomp--fun-value-as-head`
  Then all 3 pass 100% against unmodified `bytecomp-tests.el`

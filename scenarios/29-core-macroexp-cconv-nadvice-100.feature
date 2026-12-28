Feature: Core macroexp (6/6), cconv (18/18) & nadvice (13/13) closure/advice parity

@bad @P0
Scenario: Bad path 1 — Closure conversion or advice wrapping with dynamic/lexical edge cases or
  Given live ./artifacts/tools/bloodmacs with unmodified emacs/lisp and oracle
  When Closure conversion or advice wrapping with dynamic/lexical edge cases or macro expansion errors
  Then preserves exact lexical capture, interactive form propagation, and error signals
  And invariant: zero leaked lexical bindings or lost advice metadata

@happy @P0
Scenario: Happy path 1 — Unmodified `macroexp-tests.el`, `cconv-tests.el`, and `nadvice-tests.el`
  Given live ./artifacts/tools/bloodmacs with unmodified emacs/lisp and oracle
  When Unmodified `macroexp-tests.el`, `cconv-tests.el`, and `nadvice-tests.el`
  Then pass 100% (6/6, 18/18, 13/13) with 0 unexpected failures

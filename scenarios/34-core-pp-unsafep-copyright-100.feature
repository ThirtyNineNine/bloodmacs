Feature: Core pp (5/5), unsafep (5/5) & copyright (4/4) printer/editing parity

@bad @P0
Scenario: Bad path 1 — Pretty-printing circular/quoted structures or regex/buffer edits in `cop
  Given live ./artifacts/tools/bloodmacs with unmodified emacs/lisp and oracle
  When Pretty-printing circular/quoted structures or regex/buffer edits in `copyright` / `unsafep`
  Then matches GNU Emacs 32.0.50 printed output, safe-form classification, and buffer mutations exactly
  And invariant: printer respects `print-circle`/`print-quoted` and buffer edits preserve markers/point

@happy @P0
Scenario: Happy path 1 — Unmodified `pp-tests.el` (5/5), `unsafep-tests.el` (5/5), and `copyright
  Given live ./artifacts/tools/bloodmacs with unmodified emacs/lisp and oracle
  When Unmodified `pp-tests.el` (5/5), `unsafep-tests.el` (5/5), and `copyright-tests.el` (4/4)
  Then pass 100% with 0 unexpected failures

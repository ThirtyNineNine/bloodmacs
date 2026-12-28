Feature: Core syntax (1/1), lisp (36/36) & lisp-mode (25/25) parse-partial-sexp parity

@bad @P0
Scenario: Bad path 1 — Unbalanced parens, nested comments, or `syntax-table` text properties at
  Given live ./artifacts/tools/bloodmacs with unmodified emacs/lisp and oracle
  When Unbalanced parens, nested comments, or `syntax-table` text properties at buffer boundaries
  Then `scan-sexps` / `parse-partial-sexp` signals `scan-error` with exact 3-element `(msg start end)` data or returns exact 10-element state list
  And invariant: point and narrowing invariants remain intact on every scan error

@happy @P0
Scenario: Happy path 1 — Unmodified `syntax-tests.el` (1/1), `lisp-tests.el` (36/36), and `lisp-m
  Given live ./artifacts/tools/bloodmacs with unmodified emacs/lisp and oracle
  When Unmodified `syntax-tests.el` (1/1), `lisp-tests.el` (36/36), and `lisp-mode-tests.el` (25/25)
  Then pass 100% matching GNU Emacs 32.0.50

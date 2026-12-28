Feature: Core eieio-tests.el (46/46) Record type-error & cl-struct/oclosure parity

@bad @P0
Scenario: Bad path 1 — Passing a non-record, wrong record type, or out-of-range slot index to `
  Given live ./artifacts/tools/bloodmacs with unmodified emacs/lisp and oracle
  When Passing a non-record, wrong record type, or out-of-range slot index to `aref`/`aset`/EIEIO primitives
  Then signals exact `(wrong-type-argument ...)` or `(args-out-of-range ...)` matching GNU Emacs 32.0.50
  And invariant: records never alias plain vectors in predicates or error handlers

@happy @P0
Scenario: Happy path 1 — Unmodified `eieio-tests.el` (46/46)
  Given live ./artifacts/tools/bloodmacs with unmodified emacs/lisp and oracle
  When Unmodified `eieio-tests.el` (46/46)
  Then passes 46/46 with 0 unexpected failures

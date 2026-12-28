Feature: Core cl-macs (79/79), cl-seq (61/61) & cl-generic Core parity

@bad @P0
Scenario: Bad path 1 — Sequence/alist/plist mutation or generic dispatch error paths in `cl-seq
  Given live ./artifacts/tools/bloodmacs with unmodified emacs/lisp and oracle
  When Sequence/alist/plist mutation or generic dispatch error paths in `cl-seq` / `cl-macs` / `cl-generic`
  Then signals exact GNU Emacs 32.0.50 error types without aborting or returning wrong rc=2
  And invariant: all Core CL primitives honor exact Emacs 32 type checks and equality semantics

@happy @P0
Scenario: Happy path 1 — Unmodified `cl-macs-tests.el` (79/79), `cl-seq-tests.el` (61/61), and Co
  Given live ./artifacts/tools/bloodmacs with unmodified emacs/lisp and oracle
  When Unmodified `cl-macs-tests.el` (79/79), `cl-seq-tests.el` (61/61), and Core `cl-generic-tests.el`
  Then pass 100% with 0 unexpected Core failures

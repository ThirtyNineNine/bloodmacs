Feature: Core SQLite UPSERT (ON CONFLICT DO UPDATE) & multisession-tests.el 5/5 parity

@bad @P0
Scenario: Bad path 1 — UPSERT targeting a conflicting primary/unique key with `excluded.<col>` 
  Given live ./artifacts/tools/bloodmacs with unmodified emacs/lisp and oracle
  When UPSERT targeting a conflicting primary/unique key with `excluded.<col>` expressions or invalid column
  Then updates conflicting row atomically or raises `sqlite-error` on invalid SQL/column
  And invariant: table state remains consistent with zero duplicate keys or partial writes

@bad @P0
Scenario: Bad path 2 — Read-only or closed SQLite handle receiving UPSERT
  Given live ./artifacts/tools/bloodmacs with unmodified emacs/lisp and oracle
  When Read-only or closed SQLite handle receiving UPSERT
  Then signals `sqlite-error` cleanly without panicking or corrupting DB state
  And invariant: closed/read-only handles never mutate underlying files

@happy @P0
Scenario: Happy path 1 — Unmodified `emacs/test/lisp/emacs-lisp/multisession-tests.el`
  Given live ./artifacts/tools/bloodmacs with unmodified emacs/lisp and oracle
  When Unmodified `emacs/test/lisp/emacs-lisp/multisession-tests.el`
  Then passes 5/5 expected, 0 unexpected, matching GNU Emacs 32.0.50

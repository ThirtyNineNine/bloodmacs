Feature: TUI minibuf.c & completion primitives (minibuf-tests.el 100%)

@bad @P0
Scenario: Bad path 1 — Invalid completion tables, predicate errors, or aborting recursive minib
  Given live ./artifacts/tools/bloodmacs with unmodified emacs/lisp and oracle
  When Invalid completion tables, predicate errors, or aborting recursive minibuffer sessions
  Then signals exact Emacs 32 errors and restores previous buffer/minibuffer depth cleanly
  And invariant: minibuffer depth counter never leaks across throws or quits

@happy @P0
Scenario: Happy path 1 — Unmodified `emacs/test/src/minibuf-tests.el`
  Given live ./artifacts/tools/bloodmacs with unmodified emacs/lisp and oracle
  When Unmodified `emacs/test/src/minibuf-tests.el`
  Then passes 100% matching GNU Emacs 32.0.50

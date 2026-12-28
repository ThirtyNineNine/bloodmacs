Feature: TUI keyboard.c & kbd primitives (keyboard-tests.el / kbd-tests.el 100%)

@bad @P0
Scenario: Bad path 1 — Malformed event vectors, recursive edit quit (`C-g`), or empty/invalid k
  Given live ./artifacts/tools/bloodmacs with unmodified emacs/lisp and oracle
  When Malformed event vectors, recursive edit quit (`C-g`), or empty/invalid keyboard macros
  Then handles `quit` unwinding and signals exact Emacs 32 errors without deadlocking input queue
  And invariant: specpdl and unread event queues unwind cleanly on every error/quit

@happy @P0
Scenario: Happy path 1 — Unmodified `emacs/test/src/keyboard-tests.el` and `kbd-tests.el`
  Given live ./artifacts/tools/bloodmacs with unmodified emacs/lisp and oracle
  When Unmodified `emacs/test/src/keyboard-tests.el` and `kbd-tests.el`
  Then pass 100% matching GNU Emacs 32.0.50

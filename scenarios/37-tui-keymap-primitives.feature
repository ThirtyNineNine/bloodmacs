Feature: TUI keymap.c primitives & keymap-tests.el 100% parity

@bad @P0
Scenario: Bad path 1 — Cyclic parent keymap inheritance (`set-keymap-parent`), invalid key sequ
  Given live ./artifacts/tools/bloodmacs with unmodified emacs/lisp and oracle
  When Cyclic parent keymap inheritance (`set-keymap-parent`), invalid key sequences, or remapped commands
  Then signals exact Emacs 32 errors without infinite loops or memory corruption
  And invariant: keymap lookup always terminates and preserves keymap GC roots

@happy @P0
Scenario: Happy path 1 — Unmodified `emacs/test/src/keymap-tests.el`
  Given live ./artifacts/tools/bloodmacs with unmodified emacs/lisp and oracle
  When Unmodified `emacs/test/src/keymap-tests.el`
  Then passes 100% matching GNU Emacs 32.0.50

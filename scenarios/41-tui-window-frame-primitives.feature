Feature: TUI window.c & frame.c primitives (window-tests.el / frame-tests.el 100%)

@bad @P0
Scenario: Bad path 1 — Deleting the sole window/frame, splitting below minimum dimensions, or o
  Given live ./artifacts/tools/bloodmacs with unmodified emacs/lisp and oracle
  When Deleting the sole window/frame, splitting below minimum dimensions, or operating on dead window/frame handles
  Then signals exact Emacs 32 errors (`error`, `wrong-type-argument`) without corrupting window tree invariants
  And invariant: every live frame always retains a valid root/selected window and minibuffer window

@happy @P0
Scenario: Happy path 1 — Unmodified `window-tests.el` and `frame-tests.el`
  Given live ./artifacts/tools/bloodmacs with unmodified emacs/lisp and oracle
  When Unmodified `window-tests.el` and `frame-tests.el`
  Then pass 100% matching GNU Emacs 32.0.50

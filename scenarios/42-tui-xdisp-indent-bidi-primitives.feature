Feature: TUI xdisp.c, dispnew.c, indent.c & bidi.c primitives (bidi-tests.el / xdisp-tests.el 100%)

@bad @P0
Scenario: Bad path 1 — Deeply nested bidi isolates, invalid display specs, or zero-width/narrow
  Given live ./artifacts/tools/bloodmacs with unmodified emacs/lisp and oracle
  When Deeply nested bidi isolates, invalid display specs, or zero-width/narrowed buffers during `vertical-motion`/`format-mode-line`
  Then terminates in bounded time and matches GNU Emacs 32.0.50 column/motion/bidi outputs
  And invariant: redisplay never panics or loops infinitely on malformed display properties

@happy @P0
Scenario: Happy path 1 — Unmodified `bidi-tests.el`, `xdisp-tests.el`, and `indent-tests.el`
  Given live ./artifacts/tools/bloodmacs with unmodified emacs/lisp and oracle
  When Unmodified `bidi-tests.el`, `xdisp-tests.el`, and `indent-tests.el`
  Then pass 100% matching GNU Emacs 32.0.50

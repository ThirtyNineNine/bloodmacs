Feature: TUI live interactive bloodmacs -nw command-loop over Vm (remove cli/tty_app.blood stub)

@bad @P0
Scenario: Bad path 1 — `bloodmacs -nw` receiving invalid UTF-8 keys, `C-g` quit, `SIGWINCH`, or
  Given live ./artifacts/tools/bloodmacs with unmodified emacs/lisp and oracle
  When `bloodmacs -nw` receiving invalid UTF-8 keys, `C-g` quit, `SIGWINCH`, or `ENOSPC` during `C-x C-s`
  Then handles errors in the Elisp command-loop without crashing, corrupting files, or leaving terminal in raw mode
  And invariant: zero standalone `cli/tty_app.blood` stub remains in the repository

@happy @P0
Scenario: Happy path 1 — PTY-driven `bloodmacs -nw` session opening, editing, saving, running `M-
  Given live ./artifacts/tools/bloodmacs with unmodified emacs/lisp and oracle
  When PTY-driven `bloodmacs -nw` session opening, editing, saving, running `M-x`, and exiting with `C-x C-c`
  Then behaves identically to GNU Emacs 32.0.50 `-nw` with clean terminal restore

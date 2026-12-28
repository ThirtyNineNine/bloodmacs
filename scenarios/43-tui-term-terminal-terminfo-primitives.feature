Feature: TUI term.c, terminal.c, cm.c & terminfo primitives (term-tests.el 100%)

@bad @P0
Scenario: Bad path 1 — Unknown `TERM`, missing terminfo entry, non-TTY pipe stdin/stdout, or `S
  Given live ./artifacts/tools/bloodmacs with unmodified emacs/lisp and oracle
  When Unknown `TERM`, missing terminfo entry, non-TTY pipe stdin/stdout, or `SIGWINCH` resize race
  Then degrades cleanly to dumb/fallback TTY capabilities and restores terminal mode on exit/error
  And invariant: raw termios state is always restored on normal exit or signal unwind

@happy @P0
Scenario: Happy path 1 — All TUI `emacs/test/src/*-tests.el` suites and `scripts/judge.py run --w
  Given live ./artifacts/tools/bloodmacs with unmodified emacs/lisp and oracle
  When All TUI `emacs/test/src/*-tests.el` suites and `scripts/judge.py run --wave tui --strict`
  Then pass 100% with 369/369 TUI DEFUNs wired

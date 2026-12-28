Feature: WAVE-EXIT TUI Checkpoint: 100% TUI src-tests, live -nw, packages, Doom -nw & bench_gate, owner demo

@bad @P0
Scenario: Bad path 1 — Any TUI test failure, `cli/tty_app.blood` remnant, `bench_gate` regressi
  Given live ./artifacts/tools/bloodmacs with unmodified emacs/lisp and oracle
  When Any TUI test failure, `cli/tty_app.blood` remnant, `bench_gate` regression, or Doom mention in `README.md`
  Then blocks `G48` and prevents Wave 3 UI from starting
  And invariant: Wave 2 delivers a complete, usable terminal Emacs replacement before GUI work starts

@happy @P0
Scenario: Happy path 1 — Release build passes Core+TUI frozen judge, live `-nw` PTY verification,
  Given live ./artifacts/tools/bloodmacs with unmodified emacs/lisp and oracle
  When Release build passes Core+TUI frozen judge, live `-nw` PTY verification, packages, internal Doom `-nw`, and honest `bench_gate`
  Then all exit 0 and `README.md` reports 100% Core + 100% TUI Checkpoint

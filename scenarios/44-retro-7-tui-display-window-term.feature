Feature: RETRO-7 (TUI Display/Window/Term): full TUI judge --strict, bench_gate & Zero-Trust audit

@bad @P0
Scenario: Bad path 1 — Any missing TUI DEFUN, TUI `src-tests` failure, or `bench_gate` regressi
  Given live ./artifacts/tools/bloodmacs with unmodified emacs/lisp and oracle
  When Any missing TUI DEFUN, TUI `src-tests` failure, or `bench_gate` regression
  Then blocks `G44` before live `-nw` integration begins
  And invariant: all 369 TUI DEFUNs are live and verified before removing `cli/tty_app.blood`

@happy @P0
Scenario: Happy path 1 — Release build passes `--wave core --strict`, `--wave tui --strict`, `ben
  Given live ./artifacts/tools/bloodmacs with unmodified emacs/lisp and oracle
  When Release build passes `--wave core --strict`, `--wave tui --strict`, `bench_gate`, and `README.md` sync
  Then all exit 0 with 100% Core+TUI C-primitive coverage

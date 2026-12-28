Feature: TUI internal unmodified Doom Emacs -nw gate (doom sync/doctor/-nw & subprocess bench_gate)

@bad @P0
Scenario: Bad path 1 — Missing Doom profile, broken autoload, or timeout during `bin/doom sync`
  Given live ./artifacts/tools/bloodmacs with unmodified emacs/lisp and oracle
  When Missing Doom profile, broken autoload, or timeout during `bin/doom sync` / `bin/doom doctor`
  Then surfaces exact Elisp/CLI error with zero modifications to `/home/veschin/.config/emacs` or `/home/veschin/.config/doom`
  And invariant: public `README.md` contains zero references to Doom Emacs

@happy @P0
Scenario: Happy path 1 — Unmodified `bin/doom sync`, `bin/doom doctor`, and `-nw` startup on `./a
  Given live ./artifacts/tools/bloodmacs with unmodified emacs/lisp and oracle
  When Unmodified `bin/doom sync`, `bin/doom doctor`, and `-nw` startup on `./artifacts/tools/bloodmacs`
  Then pass cleanly and beat GNU Emacs 32.0.50 on honest subprocess wall time and RSS

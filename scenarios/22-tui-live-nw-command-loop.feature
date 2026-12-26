Feature: 22 Живой интерактивный `bloodmacs -nw` поверх `Vm` (удаление автономной заглушки `cli/tty_app.blood`)

  @P1 @bad
  Scenario: Terminal state is always restored on crash, EOF, or Lisp error in -nw
    Given a PTY session running bloodmacs -nw with malformed input or Lisp error
    When the error occurs or EOF arrives
    Then termios is restored cleanly and Lisp errors report to echo area without crash
    And invariant: zero raw-mode terminal corruption on any exit path

  @P1 @happy
  Scenario: Interactive bloodmacs -nw runs live Elisp command-loop over Vm
    Given a PTY session driving bloodmacs -nw
    When the user runs M-:, M-x, C-x C-f, C-x 2, edits text, saves with C-x C-s, and exits with C-x C-c
    Then all commands dispatch through real Elisp keymaps and Vm and save the file cleanly
    And invariant: zero hardcoded notebook stubs remain in cli/tty_app.blood

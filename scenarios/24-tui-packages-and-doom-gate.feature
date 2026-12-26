Feature: 24 Экосистема пакетов и внутренний гейт Doom `-nw`: `startup`, `package`, `use-package`, `straight`, `doom`

  @P1 @bad
  Scenario: Any Doom patch, compat shim, or public README leak rejects task 24
    Given a failing Doom load or package error
    When a fix attempts to patch Doom, add a compat/ shim, or write Doom into README.md
    Then Zero-Trust review rejects the branch
    And invariant: Doom stays read-only and absent from public README.md

  @P1 @happy
  Scenario: Unmodified package managers and real Doom Emacs run faster than C Emacs
    Given unmodified emacs/lisp package suites and read-only /home/veschin/.config/emacs
    When bloodmacs runs package/use-package/straight tests and bin/doom sync, doctor, and -nw
    Then all exit 0 and subprocess bench_gate is < 1.0x vs GNU Emacs 32.0.50
    And invariant: 100% real unmodified upstream Elisp runs out of the box

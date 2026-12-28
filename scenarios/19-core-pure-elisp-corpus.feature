Feature: 19 Pure Elisp Verification: `emacs/test/lisp/emacs-lisp/*-tests.el` (1,161 Unmodified ERT Tests)

  @P0 @bad
  Scenario: Any attempt to paper over Elisp failures with compat clones is rejected
    Given a failing test in emacs/test/lisp/emacs-lisp/
    When a fix is proposed outside core C-primitives or bytecode VM
    Then review rejects any compat/ or .el clone
    And invariant: all unmodified emacs/lisp/ files run verbatim

  @P0 @happy
  Scenario: Standard emacs/lisp/emacs-lisp corpus runs 100% unmodified
    Given unmodified emacs/lisp/ and emacs/test/lisp/emacs-lisp/*-tests.el
    When bloodmacs -Q --batch runs ERT batch across the corpus
    Then all suites pass with 0 unexpected and faster than C Emacs
    And invariant: FR-11 holds with zero .el rewrites in Blood

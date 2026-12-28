# src: emacs/src/lread.c; emacs/src/eval.c; emacs/lisp/emacs-lisp/macroexp.el; emacs/lisp/emacs-lisp/backquote.el
# tests: emacs/test/src/lread-tests.el; emacs/test/lisp/emacs-lisp/macroexp-tests.el; emacs/test/lisp/emacs-lisp/backquote-tests.el
Feature: P0.A-07 Macros, Backquote, `macroexp`, `load`/`require`/`autoload`, and `load-history`
  @bad @P0
  Scenario: Error or cyclic require leaves a half-loaded feature or corrupted load-history
    Given a missing file, an A->B->A cycle, or an error mid-file
    When load and require are executed
    Then the feature is marked as loaded or load-history is corrupted
    And invariant: errors match the oracle 1:1 with no half-loaded state
  @bad @P0
  Scenario: Wrong .el vs .elc selection under load-prefer-newer and load-suffixes
    Given a .el/.elc pair with different mtimes under load-prefer-newer nil/t
    When load is called
    Then the wrong file is loaded or load-path order is violated
    And invariant: file selection and mtime logic match GNU Emacs 32.0.50 1:1
  @bad @P0
  Scenario: Infinite macro expansion or autoload failure
    Given a recursive defmacro and an autoload targeting a missing/corrupt file
    When macroexpand or an autoload call is executed
    Then a hang, stack overflow, or corruption of the autoload definition occurs
    And invariant: expansion limit/error and autoload preservation match the oracle 1:1
  @bad @P0
  Scenario: load and macroexpand speed >= 1.0x vs GNU Emacs C
    Given bench-gate loading and macro-expanding real files from emacs/lisp/emacs-lisp/
    When timing is compared against GNU Emacs C
    Then Blood is >= 1.0x vs C
    And invariant: load and macroexpand are strictly < 1.0x vs C
  @bad @P0
  Scenario: Retrospective and profiling (P0.A-07)
    Given the task pair is complete as acceptance candidates
    When RETRO-3 runs after tasks 06-07: profile primitives, `load`, and `macroexpand` against C and eliminate hot allocations
    Then open findings, an unprofiled hot path, or bench-gate >= 1.0x vs C remain
    And invariant: zero open defects, before/after profiles recorded, and bench-gate exits 0
  @happy @P0
  Scenario: Macros, Backquote, `macroexp`, `load`/`require`/`autoload`, and `load-history` — 1:1 parity and < 1.0x vs C performance
    Given the frozen GNU Emacs 32.0.50 oracle and reference inputs/ERT (emacs/test/src/lread-tests.el; emacs/test/lisp/emacs-lisp/macroexp-tests.el; emacs/test/lisp/emacs-lisp/backquote-tests.el)
    When differential tests and bench-gate --opt 3 --lto thin are executed
    Then macros, backquote, `load`/`require`/`autoload`, and `load-history` match the oracle and run faster than C.
    And bench-gate returns 0 (all timing metrics < 1.0x vs C, RSS <= C)

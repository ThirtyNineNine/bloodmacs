# src: emacs/lisp/emacs-lisp/cconv.el; emacs/lisp/emacs-lisp/macroexp.el; emacs/lisp/emacs-lisp/bytecomp.el
# tests: direct differential cconv/macroexp/warnings tests against GNU Emacs (without buffer dependency)
Feature: P0.B-10 Native Blood Elisp Compiler Frontend: macroexp, `cconv`, and IR
  @bad @P0
  Scenario: Mutable captured variable or special variable is misclassified
    Given closures with setq on an outer variable, mixed lexical/dynamic bindings, and defvar
    When cconv analysis runs
    Then a mutable captured variable is not boxed in a cell or a special variable is placed in a lexical slot
    And invariant: capture table and warnings match GNU Emacs 32.0.50 cconv.el 1:1
  @bad @P0
  Scenario: Wrong evaluation order for eval-when-compile / eval-and-compile / define-inline
    Given a macro defined in eval-when-compile and used within the same file
    When the frontend macro-expands the file
    Then the macro is invisible at compile time or leaks into runtime in violation of the contract
    And invariant: compile-time scope and side effects match the oracle 1:1
  @bad @P0
  Scenario: Cyclic macro or malformed arglist signature in a compiled file
    Given a malformed defun, infinite macro expansion, or invalid arglist
    When the frontend runs
    Then a hang or missed diagnostic occurs
    And invariant: diagnostics and error codes match the oracle 1:1 with no state leaks
  @bad @P0
  Scenario: Frontend runtime >= 1.0x vs GNU Emacs bytecomp.el
    Given bench-gate running macroexp+cconv over emacs/lisp/emacs-lisp/ files
    When timing is compared against GNU Emacs
    Then the frontend is >= 1.0x vs Emacs
    And invariant: frontend runtime is strictly < 1.0x vs Emacs
  @happy @P0
  Scenario: Native Blood Elisp Compiler Frontend: macroexp, `cconv`, and IR — 1:1 parity and < 1.0x vs C performance
    Given the frozen GNU Emacs 32.0.50 oracle and reference inputs/ERT (direct differential cconv/macroexp/warnings tests against GNU Emacs without buffer dependency)
    When differential tests and bench-gate --opt 3 --lto thin are executed
    Then the native Blood frontend and `cconv` build exact IR and 1:1 warnings significantly faster than `bytecomp.el`.
    And bench-gate returns 0 (all timing metrics < 1.0x vs C, RSS <= C)

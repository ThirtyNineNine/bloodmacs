# src: emacs/lisp/emacs-lisp/bytecomp.el; emacs/lisp/emacs-lisp/comp-common.el
# tests: cross-validation .elc test Blood<->Emacs 32 + non-buffer bytecomp/byte-opt/bytecode ERT
Feature: P0.B-12 Bidirectional `.elc` Gate (`Blood <-> Emacs 32`) and MVP-2 Exit
  @bad @P0
  Scenario: .elc produced by Blood fails to load or diverges in GNU Emacs 32.0.50
    Given a set of emacs/lisp/emacs-lisp/*.el modules compiled by bloodmacs
    When loaded and executed in reference GNU Emacs 32.0.50
    Then an .elc format error or result divergence occurs
    And invariant: 100% bidirectional binary .elc compatibility between Blood and GNU Emacs 32
  @bad @P0
  Scenario: Wrong warning categories or exit code under byte-compile-error-on-warn
    Given files emitting warnings with byte-compile-error-on-warn set to nil/t
    When batch-byte-compile runs
    Then the exit code or diagnostics differ from the oracle
    And invariant: exit code and warnings match GNU Emacs 1:1
  @bad @P0
  Scenario: .elc compilation or execution >= 1.0x vs GNU Emacs
    Given bench-gate compiling and running a suite of .elc files
    When bloodmacs is compared against oracle emacs
    Then any measurement is >= 1.0x vs Emacs
    And invariant: compilation and execution are strictly < 1.0x vs Emacs in both time and RSS
  @happy @P0
  Scenario: Bidirectional `.elc` Gate (`Blood <-> Emacs 32`) and MVP-2 Exit — 1:1 parity and < 1.0x vs C performance
    Given the frozen GNU Emacs 32.0.50 oracle and reference inputs/ERT (cross-validation .elc test Blood<->Emacs 32 + non-buffer bytecomp/byte-opt/bytecode ERT)
    When differential tests and bench-gate --opt 3 --lto thin are executed
    Then **MVP-2 is ready**: the full native Elisp compiler and bytecode VM interoperate bidirectionally with GNU Emacs 32 and run faster than it.
    And bench-gate returns 0 (all timing metrics < 1.0x vs C, RSS <= C)

# src: emacs/src/emacs.c; emacs/lisp/startup.el; emacs/lisp/emacs-lisp/ert.el
# tests: emacs/test/src/eval-tests.el; data-tests.el; fns-tests.el; floatfns-tests.el; lread-tests.el; print-tests.el
Feature: P0.A-08 CLI `--batch`/`--eval` and MVP-1 Gate: Real Oracle ERT Suites Faster Than C
  @bad @P0
  Scenario: Unknown flag, error in --eval, or missing file in -l
    Given invalid CLI arguments, (error "boom") in --eval, and a nonexistent file in -l
    When bloodmacs --batch is invoked
    Then a wrong exit code, lost stderr, or panic occurs
    And invariant: exit code and diagnostics match GNU Emacs 32.0.50 1:1 with zero panics
  @bad @P0
  Scenario: Wrong execution order of flags (-L, -l, --eval, -f) and --
    Given a combination of -L dir -l file --eval form -f fn -- extra
    When bloodmacs --batch is invoked
    Then execution order or command-line-args-left is violated
    And invariant: evaluation order and command-line-args-left match the oracle 1:1
  @bad @P0
  Scenario: MVP-1 ERT divergence or bench-gate failure (< 1.0x vs C)
    Given a full differential MVP-1 ERT run and cold-start benchmark
    When bloodmacs --batch is compared against oracle emacs --batch
    Then any ERT fails or any timing/RSS measurement is >= 1.0x vs C
    And invariant: 100% of MVP-1 ERT suites are green, and cold-start plus suite runtime are < 1.0x vs C
  @happy @P0
  Scenario: CLI `--batch`/`--eval` and MVP-1 Gate: Real Oracle ERT Suites Faster Than C — 1:1 parity and < 1.0x vs C performance
    Given the frozen GNU Emacs 32.0.50 oracle and reference inputs/ERT (emacs/test/src/eval-tests.el; data-tests.el; fns-tests.el; floatfns-tests.el; lread-tests.el; print-tests.el)
    When differential tests and bench-gate --opt 3 --lto thin are executed
    Then **MVP-1 is ready**: `bloodmacs --batch` runs real Elisp and frozen ERT suites 1:1 faster than GNU Emacs C.
    And bench-gate returns 0 (all timing metrics < 1.0x vs C, RSS <= C)

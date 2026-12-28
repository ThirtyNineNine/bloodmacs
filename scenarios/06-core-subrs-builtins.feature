# src: emacs/src/data.c; emacs/src/fns.c; emacs/src/floatfns.c; emacs/src/bignum.c
# tests: emacs/test/src/data-tests.el; emacs/test/src/fns-tests.el; emacs/test/src/floatfns-tests.el
Feature: P0.A-06 Core C Built-in Primitives (`data`, `fns`, `arith`, Lists, Vectors, Strings)
  @bad @P0
  Scenario: Destructive operations (nconc, nreverse, sort, aset) on cycles or out-of-bounds indices
    Given a cyclic list, improper list, out-of-range index, or wrong type
    When nconc, nreverse, sort, nth, aref, aset, and substring are called
    Then a hang, out-of-bounds panic, or wrong error symbol occurs
    And invariant: circular-list/args-out-of-range/wrong-type-argument match the oracle 1:1
  @bad @P0
  Scenario: Division by zero, bit shifts, and mixed fixnum/bignum/float arithmetic
    Given 0, negative shifts, bignum+float, Inf/NaN, and mod/%/floor/ceiling/truncate/round
    When arithmetic and math primitives are called
    Then a Blood compiler trap or rounding/sign divergence from the oracle occurs
    And invariant: arith-error/range-error and rounding match GNU Emacs 32.0.50 1:1
  @bad @P0
  Scenario: equal on deep and cyclic graphs
    Given two cyclic cons/vector/string/hash-table graphs
    When equal is called
    Then a stack overflow or hang occurs
    And invariant: equal terminates in finite time and matches the oracle 1:1
  @bad @P0
  Scenario: Core primitive speed >= 1.0x vs GNU Emacs C
    Given bench-gate on sort 10k, assq/memq, concat, mapcar, and arith loop
    When timing and allocations are compared against GNU Emacs C
    Then any primitive is >= 1.0x vs C
    And invariant: all measured primitives are strictly < 1.0x vs C
  @happy @P0
  Scenario: Core C Built-in Primitives (`data`, `fns`, `arith`, Lists, Vectors, Strings) — 1:1 parity and < 1.0x vs C performance
    Given the frozen GNU Emacs 32.0.50 oracle and reference inputs/ERT (emacs/test/src/data-tests.el; emacs/test/src/fns-tests.el; emacs/test/src/floatfns-tests.el)
    When differential tests and bench-gate --opt 3 --lto thin are executed
    Then core C primitives are ready, pass 1:1 differential tests, and run faster than GNU Emacs C.
    And bench-gate returns 0 (all timing metrics < 1.0x vs C, RSS <= C)

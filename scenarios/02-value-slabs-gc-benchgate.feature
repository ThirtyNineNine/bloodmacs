# src: emacs/src/lisp.h; emacs/src/alloc.c; emacs/src/data.c; emacs/src/bignum.c; emacs/src/floatfns.c
# tests: emacs/test/src/alloc-tests.el; emacs/test/src/data-tests.el; emacs/test/src/floatfns-tests.el
Feature: P0.A-02 8-Byte Tagged Value (62-bit Fixnum), Typed Pools, Precise GC, and `bench-gate`
  @bad @P0
  Scenario: 62-bit fixnum boundaries [-2^61, 2^61-1] overflow or lose sign
    Given boundary fixnums MOST_POSITIVE_FIXNUM (2^61-1) and MOST_NEGATIVE_FIXNUM (-2^61)
    When tagging/untagging, addition, subtraction, multiplication, and unary negation are performed
    Then sign bit loss, wrong range, or missing promotion to bignum occurs
    And invariant: 62-bit fixnum range and fixnum<->bignum promotion/demotion match GNU Emacs 32.0.50 1:1
  @bad @P0
  Scenario: Incorrect bignum->float rounding or -0.0/NaN handling in eq/eql/equal
    Given large bignums, -0.0, +0.0, Inf, and distinct NaNs
    When big_to_f64 and eq/eql/equal comparisons are executed
    Then ties-to-even rounding or eq/eql semantics diverge from the oracle
    And invariant: big_to_f64 and eq/eql/equal match GNU Emacs 32.0.50 1:1
  @bad @P0
  Scenario: O(N) allocation, intrusive freelist corruption, or panic on OOM/alloc_budget
    Given 1M alloc/gc/free cycles and a strict alloc_budget limit
    When the pool reuses slots and hits OOM
    Then allocation time grows linearly, UAF occurs, or a panic fires instead of memory-full
    And invariant: allocation is O(1), live roots remain intact, and OOM signals memory-full
  @bad @P0
  Scenario: Weak references and finalizers violate GC phase ordering
    Given a cyclic graph with a weak-table and a finalizer that resurrects an object
    When a full GC cycle runs
    Then a live object is collected, a finalizer runs twice, or a dead weak entry is not cleared
    And invariant: finalizers run exactly once before weak tables are cleared
  @bad @P0
  Scenario: bench-gate accepts slow code or a measurement >= 1.0x vs GNU Emacs C
    Given a bench-gate run on alloc 1M cons, car/cdr, and GC plus a planted slow test
    When Blood (--opt 3 --lto thin) is compared against GNU Emacs C
    Then bench-gate returns 0 on the slowed code or a real measurement is >= 1.0x vs C
    And invariant: bench-gate fails with exit 2 at >= 1.0x; all real measurements are < 1.0x vs C, with @budget(max_heap_allocs: 0) on car/cdr
  @happy @P0
  Scenario: 8-Byte Tagged Value (62-bit Fixnum), Typed Pools, Precise GC, and `bench-gate` — 1:1 parity and < 1.0x vs C performance
    Given the frozen GNU Emacs 32.0.50 oracle and reference inputs/ERT (emacs/test/src/alloc-tests.el; emacs/test/src/data-tests.el; emacs/test/src/floatfns-tests.el)
    When differential tests and bench-gate --opt 3 --lto thin are executed
    Then 8-byte `Value` (62-bit Fixnum), typed pools, precise GC, and `bench-gate` pass 1:1 tests and run strictly `< 1.0x` vs C.
    And bench-gate returns 0 (all timing metrics < 1.0x vs C, RSS <= C)

# src: emacs/src/lread.c; emacs/src/fns.c; emacs/src/chartab.c; emacs/src/data.c
# tests: emacs/test/src/fns-tests.el; emacs/test/src/chartab-tests.el; emacs/test/src/data-tests.el
Feature: P0.A-03 Bit-Flagged Symbols, Obarray, `hash-table`, `char-table`, and `purecopy`
  @bad @P0
  Scenario: Constant, keyword, or uninterned symbol semantics are violated
    Given set on nil/t/:kw and unintern on a symbol with live references
    When set, makunbound, intern-soft, and unintern are executed
    Then a constant is mutated or a live reference to an uninterned symbol is broken
    And invariant: setting-constant matches the oracle 1:1, and an uninterned cell stays alive while reachable
  @bad @P0
  Scenario: Collisions, cyclic keys, and weak hash-table modes diverge from the oracle
    Given a hash-table with eq/eql/equal, cyclic keys, and key/value/key-or-value/key-and-value weakness
    When puthash/gethash/remhash/maphash and GC are executed
    Then an infinite loop, wrong hash, or rehash failure occurs
    And invariant: equality semantics, rehash, and weakness match GNU Emacs 32.0.50 1:1
  @bad @P0
  Scenario: Range overlaps, parent inheritance, and extra-slots in char-table
    Given a char-table with a parent, overlapping ranges, and 0..MAX_CHAR bounds
    When set-char-table-range, char-table-range, and map-char-table are executed
    Then range precedence is wrong or out-of-bounds characters beyond MAX_CHAR are not rejected
    And invariant: ranges, inheritance, and errors match the oracle 1:1
  @bad @P0
  Scenario: Table performance or symbol flag checks are >= 1.0x vs C
    Given bench-gate on intern, gethash/puthash 100k, and char-table range
    When Blood is compared against GNU Emacs C
    Then any measurement is >= 1.0x vs C or Set<str> is used for symbol flags
    And invariant: all measurements are < 1.0x vs C, and all symbol flags use bitmasks
  @bad @P0
  Scenario: Retrospective and profiling (P0.A-03)
    Given the task pair is complete as acceptance candidates
    When RETRO-1 runs after tasks 02-03: pool/GC/table audit, `blood profile --alloc`, and `bench-gate` against C
    Then open findings, an unprofiled hot path, or bench-gate >= 1.0x vs C remain
    And invariant: zero open defects, before/after profiles recorded, and bench-gate exits 0
  @happy @P0
  Scenario: Bit-Flagged Symbols, Obarray, `hash-table`, `char-table`, and `purecopy` — 1:1 parity and < 1.0x vs C performance
    Given the frozen GNU Emacs 32.0.50 oracle and reference inputs/ERT (emacs/test/src/fns-tests.el; emacs/test/src/chartab-tests.el; emacs/test/src/data-tests.el)
    When differential tests and bench-gate --opt 3 --lto thin are executed
    Then symbols, obarray, hash-table, and char-table pass 1:1 tests and run strictly `< 1.0x` vs C.
    And bench-gate returns 0 (all timing metrics < 1.0x vs C, RSS <= C)

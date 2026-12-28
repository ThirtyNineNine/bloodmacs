# src: emacs/src/lread.c; emacs/src/print.c; emacs/src/editfns.c (Fformat); emacs/src/character.c
# tests: emacs/test/src/lread-tests.el; emacs/test/src/print-tests.el; emacs/test/src/editfns-tests.el
Feature: P0.A-04 Zero-Copy `[u8]` Reader, `Bytes` Printer, `format`, and Compact Unicode
  @bad @P0
  Scenario: Truncated input, malformed syntax, invalid #n=/#n# label, or raw bytes/surrogates
    Given unclosed parens/strings, broken escapes, invalid #n#, raw bytes, and surrogates
    When read-from-string, prin1-to-string, and format are executed
    Then a wrong error symbol, UTF-8 panic, or U+FFFD byte substitution occurs
    And invariant: errors and raw string bytes match GNU Emacs 32.0.50 1:1
  @bad @P0
  Scenario: Deep nesting of 10000+ overflows the 8 MB native stack
    Given lists of depth 10000 and 100000 under ulimit -s 8192
    When reading and printing are executed
    Then a stack overflow or recursive traversal occurs
    And invariant: reader and printer are iterative, depth 10000 reads in < 3.625 ms and prints 20001 characters
  @bad @P0
  Scenario: Cyclic graphs and print-circle/print-level/print-length corrupt output
    Given graphs with shared subtrees and cycles across cons/vector/record
    When printed with print-circle=t/nil, print-level, and print-length
    Then infinite looping, wrong #1=/#1# numbering, or O(N^2) behavior occurs
    And invariant: output matches the oracle 1:1 with an O(N) cycle detector
  @bad @P0
  Scenario: format diverges on %s/%S/%d/%x/%o/%e/%f/%g/%c or positional %2$s specifiers
    Given complex format strings, width/precision flags, and missing or wrong-type arguments
    When format is called
    Then formatted output or error conditions differ from the oracle
    And invariant: format output and errors match GNU Emacs 32.0.50 1:1
  @bad @P0
  Scenario: Reader/printer/format/Unicode speed or RSS meets or exceeds threshold
    Given bench-gate across all 6 read/print/format/Unicode/deep10k workloads
    When ns/op and RSS are compared against GNU Emacs C
    Then any measurement is >= 1.0x vs C or RSS >= 30 MiB
    And invariant: all 6 measurements are strictly < 1.0x vs C, with no 2 MB unicode_names monolith
  @happy @P0
  Scenario: Zero-Copy `[u8]` Reader, `Bytes` Printer, `format`, and Compact Unicode — 1:1 parity and < 1.0x vs C performance
    Given the frozen GNU Emacs 32.0.50 oracle and reference inputs/ERT (emacs/test/src/lread-tests.el; emacs/test/src/print-tests.el; emacs/test/src/editfns-tests.el)
    When differential tests and bench-gate --opt 3 --lto thin are executed
    Then reader, printer, format, and compact Unicode pass 1:1 tests, deep10k, and run strictly `< 1.0x` vs C.
    And bench-gate returns 0 (all timing metrics < 1.0x vs C, RSS <= C)

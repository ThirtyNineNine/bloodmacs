Feature: 14 Core Runtime & Data 100%: `eval`, `data`, `fns`, `lread`, `print`, `bignum`, `bytecode`

  @P0 @bad
  Scenario: Cyclic structures and malformed syntax never hang or corrupt GC
    Given hostile cyclic and malformed forms from lread-tests.el and fns-tests.el
    When bloodmacs -Q --batch evaluates them
    Then exact Emacs error symbols are signaled with zero timeouts or crashes
    And invariant: GC roots and specpdl remain consistent on every error path

  @P0 @happy
  Scenario: All 11 Core Runtime and Data oracle suites pass 100%
    Given unmodified emacs/test/src runtime suites
    When bloodmacs -Q --batch runs ERT batch on each suite
    Then all 11 suites finish with 0 unexpected and bench_gate <= 0.80x
    And invariant: every primitive is live in core/runtime and vm/bytecode

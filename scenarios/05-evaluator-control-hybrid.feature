# src: emacs/src/eval.c; emacs/src/lisp.h; emacs/src/data.c; emacs/src/keyboard.c (QUIT)
# tests: emacs/test/src/eval-tests.el; emacs/test/src/data-tests.el; emacs/test/src/emacs-tests.el
Feature: P0.A-05 Hybrid Zero-Alloc Evaluator, `lex_stack`/`specpdl`, and Unified `HandlerStack`
  @bad @P0
  Scenario: Signal, throw, or QUIT leaves specpdl/lex_stack/HandlerStack dirty
    Given void-function/void-variable/wrong-type-argument errors, throw, and quit inside let + unwind-protect
    When control unwinds through condition-case and catch
    Then stack depths are not restored or unwind-protect executes != 1 time
    And invariant: specpdl, lex_stack, and HandlerStack restore 1:1 with the oracle, with cleanup running exactly once
  @bad @P0
  Scenario: Conflict between lexical-binding and special variables (defvar/defconst) in closures
    Given a closure inside let over a lexical variable and a special variable with setq
    When the closure is called after exiting let and under dynamic rebinding
    Then the special variable is captured lexically or shared lexical mutation is lost
    And invariant: special variables remain dynamic and lexical variables share mutable bindings 1:1 with Emacs 32
  @bad @P0
  Scenario: Crossing depth 256 (fast-path -> spill) and depth 100k under an 8 MB stack
    Given recursion at depths 255, 256, 257, 10000, and exceeding max-lisp-eval-depth under ulimit -s 8192
    When eval runs with signals and catch across the spill boundary
    Then stack overflow, behavioral divergence at depth 256, or wrong depth limit occurs
    And invariant: behavior at 255/256/257/10k is identical and the 8 MB native stack never overflows
  @bad @P0
  Scenario: Wrong arity, non-function, or improper list in apply/funcall and QUIT with inhibit-quit
    Given calling a number, improper tail, wrong arity, and quit-flag with inhibit-quit nil/t
    When apply/funcall and a loop with quit-flag are executed
    Then the error condition or QUIT handling diverges from the oracle
    And invariant: invalid-function/wrong-number-of-arguments/quit match the oracle 1:1
  @bad @P0
  Scenario: Any of the 4 eval measurements >= C threshold or heap allocations on let+*/catch
    Given bench-gate on let+*, defun+call, condition-case, catch+unwind plus blood profile --alloc
    When ns/op, allocations, and RSS are compared against GNU Emacs C
    Then any measurement is >= 1.0x vs C or let+*/catch allocates on the heap
    And invariant: all 4 measurements are < 1.0x vs C (<259, <4714, <417, <366 ns), 0 allocs on let+*/catch, RSS < 16 MiB
  @bad @P0
  Scenario: Retrospective and profiling (P0.A-05)
    Given the task pair is complete as acceptance candidates
    When RETRO-2 runs after tasks 04-05: full profile of reader/printer/format/eval (`blood profile --alloc --asm`) and closure of all findings
    Then open findings, an unprofiled hot path, or bench-gate >= 1.0x vs C remain
    And invariant: zero open defects, before/after profiles recorded, and bench-gate exits 0
  @happy @P0
  Scenario: Hybrid Zero-Alloc Evaluator, `lex_stack`/`specpdl`, and Unified `HandlerStack` — 1:1 parity and < 1.0x vs C performance
    Given the frozen GNU Emacs 32.0.50 oracle and reference inputs/ERT (emacs/test/src/eval-tests.el; emacs/test/src/data-tests.el; emacs/test/src/emacs-tests.el)
    When differential tests and bench-gate --opt 3 --lto thin are executed
    Then the hybrid evaluator and unified `HandlerStack` pass 1:1 tests, depth 100k, and run multiples faster than C.
    And bench-gate returns 0 (all timing metrics < 1.0x vs C, RSS <= C)

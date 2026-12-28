# src: emacs/src/bytecode.c; emacs/src/lread.c (.elc); emacs/lisp/emacs-lisp/byte-run.el
# tests: emacs/test/src/bytecode-tests.el; real .elc files from emacs/lisp/emacs-lisp/
Feature: P0.B-09 Bytecode VM (All Emacs 32 Opcodes, Shared `HandlerStack`) and `.elc` Loader
  @bad @P0
  Scenario: Corrupt .elc, invalid opcode, out-of-bounds jump, or maxdepth overflow
    Given a corrupted .elc, invalid opcode, out-of-bounds jump, and stack underflow/overflow
    When byte-code or load .elc is called
    Then out-of-bounds memory access, a trap, or partial execution occurs
    And invariant: the bytecode validator rejects corrupt input with the oracle error without memory corruption
  @bad @P0
  Scenario: Non-local exit (signal/throw/quit) crosses the VM <-> interpreter boundary
    Given nested bytecode and interpreted condition-case/catch/unwind-protect frames
    When a signal or throw is raised
    Then the VM stack or specpdl leaks
    And invariant: the shared HandlerStack and specpdl unwind 1:1 with the oracle
  @bad @P0
  Scenario: Incompatibility with real .elc files compiled by GNU Emacs 32.0.50
    Given a set of .elc files from emacs/lisp/emacs-lisp/ (subr, macroexp, gv, seq)
    When loaded and executed on the Blood VM
    Then an unsupported opcode or result divergence occurs
    And invariant: all Emacs 32 .elc opcodes and closures execute 1:1
  @bad @P0
  Scenario: Bytecode VM is slower than emacs/src/bytecode.c
    Given bench-gate on bytecode loops, closures, and function calls
    When ns/op and RSS are compared against GNU Emacs C
    Then VM is >= 1.0x vs C
    And invariant: VM is strictly < 1.0x vs C (target < 0.8x)
  @bad @P0
  Scenario: Retrospective and profiling (P0.B-09)
    Given the task pair is complete as acceptance candidates
    When RETRO-4 runs after tasks 08-09: audit MVP-1 and VM, and run `blood profile --asm` on the bytecode dispatch loop
    Then open findings, an unprofiled hot path, or bench-gate >= 1.0x vs C remain
    And invariant: zero open defects, before/after profiles recorded, and bench-gate exits 0
  @happy @P0
  Scenario: Bytecode VM (All Emacs 32 Opcodes, Shared `HandlerStack`) and `.elc` Loader — 1:1 parity and < 1.0x vs C performance
    Given the frozen GNU Emacs 32.0.50 oracle and reference inputs/ERT (emacs/test/src/bytecode-tests.el; real .elc files from emacs/lisp/emacs-lisp/)
    When differential tests and bench-gate --opt 3 --lto thin are executed
    Then the bytecode VM executes GNU Emacs 32.0.50 `.elc` files 1:1 and faster than `bytecode.c`.
    And bench-gate returns 0 (all timing metrics < 1.0x vs C, RSS <= C)

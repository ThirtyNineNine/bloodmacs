---
id: "05"
title: "Hybrid zero-alloc evaluator, `lex_stack`/`specpdl`, and unified `HandlerStack`"
priority: "P0"
status: done
depends_on: ["G04"]
gate_out: "G05"
tz: ["FR-01", "NFR-01", "NFR-03", "NFR-04", "NFR-05", "NFR-09", "NFR-10"]
scenarios: ["scenarios/05-evaluator-control-hybrid.feature"]
contracts: ["docs/contracts/elisp-runtime.md", "docs/contracts/perf.md"]
files: ["core/runtime/eval.blood", "core/runtime/specpdl.blood", "core/runtime/control.blood", "tests/runtime-eval"]
---

## Outcome

High-speed evaluator sharing a single `Vm`/`lex_stack`/`specpdl`/`HandlerStack` model **between `eval` and the upcoming Bytecode VM (`09`)**: fast native recursion up to depth `256` (zero heap allocations, zero `env.clone()`, zero `Vec<Value>` for arguments), automatic spill to a heap frame stack above depth `256` (handles 100k under an 8 MiB stack), special-form dispatch by constant `SymId`, bitmask `SYM_SPECIAL` checks, and `@derive(Copy)` `Control` errors on `SymId(u32)` + `Value(u64)`.

## Architecture & Budgets

- **Stage:** P0.A
- **Oracle C/Elisp sources:** `emacs/src/eval.c; emacs/src/lisp.h; emacs/src/data.c; emacs/src/keyboard.c (QUIT)`
- **Reference ERT tests:** `emacs/test/src/eval-tests.el; emacs/test/src/data-tests.el; emacs/test/src/emacs-tests.el`
- **Architecture, data flow, and perf budget:** Why this beats C (`eval.c`): up to depth 256, a flat recursive fast path uses `arg_stack: Vec<u64>`, `lex_stack: Vec<LexSlot>` (save/restore with a single `u32` index), and `HandlerStack` (`struct Handler`, 16 B) with **zero heap allocations** for `let+*`, `catch/throw`, and `condition-case`. Beyond 256, an iterative spill stack takes over. The shared `HandlerStack`/`specpdl` is reused in `09` without duplicating engines. `bench-gate` thresholds: `let+*` `< 259 ns` (target ~50-100 ns, `@budget(max_heap_allocs: 0)`), `defun+call` `< 4714 ns`, `condition-case` `< 417 ns`, `catch+unwind` `< 366 ns`, RSS `< 16 MiB`.

## Subtasks

- Bad path: void-function/void-variable/wrong-type-argument errors, throw, and quit inside let + unwind-protect -> control unwinds through condition-case and catch; then stack depths are not restored or unwind-protect runs != 1 time; invariant: specpdl, lex_stack, and HandlerStack restore 1:1 with the oracle and cleanup runs exactly once.
- Bad path: closure inside let over both normal and special variables with setq -> the closure is invoked after exiting let and under dynamic rebinding; then the special variable is captured or shared lexical mutation is lost; invariant: special variables remain dynamic and lexical variables are mutably shared 1:1 with Emacs 32.
- Bad path: recursion of depth 255, 256, 257, 10,000, and exceeding max-lisp-eval-depth under ulimit -s 8192 -> eval runs with signals and catch across the spill boundary; then stack overflow, divergence at boundary 256, or wrong depth limit occurs; invariant: behavior at 255/256/257/10k is identical and the 8 MiB stack does not overflow.
- Bad path: calling a number, improper tail, wrong arity, quit-flag with inhibit-quit nil/t -> apply/funcall and a loop with quit-flag run; then the error condition or QUIT handling diverges from the oracle; invariant: invalid-function/wrong-number-of-arguments/quit match the oracle 1:1.
- Bad path: bench-gate on let+*, defun+call, condition-case, catch+unwind plus blood profile --alloc -> ns/op, allocations, and RSS are compared against GNU Emacs C; then any measurement is >= 1.0x vs C or let+*/catch allocates on the heap; invariant: all 4 measurements are < 1.0x vs C (<259, <4714, <417, <366 ns), 0 allocs on let+*/catch, and RSS < 16 MiB.
- Retro: RETRO-2 after the 04-05 pair: full profile of reader/printer/format/eval (`blood profile --alloc --asm`) and closure of all findings.
- Happy path: The hybrid evaluator and unified `HandlerStack` pass 1:1 tests, handle depth 100k, and run multiples faster than C.

## Exit gate

G05: 8 MiB stack, spill boundary 256, `bench-gate` exit 0 (< 1.0x across all 4 workloads), RETRO-2 (04-05), review, and 2 clean passes.

## Verification evidence


- pending
- ulimit -s 8192 && blood check && blood lint && blood test && ./artifacts/tools/bench_gate (+ --planted-slow) && blood profile --prove --alloc --asm on main | 70/70 tests pass (incl 100k spill recursion, 0-alloc let+* & catch/unwind), 0 lint, 238 proved (100.0% loop-proved), IPC 4.07, all 20 workloads < 1.0x vs byte-compiled Emacs 32 (let+* 28ns 38%, defun+call 48ns 0%, cond-case 41ns 29%, catch+unwind 31ns 27%, eval RSS 3.1MiB < 16MiB, total RSS 23.4MiB vs 98.4MiB), planted-slow exit 2, RETRO-2 (04-05) clean, independent review ACCEPT + 2 clean passes | single-host Zen 5 x86_64 Linux, Tasks 02-05 batch runtime

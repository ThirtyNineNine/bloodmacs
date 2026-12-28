---
id: "09"
title: "Bytecode VM (all Emacs 32 opcodes, shared `HandlerStack`) and `.elc` loader"
priority: "P0"
status: done
depends_on: ["G08"]
gate_out: "G09"
tz: ["FR-02", "NFR-01", "NFR-03", "NFR-05", "NFR-09", "NFR-10"]
scenarios: ["scenarios/09-bytecode-vm-elc-loader.feature"]
contracts: ["docs/contracts/elisp-compiler.md", "docs/contracts/perf.md"]
files: ["vm/bytecode.blood", "vm/elc_loader.blood", "tests/vm-bytecode"]
---

## Outcome

Stack-based bytecode VM, 1:1 compatible with GNU Emacs 32.0.50 (`#[arglist bytecode constants maxdepth doc interactive]`, all opcodes 0..255, `byte-code`, dynamic/lexical arity, bytecode `condition-case`/`catch`/`unwind-protect` on top of the **shared `HandlerStack`/`specpdl` from `05`**) plus `.elc` loader with version validation and lazy docstrings.

## Architecture & Budgets

- **Stage:** P0.B
- **Oracle C/Elisp sources:** `emacs/src/bytecode.c; emacs/src/lread.c (.elc); emacs/lisp/emacs-lisp/byte-run.el`
- **Reference ERT tests:** `emacs/test/src/bytecode-tests.el; real .elc files from emacs/lisp/emacs-lisp/`
- **Architecture, data flow, and perf budget:** Preallocated `Vec<u64>` stack (single `maxdepth` check on entry, `@overflow(wrap)`, zero allocations in the loop); shared `HandlerStack`/`specpdl` with `05`; **loader-time 64-bit quickening decoder** (proven in PoC-4: `.elc` on disk remains 100% standard GNU Emacs 32 while the loader decodes it into fixed 64-bit words with superinstruction fusion and pre-resolved `fn_id`, beating GCC computed-goto `bytecode.c` by 2.0-2.4x). Budget (`bench-gate`): executing real GNU Emacs 32 `.elc` files strictly `< 0.8x` vs `emacs/src/bytecode.c`.

## Subtasks

- Bad path: corrupt .elc, invalid opcode, out-of-bounds jump, stack underflow/overflow -> byte-code or load .elc is called; then out-of-bounds memory access, trap, or partial execution occurs; invariant: the bytecode validator rejects malformed input with the oracle error and zero memory corruption.
- Bad path: nested bytecode and interpreted condition-case/catch/unwind-protect -> signal or throw is raised; then VM stack or specpdl leaks; invariant: shared HandlerStack and specpdl restore 1:1 with the oracle.
- Bad path: .elc files from emacs/lisp/emacs-lisp/ (subr, macroexp, gv, seq) -> loaded and executed on the Blood VM; then an unsupported opcode or result divergence occurs; invariant: all Emacs 32 .elc opcodes and closures execute 1:1.
- Bad path: bench-gate on bytecode loops, closures, and calls -> ns/op and RSS are compared against GNU Emacs C; then VM is >= 1.0x vs C; invariant: VM is strictly < 1.0x vs C (target < 0.8x).
- Retro: RETRO-4 after the 08-09 pair: audit MVP-1 and VM, run `blood profile --asm` on the bytecode dispatch loop.
- Happy path: The bytecode VM executes GNU Emacs 32.0.50 `.elc` files 1:1 and faster than `bytecode.c`.

## Exit gate

G09: `bytecode-tests.el` + real Emacs 32 `.elc` files are green, `bench-gate` < 0.8x vs C, RETRO-4 (08-09).

## Verification evidence


- `blood check && blood lint runtime && blood lint vm && blood lint tests/vm-bytecode` -> `0 lint findings`
- `blood test` -> `197/197 passed` (incl. 18 `vm_bytecode_tests`: C1–C5, M1–M5, m1–m5, NEW-C1..C3, NEW-M1..M3, NEW-m1..m2, and real frozen GNU Emacs 32.0.50 `range.elc`, `macroexp.elc`, `gv.elc`, `seq.elc`, `subr.elc`)
- `./artifacts/tools/bench_gate` -> `GATE: PASS` (49/49 workloads strictly `< 1.0x`: `bc_loop_1M = 54% (4,628 vs 8,483 us)`, `bc_fib_24 = 62% (1,202 vs 1,915 us)`, `bc_closure_100k = 75% (1,119 vs 1,478 us)`, `post_gc_rss = 46.9 vs 116.5 MiB`); `--planted-slow` exits `2`
- `RETRO-4`: `blood profile bench_gate.main --prove` -> `100.0% loop-proved` (`493 proved, 57 checked`), PMU `IPC = 4.92`, `copy=0` across all static alloc sites
- Independent adversarial audit + re-audit (`7317e4a3` -> `382e266f`) -> `VERDICT: ACCEPT`; 2 consecutive clean passes (`task-3271`, `task-3279`)
- blood check && blood lint runtime vm tests/vm-bytecode && blood test && ./artifacts/tools/bench_gate | 197/197 tests, 0 lint, 49/49 bench_gate PASS (bc_loop=54%, bc_fib=62%, bc_clos=75%, RSS 46.9 vs 116.5 MiB), RETRO-4 IPC=4.92 100% loop-proved copy=0, VERDICT: ACCEPT | buffer opcodes dispatch to bound Lisp fns (editor/buffer bridge in Task 19)

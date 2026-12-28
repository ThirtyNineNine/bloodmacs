---
id: "12"
title: "Bidirectional `.elc` Gate (`Blood <-> Emacs 32`) and MVP-2 exit"
priority: "P0"
status: done
depends_on: ["G11"]
gate_out: "G12"
tz: ["FR-02", "NFR-01", "NFR-03", "NFR-06", "NFR-10"]
scenarios: ["scenarios/12-compiler-cross-elc-mvp2-gate.feature"]
contracts: ["docs/contracts/elisp-compiler.md", "docs/contracts/oracle.md", "docs/contracts/perf.md"]
files: ["compiler/diag.blood", "tests/mvp2-compiler"]
---

## Outcome

Full Elisp compiler release (MVP-2): bidirectional `.elc` cross-verification (`Blood compiles -> GNU Emacs 32 executes` and `GNU Emacs 32 compiles -> Blood executes`) on pure `emacs/lisp/emacs-lisp/*.el` modules, 1:1 warning diagnostics (`byte-compile-error-on-warn`), and `bench-gate` for the entire pipeline. *(The buffer-dependent part of `bytecomp-tests.el` using `with-temp-buffer` is enabled in G19 once G13 buffers are ready.)*

## Architecture & Budgets

- **Stage:** P0.B
- **Oracle C/Elisp sources:** `emacs/lisp/emacs-lisp/bytecomp.el; emacs/lisp/emacs-lisp/comp-common.el`
- **Reference ERT tests:** `bidirectional Blood<->Emacs 32 .elc gate + non-buffer bytecomp/byte-opt/bytecode ERT`
- **Architecture, data flow, and perf budget:** Batch compilation of `emacs/lisp/emacs-lisp/*.el` modules into an isolated temp directory and cross-execution of tests on both runtimes. MVP-2 budget (`bench-gate`): `batch-byte-compile` time and `.elc` execution time strictly `< 1.0x` vs GNU Emacs 32 (target `<= 0.5x`).

## Subtasks

- Bad path: emacs/lisp/emacs-lisp/*.el modules compiled by bloodmacs -> loaded and executed in reference GNU Emacs 32.0.50; then an .elc format error or result divergence occurs; invariant: 100% bidirectional binary .elc compatibility between Blood and GNU Emacs 32.
- Bad path: files with warnings under byte-compile-error-on-warn nil/t -> batch-byte-compile runs; then exit code or diagnostics differ from the oracle; invariant: exit code and warnings match GNU Emacs 1:1.
- Bad path: bench-gate compiling and executing a set of .elc files -> bloodmacs is compared against oracle emacs; then any measurement is >= 1.0x vs Emacs; invariant: compilation and execution are strictly < 1.0x vs Emacs in both time and RSS.
- Happy path: **MVP-2 ready**: the full native Elisp compiler and bytecode VM interoperate bidirectionally with GNU Emacs 32 and run faster than it.

## Exit gate

G12: bidirectional `Blood <-> Emacs` `.elc` gate is 100% green, `bench-gate` exits 0 (< 1.0x vs Emacs), review, and 2 clean passes.

## Verification evidence


- `blood check && blood lint runtime compiler cli tests/mvp2-compiler && blood test` -> `0` lint, `219/219` tests (`8/8` `mvp2_compiler_tests`: 4-way bidirectional `.elc` gate `Emacs<->Blood` on `pure_suite`, `traps_lex`, `range.el` [15 `range-tests.el` cases], `backquote.el`, and `compat.el`; CLI `bloodmacs -Q --batch -f batch-byte-compile` files/dirs + `--batch` guard + `-l .elc` + `byte-compile-error-on-warn` `nil`/`t` + `In <fn>:`/`In toplevel form:` diagnostics; `length=`/`<`/`>` bignum/cyclic/dotted-list & `caar..cdddr` parity).
- `artifacts/tools/bench_gate` (53/53 PASS vs byte-compiled GNU Emacs 32.0.50, `--planted-slow` exit `2`, `leaked_tmp=0`): `batch_compile_3mod = 997 us vs 24,591 us = 4%` (**24.7× faster**), post-GC RSS `48.4 vs 119.0 MiB`.
- Independent adversarial audit (`22327df3`, initial REJECT with 2 Critical + 7 Major + Minors -> all fixed -> Re-Audit **`VERDICT: ACCEPT`**) + 2 consecutive clean passes.
- Limits: buffer-dependent `bytecomp-tests.el` + full `loadup.el`/`.bdmp` P0 exit gate follow in Task 19 (`G19`).
- blood test && ./artifacts/tools/bench_gate | 219/219 tests (8/8 mvp2_compiler_tests 4-way Blood<->Emacs on range/backquote/compat + CLI batch-byte-compile), 0 lint, 53/53 bench_gate PASS (batch_compile_3mod=954us vs 25064us 3% 26.3x, planted_rc=2, leaked_tmp=0), audit 22327df3 ACCEPT | buffer bytecomp-tests & full loadup/.bdmp P0 exit in Task 19

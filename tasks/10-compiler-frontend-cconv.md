---
id: "10"
title: "Native Blood Elisp compiler frontend: macroexp, `cconv`, and IR"
priority: "P0"
status: done
depends_on: ["G09"]
gate_out: "G10"
tz: ["FR-02", "NFR-01", "NFR-03", "NFR-05", "NFR-10"]
scenarios: ["scenarios/10-compiler-frontend-cconv.feature"]
contracts: ["docs/contracts/elisp-compiler.md", "docs/contracts/perf.md"]
files: ["compiler/frontend.blood", "compiler/cconv.blood", "compiler/ir.blood", "tests/compiler"]
---

## Outcome

Native Elisp compiler frontend written in Blood (**independent of buffers**, reads `.el` directly via the `[u8]` reader): compile-time `macroexpand-all`, `lexical-binding`, `defvar`/`special`, `declare-function`, `eval-when-compile`, full `cconv` analysis (free variables, cell-boxing mutable captures, closure conversion, lambda lifting), flat arena IR, and `byte-compile-warnings`.

## Architecture & Budgets

- **Stage:** P0.B
- **Oracle C/Elisp sources:** `emacs/lisp/emacs-lisp/cconv.el; emacs/lisp/emacs-lisp/macroexp.el; emacs/lisp/emacs-lisp/bytecomp.el`
- **Reference ERT tests:** `direct differential cconv/macroexp/warnings tests against GNU Emacs (without buffer dependencies)`
- **Architecture, data flow, and perf budget:** Flat arena IR (`Vec<IrNode>` with `u32` indices, zero `Box` trees); O(1) lexical slot resolution by stack depth; warning diagnostics 1:1 with `cconv.el`/`bytecomp.el`. Budget (`bench-gate`): frontend on a 5,000-line file strictly `< 1.0x` vs GNU Emacs (target 5-10x faster than `bytecomp.el`).

## Subtasks

- Bad path: closures with setq on an outer variable, mixed lexical/dynamic bindings, and defvar -> cconv analysis runs; then a mutable variable is not cell-boxed or a special variable enters a lexical slot; invariant: capture table and warnings match GNU Emacs 32.0.50 cconv.el 1:1.
- Bad path: macro defined in eval-when-compile and used in the same file -> frontend expands the file; then the macro is invisible at compile time or leaks into runtime contrary to contract; invariant: compile-time scope and effects match the oracle 1:1.
- Bad path: malformed defun, infinite macro expansion, invalid arglist -> frontend runs; then hang or missed diagnostic occurs; invariant: diagnostics and error codes match the oracle 1:1 with no state leaks.
- Bad path: bench-gate of the macroexp+cconv pass on emacs/lisp/emacs-lisp/ files -> runtime is compared against GNU Emacs; then frontend is >= 1.0x vs Emacs; invariant: frontend time is strictly < 1.0x vs Emacs.
- Happy path: The native Blood frontend and `cconv` build accurate IR and 1:1 warnings significantly faster than `bytecomp.el`.

## Exit gate

G10: `cconv`/warnings differential tests are green, `bench-gate` exits 0 (< 1.0x vs Emacs), review, and 2 clean passes.

## Verification evidence


- `blood check && blood lint compiler && blood lint tests/compiler` -> `0 lint findings`
- `blood test` -> `210/210 passed` (incl. 13 `compiler_tests`: C1–C4, M5–M9, m11–m16, live GNU Emacs 32.0.50 `cconv` warnings parity & bidirectional `.elc` sanity)
- `./artifacts/tools/bench_gate` -> `GATE: PASS` (50/50 workloads strictly `< 1.0x`: `cconv_frontend_5k = 9% (1,118 vs 11,814 us, 10.6× faster)` on 5,000-line lexical file with 500 user macro expansions & 1,001 functions); `--planted-slow` exits `2`
- Independent adversarial audit + re-review (`4d44b724`) -> `VERDICT: ACCEPT`; 2 consecutive clean passes (`task-3454`, Clean Pass 2)
- blood check && blood lint compiler tests/compiler && blood test && ./artifacts/tools/bench_gate | 210/210 tests, 0 lint, 50/50 bench_gate PASS (cconv_frontend_5k=9% 1108 vs 11637 us = 10.5x faster than Emacs cconv.el), VERDICT: ACCEPT | byte-opt/codegen/elc_emit audited in Task 11, diag & batch-byte-compile in Task 12

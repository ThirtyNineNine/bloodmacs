---
id: "26"
title: "Core bytecomp resolve_fun SymWithPos, byte-op-error-backtrace & fun-value-as-head"
priority: "P0"
status: done
depends_on: ["G25"]
gate_out: "G26"
tz: ["FR-01", "FR-02", "FR-11", "NFR-01"]
scenarios: ["scenarios/26-core-bytecomp-sympos-backtrace-head.feature"]
contracts: ["docs/contracts/elisp-runtime.md", "docs/contracts/elisp-compiler.md"]
files: ["core/runtime/eval.blood", "core/runtime/bytecode.blood", "core/runtime/specpdl.blood", "core/runtime/subr_fns.blood", "core/runtime/subr_seq.blood"]
---

## Outcome

Fix the 3 remaining evaluator/bytecode call-head and error-backtrace failures in `bytecomp-tests.el`: `test-eager-load-macro-expand-defalias`, `bytecomp--byte-op-error-backtrace`, and `bytecomp--fun-value-as-head`.

### Paths

- Bad path: when Calling a function or macro via a `SymWithPos` or defalias chain during eager macro-expansion, then `resolve_fun` unwraps `SymWithPos` and resolves aliases without signaling false `void-function`; invariant: position-wrapped symbols behave identically to bare symbols in function position.
- Bad path: when Byte-code opcode signaling `wrong-type-argument` or calling a non-function value as head, then produces exact Emacs 32 error predicate and records accurate bytecode backtrace frames; invariant: backtrace frame arguments and error symbols match GNU Emacs 32.0.50 1:1.
- Happy path: when `test-eager-load-macro-expand-defalias`, `bytecomp--byte-op-error-backtrace`, and `bytecomp--fun-value-as-head`, then all 3 pass 100% against unmodified `bytecomp-tests.el`.

## Subtasks

1. Unwrap `SymWithPos` in `resolve_fun` and macro-expansion dispatch in `core/runtime/eval.blood`.
2. Fix bytecode error predicate and backtrace frame recording for `bytecomp--byte-op-error-backtrace`.
3. Match GNU Emacs 32.0.50 behavior for `bytecomp--fun-value-as-head`.

## Exit gate G26

- Command: `EMACS_TEST_DIRECTORY=$PWD/emacs/test ./artifacts/tools/bloodmacs-dev --batch -l ert -l emacs/test/lisp/emacs-lisp/bytecomp-tests.el --eval '(ert-run-tests-batch-and-exit "^\\(test-eager-load-macro-expand-defalias\\|bytecomp--byte-op-error-backtrace\\|bytecomp--fun-value-as-head\\)$")'`
- Two distinct clean verification passes and an independent 6-point Zero-Trust review recorded in `ledger.jsonl`.

## Verification evidence


- bytecomp-tests (4 targeted) + eval/data/fns + blood test runtime-eval/reader | 4/4 bytecomp tests PASS (109/111 total), 186/186 eval/data/fns PASS, 13/13 Blood tests PASS, Closure env & byte-op backtrace 1:1 Emacs 32, Auditor ACCEPT (ebd16f90) | CharTable bignum fixnump minor cleanup noted

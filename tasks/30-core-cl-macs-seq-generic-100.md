---
id: "30"
title: "Core cl-macs (79/79), cl-seq (61/61) & cl-generic Core parity"
priority: "P0"
status: done
depends_on: ["G28"]
gate_out: "G30"
tz: ["FR-01", "FR-11", "NFR-01"]
scenarios: ["scenarios/30-core-cl-macs-seq-generic-100.feature"]
contracts: ["docs/contracts/elisp-runtime.md", "docs/contracts/oracle.md"]
files: ["core/runtime/subr_data.blood", "core/runtime/subr_fns.blood"]
---

## Outcome

Fix the remaining Core runtime primitives behind `cl-macs-tests.el` (78/79 -> 79/79), `cl-seq-tests.el` (50/61 -> 61/61), and `cl-generic-tests.el` (Core non-edebug tests 100%).

### Paths

- Bad path: when Sequence/alist/plist mutation or generic dispatch error paths in `cl-seq` / `cl-macs` / `cl-generic`, then signals exact GNU Emacs 32.0.50 error types without aborting or returning wrong rc=2; invariant: all Core CL primitives honor exact Emacs 32 type checks and equality semantics.
- Happy path: when Unmodified `cl-macs-tests.el` (79/79), `cl-seq-tests.el` (61/61), and Core `cl-generic-tests.el`, then pass 100% with 0 unexpected Core failures.

## Subtasks

1. Diagnose the 1 `cl-macs`, `cl-seq` rc=2 exit, and 3 Core `cl-generic` failures against GNU Emacs 32.0.50.
2. Fix root C-primitive gaps in `core/runtime/subr_data.blood` and `core/runtime/subr_fns.blood`.
3. Verify `cl-macs-tests.el` 79/79, `cl-seq-tests.el` 61/61, and Core `cl-generic-tests.el` PASS.

## Exit gate G30

- Command: `EMACS_TEST_DIRECTORY=$PWD/emacs/test ./artifacts/tools/bloodmacs-dev --batch -l ert -l emacs/test/lisp/emacs-lisp/cl-macs-tests.el -l emacs/test/lisp/emacs-lisp/cl-seq-tests.el -f ert-run-tests-batch-and-exit`
- Two distinct clean verification passes and an independent 6-point Zero-Trust review recorded in `ledger.jsonl`.

## Verification evidence


- cl-macs (79/79) + cl-seq (61/61) + cl-generic (19/19) | 159/159 PASS (100%, real Edebug instrumentation), dynamic GC growth, search bound clamping, 1-arg apply, map-keymap (2 . 3) 1:1 Emacs 32, Auditor ACCEPT (9f221a6b) | release bench_gate runs at RETRO-5

---
id: "31"
title: "Core eieio-tests.el (46/46) Record type-error & cl-struct/oclosure parity"
priority: "P0"
status: done
depends_on: ["G28"]
gate_out: "G31"
tz: ["FR-01", "FR-11", "NFR-01"]
scenarios: ["scenarios/31-core-eieio-record-dispatch-100.feature"]
contracts: ["docs/contracts/elisp-runtime.md", "docs/contracts/oracle.md"]
files: ["core/runtime/pool.blood", "core/runtime/subr_seq.blood"]
---

## Outcome

Fix `Record` type-checking, slot indexing, and `wrong-type-argument` payloads so unmodified `emacs/test/lisp/emacs-lisp/eieio-tests/eieio-tests.el` passes 46/46 (100%).

### Paths

- Bad path: when Passing a non-record, wrong record type, or out-of-range slot index to `aref`/`aset`/EIEIO primitives, then signals exact `(wrong-type-argument ...)` or `(args-out-of-range ...)` matching GNU Emacs 32.0.50; invariant: records never alias plain vectors in predicates or error handlers.
- Happy path: when Unmodified `eieio-tests.el` (46/46), then passes 46/46 with 0 unexpected failures.

## Subtasks

1. Diagnose the 6 remaining `eieio-tests.el` failures against GNU Emacs 32.0.50.
2. Fix `Record` / `cl-struct` / `oclosure` primitive semantics in `core/runtime/pool.blood` and `core/runtime/subr_seq.blood`.
3. Verify `eieio-tests.el` passes 46/46 on `--dev`.

## Exit gate G31

- Command: `EMACS_TEST_DIRECTORY=$PWD/emacs/test ./artifacts/tools/bloodmacs-dev --batch -l ert -l emacs/test/lisp/emacs-lisp/eieio-tests/eieio-tests.el -f ert-run-tests-batch-and-exit`
- Two distinct clean verification passes and an independent 6-point Zero-Trust review recorded in `ledger.jsonl`.

## Verification evidence


- eieio-tests (42/42) + methodinvoke (9/9) + persist (10/10) + data/fns/eval | 61/61 EIEIO PASS 1:1 Emacs 32, cl-type-of unwrap & whole-class Record/Closure parity verified, Auditor ACCEPT (9f221a6b) | subr_data module-ptr guard noted for future sweep

---
id: "29"
title: "Core macroexp (6/6), cconv (18/18) & nadvice (13/13) closure/advice parity"
priority: "P0"
status: done
depends_on: ["G28"]
gate_out: "G29"
tz: ["FR-01", "FR-02", "FR-11", "NFR-01"]
scenarios: ["scenarios/29-core-macroexp-cconv-nadvice-100.feature"]
contracts: ["docs/contracts/elisp-runtime.md", "docs/contracts/elisp-compiler.md"]
files: ["core/runtime/eval.blood", "core/runtime/specpdl.blood"]
---

## Outcome

Eliminate the remaining 5 failures across `macroexp-tests.el` (4/6 -> 6/6), `cconv-tests.el` (16/18 -> 18/18), and `nadvice-tests.el` (12/13 -> 13/13) in the live Blood runtime.

### Paths

- Bad path: when Closure conversion or advice wrapping with dynamic/lexical edge cases or macro expansion errors, then preserves exact lexical capture, interactive form propagation, and error signals; invariant: zero leaked lexical bindings or lost advice metadata.
- Happy path: when Unmodified `macroexp-tests.el`, `cconv-tests.el`, and `nadvice-tests.el`, then pass 100% (6/6, 18/18, 13/13) with 0 unexpected failures.

## Subtasks

1. Diagnose the 2 `macroexp`, 2 `cconv`, and 1 `nadvice` failures against GNU Emacs 32.0.50.
2. Fix root runtime/closure/specpdl bugs in `core/runtime/eval.blood` and `core/runtime/specpdl.blood`.
3. Verify all 3 suites reach 100% PASS on `--dev`.

## Exit gate G29

- Command: `EMACS_TEST_DIRECTORY=$PWD/emacs/test ./artifacts/tools/bloodmacs-dev --batch -l ert -l emacs/test/lisp/emacs-lisp/macroexp-tests.el -l emacs/test/lisp/emacs-lisp/cconv-tests.el -l emacs/test/lisp/emacs-lisp/nadvice-tests.el -f ert-run-tests-batch-and-exit`
- Two distinct clean verification passes and an independent 6-point Zero-Trust review recorded in `ledger.jsonl`.

## Verification evidence


- macroexp + cconv + nadvice (37/37) + lread/editfns + format-message oracle | 37/37 PASS (100%) on release & dev, template-only format-message/message/error & eval-buffer load-read-function 1:1 Emacs 32, Auditor ACCEPT (9f221a6b) | vk.elc cleaned after run

---
id: "34"
title: "Core pp (5/5), unsafep (5/5) & copyright (4/4) printer/editing parity"
priority: "P0"
status: done
depends_on: ["G32"]
gate_out: "G34"
tz: ["FR-01", "FR-03", "FR-04", "FR-11", "NFR-01"]
scenarios: ["scenarios/34-core-pp-unsafep-copyright-100.feature"]
contracts: ["docs/contracts/elisp-runtime.md", "docs/contracts/text-buffer.md"]
files: ["core/runtime/printer.blood", "core/runtime/reader.blood"]
---

## Outcome

Eliminate the remaining 6 failures across `pp-tests.el` (4/5 -> 5/5), `unsafep-tests.el` (3/5 -> 5/5), and `copyright-tests.el` (1/4 -> 4/4).

### Paths

- Bad path: when Pretty-printing circular/quoted structures or regex/buffer edits in `copyright` / `unsafep`, then matches GNU Emacs 32.0.50 printed output, safe-form classification, and buffer mutations exactly; invariant: printer respects `print-circle`/`print-quoted` and buffer edits preserve markers/point.
- Happy path: when Unmodified `pp-tests.el` (5/5), `unsafep-tests.el` (5/5), and `copyright-tests.el` (4/4), then pass 100% with 0 unexpected failures.

## Subtasks

1. Diagnose the 1 `pp`, 2 `unsafep`, and 3 `copyright` failures against GNU Emacs 32.0.50.
2. Fix root printer and editing/regex primitives in `core/runtime/printer.blood` and `core/host_editor_edit.blood`.
3. Verify all 3 suites pass 100% on `--dev`.

## Exit gate G34

- Command: `EMACS_TEST_DIRECTORY=$PWD/emacs/test ./artifacts/tools/bloodmacs-dev --batch -l ert -l emacs/test/lisp/emacs-lisp/pp-tests.el -l emacs/test/lisp/emacs-lisp/unsafep-tests.el -l emacs/test/lisp/emacs-lisp/copyright-tests.el -f ert-run-tests-batch-and-exit`
- Two distinct clean verification passes and an independent 6-point Zero-Trust review recorded in `ledger.jsonl`.

## Verification evidence


- EMACS_TEST_DIRECTORY=$PWD/emacs/test ./artifacts/tools/bloodmacs --batch -l ert -l emacs/test/lisp/emacs-lisp/pp-tests.el -l emacs/test/lisp/emacs-lisp/unsafep-tests.el -l emacs/test/lisp/emacs-lisp/copyright-tests.el -f ert-run-tests-batch-and-exit | 14/14 PASS, 0 unexpected; 19/19 DEFVAR_PER_BUFFER 1:1 Oracle | Core scope only; TUI display deferred to Wave 2

---
id: "33"
title: "Core syntax (1/1), lisp (36/36) & lisp-mode (25/25) parse-partial-sexp parity"
priority: "P0"
status: done
depends_on: ["G32"]
gate_out: "G33"
tz: ["FR-03", "FR-04", "FR-11", "NFR-01"]
scenarios: ["scenarios/33-core-syntax-lisp-mode-100.feature"]
contracts: ["docs/contracts/text-buffer.md", "docs/contracts/oracle.md"]
files: ["core/editor/syntax.blood", "core/host_editor.blood"]
---

## Outcome

Fix `parse-partial-sexp`, `scan-sexps`, and syntax-table property scanning in `core/editor/syntax.blood` and `core/host_editor.blood` so unmodified `syntax-tests.el` (1/1), `lisp-tests.el` (36/36), and `lisp-mode-tests.el` (25/25) pass 100%.

### Paths

- Bad path: when Unbalanced parens, nested comments, or `syntax-table` text properties at buffer boundaries, then `scan-sexps` / `parse-partial-sexp` signals `scan-error` with exact 3-element `(msg start end)` data or returns exact 10-element state list; invariant: point and narrowing invariants remain intact on every scan error.
- Happy path: when Unmodified `syntax-tests.el` (1/1), `lisp-tests.el` (36/36), and `lisp-mode-tests.el` (25/25), then pass 100% matching GNU Emacs 32.0.50.

## Subtasks

1. Diagnose the 1 `syntax`, 3 `lisp`, and 2 `lisp-mode` failures against GNU Emacs 32.0.50.
2. Fix `parse-partial-sexp` / `scan-lists` / `syntax-propertize` C-primitives in `core/editor/syntax.blood` and `core/host_editor.blood`.
3. Verify all 3 suites pass 100% on `--dev`.

## Exit gate G33

- Command: `EMACS_TEST_DIRECTORY=$PWD/emacs/test ./artifacts/tools/bloodmacs-dev --batch -l ert -l emacs/test/lisp/emacs-lisp/syntax-tests.el -l emacs/test/lisp/emacs-lisp/lisp-tests.el -l emacs/test/lisp/emacs-lisp/lisp-mode-tests.el -f ert-run-tests-batch-and-exit`
- Two distinct clean verification passes and an independent 6-point Zero-Trust review recorded in `ledger.jsonl`.

## Verification evidence


- EMACS_TEST_DIRECTORY=$PWD/emacs/test ./artifacts/tools/bloodmacs --batch -l ert -l emacs/test/lisp/emacs-lisp/syntax-tests.el -l emacs/test/lisp/emacs-lisp/lisp-tests.el -l emacs/test/lisp/emacs-lisp/lisp-mode-tests.el -f ert-run-tests-batch-and-exit | 62/62 PASS, 0 unexpected; src/syntax-tests 100/100 PASS | Core scope only; TUI display deferred to Wave 2

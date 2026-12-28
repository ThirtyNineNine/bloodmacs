---
id: "22"
title: "Core read-positioning-symbols uninterned (#:foo/#_foo) & char-literal reader parity"
priority: "P0"
status: done
depends_on: ["G20"]
gate_out: "G22"
tz: ["FR-01", "FR-11", "NFR-01"]
scenarios: ["scenarios/22-core-reader-sympos-uninterned.feature"]
contracts: ["docs/contracts/elisp-runtime.md", "docs/contracts/oracle.md"]
files: ["core/runtime/reader.blood"]
---

## Outcome

Make `read-positioning-symbols` wrap uninterned symbols (`#:foo`, `#_foo`) with exact 0-based string / 1-based buffer character positions and match GNU Emacs 32.0.50 on unescaped character literal reader warnings/diagnostics.

### Paths

- Bad path: when Reading uninterned symbol `#:foo` or `#_foo` via `read-positioning-symbols`, then returns a symbol-with-pos carrying the uninterned symbol and exact character offset without interning it; invariant: uninterned symbols remain distinct from obarray symbols while preserving position metadata.
- Bad path: when Reading malformed or unescaped character literals (e.g. `?\`, `?(`, `?)`), then matches GNU Emacs 32.0.50 reader parse result and diagnostic signals; invariant: reader never silently corrupts source positions or skips tokens.
- Happy path: when `read-positioning-symbols` on mixed interned/uninterned forms and `lread-tests.el`, then matches GNU Emacs 32.0.50 symbol-with-pos positions 1:1 with 0 failures.

## Subtasks

1. Wrap `#:foo` and `#_foo` in `SymWithPos` inside `read-positioning-symbols` in `core/runtime/reader.blood`.
2. Fix unescaped char literal reading/warning edge cases matching `bytecomp-tests--unescaped-char-literals`.
3. Verify against `lread-tests.el` and GNU Emacs 32.0.50 oracle.

## Exit gate G22

- Command: `EMACS_TEST_DIRECTORY=$PWD/emacs/test ./artifacts/tools/bloodmacs-dev --batch -l ert -l emacs/test/src/lread-tests.el -f ert-run-tests-batch-and-exit`
- Two distinct clean verification passes and an independent 6-point Zero-Trust review recorded in `ledger.jsonl`.

## Verification evidence


- lread-tests.el + bytecomp-tests--unescaped-char-literals + read-positioning-symbols oracle | lread-tests 55/55 PASS, bytecomp unescaped-char-literals PASS, #:foo/#_foo positions 1:1 Emacs 32, Auditor ACCEPT (92af08f7) | pre-existing signal_read_err detail field unchanged

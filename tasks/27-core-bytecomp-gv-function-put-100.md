---
id: "27"
title: "Core function-put, function-attributes, mountpoint & gv-tests.el 10/10 (bytecomp 111/111)"
priority: "P0"
status: done
depends_on: ["G26"]
gate_out: "G27"
tz: ["FR-01", "FR-02", "FR-05", "FR-11", "NFR-01"]
scenarios: ["scenarios/27-core-bytecomp-gv-function-put-100.feature"]
contracts: ["docs/contracts/elisp-compiler.md", "docs/contracts/elisp-runtime.md"]
files: ["core/runtime/subr_data.blood", "core/runtime/bytecode.blood", "core/runtime/subr_seq.blood", "cli/main.blood"]
---

## Outcome

Eliminate the final 4 failures in `bytecomp-tests.el` (`bytecomp-tests-function-put`, `bytecomp-function-attributes`, `bytecomp-tests--dest-mountpoint`, `bytecomp-tests--unescaped-char-literals`) and the 2 shared failures in `gv-tests.el`, reaching `bytecomp-tests.el` **111/111** and `gv-tests.el` **10/10**.

### Paths

- Bad path: when `function-put` / `gv` property lookup or `byte-compile` destination across filesystem mountpoint, then preserves symbol plist order, function attributes, and cross-device rename fallback (`EXDEV` -> copy+delete); invariant: zero silent plist loss or failed cross-device `.elc` atomic writes.
- Bad path: when Compiling source containing unescaped character literals, then emits exact GNU Emacs 32.0.50 byte-compiler warnings without aborting compilation; invariant: diagnostic messages and warning locations match Emacs 32.
- Happy path: when Unmodified `bytecomp-tests.el` (111/111) and `gv-tests.el` (10/10), then pass 100% with 0 unexpected failures.

## Subtasks

1. Fix `function-put` / symbol plist / function-attributes interaction shared by `bytecomp-tests-function-put`, `bytecomp-function-attributes`, and `gv-tests.el`.
2. Fix cross-mountpoint destination handling (`rename-file` / `file-attributes` devnum) for `bytecomp-tests--dest-mountpoint`.
3. Verify `bytecomp-tests.el` 111/111 and `gv-tests.el` 10/10 PASS.

## Exit gate G27

- Command: `EMACS_TEST_DIRECTORY=$PWD/emacs/test ./artifacts/tools/bloodmacs-dev --batch -l ert -l emacs/test/lisp/emacs-lisp/bytecomp-tests.el -l emacs/test/lisp/emacs-lisp/gv-tests.el -f ert-run-tests-batch-and-exit`
- Two distinct clean verification passes and an independent 6-point Zero-Trust review recorded in `ledger.jsonl`.

## Verification evidence


- bytecomp-tests.el (111/111) + gv-tests.el (10/10) + data/fns (159/159) | bytecomp 111/111 (100%) & gv 10/10 (100%) PASS on --dev & release, overriding-plist-environment & batch-byte-compile dispatch 1:1 Emacs 32, Auditor ACCEPT (4faf8287) | 3 minor pre-existing non-blocking notes tracked

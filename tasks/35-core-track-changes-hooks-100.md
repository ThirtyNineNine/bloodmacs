---
id: "35"
title: "Core track-changes (1/1) & before/after-change-functions hook parity"
priority: "P0"
status: done
depends_on: ["G32"]
gate_out: "G35"
tz: ["FR-03", "FR-11", "NFR-01"]
scenarios: ["scenarios/35-core-track-changes-hooks-100.feature"]
contracts: ["docs/contracts/text-buffer.md", "docs/contracts/oracle.md"]
files: ["core/editor/buffer.blood", "core/host_editor_edit.blood"]
---

## Outcome

Ensure `before-change-functions`, `after-change-functions`, `combine-after-change-calls`, and `inhibit-modification-hooks` fire with exact Emacs 32 `(beg end pre-change-len)` positions so unmodified `track-changes-tests.el` passes 1/1.

### Paths

- Bad path: when Nested buffer modifications or error raised inside `before-change-functions` / `after-change-functions`, then computes exact character ranges and unwinds hook inhibition cleanly without corrupting gap buffer state; invariant: modification hooks never fire out of order or leak `inhibit-modification-hooks` state.
- Happy path: when Unmodified `track-changes-tests.el` (1/1) and `buffer-tests.el`, then pass 100% matching GNU Emacs 32.0.50.

## Subtasks

1. Diagnose the `track-changes-tests.el` failure against GNU Emacs 32.0.50.
2. Fix `before-change-functions` / `after-change-functions` firing and `pre-change-len` accounting in `core/editor/buffer.blood` and `core/host_editor_edit.blood`.
3. Verify `track-changes-tests.el` and `buffer-tests.el` pass 100%.

## Exit gate G35

- Command: `EMACS_TEST_DIRECTORY=$PWD/emacs/test ./artifacts/tools/bloodmacs-dev --batch -l ert -l emacs/test/lisp/emacs-lisp/track-changes-tests.el -f ert-run-tests-batch-and-exit`
- Two distinct clean verification passes and an independent 6-point Zero-Trust review recorded in `ledger.jsonl`.

## Verification evidence


- EMACS_TEST_DIRECTORY=$PWD/emacs/test ./artifacts/tools/bloodmacs --batch -l ert -l emacs/test/lisp/emacs-lisp/track-changes-tests.el -l emacs/test/src/buffer-tests.el -l emacs/test/src/editfns-tests.el -l emacs/test/src/eval-tests.el -f ert-run-tests-batch-and-exit | 473/473 PASS (472+1 skip 1:1 Oracle), 4/4 track-changes random seeds PASS | combine-after-change-execute coalescing optimization deferred

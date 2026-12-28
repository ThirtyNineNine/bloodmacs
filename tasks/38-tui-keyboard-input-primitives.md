---
id: "38"
title: "TUI keyboard.c & kbd primitives (keyboard-tests.el / kbd-tests.el 100%)"
priority: "P0"
status: pending
depends_on: ["G36"]
gate_out: "G38"
tz: ["FR-06", "FR-11", "NFR-01", "NFR-02"]
scenarios: ["scenarios/38-tui-keyboard-input-primitives.feature"]
contracts: ["docs/contracts/display.md", "docs/contracts/oracle.md"]
files: ["core/ui/keyboard.blood", "core/host_ui.blood"]
---

## Outcome

Wire 100% of `emacs/src/keyboard.c` input-event, unread-command-events, macro, and command-loop C-primitives into the live VM and pass unmodified `keyboard-tests.el` and `kbd-tests.el` 100%.

### Paths

- Bad path: when Malformed event vectors, recursive edit quit (`C-g`), or empty/invalid keyboard macros, then handles `quit` unwinding and signals exact Emacs 32 errors without deadlocking input queue; invariant: specpdl and unread event queues unwind cleanly on every error/quit.
- Happy path: when Unmodified `emacs/test/src/keyboard-tests.el` and `kbd-tests.el`, then pass 100% matching GNU Emacs 32.0.50.

## Subtasks

1. Audit missing `keyboard.c` DEFUNs/DEFVARs via `scripts/defun_diff.py`.
2. Implement live keyboard/event/macro primitives in `core/ui/keyboard.blood` and wire into `core/host_ui.blood`.
3. Verify `keyboard-tests.el` and `kbd-tests.el` pass 100%.

## Exit gate G38

- Command: `EMACS_TEST_DIRECTORY=$PWD/emacs/test ./artifacts/tools/bloodmacs-dev --batch -l ert -l emacs/test/src/keyboard-tests.el -f ert-run-tests-batch-and-exit`
- Two distinct clean verification passes and an independent 6-point Zero-Trust review recorded in `ledger.jsonl`.

## Verification evidence

pending

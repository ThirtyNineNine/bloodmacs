---
id: "37"
title: "TUI keymap.c primitives & keymap-tests.el 100% parity"
priority: "P0"
status: done
depends_on: ["G36"]
gate_out: "G37"
tz: ["FR-06", "FR-11", "NFR-01", "NFR-02"]
scenarios: ["scenarios/37-tui-keymap-primitives.feature"]
contracts: ["docs/contracts/display.md", "docs/contracts/oracle.md"]
files: ["core/ui/keymap.blood", "core/host_tui_keymap.blood"]
---

## Outcome

Wire 100% of `emacs/src/keymap.c` Linux `DEFUN`s and `DEFVAR`s into the live VM (`core/ui/keymap.blood`, `core/host_ui.blood`) and pass unmodified `emacs/test/src/keymap-tests.el` 100%.

### Paths

- Bad path: when Cyclic parent keymap inheritance (`set-keymap-parent`), invalid key sequences, or remapped commands, then signals exact Emacs 32 errors without infinite loops or memory corruption; invariant: keymap lookup always terminates and preserves keymap GC roots.
- Happy path: when Unmodified `emacs/test/src/keymap-tests.el`, then passes 100% matching GNU Emacs 32.0.50.

## Subtasks

1. Audit missing `keymap.c` DEFUNs/DEFVARs via `scripts/defun_diff.py`.
2. Implement live keymap primitives in `core/ui/keymap.blood` and wire them in `core/host_ui.blood` with full GC rooting.
3. Verify `keymap-tests.el` passes 100%.

## Exit gate G37

- Command: `EMACS_TEST_DIRECTORY=$PWD/emacs/test ./artifacts/tools/bloodmacs-dev --batch -l ert -l emacs/test/src/keymap-tests.el -f ert-run-tests-batch-and-exit`
- Two distinct clean verification passes and an independent 6-point Zero-Trust review recorded in `ledger.jsonl`.

## Verification evidence


- EMACS_TEST_DIRECTORY=$PWD/emacs/test timeout 30 ./artifacts/tools/bloodmacs --batch -l ert -l emacs/test/src/keymap-tests.el -f ert-run-tests-batch-and-exit | 47/47 PASS (0.058s), 29/29 keymap.c DEFUNs, lookup_key_100k 65% | TUI display/window primitives tracked in Batch F

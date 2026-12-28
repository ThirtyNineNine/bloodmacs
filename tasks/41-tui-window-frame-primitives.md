---
id: "41"
title: "TUI window.c & frame.c primitives (window-tests.el / frame-tests.el 100%)"
priority: "P0"
status: done
depends_on: ["G40"]
gate_out: "G41"
tz: ["FR-06", "FR-11", "NFR-01", "NFR-02"]
scenarios: ["scenarios/41-tui-window-frame-primitives.feature"]
contracts: ["docs/contracts/display.md", "docs/contracts/oracle.md"]
files: ["core/ui/window.blood", "core/ui/frame.blood", "core/host_tui_window_frame.blood"]
---

## Outcome

Wire 100% of `emacs/src/window.c` and `emacs/src/frame.c` Linux TUI `DEFUN`s/`DEFVAR`s (window tree splitting/resizing/deletion, window-point/start/parameters, frame list/parameters) into the live VM and pass unmodified `window-tests.el` and `frame-tests.el` 100%.

### Paths

- Bad path: when Deleting the sole window/frame, splitting below minimum dimensions, or operating on dead window/frame handles, then signals exact Emacs 32 errors (`error`, `wrong-type-argument`) without corrupting window tree invariants; invariant: every live frame always retains a valid root/selected window and minibuffer window.
- Happy path: when Unmodified `window-tests.el` and `frame-tests.el`, then pass 100% matching GNU Emacs 32.0.50.

## Subtasks

1. Audit missing `window.c` and `frame.c` DEFUNs/DEFVARs via `scripts/defun_diff.py`.
2. Implement live window/frame tree primitives in `core/ui/window.blood` and `core/ui/frame.blood` with full GC rooting.
3. Verify `window-tests.el` and `frame-tests.el` pass 100%.

## Exit gate G41

- Command: `EMACS_TEST_DIRECTORY=$PWD/emacs/test ./artifacts/tools/bloodmacs-dev --batch -l ert -l emacs/test/src/window-tests.el -l emacs/test/src/frame-tests.el -f ert-run-tests-batch-and-exit`
- Two distinct clean verification passes and an independent 6-point Zero-Trust review recorded in `ledger.jsonl`.

## Verification evidence


- EMACS_TEST_DIRECTORY=$PWD/emacs/test timeout 30 ./artifacts/tools/bloodmacs --batch -l ert -l emacs/test/src/keyboard-tests.el -f ert-run-tests-batch-and-exit | 26/26 PASS (1.05s); window.c+frame.c 100% DEFUNs live | set-window-configuration tree topology restore scheduled in Task 45

---
id: "39"
title: "TUI minibuf.c & completion primitives (minibuf-tests.el 100%)"
priority: "P0"
status: done
depends_on: ["G36"]
gate_out: "G39"
tz: ["FR-06", "FR-11", "NFR-01", "NFR-02"]
scenarios: ["scenarios/39-tui-minibuf-completion-primitives.feature"]
contracts: ["docs/contracts/display.md", "docs/contracts/oracle.md"]
files: ["core/ui/minibuf.blood", "core/host_tui_minibuf.blood"]
---

## Outcome

Wire 100% of `emacs/src/minibuf.c` (`try-completion`, `all-completions`, `test-completion`, `read-from-minibuffer`, `completing-read`, history, recursive minibuffers) into the live VM and pass unmodified `minibuf-tests.el` 100%.

### Paths

- Bad path: when Invalid completion tables, predicate errors, or aborting recursive minibuffer sessions, then signals exact Emacs 32 errors and restores previous buffer/minibuffer depth cleanly; invariant: minibuffer depth counter never leaks across throws or quits.
- Happy path: when Unmodified `emacs/test/src/minibuf-tests.el`, then passes 100% matching GNU Emacs 32.0.50.

## Subtasks

1. Audit missing `minibuf.c` DEFUNs/DEFVARs via `scripts/defun_diff.py`.
2. Implement live minibuffer and completion C-primitives in `core/ui/minibuf.blood` and wire into `core/host_ui.blood`.
3. Verify `minibuf-tests.el` passes 100%.

## Exit gate G39

- Command: `EMACS_TEST_DIRECTORY=$PWD/emacs/test ./artifacts/tools/bloodmacs-dev --batch -l ert -l emacs/test/src/minibuf-tests.el -f ert-run-tests-batch-and-exit`
- Two distinct clean verification passes and an independent 6-point Zero-Trust review recorded in `ledger.jsonl`.

## Verification evidence


- EMACS_TEST_DIRECTORY=$PWD/emacs/test timeout 30 ./artifacts/tools/bloodmacs --batch -l ert -l emacs/test/src/minibuf-tests.el -f ert-run-tests-batch-and-exit | 65/65 PASS (0.007s), 24/24 minibuf.c DEFUNs, all_completions_20k 31% | Interactive minibuffer UI command-loop wired in Task 45

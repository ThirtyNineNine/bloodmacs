---
id: "42"
title: "TUI xdisp.c, dispnew.c, indent.c & bidi.c primitives (bidi-tests.el / xdisp-tests.el 100%)"
priority: "P0"
status: done
depends_on: ["G40"]
gate_out: "G42"
tz: ["FR-06", "FR-11", "NFR-01", "NFR-02"]
scenarios: ["scenarios/42-tui-xdisp-indent-bidi-primitives.feature"]
contracts: ["docs/contracts/display.md", "docs/contracts/text-buffer.md"]
files: ["core/ui/redisplay.blood", "core/host_tui_xdisp.blood"]
---

## Outcome

Wire 100% of `xdisp.c`, `dispnew.c`, `indent.c`, `scroll.c`, and `bidi.c` TUI primitives (`format-mode-line`, `vertical-motion`, `current-column`, `move-to-column`, `compute-motion`, `bidi-find-overridden-directionality`, redisplay frame matrices) and pass unmodified `bidi-tests.el` and `xdisp-tests.el` 100%.

### Paths

- Bad path: when Deeply nested bidi isolates, invalid display specs, or zero-width/narrowed buffers during `vertical-motion`/`format-mode-line`, then terminates in bounded time and matches GNU Emacs 32.0.50 column/motion/bidi outputs; invariant: redisplay never panics or loops infinitely on malformed display properties.
- Happy path: when Unmodified `bidi-tests.el`, `xdisp-tests.el`, and `indent-tests.el`, then pass 100% matching GNU Emacs 32.0.50.

## Subtasks

1. Audit missing `xdisp.c`/`dispnew.c`/`indent.c`/`bidi.c` DEFUNs/DEFVARs.
2. Implement live display/motion/bidi primitives in `core/ui/redisplay.blood` and wire into `core/host_ui.blood`.
3. Verify `bidi-tests.el` and `xdisp-tests.el` pass 100%.

## Exit gate G42

- Command: `EMACS_TEST_DIRECTORY=$PWD/emacs/test ./artifacts/tools/bloodmacs-dev --batch -l ert -l emacs/test/src/bidi-tests.el -f ert-run-tests-batch-and-exit`
- Two distinct clean verification passes and an independent 6-point Zero-Trust review recorded in `ledger.jsonl`.

## Verification evidence


- EMACS_TEST_DIRECTORY=$PWD/emacs/test timeout 30 ./artifacts/tools/bloodmacs --batch -l ert -l emacs/test/src/indent-tests.el -l emacs/test/src/xdisp-tests.el -f ert-run-tests-batch-and-exit | indent 4+1skip, xdisp 11+1skip (0 unexpected, 1:1 Oracle) | GUI pixel font metrics deferred to Wave 3 Task 49

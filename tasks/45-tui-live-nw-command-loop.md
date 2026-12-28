---
id: "45"
title: "TUI live interactive bloodmacs -nw command-loop over Vm (remove cli/tty_app.blood stub)"
priority: "P0"
status: pending
depends_on: ["G44"]
gate_out: "G45"
tz: ["FR-06", "FR-07", "FR-11", "NFR-01", "NFR-02", "NFR-04"]
scenarios: ["scenarios/45-tui-live-nw-command-loop.feature"]
contracts: ["docs/contracts/display.md", "docs/contracts/acceptance.md"]
files: ["cli/main.blood", "core/host_ui.blood", "core/ui/tty.blood"]
---

## Outcome

Replace the standalone `cli/tty_app.blood` prototype stub with the real `bloodmacs -nw` interactive command-loop driven by `Vm` (`command-line`, `top-level`, `recursive-edit`, live keymap dispatch, `M-x`, `C-x C-f`, `C-x C-s`, `C-x C-c`, PTY redisplay).

### Paths

- Bad path: when `bloodmacs -nw` receiving invalid UTF-8 keys, `C-g` quit, `SIGWINCH`, or `ENOSPC` during `C-x C-s`, then handles errors in the Elisp command-loop without crashing, corrupting files, or leaving terminal in raw mode; invariant: zero standalone `cli/tty_app.blood` stub remains in the repository.
- Happy path: when PTY-driven `bloodmacs -nw` session opening, editing, saving, running `M-x`, and exiting with `C-x C-c`, then behaves identically to GNU Emacs 32.0.50 `-nw` with clean terminal restore.

## Subtasks

1. Wire `cli/main.blood` `-nw` mode directly into `Vm` `normal-top-level` / `recursive-edit` and live TTY redisplay.
2. Delete the standalone `cli/tty_app.blood` stub completely (Zero-Trust anti-stub gate).
3. Verify automated PTY end-to-end tests (`C-x C-f`, edit, `C-x C-s`, `M-x`, `C-x C-c`, `SIGWINCH`).

## Exit gate G45

- Command: `test ! -e cli/tty_app.blood && python3 scripts/judge.py run --wave tui --strict`
- Two distinct clean verification passes and an independent 6-point Zero-Trust review recorded in `ledger.jsonl`.

## Verification evidence

pending

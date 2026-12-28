---
id: "43"
title: "TUI term.c, terminal.c, cm.c & terminfo primitives (term-tests.el 100%)"
priority: "P0"
status: done
depends_on: ["G40"]
gate_out: "G43"
tz: ["FR-06", "FR-11", "NFR-01", "NFR-02"]
scenarios: ["scenarios/43-tui-term-terminal-terminfo-primitives.feature"]
contracts: ["docs/contracts/display.md", "docs/contracts/oracle.md"]
files: ["core/ui/tty.blood", "core/host_tui_term.blood"]
---

## Outcome

Wire 100% of `term.c`, `terminal.c`, `cm.c`, and `tparam.c` primitives (TTY capabilities, color/truecolor, ANSI diff rendering, `tty-type`, `terminal-list`, `terminal-parameter`, `suspend-tty`, `resume-tty`) and pass all remaining TUI `src-tests` 100%.

### Paths

- Bad path: when Unknown `TERM`, missing terminfo entry, non-TTY pipe stdin/stdout, or `SIGWINCH` resize race, then degrades cleanly to dumb/fallback TTY capabilities and restores terminal mode on exit/error; invariant: raw termios state is always restored on normal exit or signal unwind.
- Happy path: when All TUI `emacs/test/src/*-tests.el` suites and `scripts/judge.py run --wave tui --strict`, then pass 100% with 369/369 TUI DEFUNs wired.

## Subtasks

1. Audit remaining TUI DEFUNs/DEFVARs (`term.c`, `terminal.c`, `cm.c`, `dispnew.c`) via `scripts/defun_diff.py --task 21 --list-missing`.
2. Implement live TTY/terminfo primitives in `core/ui/tty.blood` and wire into `core/host_ui.blood`.
3. Verify `scripts/judge.py run --wave tui --strict` passes 100%.

## Exit gate G43

- Command: `python3 scripts/judge.py run --wave tui --strict`
- Two distinct clean verification passes and an independent 6-point Zero-Trust review recorded in `ledger.jsonl`.

## Verification evidence


- timeout 120 python3 scripts/judge.py run --wave tui --strict | TUI 369/369 DEFUNs (100%), 8/8 TUI suites FAIL=0 (148 ERT), terminal-tests 1/1 PASS | Interactive TTY command loop wired in Task 45

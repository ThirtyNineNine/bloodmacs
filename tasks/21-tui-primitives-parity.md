---
id: "21"
title: "TUI C-примитивы 100%: `keymap`, `keyboard`, `minibuf`, `window`, `frame`, `xdisp`, `term`, `bidi`"
priority: P1
status: pending
depends_on: ["G20"]
gate_out: G21
tz: ["FR-06", "NFR-01", "NFR-03", "NFR-05", "NFR-06", "NFR-10"]
scenarios: ["scenarios/21-tui-primitives-parity.feature"]
contracts: ["docs/contracts/display.md", "docs/contracts/text-buffer.md", "docs/contracts/perf.md"]
files: ["core/host_ui.blood", "core/ui/keymap.blood", "core/ui/keyboard.blood", "core/ui/minibuf.blood", "core/ui/window.blood", "core/ui/frame.blood", "core/ui/redisplay.blood", "core/ui/tty.blood", "core/text/bidi.blood"]
verify: ["python3 scripts/judge.py verify-freeze", "python3 scripts/judge.py run --task 21 --strict"]
---

# 21 -- TUI C-примитивы 100%: `keymap`, `keyboard`, `minibuf`, `window`, `frame`, `xdisp`, `term`, `bidi`

## Outcome

Реализовать и подключить к живому `Vm` все 372 TUI-примитива (`keymap.c`, `keyboard.c`, `minibuf.c`, `window.c`, `frame.c`, `xdisp.c`, `dispnew.c`, `term.c`, `bidi.c`) с 100% прохождением TUI-тестов в `emacs/test/src/`: `bidi`, `keymap`, `keyboard`, `minibuf`, `window`, `xdisp` (`0 unexpected`).

> **Rolling Wave Frame:** 100% surface & exit gate are frozen in `scripts/judge.py`; detailed sub-task slicing is finalized on live judge output at WAVE-EXIT Core (20).

## Subtasks

### 21.1 `keymap`, `keyboard`, `minibuf` в живом VM

- **Bad path -- recursive minibuffer abort, `C-g` quit, malformed key sequences, invalid keymaps.** Given negative cases in `keymap-tests.el`, `keyboard-tests.el`, `minibuf-tests.el`, when executed on `bloodmacs`, then no timeout occurs (`keyboard-tests.el` completes cleanly) and exact quit/error signals unwind minibuffer depth; invariant: `minibuffer-depth` and `this-command-keys` never corrupt. `[FR-06, NFR-01, NFR-05]`
- **Happy path -- 100% ERT pass on keymap/keyboard/minibuf suites.** Given unmodified oracle suites, when run via `./artifacts/tools/bloodmacs -Q --batch`, then all 3 suites pass with `0 unexpected`; invariant: every primitive wired in `core/host_ui.blood`. `[FR-06, NFR-06]`

### 21.2 `window`, `frame`, `xdisp`, `term`, `bidi` в живом VM

- **Bad path -- deleting sole window/frame, dead window selection, extreme long lines and RTL/bidi runs.** Given negative tests in `window-tests.el`, `xdisp-tests.el`, `bidi-tests.el`, when executed on `bloodmacs`, then exact errors fire and long-line layout stays O(viewport) without hang; invariant: window tree invariants and terminal state remain valid. `[FR-06, NFR-03]`
- **Happy path -- 100% ERT pass on window/xdisp/bidi suites under perf budget.** Given unmodified oracle suites and `bench_gate`, when executed sequentially, then `0 unexpected` and `bench_gate <= 0,80x`; invariant: full 372 TUI `DEFUN` layer ready for live `-nw`. `[FR-06, NFR-03, NFR-10]`

## Exit gate G21

Все TUI-тесты `emacs/test/src/{bidi,keymap,keyboard,minibuf,window,xdisp}-tests.el` проходят `0 unexpected` без таймаутов; `bench_gate <= 0,80x`; `todo.py validate` = 0.


**Машинный манифест задачи (`scripts/defun_diff.py --task 21 --strict`):**
- C-файлы (14): `callint.c, cmds.c, dispnew.c, frame.c, indent.c, keyboard.c, keymap.c, menu.c, minibuf.c, term.c, terminal.c, textconv.c, window.c, xdisp.c`
- Тесты `emacs/test/src/` (8): `callint-tests.el, cmds-tests.el, indent-tests.el, keyboard-tests.el, keymap-tests.el, minibuf-tests.el, terminal-tests.el, xdisp-tests.el`

## Verification evidence

pending

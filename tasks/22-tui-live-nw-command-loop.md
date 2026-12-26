---
id: "22"
title: "Живой интерактивный `bloodmacs -nw` поверх `Vm` (удаление автономной заглушки `cli/tty_app.blood`)"
priority: P1
status: pending
depends_on: ["G21"]
gate_out: G22
tz: ["FR-06", "FR-07", "NFR-01", "NFR-02", "NFR-03", "NFR-04", "NFR-10"]
scenarios: ["scenarios/22-tui-live-nw-command-loop.feature"]
contracts: ["docs/contracts/display.md", "docs/contracts/perf.md"]
files: ["cli/main.blood", "cli/tty_app.blood", "core/ui/tty.blood", "core/ui/redisplay.blood"]
verify: ["python3 scripts/judge.py verify-freeze", "python3 scripts/judge.py run --wave tui --strict"]
---

# 22 -- Живой интерактивный `bloodmacs -nw` поверх `Vm` (удаление автономной заглушки `cli/tty_app.blood`)

## Outcome

Полностью убрать хардкодный блокнот из `cli/tty_app.blood` и подключить `bloodmacs -nw` к настоящему `command-loop` поверх живого `Vm` (`read-key-sequence -> key-binding -> call-interactively -> redisplay`), включая реальные `M-x`, `C-x C-f`, `M-:`, `C-x 2`/`3`/`1`/`o`, `C-s`, `C-x C-s`, `C-x C-c` и гарантированное восстановление termios при аварии.

> **Rolling Wave Frame:** 100% surface & exit gate are frozen in `scripts/judge.py`; detailed sub-task slicing is finalized on live judge output at WAVE-EXIT Core (20).

## Subtasks

### 22.1 Замена заглушки `cli/tty_app.blood` на живой `Vm` command-loop

- **Bad path -- unexpected SIGINT/SIGWINCH/EOF or Lisp error in `-nw` leaves terminal corrupted.** Given a PTY session receiving malformed escape sequences, `C-g`, resize, or Lisp signal, when `bloodmacs -nw` handles or exits, then termios raw mode is always restored and Lisp errors land in `*Messages*`/echo area without crashing; invariant: terminal is never left in raw mode on exit. `[FR-06, NFR-04]`
- **Happy path -- real interactive `-nw` driven 100% by Elisp keymaps and `Vm`.** Given a real PTY test driving `bloodmacs -nw` with `M-:`, `M-x`, `C-x C-f`, `C-x 2`, editing, `C-x C-s`, `C-x C-c`, when executed end-to-end, then edits persist to disk, Elisp commands execute in live `Vm`, and 1-write diff redisplay beats C Emacs latency; invariant: zero hardcoded editor commands remain in `cli/tty_app.blood`. `[FR-06, NFR-02, NFR-03]`

## Exit gate G22

PTY-интеграционный тест реального `./artifacts/tools/bloodmacs -nw` проходит (`M-:`, `M-x`, `C-x C-f`, `C-x 2`, `C-x C-s`, `C-x C-c`, восстановление termios); заглушка удалена; `bench_gate <= 0,80x`; `todo.py validate` = 0.

## Verification evidence

pending

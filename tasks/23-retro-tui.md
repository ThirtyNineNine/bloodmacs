---
id: "23"
title: "RETRO-3 (TUI): живая проверка терминала, профиль редисплея, Zero-Trust аудит и переоценка"
priority: P1
status: pending
depends_on: ["G22"]
gate_out: G23
tz: ["NFR-01", "NFR-03", "NFR-09", "NFR-10"]
scenarios: ["scenarios/23-retro-tui.feature"]
contracts: ["docs/contracts/acceptance.md", "docs/contracts/perf.md"]
files: ["scripts/parity_report.sh", "README.md", "TODO.md"]
verify: ["python3 scripts/judge.py verify-freeze", "python3 /home/veschin/.gemini/config/skills/rdd/scripts/todo.py --root . audit-links"]
---

# 23 -- RETRO-3 (TUI): живая проверка терминала, профиль редисплея, Zero-Trust аудит и переоценка

## Outcome

Блокирующая точка переоценки после задач 21–22: ручная и автоматическая PTY-проверка живого `bloodmacs -nw`, профилирование редисплея и латентности ввода, Zero-Trust проверка ссылок, обновление `README.md` и проверка готовности к пакетным менеджерам и Doom `-nw`.

> **Rolling Wave Frame:** 100% surface & exit gate are frozen in `scripts/judge.py`; detailed sub-task slicing is finalized on live judge output at WAVE-EXIT Core (20).

## Subtasks

### 23.1 Аудит живого `-nw`, профиля редисплея и TUI-паритета

- **Bad path -- leftover hardcoded stub in `cli/tty_app.**blood` or TTY frame latency >= C blocks G23. Given audit of `cli/tty_app.blood`, `parity_report.sh`, and `bench_gate`, when any stub or regression is found, then G23 stays closed and task 21/22 reopens; invariant: 100% live Elisp `-nw` before package/Doom gate. `[NFR-02, NFR-03, NFR-09]`
- **Happy path -- clean TUI audit and exact runnable `-nw` command delivered to owner.** Given passing PTY tests, `todo.py validate && audit-links` = 0, and updated `README.md`, then G23 closes and task 24 unlocks; invariant: owner can immediately test `./artifacts/tools/bloodmacs -nw`. `[NFR-09, NFR-10]`

## Exit gate G23

100% TUI `src-tests` + PTY `-nw` тесты PASS; `todo.py validate` & `audit-links` = 0; профиль редисплея `< 1,0x`; обновлён `README.md` и передана команда запуска `-nw` владельцу.

## Verification evidence

pending

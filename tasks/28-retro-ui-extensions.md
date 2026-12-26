---
id: "28"
title: "RETRO-4 (UI + Extensions): переоценка курса, проверка графики/компиляции, профиль и долг"
priority: P2
status: pending
depends_on: ["G26", "G27"]
gate_out: G28
tz: ["NFR-01", "NFR-03", "NFR-09", "NFR-10"]
scenarios: ["scenarios/28-retro-ui-extensions.feature"]
contracts: ["docs/contracts/acceptance.md", "docs/contracts/perf.md"]
files: ["scripts/parity_report.sh", "README.md", "TODO.md"]
verify: ["python3 scripts/judge.py verify-freeze", "python3 /home/veschin/.gemini/config/skills/rdd/scripts/todo.py --root . audit-links"]
---

# 28 -- RETRO-4 (UI + Extensions): переоценка курса, проверка графики/компиляции, профиль и долг

## Outcome

Блокирующая точка переоценки после задач 26–27: проверка реального Linux GUI (`pgtk`), нативной компиляции (`comp.c`), `treesit.c` и `--daemon`, профилирование рендеринга/компиляции, Zero-Trust аудит и финальное планирование полного прогона `emacs/test/`.

> **Rolling Wave Frame:** 100% surface & exit gate are frozen in `scripts/judge.py`; detailed sub-task slicing is finalized on live judge output at WAVE-EXIT TUI (25).

## Subtasks

### 28.1 Zero-Trust аудит GUI, `comp`, `treesit` и `--daemon`

- **Bad path -- hollow GUI/comp fake, memory leak, or Core/TUI regression blocks G28.** Given full audit across `parity_report.sh`, `bench_gate`, and `todo.py audit-links`, when any fake or regression is detected, then G28 stays closed and task 26/27 reopens; invariant: real rendering and real codegen verified before final parity sprint. `[NFR-02, NFR-03, NFR-09]`
- **Happy path -- all UI and extension systems verified and `README.**md` updated from script. Given passing audits and profiles, when G28 closes, then task 29 unlocks; invariant: zero unverified claims. `[NFR-09, NFR-10]`

## Exit gate G28

`pgtk`, `comp`, `treesit`, `--daemon` и все предыдущие Core/TUI тесты зелёные; `todo.py validate` & `audit-links` = 0; профиль записан; `README.md` обновлён.

## Verification evidence

pending

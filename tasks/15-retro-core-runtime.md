---
id: "15"
title: "RETRO-1 (Core Runtime): переоценка курса, Zero-Trust аудит, профиль и долг"
priority: P0
status: pending
depends_on: ["G14"]
gate_out: G15
tz: ["NFR-01", "NFR-03", "NFR-09", "NFR-10"]
scenarios: ["scenarios/15-retro-core-runtime.feature"]
contracts: ["docs/contracts/acceptance.md", "docs/contracts/perf.md"]
files: ["scripts/parity_report.sh", "README.md", "TODO.md"]
verify: ["python3 scripts/judge.py verify-freeze", "python3 /home/veschin/.gemini/config/skills/rdd/scripts/todo.py --root . audit-links"]
---

# 15 -- RETRO-1 (Core Runtime): переоценка курса, Zero-Trust аудит, профиль и долг

## Outcome

Обязательная блокирующая точка переоценки после задач 13–14: проверка соответствия бизнес-цели (движемся ли по кратчайшему пути к `Core Checkpoint`), Zero-Trust аудит (`todo.py validate`, `todo.py audit-links`, 0 сиротских файлов/заглушек), профиль горячих путей и обновление измеренных цифр в `README.md`.

## Subtasks

### 15.1 Технический Zero-Trust аудит и профилирование

- **Bad path -- regression, orphan file, or unverified number blocks wave progression.** Given any failing `todo.py audit-links`, `bench_gate >= 1,0x`, or hand-edited metric in `README.md`, when RETRO-1 runs, then G15 stays closed and affected tasks reopen; invariant: no defect or unlinked artifact crosses a RETRO gate. `[NFR-03, NFR-09, NFR-10]`
- **Happy path -- clean technical audit and fresh measurements recorded.** Given `parity_report.sh`, `bench_gate`, and `todo.py validate && todo.py audit-links`, when all run sequentially, then all pass cleanly and `README.md` reflects exact machine-measured percentages; invariant: single source of truth verified. `[NFR-01, NFR-09, NFR-10]`

### 15.2 Бизнес-переоценка курса перед задачами 16–17

- **Bad path -- scope drift or wrong dependency priority detected.** Given remaining Core tasks 16–17, when actual `parity_report.sh` failure list contradicts task scope, then `TODO.md`/task cards are updated before starting 16–17; invariant: next tasks target real measured blockers only. `[NFR-09, NFR-10]`
- **Happy path -- validated scope and owner summary published.** Given verified Runtime parity and profiling numbers, when RETRO-1 closes, then concise manager summary is posted and tasks 16–17 unlock; invariant: zero unverified claims. `[NFR-09, NFR-10]`

## Exit gate G15

`todo.py validate` = 0; `todo.py audit-links` = 0; `./scripts/parity_report.sh` и `bench_gate` пройдены и занесены в evidence; обновлён `README.md` без ручной меты; проведён независимый аудит.

## Verification evidence

pending

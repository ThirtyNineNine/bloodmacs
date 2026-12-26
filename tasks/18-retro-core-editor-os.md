---
id: "18"
title: "RETRO-2 (Core Editor + OS): переоценка курса, Zero-Trust аудит, профиль и регрессии"
priority: P0
status: pending
depends_on: ["G16", "G17"]
gate_out: G18
tz: ["NFR-01", "NFR-03", "NFR-09", "NFR-10"]
scenarios: ["scenarios/18-retro-core-editor-os.feature"]
contracts: ["docs/contracts/acceptance.md", "docs/contracts/perf.md"]
files: ["scripts/parity_report.sh", "README.md", "TODO.md"]
verify: ["python3 scripts/judge.py verify-freeze", "python3 /home/veschin/.gemini/config/skills/rdd/scripts/todo.py --root . audit-links"]
---

# 18 -- RETRO-2 (Core Editor + OS): переоценка курса, Zero-Trust аудит, профиль и регрессии

## Outcome

Обязательная блокирующая точка переоценки после закрытия Core Editor (16) и Core OS/Formats (17): полная проверка 100% Core `emacs/test/src/*-tests.el`, профилирование буферов/поиска/файлов/процессов, Zero-Trust проверка ссылок и корректировка плана перед корпусом `lisp/emacs-lisp`.

## Subtasks

### 18.1 Полный регрессионный и Zero-Trust аудит Core C-ядра

- **Bad path -- any Core `src/*-tests.**el` regression or perf regression blocks G18. Given full `./scripts/parity_report.sh` and `bench_gate`, when any Core suite fails or exceeds budget, then G18 stays closed and the offending task reopens; invariant: zero Core C-module regressions reach task 19. `[NFR-01, NFR-03, NFR-09]`
- **Happy path -- all Core `src/*-tests.**el` green and profiled. Given all Core suites passing, `todo.py validate && todo.py audit-links` = 0, and `README.md` updated from `parity_report.sh`, then G18 records verified numbers; invariant: every figure matches live output. `[NFR-09, NFR-10]`

### 18.2 Переоценка курса и рисков перед чистым Elisp корпусом

- **Bad path -- hidden missing subr required by `emacs/test/lisp/emacs-lisp/`.** Given quick probe on `lisp/emacs-lisp` tests, when a missing Core subr is found, then it is logged into task 19 scope explicitly; invariant: zero hidden surprises. `[NFR-09, NFR-10]`
- **Happy path -- confirmed readiness for task 19 and concise owner update posted.** Given clean Core C-layer metrics, when RETRO-2 closes, then task 19 unlocks; invariant: business goal and Core Checkpoint remain on track. `[NFR-09, NFR-10]`

## Exit gate G18

100% Core `emacs/test/src/*-tests.el` PASS в `./scripts/parity_report.sh`; `bench_gate <= 0,80x`; `todo.py validate` + `todo.py audit-links` = 0; обновлён `README.md`.

## Verification evidence

pending

---
id: "20"
title: "WAVE-EXIT Core Checkpoint: сквозная приёмка ядра, честный `bench-gate`, отчёт владельцу"
priority: P0
status: pending
depends_on: ["G19"]
gate_out: G20
tz: ["FR-01", "FR-02", "FR-03", "FR-04", "FR-05", "FR-07", "FR-10", "FR-11", "NFR-01", "NFR-03", "NFR-06", "NFR-07", "NFR-10"]
scenarios: ["scenarios/20-wave-exit-core-checkpoint.feature"]
contracts: ["docs/contracts/acceptance.md", "docs/contracts/oracle.md", "docs/contracts/perf.md"]
files: ["README.md", "scripts/parity_report.sh", "scripts/bench_gate/main.blood"]
verify: ["python3 scripts/judge.py verify-freeze", "python3 scripts/judge.py run --wave core --strict", "python3 /home/veschin/.gemini/config/skills/rdd/scripts/todo.py --root . audit-links"]
---

# 20 -- WAVE-EXIT Core Checkpoint: сквозная приёмка ядра, честный `bench-gate`, отчёт владельцу

## Outcome

Официальное закрытие Волны 1 (`Core Checkpoint`): сквозная проверка всего базового ядра (`937 DEFUN`, `loadup.el` 108/108, `.bdmp <= 20 МБ`, старт `<= 20 мс`, 100% Core `src/*-tests.el` + `lisp/emacs-lisp/*-tests.el`, честный `bench_gate < 1,0x`, `RSS <= C`), обновление `README.md` и показ runnable-команд владельцу перед открытием Волны 2 (TUI).

## Subtasks

### 20.1 Сквозная приёмка Core Checkpoint на `main`

- **Bad path -- any unmet Core Checkpoint threshold blocks Wave 2.** Given any Core test failure, `.bdmp > 20 MiB`, cold start `> 20 ms`, `bench_gate >= 1,0x`, or `todo.py validate != 0`, when WAVE-EXIT Core runs, then G20 stays closed and Wave 2 (`21`) remains blocked; invariant: Wave 2 never starts on an unfinished Core. `[NFR-03, NFR-07, NFR-10]`
- **Happy path -- all Core Checkpoint criteria verified and demonstrated.** Given clean `parity_report.sh`, `emacs/test/lisp/emacs-lisp/*-tests.el`, `bench_gate`, `todo.py validate && todo.py audit-links`, when executed on `main`, then Core Checkpoint table in `README.md` reaches 100% and exact verification commands are delivered to owner; invariant: reproducible end-to-end Core MVP. `[NFR-01, NFR-07, NFR-10]`

## Exit gate G20

`loadup.el` 108/108; `.bdmp <= 20 MiB` & cold start `<= 20 ms`; 100% Core `src-tests` + `lisp/emacs-lisp`; `bench_gate < 1,0x`, `RSS <= C`; `todo.py validate` & `audit-links` = 0; push `origin/main` и показ владельцу.

## Verification evidence

pending

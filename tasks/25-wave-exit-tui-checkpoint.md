---
id: "25"
title: "WAVE-EXIT TUI Checkpoint: сквозная приёмка терминального Emacs и `bench-gate < 1,0x`, показ владельцу"
priority: P1
status: pending
depends_on: ["G24"]
gate_out: G25
tz: ["FR-06", "FR-08", "FR-09", "NFR-01", "NFR-03", "NFR-06", "NFR-07", "NFR-10"]
scenarios: ["scenarios/25-wave-exit-tui-checkpoint.feature"]
contracts: ["docs/contracts/acceptance.md", "docs/contracts/display.md", "docs/contracts/package-doom.md", "docs/contracts/oracle.md", "docs/contracts/perf.md"]
files: ["README.md", "scripts/parity_report.sh", "scripts/bench_gate/main.blood"]
verify: ["python3 scripts/judge.py verify-freeze", "python3 scripts/judge.py run --wave core --strict", "python3 scripts/judge.py run --wave tui --strict"]
---

# 25 -- WAVE-EXIT TUI Checkpoint: сквозная приёмка терминального Emacs и `bench-gate < 1,0x`, показ владельцу

## Outcome

Официальное закрытие Волны 2 (`TUI Checkpoint`, 1 309 Linux `DEFUN`): сквозная приёмка полнофункционального терминального Emacs (`bloodmacs -nw`), 100% Core + TUI тестов, пакетных менеджеров, внутреннего гейта Doom `-nw` и честного subprocess `bench_gate < 1,0x`; обновление `README.md` и показ владельцу перед Волной 3 (UI).

> **Rolling Wave Frame:** 100% surface & exit gate are frozen in `scripts/judge.py`; detailed sub-task slicing is finalized on live judge output at WAVE-EXIT Core (20).

## Subtasks

### 25.1 Сквозная приёмка TUI Checkpoint на `main`

- **Bad path -- any Core/TUI regression, failing Doom `-nw`, or `bench_gate >= 1,0x` blocks Wave 3.** Given full TUI acceptance run on `main`, when any check fails, then G25 stays closed and Wave 3 (`26`/`27`) remains locked; invariant: TUI Emacs is 100% usable daily before GUI work begins. `[NFR-03, NFR-07, NFR-10]`
- **Happy path -- full TUI Checkpoint green and delivered to owner.** Given 100% Core + TUI parity in `README.md` (clean names, no Doom mention), passing internal Doom `-nw` subprocess benchmark `< 1,0x`, and `todo.py validate && audit-links` = 0, then G25 closes with exact runnable commands for owner; invariant: production-ready TUI Emacs MVP. `[NFR-01, NFR-07, NFR-10]`

## Exit gate G25

100% Core + TUI `emacs/test/src/*-tests.el` PASS; живой `bloodmacs -nw` + пакеты + внутренний Doom `-nw` PASS с subprocess `bench_gate < 1,0x`; `todo.py validate` & `audit-links` = 0; push `origin/main` и приёмка владельцем.

## Verification evidence

pending

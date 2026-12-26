---
id: "29"
title: "Полный паритет `emacs/test/` (6 914 ERT), PGO/LTO и адаптеры macOS/Windows"
priority: P2
status: pending
depends_on: ["G28"]
gate_out: G29
tz: ["FR-12", "NFR-01", "NFR-03", "NFR-04", "NFR-06", "NFR-08", "NFR-10"]
scenarios: ["scenarios/29-ui-full-parity-pgo-cross-os.feature"]
contracts: ["docs/contracts/gui-platforms.md", "docs/contracts/oracle.md", "docs/contracts/perf.md"]
files: ["core/os/macos.blood", "core/os/windows.blood", "scripts/parity_report.sh", "scripts/bench_gate/main.blood"]
verify: ["python3 scripts/judge.py verify-freeze", "python3 scripts/judge.py run --all --strict"]
---

# 29 -- Полный паритет `emacs/test/` (6 914 ERT), PGO/LTO и адаптеры macOS/Windows

## Outcome

Довести весь замороженный корпус `emacs/test/` (6 914 ERT) до полного паритета, выполнить финальную PGO/LTO оптимизацию и реализовать тонкие платформенные адаптеры macOS и Windows на целевых таргетах Blood.

> **Rolling Wave Frame:** 100% surface & exit gate are frozen in `scripts/judge.py`; detailed sub-task slicing is finalized on live judge output at WAVE-EXIT TUI (25).

## Subtasks

### 29.1 Полный корпус `emacs/test/` (6 914 ERT), PGO/LTO и адаптеры macOS/Windows

- **Bad path -- any failing ERT test in `emacs/test/`, PGO regression `>= 1,0x`, or broken cross-OS path handling.** Given full 6 914 ERT run and cross-platform checks, when any test fails or perf regresses, then task 29 stays open until fixed in Blood core; invariant: zero weakened or deleted oracle tests. `[FR-12, NFR-01, NFR-06]`
- **Happy path -- full 6 914 ERT green, PGO/LTO faster than C Emacs, macOS/Windows adapters verified.** Given full corpus run and `bench_gate`, when executed sequentially, then 100% pass and all metrics `< 1,0x` with `RSS <= C`; invariant: reproducible offline build. `[FR-12, NFR-03, NFR-08]`

## Exit gate G29

Весь корпус `emacs/test/` (6 914 ERT) PASS; PGO/LTO `bench_gate < 1,0x`, `RSS <= C`; macOS/Windows адаптеры проверены; `todo.py validate` = 0.

## Verification evidence

pending

---
id: "30"
title: "WAVE-EXIT UI Checkpoint & Final Cutover: итоговая приёмка карточки, откат, выпуск"
priority: P2
status: pending
depends_on: ["G29"]
gate_out: G30
tz: ["FR-01", "FR-02", "FR-03", "FR-04", "FR-05", "FR-06", "FR-07", "FR-08", "FR-09", "FR-10", "FR-11", "FR-12", "NFR-01", "NFR-02", "NFR-03", "NFR-04", "NFR-05", "NFR-06", "NFR-07", "NFR-08", "NFR-09", "NFR-10"]
scenarios: ["scenarios/30-wave-exit-ui-final-cutover.feature"]
contracts: ["docs/contracts/acceptance.md", "docs/contracts/gui-platforms.md", "docs/contracts/oracle.md", "docs/contracts/perf.md"]
files: ["README.md", "TODO.md", "card.json"]
verify: ["python3 scripts/judge.py verify-freeze", "python3 scripts/judge.py run --all --strict", "python3 /home/veschin/.gemini/config/skills/rdd/scripts/todo.py --root . audit-links"]
---

# 30 -- WAVE-EXIT UI Checkpoint & Final Cutover: итоговая приёмка карточки, откат, выпуск

## Outcome

Итоговый аудит всей карточки `card.json`, закрытие Волны 3 (`UI Checkpoint`), проверка процедуры отката на эталонный GNU Emacs 32.0.50, публикация финальных машинных цифр в `README.md` и передача релиза на приёмку владельцу.

> **Rolling Wave Frame:** 100% surface & exit gate are frozen in `scripts/judge.py`; detailed sub-task slicing is finalized on live judge output at WAVE-EXIT TUI (25).

## Subtasks

### 30.1 Финальный аудит карточки, проверка отката и выпуск

- **Bad path -- any discrepancy against `card.**json`, failed rollback test, or `todo.py selfcheck` failure blocks cutover. Given final release audit on `main`, when any item disagrees with `card.json` or rollback fails, then cutover is blocked and a P0 fix task opens; invariant: zero unverified release claims and reversible cutover. `[NFR-04, NFR-07, NFR-10]`
- **Happy path -- all 30 tasks green, rollback verified, and `todo.**py selfcheck` exits 0. Given full audit across Core + TUI + UI + rollback drill, when G30 closes, then release artifacts and acceptance sheet are delivered to owner; invariant: 100% verified GNU Emacs 32.0.50 replacement. `[NFR-01, NFR-07, NFR-10]`

## Exit gate G30

Все 30 задач закрыты; `Core` + `TUI` + `UI` Checkpoint 100%; проверен откат; `todo.py validate`, `todo.py audit-links` и `todo.py selfcheck` = 0; push `origin/main` и приёмка владельцем.

## Verification evidence

pending

---
id: "27"
title: "Расширения ядра: `comp.c` (нативная компиляция) + `treesit.c` + `--daemon`/`emacsclient`/`lib-src`"
priority: P2
status: pending
depends_on: ["G25"]
gate_out: G27
tz: ["FR-05", "FR-07", "FR-10", "FR-12", "NFR-01", "NFR-03", "NFR-04", "NFR-10"]
scenarios: ["scenarios/27-ui-native-comp-treesit-daemon.feature"]
contracts: ["docs/contracts/elisp-compiler.md", "docs/contracts/perf.md"]
files: ["core/host_libs.blood", "core/compiler_native/comp.blood", "core/libs/treesit.blood", "cli/daemon.blood", "cli/emacsclient.blood"]
verify: ["python3 scripts/judge.py verify-freeze", "python3 scripts/judge.py run --task 27 --strict"]
---

# 27 -- Расширения ядра: `comp.c` (нативная компиляция) + `treesit.c` + `--daemon`/`emacsclient`/`lib-src`

## Outcome

Реализовать настоящие расширения ядра: нативную компиляцию Elisp (`comp.c` + `native-compile-async` с реальной кодогенерацией), инкрементальный `treesit.c`, фоновый демон (`--daemon`), клиент `emacsclient` и нужные утилиты `lib-src` с прохождением эталонных `comp-tests.el`, `treesit-tests.el` и серверных тестов.

> **Rolling Wave Frame:** 100% surface & exit gate are frozen in `scripts/judge.py`; detailed sub-task slicing is finalized on live judge output at WAVE-EXIT TUI (25).

## Subtasks

### 27.1 Нативная компиляция (`comp.c`), `treesit.c` и `--daemon`/`emacsclient`

- **Bad path -- invalid grammar ABI, stale daemon socket, broken native-comp form, or fake no-op `comp` stub.** Given malformed inputs or stale socket files, when `treesit`, `comp`, or `emacsclient` runs, then exact errors fire and stale sockets recover safely without crashing the daemon; invariant: real native codegen and real tree-sitter incremental parsing, zero stubs. `[FR-07, FR-10, FR-12, NFR-04]`
- **Happy path -- `comp-tests.**el`, `treesit-tests.el`, and `--daemon`/`emacsclient` suites pass under perf budget. Given unmodified oracle suites and multi-client `emacsclient -e`, when executed on `bloodmacs`, then all pass with `0 unexpected` and native code runs `< 1,0x` vs GNU Emacs `comp`; invariant: all primitives live in `Vm`. `[FR-07, FR-10, FR-12, NFR-03]`

## Exit gate G27

`emacs/test/src/comp-tests.el`, `treesit-tests.el` и `server`/`emacsclient` тесты PASS; реальная нативная кодогенерация и `--daemon` проверены; `bench_gate <= 0,80x`; `todo.py validate` = 0.


**Машинный манифест задачи (`scripts/defun_diff.py --task 27 --strict`):**
- C-файлы (4): `comp.c, dbusbind.c, sound.c, treesit.c`
- Тесты `emacs/test/src/` (2): `comp-tests.el, treesit-tests.el`

## Verification evidence

pending

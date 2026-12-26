---
id: "24"
title: "Экосистема пакетов и внутренний гейт Doom `-nw`: `startup`, `package`, `use-package`, `straight`, `doom`"
priority: P1
status: pending
depends_on: ["G23"]
gate_out: G24
tz: ["FR-08", "FR-09", "NFR-01", "NFR-03", "NFR-06", "NFR-10"]
scenarios: ["scenarios/24-tui-packages-and-doom-gate.feature"]
contracts: ["docs/contracts/package-doom.md", "docs/contracts/perf.md"]
files: ["core/host.blood", "core/host_os.blood", "core/host_ui.blood", "cli/main.blood"]
verify: ["python3 scripts/judge.py verify-freeze", "python3 scripts/judge.py run --wave tui --strict"]
---

# 24 -- Экосистема пакетов и внутренний гейт Doom `-nw`: `startup`, `package`, `use-package`, `straight`, `doom`

## Outcome

Доказать работу реальной экосистемы без единой правки пакетов: штатные `startup.el`, `package.el`, `use-package.el`, `loaddefs-gen.el` и реальный `straight.el` проходят тесты оракула, а реальный немодифицированный Doom Emacs (`/home/veschin/.config/emacs`, read-only) проходит `EMACS=./artifacts/tools/bloodmacs bin/doom sync`, `bin/doom doctor` и интерактивный `bloodmacs -nw` быстрее GNU Emacs 32.0.50 (внутренний гейт, НЕ упоминается в `README.md`).

> **Rolling Wave Frame:** 100% surface & exit gate are frozen in `scripts/judge.py`; detailed sub-task slicing is finalized on live judge output at WAVE-EXIT Core (20).

## Subtasks

### 24.1 Штатные `startup.el`, `package.el`, `use-package.el`, `straight.el` без правок

- **Bad path -- broken package archive, missing autoload, or cycle in `load-path`.** Given negative cases in `emacs/test/lisp/emacs-lisp/package-tests.el` and `use-package-tests.el`, when executed on `bloodmacs`, then exact Emacs errors fire and partial installs roll back cleanly; invariant: zero `compat/` clones of package managers. `[FR-08, NFR-02, NFR-04]`
- **Happy path -- real package managers pass unmodified.** Given `package-tests.el`, `use-package-tests.el`, `loaddefs-gen` and real `straight.el` bootstrap, when executed on `bloodmacs`, then all pass with `0 unexpected`; invariant: 100% unmodified upstream Elisp. `[FR-08, NFR-01]`

### 24.2 Внутренний гейт немодифицированного Doom Emacs (read-only)

- **Bad path -- any modification to `/home/veschin/.**config/emacs` or `/home/veschin/.config/doom`, or fake Doom wrapper. Given real unmodified Doom checkout, when tested with isolated temp `DOOMDIR` and read-only real `DOOMDIR`, then any missing primitive is fixed strictly in Blood C-core (`core/`) and never by patching Doom or writing shims; invariant: zero edits to Doom and zero Doom mentions in public `README.md`. `[FR-09, NFR-02, NFR-10]`
- **Happy path -- real `bin/doom sync`, `bin/doom doctor`, and interactive `-nw` pass faster than C Emacs.** Given `EMACS=./artifacts/tools/bloodmacs`, when subprocess end-to-end `bench_gate` compares `bloodmacs` vs `artifacts/oracle/install/bin/emacs` on identical Doom commands, then all exit 0 and `bloodmacs < 1,0x` in latency and `<= C` RSS; invariant: honest apples-to-apples subprocess proof. `[FR-09, NFR-03]`

## Exit gate G24

`package-tests.el`, `use-package-tests.el`, `startup.el` и реальный `straight.el` PASS; `EMACS=./artifacts/tools/bloodmacs bin/doom sync/doctor` и PTY Doom `-nw` PASS с честным subprocess `bench_gate < 1,0x`; `README.md` НЕ содержит упоминаний Doom; `todo.py validate` = 0.

## Verification evidence

pending

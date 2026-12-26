---
id: "19"
title: "Верификация чистого Elisp: `emacs/test/lisp/emacs-lisp/*-tests.el` (1 161 ERT без правок)"
priority: P0
status: pending
depends_on: ["G18"]
gate_out: G19
tz: ["FR-01", "FR-02", "FR-11", "NFR-01", "NFR-03", "NFR-06", "NFR-10"]
scenarios: ["scenarios/19-core-pure-elisp-corpus.feature"]
contracts: ["docs/contracts/elisp-runtime.md", "docs/contracts/oracle.md", "docs/contracts/perf.md"]
files: ["core/host.blood", "core/runtime/eval.blood", "core/runtime/subr_fns.blood", "compiler/frontend.blood", "compiler/codegen.blood"]
verify: ["python3 scripts/judge.py verify-freeze", "python3 scripts/judge.py run --wave core --strict"]
---

# 19 -- Верификация чистого Elisp: `emacs/test/lisp/emacs-lisp/*-tests.el` (1 161 ERT без правок)

## Outcome

Доказать на деле ревизию `FR-11`: неизменённые стандартные библиотеки `emacs/lisp/emacs-lisp/` (`cl-lib`, `seq`, `pcase`, `gv`, `eieio`, `nadvice`, `rx`, `bytecomp`, `macroexp`, `ert`) проходят реальный корпус `emacs/test/lisp/emacs-lisp/*-tests.el` (1 161 ERT) из коробки без `compat/` и без переписывания `.el` на Blood.

## Subtasks

### 19.1 Прогон неизменённого корпуса `emacs/test/lisp/emacs-lisp/*-tests.el`

- **Bad path -- any failure fixed only in C-core/VM, never by cloning `.**el`. Given a failing test in `cl-lib`/`seq`/`pcase`/`eieio`/`nadvice`/`rx`/`bytecomp`, when diagnosed, then only the missing/divergent C-primitive or bytecode op is fixed in Blood; invariant: zero files added to clone `emacs/lisp/`. `[FR-11, NFR-02]`
- **Happy path -- unmodified pure-Elisp corpus passes on live `bloodmacs`.** Given `emacs/test/lisp/emacs-lisp/*-tests.el`, when executed via `./artifacts/tools/bloodmacs -Q --batch`, then all non-GUI Core Elisp suites pass with `0 unexpected`; invariant: 1:1 behavior against GNU Emacs 32.0.50. `[FR-11, NFR-01, NFR-06]`

## Exit gate G19

Корпус `emacs/test/lisp/emacs-lisp/*-tests.el` (`cl-lib`, `seq`, `pcase`, `gv`, `eieio`, `nadvice`, `rx`, `bytecomp`, `macroexp`) проходит `0 unexpected` на неизменённом `emacs/lisp/`; `bench_gate <= 0,80x`; `todo.py validate` = 0.

## Verification evidence

pending

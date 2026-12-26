---
id: "14"
title: "Core Runtime & Data 100%: `eval`, `data`, `fns`, `lread`, `print`, `bignum`, `bytecode`"
priority: P0
status: pending
depends_on: ["G13"]
gate_out: G14
tz: ["FR-01", "FR-02", "NFR-01", "NFR-03", "NFR-05", "NFR-06", "NFR-10"]
scenarios: ["scenarios/14-core-runtime-data-parity.feature"]
contracts: ["docs/contracts/elisp-runtime.md", "docs/contracts/elisp-compiler.md", "docs/contracts/perf.md"]
files: ["core/runtime/eval.blood", "core/runtime/subr_data.blood", "core/runtime/subr_fns.blood", "core/runtime/subr_arith.blood", "core/runtime/subr_seq.blood", "core/runtime/reader.blood", "core/runtime/printer.blood", "core/runtime/gc.blood", "core/runtime/bytecode.blood"]
verify: ["python3 scripts/judge.py verify-freeze", "python3 scripts/judge.py run --task 14 --strict"]
---

# 14 -- Core Runtime & Data 100%: `eval`, `data`, `fns`, `lread`, `print`, `bignum`, `bytecode`

## Outcome

Довести до 100% прохождения эталонные тесты ядра вычислений и типов данных в `emacs/test/src/`: `alloc`, `bignum`, `bytecode`, `character`, `chartab`, `data`, `eval`, `floatfns`, `fns`, `lread`, `print` (в живом `./artifacts/tools/bloodmacs -Q --batch`, `0 unexpected`) при соблюдении `bench_gate <= 0,80x`.

## Subtasks

### 14.1 Типы, таблицы, чтение и печать (`data`, `fns`, `lread`, `print`, `bignum`)

- **Bad path -- cyclic lists, wrong-type-argument, overflow, and invalid read syntax.** Given hostile inputs in `data-tests.el`, `fns-tests.el`, `lread-tests.el`, `print-tests.el`, when `bloodmacs -Q --batch` executes them, then exact Emacs error symbols and `circular-list` / `invalid-read-syntax` signals are raised without hang or panic; invariant: 1:1 error symbols and zero GC corruption. `[FR-01, NFR-01, NFR-05]`
- **Happy path -- 100% ERT pass on runtime data/read/print suites.** Given unmodified `emacs/test/src/{alloc,bignum,character,chartab,data,floatfns,fns,lread,print}-tests.el`, when executed via `./artifacts/tools/bloodmacs -Q --batch`, then all non-skipped tests pass with `0 unexpected`; invariant: measured by `./scripts/parity_report.sh`. `[FR-01, NFR-06]`

### 14.2 Вычислитель, замыкания и байткод (`eval`, `bytecode`)

- **Bad path -- non-local exits, deep recursion, invalid bytecode/closures.** Given unwind-protect/condition-case/catch-throw/depth-limit tests in `eval-tests.el` and `bytecode-tests.el`, when executed on `bloodmacs`, then specpdl/handler stacks unwind cleanly with 0 leaks; invariant: shared `HandlerStack` and `specpdl` stay balanced on every non-local exit. `[FR-01, FR-02, NFR-05]`
- **Happy path -- 100% ERT pass on `eval-tests.**el` and `bytecode-tests.el` under perf budget. Given unmodified oracle suites and `bench_gate`, when executed sequentially, then `0 unexpected` and `bench_gate <= 0,80x` vs GNU Emacs 32.0.50; invariant: zero regressions on `loadup.el`. `[FR-01, FR-02, NFR-03]`

## Exit gate G14

Все 11 файлов `emacs/test/src/{alloc,bignum,bytecode,character,chartab,data,eval,floatfns,fns,lread,print}-tests.el` проходят `0 unexpected` в `./scripts/parity_report.sh`; `bench_gate <= 0,80x`; `todo.py validate` = 0.


**Машинный манифест задачи (`scripts/defun_diff.py --task 14 --strict`):**
- C-файлы (12): `alloc.c, bytecode.c, character.c, chartab.c, data.c, doc.c, eval.c, floatfns.c, fns.c, lread.c, print.c, profiler.c`
- Тесты `emacs/test/src/` (11): `alloc-tests.el, character-tests.el, chartab-tests.el, data-tests.el, doc-tests.el, eval-tests.el, floatfns-tests.el, fns-tests.el, lread-tests.el, print-tests.el, profiler-tests.el`

## Verification evidence

pending

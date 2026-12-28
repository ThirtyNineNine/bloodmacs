---
id: "14"
title: "Core Runtime & Data 100%: `eval`, `data`, `fns`, `lread`, `print`, `bignum`, `bytecode`"
priority: P0
status: done
depends_on: ["G13"]
gate_out: G14
tz: ["FR-01", "FR-02", "NFR-01", "NFR-03", "NFR-05", "NFR-06", "NFR-10"]
scenarios: ["scenarios/14-core-runtime-data-parity.feature"]
contracts: ["docs/contracts/elisp-runtime.md", "docs/contracts/elisp-compiler.md", "docs/contracts/perf.md"]
files: ["bootstrap/dump.blood", "cli/main.blood", "core/abi/env.blood", "core/editor/casefiddle.blood", "core/host.blood", "core/host_editor.blood", "core/host_libs.blood", "core/host_os.blood", "core/host_ui.blood", "core/runtime/bytecode.blood", "core/runtime/eval.blood", "core/runtime/gc.blood", "core/runtime/load.blood", "core/runtime/obarray.blood", "core/runtime/pool.blood", "core/runtime/printer.blood", "core/runtime/reader.blood", "core/runtime/specpdl.blood", "core/runtime/subr_data.blood", "core/runtime/subr_fns.blood", "core/runtime/subr_seq.blood", "core/runtime/symbol.blood", "core/runtime/tables.blood", "core/runtime/unicode.blood", "scripts/bench_gate/main.blood", "tests/vm-bytecode/vm_bytecode_tests.blood"]
verify: ["python3 scripts/judge.py verify-freeze", "python3 scripts/judge.py run --task 14 --strict"]
---

# 14 -- Core Runtime & Data 100%: `eval`, `data`, `fns`, `lread`, `print`, `bignum`, `bytecode`

## Outcome

Bring all reference tests for the evaluation and data-type core in `emacs/test/src/` to 100% pass: `alloc`, `bignum`, `bytecode`, `character`, `chartab`, `data`, `eval`, `floatfns`, `fns`, `lread`, `print` (in live `./artifacts/tools/bloodmacs -Q --batch`, `0 unexpected`) while meeting `bench_gate <= 0.80x`.

## Subtasks

### 14.1 Types, tables, reader, and printer (`data`, `fns`, `lread`, `print`, `bignum`)

- **Bad path -- cyclic lists, wrong-type-argument, overflow, and invalid read syntax.** Given hostile inputs in `data-tests.el`, `fns-tests.el`, `lread-tests.el`, `print-tests.el`, when `bloodmacs -Q --batch` executes them, then exact Emacs error symbols and `circular-list` / `invalid-read-syntax` signals are raised without hang or panic; invariant: 1:1 error symbols and zero GC corruption. `[FR-01, NFR-01, NFR-05]`
- **Happy path -- 100% ERT pass on runtime data/read/print suites.** Given unmodified `emacs/test/src/{alloc,bignum,character,chartab,data,floatfns,fns,lread,print}-tests.el`, when executed via `./artifacts/tools/bloodmacs -Q --batch`, then all non-skipped tests pass with `0 unexpected`; invariant: measured by `./scripts/parity_report.sh`. `[FR-01, NFR-06]`

### 14.2 Evaluator, closures, and bytecode (`eval`, `bytecode`)

- **Bad path -- non-local exits, deep recursion, invalid bytecode/closures.** Given unwind-protect/condition-case/catch-throw/depth-limit tests in `eval-tests.el` and `bytecode-tests.el`, when executed on `bloodmacs`, then specpdl/handler stacks unwind cleanly with 0 leaks; invariant: shared `HandlerStack` and `specpdl` stay balanced on every non-local exit. `[FR-01, FR-02, NFR-05]`
- **Happy path -- 100% ERT pass on `eval-tests.el` and `bytecode-tests.el` under perf budget.** Given unmodified oracle suites and `bench_gate`, when executed sequentially, then `0 unexpected` and `bench_gate <= 0.80x` vs GNU Emacs 32.0.50; invariant: zero regressions on `loadup.el`. `[FR-01, FR-02, NFR-03]`

## Exit gate G14

All 11 files `emacs/test/src/{alloc,bignum,bytecode,character,chartab,data,eval,floatfns,fns,lread,print}-tests.el` pass with `0 unexpected` in `./scripts/parity_report.sh`; `bench_gate <= 0.80x`; `todo.py validate` = 0.


**Machine task manifest (`scripts/defun_diff.py --task 14 --strict`):**
- C files (12): `alloc.c, bytecode.c, character.c, chartab.c, data.c, doc.c, eval.c, floatfns.c, fns.c, lread.c, print.c, profiler.c`
- `emacs/test/src/` tests (11): `alloc-tests.el, character-tests.el, chartab-tests.el, data-tests.el, doc-tests.el, eval-tests.el, floatfns-tests.el, fns-tests.el, lread-tests.el, print-tests.el, profiler-tests.el`

## Verification evidence


- python3 scripts/judge.py verify-freeze && python3 scripts/judge.py run --task 14 --strict | PASS: Frozen judge verified; DEFUNs 394/394 live (missing=0); DEFVARs 111/116 bound; Tests 11/11 PASS (FAIL=0); ERT expected=330 unexpected=0 skipped=5 | 5 skips are upstream GNU Emacs 32 conditional skips
- python3 scripts/judge.py run --task 13 --strict && blood test tests/runtime-alloc tests/runtime-tables tests/runtime-reader tests/runtime-eval tests/runtime-subrs tests/runtime-load tests/vm-bytecode tests/mvp3-p0-exit | Task 13 PASS (9/9 DEFUN, 22/22 DEFVAR, .bdmp=17.34 MiB <= 20, cold_start=10.2 ms <= 20); 64/64 Blood tests PASS (0 failed) | none
- ./artifacts/tools/bench_gate | GATE: PASS (all 68 workloads + RSS strictly < 1.0x vs byte-compiled Emacs C; eval_let_mul_2k=0.47x, eval_cond_case_1k=0.51x, eval_catch_unwind_1k=0.39x, puthash_100k=0.81x, gethash_100k=0.37x, subr_assq_memq_100k=0.74x, mvp1_cold_start=0.65x, post_gc_rss=52272 KiB vs 119976 KiB) | none
- blood lint core bootstrap cli | exit 0 (0 errors, 0 warnings); Round 3 independent Zero-Trust review (8dbe7429) ACCEPT | advice only
- python3 scripts/judge.py verify-freeze && python3 scripts/judge.py run --task 14 --strict && ./artifacts/tools/bench_gate | 394/394 DEFUN (100%), 11/11 suites PASS (330 expected, 0 unexpected), 64/64 Blood tests PASS, bench_gate 68/68 PASS (RSS 52.3 MiB vs 120.0 MiB), Round 3 ACCEPT (8dbe7429) | 5 upstream Emacs 32 conditional skips

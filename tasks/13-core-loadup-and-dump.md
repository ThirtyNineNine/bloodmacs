---
id: "13"
title: "PoC-конвейер Core: `loadup.el` 108/108 и компактный `.bdmp` (<= 20 МБ, <= 20 мс)"
priority: P0
status: done
depends_on: ["G12"]
gate_out: G13
tz: ["FR-01", "FR-07", "FR-11", "NFR-01", "NFR-02", "NFR-03", "NFR-05", "NFR-10"]
scenarios: ["scenarios/13-core-loadup-and-dump.feature"]
contracts: ["docs/contracts/elisp-runtime.md", "docs/contracts/oracle.md", "docs/contracts/perf.md"]
files: ["bootstrap/dump.blood", "cli/main.blood", "core/host.blood", "core/host_editor.blood", "core/host_libs.blood", "core/host_os.blood", "core/host_ui.blood", "core/runtime/eval.blood", "core/runtime/gc.blood", "core/runtime/reader.blood", "core/runtime/subr_arith.blood", "core/runtime/subr_seq.blood", "core/runtime/tables.blood", "tests/mvp3-p0-exit/bootstrap_dump_tests.blood"]
verify: ["python3 scripts/judge.py verify-freeze", "python3 scripts/judge.py run --task 13 --strict"]
---

# 13 -- PoC-конвейер Core: `loadup.el` 108/108 и компактный `.bdmp` (<= 20 МБ, <= 20 мс)

## Outcome

Реализовать и закрепить воспроизводимый PoC-конвейер подключения C-примитивов к VM (`emacs/src/*.c -> core/ -> ./artifacts/tools/bloodmacs`): штатный `emacs/lisp/loadup.el` загружает все 108 из 108 файлов без ошибок, дамп `artifacts/tools/bloodmacs.bdmp` сжат до <= 20 МБ, а холодный старт `./artifacts/tools/bloodmacs -Q --batch --eval '(princ 1)'` укладывается в <= 20 мс.

## Subtasks

### 13.1 Закрыть оставшиеся 5 файлов `loadup.el`

- **Bad path -- missing C-primitive `charset-after` or `line-spacing` during `loadup.**el`. Given unmodified `emacs/lisp/loadup.el`, when `./artifacts/tools/bloodmacs --dump-out` runs, then any missing primitive or error in `electric`/`paren`/`eldoc`/`tooltip`/`characters`/`cus-start` fails the dump with non-zero exit; invariant: zero `compat/` shims and zero skipped `loadup.el` forms. `[FR-07, FR-11, NFR-02]`
- **Happy path -- all 108/108 `loadup.**el` files load and dump cleanly. Given live C-primitives in `core/`, when `loadup.el` executes end-to-end, then 108/108 files load with 0 errors and all dumped features are live on reload; invariant: unmodified `emacs/lisp/loadup.el` runs verbatim. `[FR-07, FR-11, NFR-01]`

### 13.2 Компакция слотов `.bdmp` и быстрый холодный старт

- **Bad path -- uncompacted or corrupt `.**bdmp` rejected on startup. Given a truncated/corrupt `.bdmp` or dead CharTable/Cons slots (> 20 MiB), when `bloodmacs` loads the dump, then integrity validation fails cleanly without UB or crash; invariant: exact GC slab invariants hold before and after dump/reload. `[FR-07, NFR-05]`
- **Happy path -- compact verified `.**bdmp` under budget. Given compacted live slabs written by `bootstrap/dump.blood`, when `bloodmacs -Q --batch` cold-starts from `bloodmacs.bdmp`, then dump size <= 20 MiB and median cold start <= 20 ms (`< 1,0x` vs GNU Emacs 32.0.50); invariant: zero memory safety errors and full feature parity. `[FR-07, NFR-03, NFR-10]`

## Exit gate G13

`./artifacts/tools/bloodmacs --dump-out artifacts/tools/bloodmacs.bdmp` загружает 108/108 `emacs/lisp/loadup.el` (0 ошибок); `bloodmacs.bdmp <= 20 MiB`; холодный старт `<= 20 ms`; `blood lint` = 0; `todo.py validate` = 0; 2 различных чистых прохода + 6-пунктовое ревью.


**Машинный манифест задачи (`scripts/defun_diff.py --task 13 --strict`):**
- C-файлы (2): `emacs.c, pdumper.c`
- Тесты `emacs/test/src/` (1): `emacs-tests.el`

## Verification evidence


- python3 scripts/judge.py verify-freeze && python3 scripts/judge.py run --task 13 --strict && blood test tests/mvp3-p0-exit | 9/9 DEFUN, 22/22 DEFVAR, loadup.el 108/108 (115 features), .bdmp=16.5 MiB (<=20), cold_start=14ms (<=20), 55/55 core Blood tests PASS, lint=0, Round 2 81d7bd4b ACCEPT | emacs-tests.el 7 skipped on non-SECCOMP host

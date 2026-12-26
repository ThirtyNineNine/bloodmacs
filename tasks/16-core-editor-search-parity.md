---
id: "16"
title: "Core Editor & Search 100%: `buffer`, `editfns`, `marker`, `intervals`, `undo`, `search`, `regex`, `syntax`"
priority: P0
status: pending
depends_on: ["G15"]
gate_out: G16
tz: ["FR-03", "FR-04", "NFR-01", "NFR-03", "NFR-05", "NFR-06", "NFR-10"]
scenarios: ["scenarios/16-core-editor-search-parity.feature"]
contracts: ["docs/contracts/text-buffer.md", "docs/contracts/perf.md"]
files: ["core/host_editor.blood", "core/editor/buffer.blood", "core/editor/marker.blood", "core/editor/intervals.blood", "core/editor/overlay.blood", "core/editor/undo.blood", "core/editor/search.blood", "core/editor/regex.blood", "core/editor/syntax.blood", "core/editor/casefiddle.blood"]
verify: ["python3 scripts/judge.py verify-freeze", "python3 scripts/judge.py run --task 16 --strict"]
---

# 16 -- Core Editor & Search 100%: `buffer`, `editfns`, `marker`, `intervals`, `undo`, `search`, `regex`, `syntax`

## Outcome

Довести до 100% прохождения все эталонные тесты буферного и поискового ядра в `emacs/test/src/`: `buffer`, `casefiddle`, `editfns`, `marker`, `regex-emacs`, `search`, `syntax`, `textprop`, `undo` (`0 unexpected`) с полным рутингом маркеров/свойств/оверлеев в GC.

## Subtasks

### 16.1 Буферы, правка, маркеры, свойства текста, оверлеи и undo

- **Bad path -- read-only buffer, out-of-range point/narrowing, dead buffer markers, multibyte raw bytes.** Given boundary cases in `buffer-tests.el`, `editfns-tests.el`, `marker-tests.el`, `textprop-tests.el`, `undo-tests.el`, when executed on `bloodmacs`, then exact `buffer-read-only`/`args-out-of-range` errors fire and raw Emacs bytes are preserved without U+FFFD loss; invariant: gap-buffer, markers, intervals, and undo log remain consistent across narrowing and GC. `[FR-03, NFR-05]`
- **Happy path -- 100% ERT pass on buffer/editfns/marker/textprop/undo suites.** Given unmodified oracle suites, when run via `./artifacts/tools/bloodmacs -Q --batch`, then all 5 suites pass with `0 unexpected`; invariant: verified via `./scripts/parity_report.sh`. `[FR-03, NFR-01, NFR-06]`

### 16.2 Поиск, регулярные выражения, синтаксис и регистр

- **Bad path -- invalid regexp, catastrophic backtracking limits, malformed syntax descriptors.** Given edge cases in `search-tests.el`, `regex-emacs-tests.el`, `syntax-tests.el`, `casefiddle-tests.el`, when executed on `bloodmacs`, then `invalid-regexp` and syntax bounds are enforced cleanly with exact match-data restoration; invariant: `match-data` and syntax-ppss cache never corrupt across edits. `[FR-04, NFR-01]`
- **Happy path -- 100% ERT pass on search/regex/syntax/casefiddle suites under perf budget.** Given unmodified oracle suites and `bench_gate`, when executed sequentially, then all 4 suites pass with `0 unexpected` and `bench_gate <= 0,80x`; invariant: all subrs live in `core/host_editor.blood`. `[FR-04, NFR-03, NFR-10]`

## Exit gate G16

Все 9 файлов `emacs/test/src/{buffer,casefiddle,editfns,marker,regex-emacs,search,syntax,textprop,undo}-tests.el` проходят `0 unexpected`; `bench_gate <= 0,80x`; `todo.py validate` = 0.


**Машинный манифест задачи (`scripts/defun_diff.py --task 16 --strict`):**
- C-файлы (12): `buffer.c, casefiddle.c, casetab.c, category.c, composite.c, editfns.c, insdel.c, marker.c, search.c, syntax.c, textprop.c, undo.c`
- Тесты `emacs/test/src/` (9): `buffer-tests.el, casefiddle-tests.el, editfns-tests.el, marker-tests.el, regex-emacs-tests.el, search-tests.el, syntax-tests.el, textprop-tests.el, undo-tests.el`

## Verification evidence

pending

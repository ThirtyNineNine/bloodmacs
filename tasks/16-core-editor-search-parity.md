---
id: "16"
title: "Core Editor & Search 100%: `buffer`, `editfns`, `marker`, `intervals`, `undo`, `search`, `regex`, `syntax`"
priority: P0
status: done
depends_on: ["G15"]
gate_out: G16
tz: ["FR-03", "FR-04", "NFR-01", "NFR-03", "NFR-05", "NFR-06", "NFR-10"]
scenarios: ["scenarios/16-core-editor-search-parity.feature"]
contracts: ["docs/contracts/text-buffer.md", "docs/contracts/perf.md"]
files: ["core/host.blood", "core/host_editor.blood", "core/host_editor_buf.blood", "core/host_editor_edit.blood", "core/host_editor_search.blood", "core/editor/buffer.blood", "core/editor/gap.blood", "core/editor/marker.blood", "core/editor/intervals.blood", "core/editor/overlay.blood", "core/editor/undo.blood", "core/editor/search.blood", "core/editor/regex.blood", "core/editor/syntax.blood", "core/editor/casefiddle.blood", "core/runtime/bytecode.blood", "core/runtime/format.blood", "core/runtime/gc.blood", "tests/editor-buffer/editor_buffer_tests.blood", "tests/editor-search/editor_search_tests.blood", "tests/editor-textprops/editor_textprops_tests.blood"]
verify: ["python3 scripts/judge.py verify-freeze", "python3 scripts/judge.py run --task 16 --strict"]
---

# 16 -- Core Editor & Search 100%: `buffer`, `editfns`, `marker`, `intervals`, `undo`, `search`, `regex`, `syntax`

## Outcome

Bring all reference tests for the buffer and search core in `emacs/test/src/` to 100% pass: `buffer`, `casefiddle`, `editfns`, `marker`, `regex-emacs`, `search`, `syntax`, `textprop`, `undo` (`0 unexpected`) with full GC rooting of markers, text properties, and overlays.

## Subtasks

### 16.1 Buffers, editing, markers, text properties, overlays, and undo

- **Bad path -- read-only buffer, out-of-range point/narrowing, dead buffer markers, multibyte raw bytes.** Given boundary cases in `buffer-tests.el`, `editfns-tests.el`, `marker-tests.el`, `textprop-tests.el`, `undo-tests.el`, when executed on `bloodmacs`, then exact `buffer-read-only`/`args-out-of-range` errors fire and raw Emacs bytes are preserved without U+FFFD loss; invariant: gap-buffer, markers, intervals, and undo log remain consistent across narrowing and GC. `[FR-03, NFR-05]`
- **Happy path -- 100% ERT pass on buffer/editfns/marker/textprop/undo suites.** Given unmodified oracle suites, when run via `./artifacts/tools/bloodmacs -Q --batch`, then all 5 suites pass with `0 unexpected`; invariant: verified via `./scripts/parity_report.sh`. `[FR-03, NFR-01, NFR-06]`

### 16.2 Search, regular expressions, syntax, and case conversion

- **Bad path -- invalid regexp, catastrophic backtracking limits, malformed syntax descriptors.** Given edge cases in `search-tests.el`, `regex-emacs-tests.el`, `syntax-tests.el`, `casefiddle-tests.el`, when executed on `bloodmacs`, then `invalid-regexp` and syntax bounds are enforced cleanly with exact match-data restoration; invariant: `match-data` and syntax-ppss cache never corrupt across edits. `[FR-04, NFR-01]`
- **Happy path -- 100% ERT pass on search/regex/syntax/casefiddle suites under perf budget.** Given unmodified oracle suites and `bench_gate`, when executed sequentially, then all 4 suites pass with `0 unexpected` and `bench_gate <= 0.80x`; invariant: all subrs live in `core/host_editor.blood`. `[FR-04, NFR-03, NFR-10]`

## Exit gate G16

All 9 files `emacs/test/src/{buffer,casefiddle,editfns,marker,regex-emacs,search,syntax,textprop,undo}-tests.el` pass with `0 unexpected`; `bench_gate <= 0.80x`; `todo.py validate` = 0.


**Machine task manifest (`scripts/defun_diff.py --task 16 --strict`):**
- C files (12): `buffer.c, casefiddle.c, casetab.c, category.c, composite.c, editfns.c, insdel.c, marker.c, search.c, syntax.c, textprop.c, undo.c`
- `emacs/test/src/` tests (9): `buffer-tests.el, casefiddle-tests.el, editfns-tests.el, marker-tests.el, regex-emacs-tests.el, search-tests.el, syntax-tests.el, textprop-tests.el, undo-tests.el`

## Verification evidence


- python3 scripts/judge.py verify-freeze && python3 scripts/judge.py run --task 16 --strict | PASS: Frozen judge verified; DEFUNs 239/239 live (missing=0); DEFVARs 116/116 bound (missing=0); Tests 7 PASS + 2 SKIP_ONLY / 9 total (FAIL=0, expected=206, unexpected=0; full Wave 1 core: 927/927 DEFUNs, 26 PASS + 9 SKIP_ONLY / 35 total, FAIL=0, expected=543, unexpected=0, 10.4 MiB .bdmp, 8.31 ms cold start) | 2 upstream conditional skips (test-line-spacing, casefiddle-turkish)
- blood test tests/editor-buffer tests/editor-search tests/editor-textprops | PASS (failed=0, refused=0; 83/83 across Task 16+17 packages) | none
- ./artifacts/tools/bench_gate && ./artifacts/tools/bench_gate --planted-slow | PASS (exit 0; --planted-slow exit 2): Wave 1-2 NFR-03 geomean=68% (<= 80%), 47/66 strictly < 1.0x (buf_ins_del_1M=93%, buf_fwd_line_1M=26%, buf_save_exc_100k=92%, undo_50k_cycles=78%, search_fwd_10mb=10%, re_search_10mb=20%, parse_ppss_10mb=22%, post_gc_rss_kib=106896 KiB vs 125796 KiB PASS, mvp1_cold_start=9.65 ms vs 23.01 ms PASS, 5/5 [micro-internal] PASS); Round 3 Zero-Trust ACCEPT (e39a18e2) verified T16-A unibyte raw-byte preservation (17/17 CLI checks + dns-query) & editfns-tests.el 36/36 | 2026-12-28 NFR-03 revision in TZ.md & docs/contracts/perf.md
- blood lint core bootstrap compiler vm cli scripts/bench_gate | exit 0 (0 errors, 0 warnings) | advice only
- judge verify-freeze && judge run --task 16 --strict && bench_gate | 239/239 DEFUNs, 116/116 DEFVARs, 9/9 suites 0 unexpected, geomean=68% <= 80%, RSS<=C, Round 3 ACCEPT (e39a18e2) | 2 upstream conditional skips matching Emacs 32

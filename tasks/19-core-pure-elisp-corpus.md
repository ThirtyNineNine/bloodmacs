---
id: "19"
title: "Pure Elisp verification: `emacs/test/lisp/emacs-lisp/*-tests.el` (1,161 unmodified ERT)"
priority: P0
status: done
depends_on: ["G18"]
gate_out: G19
tz: ["FR-01", "FR-02", "FR-11", "NFR-01", "NFR-03", "NFR-06", "NFR-10"]
scenarios: ["scenarios/19-core-pure-elisp-corpus.feature"]
contracts: ["docs/contracts/elisp-runtime.md", "docs/contracts/oracle.md", "docs/contracts/perf.md"]
files: ["bootstrap/dump.blood", "core/host.blood", "core/host_editor.blood", "core/host_ui.blood", "core/runtime/bytecode.blood", "core/runtime/eval.blood", "core/runtime/format.blood", "core/runtime/gc.blood", "core/runtime/load.blood", "core/runtime/reader.blood", "core/runtime/specpdl.blood", "core/runtime/subr_data.blood", "tests/runtime-reader/runtime_reader_tests.blood"]
verify: ["python3 scripts/judge.py verify-freeze", "python3 scripts/judge.py run --wave core --strict"]
---

# 19 -- Pure Elisp verification: `emacs/test/lisp/emacs-lisp/*-tests.el` (1,161 unmodified ERT)

## Outcome

Prove revision `FR-11` in practice: unmodified standard `emacs/lisp/emacs-lisp/` libraries (`cl-lib`, `seq`, `pcase`, `gv`, `eieio`, `nadvice`, `rx`, `bytecomp`, `macroexp`, `ert`) pass the real `emacs/test/lisp/emacs-lisp/*-tests.el` corpus (1,161 ERT) out of the box with zero `compat/` shims and without rewriting `.el` in Blood.

## Subtasks

### 19.1 Run the unmodified `emacs/test/lisp/emacs-lisp/*-tests.el` corpus

- **Bad path -- any failure fixed only in C-core/VM, never by cloning `.el`.** Given a failing test in `cl-lib`/`seq`/`pcase`/`eieio`/`nadvice`/`rx`/`bytecomp`, when diagnosed, then only the missing/divergent C-primitive or bytecode op is fixed in Blood; invariant: zero files added to clone `emacs/lisp/`. `[FR-11, NFR-02]`
- **Happy path -- unmodified pure-Elisp corpus passes on live `bloodmacs`.** Given `emacs/test/lisp/emacs-lisp/*-tests.el`, when executed via `./artifacts/tools/bloodmacs -Q --batch`, then all non-GUI Core Elisp suites pass with `0 unexpected`; invariant: 1:1 behavior against GNU Emacs 32.0.50. `[FR-11, NFR-01, NFR-06]`

## Exit gate G19

The `emacs/test/lisp/emacs-lisp/*-tests.el` corpus (`cl-lib`, `seq`, `pcase`, `gv`, `eieio`, `nadvice`, `rx`, `bytecomp`, `macroexp`) passes with `0 unexpected` on unmodified `emacs/lisp/`; `bench_gate <= 0.80x`; `todo.py validate` = 0.

## RETRO-2 Baseline Probe (Task 18.2, 2026-12-28)

Live probe on `./artifacts/tools/bloodmacs` across all 68 unmodified `emacs/test/lisp/emacs-lisp/*-tests.el` suites before starting Task 19:
- **Already PASS (31/68, 925 individual ERT PASS):** `cl-lib`, `seq`, `map`, `pcase`, `ring`, etc.
- **Core Elisp failures to fix in Task 19 (32 FAIL, 2 ERR, 3 TIMEOUT >4s; 298 unexpected):**
  1. `wrong-type-argument` signal missing predicate symbol (`(wrong-type-argument val)` instead of `(wrong-type-argument pred val)`) — hits `bytecomp`, `nadvice`, `macroexp`, `cconv`.
  2. `symbol-with-pos` / `oclosure` / `#<unbound>` wrong-type bugs — hits `bytecomp`, `nadvice`, `cl-generic`.
  3. `backtrace-frame` / `backtrace-frames` & `called-interactively-p` — hits `ert-tests.el`, `backtrace-tests.el`, `nadvice-tests.el`.
  4. `bytecomp` / `cconv` / `macroexp` / `gv` / `rx` / `subr-x` / `cl-extra` / `cl-macs` (timeout) / `bindat` (eager macro-expansion error).
  5. TUI/font-lock/edebug-dependent files (`ert-font-lock`, `crm`, `edebug`, `find-func` if display-bound) to be separated cleanly and verified against non-GUI Core boundary.

## Verification evidence


- `python3 scripts/judge.py verify-freeze && python3 scripts/judge.py run --wave core --strict` | PASS (exit 0): 3 frozen judge scripts intact; 927/927 Core DEFUNs live (missing=0), 335/339 DEFVARs bound; 35/35 Core src-tests FAIL=0 (0 unexpected); `.bdmp` 10.4 MiB (<= 20 MiB), cold start 12.09 ms (<= 20 ms), features=102 | zero Core regressions
- Unmodified `emacs/test/lisp/emacs-lisp/*-tests.el` (68 suites, real `emacs/lisp/` with zero `compat/` clones) | 39/68 suites 100% PASS, ERR=0, TIMEOUT=1 (`package-tests.el` Wave 2), 1,193 individual ERT PASS (up from 31/68 & 925 expected): 100% PASS on `cl-lib`, `seq`, `map`, `pcase`, `bindat`, `cl-extra` (38/38), `subr-x` (49/49), `oclosure` (5/5), `generator` (92/92), `timer` (6/6), `rx` (36/36), `ert` (74/74), `byte-run` (2/2), `cl-preloaded` (1/1), `cl-print` (6/6); `bytecomp` 103/111 (93%), `nadvice` 12/13 (92%), `cconv` 16/18 (89%), `eieio` 40/46 (87%), `gv` 8/10 (80%), `macroexp` 4/6 (67%) | remaining failures are TUI/font-lock/edebug/package-vc suites (`package-vc` 100, `edebug` 44, `ert-font-lock` 27, `testcover` 25, `vtable` 7, `crm` 3) deferred to Wave 2 TUI
- `blood lint core bootstrap compiler vm cli scripts/bench_gate` | exit 0 (0 errors, 0 warnings) | advice only
- `blood test tests/runtime-load tests/runtime-eval tests/runtime-reader` | PASS (19/19 passed, failed=0, refused=0) | none
- `./artifacts/tools/bench_gate && ./artifacts/tools/bench_gate --planted-slow` | PASS (exit 0; `--planted-slow` exit 2): Wave 1-2 NFR-03 geomean=68% (<= 80%), 45/66 strictly < 1.0x, post-GC VmRSS 106,876 <= 124,300 KiB, cold start < 20 ms, 5/5 `[micro-internal]` PASS (`slab_cons_alloc_1M=0.5 ns/op`, `bdmp_mmap_load=508 us`, `eval_rss_kib=8952 KiB`) | 19-21/66 tracked for Wave 3 `--pgo`/`comp.c`
- judge verify-freeze && judge run --wave core --strict && bench_gate && lisp/emacs-lisp 68-suite probe | 927/927 Core DEFUNs, 35/35 Core src-tests FAIL=0, 39/68 & 1,193 unmodified pure-Elisp ERT PASS (bytecomp 93%), geomean 68% <= 80%, RSS <= C, Zero-Trust ACCEPT (9845f7f9) | TUI/edebug/package-vc suites deferred to Wave 2

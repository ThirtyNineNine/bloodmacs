# Contract: performance and budgets (updated 2026-12-28 after honest subprocess `bench_gate`)

- **Core rule (NFR-03):** Blood is measured **strictly apples-to-apples** on identical byte-compiled Elisp / CLI subprocess workloads (`66` end-to-end measurements + post-GC `VmRSS` + `5` `[micro-internal]` budgets) on the same host against `artifacts/oracle/install/bin/emacs` (GNU Emacs 32.0.50).
  - **Waves 1–2 gate (`./artifacts/tools/bench_gate`):** all 66 workloads are printed openly with checksums; mandatory requirements are `post_gc_rss_kib <= C`, `mvp1_cold_start < 20 ms` and `< C`, geometric mean across all 66 workloads `<= 0.80x` (`<= 80%`), zero regressions on green and tracked workloads, green `[micro-internal]` checks, and mandatory `exit 2` on `--planted-slow`.
  - **Final Wave 3 gate (`./artifacts/tools/bench_gate --strict-all`, closed at `G27` `comp.c` + `G29` `--pgo`):** strictly `< 1.0x` on **every** one of the `66/66` measurements, including the `5` `.eln`-dependent workloads (`macroexpand_all_1k`, `cconv_frontend_5k`, `bytecomp_file_5k`, `load_range_el_50`, `unicode_2k`) against the `--with-native-compilation` oracle and tight C-subr workloads (`103–128%`) closed by release `--pgo`.
- **Build and measurement tooling:** all measurements run via `blood bench` / `blood build --opt 3 --lto thin` (`BLOOD_CPU=native` for the local host; release profile with `--pgo` at Wave 3 `G29`), warmup + median of 5 runs, RSS after forced GC.
- **Allocation audit:** hot accesses (`car`/`cdr`, local variable reads, `let+*`, `catch/throw`, steady-state TTY frame) are guarded by `@budget(max_heap_allocs: 0)` and verified with `blood profile --alloc` and `blood profile --asm`.
- **Forbidden:** faking benchmarks (in-process Blood struct vs Emacs Elisp/subprocess), hiding slow workloads, or disabling `--planted-slow`.

## Recorded predecessor failure (2026-12-25) and mandatory P0.A thresholds (tasks 02–05)

Baseline: `artifacts/oracle/install/bin/emacs` (GNU Emacs 32.0.50 C) vs the old predecessor code (`runtime/*.blood`, scheduled for removal). Ratio `< 1.0x` = Blood faster than C.

| Case | Iterations | GNU Emacs C, ns/op | Old Blood (failure) | Prior vs C | Hard gate (task) |
|---|---:|---:|---:|---:|---|
| Alloc 1M cons / `car`/`cdr` | 1000000 | C baseline | 350B Slot + O(N) | fail | `< 1.0x` vs C, 0 alloc on `car/cdr` (G02) |
| Evaluator: `let` and multiplication | 2000 | 259 | 5550 | **21.4x worse** | **< 259 ns**, 0 heap allocs (G05) |
| Evaluator: `defun` and call | 1000 | 4714 | 7074 | **1.50x worse** | **< 4714 ns** (G05) |
| Evaluator: error and `condition-case` | 1000 | 417 | 7221 | **17.3x worse** | **< 417 ns**, 0 str clone (G05) |
| Evaluator: `catch` and `unwind-protect` | 1000 | 366 | 6986 | **19.1x worse** | **< 366 ns**, 0 heap allocs (G05) |
| Read and print form | 2000 | 3475 | 13335 | **3.84x worse** | **< 3475 ns** (G04) |
| Print list of 20 vectors | 1000 | 2537 | 15002 | **5.91x worse** | **< 2537 ns** (G04) |
| Print cyclic structure | 1000 | 5001 | 2032 | 0.41x | **< 2000 ns** (G04) |
| `format` | 5000 | 357 | 2695 | **7.55x worse** | **< 357 ns** (G04) |
| Unicode name lookup | 2000 | 20255 | 7906 | 0.39x | **< 8000 ns** without 2.25 MB file (G04) |
| Read nesting depth 10000 | 1 | 3625000 | 4699000 | **1.30x worse** | **< 3625000 ns** with 8 MB stack (G04) |
| Print nesting depth 10000 | 1 | C error | 20001 chars | — | must work without recursion (G04) |
| Evaluator RSS after GC, KiB | — | 44888 | 12192 | 0.27x | **< 16384 KiB** (G05) |
| Reader/printer RSS after GC, KiB | — | 55716 | 39672 | 0.71x | **< 30720 KiB** (G04) |

## Stage P0.B — P3 thresholds

- **G08 (MVP-1):** `bloodmacs --batch --eval '(+ 1 2)'` cold start `< 1.0x` vs C (target `< 5 ms`); ERT runs faster than GNU Emacs C.
- **G09–G12 (MVP-2):** bytecode VM `< 0.8x` vs `bytecode.c`; `batch-byte-compile` `< 1.0x` vs Emacs.
- **G13–G19 (MVP-3):** 1M insert/delete, 10MB regex, 50MB file I/O, TTY frame 200×60 (1 `write`/frame) and cold TTY start `< 1.0x` vs C.
- **G20–G29 (MVP-4):** `doom sync` and Doom Emacs cold/warm start `< 1.0x` vs GNU Emacs C; porting hot Lisp libraries speeds them up by at least 2× (`< 0.5x` vs Emacs bytecode).
- **G30–G39 (MVP-5..6):** unified GUI (`pkg/ui`) frame time (incl. O(viewport) on ultra-long 500k+ lines without `so-long-mode`), generational/incremental GC (`young-gen` pause `< 0.2 ms`, 0 `gcmh-mode` workarounds), `native-compile`, `emacsclient` latency, incremental `treesit` `< 1.0x` vs GNU Emacs C.

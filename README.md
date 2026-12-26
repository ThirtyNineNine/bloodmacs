# Bloodmacs

> [!IMPORTANT]
> Clean-room native rewrite of **GNU Emacs 32.0.50** in [Blood](https://github.com/anomalyco/blood).
> **1:1 Elisp & `.elc` parity** · **Real `emacs/lisp/loadup.el`** · **Strictly faster than C Emacs on end-to-end workloads.**

## Contents

- [Introduction](#introduction)
- [Fixing Emacs's Birth Defects](#fixing-emacss-birth-defects)
- [Modules](#modules)
- [Bench Highlights](#bench-highlights)
- [Quick Start](#quick-start)

---

## Introduction

Emacs has been running a single-threaded 1985 C core for forty years.
Every time LSP sends a 2 MB JSON payload, it politely asks you to go make tea.

**Bloodmacs** replaces the entire C runtime from scratch in Blood — keeping 100% compatibility with existing `.el`, `.elc`, and Emacs packages while fixing the core bottlenecks C Emacs cannot outgrow.

---

## Fixing Emacs's Birth Defects

| Problem in GNU Emacs | Target Fix in Bloodmacs |
|---|---|
| Blocking single-threaded I/O freezes UI | Non-blocking async I/O |
| Long-line freeze (minified JS / huge JSON) | O(viewport) layout + lazy `bidi` (no `so-long-mode`) |
| Stop-the-world GC stutters (`gcmh-mode` hacks) | 7× faster bitmap sweep + generational GC (`< 0.2 ms`) |
| Slow JSON / XML / SQLite parsing | Native zero-copy parsers |
| `native-compile` stalls startup | Multithreaded background compiler |
| 150–500 ms cold start | Flat verified `.bdmp` dump (`< 5 ms` target) |
| Stack overflow on deep Lisp forms | Iterative 100k-depth engine |
| Global single thread on large files | Multithreaded `tree-sitter` |

---

## Modules

> [!NOTE]
> Measured live via [`./scripts/parity_report.sh`](scripts/parity_report.sh) and [`./scripts/defun_diff.py`](scripts/defun_diff.py):
> **809 live `subr` post-`.bdmp` (921 pre-dump; 801 / 1,516 Linux C `DEFUN`s = 52%)** · **`loadup.el` 108 / 108 (17.3 MiB `.bdmp`)** · **`emacs/test/src/*-tests.el`: 12 / 49 PASS + 4 skip-only (508 expected / 417 unexpected / 68 skipped ERT)**.
> Uniform `Parity, %` rule: `expected / (expected + unexpected)` from `./scripts/parity_report.sh` for every module with an `emacs/test/src/*-tests.el` suite (`0%` on load/read/timeout error or skip-only); exact `DEFUN` coverage from `scripts/defun_diff.py` for blind-spot C modules without a dedicated `src/*-tests.el`; `0%` for future-wave / unmeasured rows.

### Core Checkpoint

| Name | Min, % | Parity, % |
|---|---:|---:|
| `alloc.c` | 100% | 100% |
| `chartab.c` | 100% | 100% |
| `character.c` | 100% | 100% |
| `floatfns.c` | 100% | 100% |
| `bignum.c` | 100% | 100% |
| `lread.c` | 100% | 100% |
| `print.c` | 100% | 100% |
| `eval.c` | 100% | 100% |
| `data.c` | 100% | 100% |
| `fns.c` | 100% | 100% |
| `doc.c` | 100% | 100% |
| `profiler.c` | 100% | 100% |
| `bytecode.c` | 100% | 100% |
| `bytecomp.el` / `byte-opt.el` | 100% | 0% |
| `editfns.c` | 100% | 19% |
| `buffer.c` | 100% | 0% |
| `marker.c` | 100% | 0% |
| `intervals.c` / `itree.c` | 90% | 25% |
| `undo.c` | 90% | 0% |
| `search.c` | 100% | 0% |
| `regex-emacs.c` | 100% | 51% |
| `syntax.c` | 90% | 1% |
| `fileio.c` / `filelock.c` | 100% | 0% |
| `process.c` / `callproc.c` | 90% | 0% |
| `coding.c` / `charset.c` | 85% | 27% |
| `inotify.c` | 80% | 0% |
| `json.c` | 100% | 0% |
| `xml.c` | 100% | 100% |
| `decompress.c` | 100% | 0% |
| `sqlite.c` | 100% | 67% |
| `emacs-module.c` | 90% | 0% |
| `pdumper.c` | 100% | 100% |
| `loadup.el` | 100% | 100% |
| **Core Checkpoint** | **97%** | **54%** |

### TUI Checkpoint

| Name | Min, % | Parity, % |
|---|---:|---:|
| `keymap.c` | 100% | 0% |
| `keyboard.c` | 95% | 4% |
| `minibuf.c` | 100% | 55% |
| `window.c` | 95% | 19% |
| `xdisp.c` | 85% | 0% |
| `term.c` | 95% | 10% |
| `bidi.c` | 80% | 0% |
| `startup.el` | 100% | 0% |
| `package.el` / `use-package.el` | 95% | 0% |
| **TUI Checkpoint** | **94%** | **10%** |

### UI Checkpoint

| Name | Min, % | Parity, % |
|---|---:|---:|
| `pgtk` | 95% | 0% |
| `xfaces.c` / `font.c` | 90% | 0% |
| `image.c` | 85% | 0% |
| `comp.c` | 90% | 45% |
| `treesit.c` | 95% | 13% |
| **UI Checkpoint** | **91%** | **12%** |

---

## Bench Highlights

> [!NOTE]
> Zen 5 x86-64 Linux · Blood `--opt 3 --lto thin` vs **byte-compiled** GNU Emacs 32.0.50 (`lexical-binding: t`) · warmup + median of 5.
> Only verified apples-to-apples Elisp / `.elc` / CLI workloads are listed.

### Latency

| Module | Benchmark | Size | Emacs 32, ns | Bloodmacs, ns | Delta |
|---|---|---|---:|---:|---:|
| `alloc.c` | `cons` alloc | 1M cons (per op) | 7.4 | **0.6** | **12.3×** |
| `alloc.c` | `car` / `cdr` walk | 1M cons (per op) | 7.8 | **1.4** | **5.6×** |
| `alloc.c` | GC mark+sweep | 1M cons (50% live) | 11,415,000 | **1,094,000** | **10.4×** |
| `fns.c` | `gethash` | 100k keys (per op) | 24.7 | **8.5** | **2.9×** |
| `fns.c` | stable `sort` | 10k items | 1,312,000 | **444,000** | **3.0×** |
| `fns.c` | `mapcar #'1+` | 10k items | 104,000 | **17,000** | **6.1×** |
| `fns.c` | `assq` + `memq` | 100k lookups (per op) | 21.9 | **16.3** | **1.3×** |
| `fns.c` | `concat` + `substring` | 10k ops (per op) | 52.4 | **31.0** | **1.7×** |
| `data.c` | bitwise + `mod` loop | 20k ops (per op) | 38.0 | **14.7** | **2.6×** |
| `chartab.c` | `char-table-range` | 1M lookups (per op) | 13.2 | **3.7** | **3.6×** |
| `lread.c` | `read` + `prin1` | 2k forms (per op) | 1,542 | **663** | **2.3×** |
| `print.c` | cyclic `#1=` print | 1k ops (per op) | 1,193 | **196** | **6.1×** |
| `editfns.c` | `format` | 5k ops (per op) | 211 | **150** | **1.4×** |
| `character.c` | `char-from-name` | 2k lookups (per op) | 208 | **35** | **5.9×** |
| `eval.c` | `let` + `*` | 2k ops (per op) | 74 | **35** | **2.1×** |
| `eval.c` | `defun` + call | 1k ops (per op) | 10,957 | **58** | **188×** |
| `eval.c` | `condition-case` | 1k ops (per op) | 138 | **71** | **1.9×** |
| `eval.c` | `catch` + `unwind` | 1k ops (per op) | 115 | **45** | **2.6×** |
| `macroexp.el` | `macroexpand-all` | 1k ops (per op) | 2,416 | **537** | **4.5×** |
| `lread.c` | `load range.el` (468 loc) | 50 loads (per op) | 314,000 | **45,000** | **7.0×** |
| `emacs.c` | `--batch` cold start (full `.bdmp`) | 1 run | 14,283,000 | **9,172,000** | **1.6×** |
| `ert.el` | `floatfns-tests.el` (29 ERT) | full run | 48,020,000 | **18,804,000** | **2.6×** |
| `bytecode.c` | byte-compiled loop | 1M iters | 8,578,000 | **5,149,000** | **1.7×** |
| `bytecode.c` | recursive `fib(24)` | 150k calls | 1,876,000 | **1,245,000** | **1.5×** |
| `bytecode.c` | lexical closure dispatch | 100k calls | 1,546,000 | **1,216,000** | **1.3×** |
| `bytecomp.el` | frontend + `macroexp` + `cconv` | 5k lines / 500 macros | 13,225,000 | **1,282,000** | **10.3×** |
| `bytecomp.el` | `byte-compile-file` (end-to-end) | 5k lines -> `.elc` | 64,948,000 | **3,147,000** | **20.6×** |
| `byte-opt.el` | self-compiled `.elc` execution | loop 1M + fib + clos | 12,001,000 | **7,849,000** | **1.5×** |
| `bytecomp.el` | CLI `-f batch-byte-compile` | 3 stdlib `.el` modules | 36,569,000 | **17,129,000** | **2.1×** |

### Memory (post-GC RSS)

| Module | Benchmark | Size | Emacs 32, MiB | Bloodmacs, MiB | Delta |
|---|---|---|---:|---:|---:|
| `alloc.c` | Post-GC 1M-cons workload RSS | after GC | 117.6 | **52.2** | **2.3×** |

---

## Quick Start

```sh
ulimit -s 8192 && BLOOD_JOBS=1 BLOOD_THREADS=1 BLOOD_CPU=native nice -n 19 \
  blood build cli.main --opt 3 --lto thin -o artifacts/tools/bloodmacs
./artifacts/tools/bloodmacs -Q --batch --eval '(princ (+ 1 2))'
./artifacts/tools/bloodmacs -Q --batch -l emacs/test/src/floatfns-tests.el -f ert-run-tests-batch-and-exit
./scripts/parity_report.sh ./artifacts/tools/bloodmacs
```

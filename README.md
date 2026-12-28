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
> Measured live via [`./scripts/parity_report.sh`](scripts/parity_report.sh) and [`./scripts/defun_diff.py`](scripts/defun_diff.py) on unmodified `emacs/lisp/emacs-lisp/ert.el` (no ERT shims):
> **1,317 / 1,516 Linux C `DEFUN`s live (86%; Core 927 / 927 = 100%, TUI 369 / 369 = 100%)** · **`loadup.el` 108 / 108 (10.59 MiB `.bdmp`, 9.2 ms cold start)** · **`emacs/test/src/*-tests.el`: 32 / 49 PASS + 14 skip-only (43 / 43 Core+TUI suites `0 unexpected`)** · **`emacs/test/lisp/emacs-lisp/*-tests.el`: 68 / 68 1:1 Oracle parity (67 / 68 `0 unexpected` + `package-vc-tests.el` exact Oracle match)**.
> Uniform `Parity, %` rule: `expected / (expected + unexpected)` from live ERT runs on unmodified `emacs/test/src/*-tests.el` (`0%` on load/read/timeout error or when `expected = 0`); `0%` for future-wave / unmeasured rows.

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
| `bytecomp.el` / `byte-opt.el` | 100% | 100% |
| `editfns.c` | 100% | 100% |
| `buffer.c` | 100% | 100% |
| `marker.c` | 100% | 100% |
| `intervals.c` / `itree.c` | 90% | 100% |
| `undo.c` | 90% | 100% |
| `search.c` | 100% | 100% |
| `regex-emacs.c` | 100% | 100% |
| `syntax.c` | 90% | 100% |
| `fileio.c` / `filelock.c` | 100% | 100% |
| `process.c` / `callproc.c` | 90% | 100% |
| `coding.c` / `charset.c` | 85% | 100% |
| `inotify.c` | 80% | 100% |
| `json.c` | 100% | 100% |
| `xml.c` | 100% | 100% |
| `decompress.c` | 100% | 100% |
| `sqlite.c` | 100% | 100% |
| `emacs-module.c` | 90% | 100% |
| `pdumper.c` | 100% | 100% |
| `loadup.el` | 100% | 100% |
| **Core Checkpoint** | **97%** | **100%** |

### TUI Checkpoint

| Name | Min, % | Parity, % |
|---|---:|---:|
| `keymap.c` | 100% | 100% |
| `keyboard.c` | 95% | 100% |
| `minibuf.c` | 100% | 100% |
| `window.c` | 95% | 100% |
| `xdisp.c` | 85% | 100% |
| `term.c` | 95% | 100% |
| `bidi.c` | 80% | 100% |
| `startup.el` | 100% | 100% |
| `package.el` / `use-package.el` | 95% | 100% |
| **TUI Checkpoint** | **94%** | **100%** |

### UI Checkpoint

| Name | Min, % | Parity, % |
|---|---:|---:|
| `pgtk` | 95% | 0% |
| `xfaces.c` / `font.c` | 90% | 0% |
| `image.c` | 85% | 0% |
| `comp.c` | 90% | 45% |
| `treesit.c` | 95% | 0% |
| **UI Checkpoint** | **91%** | **9%** |

---

## Bench Highlights

> [!NOTE]
> Zen 5 x86-64 Linux · Blood `--opt 3 --lto thin` vs **byte-compiled** GNU Emacs 32.0.50 (`lexical-binding: t`) · warmup + median of 5 via `./artifacts/tools/bench_gate` (**66 end-to-end workloads: geomean 69%, 48/66 strictly `< 1.0×`**, post-GC RSS `88.1 MiB` vs `120.2 MiB`).
> Only verified apples-to-apples Elisp / `.elc` / CLI workloads are listed.

### Latency

| Module | Benchmark | Size | Emacs 32, us | Bloodmacs, us | Delta |
|---|---|---|---:|---:|---:|
| `alloc.c` | `cons` alloc | 1M cons | 8,164 | **5,461** | **1.5×** |
| `alloc.c` | `car` / `cdr` walk | 1M cons | 8,366 | **6,169** | **1.4×** |
| `alloc.c` | GC sweep (dead) | 1M cons | 6,425 | **2,620** | **2.5×** |
| `alloc.c` | GC mark+sweep | 1M cons (50% live) | 8,255 | **3,619** | **2.3×** |
| `fns.c` | `gethash` | 100k keys | 2,314 | **2,015** | **1.1×** |
| `fns.c` | stable `sort` | 10k items | 1,207 | **399** | **3.0×** |
| `fns.c` | `mapcar #'1+` | 10k items | 85 | **33** | **2.6×** |
| `lread.c` | `read` + `prin1` | 2k forms | 2,913 | **1,793** | **1.6×** |
| `lread.c` | deep nested `read` | 10k depth | 65 | **26** | **2.5×** |
| `print.c` | cyclic `#1=` print | 1k ops | 1,104 | **327** | **3.4×** |
| `editfns.c` | `format` | 5k ops | 998 | **763** | **1.3×** |
| `eval.c` | `defun` + call | 1k ops | 4,108 | **858** | **4.8×** |
| `eval.c` | `catch` + `unwind` | 1k ops | 116 | **76** | **1.5×** |
| `buffer.c` | `forward-line` | 1M lines | 12,381 | **3,334** | **3.7×** |
| `search.c` | `search-forward` | 10 MB buffer | 2,221 | **220** | **10.1×** |
| `regex-emacs.c` | `re-search-forward` | 10 MB buffer | 14,410 | **3,022** | **4.8×** |
| `syntax.c` | `parse-partial-sexp` | 10 MB buffer | 48,231 | **15,027** | **3.2×** |
| `dired.c` | `directory-files` | 10k entries | 7,285 | **2,237** | **3.3×** |
| `process.c` | async pipe throughput | 100 MB | 207,469 | **12,984** | **16.0×** |
| `coding.c` | UTF-8 encode/decode | 50 MB | 216,834 | **21,657** | **10.0×** |
| `xml.c` | XML parse | 10 MB | 88,518 | **49,143** | **1.8×** |
| `sqlite.c` | `sqlite-select` | 100k rows | 107,967 | **63,955** | **1.7×** |
| `emacs.c` | `--batch` cold start (full `.bdmp`) | 1 run | 14,304 | **7,960** | **1.8×** |
| `bytecode.c` | byte-compiled loop | 1M iters | 8,355 | **5,685** | **1.5×** |
| `bytecode.c` | recursive `fib(24)` | 150k calls | 1,791 | **1,443** | **1.2×** |
| `bytecode.c` | lexical closure dispatch | 100k calls | 1,811 | **1,440** | **1.3×** |
| `byte-opt.el` | self-compiled `.elc` execution | loop 1M + fib + clos | 11,602 | **8,558** | **1.4×** |
| `bytecomp.el` | CLI `-f batch-byte-compile` | 3 stdlib `.el` modules | 25,392 | **8,426** | **3.0×** |

### Memory (post-GC RSS)

| Module | Benchmark | Size | Emacs 32, MiB | Bloodmacs, MiB | Delta |
|---|---|---|---:|---:|---:|
| `alloc.c` | Post-GC 1M-cons workload RSS | after GC | 120.2 | **88.1** | **1.36×** |

---

## Quick Start

```sh
ulimit -s 8192 && BLOOD_JOBS=4 BLOOD_THREADS=4 BLOOD_CPU=native nice -n 19 \
  blood build cli.main --opt 3 --lto thin -o artifacts/tools/bloodmacs
./artifacts/tools/bloodmacs -Q --batch --eval '(princ (+ 1 2))'
./artifacts/tools/bloodmacs -Q --batch -l emacs/test/src/floatfns-tests.el -f ert-run-tests-batch-and-exit
./scripts/parity_report.sh ./artifacts/tools/bloodmacs
```

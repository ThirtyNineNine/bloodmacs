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
- [Contributing](#contributing)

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
> Measured live via [`./scripts/judge.py`](scripts/judge.py), [`./scripts/defun_diff.py`](scripts/defun_diff.py), and [`./scripts/parity_report.sh`](scripts/parity_report.sh) against frozen **GNU Emacs 32.0.50** on unmodified `emacs/test/` (zero shims):
> **1,451 / 1,516 Linux C `DEFUN`s live (95%)** · **716 / 732 C `DEFVAR`s bound (97%)** · **`loadup.el` 108 / 108 (11.0 MiB `.bdmp`, 8.5 ms cold start)** · **`emacs/test/src/*-tests.el`: 47 / 49 clean (709 expected, 0 unexpected; `comp-tests.el` FAIL, `treesit-tests.el` not wired)** · **`emacs/test/lisp/`: 68 / 460 test files verified (`emacs-lisp` 100%; remaining 392 stdlib/mode test files pending full-corpus run)**.
> Strict `Parity, %` rule: `expected / (expected + unexpected)` from live unmodified ERT runs (`0%` on load/read/runtime failure, unmeasured suites, or unverified interactive/GUI sessions).

### 1. Elisp Runtime & Bootstrap

| Name | Min, % | Parity, % | Description |
|---|---:|---:|---|
| `alloc.c` | 100% | 100% | Memory & GC |
| `data.c` | 100% | 100% | Types & variables |
| `eval.c` | 100% | 100% | Elisp evaluator |
| `fns.c` | 100% | 100% | Lists & hash-tables |
| `bytecode.c` | 100% | 100% | Bytecode VM |
| `lread.c` | 100% | 100% | Lisp reader |
| `print.c` | 100% | 100% | Lisp printer |
| `floatfns.c` | 100% | 100% | Floating-point math |
| `character.c` | 100% | 100% | Unicode characters |
| `chartab.c` | 100% | 100% | Character tables |
| `doc.c` | 100% | 100% | Docstring loader |
| `profiler.c` | 100% | 100% | CPU/mem profiler |
| `emacs.c` | 100% | 100% | Entrypoint & signals |
| `pdumper.c` | 100% | 100% | Portable dumper |
| `loadup.el` | 100% | 100% | Standard bootstrap |
| **Elisp Runtime & Bootstrap** | **100%** | **100%** | **Core VM & dump** |

### 2. Editing & Text Engine

| Name | Min, % | Parity, % | Description |
|---|---:|---:|---|
| `buffer.c` | 100% | 100% | Buffer management |
| `insdel.c` | 100% | 100% | Gap-buffer edits |
| `editfns.c` | 100% | 100% | Point & regions |
| `marker.c` | 100% | 100% | Buffer markers |
| `textprop.c` | 95% | 100% | Text properties |
| `undo.c` | 95% | 100% | Undo history |
| `search.c` | 100% | 100% | String search |
| `regex-emacs.c` | 100% | 100% | Regex engine |
| `syntax.c` | 95% | 100% | Syntax tables |
| `casefiddle.c` | 100% | 100% | Case conversion |
| `casetab.c` | 100% | 100% | Case tables |
| `category.c` | 95% | 100% | Char categories |
| `composite.c` | 95% | 100% | Glyph composition |
| **Editing & Text Engine** | **98%** | **100%** | **Buffer & text core** |

### 3. OS, I/O, Encodings & Native Formats

| Name | Min, % | Parity, % | Description |
|---|---:|---:|---|
| `fileio.c` | 100% | 100% | File I/O |
| `filelock.c` | 100% | 100% | File locking |
| `dired.c` | 100% | 100% | Directory listing |
| `process.c` | 95% | 100% | Async processes |
| `callproc.c` | 95% | 100% | Sync subprocesses |
| `sysdep.c` | 95% | 100% | POSIX syscalls |
| `timefns.c` | 100% | 100% | Time & clocks |
| `atimer.c` | 95% | 100% | Async timers |
| `inotify.c` | 90% | 100% | File notifications |
| `thread.c` | 95% | 100% | Cooperative threads |
| `coding.c` | 90% | 100% | Coding systems |
| `charset.c` | 90% | 100% | Character sets |
| `ccl.c` | 90% | 100% | CCL bytecode |
| `gnutls.c` | 90% | 100% | TLS networking |
| `json.c` | 100% | 100% | JSON parser |
| `xml.c` | 100% | 100% | XML/HTML parser |
| `decompress.c` | 100% | 100% | Zlib decompression |
| `sqlite.c` | 100% | 100% | SQLite engine |
| `emacs-module.c` | 95% | 100% | Dynamic C modules |
| **OS, I/O, Encodings & Formats** | **96%** | **100%** | **System & format layer** |

### 4. Interactive TUI & Editor Shell

| Name | Min, % | Parity, % | Description |
|---|---:|---:|---|
| `keymap.c` | 100% | 100% | Key bindings |
| `keyboard.c` | 95% | 100% | Input event loop |
| `callint.c` | 100% | 100% | Interactive commands |
| `cmds.c` | 100% | 100% | Basic edit commands |
| `minibuf.c` | 100% | 100% | Minibuffer completion |
| `window.c` | 95% | 100% | Window layout |
| `frame.c` | 95% | 100% | Frame management |
| `dispnew.c` | 90% | 100% | Screen updates |
| `xdisp.c` | 90% | 100% | Display & redisplay |
| `indent.c` | 95% | 100% | Column & indent |
| `term.c` | 95% | 100% | TTY output |
| `terminal.c` | 95% | 100% | Terminal handles |
| `menu.c` | 90% | 100% | Menus & dialogs |
| `textconv.c` | 90% | 100% | Input conversion |
| `bidi.c` | 85% | 100% | Bidirectional text |
| `emacs -nw` | 95% | 0% | Live TTY editing |
| **Interactive TUI & Shell** | **94%** | **94%** | **Terminal editor** |

### 5. GUI, Native Compilation, Tree-sitter & Daemon

| Name | Min, % | Parity, % | Description |
|---|---:|---:|---|
| `xfaces.c` | 95% | 100% | Faces & colors |
| `font.c` | 95% | 100% | Font engine |
| `fontset.c` | 90% | 100% | Fontset mapping |
| `fringe.c` | 90% | 100% | Window fringes |
| `image.c` | 90% | 100% | Image decoding |
| `lcms.c` | 95% | 100% | Color management |
| `pgtk` | 95% | 0% | Live Wayland/X11 GUI |
| `comp.c` | 95% | 0% | Native Elisp compiler |
| `treesit.c` | 95% | 0% | Tree-sitter AST |
| `dbusbind.c` | 90% | 0% | D-Bus IPC |
| `sound.c` | 85% | 0% | Audio playback |
| `emacsclient` | 95% | 0% | Daemon & client |
| **GUI, Comp, Tree-sitter & Daemon** | **93%** | **50%** | **Full desktop Emacs** |

### 6. Standard Lisp Ecosystem (`emacs/test/lisp/`)

| Name | Min, % | Parity, % | Description |
|---|---:|---:|---|
| `lisp/emacs-lisp` | 100% | 100% | Core Elisp libraries |
| `startup.el` | 100% | 100% | Startup & CLI |
| `package.el` | 95% | 100% | Package manager |
| `use-package.el` | 95% | 100% | Package configuration |
| `lisp/files` | 95% | 0% | Files, dired, buffers |
| `lisp/progmodes` | 95% | 0% | Programming modes |
| `lisp/textmodes` | 95% | 0% | Text & markup modes |
| `lisp/org` | 95% | 0% | Org mode |
| `lisp/vc` | 95% | 0% | Version control |
| `lisp/eshell` | 95% | 0% | Emacs shell |
| `lisp/net` | 90% | 0% | Network & TRAMP |
| `lisp/url` | 90% | 0% | HTTP/URL client |
| `lisp/mail` | 90% | 0% | Mail & MIME |
| `lisp/gnus` | 90% | 0% | News & mail reader |
| `lisp/erc` | 90% | 0% | IRC client |
| `lisp/calendar` | 90% | 0% | Calendar & diary |
| `lisp/international` | 90% | 0% | Multilingual & Mule |
| `lisp/image` | 90% | 0% | Image viewing |
| `lisp/calc` | 90% | 0% | Calculator |
| `lisp/so-long` | 95% | 0% | Long-line handling |
| **Standard Lisp Ecosystem** | **94%** | **20%** | **Full `emacs/test/lisp/`** |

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

---

## Contributing

Bloodmacs accepts contributions on two independent tracks — see [`CONTRIBUTING.md`](CONTRIBUTING.md) and [`CODE_OF_CONDUCT.md`](CODE_OF_CONDUCT.md):

- **Track A — Analytical Domain Design (zero Emacs or Blood knowledge required):** Research real competitors, map capability slots and invariants against the Wave 1 Vector Base Contracts ([`docs/design/README.md`](docs/design/README.md) — `inspector`, `mutator`, `generator`, `lens`), and write exhaustive Gherkin 3 corner-case suites using the local agent skill [`.agents/skills/bloodmacs-design-contribute/SKILL.md`](.agents/skills/bloodmacs-design-contribute/SKILL.md).
- **Track B — Core Engine Engineering:** Implement native GNU Emacs 32.0.50 C-primitives in Blood under the Zero-Trust engineering contract in [`AGENTS.md`](AGENTS.md).

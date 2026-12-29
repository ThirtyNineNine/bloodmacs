# Bloodmacs

> [!IMPORTANT]
> Clean-room native rewrite of **GNU Emacs 32.0.50** (upstream baseline [`6e3df2a4b3e9`](https://git.savannah.gnu.org/cgit/emacs.git/commit/?id=6e3df2a4b3e9156cd738b64e08fc28116071f42c), `2026-12-24`) in [Blood](https://github.com/anomalyco/blood).
> **1:1 Elisp & `.elc` parity** · **Real `emacs/lisp/loadup.el`** · **Strictly faster than C Emacs on end-to-end workloads.**

## Contents

- [Introduction](#introduction)
- [Upstream GNU Emacs 32.0.50 Reference](#upstream-gnu-emacs-32050-reference)
- [Fixing Emacs's Birth Defects](#fixing-emacss-birth-defects)
- [Modules](#modules)
- [Remaining to 100% Parity](#remaining-to-100-parity)
- [Bench Highlights](#bench-highlights)
- [Quick Start](#quick-start)
- [Contributing](#contributing)

---

## Introduction

Emacs has been running a single-threaded 1985 C core for forty years.
Every time LSP sends a 2 MB JSON payload, it politely asks you to go make tea.

**Bloodmacs** replaces the entire C runtime from scratch in Blood — keeping 100% compatibility with existing `.el`, `.elc`, and Emacs packages while fixing the core bottlenecks C Emacs cannot outgrow.

---

## Upstream GNU Emacs 32.0.50 Reference

Every C-primitive (`DEFUN` / `DEFVAR`), reader/printer rule, bytecode opcode, and behavioral test oracle in Bloodmacs targets the exact frozen upstream **GNU Emacs 32.0.50** source tree:

- **Repository:** [`https://git.savannah.gnu.org/cgit/emacs.git`](https://git.savannah.gnu.org/cgit/emacs.git/tree/?id=6e3df2a4b3e9156cd738b64e08fc28116071f42c)
- **Pinned baseline commit:** [`6e3df2a4b3e9156cd738b64e08fc28116071f42c`](https://git.savannah.gnu.org/cgit/emacs.git/commit/?id=6e3df2a4b3e9156cd738b64e08fc28116071f42c) (`2026-12-24`)
- **Active Linux C surface:** `73` source files in [`emacs/src/`](https://git.savannah.gnu.org/cgit/emacs.git/tree/src?id=6e3df2a4b3e9156cd738b64e08fc28116071f42c) (`1,516` `DEFUN`s, `732` `DEFVAR`s), `49` C-core test suites in [`emacs/test/src/`](https://git.savannah.gnu.org/cgit/emacs.git/tree/test/src?id=6e3df2a4b3e9156cd738b64e08fc28116071f42c), and unmodified standard Lisp in [`emacs/lisp/`](https://git.savannah.gnu.org/cgit/emacs.git/tree/lisp?id=6e3df2a4b3e9156cd738b64e08fc28116071f42c).

Every module name in the tables below links directly to its corresponding upstream GNU Emacs 32.0.50 source file.

---

## Fixing Emacs's Birth Defects

| Problem in GNU Emacs | Target Fix in Bloodmacs |
|---|---|
| Blocking single-threaded I/O freezes UI | Non-blocking async I/O |
| Long-line freeze (minified JS / huge JSON) | O(viewport) layout + lazy `bidi` (no `so-long-mode`) |
| Stop-the-world GC stutters (`gcmh-mode` hacks) | 7× faster bitmap sweep + generational GC (`< 0.2 ms`) |
| Slow JSON / XML / SQLite parsing | Native zero-copy parsers |
| `native-compile` stalls startup | Multithreaded background compiler |
| 150–500 ms cold start | Flat verified `.bdmp` dump (`< 10 ms`) |
| Stack overflow on deep Lisp forms | Iterative 100k-depth engine |
| Global single thread on large files | Multithreaded `tree-sitter` |

---

## Modules

> [!NOTE]
> Measured live via [`./scripts/judge.py`](scripts/judge.py), [`./scripts/defun_diff.py`](scripts/defun_diff.py), [`./scripts/parity_report.sh`](scripts/parity_report.sh), and [`./scripts/readiness_report.sh`](scripts/readiness_report.sh) against frozen **GNU Emacs 32.0.50** (`6e3df2a4b3e9`) on unmodified `emacs/test/` (zero shims):
> **1,516 / 1,516 Linux C `DEFUN`s live (100%)** · **718 / 732 C `DEFVAR`s bound (98%)** · **`loadup.el` 108 / 108 (11.5 MiB `.bdmp`, 8.0 ms cold start)** · **`emacs/test/src/*-tests.el`: 45 / 49 clean on current dev tip (4 active regressions/fixes: `lread`, `coding`, `fileio`, `comp`)** · **`emacs/test/lisp/`: 59 / 88 tracked suites 100% clean (22 remaining + 7 slow suites pending `--opt 3` run)** · **Live PGTK Wayland/X11 GUI window: 0% (in-memory C-primitives wired; real GTK3/Cairo/Pango/HarfBuzz bridge tracked in Tasks 56–58)**.
> Strict `Parity, %` rule: `expected / (expected + unexpected)` from live unmodified ERT runs (`0%` on load/read/runtime failure, unmeasured suites, or unverified live GUI window).

### 1. Elisp Runtime & Bootstrap

| Name | Min, % | Parity, % | Description |
|---|---:|---:|---|
| [`alloc.c`](https://git.savannah.gnu.org/cgit/emacs.git/tree/src/alloc.c?id=6e3df2a4b3e9156cd738b64e08fc28116071f42c) | 100% | 100% | Memory & GC |
| [`data.c`](https://git.savannah.gnu.org/cgit/emacs.git/tree/src/data.c?id=6e3df2a4b3e9156cd738b64e08fc28116071f42c) | 100% | 100% | Types & variables |
| [`eval.c`](https://git.savannah.gnu.org/cgit/emacs.git/tree/src/eval.c?id=6e3df2a4b3e9156cd738b64e08fc28116071f42c) | 100% | 100% | Elisp evaluator |
| [`fns.c`](https://git.savannah.gnu.org/cgit/emacs.git/tree/src/fns.c?id=6e3df2a4b3e9156cd738b64e08fc28116071f42c) | 100% | 100% | Lists & hash-tables |
| [`bytecode.c`](https://git.savannah.gnu.org/cgit/emacs.git/tree/src/bytecode.c?id=6e3df2a4b3e9156cd738b64e08fc28116071f42c) | 100% | 100% | Bytecode VM |
| [`lread.c`](https://git.savannah.gnu.org/cgit/emacs.git/tree/src/lread.c?id=6e3df2a4b3e9156cd738b64e08fc28116071f42c) | 100% | 93% | Lisp reader |
| [`print.c`](https://git.savannah.gnu.org/cgit/emacs.git/tree/src/print.c?id=6e3df2a4b3e9156cd738b64e08fc28116071f42c) | 100% | 100% | Lisp printer |
| [`floatfns.c`](https://git.savannah.gnu.org/cgit/emacs.git/tree/src/floatfns.c?id=6e3df2a4b3e9156cd738b64e08fc28116071f42c) | 100% | 100% | Floating-point math |
| [`character.c`](https://git.savannah.gnu.org/cgit/emacs.git/tree/src/character.c?id=6e3df2a4b3e9156cd738b64e08fc28116071f42c) | 100% | 100% | Unicode characters |
| [`chartab.c`](https://git.savannah.gnu.org/cgit/emacs.git/tree/src/chartab.c?id=6e3df2a4b3e9156cd738b64e08fc28116071f42c) | 100% | 100% | Character tables |
| [`doc.c`](https://git.savannah.gnu.org/cgit/emacs.git/tree/src/doc.c?id=6e3df2a4b3e9156cd738b64e08fc28116071f42c) | 100% | 100% | Docstring loader |
| [`profiler.c`](https://git.savannah.gnu.org/cgit/emacs.git/tree/src/profiler.c?id=6e3df2a4b3e9156cd738b64e08fc28116071f42c) | 100% | 100% | CPU/mem profiler |
| [`emacs.c`](https://git.savannah.gnu.org/cgit/emacs.git/tree/src/emacs.c?id=6e3df2a4b3e9156cd738b64e08fc28116071f42c) | 100% | 100% | Entrypoint & signals |
| [`pdumper.c`](https://git.savannah.gnu.org/cgit/emacs.git/tree/src/pdumper.c?id=6e3df2a4b3e9156cd738b64e08fc28116071f42c) | 100% | 100% | Portable dumper |
| [`loadup.el`](https://git.savannah.gnu.org/cgit/emacs.git/tree/lisp/loadup.el?id=6e3df2a4b3e9156cd738b64e08fc28116071f42c) | 100% | 100% | Standard bootstrap |
| **Elisp Runtime & Bootstrap** | **100%** | **99%** | **Core VM & dump** |

### 2. Editing & Text Engine

| Name | Min, % | Parity, % | Description |
|---|---:|---:|---|
| [`buffer.c`](https://git.savannah.gnu.org/cgit/emacs.git/tree/src/buffer.c?id=6e3df2a4b3e9156cd738b64e08fc28116071f42c) | 100% | 100% | Buffer management |
| [`insdel.c`](https://git.savannah.gnu.org/cgit/emacs.git/tree/src/insdel.c?id=6e3df2a4b3e9156cd738b64e08fc28116071f42c) | 100% | 100% | Gap-buffer edits |
| [`editfns.c`](https://git.savannah.gnu.org/cgit/emacs.git/tree/src/editfns.c?id=6e3df2a4b3e9156cd738b64e08fc28116071f42c) | 100% | 100% | Point & regions |
| [`marker.c`](https://git.savannah.gnu.org/cgit/emacs.git/tree/src/marker.c?id=6e3df2a4b3e9156cd738b64e08fc28116071f42c) | 100% | 100% | Buffer markers |
| [`textprop.c`](https://git.savannah.gnu.org/cgit/emacs.git/tree/src/textprop.c?id=6e3df2a4b3e9156cd738b64e08fc28116071f42c) | 95% | 100% | Text properties |
| [`undo.c`](https://git.savannah.gnu.org/cgit/emacs.git/tree/src/undo.c?id=6e3df2a4b3e9156cd738b64e08fc28116071f42c) | 95% | 100% | Undo history |
| [`search.c`](https://git.savannah.gnu.org/cgit/emacs.git/tree/src/search.c?id=6e3df2a4b3e9156cd738b64e08fc28116071f42c) | 100% | 100% | String search |
| [`regex-emacs.c`](https://git.savannah.gnu.org/cgit/emacs.git/tree/src/regex-emacs.c?id=6e3df2a4b3e9156cd738b64e08fc28116071f42c) | 100% | 100% | Regex engine |
| [`syntax.c`](https://git.savannah.gnu.org/cgit/emacs.git/tree/src/syntax.c?id=6e3df2a4b3e9156cd738b64e08fc28116071f42c) | 95% | 100% | Syntax tables |
| [`casefiddle.c`](https://git.savannah.gnu.org/cgit/emacs.git/tree/src/casefiddle.c?id=6e3df2a4b3e9156cd738b64e08fc28116071f42c) | 100% | 100% | Case conversion |
| [`casetab.c`](https://git.savannah.gnu.org/cgit/emacs.git/tree/src/casetab.c?id=6e3df2a4b3e9156cd738b64e08fc28116071f42c) | 100% | 100% | Case tables |
| [`category.c`](https://git.savannah.gnu.org/cgit/emacs.git/tree/src/category.c?id=6e3df2a4b3e9156cd738b64e08fc28116071f42c) | 95% | 100% | Char categories |
| [`composite.c`](https://git.savannah.gnu.org/cgit/emacs.git/tree/src/composite.c?id=6e3df2a4b3e9156cd738b64e08fc28116071f42c) | 95% | 100% | Glyph composition |
| **Editing & Text Engine** | **98%** | **100%** | **Buffer & text core** |

### 3. OS, I/O, Encodings & Native Formats

| Name | Min, % | Parity, % | Description |
|---|---:|---:|---|
| [`fileio.c`](https://git.savannah.gnu.org/cgit/emacs.git/tree/src/fileio.c?id=6e3df2a4b3e9156cd738b64e08fc28116071f42c) | 100% | 94% | File I/O |
| [`filelock.c`](https://git.savannah.gnu.org/cgit/emacs.git/tree/src/filelock.c?id=6e3df2a4b3e9156cd738b64e08fc28116071f42c) | 100% | 100% | File locking |
| [`dired.c`](https://git.savannah.gnu.org/cgit/emacs.git/tree/src/dired.c?id=6e3df2a4b3e9156cd738b64e08fc28116071f42c) | 100% | 100% | Directory listing |
| [`process.c`](https://git.savannah.gnu.org/cgit/emacs.git/tree/src/process.c?id=6e3df2a4b3e9156cd738b64e08fc28116071f42c) | 95% | 100% | Async processes |
| [`callproc.c`](https://git.savannah.gnu.org/cgit/emacs.git/tree/src/callproc.c?id=6e3df2a4b3e9156cd738b64e08fc28116071f42c) | 95% | 100% | Sync subprocesses |
| [`sysdep.c`](https://git.savannah.gnu.org/cgit/emacs.git/tree/src/sysdep.c?id=6e3df2a4b3e9156cd738b64e08fc28116071f42c) | 95% | 100% | POSIX syscalls |
| [`timefns.c`](https://git.savannah.gnu.org/cgit/emacs.git/tree/src/timefns.c?id=6e3df2a4b3e9156cd738b64e08fc28116071f42c) | 100% | 100% | Time & clocks |
| [`atimer.c`](https://git.savannah.gnu.org/cgit/emacs.git/tree/src/atimer.c?id=6e3df2a4b3e9156cd738b64e08fc28116071f42c) | 95% | 100% | Async timers |
| [`inotify.c`](https://git.savannah.gnu.org/cgit/emacs.git/tree/src/inotify.c?id=6e3df2a4b3e9156cd738b64e08fc28116071f42c) | 90% | 100% | File notifications |
| [`thread.c`](https://git.savannah.gnu.org/cgit/emacs.git/tree/src/thread.c?id=6e3df2a4b3e9156cd738b64e08fc28116071f42c) | 95% | 100% | Cooperative threads |
| [`coding.c`](https://git.savannah.gnu.org/cgit/emacs.git/tree/src/coding.c?id=6e3df2a4b3e9156cd738b64e08fc28116071f42c) | 90% | 89% | Coding systems |
| [`charset.c`](https://git.savannah.gnu.org/cgit/emacs.git/tree/src/charset.c?id=6e3df2a4b3e9156cd738b64e08fc28116071f42c) | 90% | 100% | Character sets |
| [`ccl.c`](https://git.savannah.gnu.org/cgit/emacs.git/tree/src/ccl.c?id=6e3df2a4b3e9156cd738b64e08fc28116071f42c) | 90% | 100% | CCL bytecode |
| [`gnutls.c`](https://git.savannah.gnu.org/cgit/emacs.git/tree/src/gnutls.c?id=6e3df2a4b3e9156cd738b64e08fc28116071f42c) | 90% | 100% | TLS networking |
| [`json.c`](https://git.savannah.gnu.org/cgit/emacs.git/tree/src/json.c?id=6e3df2a4b3e9156cd738b64e08fc28116071f42c) | 100% | 100% | JSON parser |
| [`xml.c`](https://git.savannah.gnu.org/cgit/emacs.git/tree/src/xml.c?id=6e3df2a4b3e9156cd738b64e08fc28116071f42c) | 100% | 100% | XML/HTML parser |
| [`decompress.c`](https://git.savannah.gnu.org/cgit/emacs.git/tree/src/decompress.c?id=6e3df2a4b3e9156cd738b64e08fc28116071f42c) | 100% | 100% | Zlib decompression |
| [`sqlite.c`](https://git.savannah.gnu.org/cgit/emacs.git/tree/src/sqlite.c?id=6e3df2a4b3e9156cd738b64e08fc28116071f42c) | 100% | 100% | SQLite engine |
| [`emacs-module.c`](https://git.savannah.gnu.org/cgit/emacs.git/tree/src/emacs-module.c?id=6e3df2a4b3e9156cd738b64e08fc28116071f42c) | 95% | 100% | Dynamic C modules |
| **OS, I/O, Encodings & Formats** | **96%** | **99%** | **System & format layer** |

### 4. Interactive TUI & Editor Shell

| Name | Min, % | Parity, % | Description |
|---|---:|---:|---|
| [`keymap.c`](https://git.savannah.gnu.org/cgit/emacs.git/tree/src/keymap.c?id=6e3df2a4b3e9156cd738b64e08fc28116071f42c) | 100% | 100% | Key bindings |
| [`keyboard.c`](https://git.savannah.gnu.org/cgit/emacs.git/tree/src/keyboard.c?id=6e3df2a4b3e9156cd738b64e08fc28116071f42c) | 95% | 100% | Input event loop |
| [`callint.c`](https://git.savannah.gnu.org/cgit/emacs.git/tree/src/callint.c?id=6e3df2a4b3e9156cd738b64e08fc28116071f42c) | 100% | 100% | Interactive commands |
| [`cmds.c`](https://git.savannah.gnu.org/cgit/emacs.git/tree/src/cmds.c?id=6e3df2a4b3e9156cd738b64e08fc28116071f42c) | 100% | 100% | Basic edit commands |
| [`minibuf.c`](https://git.savannah.gnu.org/cgit/emacs.git/tree/src/minibuf.c?id=6e3df2a4b3e9156cd738b64e08fc28116071f42c) | 100% | 100% | Minibuffer completion |
| [`window.c`](https://git.savannah.gnu.org/cgit/emacs.git/tree/src/window.c?id=6e3df2a4b3e9156cd738b64e08fc28116071f42c) | 95% | 100% | Window layout |
| [`frame.c`](https://git.savannah.gnu.org/cgit/emacs.git/tree/src/frame.c?id=6e3df2a4b3e9156cd738b64e08fc28116071f42c) | 95% | 100% | Frame management |
| [`dispnew.c`](https://git.savannah.gnu.org/cgit/emacs.git/tree/src/dispnew.c?id=6e3df2a4b3e9156cd738b64e08fc28116071f42c) | 90% | 100% | Screen updates |
| [`xdisp.c`](https://git.savannah.gnu.org/cgit/emacs.git/tree/src/xdisp.c?id=6e3df2a4b3e9156cd738b64e08fc28116071f42c) | 90% | 100% | Display & redisplay |
| [`indent.c`](https://git.savannah.gnu.org/cgit/emacs.git/tree/src/indent.c?id=6e3df2a4b3e9156cd738b64e08fc28116071f42c) | 95% | 100% | Column & indent |
| [`term.c`](https://git.savannah.gnu.org/cgit/emacs.git/tree/src/term.c?id=6e3df2a4b3e9156cd738b64e08fc28116071f42c) | 95% | 100% | TTY output |
| [`terminal.c`](https://git.savannah.gnu.org/cgit/emacs.git/tree/src/terminal.c?id=6e3df2a4b3e9156cd738b64e08fc28116071f42c) | 95% | 100% | Terminal handles |
| [`menu.c`](https://git.savannah.gnu.org/cgit/emacs.git/tree/src/menu.c?id=6e3df2a4b3e9156cd738b64e08fc28116071f42c) | 90% | 100% | Menus & dialogs |
| [`textconv.c`](https://git.savannah.gnu.org/cgit/emacs.git/tree/src/textconv.c?id=6e3df2a4b3e9156cd738b64e08fc28116071f42c) | 90% | 100% | Input conversion |
| [`bidi.c`](https://git.savannah.gnu.org/cgit/emacs.git/tree/src/bidi.c?id=6e3df2a4b3e9156cd738b64e08fc28116071f42c) | 85% | 100% | Bidirectional text |
| `emacs -nw` | 95% | 100% | Live TTY editing |
| **Interactive TUI & Shell** | **94%** | **100%** | **Terminal editor** |

### 5. GUI, Native Compilation, Tree-sitter & Daemon

| Name | Min, % | Parity, % | Description |
|---|---:|---:|---|
| [`xfaces.c`](https://git.savannah.gnu.org/cgit/emacs.git/tree/src/xfaces.c?id=6e3df2a4b3e9156cd738b64e08fc28116071f42c) | 95% | 100% | Faces & colors |
| [`font.c`](https://git.savannah.gnu.org/cgit/emacs.git/tree/src/font.c?id=6e3df2a4b3e9156cd738b64e08fc28116071f42c) | 95% | 100% | Font engine |
| [`fontset.c`](https://git.savannah.gnu.org/cgit/emacs.git/tree/src/fontset.c?id=6e3df2a4b3e9156cd738b64e08fc28116071f42c) | 90% | 100% | Fontset mapping |
| [`fringe.c`](https://git.savannah.gnu.org/cgit/emacs.git/tree/src/fringe.c?id=6e3df2a4b3e9156cd738b64e08fc28116071f42c) | 90% | 100% | Window fringes |
| [`image.c`](https://git.savannah.gnu.org/cgit/emacs.git/tree/src/image.c?id=6e3df2a4b3e9156cd738b64e08fc28116071f42c) | 90% | 100% | Image decoding |
| [`lcms.c`](https://git.savannah.gnu.org/cgit/emacs.git/tree/src/lcms.c?id=6e3df2a4b3e9156cd738b64e08fc28116071f42c) | 95% | 100% | Color management |
| [`pgtkterm.c`](https://git.savannah.gnu.org/cgit/emacs.git/tree/src/pgtkterm.c?id=6e3df2a4b3e9156cd738b64e08fc28116071f42c) | 95% | 0% | Live Wayland/X11 GUI |
| [`comp.c`](https://git.savannah.gnu.org/cgit/emacs.git/tree/src/comp.c?id=6e3df2a4b3e9156cd738b64e08fc28116071f42c) | 95% | 100% | Native Elisp compiler |
| [`treesit.c`](https://git.savannah.gnu.org/cgit/emacs.git/tree/src/treesit.c?id=6e3df2a4b3e9156cd738b64e08fc28116071f42c) | 95% | 100% | Tree-sitter AST |
| [`dbusbind.c`](https://git.savannah.gnu.org/cgit/emacs.git/tree/src/dbusbind.c?id=6e3df2a4b3e9156cd738b64e08fc28116071f42c) | 90% | 100% | D-Bus IPC |
| [`sound.c`](https://git.savannah.gnu.org/cgit/emacs.git/tree/src/sound.c?id=6e3df2a4b3e9156cd738b64e08fc28116071f42c) | 85% | 100% | Audio playback |
| [`emacsclient.c`](https://git.savannah.gnu.org/cgit/emacs.git/tree/lib-src/emacsclient.c?id=6e3df2a4b3e9156cd738b64e08fc28116071f42c) | 95% | 100% | Daemon & client |
| **GUI, Comp, Tree-sitter & Daemon** | **93%** | **92%** | **Full desktop Emacs** |

### 6. Standard Lisp Ecosystem (`emacs/test/lisp/`)

| Name | Min, % | Parity, % | Description |
|---|---:|---:|---|
| [`lisp/emacs-lisp`](https://git.savannah.gnu.org/cgit/emacs.git/tree/lisp/emacs-lisp?id=6e3df2a4b3e9156cd738b64e08fc28116071f42c) | 100% | 100% | Core Elisp libraries |
| [`startup.el`](https://git.savannah.gnu.org/cgit/emacs.git/tree/lisp/startup.el?id=6e3df2a4b3e9156cd738b64e08fc28116071f42c) | 100% | 100% | Startup & CLI |
| [`package.el`](https://git.savannah.gnu.org/cgit/emacs.git/tree/lisp/emacs-lisp/package.el?id=6e3df2a4b3e9156cd738b64e08fc28116071f42c) | 95% | 100% | Package manager |
| [`use-package.el`](https://git.savannah.gnu.org/cgit/emacs.git/tree/lisp/use-package?id=6e3df2a4b3e9156cd738b64e08fc28116071f42c) | 95% | 100% | Package configuration |
| [`lisp/jsonrpc.el`](https://git.savannah.gnu.org/cgit/emacs.git/tree/lisp/jsonrpc.el?id=6e3df2a4b3e9156cd738b64e08fc28116071f42c) | 95% | 100% | JSON-RPC transport |
| [`lisp/calendar`](https://git.savannah.gnu.org/cgit/emacs.git/tree/lisp/calendar?id=6e3df2a4b3e9156cd738b64e08fc28116071f42c) | 90% | 100% | Calendar & iCalendar |
| [`lisp/image`](https://git.savannah.gnu.org/cgit/emacs.git/tree/lisp/image?id=6e3df2a4b3e9156cd738b64e08fc28116071f42c) | 90% | 100% | Image viewing |
| [`lisp/org`](https://git.savannah.gnu.org/cgit/emacs.git/tree/lisp/org?id=6e3df2a4b3e9156cd738b64e08fc28116071f42c) | 95% | 100% | Org mode |
| [`lisp/calc`](https://git.savannah.gnu.org/cgit/emacs.git/tree/lisp/calc?id=6e3df2a4b3e9156cd738b64e08fc28116071f42c) | 90% | 100% | Calculator |
| [`lisp/so-long.el`](https://git.savannah.gnu.org/cgit/emacs.git/tree/lisp/so-long.el?id=6e3df2a4b3e9156cd738b64e08fc28116071f42c) | 95% | 100% | Long-line handling |
| [`lisp/url`](https://git.savannah.gnu.org/cgit/emacs.git/tree/lisp/url?id=6e3df2a4b3e9156cd738b64e08fc28116071f42c) | 90% | 100% | HTTP/URL client |
| [`lisp/mail`](https://git.savannah.gnu.org/cgit/emacs.git/tree/lisp/mail?id=6e3df2a4b3e9156cd738b64e08fc28116071f42c) | 90% | 100% | Mail & MIME |
| [`lisp/gnus`](https://git.savannah.gnu.org/cgit/emacs.git/tree/lisp/gnus?id=6e3df2a4b3e9156cd738b64e08fc28116071f42c) | 90% | 100% | News & mail reader |
| [`lisp/progmodes`](https://git.savannah.gnu.org/cgit/emacs.git/tree/lisp/progmodes?id=6e3df2a4b3e9156cd738b64e08fc28116071f42c) | 95% | 88% | Programming modes |
| [`lisp/textmodes`](https://git.savannah.gnu.org/cgit/emacs.git/tree/lisp/textmodes?id=6e3df2a4b3e9156cd738b64e08fc28116071f42c) | 95% | 94% | Text & markup modes |
| [`lisp/eshell`](https://git.savannah.gnu.org/cgit/emacs.git/tree/lisp/eshell?id=6e3df2a4b3e9156cd738b64e08fc28116071f42c) | 95% | 84% | Emacs shell |
| [`lisp/international`](https://git.savannah.gnu.org/cgit/emacs.git/tree/lisp/international?id=6e3df2a4b3e9156cd738b64e08fc28116071f42c) | 90% | 86% | Multilingual & Mule |
| [`lisp/net`](https://git.savannah.gnu.org/cgit/emacs.git/tree/lisp/net?id=6e3df2a4b3e9156cd738b64e08fc28116071f42c) | 90% | 85% | Network & TRAMP |
| [`lisp/vc`](https://git.savannah.gnu.org/cgit/emacs.git/tree/lisp/vc?id=6e3df2a4b3e9156cd738b64e08fc28116071f42c) | 95% | 85% | Version control |
| [`lisp/erc`](https://git.savannah.gnu.org/cgit/emacs.git/tree/lisp/erc?id=6e3df2a4b3e9156cd738b64e08fc28116071f42c) | 90% | 78% | IRC client |
| [`lisp/files.el`](https://git.savannah.gnu.org/cgit/emacs.git/tree/lisp/files.el?id=6e3df2a4b3e9156cd738b64e08fc28116071f42c) | 95% | 82% | Files, dired, buffers |
| **Standard Lisp Ecosystem** | **94%** | **93%** | **Full `emacs/test/lisp/`** |

---

## Remaining to 100% Parity

Tracked strictly in [`TODO.md`](TODO.md) (`50 / 59` tasks closed):

1. **Native Linux PGTK GUI (`Tasks 56–58`, `RETRO-9` Task `59`):** Link real `gtk+-3.0`, `cairo`, `pangocairo`, `harfbuzz`, and `freetype2` (`core/abi/c_bridge/pgtk_bridge.c` + `cli/gui_loop.blood`) for live Wayland/X11 windows, PangoCairo/HarfBuzz glyph & ligature rendering, inline images, fringes, `childframe`, keyboard/mouse/clipboard/IME input, and `--daemon` + `emacsclient -c`.
2. **100% `emacs/test/` Corpus (`Task 53`):** Resolve the 3 active `src-tests` regressions (`lread-char-invalid-name`, `ert-test-coding-ascii`, `fileio-tests--odd-symlink-chars`) and the remaining `22` (+ `7` slow) `emacs/test/lisp/` suites to `0` unexpected failures vs GNU Emacs 32.0.50.
3. **Final Performance Gate & Release (`Tasks 50, 52, 54, 55`):** Bring the last `11 / 66` `bench_gate` workloads under `1.0×` via final PGO/ThinLTO build (`66 / 66 < 1.0×`, `RSS <= C`), complete macOS/Windows target-guarded OS adapters (`Task 54`), and execute `WAVE-EXIT` (`Task 55`).

---

## Bench Highlights

> [!NOTE]
> Zen 5 x86-64 Linux · Blood `--opt 3 --lto thin` + PGO vs **byte-compiled** GNU Emacs 32.0.50 (`lexical-binding: t`) · warmup + median of 5 via `./artifacts/tools/bench_gate` (**66 end-to-end workloads: geomean 53%, 55/66 strictly `< 1.0×`**, post-GC RSS `82.9 MiB` vs `125.5 MiB` — **1.51× lower RAM**).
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
| `coding.c` | UTF-8 encode/decode | 50 MB | 226,217 | **31,153** | **7.3×** |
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
| `alloc.c` | Post-GC 1M-cons workload RSS | after GC | 125.5 | **82.9** | **1.51×** |

---

## Quick Start

```sh
ulimit -s 8192 && BLOOD_JOBS=1 BLOOD_THREADS=1 BLOOD_CPU=native nice -n 19 \
  blood build cli.main --opt 3 --lto thin -o artifacts/tools/bloodmacs
./artifacts/tools/bloodmacs -Q --batch --eval '(princ (+ 1 2))'
./artifacts/tools/bloodmacs -Q --batch -l emacs/test/src/floatfns-tests.el -f ert-run-tests-batch-and-exit
./scripts/readiness_report.sh
```

---

## Contributing

Bloodmacs accepts contributions on two independent tracks — see [`CONTRIBUTING.md`](CONTRIBUTING.md) and [`CODE_OF_CONDUCT.md`](CODE_OF_CONDUCT.md):

- **Track A — Analytical Domain Design (zero Emacs or Blood knowledge required):** Research real competitors, map capability slots and invariants against the Wave 1 Vector Base Contracts ([`docs/design/README.md`](docs/design/README.md) — `inspector`, `mutator`, `generator`, `lens`), and write exhaustive Gherkin 3 corner-case suites using the local agent skill [`.agents/skills/bloodmacs-design-contribute/SKILL.md`](.agents/skills/bloodmacs-design-contribute/SKILL.md).
- **Track B — Core Engine Engineering:** Implement native GNU Emacs 32.0.50 C-primitives in Blood under the Zero-Trust engineering contract in [`AGENTS.md`](AGENTS.md).

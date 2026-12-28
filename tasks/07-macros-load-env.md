---
id: "07"
title: "Macros, backquote, `macroexp`, `load`/`require`/`autoload`, and `load-history`"
priority: "P0"
status: done
depends_on: ["G06"]
gate_out: "G07"
tz: ["FR-01", "FR-08", "NFR-01", "NFR-03", "NFR-04", "NFR-09", "NFR-10"]
scenarios: ["scenarios/07-macros-load-env.feature"]
contracts: ["docs/contracts/elisp-runtime.md", "docs/contracts/perf.md"]
files: ["core/runtime/macro.blood", "core/runtime/load.blood", "tests/runtime-load"]
---

## Outcome

Macro subsystem (`defmacro`, `macroexpand`, `macroexpand-1`, `macroexpand-all`, backquote, `eval-when-compile`, `declare`) and loader (`load`, `load-file`, `require`, `provide`, `autoload`, `load-path`, `load-suffixes`, `load-prefer-newer`, `load-history`, `eval-after-load`) built over `std.sys.Fs`.

## Architecture & Budgets

- **Stage:** P0.A
- **Oracle C/Elisp sources:** `emacs/src/lread.c; emacs/src/eval.c; emacs/lisp/emacs-lisp/macroexp.el; emacs/lisp/emacs-lisp/backquote.el`
- **Reference ERT tests:** `emacs/test/src/lread-tests.el; emacs/test/lisp/emacs-lisp/macroexp-tests.el; emacs/test/lisp/emacs-lisp/backquote-tests.el`
- **Architecture, data flow, and perf budget:** Macro check is a single bit operation `SymbolCell.flags & SYM_MACRO`; `load` reads the file with one `Fs.read` and feeds a `[u8]` slice into the zero-copy reader; cyclic `require` guard and atomic rollback of `features`/`load-history` on error. Budget (`bench-gate`): `load` + `macroexpand` on a large `.el` file strictly `< 1.0x` vs GNU Emacs C.

## Subtasks

- Bad path: missing file, A->B->A cycle, or mid-file error -> load and require run; then the feature is marked loaded or load-history is corrupted; invariant: error matches the oracle 1:1 with no half-loaded state.
- Bad path: .el/.elc pair with differing mtimes under load-prefer-newer nil/t -> load is called; then the wrong file is loaded or load-path order is broken; invariant: file selection and mtime logic match GNU Emacs 32.0.50 1:1.
- Bad path: recursive defmacro and autoload pointing to a missing/corrupt file -> macroexpand or autoload invocation runs; then hang, stack overflow, or autoload definition corruption occurs; invariant: depth limit/error and autoload preservation match the oracle 1:1.
- Bad path: bench-gate loading and macro-expanding real files in emacs/lisp/emacs-lisp/ -> runtime is compared against GNU Emacs C; then Blood is >= 1.0x vs C; invariant: load and macroexpand are strictly < 1.0x vs C.
- Retro: RETRO-3 after the 06-07 pair: profile primitives, `load`, and `macroexpand` against C and eliminate all unnecessary allocations.
- Happy path: Macros, backquote, `load`/`require`/`autoload`, and `load-history` match the oracle and run faster than C.

## Exit gate

G07: `lread`/`macroexp`/`backquote` tests are green, `bench-gate` exits 0, RETRO-3 (06-07), review, and 2 clean passes.

## Verification evidence


- `blood check && blood lint runtime/ tests/ scripts/bench_gate/` | `ok: check`, `ok: 0 lint findings` (2 consecutive clean passes) | workspace P0.A runtime + bench_gate
- `blood test` | `81/81 passed, 0 failed` (`tests/runtime-load` bad paths, parallel `cl-letf`, unique macro `SubrId`s `500..=525` & load `526..=541`, `file-missing`/`file-error`, atomic rollback + deferred `eval-after-load`, `autoload` 1:1 parity, `-*- lexical-binding -*-`, `stat` symlinks, unmodified `emacs/lisp/emacs-lisp/range.el`) | pure Elisp + Fs tests (bytecode `.elc` loader is Task 09)
- `blood build bench_gate.main --opt 3 --lto thin -o artifacts/tools/bench_gate && ./artifacts/tools/bench_gate` | `GATE: PASS` all 27/27 workloads vs byte-compiled Emacs 32.0.50: `macroexpand_all_1k = 513–517 ns/op` (`21%`, `4.6x`), `load_range_el_50 = 36 us/load` (`11%`, `8.8x`), `puthash_100k = 83–84%`, `eval_rss = 3.7 MiB`, `post_gc_rss = 28.1 MiB vs 108.0 MiB` (`3.8x`); `--planted-slow` exits `2` | Zen 5 Linux single-threaded median of 5
- `blood profile bench_gate.main --prove && blood profile bench_gate.main --alloc --runs 1 --warmup 0` | RETRO-3 (06–07): `305 proved, 35 checked (100.0% loop-proved)`, `IPC = 4.02`, static alloc relocs `copy=0` on all 15 sites | native x86-64 profile
- Independent RDD Review (`d15ed3bb`) | `VERDICT: ACCEPT` after fixing all 7 findings (5 blockers + 2 moderates) | read-only oracle-verified audit
- ulimit -s 8192 && blood check && blood lint && blood test && ./artifacts/tools/bench_gate (+ --planted-slow) + blood profile --prove/--alloc | 81/81 tests pass, 0 lint, macros/backquote/load/require/autoload 1:1 parity, 27/27 bench-gate PASS vs byte-compiled Emacs 32 (macroexpand_all 21%/4.6x, load range.el 11%/8.8x, puthash 83%, eval RSS 3.7MiB, total RSS 28.1MiB vs 108MiB), planted-slow exit 2, RETRO-3 100% loop-proved IPC 4.02 copy=0, review d15ed3bb ACCEPT + 2 clean passes | single-host Zen 5 x86_64 Linux, pure Elisp + Fs (bytecode .elc in Task 09)

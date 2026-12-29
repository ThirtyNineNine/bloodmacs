---
name: bloodmacs-task-loop
description: "Complete Bloodmacs task execution playbook for OMP / GLM-5.4: Blood 0.0.22 anti-Rust-ism syntax & BIR traps, live SubrId/Vm/HostState API map, canonical .bdmp dump, Frozen Judge + bench_gate + todo.py strict closure loop, and active Task 16 handoff. Read FIRST before continuing any Bloodmacs task."
---

# Bloodmacs Task Execution Playbook (OMP / GLM-5.4 Ready)

Use this skill whenever starting, continuing, building, testing, or closing any task in `/home/veschin/work/bloodmacs` (`TODO.md`, `tasks/*.md`).

---

## 1. Blood 0.0.22 Anti-Rust-ism & BIR Lowering Traps (READ BEFORE WRITING A LINE)

Models trained on Rust repeatedly hit these exact compiler/BIR errors in Blood 0.0.22. Follow every rule literally:

1. **NO `let mut` — EVER:**
   - Every local variable in Blood 0.0.22 is mutable by default.
   - WRONG: `let mut i: u64 = 0`
   - RIGHT: `let i: u64 = 0`
2. **ALWAYS pass `mut` at call sites for `mut` parameters** (except method receivers):
   - Method call on receiver: `vm.alloc_cons(a, b)` (NO `mut` before `vm.`)
   - Free / module function taking `mut vm`: `core.host.ensure_host(mut vm)`, `runtime.obarray.register_subr(mut vm, "foo", 1450)`
   - WRONG: `core.host.ensure_host(vm)` -> compile error!
3. **NEVER move `str`/`Vec` out of a borrowed struct or slice:**
   - WRONG: `let u = vm.host[0].user_name` or `let s = vm.strings[i]`
   - RIGHT: `let u = vm.host[0].user_name.clone()` or index scalar/fields directly (`vm.strings[i].multibyte`, `vm.strings[i].bytes.len()`).
   - Convert `view str` / `view Vec<T>` to owned via `.to_owned()`.
   - NEVER `let x = slice[i]` on non-`Copy` structs (`VecLikeData`, `RawStr`, `HashTableData`, `Buffer`) — deep-clones the whole struct & inner `Vec`s (~3,600x slowdown!).
4. **BIR `BorrowedDef` trap on chained indexing into nested structs:**
   - Calling a method like `.to_u64()` inside an array index before accessing a nested struct field (`vm.host[0].buffers.bufs[cur.to_u64()].gap.multibyte`) is REFUSED by the BIR lowering pass (`BorrowedDef`)!
   - RIGHT: always bind the index first:
     ```blood
     let ci = cur.to_u64()
     let buf_mb = vm.host[0].buffers.bufs[ci].gap.multibyte
     ```
5. **Leading-dot enums & match arms:**
   - Put a trailing comma `,` after EVERY `match` arm (including block arms `{ ... },`).
   - Annotate leading-dot `Option`/`Result` types explicitly:
     ```blood
     let opt: Option<u64> = match expr {
         .Some(v) => .Some(v),
         .None => .None,
     }
     ```
6. **Zero Rust-isms for functions, casts, strings & effects (caught live on GLM-5.4):**
   - **Visibility is mandatory on every function:** ALWAYS write `priv fn` or `pub fn` — NEVER bare `fn foo(...)`!
   - **NO `as` casts — EVER:** use `.to_i64()`, `.to_u64()`, `.to_u32()`, `.to_u8()`, `.to_i32()`, `.to_f64()`. Slice/Vec indices are `u64` (NEVER `u32`).
   - **NO module-level `needs { ... }`:** attach `needs { std.sys.Fs, ... }` ONLY to function signatures (`priv fn f(...) -> T needs { std.sys.Fs }`).
   - **NEVER index `str` directly (`s[i]`):** convert to byte slice first (`let bs: [u8] = s`, then `bs[i]`).
   - **Parameter types are borrowed by default:** write `s: str` and `bs: [u8]` in function signatures (NOT `view str`).
7. **Bitwise NOT, char literals, strings, and lint rules:**
   - Bitwise NOT: `x ^ std.u64.MAX`, `x ^ 0xFFFFFFFFu32` (Blood rejects `!u64` / `!u32`).
   - Char literals need a typed slot: `let c: u8 = 'A'` (NEVER untyped `'A'` in comparisons without `u8` context).
   - String interpolation uses `${expr}` — escape literal `$` as `$$` or use raw strings `r"..."`.
   - NEVER write `let _ = (mut_param, ...)`.
   - Guard integer division/mod by `0` and bit shifts `>= 64`.
   - `std.sys.Fs.stat` is POSIX `lstat` (does NOT follow symlinks). Follow symlinks explicitly via `std.sys.Fs.resolve` when POSIX `stat` semantics are required.
8. **`Vm.new(16)` MUST remain 0-alloc:**
   - Every `register(mut vm: runtime.gc.Vm)` function MUST call ONLY `runtime.obarray.register_subr(mut vm, name, sid)` — ZERO heap allocations (`alloc_cons`, `alloc_bytes`, `intern_str`, etc.).
   - All session variables / plists / `defvar` initializations belong strictly in `core/host.blood:init_session_vars(mut vm)`.
9. **Hot-path performance guards:**
   - Never return large non-`Copy` `Result<u64, HeapError>` from tight dispatch loops; return `@derive(Copy)` `runtime.control.Control`.
   - Guard rare runtime features with 1-byte booleans on `Vm` (like `vm.signal_dirty`, `vm.has_sympos`) so common `eval`/`bytecode` paths pay 0 extra cost.

---

## 2. Live Bloodmacs Engine Map (`core/`)

### SubrId Allocation Map (`core/host.blood`)
Every `DEFUN` has a unique `u16` `SubrId` registered in `register_core_host_subrs(mut vm)` and dispatched in `dispatch_host_subr(mut vm, sid, arg_base, arg_len)`:

| SubrId Range | Module | Owns |
|---|---|---|
| `0..=599` | `core/runtime/` | Hot core Elisp (`eval`, `data`, `fns`, `alloc`, `lread`, `print`, `floatfns`, `chartab`, `character`, `doc`, `profiler`) |
| `600..=799` | `core/host_editor.blood` | Core buffer/edit/search/regex/syntax/overlay/undo primitives |
| `800..=999` | `core/host_os.blood` | `fileio`, `process`, `coding`, `charset`, `timefns`, `callproc`, `sysdep`, `lread`/`doc` OS hooks |
| `1000..=1199` | `core/host_ui.blood` | `window`, `frame`, `keymap`, `keyboard`, `minibuf`, `dispnew`, `xdisp`, `term`, `callint` |
| `1200..=1299` | `core/host_libs.blood` | `json`, `xml`, `sqlite`, `decompress`, `gnutls`, `emacs-module`, `ccl`, `bidi` |
| `1300..=1349` | `core/host_editor_buf.blood` | Extended `buffer`/`marker`/`overlay`/`undo` (`1300..=1331` used; `1329..=1331` are special forms in `subr_data.blood`!) |
| `1350..=1399` | `core/host_editor_edit.blood` | Extended `editfns`/`textprop`/`casefiddle`/`category`/`composite` (`1350..=1395` used) |
| `1400..=1449` | `core/host_editor_search.blood` | Extended `search`/`regex`/`syntax` (`1400..=1411` used; `1412..=1449` free) |
| `1450..=1999` | **FREE** (Task 17+) | Allocate cleanly by module block (`1450..=1649` Task 17 OS/Coding/Formats; `1650..=1999` Wave 2 TUI & Wave 3 UI) |

### Essential Engine Helpers (Never Guess Names)
- **Values (`runtime.value`):** `V_NIL`, `V_T`, `V_UNBOUND`, `mk_fix(i64)`, `as_fix(u64)`, `is_fix(u64)`, `is_cons(u64)`, `is_sym(u64)`, `is_str(u64)`, `is_veclike(u64)`, `is_float(u64)`, `as_idx(u64)`, `as_cons_idx(u64)`.
- **Symbols (`runtime.symbol`):** `SYM_ERROR`, `SYM_FILE_ERROR`, `SYM_FILE_MISSING`, `SYM_WRONG_TYPE_ARGUMENT`, `SYM_ARGS_OUT_OF_RANGE`, `SYM_BUFFER_READ_ONLY`, `SYM_VOID_FUNCTION`, `SYM_VOID_VARIABLE`, `SYM_SPECIAL`, `SYM_BOUND`, `SYM_FBOUND`, `SYM_MACRO`, `SYM_UNIBYTE`.
- **Control (`runtime.control`):** `Control.Ok(u64)`, `Control.Signal { sym: u32, data: u64 }`, `Control.Throw { tag: u64, val: u64 }`, `Control.Quit`, `Control.Exit(u8)`, `sig_of_heap_err(he)`.
- **Obarray (`runtime.obarray`):** `register_subr(mut vm, name, sid)`, `intern_str(mut vm, name)`, `intern_soft_str(vm, name) -> Option<u64>`, `symbol_value(vm, sym) -> Result<u64, HeapError>`, `set_sym(mut vm, sym, val)`.
- **Host helpers (`core.host`):** `ensure_host(mut vm)`, `extract_str(vm, v) -> Option<str>`, `alloc_str_ctrl(mut vm, s) -> Control`, `wrong_arity() -> Control`, `wrong_type(v) -> Control`, `bool_val(b) -> u64`.
- **GC allocations on `vm`:** `vm.alloc_cons(car, cdr)`, `vm.alloc_bytes(bs, multibyte)`, `vm.alloc_float(f)`, `vm.alloc_veclike(data)`, `vm.car_fast(c)`, `vm.cdr_fast(c)`.
- **Important:** When adding ANY new Lisp-value-holding field to `HostState` (`core/host.blood`), you MUST also trace it in `core/host.blood:gc_mark_host` so GC never collects live Lisp objects!

---

## 3. Canonical Commands (Copy-Paste Runbook)

### A. Two-Tier Build (`--dev` 2s inner loop + `--opt 3 --lto thin` gate) & `bloodmacs.bdmp`
NEVER run parallel `blood` builds! Always run strictly one build at a time at lowest priority (`nice -n 19`):
```sh
# 1. Fast inner dev loop (~2s incremental) + single targeted ERT test (< 0.3s):
ulimit -s 8192 && BLOOD_JOBS=1 BLOOD_THREADS=1 BLOOD_CPU=native nice -n 19 \
  blood build cli.main --dev -o artifacts/tools/bloodmacs-dev

# 2. Release gate build (4 threads, sequential single-build, lowest priority):
ulimit -s 8192 && BLOOD_JOBS=4 BLOOD_THREADS=4 BLOOD_CPU=native nice -n 19 \
  blood build cli.main --opt 3 --lto thin -o artifacts/tools/bloodmacs
```
Regenerate `artifacts/tools/bloodmacs.bdmp` using unmodified `emacs/lisp/loadup.el` (`108/108` byte-compiled `.elc` files, `~9.8 MiB`), expand `emacs/lisp/subdirs.el` (`25` `load-path` dirs), and restore `load-suffixes` to `(".so" ".elc" ".el")` so dynamic modules and runtime autoloads work 1:1 with GNU Emacs 32:
```sh
BLOODMACS_NO_DUMP=1 ./artifacts/tools/bloodmacs --batch -L emacs/lisp \
  --eval '(setq dump-mode "pbootstrap" invocation-directory "artifacts/tools/" load-suffixes (list ".elc" ".el"))' \
  -l emacs/lisp/loadup.el && \
./artifacts/tools/bloodmacs --batch --dump-file artifacts/tools/bootstrap-emacs.pdmp \
  --eval '(progn (setq load-suffixes (list ".so" ".elc" ".el") load-path (list (expand-file-name "emacs/lisp"))) (let ((default-directory (expand-file-name "emacs/lisp/"))) (load "./subdirs.el" t t t)))' \
  --dump-out artifacts/tools/bloodmacs.bdmp && \
rm -f artifacts/tools/bootstrap-emacs.pdmp
```
> Verify `bloodmacs.bdmp <= 20 MiB` (`ls -lh artifacts/tools/bloodmacs.bdmp`).

### B. Frozen Judge, Inventory & Single-Suite Diagnosis
```sh
# Check remaining missing DEFUNs / DEFVARs for task NN:
python3 scripts/defun_diff.py --task NN --list-missing

# Verify frozen judge scripts were never altered (MUST PASS):
python3 scripts/judge.py verify-freeze

# Run task NN judge (non-strict for diagnosis, --strict for gate closure):
python3 scripts/judge.py run --task NN
python3 scripts/judge.py run --task NN --strict

# Run a single ERT suite or single test directly (fast iteration):
./artifacts/tools/bloodmacs --batch -L emacs/lisp -L emacs/test -l ert \
  -l emacs/test/src/editfns-tests.el --eval '(ert-run-tests-batch-and-exit)'

# Compare exact expected behavior against read-only GNU Emacs 32.0.50 oracle:
./artifacts/oracle/install/bin/emacs -Q --batch --eval '(prin1 ...)'

# Full machine-extracted engine & UI parity audit (ONLY valid source of overall parity % — NEVER invent "80%"!):
python3 scripts/engine_parity_audit.py --details
python3 scripts/engine_parity_audit.py --with-live

# Full src-tests parity report (source of truth for README.md & RETRO):
./scripts/parity_report.sh
```

### C. Core Blood Tests, Lint & Honest `bench_gate`
```sh
# Core Blood unit/integration tests + lint:
ulimit -s 8192 && BLOOD_JOBS=4 BLOOD_THREADS=4 BLOOD_CPU=native nice -n 19 blood test core
ulimit -s 8192 && BLOOD_JOBS=4 BLOOD_THREADS=4 BLOOD_CPU=native nice -n 19 blood lint

# Rebuild and run honest end-to-end bench_gate (BOTH commands required):
ulimit -s 8192 && BLOOD_JOBS=4 BLOOD_THREADS=4 BLOOD_CPU=native nice -n 19 \
  blood build bench_gate.main --opt 3 --lto thin -o artifacts/tools/bench_gate
BLOOD_THREADS=1 nice -n 19 ./artifacts/tools/bench_gate                  # MUST exit 0 (<= 0.80x geomean, RSS <= C)
BLOOD_THREADS=1 nice -n 19 ./artifacts/tools/bench_gate --planted-slow   # MUST exit 2
```

### D. Tracker (`todo.py`) & Git Closure Loop
```sh
TODO="python3 /home/veschin/.gemini/config/skills/rdd/scripts/todo.py --root /home/veschin/work/bloodmacs"

$TODO status
$TODO validate
$TODO audit-links

# Track new files immediately (zero untracked ?? files!):
git add -N path/to/new_file.blood

# Before closing task NN:
# 1. Update tasks/NN-*.md `files:` and `## Verification evidence` with observed command outputs.
# 2. Record 2 distinct clean passes (check code + whole-class sweep + re-run tests):
$TODO pass NN "clean: pass1 — <summary of what was verified>"
$TODO pass NN "clean: pass2 — <distinct second check, e.g. regressions + bench_gate + lint>"
# 3. Run independent adversarial 6-point Zero-Trust review (separate fresh reviewer / subagent):
#    (1) Live link into ./artifacts/tools/bloodmacs, (2) Real oracle tests 100% PASS,
#    (3) Honest bench_gate <= 0.80x & RSS <= C, (4) 100% requirements & bad paths,
#    (5) todo.py validate = 0 & audit-links = 0 & verify-freeze PASS, (6) Whole-class sweep.
$TODO review NN "accept: <independent reviewer verdict + evidence>"
# 4. Close task (auto-runs task verify: commands + validate; 3 pipe-separated fields):
$TODO done NN "<command> | <observed result> | <limits>"
# 5. Commit with exact author, merge --no-ff into main, push origin:
git add -A && git commit --author="Oleg Veschin <veschindev@gmail.com>" -m "task NN: <title>"
git checkout main && git merge --no-ff task/NN-... -m "Merge task NN: <title>"
git push origin main
```

---

## 4. Active Handoff Snapshot: Task `16` (`Core Editor & Search 100%`)

Current git branch: `task/16-core-editor-search-parity` (Task `16` is `active`).

### Already Done in Wave 1 (DO NOT redo or break)
- **DEFUNs: `239 / 239` live (`100%`, `missing=0`)** across `core/host_editor.blood`, `core/host_editor_buf.blood`, `core/host_editor_edit.blood`, `core/host_editor_search.blood`.
- Build passes cleanly (`--opt 3 --lto thin`), `.bdmp` builds cleanly (`108/108` `loadup.el`).
- **`search-tests.el`: PASS (100%)**.
- **`regex-emacs-tests.el`: 38 / 39 PASS** (only `regexp-memoization-works` left).
- **`buffer-tests.el`: 384 / 409 PASS** when `find-func` is loaded (only 24 failures left).
- **`textprop-tests.el`: 3 / 4 PASS** (only `textprop-tests-format` left).

### Exact Remaining Root Causes for Task 16 Wave 2 (`9/9` PASS, `0 unexpected`)

Fix these **8 root causes** (they account for all remaining failures across all 8 suites):

1. **`core/host_os.blood: insert-file-contents` (`~107` failures across `syntax-tests.el`, `buffer-tests.el`, `undo-tests.el`!):**
   - When `VISIT` arg is non-nil, GNU Emacs `fileio.c` sets buffer-local `buffer-file-name` to `filename` (and `buf_file_names`) BEFORE signaling `file-missing` on nonexistent files and on existing files (`files.el:2843-2860` calls `(file-truename buffer-file-name)` right after!). Right now `buffer-file-name` stays `nil`, causing `(substring nil 0 1)` -> `wrong-type-argument` in `find-file`.
   - Also implement real `recent-auto-save-p` (`fileio.c`) — unblocks `undo-tests.el`.
2. **`core/runtime/bytecode.blood` (whole-class Marker bug — unblocks `pp.el` and real `emacs/lisp/emacs-lisp/ert.el`!):**
   - Bytecode numeric/comparison opcodes (`eqlsign`, `lss`, `gtr`, `leq`, `geq`, `plus`, `diff`, `mult`, `quo`, `rem`, `add1`, `sub1`, `negate`, `max`, `min`) fail with `wrong-type-argument #<marker ...>` in their slow path instead of coercing markers to their position like the interpreter (`pp.el:183` `(< (point) end)` where `end` is a marker!).
3. **`core/host_ui.blood` + `core/host.blood` + `cli/main.blood` (unblocks real `ert.el`, `marker-tests.el`, `undo-tests.el`, `editfns-tests.el`!):**
   - Implement real C primitives: `current-window-configuration`, `set-window-configuration`, `window-parameter`, `set-window-parameter`, `window-minibuffer-p` (`window.c`), `command-remapping` (`keymap.c`).
   - Fix `call-interactively` to resolve `autoload` functions (e.g. `dabbrev-expand` in `editfns-tests--before/after-change-functions`).
   - Remove the temporary `ERT_BOOTSTRAP` embedded-Elisp shim in `cli/main.blood` so `-l ert` loads unmodified `emacs/lisp/emacs-lisp/ert.el` directly (which also loads `find-func` and defines `find-function-regexp-alist` for `buffer-tests.el`!).
4. **`core/host_os.blood: float-time` precision (`1/1` remaining `regex-emacs-tests.el` -> `39/39` PASS!):**
   - `float-time` currently returns ~0.1s resolution (`1798320626.7`), so `regexp-memoization-works` measures `0.0` for both runs. Return sub-microsecond precision from wall/monotonic clock.
5. **`core/runtime/format.blood` (`9` `editfns-tests.el` + `1/1` remaining `textprop-tests.el` = `10` tests!):**
   - Preserve text properties on format string and `%s` args (`format-properties`, `textprop-tests-format`, `editfns-tests--format-composition-property` — deep-copy `composition` prop value so two occurrences are not `eq`).
   - Implement `%b`/`%B` binary conversions for zero, floats, fixnums, bignums (`format-binary-*`).
   - Fix `read-large-integer`, `format-with-field` error text `"Not enough arguments for format string"`, `format-bignum` negative `#` hex (`-0x...`), and `editfns-tests-styled-print`.
6. **`core/host_editor.blood` + `core/host_os.blood` (`casefiddle-tests.el` 7 remaining tests):**
   - Wire `subr_case_op` (`732..=735` & region variants) to `editor.casefiddle.{case_char_with_flags, casify_bytes_ctx}` (Unicode special casing, Greek final sigma, `case-symbols-as-words`, raw bytes `0x3FFF80..0x3FFFFF`, and modifier-bit characters like `0x0FC000FF` in `casefiddle-allflags`).
   - Wire `standard-case-table` -> `populate_unicode_case_table` with proper `up`/`down`/`canon`/`eqv` extra slots, and support `uppercase`/`lowercase`/`titlecase`/`special-*` in `get-char-code-property` (`core/host_os.blood`).
7. **`core/runtime/gc.blood` + `core/host_editor.blood` + `core/host_editor_buf.blood` (`buffer-tests.el` remaining 18 non-`find-file` tests):**
   - `Vm.equal` (and `equal-including-properties`) in `gc.blood`: structural `.Overlay` equality (7 `overlays-equal-1-*` tests).
   - `overlay-modification-hooks*` (3 tests), `overlays-indirect-*` (2 tests), `test-overlay-multibyte-transition-1/2` (2 tests), `buffer-multibyte-overlong-sequences` (1 test), `inhibit-buffer-hooks*` (2 tests), `test-labeled-narrowing` (1 test).
8. **`core/host_editor.blood` + `core/host_editor_edit.blood` (`editfns-tests.el` & `undo-tests.el` remaining tests):**
   - `propertize` even-arg error -> `wrong-number-of-arguments` (not generic `error`).
   - `transpose-regions` (`car` on `t` when `buffer-undo-list` is `t`!).
   - `replace-region-contents` `inherit` text-property edge case (`editfns-tests--replace-region-with-inherit`).
   - `field-beginning` / `field-end` / `constrain-to-field` (`find-fields`).
   - `delete-region` undo marker recording (`delete-region-undo-markers-1/2`) & `before-change-functions`/`after-change-functions` firing.
   - Any remaining `undo-tests.el` edge cases after `recent-auto-save-p`, `window-parameter`, and `insert-file-contents` are fixed.

### After Closing Task 16
- Run `tasks/17-core-os-coding-formats-parity.md` (`142` missing DEFUNs across `19` C-files, `14` test suites).
- Then mandatory blocking `tasks/18-retro-core-os.md` (`RETRO-2`), `tasks/19-core-lisp-ert.md` (`1,161` ERT), `tasks/20-wave-exit-core.md` (`Core Checkpoint WAVE-EXIT`), then Wave 2 TUI (`21..25`) and Wave 3 UI (`26..30`).

# Bloodmacs Performance Profiling & Interactive TUI Parity Audit

**Date:** 2026-12-29  
**Targets:** `./artifacts/tools/bloodmacs` + `./artifacts/tools/bloodmacs.bdmp` vs `./artifacts/oracle/install/bin/emacs` (GNU Emacs 32.0.50)  
**Host:** Linux x86_64 (`amd-f26m68`, 8 CPUs), `blood 0.0.22 (#22a8a91f)`, `TERM=xterm-256color`, `120x35` tmux PTY  
**Infrastructure added:**
- `.agents/skills/bloodmacs-profile/` (`scout-env.py`, `profile-workflow.py`, `profile-elisp.py`)
- `.agents/skills/bloodmacs-debug/` (`tui-smoke-suite.py`, `capture-tui.py`, `trace-run.py`)

---

## 1. Executive Summary

While Bloodmacs beats C Emacs on tight microbenchmarks in `bench_gate` (e.g., `cons_walk_1M` 12%, `search_fwd_10mb` 10%, `re_search_10mb` 24%, `eval_defun_call_1k` 20%), **real user workflows (`bdoom`, cold spawns, macroexpand, byte-compile, `bdoom run -nw`) suffer from severe, previously unmeasured runtime allocation bugs and an incomplete TUI/GUI redisplay + command-loop pipeline**:

1. **14.96 GiB heap churn in a 130 ms `bdoom version` run (`core/runtime/reader.blood:1457`):** `read_from_bytes_pos_opts` pre-allocates `Vec<ReadFrame>` up to `16,384 * 24B = 384 KiB` on every single `(read ...)` call regardless of expression size.
2. **116.8 MiB / 900,550 heap allocations on EVERY cold start (`core/runtime/gc.blood:1698-1699` + unbaked `.bdmp`):** `Vm.equal` allocates two `Vec`s per call (`450,275x` during `post_init_expr`'s O(N^2) `coding-system-alist` loop because `bloodmacs--dump-post-inited` is `nil` in `bloodmacs.bdmp`).
3. **173.8 MiB wasted in `BcCache.new()` (`core/runtime/bytecode.blood:12832`):** `exec_bytecode` allocates and discards a fresh `192 KiB` `BcCache` (three `64 KiB` hash tables + 128 frames) on every top-level `.elc` `(byte-code ...)` form (`890x` in `doom version`, `352x` in `byte-compile-file seq.el`).
4. **Fake AOT `native-comp` overhead (`core/compiler/native_comp.blood`):** `(native-comp-available-p)` returns `t`, causing `bdoom sync` / `sync -u` to run GNU Emacs `comp.el` over Elisp packages to emit interpreted LIMPLE `.eln` (`BMELN001`) instead of native x86-64 machine code — paying compile latency without native speedup.
5. **Broken `bdoom run -nw` (4/10 vs Oracle 9/10 on warmed-Emacs TUI smoke suite):**
   - `cli/nw_loop.blood:528` (`render_vm_frame`) passes raw unstyled buffer bytes to `ui.redisplay.layout_text_into_desired` (`core/ui/redisplay.blood:448`), ignoring `display` properties (17 runs in `*doom*` -> zero centering, missing `SPC f r` shortcut hints), `face` properties (19 runs -> monochrome `rich_sgr=1` vs Oracle's `71` / system Emacs `31`), overlays, `invisible`, `window-margins`, and `menu-bar-mode`. (`cli/gui_loop.blood:838,913` overlays `face`/`font-lock-face`/image-only `display` via `apply_window_faces_and_images`, but still lacks non-image `display`, overlays, `invisible`, `window-margins`, `menu-bar-mode`, and box drawing.)
   - `cli/nw_loop.blood` and `cli/gui_loop.blood` have `0` calls to `pre-command-hook`, `post-command-hook`, or `tty-run-terminal-initialization`, and `nw_loop.blood:430` falls back to hardcoded `(Emacs)` mode-line when `format-mode-line` returns empty.
   - Pressing `RET` on `*doom*` dashboard buttons errors with `peculiar error: "No search pattern"`; `SPC` binds to `evil-forward-char` instead of Doom leader.
   - Startup blocks for `4.3–7.9 s` before first frame due to synchronous `straight` package rebuilds (`10` child `bloodmacs` + `10` `git` + `makeinfo`/`install-info`).
6. **Silent failure in `bdoom doctor`:** finishes in `228.6 ms` only because Doom loading fails early with `! Attempt to load DOOM failed (:all)`.

---

## 2. Measured Performance Profile (Bloodmacs vs GNU Emacs 32.0.50)

All measurements taken sequentially with `nice -n 19` using `bloodmacs-profile` scripts.

| Workflow | Bloodmacs (ms) | Oracle Emacs 32 (ms) | Ratio (BM/Emacs) | BM Insns / Emacs Insns | BM Heap Allocs / Bytes | Regime / Primary Bottleneck |
|---|---:|---:|---:|---|---|---|
| `cold-eval` (`--batch --eval '(+ 1 2)'`, ABBA 6+1w) | 20.04 | 16.20 | **1.24x** | 502.2M / 148.2M (3.39x) | 985.9K / 144.3 MiB | `ALLOCATOR_BOUND`: `Vm.equal` (900.5K allocs, 116.8 MiB) + `post_inited=nil` |
| `el-macroexpand` (300x `cl-loop`, ABBA 6+1w) | 28.14 | 24.09 | **1.17x** | 656.1M / 273.7M (2.40x) | 1.02M / **2,075.4 MiB** | `ALLOCATOR_BOUND`: `reader.blood:1457` (1,905.6 MiB in 7,634 calls) |
| `el-bytecomp` (`seq.el`, ABBA 6+1w) | 61.46 | 44.11 | **1.39x** | 1,079.9M / 516.8M (2.09x) | 1.22M / **11,528.0 MiB** | `FRONTEND_BOUND`: `reader.blood:1457` (11,249.4 MiB in 40,020 calls) + `BcCache.new` (68.8 MiB) |
| `doom-version` (`EMACS=... bin/doom version`, med of 3) | 131.18 | 76.85 | **1.71x** | 2,204M / n/a | 1.48M / **15,397.2 MiB** | `FRONTEND_BOUND`: `reader.blood:1457` (**14,957.3 MiB** in 55,369 calls) + `BcCache.new` (**173.8 MiB** in 890 calls) |
| `doom-cli-lib` (`early-init.el` + `doom-cli.el`, Elisp timed) | 83.77 | 58.18 | **1.44x** | n/a | 0 GCs / 2 GCs | `early-init.el` 70.6 ms vs 29.3 ms (2.41x); `lisp/doom` 9.5 ms vs 4.1 ms (2.32x) |
| `doom-boot-nw` (tmux 120x35 first render, with `strace`) | 7,915.73 | 523.94 | **15.11x** | n/a | 30 execve / 2 execve | `SUBPROCESS_BOUND`: 10 child `bloodmacs` + 10 `git` + 2 `makeinfo` (`straight` rebuilds in `config.el`) |
| `doom-boot-nw` (tmux 120x35 first render, no `strace`) | 4,323.62 | 211.04 | **20.49x** | n/a | n/a | Synchronous `straight` rebuilds + slow `.el` loading before `nw_loop` |
| `native-compile` single file (`seq.el -> .eln`, `-Q`) | 209.3 (260.8 wall) | 487.4 (528.7 wall) | 0.43x | n/a | 99.4 KB `.eln` (LIMPLE IR) | Faster than `libgccjit` on single file, but output is interpreted LIMPLE (`BMELN001`), NOT machine code |
| `doom-doctor` (`EMACS=... bin/doom doctor`) | 228.57 *(INVALID)* | 3,581.22 *(errored)* | n/a | n/a | 8 execve / 12 execve | Bloodmacs failed early: `! Attempt to load DOOM failed (:all)` |

### Top Runtime Allocation Hotspots (from `blood profile --alloc`)

| Rank | Source Site | Measured Churn | Root Cause |
|---:|---|---|---|
| 1 | `core/runtime/reader.blood:1457` (`read_from_bytes_pos_opts`) | **14,957.3 MiB** (`55,369x`) in `doom version`; **11,249.4 MiB** (`40,020x`) in `bytecomp` | `init_fc = min((n - start) >> 1, 16384)` allocates up to `384 KiB` of `ReadFrame` per `(read ...)` call on large buffers/files instead of starting at `32..64` (or reusing a scratch `Vec` on `Vm`). |
| 2 | `core/runtime/gc.blood:1698-1699` (`Vm.equal`) | **116.8 MiB** (`900,550x`) on every cold start (`(+ 1 2)`) | Allocates `sa`/`sb: Vec.with_capacity(16)` unconditionally on every `Vm.equal` call — even for flat strings/symbols/numbers — amplified by `post_init_expr`'s O(N^2) `coding-system-alist` loop because `bloodmacs--dump-post-inited` is `nil` in `bloodmacs.bdmp`. |
| 3 | `core/runtime/bytecode.blood:2870-2877` via `:12832` (`exec_bytecode`) | **173.8 MiB** (`890x`) in `doom version`; **68.8 MiB** (`352x`) in `bytecomp` | `exec_bytecode` calls `BcCache.new()` (`3 x 64 KiB` hash tables + 128 frames) and frees it on every top-level `.elc` `(byte-code ...)` instead of borrowing from `vm.bc_caches` via `pop_bc_cache`. |
| 4 | `bootstrap/dump.blood:1207,1270,1773,1301` (`load_seg_*`) | **14.4 MiB** (`~55,000x`) on every startup | Per-string (`37,891x`) and per-veclike (`15,630x`) heap `Vec` allocations during `.bdmp` deserialization instead of arena/contiguous slab backing. |
| 5 | `bench_gate` remaining >100% workloads | `mvp1_cold_start` 140%, `mvp1_ert_floatfns_29` 114%, `overlay_in_50k` 107%, `macroexpand_all_1k` 106% | Directly driven by #1, #2, and #3 above. |

### `bdoom sync` and `bdoom sync -u` Bottleneck Analysis

Both `bdoom sync` and `bdoom sync -u` execute Doom's CLI (`~/.config/emacs/bin/doom`), which:
1. Runs uncompiled `.el` CLI libraries (`early-init.el`, `doom.el`, `doom-cli.el`, `straight.el`) — directly hit by `reader.blood:1457` (multi-GB `ReadFrame` churn) and `BcCache.new()` (192 KiB/top-level form).
2. Spawns hundreds of child `bloodmacs -Q --batch` subprocesses (one per package for `straight` byte-compilation and autoloads) — every spawn pays the full `20.0 ms` + `985K` allocs penalty from `Vm.equal` + unbaked `bloodmacs--dump-post-inited`.
3. Triggers `native-compile-async` / `comp.el` because `(native-comp-available-p)` returns `t` (`core/host_ui_comp.blood:51`), spending minutes running `comp.el` LIMPLE passes on large files (e.g., `ja-dic.el`) to produce interpreted `BMELN001` files that yield zero native speedup at runtime.

---

## 3. Warmed-Emacs Differential TUI Smoke Suite Results

Executed via `python3 .agents/skills/bloodmacs-debug/scripts/tui-smoke-suite.py --mode all --table --wait-doom 15`.

### Vanilla (`-Q -nw`, 120x35 tmux PTY) — Oracle 9/9 vs Bloodmacs 7/9

| Scenario | Oracle Emacs 32 | Bloodmacs | Observed Bloodmacs Detail |
|---|---|---|---|
| `boot_and_open_file` | PASS | PASS | `boot_ms=104.42`, file text visible |
| `mode_line_real` | PASS | PASS | `-U::---  F1    sample.txt   All L1     (Text) --%-` |
| `ansi_sgr_present` | PASS | **FAIL** | `rich_sgr=1, unique_sgr=1` (only inverse mode-line; zero faces/colors) |
| `minibuffer_mx` | PASS | PASS | `echo='GNU Emacs 32.0.50 ...'` |
| `isearch_forward` | PASS | PASS | cursor `(0, 0) -> (15, 1)` |
| `edit_undo_save` | PASS | PASS | saved to disk, but note subtle undo-coalescing diff (`EDITED_TEMPalpha` vs Oracle `EDITED_alpha`) |
| `menu_bar_rendered` | PASS | **FAIL** | Row 0 is `alpha line one` (no `File Edit Options Buffers Tools Text Help` menu-bar) |
| `window_splits` | PASS | PASS | `C-x 2`, `C-x o`, `C-x 1` split/unsplit works |
| `clean_quit` | PASS | PASS | `C-x C-c` exits cleanly |

### Doom (`bdoom run -nw`, 120x35 tmux PTY) — Oracle 9/10 vs Bloodmacs 4/10

| Scenario | Oracle Emacs 32 | Bloodmacs | Observed Bloodmacs Detail |
|---|---|---|---|
| `boot_doom_first_frame` | PASS (211 ms) | PASS (4,324 ms) | 20.5x slower first render (`7,916 ms` under `strace`) |
| `dashboard_centered` | PASS (21 cols) | **FAIL** | `banner_leading_cols=0` (slammed flush-left) |
| `dashboard_buttons_and_hints` | PASS | **FAIL** | `items_visible=True`, `shortcut_hints_visible=False` (`SPC f r`, `SPC q l` missing) |
| `ansi_faces_and_colors` | PASS (`71` SGR / `11` uniq) | **FAIL** | `rich_sgr=1, unique_sgr=1` (completely monochrome buffer) |
| `mode_line_real` | PASS | **FAIL** | `-UUU:----F1  *doom*   L22 C3  (Emacs)` (hardcoded fallback) |
| `dashboard_navigation` | PASS | PASS | cursor `(4, 21) -> Down=(4, 24) -> j=(4, 27)` |
| `doom_leader_spc` | PASS | **FAIL** | `SPC` bound to `evil-forward-char` instead of Doom leader; `echo=''` |
| `minibuffer_mx` | FAIL *(Vertico active)* | PASS | Bloodmacs falls back to plain minibuffer (Vertico popup not active) |
| `dashboard_ret_button` | PASS | **FAIL** | Pressing `RET` signals `peculiar error: "No search pattern"` |
| `clean_quit` | PASS | PASS | `C-x C-c` exits cleanly |

---

## 4. Root-Cause Map of Broken `bdoom run -nw` (and `gui_loop.blood`)

Verified via `capture-tui.py --inspect` (`*doom*` VM state dump) and direct source inspection:

1. **Raw-bytes-only redisplay in `-nw` and partial GUI overlay (`cli/nw_loop.blood:528`, `cli/gui_loop.blood:364,826,838,909,913`, `core/ui/redisplay.blood:448`):**
   - `*doom*` buffer contains `61` text-property runs, `17` `display` property runs (centering spaces + right-aligned `SPC f r` / `SPC q l` hints), `19` `face` runs, and `8` `button` runs.
   - `cli/nw_loop.blood:528` (`render_vm_frame`) discards ALL text properties and overlays and feeds raw bytes to `layout_text_into_desired` (`core/ui/redisplay.blood:448`), which hardcodes `fg: COLOR_DEFAULT, bg: COLOR_DEFAULT, attrs: ATTR_NONE`.
   - `cli/gui_loop.blood:838,913` calls `apply_window_faces_and_images` (`:364`), which resolves `face`, `font-lock-face`, and `(display (image ...))` onto `eng.desired.cells`, but still omits non-image `display` (e.g. `(space :align-to ...)`), overlays (`before-string`/`after-string`/`face`), `invisible`, `window-margins`, `menu-bar-mode`, and `has_box` drawing.
   - **Impact:** Zero colors/faces in `-nw`, zero centering and missing shortcut hints in both `-nw` and GUI, broken `invisible` folding (Org-mode), missing overlays (`hl-line`, `which-key`, `vertico`, `evil` selection, `isearch` highlight), missing `window-margins`, `header-line-format`, and `menu-bar-mode`.
2. **Missing `pre-command-hook` and `post-command-hook` (`cli/nw_loop.blood`, `cli/gui_loop.blood`):**
   - `*doom*` has `pre-command-hook-len = 2` and `post-command-hook-len = 4`, yet neither `nw_loop.blood` nor `gui_loop.blood` ever invokes them (confirmed via `grep` across `cli/*.blood`: 0 matches).
   - **Impact:** Breaks Evil state/keymap normalization (`SPC` stays `evil-forward-char`), `which-key`, `vertico`, `corfu`, `hl-line`, and Doom hooks.
3. **Broken `mode-line-format` handling (`cli/nw_loop.blood:391-435`):**
   - `format-mode-line` returns `""` on `*doom*` (verified identical to `/usr/bin/emacs` 31.1 where Doom hides the mode-line via `mode-line-format = nil`), and `cli/nw_loop.blood:430` erroneously falls through to the hardcoded fallback `-UUU:----F1  *doom*   L22 C3  (Emacs)` instead of honoring `nil` (no mode-line).
4. **Startup ordering & missing terminal initialization (`cli/main.blood:1166-1190`, `cli/nw_loop.blood:830-879`):**
   - `emacs-startup-hook` and `window-setup-hook` run BEFORE `cli.nw_loop.run_nw` queries actual TTY dimensions (`query_tty_size()`), so `+doom-dashboard` lays out against stale default frame dimensions.
   - `tty-run-terminal-initialization` is never called (`term/xterm.el`, terminal color palette `tty-defined-color-alist`, `input-decode-map`).
5. **Dashboard button `RET` failure (`peculiar error: "No search pattern"`):**
   - Pressing `RET` on `Recently opened files` invokes `+dashboard/push-button` and immediately errors with `peculiar error: "No search pattern"` in the echo area.
6. **Synchronous startup package rebuilds (`4.3–7.9 s` blank screen):**
   - Bloodmacs executes `~/.config/doom/config.el:938-946` (`straight-use-package` for `ghostel`, `evil-ghostel`, `websocket`, `rexel`, `consult-rexel`, `rexmacs`), spawning `10` child `bloodmacs -Q --batch` + `10` `git` + `makeinfo`/`install-info` processes synchronously before entering `nw_loop`.

---

## 5. Prioritized Fix Roadmap (Measured Impact Order)

### Track P0 — Performance Fixes (Immediate Multi-Order Wins)
1. **Fix `core/runtime/reader.blood:1457` (`init_fc`):** Change initial `ReadFrame` capacity from `min((n-start)>>1, 16384)` (`384 KiB`) to `32` (or reuse a scratch `Vec<ReadFrame>` on `Vm`). Eliminates **14.96 GiB** churn in `doom version` and **11.25 GiB** in `bytecomp`.
2. **Fix `core/runtime/gc.blood:1698` (`Vm.equal`) + bake `bloodmacs--dump-post-inited` into `bloodmacs.bdmp`:** Add an inline zero-alloc fast path for strings/symbols/fixnums/non-containers before allocating `sa`/`sb`, and bake static post-init into `.bdmp`. Eliminates **900,550 allocations (116.8 MiB)** on every single `bloodmacs` process spawn -> cold start drops well below GNU Emacs `16.2 ms`.
3. **Fix `core/runtime/bytecode.blood:12832` (`exec_bytecode`):** Reuse pooled `vm.bc_caches` via `pop_bc_cache` instead of calling `BcCache.new()` (`192 KiB`) on every top-level `(byte-code ...)` form. Eliminates **173.8 MiB** in `doom version` and **68.8 MiB** in `bytecomp`.
4. **Gate fake AOT `native-comp` (`core/host_ui_comp.blood`):** Either default `native-comp-available-p` / async JIT compilation off until real x86-64 codegen exists (or make `comp.el` opt-in via env/flag while keeping `comp-tests` passing) so `bdoom sync` stops burning minutes compiling interpreted LIMPLE.

### Track P1 — Real TUI/GUI Parity Fixes (`bdoom run -nw` -> 10/10 Smoke Suite)
1. **Wire property- and overlay-aware redisplay into `core/ui/redisplay.blood` + `cli/nw_loop.blood` (and `cli/gui_loop.blood`):**
   - Evaluate `face` / `font-lock-face` -> ANSI 256/truecolor SGR + bold/italic/underline/inverse.
   - Evaluate `display` properties (`(space :align-to ...)`, `(space :width ...)`, string replacements), `invisible`, and overlays (`before-string`, `after-string`, `face`).
   - Support `window-margins`, `header-line-format`, `menu-bar-mode`, and respect buffer-local `mode-line-format = nil` (remove hardcoded `(Emacs)` fallback when `mode-line-format` is `nil`).
2. **Wire full Emacs command-loop hooks & TTY init (`cli/nw_loop.blood`, `cli/gui_loop.blood`, `cli/main.blood`):**
   - Query TTY size and initialize terminal (`tty-run-terminal-initialization`) BEFORE `emacs-startup-hook` / `window-setup-hook`.
   - Run `pre-command-hook` before `command-execute` and `post-command-hook` after `command-execute` (restoring Evil keymaps, `SPC` leader, `which-key`, `vertico`, `hl-line`).
3. **Fix `+dashboard/push-button` `RET` error (`No search pattern`) & `bdoom doctor` `(:all)` failure:**
   - Reproduce both directly with `trace-run.py` and `capture-tui.py --inspect`, add regression assertions to `tui-smoke-suite.py`, and fix root causes in `core/`.

---

## 6. Task 60 — Anti-Theater Claims-to-Binary Audit (`BP-03`)

Verified live on 2026-12-29 against `./artifacts/tools/bloodmacs`, `./artifacts/oracle/install/bin/emacs` (GNU Emacs 32.0.50, `--without-x`), and system `/usr/bin/emacs` (GNU Emacs 31.1 with GTK3/Cairo/HarfBuzz/Tree-sitter/Native-comp).

### 6.1 Closed `TODO.md` Gate Claims vs Live Binary Reality

| Closed Task | Claimed Status & Acceptance | Live Observed Reality | Disposition (`keep / wire / reopen`) |
|---|---|---|---|
| `45` (`cli/nw_loop.blood`) | Live interactive `-nw` command-loop 1:1 with GNU Emacs 32 | Missing `pre-command-hook` (`0` occurrences), `post-command-hook` (`0`), `tty-run-terminal-initialization` (`0`); `nw_loop.blood:528` passes raw unstyled bytes (`rich_sgr=1` vs `/usr/bin/emacs` `31`); `nw_loop.blood:430` hardcoded `(Emacs)` fallback violates `mode-line-format = nil`; no `menu-bar-mode` in `-Q` | `wire` (lift unified property/overlay redisplay + command hooks in Wave 2) |
| `47` (Doom `-nw` Gate) | Unmodified `bin/doom sync`, `doctor`, and `-nw` PASS faster than C Emacs | `bdoom doctor` crashes silently with `! Attempt to load DOOM failed (:all)`; `bdoom nw` takes `4,840 ms` vs `/usr/bin/emacs` `2,987 ms` (`1.62x` slower), monochrome (`rich_sgr=1` vs `31`), uncentered (`col=0`), missing `SPC f r` hints, `SPC` -> `evil-forward-char` (vs `(keymap doom/leader doom/leader)`), `RET` -> `peculiar error: "No search pattern"` | `wire` (fix CLI/allocs in Wave 1 + live Doom `-nw` parity in Wave 2 under warmed judge) |
| `48` (`WAVE-EXIT TUI`) | 100% TUI checkpoint complete | Only batch `emacs/test/src/*-tests.el` passed; interactive warmed TUI suite scores `7/9` Vanilla and `4/10` Doom | `reopen` (superseded by Wave 0–2 calibrated Real User Judge gate) |
| `56` (`pgtk_bridge.c` lifecycle) | Native GTK3/Cairo/Pango/HarfBuzz C-bridge & window lifecycle | Linked in `artifacts/tools/bloodmacs` (lazy `dlopen`), `readiness_report.sh` Axis 3 OK; no automated live Wayland smoke test yet | `keep` (preserve bridge; add automated live Wayland lifecycle check in Wave 3) |
| `57` (`cli/gui_loop.blood` renderer) | Full PGTK glyph/face/font/ligature/image/fringe/childframe renderer | `cli/gui_loop.blood:838,913` (`apply_window_faces_and_images` at `:364`) resolves `face`, `font-lock-face`, and `(display (image ...))`, but lacks non-image `display` (e.g. `:align-to`), overlays, `invisible`, `window-margins`, `menu-bar-mode`, `has_box` drawing, and automated GUI smoke verification | `wire` (unify with `core/ui/redisplay.blood` + add live `gui-smoke-suite.py` in Wave 3) |
| `58` (`cli/gui_loop.blood` input/daemon) | Live PGTK keyboard/mouse/scroll/clipboard/IME & `emacsclient -c` | `cli/gui_loop.blood` has `0` calls to `pre-command-hook` or `post-command-hook`; zero automated live GUI input/daemon smoke test | `wire` (share unified command loop hooks + verify live Wayland input/daemon in Wave 3) |

### 6.2 `README.md` Birth Defects Claims vs Live Code Reality

| # | Claimed Birth-Defect Fix (`README.md:45-52`) | Live Code Verification | Real Status |
|---:|---|---|---|
| 1 | Non-blocking async I/O | `epoll`/`posix_spawn` exist in `core/os/process.blood`, but UI loop still stalls on synchronous spawns and main-thread JSON/process parsing | **Partial** |
| 2 | O(viewport) layout + lazy `bidi` | `find_newline_simd` exists in `core/ui/redisplay.blood`, but `nw_loop` ignores faces/display/overlays, `gui_loop` ignores non-image display/overlays, and neither wires `bidi` to live screen | **Partial (unwired)** |
| 3 | 7x bitmap sweep + generational GC (`< 0.2 ms`) | `grep -i 'generat\|nursery\|write_barrier' core/runtime/gc.blood` = `0` matches; full stop-the-world mark-sweep only | **Not implemented** |
| 4 | Native zero-copy JSON/XML/SQLite parsers | Native parsers work (`1.7x-2x` faster than C), still synchronous in main thread | **Partial** |
| 5 | Multithreaded background `native-compile` | `core/compiler/native_comp.blood` uses `0` `PoolTasks`/threads and emits interpreted LIMPLE (`BMELN001`), not x86-64 machine code | **Not implemented (fake AOT)** |
| 6 | Flat verified `.bdmp` dump (`< 10 ms`) | Cold start regressed to `20.04 ms` (> Emacs `16.20 ms`) due to `55K` per-entry `Vec` allocs in `bootstrap/dump.blood` + `900.5K` allocs in `Vm.equal` (`post_inited=nil`) | **Regressed** |
| 7 | Iterative 100k-depth engine | Iterative stacks in `reader.blood` and `eval.blood` (`deep10k_read` 2x faster than C), though `reader.blood:1457` over-allocates `384 KiB` per call | **Done (needs alloc fix)** |
| 8 | Multithreaded `tree-sitter` | `core/host_ui_treesit_dbus.blood` uses `0` `PoolTasks`/threads; synchronous main-thread parsing | **Not implemented** |

### 6.3 Oracle Split Decision (Proven Live)

- **Core / Batch / Vanilla `-Q -nw` Oracle:** `./artifacts/oracle/install/bin/emacs` (GNU Emacs 32.0.50, `9/9` PASS on Vanilla `-Q -nw`).
- **Full Doom Interactive (`-nw` + Wayland GUI) Oracle:** `/usr/bin/emacs` (GNU Emacs 31.1 with GTK3/Cairo/HarfBuzz/Tree-sitter/Native-comp: boots real `~/.config/doom` with `warnings=""`, `sgr_rich=31`, `cursor=(38,22)`, `SPC -> (keymap doom/leader doom/leader)`, `mode-line-rendered=""`).

---

## 7. Task 61 — 3-Layer Real User Judge Design (`GUARD` + `TARGET` + `BENCH`)

### 7.1 Dual-Oracle Contract
1. **Vanilla `-Q -nw` & Batch/Bench Oracle:** `artifacts/oracle/install/bin/emacs` (GNU Emacs 32.0.50, `--without-x`) — guarantees 1:1 GNU Emacs 32 C-API and byte-compiled baseline parity.
2. **Full Doom Interactive (`-nw` & Wayland GUI) Oracle:** `/usr/bin/emacs` (GNU Emacs 31.1 with GTK3/Cairo/HarfBuzz/Tree-sitter/Native-comp) — avoids `--without-x` false warnings (`set-fringe-mode`) and proves 100% baseline pass on the owner's real `~/.config/doom` configuration (`--doom-emacs /usr/bin/emacs`).

### 7.2 Three Fitness Layers (`tui-smoke-suite.py` + `profile-workflow.py`)

| Layer | Purpose | Scenarios / Metrics | Exit Contract |
|---|---|---|---|
| **GUARD** (Regression Shield) | Must stay 100% PASS on every commit; any failure blocks merge | Vanilla `-Q -nw` (9 scenarios: boot/open, real mode-line, ANSI SGR faces, `M-x`, `C-s` isearch, edit/undo/save on disk, `menu-bar`, `C-x 2/o/1` splits, `C-x C-c` clean quit) + `scripts/judge.py verify-freeze` + `todo.py validate` | `exit 0` only if 100% GUARD pass |
| **TARGET** (Interactive Doom Parity) | Drives Waves 1–3 from current `4/10` to `100%` | Warmed Doom `-nw` (15+ scenarios: fast boot `<= 1500 ms`, centered banner, dashboard buttons + `SPC f r` hints, ANSI faces/colors, honest `mode-line-format` without `(Emacs)` fallback, `j/k/Down` nav, `RET` button activation without `No search pattern`, `SPC` Doom leader / `which-key`, `Evil` normal/insert/visual toggle + edit/save in temp file, `M-x` Vertico/minibuffer, `C-s` isearch, `C-x 2/o/1` splits, `SIGWINCH` resize, `C-g` cancel, `C-x C-c` clean quit) + `bdoom doctor` (0 `Attempt to load DOOM failed`) | `--strict` exits `0` iff Bloodmacs passes all TARGET checks; `--oracle-strict` exits `0` iff Oracle passes 100% |
| **BENCH** (End-to-End Perf & Allocs) | Prevents silent allocation/latency regressions | `profile-workflow.py`: `cold-eval` (`< 8 ms`, `0` `Vm.equal` allocs), `el-macroexpand` (`< 0.9x`), `el-bytecomp` (`< 0.9x`, `< 500 MiB`), `doom-version` (`< 0.85x`, `< 200 MiB`), `doom-boot-nw` (`< 1000 ms`, `<= 1` `bloodmacs` spawn), plus `./artifacts/tools/bench_gate --strict-all` (`66/66 < 1.0x`) | Machine-readable JSON + explicit threshold check |

### 7.3 Mandatory Calibration & Anti-Theater Rules
- **Oracle Calibration (`--oracle-strict`):** Oracle MUST score `100%` on Vanilla (`artifacts/oracle/install/bin/emacs`) and `100%` on Doom (`/usr/bin/emacs`). If Oracle fails a scenario, the test harness itself is defective and must be fixed before testing Bloodmacs.
- **Planted-Bad Calibration (`--planted-bad`):** Injects a deterministic failure (or evaluates against a broken/blank target) and MUST exit non-zero (`exit 2`) with the exact failing scenario listed in JSON and table output.
- **Isolation & Cleanup:** Every tmux session uses exact `=<session>` targeting (`has-session -t =...`, `kill-session -t =...`) inside `try/finally`, writes temporary files exclusively in `/tmp/bm_smoke_*` (deleted on exit), and never modifies `~/.config/emacs`, `~/.config/doom`, or repository files.

---

## 8. Task 63 — Root-Cause Probe of `bdoom doctor (:all)` & `straight` Startup Rebuilds (`Gemini Helium Medium` PoC #1)

### 8.1 `bdoom doctor` `! Attempt to load DOOM failed (:all)`
1. **Upstream Doom vs Emacs 32.0.50 behavior (verified 1:1 with Oracle Emacs 32.0.50):**
   - `~/.config/emacs/lisp/doom-emacs.el:329-331` unconditionally runs `(add-to-list 'trusted-content ...)` when `(boundp 'trusted-content)`.
   - Both Oracle GNU Emacs 32.0.50 and Bloodmacs set `*scratch*` buffer-local `trusted-content = :all` (`default-value = nil`). On GNU Emacs 32.0.50, `doom doctor` fails identically with `Wrong type argument: (listp :all)` (whereas `/usr/bin/emacs` 31.1 passes because Emacs 31.1 does not set `*scratch*` `trusted-content = :all`).
2. **Real Bloodmacs defect (`wrong-type-argument` missing predicate symbol):**
   - `core/runtime/subr_fns.blood:1113` (`subr_member`) calls 1-arg `sig_type(cur)` instead of `sig_wrong_type_pred(mut vm, "listp", cur)`, emitting `(wrong-type-argument :all)` instead of `(wrong-type-argument listp :all)`.
   - **Blast radius:** `95` `sig_type(` calls (`67` in `core/runtime/subr_fns.blood`, `28` in `core/runtime/load.blood`) and `48` `wrong_type(` calls across `core/runtime/` omit the predicate symbol.
   - **1-line repro:** `./artifacts/tools/bloodmacs -q --no-site-file --batch --eval "(condition-case ex (add-to-list 'trusted-content \"foo\") (error (message \"EX=%S\" ex)))"` -> Bloodmacs `EX=(wrong-type-argument :all)` vs Oracle 32.0.50 `EX=(wrong-type-argument listp :all)`.

### 8.2 `bdoom nw` Synchronous 10-Package `straight` Rebuilds (`4.3–7.9 s` Blank Startup)
1. **Exact root cause (NOT `file-attributes` / `fileio`!):**
   - `~/.config/doom/config.el:934-946` calls `(straight-use-package ...)` for 6 packages (`ghostel`, `evil-ghostel`, `websocket`, `rexel`, `consult-rexel`, `rexmacs`) + 4 transitive deps (`compat`, `goto-chg`, `evil`, `consult`) = 10 packages in `build-32.0.50/`.
   - `~/.config/emacs/.local/straight/` has `build-31.1-cache.el` (`96,013 B`, used by `/usr/bin/emacs` 31.1) and **NO `build-32.0.50-cache.el`**.
   - `straight--make-build-cache-available` (`straight.el:5008-5015`) defers `straight--save-build-cache` via `straight--transaction-finalize-at-top-level` (`straight.el:1545-1557`), attaching `straight--transaction-finalize` to:
     - `kill-emacs-hook` in batch mode (`straight.el:1556`), or
     - `post-command-hook` in interactive mode (`straight.el:1557`).
   - **Bloodmacs NEVER executes `kill-emacs-hook`** (`core/host.blood:1283` binds it to `nil`, `subr_kill_emacs` at `core/runtime/subr_data.blood:1823-1843` returns `.Exit(code)` directly, `cli/main.blood:1225` calls `_exit(0)`), and **interactive `-nw`/`gui` NEVER runs `post-command-hook`** (only the kbd-macro branch at `core/host_tui_keyboard.blood:1213` calls it).
   - **Blast radius:** Every package relying on `kill-emacs-hook` (`straight`, `savehist`, `recentf`, `saveplace`, `desktop`) silently drops exit-time state persistence in Bloodmacs.
   - **Minimal fix:** Run `kill-emacs-hook` in `subr_kill_emacs` (`core/runtime/subr_data.blood:1823`, 1:1 with `emacs.c:Fkill_emacs`) and run `post-command-hook` on interactive command-loop entry (`cli/nw_loop.blood` / `cli/gui_loop.blood`).

---

## 9. Task 64 — `RETRO-W0` Audit & `Gemini Helium` PoC #1 3-Axis Evaluation (`BP-08`, `BP-10`)

### 9.1 Business & Course Re-Evaluation
- Wave 0 prevented two major wasted Wave 1 guesses before editing a single line of Blood code:
  1. `bdoom nw` 4.3–7.9 s startup rebuilds are caused by missing `kill-emacs-hook` (`core/runtime/subr_data.blood:1823`) and missing interactive `post-command-hook` preventing `build-32.0.50-cache.el` persistence — NOT `fileio`/`file-attributes`.
  2. `bdoom doctor`'s `(:all)` error exposes two separate items: upstream Doom vs Emacs 32 `*scratch* trusted-content = :all` (identical on Oracle 32.0.50) and Bloodmacs's missing predicate symbol across `95` `sig_type(` + `48` `wrong_type(` calls (`core/runtime/subr_fns.blood:1113`).
  3. `cli/gui_loop.blood:364` already implements `apply_window_faces_and_images` for `face`/`font-lock-face`/image-only `display`, giving Wave 2 a direct foundation to unify `-nw` and `pgtk`.
- Real User Judge (`tui-smoke-suite.py`) is calibrated and honest:
  - **Vanilla (`-Q -nw`):** GNU Emacs 32 Oracle **9/9 (100%)** vs Bloodmacs **7/9**
  - **Doom (`-nw`):** `/usr/bin/emacs` 31.1 Oracle **15/15 (100%)** vs Bloodmacs **6/15**
  - **Negative calibration (`--planted-bad`):** **0/3** Vanilla + **0/8** Doom through real evaluators -> **`exit 2`**

### 9.2 `Gemini Helium` PoC #1 Three-Axis Verdict (`BP-10`)
- **Axis 1 (Engineering & Diagnostic Quality):**
  - `Gemini Helium (Medium)` on read-only diagnosis (Task 63): **PASS (High precision)** — exact `file:line`, Oracle comparison, blast-radius counts, zero hallucinations.
  - `Gemini Helium (Medium)` on bounded impl (Task 62): **PASS WITH GUARDRAILS** — strict file ownership, exact tmux `=session:` fix, 15/15 Oracle calibration, but initially produced 5 soft assertions (`doom_edit_undo_save` missing undo, negative-only `RET`, hardcoded `--planted-bad`) caught and hardened during Step 8 review.
  - `Gemini Helium (High)` as fresh Step 8 reviewer (Tasks 60, 61, 62, 63): **PASS (Outstanding)** — repeatedly caught real code/assertion defects (`cli/gui_loop.blood:364`, `Quit`-clear no-op in `eval_dashboard_ret`) with zero sycophancy.
- **Axis 2 (Speed & Host Discipline):** Zero competing builds, clean `share` worktree isolation; observed `ledger.jsonl` turnaround: Task 63 (`162 s`), Task 62 (`1,138 s` across 2 Step 8 review/fix hardening cycles).
- **Axis 3 (Oracle Parity & Regressions):** Zero regressions, `todo.py validate = 0`, `todo.py audit-links = 0`.
- **Wave 1+ Delegation Decision:** Neon (High) owns architecture, performance hot paths (`reader.blood`, `Vm.equal`, `.bdmp`, `BcCache`, `comp`), sequential builds/benchmarks, and merges. `Gemini Helium (Medium)` owns bounded read-only probes and narrowly scoped bugfix tasks (`kill-emacs-hook`, `sig_type` predicate sweep) with mandatory TDD + `Gemini Helium (High)` independent Step 8 review.





### 9.3 Complete Finding-to-Wave Traceability Matrix (Zero Orphan Gaps; Reconciled with `BP-02`)

Per Rolling Wave Rule (`rdd BP-02`), leaf `tasks/*.toml` files for Wave 1 are sliced at `65 WAVE-EXIT 0` (and Waves 2–4 at their respective `WAVE-EXIT` gates) rather than pre-written speculatively. Every finding from Probes 60 and 63 is mapped below to its mandatory target wave:

| Source | Finding | Disposition / Target Wave |
|---|---|---|
| Probe 60 (§6.1 `45`) | `cli/nw_loop.blood` raw-byte redisplay, missing hooks, hardcoded `(Emacs)`, no `menu-bar-mode` | `wire` -> **Wave 2** (Unified Display Engine & Command Loop) |
| Probe 60 (§6.1 `47`) | Doom `-nw` (`6/15`), `4.3-7.9 s` boot, `bdoom doctor` `(:all)`, `RET`/`SPC` failures | `wire` -> **Wave 1** (`kill-emacs-hook`, `sig_type`, perf) + **Wave 2** (TUI 15/15) |
| Probe 60 (§6.1 `48`) | Batch-only `WAVE-EXIT TUI` superseded by calibrated warmed Real User Judge | `reopen` (tracked via M1 Recovery Waves 0–2 while preserving historical DAG `[x]`) |
| Probe 60 (§6.1 `56`) | `pgtk_bridge.c` GTK3/Cairo/Pango lazy `dlopen` linked, lacks live Wayland smoke test | `keep` -> **Wave 3** (live Wayland `gui-smoke-suite.py`) |
| Probe 60 (§6.1 `57`) | `cli/gui_loop.blood:364` handles `face`/image only; lacks non-image `display`/overlays/`invisible`/`margins`/`has_box` | `wire` -> **Wave 3** (rewire onto Wave 2 unified `redisplay.blood`) |
| Probe 60 (§6.1 `58`) | `cli/gui_loop.blood` lacks `pre/post-command-hook` and automated live GUI input/daemon tests | `wire` -> **Wave 3** (shared command loop + `gui-smoke-suite.py`) |
| Probe 60 (§6.2 #1, #4, #8) | Sync main-thread I/O, JSON/XML/SQLite parsing, single-threaded `tree-sitter` | **Wave 4** (Birth Defects: `PoolTasks` async I/O, zero-copy JSON/LSP, multithreaded `tree-sitter`) |
| Probe 60 (§6.2 #2) | `find_newline_simd` O(viewport) + `bidi` unwired from live screen | **Wave 2** (wire into unified `redisplay.blood`) |
| Probe 60 (§6.2 #3) | Missing generational nursery GC (`< 0.2 ms` p99) | **Wave 4** (Birth Defects: generational GC) |
| Probe 60 (§6.2 #5) | Fake single-threaded LIMPLE AOT (`native-comp-available-p => t`) | **Wave 1** (default-off env gate) -> **Wave 4** (real multithreaded x86-64 JIT/AOT) |
| Probe 60 (§6.2 #6) | Cold start regressed to `20.0 ms` (`post_inited=nil` + `55K` `.bdmp` Vec allocs) | **Wave 1** (`Vm.equal` + bake `post_inited` `< 8 ms`) -> **Wave 4** (flat `.bdmp v2` `< 4 ms`) |
| Probe 60 (§6.2 #7) | `reader.blood:1457` allocates up to `384 KiB` per `(read ...)` (`14.96 GiB` in `doom version`) | **Wave 1** (fix `init_fc` over-allocation) |
| Probe 63 (§8.1) | Upstream Doom `add-to-list 'trusted-content` fails on Emacs 32.0.50 (1:1 Oracle); Bloodmacs drops `listp` predicate in `95` `sig_type(` + `48` `wrong_type(` calls (`subr_fns.blood:1113`) | **Wave 1** (sweep `sig_type`/`wrong_type` predicate parity; document upstream Emacs 32 Doom `trusted-content` behavior without mutating user Doom) |
| Probe 63 (§8.2) | `kill-emacs-hook` never runs (`subr_data.blood:1823`) & interactive `post-command-hook` missing (`nw_loop`/`gui_loop`), preventing `straight` `build-32.0.50-cache.el` persistence (`savehist`/`recentf`/`desktop` also affected) | **Wave 1** (`kill-emacs-hook` in `subr_kill_emacs` + `post-command-hook` entry hook -> `build-32.0.50-cache.el` persisted, `< 500 ms` warm boot) |

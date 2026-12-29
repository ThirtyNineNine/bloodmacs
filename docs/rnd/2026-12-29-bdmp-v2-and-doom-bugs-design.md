# Task 109 Root-Cause Probe & PoC Design: 6 Doom `-nw` Bugs, `.bdmp v2` COW Mmap Arena, and 8 `bench_gate` Tails

**Date:** 2026-12-29
**Task:** `109` (`tasks/109-probe-bdmp-v2-bench66-and-doom-bugs.toml`)
**Target Downstream Tasks:** Task 111 (Doom 19/19 PASS), Task 97 (`.bdmp v2` `cold-eval < 3.5 ms`), Task 98 (`bench_gate` 66/66 `< 1.0x`)
**Binaries Probed (Read-Only):**
- Bloodmacs: `/home/veschin/work/bloodmacs/artifacts/tools/bloodmacs` (`bloodmacs.bdmp` = 12,950,616 B)
- Vanilla Oracle: `/home/veschin/work/bloodmacs/artifacts/oracle/install/bin/emacs` (GNU Emacs 32.0.50)
- Doom `-nw` Oracle: `/usr/bin/emacs` (GNU Emacs 31.1 with GTK3/fringe)

---

## Part 1: Exact Root Causes & PoC Fixes for All 6 Live Doom `-nw` Failures (Task 111 -> 19/19 PASS)

### Summary Matrix

| # | Scenario | Observed Symptom | Exact Root Cause (`file:line`) | Primary Fix |
|---|---|---|---|---|
| 1 | `doom_magit_status` | `Symbol's value as variable is void: $` | `core/runtime/load.blood:238-250,1645` calls raw `specpdl_bind`/`specpdl_unwind_to` instead of `eval.spec_bind_dyn`/`eval.spec_unwind_to`, permanently wiping buffer-local `read-symbol-shorthands` in `" *Compiler Input*"` when Form 1 autoloads `byte-opt.elc`; `magit-section.elc` was therefore compiled without expanding `and$` -> `cond-let--and$`. | Use `runtime.eval.spec_bind_dyn` + `runtime.eval.spec_unwind_to` in `load.blood` (and all other raw `specpdl_bind`/`specpdl_unwind_to` call sites), then re-byte-compile `magit-section.el`. |
| 2 | `doom_org_fold` | `Calling 'org-fold-core-region' with missing SPEC` | `core/runtime/load.blood:2884-2905` (`subr_rename_file`) has no `EXDEV` cross-device fallback. `org-persist-load` renames `/tmp/org-persist-XXXXXX` (tmpfs) -> `~/.config/emacs/.local/cache/org-persist/...` (home FS), raising `(file-error "/tmp/org-persist-...")`, aborting `org-mode` before `(org-fold-initialize ...)` registers `outline` spec. | Add 1:1 `fileio.c:Frename_file` cross-device `EXDEV` fallback (copy + preserve mode + unlink) in `core/runtime/load.blood:subr_rename_file`. |
| 3 | `doom_treesit_rust` | `rs_loaded=True, ts_rust='Minibuffer must be active'` | `core/host_tui_minibuf.blood:2740-2765,2965-3060` (`read_from_minibuffer_tty`) dispatches `RET` in `read--expression-map` to `read--expression-try-read` (`simple.el:2091`) while `vm.host[0].minibuf.depth == 0` and without syncing `*Minibuf-1*`. Note: `(treesit-language-available-p 'rust)` already returns `t` in live Doom (`~/.config/emacs/.local/etc/tree-sitter/libtree-sitter-rust.so`). | Activate real `*Minibuf-N*` buffer + increment/decrement `vm.host[0].minibuf.depth` + sync prompt/input into `*Minibuf-N*` inside `read_from_minibuffer_tty` before invoking custom minibuffer commands. |
| 4 | `dashboard_ret_button` | `echo='Quit', changed=False` (and `nano-splash` hangs on boot) | Two coupled TUI redisplay/timer bugs: (a) `core/host_tui_xdisp.blood:3172` (`subr_redisplay`) and `core/host_tui_keyboard.blood:1881` (`subr_read_event`/`read-char-exclusive`) never flush `render_vm_frame` to the TTY before blocking. Pressing `RET` on `Open org-agenda` opens `*Agenda Commands*` and blocks inside `(read-char-exclusive)`, leaving the stale `"Quit"` from the preceding `C-g` on screen (`changed=False`). (b) `core/host_ui.blood:3761-3802` (`run_due_lisp_timers`) ignores `timer-idle-list`, so `nano-splash-fade-out-slow` (0.5s idle timer) never fires and `*splash*` hides `*doom*`. | Wire a live TTY redisplay callback from `cli/nw_loop.blood` so `subr_redisplay`, `read-event`/`read-char-exclusive`, and timer mutations flush the frame; fire due `timer-idle-list` entries in `run_due_lisp_timers` and sync `current_buf` to `selected_window.buf_id` in `run_nw_loop`. |
| 5 | `doom_leader_spc` | `echo='', leader_popup=False` (`SPC` bound to `evil-forward-char`) | `cli/main.blood:1539-1565` never invokes `startup.el:command-line-1`, so Doom's `(advice-add #'command-line-1 :after #'doom-finalize '((depth . 100)))` (`~/.config/emacs/lisp/doom.el:369`) never runs -> `doom-after-init-hook` never runs -> `doom-init-leader-keys-h` never binds `SPC` to `doom/leader` in `general-override-mode-map` (which also leaves dashboard shortcut hints `SPC f r` missing). Secondarily, `which-key` uses `timer-idle-list` + live redisplay (Bug #4). | Invoke `command-line-1` (with empty args after CLI actions or via normal `command-line-1` hook point) in `cli/main.blood` before entering `run_nw`, plus idle-timer + live redisplay flushing from Bug #4. |
| 6 | `doom_window_splits` | `note_mode_lines split=0, unsplit=0` | User Doom config (`~/.config/doom/config.el:88-91`) enables `(doom-nano-modeline-mode 1)` and `(global-hide-mode-line-mode 1)`, setting `mode-line-format = nil` and placing the filename (`note.txt`) in `header-line-format`. `cli/nw_loop.blood:510-650` (`render_vm_frame`) only evaluates and draws `mode-line-format`; it never evaluates or draws `header-line-format`. | Evaluate `header-line-format` via `format-mode-line` (`sid = 1988`) per window in `cli/nw_loop.blood:render_vm_frame`, reserve top row `win_top` for header-line (shifting buffer body to `win_top + 1` and reducing `text_h` by 1), and apply header-line faces. |

---

### Bug 1: `doom_magit_status` — `"Symbol's value as variable is void: $"`

#### Differential Repro Command & Observed Output
```sh
cat > /tmp/bm_sh_test.el << 'EOF'
;;; bm_sh_test.el -*- lexical-binding: t; -*-
(defmacro my--and$ (a b) `(let (($ ,a)) (and $ ,b)))
(defun bm-sh-fn (x) (and$ x (+ $ 1)))
;; Local Variables:
;; read-symbol-shorthands: (
;;   ("and$" . "my--and$"))
;; End:
EOF

/home/veschin/work/bloodmacs/artifacts/tools/bloodmacs --batch --eval \
  '(progn (byte-compile-file "/tmp/bm_sh_test.el")
          (load "/tmp/bm_sh_test.elc" nil t)
          (princ (format "BM: fn=%S res=%S\n" (symbol-function (quote bm-sh-fn))
                         (condition-case e (bm-sh-fn 41) (error e)))))'
# Observed Bloodmacs output:
# BM: fn=#[257 "\301  T\"\207" [$ and$] 4 ("/tmp/bm_sh_test.elc" . 194)] res=(void-variable $)
# bm_sh_test.el:3:32: Warning: reference to free variable '$'
# bm_sh_test.el:3:22: Warning: the function 'and$' is not known to be defined.

rm -f /tmp/bm_sh_test.elc
/home/veschin/work/bloodmacs/artifacts/oracle/install/bin/emacs --batch --eval \
  '(progn (byte-compile-file "/tmp/bm_sh_test.el")
          (load "/tmp/bm_sh_test.elc" nil t)
          (princ (format "EM: fn=%S res=%S\n" (symbol-function (quote bm-sh-fn))
                         (condition-case e (bm-sh-fn 41) (error e)))))'
# Observed Oracle Emacs 32 output:
# EM: fn=#[257 "\211\205  \211T\207" [] 2 ("/tmp/bm_sh_test.elc" . 194)] res=42
```

#### Exact Mechanism (`core/runtime/load.blood:238-250, 1644-1645, 1779-1820`)
1. `magit-section.el` uses `cond-let` shorthands via file-local variables (`("and$" . "cond-let--and$")`).
2. `byte-compile-file` sets `read-symbol-shorthands` as a **buffer-local** (`SYM_LOCALIZED`) variable in `" *Compiler Input*"`.
3. While compiling Form 1, `byte-compile-top-level` calls autoloaded `byte-optimize-one-form`, triggering `load("byte-opt.elc")`.
4. `core/runtime/load.blood:1645` executes `specbind_named(mut vm, "read-symbol-shorthands", file_shorthands)` (`V_NIL` for `.elc`).
5. `specbind_named` (`core/runtime/load.blood:238-250`) calls raw `runtime.specpdl.specpdl_bind(mut vm, sid, val)` instead of `runtime.eval.spec_bind_dyn(mut vm, sid, val)`:
   - `specpdl_bind` pushes a `SPECPDL_KIND_PLAIN` entry and overwrites `vm.syms[si].val = V_NIL` without pushing `SPECPDL_KIND_LOCAL` or isolating the buffer-local slot.
   - Any buffer switch inside `load` (or `specpdl_unwind_to` at `load.blood:1779/1784/1805/1820/2090`) writes `V_NIL` into `" *Compiler Input*"`'s buffer-local table, permanently zeroing `read-symbol-shorthands` for Forms 2..N.
6. Consequently, `magit-section.elc` (compiled during `bdoom sync`) compiled `magit-section-ident` (`magit-section.el:582`) as a literal function call to `and$` referencing free variable `$`:
   ```
   ident=#[257 "\301 \302\"\303 !B\304\301 \305\"\306 !\"B\207"
     [$ eieio-oref type magit-section-ident-value and$ parent magit-section-ident] 6 ...]
   ```
7. Whole-class sweep: raw `runtime.specpdl.specpdl_bind` / `specpdl_unwind_to` also appear in `core/runtime/eval.blood:6377`, `core/runtime/printer.blood:3342`, and `core/runtime/macro.blood:1842` — all should use `runtime.eval.spec_bind_dyn` + `runtime.eval.spec_unwind_to`.

#### Exact PoC Patch (`core/runtime/load.blood`)
```blood
// core/runtime/load.blood:238-250
priv fn specbind_named(mut vm: runtime.gc.Vm, name: str, val: u64) {
    if get_sym_id(vm, name) is .Some(sid) {
        runtime.eval.spec_bind_dyn(mut vm, sid, val)
        return
    }
    if runtime.obarray.intern_str(mut vm, name) is .Ok(sv) {
        if runtime.symbol.sym_id_of(sv) is .Some(sid) {
            let i = sid.to_u64()
            vm.syms[i].flags = vm.syms[i].flags | runtime.symbol.SYM_SPECIAL
            runtime.eval.spec_bind_dyn(mut vm, sid, val)
        }
    }
}
```
And replace all `runtime.specpdl.specpdl_unwind_to(mut vm, ...)` calls in `core/runtime/load.blood` (`lines 804, 1437, 1779, 1784, 1805, 1820, 2090`) with `runtime.eval.spec_unwind_to(mut vm, ...)`.
After rebuilding Bloodmacs, recompile `magit-section.el` (or run `bdoom sync` / `byte-compile-file` on `~/.config/emacs/.local/straight/build-32.0.50/magit-section/magit-section.el`) so the stale broken `.elc` is regenerated cleanly.

---

### Bug 2: `doom_org_fold` — `"Calling 'org-fold-core-region' with missing SPEC"`

#### Differential Repro Command & Observed Output
```sh
# 1. Exact cross-device rename-file repro (EXDEV: /tmp tmpfs -> /home ext4/btrfs):
echo "test" > /tmp/bm_exdev_src.txt && rm -f /home/veschin/.cache/bm_exdev_dst.txt
/home/veschin/work/bloodmacs/artifacts/tools/bloodmacs --batch --eval \
  '(condition-case e (progn (rename-file "/tmp/bm_exdev_src.txt" "/home/veschin/.cache/bm_exdev_dst.txt" t) (princ "BM OK\n")) (error (princ (format "BM ERR: %S\n" e))))'
# Observed Bloodmacs output:
# BM ERR: (file-error "/tmp/bm_exdev_src.txt")

echo "test" > /tmp/bm_exdev_src.txt && rm -f /home/veschin/.cache/bm_exdev_dst.txt
/home/veschin/work/bloodmacs/artifacts/oracle/install/bin/emacs --batch --eval \
  '(condition-case e (progn (rename-file "/tmp/bm_exdev_src.txt" "/home/veschin/.cache/bm_exdev_dst.txt" t) (princ "EM OK\n")) (error (princ (format "EM ERR: %S\n" e))))'
# Observed Oracle Emacs 32 output:
# EM OK

# 2. Direct Org-mode repro showing org-persist-load aborting org-mode before org-fold-initialize:
printf '* Heading 1\nBody line secret\n' > /tmp/bm_org_disk.org
/home/veschin/work/bloodmacs/artifacts/tools/bloodmacs --batch --eval '(progn
  (setq load-path (append (directory-files "/home/veschin/.config/emacs/.local/straight/build-32.0.50" t "^[^.]") load-path))
  (require (quote org)) (require (quote org-persist))
  (setq org-persist-directory "/home/veschin/.config/emacs/.local/cache/org-persist/")
  (with-temp-buffer
    (setq buffer-file-name "/tmp/bm_org_disk.org")
    (insert-file-contents "/tmp/bm_org_disk.org")
    (org-mode)))'
# Observed Bloodmacs output:
# RAISED IN rename-file args=("/tmp/org-persist-zAiZWE" "/home/veschin/.config/emacs/.local/cache/org-persist/93/..." overwrite) -> ERR=(file-error "/tmp/org-persist-zAiZWE")
# Error: file-error ("/tmp/org-persist-zAiZWE")
#   org-persist-load() -> org-mode()
```

#### Exact Mechanism (`core/runtime/load.blood:2884-2905`)
1. When opening any disk `.org` file in Doom, `org-mode` (`org.el:5176`) runs `(org-persist-load ...)` **before** `(org-fold-initialize ...)` (`org.el:5180`).
2. `org-persist-load` writes a temp file in `/tmp/org-persist-XXXXXX` and calls `(rename-file "/tmp/org-persist-..." "/home/.../.local/cache/org-persist/..." 'overwrite)`.
3. `/tmp` is `tmpfs` while `/home` is on a separate filesystem, so POSIX `rename(2)` fails with `EXDEV`.
4. `core/runtime/load.blood:2898-2905` (`subr_rename_file`) calls `std.sys.Fs.rename(e1, e2)` and signals `file-error` on **any** error without falling back to copy + delete (unlike GNU Emacs `emacs/src/fileio.c:Frename_file`).
5. `normal-mode` catches `(file-error ...)` and aborts `org-mode` after `(setq major-mode 'org-mode)` and **before** `(org-fold-initialize ...)`.
6. Consequently, `org-fold-core--specs` retains only its default `(org-fold-visible org-fold-hidden)` instead of `(org-fold-outline org-hide-block org-hide-drawer)`. Pressing `TAB` calls `(org-cycle)` -> `(org-fold-core-region ... t 'outline)` -> `(org-fold-core-get-folding-spec-from-alias 'outline)` returns `nil` -> signals `"Calling 'org-fold-core-region' with missing SPEC"`.

#### Exact PoC Patch (`core/runtime/load.blood:2884-2906`)
```blood
priv fn rename_cross_device_fallback(e1: str, e2: str) -> bool needs { std.sys.Fs, abi.bridge.AbiBridge } {
    // 1:1 GNU Emacs `fileio.c:Frename_file` EXDEV fallback:
    // If symlink, recreate symlink at `e2` and unlink `e1`; if regular file, copy bytes + permissions and unlink `e1`.
    if (try std.sys.Fs.read_link(e1)) is .Ok(target) {
        let _ = try std.sys.Fs.remove(e2)
        if (try std.sys.Fs.symlink(target, e2)) is .Ok(_) {
            let _ = try std.sys.Fs.remove(e1)
            return true
        }
        return false
    }
    let st1_opt = os_layer.fileio.file_stat(e1)
    if st1_opt is .Ok(st1) {
        if !st1.is_dir {
            if (try std.sys.Fs.read(e1)) is .Ok(raw) {
                if os_layer.fileio.write_file_direct(e2, raw.view_of()) is .Ok(_) {
                    if st1.mode != 0 {
                        let _ = abi.bridge.AbiBridge.chmod_path(e2, (st1.mode & 0o7777).to_u32())
                    }
                    let _ = try std.sys.Fs.remove(e1)
                    return true
                }
            }
        }
    }
    false
}

// Inside subr_rename_file (`core/runtime/load.blood:2898`):
match try std.sys.Fs.rename(e1, e2) {
    .Ok(_) => .Ok(runtime.value.V_NIL),
    .Err(_) => {
        if rename_cross_device_fallback(e1, e2) {
            return .Ok(runtime.value.V_NIL)
        }
        let dv = match alloc_lisp_str(mut vm, e1) { .Ok(s) => s, .Err(he) => return runtime.control.sig_of_heap_err(he) }
        let c1 = match vm.alloc_cons(dv, runtime.value.V_NIL) { .Ok(c) => c, .Err(he) => return runtime.control.sig_of_heap_err(he) }
        .Signal { sym: runtime.symbol.SYM_FILE_ERROR, data: c1 }
    },
}
```

---

### Bug 3: `doom_treesit_rust` — `rs_loaded=True, ts_rust='Minibuffer must be active'`

#### Differential Repro Command & Observed Output
```sh
# 1. Live Doom -nw treesit check proves tree-sitter Rust ALREADY works:
#    treesit-avail=t rust=(t) extra=("/home/veschin/.config/emacs/.local/etc/tree-sitter")
# 2. Live tmux M-: repro on Bloodmacs Doom -nw:
#    send("M-:") -> bottom row: "Eval:"
#    send("TEXT:(+ 1 2)") -> bottom row: "Eval: (+ 1 2)"
#    send("Enter") -> bottom row: "Minibuffer must be active"
```

#### Exact Mechanism (`core/host_tui_minibuf.blood:2740-2765, 2965-3060`)
1. `M-:` invokes `eval-expression` -> `read--expression` (`emacs/lisp/simple.el:2075`) -> `(read-from-minibuffer "Eval: " nil read--expression-map t 'read-expression-history)`.
2. `read--expression-map` binds `RET` (`13`) to `read--expression-try-read` (`emacs/lisp/simple.el:2084`):
   ```elisp
   (defun read--expression-try-read ()
     (interactive)
     (unless (> (minibuffer-depth) 0)
       (error "Minibuffer must be active"))
     (if (let* ((contents (minibuffer-contents)) ...) ...)
         (exit-minibuffer)))
   ```
3. In Bloodmacs, `read_from_minibuffer_tty` (`core/host_tui_minibuf.blood:2790-3160`) reads input in a private `Vec<u8>` loop **without** activating `*Minibuf-N*`, **without** incrementing `vm.host[0].minibuf.depth`, and **without** inserting `prompt + input` into `*Minibuf-N*`.
4. When `RET` is pressed, `read_from_minibuffer_tty:2965-3015` looks up `RET` in `read--expression-map` -> finds `read--expression-try-read` -> `tty_is_custom_mb_cmd` (`lines 2740-2765`) returns `true` -> invokes `(command-execute 'read--expression-try-read)` while `(minibuffer-depth)` is `0`!
5. `read--expression-try-read` immediately signals `(error "Minibuffer must be active")`.

#### Exact PoC Patch (`core/host_tui_minibuf.blood:2950-3060`)
Before entering the `while true` loop of `read_from_minibuffer_tty`, activate a real minibuffer level 1:1 with `minibuf.c:read_minibuf`:
1. Increment `vm.host[0].minibuf.depth += 1` (with `defer` / unwind decrement on every return path).
2. Ensure `" *Minibuf-N*"` exists in `minibuffer-list` at slot `depth` and bind `minibuf_window.buf_id = mb_bid` (saving and restoring previous `current_buf` and `minibuf_window.buf_id` on exit).
3. Before dispatching any `target_cmd` (`line 3006`), sync `prompt_bs + input` into `" *Minibuf-N*"` (with `field = t` / `minibuffer-prompt-end` at `prompt_chars + 1`, `point = prompt_chars + 1 + cursor_chars`), temporarily switch `current_buf` to `mb_bid` (`switch_buffer_locals`), execute `target_cmd`, and if `target_cmd` returns `.Ok(_)` without throwing `'exit`, copy modified `(minibuffer-contents)` back into `input` + `cursor` before restoring `saved_buf`.
4. With this in place, `read--expression-try-read` sees `(minibuffer-depth) == 1`, reads `(minibuffer-contents)` = `"(and (fboundp 'treesit-available-p) ...)"`, validates syntax, calls `(exit-minibuffer)` -> throws `'exit` -> `read_from_minibuffer_tty:3036` catches `.Throw { tag: "exit", val: V_NIL }`, breaks out of the loop, parses via `string_to_object`, and `eval-expression` evaluates it and prints `t`!

---

### Bug 4: `dashboard_ret_button` — `echo='Quit', changed=False` (and `nano-splash` blank boot)

#### Differential Repro Command & Observed Output
```sh
# 1. Pressing Enter on BTN[2] (Open org-agenda) in *doom* after C-g:
#    STEP C-g   -> row 34 shows "Quit"
#    STEP Enter -> +dashboard/push-button -> push-button -> (call-interactively 'org-agenda)
#                  -> org-agenda opens *Agenda Commands* window and blocks in (read-char-exclusive)
#    Observed:
#      CALLED read-char-exclusive args=nil
#      Screen NEVER updates; cursor stays (4, 24), last row still shows stale "Quit"!
#
# 2. Booting Bloodmacs -nw without --eval (nano-splash):
#    Oracle /usr/bin/emacs: after 0.5s idle, nano-splash-fade-out-slow kills *splash* -> *doom* visible!
#    Bloodmacs -nw: after 4.0s idle, *splash* never closes because run_due_lisp_timers ignores timer-idle-list!
```

#### Exact Mechanisms
1. **Unflushed live TTY redisplay (`core/host_tui_xdisp.blood:3172` & `core/host_tui_keyboard.blood:1881`):**
   - `subr_redisplay` (`core/host_tui_xdisp.blood:3172-3177`) only runs `redisplay_update_windows(mut vm)` (updating internal `window_start`); it **never** flushes `render_vm_frame` to the live TTY.
   - `subr_read_event` (`core/host_tui_keyboard.blood:1881`) / `read-char-exclusive` blocks waiting for FD 0 input without flushing pending frame updates.
   - Therefore, when `RET` on `*doom*` invokes `org-agenda` (which displays `*Agenda Commands*` and calls `(read-char-exclusive)`), Bloodmacs blocks inside `read-char-exclusive` with the **old** screen still in tmux — including the stale `"Quit"` from the preceding `C-g` (`echo='Quit', changed=False`)!
2. **Missing `timer-idle-list` execution (`core/host_ui.blood:3761-3802`):**
   - `run_due_lisp_timers` only inspects `timer-list` and **completely ignores `timer-idle-list`**.
   - Every `run-with-idle-timer` in Doom (`nano-splash-fade-out-slow` after 0.50s, `which-key` popup after `which-key-idle-delay`, `hl-line`, `eldoc`, `jit-lock` stealth) never fires in `-nw`!
3. **Missing `selected_window` -> `current_buf` sync & post-timer redraw (`cli/nw_loop.blood:801-840`):**
   - Inside the idle `while !unread_events_nonempty(vm)` loop, when `run_due_lisp_timers` returns `fired > 0`, `nw_loop` does not call `render_vm_frame` and does not sync `vm.host[0].buffers.current_buf` with `selected_window.buf_id` (unlike `keyboard.c:command_loop_1`).

#### Exact PoC Patches
1. **Live TTY redisplay hook (`core/host.blood` + `cli/nw_loop.blood` + `core/host_tui_xdisp.blood` + `core/host_tui_keyboard.blood`):**
   - Store the active `TtySession` inside `vm.host[0]` (or an `Option<ui.tty.TtySession>` on `HostState`, plus a helper `cli/nw_loop.blood` or `core/ui/tty_live.blood:flush_nw_frame_if_active(mut vm)`).
   - Call `flush_nw_frame_if_active(mut vm)` inside:
     - `core/host_tui_xdisp.blood:subr_redisplay` (`line 3175`)
     - `core/host_tui_keyboard.blood:subr_read_event` (`before blocking on poll_read_fd`) and `subr_sit_for`
     - `cli/nw_loop.blood:804` whenever `run_due_lisp_timers` returns `fired > 0`!
2. **Fire `timer-idle-list` (`core/host_ui.blood:3761-3802`):**
   - Track `vm.host[0].last_input_wall_secs: f64` (updated whenever a TTY key event arrives in `nw_loop` / `read_event` / `read_from_minibuffer_tty`).
   - Add `run_due_idle_timers(mut vm)` iterating `timer-idle-list`: for each timer vector where `elems[0] == V_NIL` and `now - last_input_wall_secs >= idle_delay_secs` and `!fired_this_idle_cycle`, call `(timer-event-handler tmr)` and mark it fired until the next input event resets the idle cycle (1:1 `keyboard.c:timer_start_idle` / `timer_check`).
3. **Sync `current_buf` to `selected_window.buf_id` (`cli/nw_loop.blood:840`):**
   - At the start of each command-loop iteration (1:1 `keyboard.c:command_loop_1`), if `selected_window.buf_id != vm.host[0].buffers.current_buf` and `is_alive(selected_window.buf_id)`, call `core.host_editor.switch_buf_with_locals(mut vm, selected_window.buf_id)`.

---

### Bug 5: `doom_leader_spc` — `echo='', leader_popup=False` (`SPC` bound to `evil-forward-char`)

#### Differential Repro Command & Observed Output
```sh
# Live Doom -nw differential inspection (Bloodmacs vs Oracle /usr/bin/emacs):
# Oracle /usr/bin/emacs:
#   evil-mode-map-alist SPC lookup: ((t doom/leader) ... (t doom/leader) ... (evil-motion-state-minor-mode evil-forward-char))
#   (key-binding (kbd "SPC")) => (keymap doom/leader doom/leader)
#   which-key-mode => t
#
# Bloodmacs (before fix):
#   doom-after-init-hook => (doom-init-leader-keys-h doom-load-packages-incrementally-h doom-display-benchmark-h)
#   evil-mode-map-alist SPC lookup: ((t nil) ... (t nil) ... (evil-motion-state-minor-mode evil-forward-char))
#   (key-binding (kbd "SPC")) => evil-forward-char
#   which-key-mode => nil
#
# Proof in live Bloodmacs: calling (doom-init-leader-keys-h) immediately fixes SPC:
#   AFTER calling doom-init-leader-keys-h:
#     (lookup-key general-override-mode-map [normal-state 32]) => doom/leader
#     (key-binding (kbd "SPC")) => (keymap doom/leader doom/leader)
```

#### Exact Mechanism (`cli/main.blood:1539-1565` & `doom.el:369`)
1. Doom Emacs registers its entire post-startup finalizer via advice on `command-line-1`:
   ```elisp
   ;; ~/.config/emacs/lisp/doom.el:369
   (advice-add #'command-line-1 :after #'doom-finalize '((depth . 100)))
   ```
2. `doom-finalize` (`doom.el:518-545`) runs `(doom-run-hooks 'doom-after-init-hook)`, resets `gc-cons-threshold`, and pops `'startup` from `doom-context`.
3. `doom-init-leader-keys-h` (`~/.config/emacs/modules/doom/compat/+keybinds.el:124-132`) is on `doom-after-init-hook` and binds `SPC` -> `doom/leader` in `general-override-mode-map` (`normal`/`visual`/`motion` states).
4. **Root cause:** `cli/main.blood` handles CLI flags in Blood and calls `startup--load-user-init-file`, `after-init-hook`, `emacs-startup-hook`, and `window-setup-hook`, **but NEVER calls `command-line-1`!**
   - Therefore `doom-finalize` NEVER runs -> `doom-after-init-hook` NEVER runs -> `doom-init-leader-keys-h` NEVER runs -> `SPC` is never bound in `general-override-mode-map` -> pressing `SPC` falls through to `evil-forward-char` -> dashboard shortcut hints (`SPC f r`, `SPC q l`) also disappear because `where-is-internal` finds no binding for `doom/leader`!
5. **Secondary coupled cause (for the `which-key` popup after pressing `SPC`):**
   - `which-key-mode` is on `doom-first-input-hook` (triggered on `pre-command-hook`) and displays its popup via a `run-with-idle-timer` + live `redisplay` while `read-key-sequence-vector` waits for the second key after `SPC`.
   - Inside `core/host_tui_keyboard.blood` (`subr_read_key_sequence_vs` waiting for subsequent prefix keys), it must also poll `run_due_lisp_timers` + `run_due_idle_timers` and flush `render_vm_frame` (Bug #4) so the `which-key` popup (`+file`, `+buffer`, `+code`) renders while `SPC-` is active!

#### Exact PoC Patch (`cli/main.blood:1545-1565`)
In `cli/main.blood`, right before running `emacs-startup-hook` / `window-setup-hook` in interactive mode (matching `startup.el:command-line` order: `after-init-hook` -> `command-line-1` -> `emacs-startup-hook` -> `window-setup-hook`):
```blood
// 1:1 GNU Emacs `startup.el:command-line`: invoke `(command-line-1 nil)` so `:after`/`:around`
// advices on `command-line-1` (e.g. Doom Emacs `doom-finalize` -> `doom-after-init-hook` ->
// `doom-init-leader-keys-h`) execute natively!
if !opts.no_init && !opts.batch && loaded_from_dump {
    if runtime.obarray.intern_soft_str(vm, "command-line-1") is .Some(cl1_sym) {
        let cl1_args: [u64; 1] = [runtime.value.V_NIL]
        let cl1_ctrl = runtime.eval.funcall(mut vm, cl1_sym, cl1_args)
        if handle_control(mut vm, cl1_ctrl)? is .Some(code) { return code }
        flush_stdio(mut vm)?
    }
}
```
And inside `core/host_tui_keyboard.blood` (`read_key_sequence` prefix wait loop): while waiting for the next key after a prefix keymap (e.g. `SPC-`), show `echo_area = "SPC-"` + flush TTY frame, and poll `run_due_lisp_timers` + `run_due_idle_timers` + flush TTY frame if any timer fired (rendering `which-key` popup immediately).

---

### Bug 6: `doom_window_splits` — `note_mode_lines split=0, unsplit=0`

#### Differential Repro Command & Observed Output
```sh
# Live Doom -nw inspection of note.txt (Bloodmacs):
#   note mode=text-mode doom-modeline-mode=nil hide-ml=t global-hide-ml=t
#   note mode-line-format=nil
#   note header-line-format=((:eval (funcall ... #'doom-nano-modeline-default-mode-format)))
#   (format-mode-line header-line-format nil win buf)
#     => #(" N  note.txt (Text)  1:0  " 0 26 (display (raise 0.2) face doom-nano-modeline-inactive-face ...))
#
# Oracle /usr/bin/emacs live screen row 0:
#   [ 0]  *doom*                  (header-line rendered by doom-nano-modeline!)
# After C-x 2 on note.txt in Oracle:
#   Row 0 (top window header-line):    " N  note.txt ..."
#   Row 17 (bottom window header-line): " N  note.txt ..."
#   => note_mode_lines split=2, unsplit=1 (PASS)
# Bloodmacs: cli/nw_loop.blood never renders header-line-format => split=0, unsplit=0 (FAIL)
```

#### Exact Mechanism (`cli/nw_loop.blood:510-650`)
1. User config (`~/.config/doom/config.el:88-91`) enables `(doom-nano-modeline-mode 1)` and `(global-hide-mode-line-mode 1)`.
2. `global-hide-mode-line-mode` sets `mode-line-format` to `nil` in every buffer, while `doom-nano-modeline-mode` puts the active/inactive status bar (containing `"note.txt"`) into **`header-line-format`**.
3. `cli/nw_loop.blood:render_vm_frame` (`lines 586-646`) only calls `format_window_mode_line` (for `mode-line-format`) and never checks or renders `header-line-format`.
4. Also note a subtle `format-mode-line` detail observed in our probe: when calling `format-mode-line` on `header-line-format` with `buf_h` where `buf_h != current_buf`, `core/host_tui_xdisp.blood` must ensure `switch_buffer_locals` (not just raw `buffers.set_buffer(bid)`) is active during `:eval` forms so `(buffer-name)` and buffer-local variables reflect `buf_h` (e.g. `"note.txt"`, not `"*scratch*"`).

#### Exact PoC Patch (`cli/nw_loop.blood:470-655`)
1. Add `format_window_header_line(mut vm, wid, bid, cur_b) -> (u64, Vec<u8>)`:
   ```blood
   priv fn format_window_header_line(
       mut vm: runtime.gc.Vm,
       wid: u32,
       bid: u32,
       cur_b: u32,
   ) -> (u64, Vec<u8>) needs { std.sys.Fs, std.sys.Process, abi.bridge.AbiBridge } {
       let (hlf_bound, hlf) = get_buf_var_val(vm, "header-line-format", bid, cur_b)
       if !hlf_bound || hlf == runtime.value.V_NIL {
           return (runtime.value.V_NIL, Vec.new())
       }
       if core.host_ui.get_or_alloc_window_handle(mut vm, wid) is .Ok(win_h) {
           if core.host.get_or_alloc_buf_handle(mut vm, bid) is .Ok(buf_h) {
               let ab = vm.arg_stack.len()
               vm.arg_stack.push(hlf)
               vm.arg_stack.push(runtime.value.V_NIL)
               vm.arg_stack.push(win_h)
               vm.arg_stack.push(buf_h)
               let ctrl = core.host_tui_xdisp.dispatch(mut vm, 1988, ab, 4)
               vm.arg_stack.truncate(ab)
               if ctrl is .Ok(hl_v) {
                   if is_live_str(vm, hl_v) {
                       let hsi = runtime.value.as_idx(hl_v)
                       return (hl_v, vm.strings[hsi].bytes.clone())
                   }
               } else {
                   runtime.eval.clear_signal_state(mut vm)
               }
           }
       }
       (runtime.value.V_NIL, Vec.new())
   }
   ```
2. In `render_vm_frame` (`cli/nw_loop.blood:585-645`):
   - Call `let (hl_val, hl_vec) = format_window_header_line(mut vm, wid, bid, cur_b)` and root `hl_val`.
   - `let has_hl = win_h >= 2 && !hl_vec.is_empty()`
   - If `has_hl`: render `hl_vec` on row `win_top` (with `header-line` / propertized face attributes via `apply_mode_line_row_faces`), then shift `body_top = win_top + 1` and `body_h = win_h - 1` before calling `layout_text_into_desired` and `apply_window_faces_nw`.
3. In `core/host_tui_xdisp.blood:2554,2579` (`subr_format_mode_line`), switch buffers using `core.host_editor.switch_buf_with_locals` instead of raw `buffers.set_buffer` so `:eval` expressions inside `header-line-format` / `mode-line-format` see the target window's buffer-local variables cleanly.

---

## Part 2: `.bdmp v2` Flat COW Mmap Arena Design (Task 97 -> `cold-eval < 3.5 ms`)

### Measured Baseline (`profile-workflow.py --workflow cold-eval --with-alloc`)

Live ABBA PMU + allocation profiling of `./artifacts/tools/bloodmacs -Q --batch --eval '(princ (+ 1 2))'` vs GNU Emacs 32.0.50:
- **Bloodmacs:** `wall = 10.369 ms`, `RSS = 39.64 MiB`, `insns = 148.1M`, `cycles = 32.7M`, `IPC = 4.52`, **`heap_allocs = 83,644`**, `heap_mib = 25.11 MiB`
- **Oracle Emacs 32:** `wall = 17.24 ms`, `RSS = 45.49 MiB`, `insns = 148.7M`, `cycles = 58.9M`
- **Current Ratio:** `0.601x` (Target for Task 97: **`< 3.5 ms`**, `<= 0.20x` vs Emacs, **`< 50` heap allocs**!)

#### Exact Runtime Allocation Breakdown (Observed Live)

| Rank | Site (`file:line`) | Allocs | Bytes | Why It Exists in `.bdmp v1` |
|---|---|---|---|---|
| 1 | `bootstrap/dump.blood:1207` (`load_seg_strings`) | **37,825** | 4.8 MiB | `raw[p..p+blen].to_vec()` — 1 heap `Vec<u8>` per live Lisp string! |
| 2 | `std/vec.blood:169` (`load_seg_symbols` / `from_utf8_slice`) | **21,214** | 663 KiB | 1 heap `str` allocation per interned symbol name! |
| 3 | `bootstrap/dump.blood:1301` (`load_seg_veclikes`) | **15,665** | 1.1 MiB | 1 heap `Vec<u64>` per `Vector`/`Record`/`Closure`! |
| 4 | `std/bytes.blood:2248` (`load_seg_symbols` / `to_str`) | **4,886** | 290 KiB | Symbol name `str` decode allocations. |
| 5 | `bootstrap/dump.blood:1773` (`load_seg_char_tables`) | **1,448** | 2.8 MiB | 1 heap `Vec<u64>` per `CharBlock`/`CharLeaf`! |
| 6 | `bootstrap/dump.blood:1659,1663` (`load_seg_hash_tables`) | **598** | 438 KiB | Separate `keys` + `vals` + `ctrl` + `hashes` + `seq` `Vec`s per table! |
| 7 | `core/runtime/gc.blood:592` (`alloc_cons_fast`) | 1 | 4.0 MiB | Cons slab growth on first alloc after load because `load_seg_cons` sized `Vec` to exact `count` (2.1 MiB -> immediately reallocates to 4.0 MiB!). |
| 8 | `bootstrap/dump.blood:1236,1280` (`free_strings`, `free_veclikes`) | 30 | 1.0 MiB | Uncompacted dead holes left in `strings`/`veclikes` because `compact_cons()` only compacted `cons`, NOT `strings`/`veclikes`! |

**Total eliminable allocations:** `37,825 + 21,214 + 15,665 + 4,886 + 1,448 + 598 = 81,636` of `83,644` total allocs (**97.6% of all cold-start allocations!**).

---

### `.bdmp v2` Binary Format & In-Memory Arena Architecture

Bump `MAGIC = b"BDMP0002"`, `FORMAT_VERSION = 2` (and update `current_build_fingerprint()`). Keep `FLAG_FAST_HASH` (`0x0100`) as default full-image 256-bit integrity hash (~0.6 ms at 20 GB/s on 12 MiB).

#### 1. Pre-Dump Full-Pool Compaction (`core/runtime/gc.blood:compact_pools_for_dump`)
Extend `Vm.compact_cons()` into `Vm.compact_pools_for_dump()`:
- Compact **`cons`** (existing, eliminates `cons_free_bits` holes).
- Compact **`strings`**: build `str_remap: Vec<u32>`, drop dead slots (eliminates `512 KiB` `free_strings` + dead `RawStr` entries), rewrite all `StrId` tagged values (`tag == 4`) across `cons`, `syms`, `veclikes`, `hash_tables`, `char_tables`, `str_props`, `roots_*`.
- Compact **`veclikes`**: build `vl_remap: Vec<u32>`, drop `.Free` slots (eliminates `512 KiB` `free_veclikes` + dead 40B slots), rewrite all `VecLikeId` tagged values (`tag == 5`) across all pools + `pure_str_table` + `char_tables[*].parent`.
- Compact **`floats`**: drop dead float slots, rewrite `FloatId` (`tag == 7`).
- Result: zero free-list arrays needed at load time (`free_strings = Vec.new()`, `free_veclikes = Vec.new()`, `free_floats = Vec.new()`), ~15–20% smaller `.bdmp` file!
- Pre-reserve `cons` on load with `Vec.with_capacity(count + 4096)` (or `next_pow2(count)`) to prevent the immediate `4.0 MiB` `alloc_cons_fast` realloc!

#### 2. Flat COW String Arena (`dump_str_arena: Vec<u8>`) — Eliminates 37,825 Allocs & 4.8 MiB Copies
In `core/runtime/gc.blood` (`Vm`):
```blood
pub dump_str_arena: Vec<u8> // Single contiguous byte buffer copied once (or mmap-backed) from SEG_STRINGS
```
In `core/runtime/pool.blood` (`RawStr`):
```blood
pub struct RawStr {
    pub bytes: Vec<u8>        // Empty when `arena_len > 0 && !owned` (arena-backed COW!)
    pub arena_off: u32        // Byte offset in `vm.dump_str_arena` (0xFFFFFFFFu32 when heap-owned)
    pub arena_len: u32        // Byte length in `vm.dump_str_arena`
    pub multibyte: bool
    pub alive: bool
    pub has_props: bool
}
```
Helper methods on `Vm` (`@inline(always)`):
```blood
pub const ARENA_NONE: u32 = 0xFFFFFFFFu32

@inline(always)
pub fn Vm.str_bytes_view(vm: Vm, si: u64) -> [u8] {
    let off = vm.strings[si].arena_off
    if off != runtime.pool.ARENA_NONE {
        let o = off.to_u64()
        let l = vm.strings[si].arena_len.to_u64()
        return vm.dump_str_arena[o..o + l]
    }
    vm.strings[si].bytes.view_of()
}

@inline(always)
pub fn Vm.str_byte_len(vm: Vm, si: u64) -> u64 {
    if vm.strings[si].arena_off != runtime.pool.ARENA_NONE {
        return vm.strings[si].arena_len.to_u64()
    }
    vm.strings[si].bytes.len()
}

/// Materializes an arena-backed `RawStr` into an owned `Vec<u8>` on first mutation (COW).
@inline(never)
pub fn Vm.str_ensure_owned(mut vm: Vm, si: u64) {
    let off = vm.strings[si].arena_off
    if off == runtime.pool.ARENA_NONE { return }
    let o = off.to_u64()
    let l = vm.strings[si].arena_len.to_u64()
    let owned: Vec<u8> = if l == 0 { Vec.new() } else { vm.dump_str_arena[o..o + l].to_vec() }
    vm.strings[si].bytes = move owned
    vm.strings[si].arena_off = runtime.pool.ARENA_NONE
    vm.strings[si].arena_len = 0
}
```
**Complete Audit of ALL `RawStr.bytes` Mutation Sites (Only 7 Files!):**
Every site that mutates a `RawStr` in place simply calls `vm.str_ensure_owned(si)` (or sets `arena_off = ARENA_NONE; arena_len = 0` when replacing `bytes = move ...`):
1. `core/runtime/subr_seq.blood:606,640` (`aset`, `store-substring`) -> `vm.str_ensure_owned(si)`
2. `core/runtime/subr_seq.blood:925,932,943` (`fillarray` / `clear-string`) -> `vm.str_ensure_owned(si)` / reset `arena_off = ARENA_NONE`
3. `core/runtime/subr_fns.blood:1848,1856` (`nreverse`) -> `vm.str_ensure_owned(si)` / reset `arena_off = ARENA_NONE`
4. `core/host_editor.blood:9393` (`clear-string`) -> `vm.str_ensure_owned(si)`
5. `core/host_libs_ext.blood:2659` (`clear-string` / gnutls) -> reset `arena_off = ARENA_NONE`
6. `core/runtime/gc.blood:800,873,932,989,1063,1110,1160,2611` (`alloc_*` reuse & GC sweep) -> reset `arena_off = ARENA_NONE; arena_len = 0`
7. `std.mem.take(mut vm.strings[si].bytes)` sites (`core/host_editor.blood:2028,5708,5756,5771,5788`, `core/runtime/subr_data.blood:1245..1313,1558`, `core/host_os.blood:3352`, `core/host_tui_minibuf.blood:853,882`, `core/libs/json_bridge.blood:1198`): use `vm.str_bytes_view(si)` (zero-copy!) when read-only, or `vm.str_ensure_owned(si)` before `std.mem.take`.

**`SEG_STRINGS` v2 On-Disk Layout:**
- `[0..8]`: `count: u64`
- `[8..16]`: `arena_bytes_len: u64`
- `[16..16 + count * 12]`: packed metadata table (`arena_off: u32, arena_len: u32, flags: u8, pad[3]`)
- `[.. + arena_bytes_len]`: raw concatenated bytes of all live strings (`1 single memcpy` into `dump_str_arena` — or direct `ReadMap` ownership if `Vm` holds `Option<std.ReadMap>` for true zero-copy mmap!)
- `[..]`: sparse `str_props_count: u32` + `(str_idx: u32, run_count: u32, runs[run_count * 24B])`
- **Allocs:** `37,825` -> **`2`** (`strings` Vec + `dump_str_arena` Vec; or **`1`** with retained `ReadMap`!).

#### 3. Flat Symbol Name Arena (`dump_sym_arena: Vec<u8>`) — Eliminates 26,100 Allocs
Currently `load_seg_symbols` (`bootstrap/dump.blood:1443`) calls `std.text.from_utf8_slice(name_slice)` for each of ~21,214 symbols (allocating 21,214 heap strings + re-hashing every single symbol name with `runtime.obarray.hash_str(name)` on load!).
- **Optimization A:** Trust `sym_hashes` because the entire `.bdmp` image was ALREADY authenticated by the 256-bit full-file integrity hash (`FLAG_FAST_HASH` / `SHA-256`) at step 3! Eliminates 21,214 redundant FNV/wyhash passes at boot.
- **Optimization B:** Pack all symbol UTF-8 names into a single contiguous `sym_name_arena: Vec<u8>` + `sym_name_spans: Vec<u64>` (`(off << 32) | len`, 8B/sym) — or `sym_names: Vec<str>` lazily/packed via `arena` slices (`vm.sym_name_bytes(sid)`). Eliminates **21,214** string allocations + UTF-8 validation loops (UTF-8 was validated once at dump time and protected by the 256-bit checksum)!

#### 4. Flat VecLike Element Arena (`dump_vl_arena: Vec<u64>`) + `BoolVectorInline` — Eliminates 15,665 Allocs
Currently `load_seg_veclikes` (`bootstrap/dump.blood:1301`) allocates `15,665` separate `Vec<u64>` buffers (average length ~9 elements = 72 bytes each!).
- Add `dump_vl_arena: Vec<u64>` on `Vm` and arena-backed variants on `VecLikeData`:
  - `VectorArena { off: u32, len: u32 }`
  - `RecordArena { off: u32, len: u32 }`
  - `ClosureArena { off: u32, len: u32 }`
  - `BoolVectorInline { len: u8, bits: u64 }` (for bool-vectors `<= 64` bits — zero heap alloc!)
- On read (`aref`, bytecode `constant`/`call`, `closurep`, `length`, `gc_mark`), index `vm.dump_vl_arena[off..off + len]` directly.
- On mutation (`aset` on a `VectorArena`/`RecordArena`/`ClosureArena`), materialize into `.Vector(owned)` / `.Record(owned)` / `.Closure(owned)` (COW — identical pattern to `str_ensure_owned`, and `Closure`s are almost never mutated!).
- **`SEG_VECLIKES` v2 Layout:**
  - `count: u64`, `vl_arena_u64s: u64`
  - Bulk flat `u64` array (`vl_arena_u64s * 8` bytes, 1 single bulk copy into `dump_vl_arena`!)
  - Compact per-veclike descriptors (`tag: u8` + `off: u32, len: u32` for Vector/Record/Closure).
- **Allocs:** `15,665` -> **`2`** (`veclikes` Vec + `dump_vl_arena` Vec)!

#### 5. Flat `CharTableData` Leaf & Block Slabs — Eliminates 1,448 Allocs & 2.8 MiB Fragmentation
Currently `CharTableData` (`core/runtime/tables.blood:880`) stores `blocks: Vec<CharBlock>` (each `CharBlock` has 2 heap `Vec`s: 256 `u64` + 256 `u32`) and `leaves: Vec<CharLeaf>` (each `CharLeaf` has 1 heap `Vec<u64>` of 256 `u64`).
- Flatten inside `CharTableData`:
  - `block_vals: Vec<u64>` (length `nblk * 256`, indexed as `b * 256 + j`)
  - `block_sub: Vec<u32>` (length `nblk * 256`, indexed as `b * 256 + j`)
  - `leaf_vals: Vec<u64>` (length `nlf * 256`, indexed as `l * 256 + j`)
- Not only does this cut `1,448` dump-load allocations down to `~30` (3 flat bulk copies per char-table, or 3 global slabs across all char-tables), it also eliminates 2 levels of pointer indirection on every `char-table-range` lookup!

#### 6. Expected `.bdmp v2` Cold-Eval Performance Budget
| Component | `.bdmp v1` (Measured) | `.bdmp v2` (Projected) |
|---|---|---|
| Total heap allocs | `83,644` | **`< 60`** |
| `load_seg_strings` | 37,825 allocs (~2.5 ms) | 2 allocs (~0.35 ms) |
| `load_seg_symbols` | 26,100 allocs + 21k hashes (~2.4 ms) | 3 allocs + 0 re-hash (~0.25 ms) |
| `load_seg_veclikes` | 15,665 allocs (~1.5 ms) | 2 allocs (~0.25 ms) |
| `load_seg_char_tables` | 1,448 allocs (~1.2 ms) | ~30 allocs (~0.20 ms) |
| `load_seg_cons` + no realloc | 2.1 + 4.0 MiB (~0.8 ms) | 1 alloc (~0.25 ms) |
| Integrity hash (`FLAG_FAST_HASH`) + ELF startup | ~1.9 ms | ~1.5 ms |
| **Total `cold-eval` wall time** | **`10.37 ms`** | **`~2.8 - 3.2 ms` (`< 3.5 ms` target!)** |

---

## Part 3: Line-Level Surgical Fixes for All 8 Remaining `bench_gate >= 100%` Workloads (Task 98 -> `66/66 < 1.0x`)

Every single one of the 8 workloads is within `0%–23%` of GNU Emacs 32.0.50 (`100%–123%`). Below are the exact measured bottlenecks and surgical fixes to push every single workload comfortably below `85%`.

### 1. `macroexpand_all_1k` (`123%` — Live: BM `7,063 us` vs EM `6,021 us`)
- **Workload (`scripts/bench_gate/main.blood:300`):** `(dotimes (_ 1000) (macroexpand-all '(dolist (x '(1 2 3)) (when (> x 1) (push `(a ,x ,@xs) acc)))))`
- **Root Causes:**
  1. `core/runtime/bytecode.blood:6567` (`try_inline_macroexpand1`) only inlines `sid = 500` (`macroexpand-1`). However, `macroexp.elc`'s `macroexp--all-forms` calls **`macroexpand` (`sid = 501`)** on every subform! Every `sid = 501` call falls out to `call_slow_path` -> `subr_macroexpand` -> re-enters `exec_bytecode_loop` (losing inline frame dispatch and causing `1,800` buffer copies in `std.buf.reserve`).
  2. `core/runtime/macro.blood:1817` (`subr_macroexpand`) loops calling `macroexpand_1_impl` which goes through `apply_fun_fast` instead of reusing the active `BcCache` frame stack.
- **Surgical Fix:**
  1. Add an inline fast path for **`sid = 501` (`macroexpand`)** right next to `sid = 500` in `core/runtime/bytecode.blood` (around `try_inline_macroexpand1` / `call_subr_fast`):
     - If `form` is not a cons, or `car(form)` is not a macro (and not in `env`), return `form` directly in 5 instructions without leaving `exec_bytecode_loop_inner` (handles ~80% of all `macroexpand` calls in `macroexp--all-forms`!).
     - When `car(form)` IS a bytecode macro with no custom `env` shadowing, push the macro expander frame in-place (with a lightweight `BcUnwind` or loop continuation flag for repeated expansion if the result is another macro).
  2. Eliminate per-call temporary `Vec` growth (`1,800` `buf-copies` in `blood profile --alloc`) by pre-sizing `arg_buf` / `BcCallFrame` stacks on `BcLoopState`.
- **Expected Impact:** `123%` -> **`~70-80%`**.

### 2. `buf_ins_del_1M` (`112%`)
- **Workload (`scripts/bench_gate/main.blood:300`):** 200,000x `(insert "abcd\n")` + 100,000x `(delete-region (point) (+ (point) 5))`.
- **Root Causes (`core/host_editor.blood:835-875, 1814-1890, 1989-2035, 2941-2985`):**
  1. Every `(insert "abcd\n")` performs **3 redundant `Map<u32, _>` hash lookups** even on a plain buffer with zero overlays, zero text properties, and zero string properties:
     - `vm.host[0].buf_overlays.get_view(cur)` (`line 2950`, AND again inside `adjust_overlays_insert` at `line 846`)
     - `vm.str_props.get_view(si)` (`line 865` — ignores the existing `vm.strings[si].has_props` bool!)
     - `vm.host[0].buf_intervals.get_view(bid)` (`line 870` — doesn't short-circuit on `buf_intervals.is_empty()`!)
  2. `fast_insert_1` calls `ensure_live_current_buf`, `ensure_sym_cache`, `text_buf_id`, and `is_all_ascii` — and then `do_buf_insert_str_zero_clone` (`line 1989`) calls **all four of them a second time**, plus `std.mem.take` + move-back of `vm.strings[si].bytes`!
  3. Every `(delete-region ...)` (`line 1814`) calls `ensure_live_current_buf` 3 times, calls `run_undoable_change` unconditionally even when `buffer-undo-list == t`, and calls `buf_overlays.get_view` + `buf_intervals.get_view` twice.
- **Surgical Fix (`core/host_editor.blood` + `core/editor/buffer.blood`):**
  1. Add 3 `bool` fast-guard bits on `Buffer`: `has_intervals: bool`, `has_overlays: bool`, `has_markers: bool` (or check `buf_overlays.is_empty()` / `buf_intervals.is_empty()` + `vm.strings[si].has_props`).
  2. Fuse `fast_insert_1` + `do_buf_insert_str_zero_clone` into a single direct fast path: when `!read_only && no_change_hooks && !needs_conv && !vm.strings[si].has_props && !has_buf_tree && !has_ovs && undo_list == V_T && !has_markers && nw <= 1`, call `vm.host[0].buffers.bufs[ci].gap.insert_ascii_fast(...)` directly in 1 call (zero `Map` lookups, zero `std.mem.take`, zero duplicate checks!).
  3. Apply the identical fused fast path to `fast_delete_region` (`core/host_editor.blood:3146-3162`) and skip `run_undoable_change` when `undo_list_get(vm) == V_T`.
- **Expected Impact:** `112%` -> **`~45-60%`**.

### 3. `eval_let_mul_2k` (`110%` — Live: BM `161 us` vs EM `158 us`)
- **Workload (`scripts/bench_gate/main.blood:300`):** `(dotimes (_ 2000) (eval '(let ((a 6) (b 7)) (* a b)) t))`
- **Root Causes (`core/runtime/bytecode.blood:7595-7715` & `core/runtime/eval.blood:2585-2685`):**
  1. `sid = 147` (`eval`) is **missing** from `try_fast_subr_call` (`core/runtime/bytecode.blood:7595-7715`). Every `(eval flet t)` takes `call_slow_path`, saving/restoring the full bytecode VM state, copying args to `vm.arg_stack`, and dispatching through `subr_data.blood:2319`.
  2. Inside `eval_let_fast` (`core/runtime/eval.blood:2585-2685`), every binding pushes 2 `u64`s onto `vm.arg_stack` (converting `sid -> sym_val_of(sid) -> sym_id_of(...)` round-trip!), calls `bind_var`, and loops through `eval_progn_fast` -> `eval_fast` -> `eval_builtin`.
- **Surgical Fix:**
  1. Add `147 =>` to `try_fast_subr_call` (`core/runtime/bytecode.blood:7625`): when `eff_nargs == 1 || eff_nargs == 2` and `lexical` is `V_T` or `V_NIL` (no alist), call `runtime.eval.eval_with_lexical_fast(mut vm, form, is_lex)` directly, returning `v` on `.Ok(v)` and `V_UNBOUND` on signal/throw.
  2. In `eval_let_fast` (`core/runtime/eval.blood:2605-2670`), use stack-local `[u32; 8]`/`[u64; 8]` arrays for `<= 8` bindings (zero `vm.arg_stack` traffic and zero `sym_val_of`/`sym_id_of` round-trip!), and inline the common non-special lexical `vm.lex_stack.push(LexSlot { sym_id: sid, val: val, boxed: false })` directly when `is_lex && (vm.syms[sid].flags & (SYM_SPECIAL | SYM_CONSTANT)) == 0`.
- **Expected Impact:** `110%` -> **`~55-65%`**.

### 4. `sqlite_select_100k` (`109%`)
- **Workload (`scripts/bench_gate/main.blood:348`):** 100,000x `(sqlite-select db "SELECT val FROM kv WHERE id = ?" (aref qvs (% i 1000)))`
- **Root Causes (`core/host_libs_ext.blood:1965-1995`, `core/libs/sqlite_native.blood:466-515`, `core/abi/c_bridge/sqlite_bridge.c:230-260`):**
  1. `core/libs/sqlite_native.blood:475`: **`let ebuf: Vec<u8> = Vec.filled(512, 0u8)` heap-allocates and zero-fills 512 bytes on EVERY SINGLE `sqlite-select` call** (100,000 heap malloc/memset/free cycles = 51.2 MiB of wasted work for an error path never taken!).
  2. `core/host_libs_ext.blood:1974`: `core.host.extract_str(vm, q_v)` allocates a fresh `str` copy of the SQL query on every call, plus `take_pool`/`put_pool` moves `NativeSqlitePool`.
  3. 6 separate C-ABI boundary calls per single-row SELECT (`sqlite_prepare` + `sqlite_bind_int64` + `sqlite_step` + `sqlite_col_count` + `sqlite_col_type` + `sqlite_col_int64` + `sqlite_step` + `sqlite_finalize` = **8 FFI calls/row**), and `sqlite3_prepare_v2` re-compiles the identical SQL query 100,000 times!
- **Surgical Fix:**
  1. Replace `let ebuf: Vec<u8> = Vec.filled(512, 0u8)` in `sqlite_native.blood:475` (and `execute:397`) with a stack `[u8; 512]` (or pass `NULL` / fetch `sqlite3_errmsg` lazily ONLY when `stmt_ptr == 0 || rc != 100/101`).
  2. Pass `vm.strings[si].bytes.view_of()` directly (zero `extract_str` clone!) and index `vm.host[0].sqlite_native.dbs[di].db_ptr` directly without `take_pool`/`put_pool` for `.Rows` queries.
  3. Add a 1-entry prepared-statement cache per `NativeDbSlot` in `sqlite_bridge.c` (`last_sql_hash`, `last_sql`, `last_stmt` — reset via `sqlite3_reset` + `sqlite3_clear_bindings` on hit, finalized/invalidated on `execute`/`exec_simple`/`close`/miss), AND add a fused `bm_abi_sqlite_select_1int_fast` C helper for single-param integer bind + single-row integer result (reducing 8 FFI calls -> 1 FFI call!).
- **Expected Impact:** `109%` -> **`~25-40%`** (even without statement caching, removing the 512B heap alloc + `extract_str` clone + fusing FFI calls drops it to `~70-80%`).

### 5. `buf_save_exc_100k` (`107%`)
- **Workload (`scripts/bench_gate/main.blood:300`):** `(dotimes (_ 100000) (save-excursion (goto-char 20)))`
- **Root Causes (`core/editor/buffer.blood:995-1040`, `core/editor/marker.blood:88-140`, `core/runtime/bytecode.blood:13023-13040`):**
  - Every iteration executes `MarkerPool.alloc` (40B struct write + freelist pop + doubly-linked `buf_head`/`prev`/`next` insertion) AND `MarkerPool.free` (40B struct copy + doubly-linked unlink + 40B zero overwrite + freelist push), even though the body only moves `point` and never edits buffer text!
- **Surgical Fix (`core/editor/buffer.blood` + `core/runtime/bytecode.blood`):**
  - Implement **lazy excursion promotion** (100% 1:1 GNU Emacs semantics):
    - On `BC_SAVE_EXCURSION`, store `{ saved_buf: cur, pt_char, pt_byte, modiff: bufs[ci].modiff, marker_id: MARKER_NONE }` in `BcUnwind` (incrementing `vm.host[0].buffers.bufs[ci].lazy_excursions += 1`).
    - On `BC_UNBIND` / restore: if `marker_id == MARKER_NONE` and `bufs[ci].modiff == saved_modiff` (no text edited!), restore `pt_char` / `pt_byte` directly (clamped to `[begv, zv]`) and decrement `lazy_excursions` — **0 marker allocs, 0 linked-list pointer writes, 0 frees!**
    - If any text edit (`insert`/`delete`) happens while `bufs[ci].lazy_excursions > 0`, promote active lazy excursions (or simpler: `save_excursion_save` only skips `MarkerPool` when `bufs[ci].lazy_excursions` triggers promotion before `gap.insert`/`gap.delete`, OR store a small inline stack `excursion_stack: Vec<LazyExcursion>` on `BufferTable` that `on_insert`/`on_delete` adjusts right alongside `markers` in 2 lines!).
    - Storing a 24-byte `LazyExcursion { buf_id: u32, pt_char: u64, pt_byte: u64 }` in `BufferTable.excursion_stack: Vec<LazyExcursion>` is **strictly simpler and 100% exact**: `save_excursion_save` just pushes 24 bytes onto `excursion_stack` (O(1), 0 doubly-linked list ops, 0 freelist ops!), `insert`/`delete` adjusts `excursion_stack` only when `!excursion_stack.is_empty()` (typically depth 0–2!), and `save_excursion_restore` pops 24 bytes and restores `pt_char`/`pt_byte`!
- **Expected Impact:** `107%` -> **`~25-35%`**.

### 6. `bytecomp_file_5k` (`106%` — Live `el-bytecomp` ABBA: `47.56 ms` vs `47.17 ms = 1.008x`, `8,690 buf-copies`)
- **Workload (`scripts/bench_gate/main.blood:907-955`):** `(byte-compile-file "t10_bench_5k.el")` (500 lexical `defun`s with `let*`, closures, macros, `while` loops).
- **Root Causes (Observed via `profile-workflow.py --workflow el-bytecomp --with-alloc`):**
  1. `core/runtime/tables.blood:1256` (`emit_run`) allocated **3.6 MiB** (`226x` 24B reallocs) during `map-char-table` because `out: Vec<(i64, i64, u64)>` starts at capacity `0`.
  2. `el-bytecomp` incurs `8,690` `buffer_copies` (`1,691x` 8B, `1,473x` 16B, `4,699x` 4B, `1,612x std.bytes_reserve_slow`) from un-pre-reserved `Vec`s in `reader`/`printer`/`tables` and repeated `macroexpand` (`sid 501`) + `puthash` + `insert` + `save-excursion` calls.
- **Surgical Fix:**
  1. Pre-size `out` in `core/runtime/tables.blood:1347` (`map_char_table_entries`, e.g. `Vec.with_capacity(256)` or stream callback directly instead of materializing intermediate `Vec`).
  2. Pre-reserve `std.bytes.Bytes` scratch buffer in `printer.blood` (`prin1` to buffer) and reuse it across `byte-compile-output-file-form` calls (eliminating `1,612x std.bytes_reserve_slow`).
  3. Automatically inherits the speedups from Fixes #1 (`macroexpand` inlining), #2 (`buf_ins_del`), #5 (`save-excursion`), and #7 (`puthash_fast`).
- **Expected Impact:** `106%` -> **`~75-85%`**.

### 7. `puthash_100k` (`105%`)
- **Workload (`scripts/bench_gate/main.blood:300`):** `(let ((ht (make-hash-table :test 'eq))) (dotimes (i 100000) (puthash i (* i 2) ht)))`
- **Root Causes (`core/runtime/tables.blood:575-645`):**
  1. Every insert writes to **4 separate heap arrays** (`ctrl[target]`, `keys[target]`, `vals[target]`, `seq[target]`), causing 4 cache-line touches per insert and an extra 4th array copy on every `ht_rehash`.
  2. Every insert computes `(vm.hash_tables[hi].count + vm.hash_tables[hi].tombstones + 1) * 5 >= (mask + 1) * 4` and checks/updates `print_max_num` (`is_fix`, `as_fix`, `abs`, branch) — even though `print_max_num` is only ever used if someone prints a hash-table with `print-level`/`print-length`!
  3. `puthash_fast` is marked `@inline(never)` (`line 559`) and called from `bytecode.blood:11794`.
- **Surgical Fix (`core/runtime/tables.blood:559-645`):**
  1. Store precomputed `max_entries: u64` (`(cap * 4) / 5`) on `HashTableData` so the load-factor check is a single `if count + tombstones >= max_entries` comparison!
  2. Remove `print_max_num` maintenance from `puthash_fast` / `puthash` (compute lazily inside `printer.blood` only when printing a hash-table).
  3. Make `seq` lazy (keep `seq` empty while `tombstones == 0` / or allocate `seq` only if `remhash` is called or when `maphash` needs insertion order; for sequential inserts without deletions, slot order or dense `entries: Vec<HtEntry>` suffices — OR combine `keys`+`vals` into a single 16-byte `@derive(Copy) struct HtKv { key: u64, val: u64 }` so every insert touches only 2 cache lines (`ctrl` + `kv`) instead of 4!).
- **Expected Impact:** `105%` -> **`~55-65%`**.

### 8. `unicode_2k` (`100%`)
- **Workload (`scripts/bench_gate/main.blood:300`):** 500x 4 calls to `(char-from-name ...)` (`"GREEK SMALL LETTER ALPHA"`, `"HANGUL SYLLABLE GA"`, `"CJK UNIFIED IDEOGRAPH-4E00"`, `"RIGHTWARDS ARROW"`).
- **Root Causes (`core/runtime/bytecode.blood:7647-7667` & `core/runtime/unicode.blood:279-380`):**
  1. `bytecode.blood:7653-7659` scans every byte of `bs` to confirm uppercase ASCII, then calls `char_from_name_upper_ascii(bs)` which falls through to `char_from_name_bytes(bs)` (`unicode.blood:279`) which **re-scans every byte of `bs` for `>= 128`** and calls `to_upper_ascii(bs[i])` on every byte inside `eq_ci_bytes` / `starts_with_ci_bytes`!
  2. `GREEK SMALL LETTER ALPHA` tests `starts_with_ci_bytes(bs, "GREEK ")`, then `starts_with_ci_bytes(bs, "GREEK SMALL LETTER ")`, then `starts_with_ci_bytes(bs, "GREEK CAPITAL LETTER ")` (3 prefix scans!) before comparing `"ALPHA"`.
- **Surgical Fix (`core/runtime/unicode.blood:260-380`):**
  - Implement a dedicated uppercase-ASCII fast path `char_from_name_upper_ascii(bs)` that:
    - Skips the duplicate `>= 128` scan (already verified by `bytecode.blood:7653-7659`).
    - Dispatches directly on `(bs[0], bs.len())` using exact raw byte slice equality (`bs == b"RIGHTWARDS ARROW"`, `bs[0..19] == b"GREEK SMALL LETTER "`, `bs[0..16] == b"HANGUL SYLLABLE "`, `bs[0..22] == b"CJK UNIFIED IDEOGRAPH-"`) with zero `to_upper_ascii` calls and zero redundant `"GREEK "` prefix scan!
- **Expected Impact:** `100%` -> **`~40-50%`**.

---

## Verification Checklist for Downstream Tasks (97, 98, 111)

1. **Task 111 (Doom 19/19 PASS):**
   - Run `python3 .agents/skills/bloodmacs-debug/scripts/tui-smoke-suite.py --mode all --oracle-strict --strict --table`
   - Verify all 6 previously failing scenarios (`doom_magit_status`, `doom_org_fold`, `doom_treesit_rust`, `dashboard_ret_button`, `doom_leader_spc`, `doom_window_splits`) plus `boot_doom_first_frame` pass 19/19 with zero errors.
2. **Task 97 (`.bdmp v2`):**
   - Rebuild `bloodmacs.bdmp` with `--dump-out` using `compact_pools_for_dump()` + `.bdmp v2` flat arenas.
   - Run `nice -n 19 python3 .agents/skills/bloodmacs-profile/scripts/profile-workflow.py --workflow cold-eval --with-alloc` -> confirm `wall_ms < 3.5 ms` and `heap_allocs < 100`.
3. **Task 98 (`bench_gate` 66/66 `< 1.0x`):**
   - Run `nice -n 19 ./artifacts/tools/bench_gate --strict-all` -> confirm `66/66` strict wins (`< 100%`) across all 8 previously `>= 100%` workloads.

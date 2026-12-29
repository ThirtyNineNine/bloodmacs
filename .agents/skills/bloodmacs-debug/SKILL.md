---
name: bloodmacs-debug
description: "Use when debugging broken Bloodmacs -nw rendering, missing buttons/colors/mode-line, unresponsive keys, startup hangs, Elisp backtraces, or running differential interactive smoke tests on warmed Bloodmacs vs GNU Emacs."
---

HARD GATE: Never assume an interactive feature or TUI fix works from batch unit tests or code inspection. Always run the live PTY/tmux capture and warmed-Emacs differential smoke suite before diagnosing or declaring a bug fixed.

## Dual-Oracle Contract
- **Vanilla `-Q -nw` Oracle:** `artifacts/oracle/install/bin/emacs` (GNU Emacs 32.0.50, `--without-x`, 9 scenarios).
- **Doom `-nw` Oracle:** `--doom-emacs` defaults to `/usr/bin/emacs` (GNU Emacs 31.1 with GTK3/fringe, 15 scenarios) if executable, else falls back to `--emacs`.

## Scripts (absolute paths)

| Script | Purpose | Mutates state? |
|---|---|---|
| `/home/veschin/work/bloodmacs/.agents/skills/bloodmacs-debug/scripts/tui-smoke-suite.py` | Warmed-Emacs differential interactive test suite (9 vanilla + 15 Doom scenarios) | No (temp files in `/tmp/bm_smoke_*` only, cleaned up) |
| `/home/veschin/work/bloodmacs/.agents/skills/bloodmacs-debug/scripts/capture-tui.py` | Live 120x35 `tmux` screen capture (plain + ANSI SGR + cursor + key steps + `--inspect` VM dump) | No |
| `/home/veschin/work/bloodmacs/.agents/skills/bloodmacs-debug/scripts/trace-run.py` | Single-command failure/hang tracer (`stderr`, `execve` tree, `/proc/wchan`, optional `gdb` backtrace) | No |

## Mandatory Debug Protocol (4 Steps)

0. **Run the machine-extracted C-engine & UI parity audit first (never guess missing UI/hook layers):**
   ```sh
   python3 /home/veschin/work/bloodmacs/scripts/engine_parity_audit.py --details
   # Full live check including bench_gate and tui-smoke-suite:
   python3 /home/veschin/work/bloodmacs/scripts/engine_parity_audit.py --with-live
   ```
   Never claim readiness or diagnose missing UI behavior from DEFUN counts alone; inspect the exact `xdisp_props_nw`, `xdisp_props_gui`, `loop_hooks_nw`, `loop_hooks_gui`, `c_callbacks`, `obarray_errors`, `obarray_defvars`, `frame_parameters`, and `config_features` layers.

1. **Run the warmed-Emacs differential smoke suite (and calibrate oracle / planted-bad):**
   ```sh
   python3 /home/veschin/work/bloodmacs/.agents/skills/bloodmacs-debug/scripts/tui-smoke-suite.py --mode all --oracle-strict --table
   # Enforce Bloodmacs pass (exit 1 on any failure):
   python3 /home/veschin/work/bloodmacs/.agents/skills/bloodmacs-debug/scripts/tui-smoke-suite.py --mode vanilla --strict --table
   # Negative calibration (must exit 2 and name failing scenario):
   python3 /home/veschin/work/bloodmacs/.agents/skills/bloodmacs-debug/scripts/tui-smoke-suite.py --mode vanilla --planted-bad
   ```
   Key flags: `--emacs PATH`, `--doom-emacs PATH`, `--strict` (exit 1 if Bloodmacs fails), `--oracle-strict` (exit 1 if Oracle fails), `--planted-bad` (exit 2 negative calibration).

2. **Capture live side-by-side PTY screen + Elisp state:**
   ```sh
   python3 /home/veschin/work/bloodmacs/.agents/skills/bloodmacs-debug/scripts/capture-tui.py --inspect --wait 15
   # Or vanilla -Q:
   python3 /home/veschin/work/bloodmacs/.agents/skills/bloodmacs-debug/scripts/capture-tui.py --vanilla --inspect --wait 6
   ```
   Inspect `first_render_ms`, `sgr_rich_count`, `initial_screen.plain_lines`, and `inspect_sexp` (`buffer`, `window-margins`, `mode-line-rendered`, `display-prop-runs`, `face-prop-runs`, `overlay-after-string-count`, `keys`, `warnings`, `backtrace`).

3. **Reproduce interactive key failures with scripted playback:**
   ```sh
   python3 /home/veschin/work/bloodmacs/.agents/skills/bloodmacs-debug/scripts/capture-tui.py --keys "Down,j,Space,C-g,Escape,x,TEXT:emacs-version,Enter" --wait 15
   ```

4. **Isolate startup hangs or crashes with `trace-run.py`:**
   ```sh
   python3 /home/veschin/work/bloodmacs/.agents/skills/bloodmacs-debug/scripts/trace-run.py --args "--batch --debug-init --eval '(load \"~/.config/emacs/init.el\")'" --with-execve --compare-oracle
   ```

## Escape Valves
- `[ORACLE_CONFIG_ERROR]`: If the user's personal Doom config triggers a warning/error in Oracle Emacs itself, verify `--doom-emacs /usr/bin/emacs` and `--mode vanilla` (`-Q -nw`).
- `[GDB_PTRACE_RESTRICTED]`: If kernel `yama/ptrace_scope` blocks `gdb -p`, rely on `/proc/PID/wchan`, child process cmdlines, and `strace -f -e trace=execve`.

## Failure Modes

| Symptom | Cause | Fix |
|---|---|---|
| Blank screen for >5s on `bdoom run -nw` | Synchronous child spawns (`straight` rebuilds / `makeinfo` / `native-comp`) running before `cli.nw_loop.run_nw` | Run `trace-run.py --with-execve` or `profile-workflow.py --workflow doom-boot-nw --with-execve` |
| Missing dashboard buttons/hints (`SPC f r`), zero centering, monochrome text | `cli/nw_loop.blood:render_vm_frame` passes raw bytes only to `ui.redisplay.layout_text_into_desired` | Inspect `display-prop-runs`, `face-prop-runs`, `overlay-after-string-count`, `window-margins` in `capture-tui.py --inspect` |
| Mode-line shows `-UUU:----F1  *doom*   L22 C3  (Emacs)` | `format-mode-line` returned empty/errored and `nw_loop.blood` hit hardcoded fallback | Check `mode-line-rendered` in `capture-tui.py --inspect` |
| Keys like `j`/`k`/`SPC` dead or evil/which-key broken | `cli/nw_loop.blood:run_nw_loop` omits `pre-command-hook` / `post-command-hook`, `tty-run-terminal-initialization`, or keymap dispatch | Check `keys`, `pre-command-hook-len`, `post-command-hook-len`, and `key_steps` in `capture-tui.py` |
| `tui-smoke-suite.py` fails with `tmux_not_found` | `tmux` missing from `PATH` | Install `tmux` or verify `PATH` includes `/home/linuxbrew/.linuxbrew/bin` |

## Session Mistakes
- Never omit `=session` prefix on `tmux` target flags (`-t =bm_smoke_...`); prefix matching can collide with other tmux sessions.

Self-check before yielding: did you run `tui-smoke-suite.py` with `--oracle-strict` and verify both `--planted-bad` (exit 2) and live screen/state output?

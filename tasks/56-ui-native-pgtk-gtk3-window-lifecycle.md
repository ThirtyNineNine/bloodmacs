---
id: "56"
title: "UI native Linux PGTK C-bridge (GTK3/Cairo/Pango/HarfBuzz) & live Wayland/X11 window lifecycle"
priority: "P0"
status: done
depends_on: ["G49"]
gate_out: "G56"
tz: ["FR-06", "FR-12", "NFR-01", "NFR-02"]
scenarios: ["scenarios/56-ui-native-pgtk-gtk3-window-lifecycle.feature"]
contracts: ["docs/contracts/gui-platforms.md", "docs/contracts/display.md"]
files: ["core/abi/c_bridge/pgtk_bridge.c", "core/abi/bridge.blood", "core/host_tui_window_frame.blood", "core/host_ui.blood", "core/host_ui_pgtk.blood", "cli/gui_loop.blood", "cli/main.blood"]
verify: ["python3 scripts/judge.py run --task 26 --strict"]
---

## Outcome

Link real `gtk+-3.0`, `cairo`, `pangocairo`, `harfbuzz`, and `freetype2` in `core/abi/c_bridge/pgtk_bridge.c`, wire a live GUI event loop (`cli/gui_loop.blood`) into `cli/main.blood` when launched without `-nw` and with active `WAYLAND_DISPLAY`/`DISPLAY`, and support real OS window creation, resize, focus, multi-frame lifecycle, and clean resource teardown.

### Paths

- Bad path: when `WAYLAND_DISPLAY` and `DISPLAY` are absent or GTK display initialization fails, then falls back cleanly to TTY (`-nw`) or exits with exact GNU Emacs 32 error without segfault or leak; invariant: every GTK window, Cairo surface, and Pango context is released on `delete-frame` and exit.
- Happy path: when `./artifacts/tools/bloodmacs` launches under Wayland/X11, then opens a real OS window (`window-system` = `pgtk`), synchronizes pixel/column geometry with `frame-pixel-width`/`frame-width`, creates/deletes secondary frames via `make-frame`/`delete-frame`, and closes cleanly via `save-buffers-kill-terminal`.

## Subtasks

1. Implement `core/abi/c_bridge/pgtk_bridge.c` linking `gtk+-3.0`, `cairo`, `pangocairo`, `harfbuzz`, `freetype2` and expose FFI hooks in `core/abi/bridge.blood`.
2. Wire live GUI startup and event loop (`cli/gui_loop.blood`) into `cli/main.blood` for non-batch, non-`-nw` sessions with active Wayland/X11 display.
3. Verify live Wayland/X11 window creation, resize, multi-frame creation/deletion, and clean fallback when headless.

## Exit gate G56

- Command: `python3 scripts/judge.py run --task 26 --strict` plus live Wayland/X11 window lifecycle verification (`window-system` = `pgtk`, real frame pixel metrics, clean `delete-frame` & exit).
- Two distinct clean verification passes and an independent 6-point Zero-Trust review recorded in `ledger.jsonl`.

## Verification evidence


- python3 scripts/judge.py run --task 26 --strict --bin ./artifacts/tools/bloodmacs-dev + live Wayland lifecycle | 139/139 DEFUNs, 18/18 ERT (0 unexpected), live Wayland PGTK window 1080x720 + headless TTY fallback verified | Linux Wayland/X11 PGTK

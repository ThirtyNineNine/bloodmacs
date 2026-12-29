---
id: "58"
title: "UI native PGTK keyboard/mouse/scroll/clipboard/IME input & live daemon/emacsclient -c"
priority: "P0"
status: done
depends_on: ["G57"]
gate_out: "G58"
tz: ["FR-06", "FR-08", "FR-12", "NFR-01"]
scenarios: ["scenarios/58-ui-native-pgtk-input-clipboard-ime-daemon.feature"]
contracts: ["docs/contracts/gui-platforms.md", "docs/contracts/display.md"]
files: ["core/abi/c_bridge/pgtk_bridge.c", "core/abi/bridge.blood", "core/host_ui.blood", "core/host_tui_keyboard.blood", "core/host_tui_minibuf.blood", "core/host_ui_pgtk.blood", "cli/gui_loop.blood", "cli/daemon.blood"]
verify: ["python3 scripts/judge.py run --task 26 --strict"]
---

## Outcome

Wire live GTK3/Wayland/X11 input events into the Elisp `command-loop`: full XKB keyboard & modifier translation (`C-`, `M-`, `S-`, `s-`, dead keys, IME/GtkIMContext), mouse clicks/drags/pixel-scroll/wheel, native Wayland/X11 clipboard (`x-set-selection`/`x-get-selection`/`gui-set-selection`/`gui-get-selection`), and `bloodmacs --daemon` + `emacsclient -c` opening a real GUI frame.

### Paths

- Bad path: when Unknown XKB keysym, rapid resize/focus loss, empty clipboard, or disconnected `emacsclient -c` occurs, then handles input cleanly without hanging `gui_loop` or losing keystrokes; invariant: `C-g` (`quit`) interrupts Lisp execution promptly in GUI mode.
- Happy path: when Keyboard shortcuts, Unicode/IME text, mouse clicks/scrolls, clipboard copy/paste, and `emacsclient -c` are exercised on a live PGTK session, then all events dispatch 1:1 with GNU Emacs 32.0.50.

## Subtasks

1. Translate GTK3/XKB key events, modifiers, and `GtkIMContext` commits into Emacs input events in `cli/gui_loop.blood`.
2. Wire mouse button, motion, drag, pixel-precision scroll, and native Wayland/X11 clipboard selection primitives (`gui-set-selection`/`gui-get-selection`).
3. Connect `cli/daemon.blood` so `emacsclient -c` spawns and manages live PGTK GUI frames cleanly.

## Exit gate G58

- Command: `python3 scripts/judge.py run --task 26 --strict` plus live PGTK input/clipboard and `--daemon` + `emacsclient -c` verification.
- Two distinct clean verification passes and an independent 6-point Zero-Trust review recorded in `ledger.jsonl`.

## Verification evidence


- python3 scripts/judge.py run --task 26 --strict --bin ./artifacts/tools/bloodmacs-dev + live Wayland input/clipboard/daemon | 139/139 DEFUNs, 18/18 ERT, live clipboard set/get/disown, C-g quit in sit-for/sleep-for, --daemon + emacsclient -c distinct PGTK frames | Linux Wayland/X11 PGTK

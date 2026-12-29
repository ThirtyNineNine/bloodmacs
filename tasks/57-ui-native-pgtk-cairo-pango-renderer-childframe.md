---
id: "57"
title: "UI native PGTK glyph/face/font/ligature/image/fringe & childframe renderer"
priority: "P0"
status: done
depends_on: ["G56"]
gate_out: "G57"
tz: ["FR-06", "FR-12", "NFR-01", "NFR-02"]
scenarios: ["scenarios/57-ui-native-pgtk-cairo-pango-renderer-childframe.feature"]
contracts: ["docs/contracts/gui-platforms.md", "docs/contracts/display.md"]
files: ["core/abi/c_bridge/pgtk_bridge.c", "core/host_ui_pgtk.blood", "core/host_ui.blood", "core/host_tui_window_frame.blood", "cli/gui_loop.blood"]
verify: ["python3 scripts/judge.py run --task 26 --strict"]
---

## Outcome

Render live Emacs frame matrices onto GTK3/Cairo surfaces using PangoCairo + HarfBuzz: true-color faces (foreground/background/bold/italic/underline/box), Unicode & ligature shaping, cursor shapes, mode-line/header-line/tab-bar, fringe bitmaps, inline images (PNG/JPEG/GIF/SVG/WebP), and native `childframe` (`parent-frame` parameter) popups.

### Paths

- Bad path: when Corrupt image data, missing font family, or invalid childframe coordinates are passed, then degrades cleanly to fallback font or placeholder without crashing Cairo/Pango draw callbacks; invariant: double-buffered frame redraws produce zero visual corruption and free temporary Cairo/Pixbuf surfaces.
- Happy path: when Buffer text with faces, Unicode/ligatures, fringes, inline images, and a `parent-frame` childframe is redisplayed on a live PGTK frame, then Cairo/Pango renders the complete frame and `image-size`/`window-inside-pixel-edges` reflect exact live pixel metrics.

## Subtasks

1. Implement PangoCairo + HarfBuzz glyph/face/ligature/cursor/mode-line rendering driven by `ui.redisplay` on live GTK3 drawing surfaces.
2. Implement fringe bitmap rendering and inline image decoding/blitting (PNG/JPEG/GIF/SVG/WebP) with real `image-size` pixel metrics.
3. Implement native `childframe` (`parent-frame`, `undecorated`, `no-accept-focus`, z-order/positioning) on GTK3/Wayland/X11.

## Exit gate G57

- Command: `python3 scripts/judge.py run --task 26 --strict` plus live PGTK render verification (faces, fonts, images, fringes, childframes on active display).
- Two distinct clean verification passes and an independent 6-point Zero-Trust review recorded in `ledger.jsonl`.

## Verification evidence


- python3 scripts/judge.py run --task 26 --strict --bin ./artifacts/tools/bloodmacs-dev + live Wayland Cairo/Pango/Pixbuf render | 139/139 DEFUNs, 18/18 ERT, wipe=(0 0 1071 680), img-ok=(2 . 2), cf 84x80 anc=t | Linux Wayland/X11 PGTK

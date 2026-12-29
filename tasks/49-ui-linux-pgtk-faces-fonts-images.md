---
id: "49"
title: "UI Linux pgtk GUI (Wayland/X11) + xfaces + font + image primitives"
priority: "P0"
status: done
depends_on: ["G48"]
gate_out: "G49"
tz: ["FR-06", "FR-12", "NFR-01", "NFR-02"]
scenarios: ["scenarios/49-ui-linux-pgtk-faces-fonts-images.feature"]
contracts: ["docs/contracts/gui-platforms.md", "docs/contracts/display.md"]
files: ["core/ui/pgtk.blood", "core/ui/font.blood", "core/ui/image.blood", "core/host_ui_pgtk.blood"]
---

## Outcome

Implement native Linux GUI (`pgtk` Wayland/X11), `xfaces`, `font`/`ftfont`/`harfbuzz`, and `image` C-primitives wired into `./artifacts/tools/bloodmacs` and pass GUI `src-tests` (`xfaces-tests.el`, `font-tests.el`, `image-tests.el`).

> Scope clarification: Task 49 closed only the in-memory PGTK/xfaces/font/image C-primitives and headless batch `src-tests`. Real GTK3/Cairo/Pango/HarfBuzz Wayland/X11 windowing, rendering, childframes, and input are tracked as mandatory blocking atomic Tasks `56`, `57`, `58`, and `59` (`RETRO-9`) before `WAVE-EXIT` (`55`).

### Paths

- Bad path: when Missing `DISPLAY`/`WAYLAND_DISPLAY`, corrupt image file, or unknown font family, then falls back cleanly to TTY or signals exact Emacs 32 error without crashing GUI loop; invariant: GUI resource handles (surfaces, fonts, images) are freed cleanly on frame delete or GC.
- Happy path: when Graphical `bloodmacs` frame opens on Wayland/X11, renders faces/fonts/images, and passes GUI `src-tests`, then all UI display DEFUNs wired and tests green.

## Subtasks

1. Audit missing GUI DEFUNs/DEFVARs (`pgtk*.c`, `xfaces.c`, `font.c`, `image.c`) via `scripts/defun_diff.py --task 26 --list-missing`.
2. Implement live `pgtk`, `xfaces`, `font`, and `image` backends in `core/ui/`.
3. Verify GUI `src-tests` and live graphical frame launch.

## Exit gate G49

- Command: `python3 scripts/judge.py run --task 26 --strict`
- Two distinct clean verification passes and an independent 6-point Zero-Trust review recorded in `ledger.jsonl`.

## Verification evidence


- python3 scripts/judge.py run --task 26 --strict | 139/139 DEFUNs (missing=0), 49/49 DEFVARs (missing=0), 4/4 tests PASS (18/18 ERT, 0 unexpected, 0 skipped), face-id & color specs 1:1 Oracle, bloodmacs.bdmp=11 MiB | Headless batch tests verified; live GUI window requires active Wayland/X11 session

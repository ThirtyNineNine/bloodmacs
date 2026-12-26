---
id: "26"
title: "Linux GUI: реальный `pgtk` (Wayland/X11) + `xfaces` + `font` + `image`"
priority: P2
status: pending
depends_on: ["G25"]
gate_out: G26
tz: ["FR-06", "FR-12", "NFR-01", "NFR-02", "NFR-03", "NFR-05", "NFR-10"]
scenarios: ["scenarios/26-ui-linux-pgtk-fonts-images.feature"]
contracts: ["docs/contracts/gui-platforms.md", "docs/contracts/perf.md"]
files: ["core/host_ui.blood", "core/ui/pgtk.blood", "core/ui/faces.blood", "core/ui/font.blood", "core/ui/image.blood"]
verify: ["python3 scripts/judge.py verify-freeze", "python3 scripts/judge.py run --task 26 --strict"]
---

# 26 -- Linux GUI: реальный `pgtk` (Wayland/X11) + `xfaces` + `font` + `image`

## Outcome

Реализовать настоящий Linux GUI (`pgtk` поверх Wayland/X11, НЕ пустые in-memory структуры): реальное окно, ввод клавиатуры/мыши/буфера обмена, отрисовка шрифтов (`xfaces.c`/`font.c`), изображений (`image.c`: PNG/JPEG/SVG/WebP) и прохождение GUI/face/font/image тестов оракула.

> **Rolling Wave Frame:** 100% surface & exit gate are frozen in `scripts/judge.py`; detailed sub-task slicing is finalized on live judge output at WAVE-EXIT TUI (25).

## Subtasks

### 26.1 Реальный Wayland/X11 бэкенд (`pgtk`), шрифты (`xfaces`/`font`) и изображения (`image`)

- **Bad path -- missing display server, broken font/image file, or hollow in-memory GUI fake.** Given headless environment (`DISPLAY`/`WAYLAND_DISPLAY` unset) or corrupt PNG/SVG, when `bloodmacs` launches or loads the asset, then it cleanly falls back to `-nw` or signals exact image/font errors; invariant: zero hollow in-memory GUI fakes without real Wayland/X11 surface rendering. `[FR-06, FR-12, NFR-02]`
- **Happy path -- real GUI frame opens, renders faces/fonts/images, and passes oracle suites.** Given live Wayland/X11 session (or Xvfb/headless Wayland compositor), when `./artifacts/tools/bloodmacs` opens a frame and runs `xfaces`/`font`/`image` tests, then real pixels render and all suites pass under frame-time budget; invariant: all GUI subrs wired in `core/host_ui.blood`. `[FR-06, FR-12, NFR-03]`

## Exit gate G26

Реальное Linux GUI окно (`pgtk`) открывается и рендерит текст/шрифты/изображения; тесты `xfaces`/`font`/`image` PASS; 60+ FPS / `< 1,0x` vs C Emacs; `todo.py validate` = 0.


**Машинный манифест задачи (`scripts/defun_diff.py --task 26 --strict`):**
- C-файлы (10): `font.c, fontset.c, fringe.c, image.c, lcms.c, pgtkfns.c, pgtkim.c, pgtkmenu.c, pgtkselect.c, xfaces.c`
- Тесты `emacs/test/src/` (4): `font-tests.el, image-tests.el, lcms-tests.el, xfaces-tests.el`

## Verification evidence

pending

Feature: UI Linux pgtk GUI (Wayland/X11) + xfaces + font + image primitives

@bad @P0
Scenario: Bad path 1 — Missing `DISPLAY`/`WAYLAND_DISPLAY`, corrupt image file, or unknown font
  Given live ./artifacts/tools/bloodmacs with unmodified emacs/lisp and oracle
  When Missing `DISPLAY`/`WAYLAND_DISPLAY`, corrupt image file, or unknown font family
  Then falls back cleanly to TTY or signals exact Emacs 32 error without crashing GUI loop
  And invariant: GUI resource handles (surfaces, fonts, images) are freed cleanly on frame delete or GC

@happy @P0
Scenario: Happy path 1 — Graphical `bloodmacs` frame opens on Wayland/X11, renders faces/fonts/im
  Given live ./artifacts/tools/bloodmacs with unmodified emacs/lisp and oracle
  When Graphical `bloodmacs` frame opens on Wayland/X11, renders faces/fonts/images, and passes GUI `src-tests`
  Then all UI display DEFUNs wired and tests green

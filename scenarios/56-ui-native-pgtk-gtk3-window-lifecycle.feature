Feature: UI native Linux PGTK C-bridge (GTK3/Cairo/Pango/HarfBuzz) & live Wayland/X11 window lifecycle

@bad @P0
Scenario: Bad path 1 — Missing WAYLAND_DISPLAY and DISPLAY falls back cleanly without crashing
  Given live ./artifacts/tools/bloodmacs linked with GTK3/Cairo/Pango/HarfBuzz
  When launched without -nw and with WAYLAND_DISPLAY and DISPLAY unset
  Then Bloodmacs falls back cleanly or reports exact GNU Emacs 32 display error without leaking resources
  And invariant: every GTK window, Cairo surface, and Pango context is freed on frame delete or exit

@happy @P0
Scenario: Happy path 1 — Live Wayland/X11 PGTK frame opens, resizes, manages multi-frame, and exits cleanly
  Given live ./artifacts/tools/bloodmacs with active WAYLAND_DISPLAY or DISPLAY
  When launched without -nw
  Then a real GTK3/Wayland or X11 window opens with window-system eq pgtk and real pixel geometry
  And make-frame and delete-frame create and destroy real OS windows cleanly

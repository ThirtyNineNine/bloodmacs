Feature: 26 Linux GUI: реальный `pgtk` (Wayland/X11) + `xfaces` + `font` + `image`

  @P1 @bad
  Scenario: Headless launch or corrupt image fails safely without hollow GUI fakes
    Given unset DISPLAY/WAYLAND_DISPLAY or corrupt PNG/SVG asset
    When bloodmacs attempts GUI frame or image load
    Then it falls back cleanly to TTY or signals exact Emacs image error
    And invariant: no hollow in-memory GUI stub is accepted

  @P1 @happy
  Scenario: Real Linux pgtk GUI renders frames, faces, fonts, and images
    Given a Linux Wayland/X11 display
    When bloodmacs opens a GUI frame and runs face, font, and image tests
    Then real window renders cleanly and all tests pass faster than C Emacs
    And invariant: pgtk, xfaces, font, and image primitives are live in VM

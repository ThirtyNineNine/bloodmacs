Feature: 21 TUI C-примитивы 100%: `keymap`, `keyboard`, `minibuf`, `window`, `frame`, `xdisp`, `term`, `bidi`

  @P1 @bad
  Scenario: Keyboard quit, invalid keymaps, and sole-window deletion never hang or corrupt state
    Given negative cases from keymap, keyboard, minibuf, window, and bidi tests
    When bloodmacs -Q --batch runs them under timeout
    Then exact Emacs errors or quits fire with zero timeouts and intact window tree
    And invariant: minibuffer depth and window tree invariants hold

  @P1 @happy
  Scenario: All TUI C-primitive oracle suites pass 100%
    Given unmodified emacs/test/src TUI test files
    When bloodmacs -Q --batch runs ERT batch on bidi/keymap/keyboard/minibuf/window/xdisp
    Then all suites pass with 0 unexpected and bench_gate <= 0.80x
    And invariant: all 372 TUI DEFUNs are live in core/host_ui.blood

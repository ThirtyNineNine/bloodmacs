Feature: 27 Расширения ядра: `comp.c` (нативная компиляция) + `treesit.c` + `--daemon`/`emacsclient`/`lib-src`

  @P1 @bad
  Scenario: Stale daemon sockets, broken grammars, and invalid native-comp forms fail cleanly
    Given stale UNIX socket, missing tree-sitter grammar, or invalid Elisp form
    When bloodmacs --daemon, emacsclient, treesit, or comp runs
    Then exact Emacs errors fire and daemon recovers without crash
    And invariant: zero no-op stubs exist for comp.c or treesit.c

  @P1 @happy
  Scenario: Native compilation, treesit, and daemon/emacsclient pass oracle suites
    Given unmodified comp-tests.el, treesit-tests.el, and live --daemon
    When bloodmacs executes them end-to-end
    Then all suites pass with 0 unexpected and native execution beats C Emacs
    And invariant: comp, treesit, and daemon primitives are wired live

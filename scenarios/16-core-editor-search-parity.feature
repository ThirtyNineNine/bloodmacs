Feature: 16 Core Editor & Search 100%: `buffer`, `editfns`, `marker`, `intervals`, `undo`, `search`, `regex`, `syntax`

  @P0 @bad
  Scenario: Narrowing, read-only buffers, and invalid regexps preserve invariants
    Given boundary edits, dead markers, raw bytes, and invalid regexps
    When bloodmacs -Q --batch executes buffer/editfns/regex/syntax negative tests
    Then exact Emacs error symbols are signaled and buffer state stays intact
    And invariant: no U+FFFD byte corruption or dangling marker occurs

  @P0 @happy
  Scenario: All 9 Core Editor and Search oracle suites pass 100%
    Given unmodified emacs/test/src editor and search test files
    When bloodmacs -Q --batch runs ERT batch on all 9 suites
    Then all 9 suites finish with 0 unexpected and bench_gate <= 0.80x
    And invariant: every editor/search subr is wired in core/host_editor.blood

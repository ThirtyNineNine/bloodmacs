Feature: 29 Полный паритет `emacs/test/` (6 914 ERT), PGO/LTO и адаптеры macOS/Windows

  @P1 @bad
  Scenario: Weakening oracle tests or shipping PGO regressions rejects task 29
    Given a failing test in emacs/test/ or bench_gate >= 1.0x
    When task 29 validation runs
    Then gate G29 fails without weakening any oracle test
    And invariant: frozen emacs/test/ remains untouched

  @P1 @happy
  Scenario: Full 6914 ERT corpus, PGO/LTO, and cross-OS adapters pass
    Given full emacs/test/ corpus and cross-platform builds
    When bloodmacs runs all 6914 ERT and PGO bench_gate
    Then 100% pass and every benchmark beats GNU Emacs 32.0.50
    And invariant: full parity achieved across target platforms

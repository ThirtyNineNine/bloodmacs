Feature: 18 RETRO-2 (Core Editor + OS): Course Re-evaluation, Zero-Trust Audit, Profiling, and Regressions

  @P0 @bad
  Scenario: Any Core src-test regression or orphan file blocks RETRO-2
    Given a regression in editor, OS, or runtime suites after tasks 16-17
    When RETRO-2 runs parity_report.sh, bench_gate, and todo.py audit-links
    Then gate G18 fails and reopens the regressed task
    And invariant: 100% Core C-layer parity is preserved before pure Elisp testing

  @P0 @happy
  Scenario: RETRO-2 verifies full Core C-layer parity and unlocks task 19
    Given all Core C-module suites are green and profiled
    When RETRO-2 runs full validation and updates README.md from script
    Then all checks exit 0 and task 19 unlocks
    And invariant: single source of truth holds across code, tests, and docs

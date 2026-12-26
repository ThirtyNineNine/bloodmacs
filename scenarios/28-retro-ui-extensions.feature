Feature: 28 RETRO-4 (UI + Extensions): переоценка курса, проверка графики/компиляции, профиль и долг

  @P1 @bad
  Scenario: Hollow GUI/comp implementation or regression blocks RETRO-4
    Given a stubbed GUI/comp primitive or Core/TUI regression
    When RETRO-4 runs full validation and profiling
    Then gate G28 rejects closure and reopens task 26 or 27
    And invariant: no fake UI or compiler enters final parity

  @P1 @happy
  Scenario: RETRO-4 confirms real GUI and extensions and unlocks full parity
    Given tasks 26 and 27 pass all live tests and benchmarks
    When RETRO-4 completes Zero-Trust audit and updates README.md
    Then all checks exit 0 and task 29 unlocks
    And invariant: every figure matches live execution

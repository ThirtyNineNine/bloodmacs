Feature: 20 WAVE-EXIT Core Checkpoint: End-to-End Core Acceptance, Honest `bench-gate`, Owner Report

  @P0 @bad
  Scenario: Any unmet Core threshold blocks opening Wave 2 TUI
    Given a Core test failure, oversized dump > 20 MiB, or bench_gate >= 1.0x
    When WAVE-EXIT Core gate runs
    Then G20 rejects closure and task 21 remains locked
    And invariant: Wave 2 starts only on a 100% verified Core Checkpoint

  @P0 @happy
  Scenario: Core Checkpoint closes at 100% with runnable owner acceptance commands
    Given all Core tasks 13-19 are done and merged
    When WAVE-EXIT Core runs end-to-end verification on main
    Then all Core suites pass, dump <= 20 MiB, bench_gate < 1.0x, and README.md reflects 100% Core
    And invariant: reproducible Core MVP is proven before Wave 2

Feature: 25 WAVE-EXIT TUI Checkpoint: сквозная приёмка терминального Emacs и `bench-gate < 1,0x`, показ владельцу

  @P1 @bad
  Scenario: Any TUI regression or slow subprocess benchmark blocks Wave 3 UI
    Given a TUI test failure or subprocess bench_gate >= 1.0x
    When WAVE-EXIT TUI gate runs
    Then G25 rejects closure and tasks 26-27 remain locked
    And invariant: Wave 3 UI never starts on a broken TUI

  @P1 @happy
  Scenario: TUI Checkpoint closes at 100% with daily-usable bloodmacs -nw
    Given all TUI tasks 21-24 are done and merged
    When WAVE-EXIT TUI runs end-to-end verification on main
    Then Core and TUI reach 100%, subprocess bench_gate < 1.0x, and owner receives runnable -nw commands
    And invariant: full Linux terminal Emacs parity is proven

Feature: 23 RETRO-3 (TUI): живая проверка терминала, профиль редисплея, Zero-Trust аудит и переоценка

  @P1 @bad
  Scenario: Leftover tty stub or redisplay regression blocks RETRO-3
    Given a hardcoded command loop shortcut or latency >= C in -nw
    When RETRO-3 audits cli/tty_app.blood and runs bench_gate
    Then gate G23 rejects closure and reopens task 22
    And invariant: live -nw runs strictly through Vm command-loop

  @P1 @happy
  Scenario: RETRO-3 verifies live -nw, updates README.md, and unlocks task 24
    Given tasks 21 and 22 pass all TUI and PTY checks
    When RETRO-3 runs full audit, profiling, and business-course check
    Then all checks exit 0 and owner receives exact runnable -nw command
    And invariant: zero stubs or unverified metrics exist

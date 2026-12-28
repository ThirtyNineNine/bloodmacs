Feature: 15 RETRO-1 (Core Runtime): Course Re-evaluation, Zero-Trust Audit, Profiling, and Debt

  @P0 @bad
  Scenario: Unlinked artifact or performance regression blocks RETRO-1
    Given a perf regression >= 1.0x or an orphan file exists after tasks 13-14
    When RETRO-1 runs parity_report.sh, bench_gate, and todo.py audit-links
    Then gate G15 rejects closure and reopens the offending task
    And invariant: no unverified code or regression passes a RETRO barrier

  @P0 @happy
  Scenario: RETRO-1 confirms business course, Zero-Trust links, and perf budgets
    Given tasks 13 and 14 are green on live bloodmacs
    When RETRO-1 runs full validation, profiling, and course review
    Then all audits exit 0 and tasks 16-17 are unlocked with verified priorities
    And invariant: every claim in README.md and ledger matches live command output

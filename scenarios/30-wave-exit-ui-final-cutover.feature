Feature: 30 WAVE-EXIT UI Checkpoint & Final Cutover: итоговая приёмка карточки, откат, выпуск

  @P1 @bad
  Scenario: Any card discrepancy or failed rollback drill blocks final cutover
    Given a discrepancy against card.json or broken rollback script
    When WAVE-EXIT UI final audit runs
    Then G30 rejects release until fixed and re-audited
    And invariant: cutover is reversible and 100% matches card.json

  @P1 @happy
  Scenario: Final UI Checkpoint and cutover pass full card audit
    Given all tasks 01-29 are done and merged on main
    When WAVE-EXIT UI runs final parity, benchmark, rollback, and todo.py selfcheck
    Then all checks exit 0 and acceptance sheet is delivered
    And invariant: Bloodmacs replaces GNU Emacs 32.0.50 with verified parity and speed

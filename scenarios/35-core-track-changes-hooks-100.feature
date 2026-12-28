Feature: Core track-changes (1/1) & before/after-change-functions hook parity

@bad @P0
Scenario: Bad path 1 — Nested buffer modifications or error raised inside `before-change-functi
  Given live ./artifacts/tools/bloodmacs with unmodified emacs/lisp and oracle
  When Nested buffer modifications or error raised inside `before-change-functions` / `after-change-functions`
  Then computes exact character ranges and unwinds hook inhibition cleanly without corrupting gap buffer state
  And invariant: modification hooks never fire out of order or leak `inhibit-modification-hooks` state

@happy @P0
Scenario: Happy path 1 — Unmodified `track-changes-tests.el` (1/1) and `buffer-tests.el`
  Given live ./artifacts/tools/bloodmacs with unmodified emacs/lisp and oracle
  When Unmodified `track-changes-tests.el` (1/1) and `buffer-tests.el`
  Then pass 100% matching GNU Emacs 32.0.50

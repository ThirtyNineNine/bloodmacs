Feature: 13 Core PoC Pipeline: `loadup.el` 108/108 and Compact `.bdmp` (<= 20 MiB, <= 20 ms)

  @P0 @bad
  Scenario: Corrupt or truncated dump is rejected cleanly
    Given a truncated bloodmacs.bdmp file
    When bloodmacs -Q --batch attempts to load it
    Then it fails cleanly with a diagnostic and non-zero exit without memory corruption
    And invariant: dump integrity validation rejects corrupt snapshots before executing Lisp

  @P0 @bad
  Scenario: Unwired C-primitive during loadup blocks dump closure
    Given unmodified emacs/lisp/loadup.el requires a missing C-primitive
    When bloodmacs --dump-out runs loadup.el
    Then the dump fails with explicit missing symbol rather than using any compat shim
    And invariant: zero compat/ shims exist and every primitive is wired into core/

  @P0 @happy
  Scenario: Full unmodified loadup.el loads 108/108 and boots compact dump
    Given all Core loadup C-primitives are wired in core/
    When bloodmacs builds and reloads artifacts/tools/bloodmacs.bdmp
    Then 108/108 files load with 0 errors, dump size is <= 20 MiB, and cold start is <= 20 ms
    And invariant: unmodified emacs/lisp/loadup.el runs directly over Bloodmacs VM

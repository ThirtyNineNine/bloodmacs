Feature: UI cross-OS adapters (macOS Cocoa/NS & Windows W32) & rollback verification

@bad @P1
Scenario: Bad path 1 — Platform-specific path separators, missing OS display server, or failed 
  Given live ./artifacts/tools/bloodmacs with unmodified emacs/lisp and oracle
  When Platform-specific path separators, missing OS display server, or failed migration/rollback
  Then falls back cleanly with explicit error diagnostics and verified rollback to prior binary/dump
  And invariant: zero Linux regressions introduced by cross-OS adapters

@happy @P1
Scenario: Happy path 1 — macOS and Windows adapters compile cleanly under target guards and rollb
  Given live ./artifacts/tools/bloodmacs with unmodified emacs/lisp and oracle
  When macOS and Windows adapters compile cleanly under target guards and rollback drill succeeds
  Then all Linux gates remain 100% green

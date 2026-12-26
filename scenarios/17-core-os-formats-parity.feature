Feature: 17 Core OS, Codings & Formats 100%: `fileio`, `process`, `coding`, `charset`, `inotify`, `json`, `zlib`, `sqlite`, `emacs-module`

  @P0 @bad
  Scenario: Broken files, symlinks, malformed payloads, and FFI errors stay safe
    Given invalid JSON/gzip/SQL, symlink loops, missing files, and failing subprocesses
    When bloodmacs -Q --batch executes OS, coding, format, and module negative tests
    Then exact Emacs error symbols fire with zero crashes, leaks, or partial writes
    And invariant: atomic write durability and FFI unwind safety hold

  @P0 @happy
  Scenario: All 12 Core OS, Codings, Formats, and ABI oracle suites pass 100%
    Given unmodified emacs/test/src OS/format/module test files
    When bloodmacs -Q --batch runs ERT batch on all 12 suites
    Then all 12 suites finish with 0 unexpected and bench_gate <= 0.80x
    And invariant: every primitive uses real OS/native implementations wired in core/

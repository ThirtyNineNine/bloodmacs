Feature: RETRO-6 (TUI Input/Keymap/Minibuf): release build, bench_gate & Zero-Trust audit

@bad @P0
Scenario: Bad path 1 — Any regression in Core suites, TUI input suites, or `bench_gate`
  Given live ./artifacts/tools/bloodmacs with unmodified emacs/lisp and oracle
  When Any regression in Core suites, TUI input suites, or `bench_gate`
  Then blocks `G40` until fixed
  And invariant: all new TUI `HostState` roots are GC-marked with zero leaks

@happy @P0
Scenario: Happy path 1 — Release binary passes Core judge, `keymap`/`keyboard`/`minibuf` tests, a
  Given live ./artifacts/tools/bloodmacs with unmodified emacs/lisp and oracle
  When Release binary passes Core judge, `keymap`/`keyboard`/`minibuf` tests, and `bench_gate`
  Then all exit 0 with synced `README.md`

Feature: RETRO-8 (UI, Native Comp & Daemon): full 1,516 DEFUN judge --all --strict & Zero-Trust audit

@bad @P0
Scenario: Bad path 1 — Any missing Linux DEFUN, `src-tests` failure, or `--strict-all` budget v
  Given live ./artifacts/tools/bloodmacs with unmodified emacs/lisp and oracle
  When Any missing Linux DEFUN, `src-tests` failure, or `--strict-all` budget violation
  Then blocks `G52` until resolved
  And invariant: 100% of all 73 active Linux C-files are live and verified before full 6,914 ERT sweep

@happy @P0
Scenario: Happy path 1 — Release build passes `judge --all --strict`, `bench_gate --strict-all`, 
  Given live ./artifacts/tools/bloodmacs with unmodified emacs/lisp and oracle
  When Release build passes `judge --all --strict`, `bench_gate --strict-all`, and `README.md` sync
  Then all exit 0 with 1,516/1,516 DEFUNs and 49/49 `src-tests` PASS

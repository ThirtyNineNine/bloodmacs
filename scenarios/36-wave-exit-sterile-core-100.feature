Feature: WAVE-EXIT Sterile Core 100%: 100% Core src-tests & pure-Elisp corpus, honest bench_gate, owner demo

@bad @P0
Scenario: Bad path 1 — Any Core `src-tests` failure, any pure-Elisp Core suite failure, `.bdmp 
  Given live ./artifacts/tools/bloodmacs with unmodified emacs/lisp and oracle
  When Any Core `src-tests` failure, any pure-Elisp Core suite failure, `.bdmp > 20 MiB`, cold start `> 20 ms`, or `bench_gate` failure
  Then blocks `G36` and prevents Wave 2 TUI from starting
  And invariant: Wave 2 begins only on a 100% sterile Core baseline that needs no rework

@happy @P0
Scenario: Happy path 1 — Release build passes frozen Core judge, 100% pure-Elisp Core corpus, `be
  Given live ./artifacts/tools/bloodmacs with unmodified emacs/lisp and oracle
  When Release build passes frozen Core judge, 100% pure-Elisp Core corpus, `bench_gate` (+ `--planted-slow`), `blood lint`, `todo.py validate`, and independent 6-point Zero-Trust review
  Then all exit 0 and `README.md` reports 100% Sterile Core parity

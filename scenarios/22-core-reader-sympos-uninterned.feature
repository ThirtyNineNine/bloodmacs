Feature: Core read-positioning-symbols uninterned (#:foo/#_foo) & char-literal reader parity

@bad @P0
Scenario: Bad path 1 — Reading uninterned symbol `#:foo` or `#_foo` via `read-positioning-symbo
  Given live ./artifacts/tools/bloodmacs with unmodified emacs/lisp and oracle
  When Reading uninterned symbol `#:foo` or `#_foo` via `read-positioning-symbols`
  Then returns a symbol-with-pos carrying the uninterned symbol and exact character offset without interning it
  And invariant: uninterned symbols remain distinct from obarray symbols while preserving position metadata

@bad @P0
Scenario: Bad path 2 — Reading malformed or unescaped character literals (e.g. `?\`, `?(`, `?)`
  Given live ./artifacts/tools/bloodmacs with unmodified emacs/lisp and oracle
  When Reading malformed or unescaped character literals (e.g. `?\`, `?(`, `?)`)
  Then matches GNU Emacs 32.0.50 reader parse result and diagnostic signals
  And invariant: reader never silently corrupts source positions or skips tokens

@happy @P0
Scenario: Happy path 1 — `read-positioning-symbols` on mixed interned/uninterned forms and `lread
  Given live ./artifacts/tools/bloodmacs with unmodified emacs/lisp and oracle
  When `read-positioning-symbols` on mixed interned/uninterned forms and `lread-tests.el`
  Then matches GNU Emacs 32.0.50 symbol-with-pos positions 1:1 with 0 failures

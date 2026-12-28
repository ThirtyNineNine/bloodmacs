Feature: Core bytecode stack-set & lexbind parity (bytecomp-tests-lexbind)

@bad @P0
Scenario: Bad path 1 — Bytecode using `stack-set` (opcodes 176/177) across lexical closures and
  Given live ./artifacts/tools/bloodmacs with unmodified emacs/lisp and oracle
  When Bytecode using `stack-set` (opcodes 176/177) across lexical closures and nested `let` frames
  Then updates the exact stack slot offset from top-of-stack matching `bytecode.c` without corrupting adjacent locals
  And invariant: stack height and operand indices stay exact across all CFG paths

@bad @P0
Scenario: Bad path 2 — Invalid `stack-set` offset exceeding stack depth
  Given live ./artifacts/tools/bloodmacs with unmodified emacs/lisp and oracle
  When Invalid `stack-set` offset exceeding stack depth
  Then signals `invalid-byte-code` during verification rather than out-of-bounds access
  And invariant: bytecode verifier rejects unsafe stack-set offsets before execution

@happy @P0
Scenario: Happy path 1 — `bytecomp-tests-lexbind` and `bytecode-tests.el`
  Given live ./artifacts/tools/bloodmacs with unmodified emacs/lisp and oracle
  When `bytecomp-tests-lexbind` and `bytecode-tests.el`
  Then pass 100% matching GNU Emacs 32.0.50

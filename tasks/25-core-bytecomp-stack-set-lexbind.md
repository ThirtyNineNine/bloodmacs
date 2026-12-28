---
id: "25"
title: "Core bytecode stack-set & lexbind parity (bytecomp-tests-lexbind)"
priority: "P0"
status: done
depends_on: ["G24"]
gate_out: "G25"
tz: ["FR-02", "FR-11", "NFR-01", "NFR-03"]
scenarios: ["scenarios/25-core-bytecomp-stack-set-lexbind.feature"]
contracts: ["docs/contracts/elisp-compiler.md", "docs/contracts/elisp-runtime.md"]
files: ["core/runtime/bytecode.blood", "core/host_editor.blood"]
---

## Outcome

Fix bytecode `stack-set` / lexical slot addressing and CFG stack-depth verification in `core/runtime/bytecode.blood` so `bytecomp-tests-lexbind` matches GNU Emacs 32.0.50 1:1 with zero slowdown.

### Paths

- Bad path: when Bytecode using `stack-set` (opcodes 176/177) across lexical closures and nested `let` frames, then updates the exact stack slot offset from top-of-stack matching `bytecode.c` without corrupting adjacent locals; invariant: stack height and operand indices stay exact across all CFG paths.
- Bad path: when Invalid `stack-set` offset exceeding stack depth, then signals `invalid-byte-code` during verification rather than out-of-bounds access; invariant: bytecode verifier rejects unsafe stack-set offsets before execution.
- Happy path: when `bytecomp-tests-lexbind` and `bytecode-tests.el`, then pass 100% matching GNU Emacs 32.0.50.

## Subtasks

1. Compare `stack-set` / `stack-set2` semantics in `core/runtime/bytecode.blood` against `emacs/src/bytecode.c`.
2. Fix lexical binding stack-slot handling uncovered by `bytecomp-tests-lexbind`.
3. Verify `bytecomp-tests-lexbind` and `bytecode-tests.el` pass 100% on `--dev`.

## Exit gate G25

- Command: `EMACS_TEST_DIRECTORY=$PWD/emacs/test ./artifacts/tools/bloodmacs-dev --batch -l ert -l emacs/test/lisp/emacs-lisp/bytecomp-tests.el --eval '(ert-run-tests-batch-and-exit "^bytecomp-tests-lexbind$")'`
- Two distinct clean verification passes and an independent 6-point Zero-Trust review recorded in `ledger.jsonl`.

## Verification evidence


- bytecomp-tests-lexbind + buffer-tests + data-tests + fused-return mapcar oracle | bytecomp-tests-lexbind 1/1 PASS, buffer+data 472/472 PASS, all 3 fused-return opcodes & mlv/mvbl 1:1 Emacs 32, Auditor ACCEPT (2a385603) | release bench_gate runs at RETRO-4 (Task 28)

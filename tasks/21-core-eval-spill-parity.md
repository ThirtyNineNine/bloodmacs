---
id: "21"
title: "Core eval_spill & eval_builtin_inner parity (aliases, :success, SymWithPos, bt_frames)"
priority: "P0"
status: done
depends_on: ["G20"]
gate_out: "G21"
tz: ["FR-01", "FR-11", "NFR-01", "NFR-05"]
scenarios: ["scenarios/21-core-eval-spill-parity.feature"]
contracts: ["docs/contracts/elisp-runtime.md", "docs/contracts/oracle.md"]
files: ["core/runtime/eval.blood"]
---

## Outcome

Eliminate divergence between fast eval and deep-recursion eval_spill (depth >= 256) and fix eval_builtin_inner arg_base forwarding so deep recursion, special-form aliases, condition-case :success, SymWithPos heads, and backtraces match GNU Emacs 32.0.50 1:1.

### Paths

- Bad path: when Deep recursion (>= 256 frames) invoking a special-form alias (e.g. inline) or SymWithPos head, then eval_spill resolves alias chains, unwraps SymWithPos, and pushes bt_frames without void-function error; invariant: eval_spill and eval_inner share identical dispatch and backtrace semantics.
- Bad path: when Deep condition-case with :success handler or eval_builtin_inner backtrace capture, then passes live arg_base instead of 0 and executes :success cleanly on normal return; invariant: zero dropped backtrace frames or stale stack offsets across depth >= 256.
- Happy path: when Recursive Elisp stress test at depth 300 with inline, condition-case :success, and mapbacktrace, then produces identical output and backtrace frames to GNU Emacs 32.0.50.

## Subtasks

1. Align `eval_spill` in `core/runtime/eval.blood` with `eval_inner` (special-form aliases, `:success`, `SymWithPos` unwrap, `bt_frames`).
2. Fix `eval_builtin_inner` (`arg_base` forwarding instead of `0`) in `core/runtime/eval.blood`.
3. Verify against GNU Emacs 32.0.50 oracle with depth >= 260 recursion probes and `eval-tests.el`.

## Exit gate G21

- Command: `EMACS_TEST_DIRECTORY=$PWD/emacs/test ./artifacts/tools/bloodmacs-dev --batch -l ert -l emacs/test/src/eval-tests.el -f ert-run-tests-batch-and-exit`
- Two distinct clean verification passes and an independent 6-point Zero-Trust review recorded in `ledger.jsonl`.

## Verification evidence


- eval-tests.el + depth-280 oracle + release Core judge + bench_gate | eval-tests 27/27 PASS, depth-280 eval_spill 1:1 Emacs 32, test-eager-load-macro-expand-defalias PASS, bench_gate geomean=66% <= 80%, Auditor ACCEPT (92af08f7) | SymWithPos binding vars in eval_fast tracked in Task 26

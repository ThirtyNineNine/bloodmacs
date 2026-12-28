---
id: "50"
title: "UI native Elisp compilation (comp.c) & bench_gate --strict-all 66/66 < 1.0x"
priority: "P0"
status: pending
depends_on: ["G48"]
gate_out: "G50"
tz: ["FR-02", "FR-10", "NFR-01", "NFR-03"]
scenarios: ["scenarios/50-ui-native-comp-strict-bench.feature"]
contracts: ["docs/contracts/elisp-compiler.md", "docs/contracts/abi-modules.md", "docs/contracts/perf.md"]
files: ["core/compiler/native_comp.blood", "core/host_libs_ext.blood"]
---

## Outcome

Implement native Elisp compilation (`comp.c` DEFUNs, `.eln`/native codegen + async compilation) wired into the live VM so `comp-tests.el` passes 100% and `./artifacts/tools/bench_gate --strict-all` clears `< 1.0x` on all 66/66 workloads.

### Paths

- Bad path: when Invalid Elisp form, read-only native-comp cache directory, or interrupted async native compile, then signals exact `native-compiler-error` or falls back to bytecode without corrupting cache; invariant: native compiled functions preserve exact Elisp semantics, GC roots, and unwind frames.
- Happy path: when Unmodified `comp-tests.el` and `./artifacts/tools/bench_gate --strict-all`, then pass 100% with every single one of 66 workloads `< 1.0x` vs GNU Emacs 32.0.50.

## Subtasks

1. Audit `comp.c` DEFUNs/DEFVARs via `scripts/defun_diff.py --task 27 --list-missing`.
2. Implement native Elisp compilation backend and wire `comp-*` primitives into `core/host_libs_ext.blood`.
3. Verify `comp-tests.el` 100% and `--strict-all` 66/66 `< 1.0x`.

## Exit gate G50

- Command: `EMACS_TEST_DIRECTORY=$PWD/emacs/test ./artifacts/tools/bloodmacs --batch -l ert -l emacs/test/src/comp-tests.el -f ert-run-tests-batch-and-exit`
- Two distinct clean verification passes and an independent 6-point Zero-Trust review recorded in `ledger.jsonl`.

## Verification evidence

pending

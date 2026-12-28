---
id: "46"
title: "TUI unmodified startup.el, package.el, use-package.el, straight.el & TUI emacs-lisp tests"
priority: "P0"
status: pending
depends_on: ["G45"]
gate_out: "G46"
tz: ["FR-07", "FR-08", "FR-11", "NFR-01"]
scenarios: ["scenarios/46-tui-packages-and-remaining-elisp-tests.feature"]
contracts: ["docs/contracts/package-doom.md", "docs/contracts/oracle.md"]
files: ["core/host_ui.blood", "core/host_os.blood", "core/runtime/load.blood"]
---

## Outcome

Verify unmodified `startup.el`, `package.el`, `use-package.el`, `straight.el`, and all TUI-dependent `emacs/test/lisp/emacs-lisp/*-tests.el` suites (`package`, `package-vc`, `edebug`, `ert-font-lock`, `testcover`, `backtrace`, `vtable`, `ert-x`, `find-func`, `shortdoc`, `crm`, `map-ynp`, `rmc`) pass 100%.

### Paths

- Bad path: when Corrupted package archive, missing dependency, or offline network during `package-initialize` / `straight.el` bootstrap, then signals exact Emacs 32 errors without corrupting `elpa/` or `straight/` directories; invariant: unmodified `.el` package managers run with zero shims or local patches.
- Happy path: when Unmodified `startup.el`, `package.el`, `use-package.el`, `straight.el`, and all 68/68 `emacs/test/lisp/emacs-lisp/*-tests.el`, then pass 100% matching GNU Emacs 32.0.50.

## Subtasks

1. Run unmodified `package-tests.el`, `edebug-tests.el`, `backtrace-tests.el`, `ert-x-tests.el`, `vtable-tests.el`, `crm-tests.el`, etc. and fix any missing C-level TUI/OS edge cases.
2. Verify unmodified `startup.el`, `package.el`, `use-package.el`, and `straight.el` load and execute end-to-end.
3. Confirm 68/68 `emacs/test/lisp/emacs-lisp/*-tests.el` green.

## Exit gate G46

- Command: `EMACS_TEST_DIRECTORY=$PWD/emacs/test ./artifacts/tools/bloodmacs-dev --batch -l ert -l emacs/test/lisp/emacs-lisp/package-tests.el -f ert-run-tests-batch-and-exit`
- Two distinct clean verification passes and an independent 6-point Zero-Trust review recorded in `ledger.jsonl`.

## Verification evidence

pending

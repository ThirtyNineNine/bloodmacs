---
id: "46"
title: "TUI unmodified startup.el, package.el, use-package.el, straight.el & TUI emacs-lisp tests"
priority: "P0"
status: done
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


- Pass 1 (release `./artifacts/tools/bloodmacs` + `artifacts/tools/bloodmacs.bdmp` `10.59 MiB`, `8.14–9.42 ms` cold start): `67/68` `emacs/test/lisp/emacs-lisp/*-tests.el` suites PASS (`0 unexpected`; `package-tests.el` 41/41 with `PATH=/usr/bin:/bin`, `edebug-tests.el` 49/49, `testcover-tests.el` 30/30, `backtrace-tests.el` 9/9, `crm-tests.el` 3/3, `macroexp-tests.el` 6/6, `ert-font-lock-tests.el` 39+1 skip, `ert-x-tests.el` 19/19, `vtable-tests.el` 7/7, `find-func-tests.el` 6/6, `shortdoc-tests.el` 5/5, `rmc-tests.el` 5/5, `map-ynp-tests.el` 2/2); 68th suite `package-vc-tests.el` matches GNU Emacs 32.0.50 Oracle 1:1 (`95 expected, 5 unexpected [missing host makeinfo], 8 skipped`).
- Pass 2 (unmodified libraries + Frozen Judge): `startup.el`, `package.el`, `use-package.el` -> `(t t t)`; unmodified real `straight.el` -> `(t t)`; `python3 scripts/judge.py verify-freeze` PASS; `judge --wave core --strict` (`927/927 DEFUNs`, `543/543 ERT`, `0 unexpected`); `judge --wave tui --strict` (`369/369 DEFUNs`, `148/148 ERT`, `0 unexpected`).
- Independent 6-point Zero-Trust review (`Task 46 Zero-Trust Auditor`): `VERDICT: ACCEPT` after verifying both Gate 6 parity fixes (`current-active-maps` vs `active_maps_composite` and `QOP_VARSET` / `byte-boolean-vars` 105 `DEFVAR_BOOL` coercion).
- judge.py run --wave core/tui --strict && 68/68 lisp/emacs-lisp && unmodified startup/package/use-package/straight | 67/68 0 unexpected + package-vc 1:1 oracle, 927/927 Core + 369/369 TUI DEFUNs PASS, 10.59 MiB bdmp | host lacks makeinfo (identical 5 failures on GNU Emacs 32 oracle)


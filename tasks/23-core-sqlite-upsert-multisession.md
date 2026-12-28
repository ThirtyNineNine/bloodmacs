---
id: "23"
title: "Core SQLite UPSERT (ON CONFLICT DO UPDATE) & multisession-tests.el 5/5 parity"
priority: "P0"
status: done
depends_on: ["G20"]
gate_out: "G23"
tz: ["FR-05", "FR-11", "NFR-01", "NFR-04"]
scenarios: ["scenarios/23-core-sqlite-upsert-multisession.feature"]
contracts: ["docs/contracts/elisp-runtime.md", "docs/contracts/oracle.md"]
files: ["core/libs/sqlite_bridge.blood", "core/host_libs_ext.blood"]
---

## Outcome

Implement SQLite `ON CONFLICT (...) DO UPDATE SET ...` (`UPSERT`, including `excluded.<col>`) in `core/libs/sqlite_bridge.blood` so unmodified `emacs/test/lisp/emacs-lisp/multisession-tests.el` passes 5/5.

### Paths

- Bad path: when UPSERT targeting a conflicting primary/unique key with `excluded.<col>` expressions or invalid column, then updates conflicting row atomically or raises `sqlite-error` on invalid SQL/column; invariant: table state remains consistent with zero duplicate keys or partial writes.
- Bad path: when Read-only or closed SQLite handle receiving UPSERT, then signals `sqlite-error` cleanly without panicking or corrupting DB state; invariant: closed/read-only handles never mutate underlying files.
- Happy path: when Unmodified `emacs/test/lisp/emacs-lisp/multisession-tests.el`, then passes 5/5 expected, 0 unexpected, matching GNU Emacs 32.0.50.

## Subtasks

1. Parse and execute `ON CONFLICT (...) DO UPDATE SET ...` and `DO NOTHING` with `excluded.` resolution in `core/libs/sqlite_bridge.blood`.
2. Ensure `sqlite-execute` returns exact row-change counts and error shapes expected by `multisession.el`.
3. Run unmodified `multisession-tests.el` and `sqlite-tests.el` to 100% PASS.

## Exit gate G23

- Command: `EMACS_TEST_DIRECTORY=$PWD/emacs/test ./artifacts/tools/bloodmacs-dev --batch -l ert -l emacs/test/lisp/emacs-lisp/multisession-tests.el -f ert-run-tests-batch-and-exit`
- Two distinct clean verification passes and an independent 6-point Zero-Trust review recorded in `ledger.jsonl`.

## Verification evidence


- sqlite-tests.el + multisession-tests.el + 30+ UPSERT oracle probes | sqlite-tests 13/13 PASS, multisession-tests 5/5 PASS, composite UNIQUE + BMSQL2 + readonly/atomic rollback 1:1 Emacs 32, Auditor ACCEPT (92af08f7) | subr-arity remains (0 . many) matching existing sqlite subrs

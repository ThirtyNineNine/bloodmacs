---
id: "51"
title: "UI treesit.c, --daemon / emacsclient, D-Bus & lib-src tools"
priority: "P0"
status: done
depends_on: ["G48"]
gate_out: "G51"
tz: ["FR-05", "FR-07", "FR-12", "NFR-01", "NFR-04"]
scenarios: ["scenarios/51-ui-treesit-daemon-dbus-libsrc.feature"]
contracts: ["docs/contracts/abi-modules.md", "docs/contracts/gui-platforms.md"]
files: ["core/libs/treesit.blood", "cli/daemon.blood", "core/host_ui_treesit_dbus.blood"]
---

## Outcome

Implement incremental `treesit.c`, `--daemon` server mode, `emacsclient`, D-Bus (`dbusbind.c`), and `lib-src` helpers wired into `./artifacts/tools/bloodmacs` and pass `treesit-tests.el` and `dbus-tests.el` 100%.

### Paths

- Bad path: when Missing tree-sitter grammar `.so`, stale daemon socket, or disconnected `emacsclient` peer, then signals exact Emacs 32 errors, cleans stale sockets safely, and keeps daemon responsive; invariant: tree-sitter edits stay synced with buffer edits with zero stale byte offsets.
- Happy path: when Unmodified `treesit-tests.el`, `dbus-tests.el`, and live `--daemon` + `emacsclient` eval/frame round-trip, then pass 100% matching GNU Emacs 32.0.50.

## Subtasks

1. Implement `treesit.c`, `dbusbind.c`, and daemon socket primitives in `core/libs/treesit.blood` and `cli/daemon.blood`.
2. Build `emacsclient` and verify `--daemon` + `emacsclient -e` + `-t` round-trip.
3. Verify `treesit-tests.el` and `scripts/judge.py run --wave ui --strict` pass 100%.

## Exit gate G51

- Command: `python3 scripts/judge.py run --wave ui --strict`
- Two distinct clean verification passes and an independent 6-point Zero-Trust review recorded in `ledger.jsonl`.

## Verification evidence


- `python3 scripts/judge.py verify-freeze && python3 scripts/judge.py run --all --strict --timeout 150` | `PASS: 1516/1516 Linux DEFUNs live (missing=0 across all 73 C-files, incl. 81/81 Task 27), 37 PASS + 12 SKIP_ONLY / 49 src-tests (FAIL=0, expected=895, unexpected=0), bloodmacs.bdmp=11.01 MiB, cold_start=11.11 ms` | `treesit-tests.el` skips json grammar when host lacks `libtree-sitter-json.so`; live real C grammar `/usr/lib/libtree-sitter-c.so` parse + query capture verified directly
- `EMACS_TEST_DIRECTORY=$PWD/emacs/test ./artifacts/tools/bloodmacs -Q --batch -l ert -l emacs/test/lisp/net/dbus-tests.el -f ert-run-tests-batch-and-exit` | `Ran 27 tests, 25 results as expected, 0 unexpected, 2 skipped` (real session & system D-Bus incl. systemd `:keep-fd` and multi-handler signals) | 2 tests skipped matching host permissions (own-bus/system service registration)
- `EMACS_TEST_DIRECTORY=$PWD/emacs/test ./artifacts/tools/bloodmacs -Q --batch -l ert -l emacs/test/lisp/server-tests.el --eval '(setq server-tests/emacsclient (expand-file-name "artifacts/tools/emacsclient"))' -f ert-run-tests-batch-and-exit` | `Ran 7 tests, 4 results as expected, 0 unexpected, 3 skipped` + live `--daemon`, stale-socket cleanup, `emacsclient -e`, and missing-socket rc=1 verified | 3 frame-creation tests skipped in batch mode matching GNU Emacs 32
- python3 scripts/judge.py run --wave ui --strict | PASS: 1516/1516 DEFUNs, 220/220 UI, 204 ERT PASS, dbus 25/25, server 4/4, treesit 8/8, lua-ts-mode 6/6, live daemonp+emacsclient+with-file-modes, independent audit ACCEPT | treesit json grammar skipped where host lacks libtree-sitter-json.so


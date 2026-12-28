---
id: "51"
title: "UI treesit.c, --daemon / emacsclient, D-Bus & lib-src tools"
priority: "P0"
status: active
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

pending

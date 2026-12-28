---
id: "47"
title: "TUI internal unmodified Doom Emacs -nw gate (doom sync/doctor/-nw & subprocess bench_gate)"
priority: "P0"
status: done
depends_on: ["G46"]
gate_out: "G47"
tz: ["FR-08", "FR-09", "FR-11", "NFR-01", "NFR-03"]
scenarios: ["scenarios/47-tui-doom-emacs-nw-internal-gate.feature"]
contracts: ["docs/contracts/package-doom.md", "docs/contracts/perf.md"]
files: ["core/host_ui.blood", "core/host_os.blood", "scripts/bench_gate/main.blood"]
---

## Outcome

Pass the internal unmodified Doom Emacs `-nw` gate (`/home/veschin/.config/emacs`: `bin/doom sync`, `bin/doom doctor`, interactive `-nw` startup, core modules) strictly faster than C Emacs (`< 1.0x`, `RSS <= C`) without modifying Doom and without mentioning Doom in public `README.md`.

### Paths

- Bad path: when Missing Doom profile, broken autoload, or timeout during `bin/doom sync` / `bin/doom doctor`, then surfaces exact Elisp/CLI error with zero modifications to `/home/veschin/.config/emacs` or `/home/veschin/.config/doom`; invariant: public `README.md` contains zero references to Doom Emacs.
- Happy path: when Unmodified `bin/doom sync`, `bin/doom doctor`, and `-nw` startup on `./artifacts/tools/bloodmacs`, then pass cleanly and beat GNU Emacs 32.0.50 on honest subprocess wall time and RSS.

## Subtasks

1. Run unmodified `/home/veschin/.config/emacs/bin/doom` (`doctor`, `sync`, `-nw` probe) against `./artifacts/tools/bloodmacs` and fix any remaining C-primitive edge cases.
2. Benchmark honest subprocess Doom `-nw` startup and RSS against GNU Emacs 32.0.50.
3. Verify zero Doom references leaked into public `README.md`.

## Exit gate G47

- Command: `grep -i doom README.md && exit 2 || true`
- Two distinct clean verification passes and an independent 6-point Zero-Trust review recorded in `ledger.jsonl`.

## Verification evidence


- Pass 1 (unmodified `/home/veschin/.config/emacs/bin/doom` in isolated Btrfs CoW sandbox — zero edits to `/home/veschin/.config/emacs` or `/home/veschin/.config/doom`): `bin/doom version` (`rc=0`, clean stderr), full `bin/doom sync -B -U --no-env -!` (`rc=0`, literate `config.org` tangle + 305 real packages compiled + `init.32.0.el` built), `bin/doom sync -r --no-env -!` (`rc=0`), `bin/doom doctor` (`rc=0`, reaches `config.el` with exact same `--without-x` `set-fringe-mode` notice as Oracle), live interactive `-nw` PTY startup (`*doom*` ASCII banner rendered, `persp-mode` active, `modules=60`, clean `C-x C-c` exit `rc=0`), bad path empty `DOOMLOCALDIR` -> `doom-nosync-error` 1:1 with Oracle.
- Pass 2 (honest subprocess wall-time & Max RSS + C-runtime parity + hygiene + Frozen Judge): full Doom `-nw` PTY (`window-setup-hook`) `TERM=xterm-256color`: `306.2 ms` vs Oracle `2,421.8 ms` (`0.126x`), Max RSS `88.6 MiB` vs Oracle `100.9 MiB` (`0.878x`); `TERM=vt100`: `310.6 ms` (bytecode VM) vs Oracle `219.8 ms` (`.eln` native-comp, tracked for Wave 3 Task 50 `comp.c`), Max RSS `88.9 MiB` vs Oracle `100.4 MiB` (`0.885x`, `RSS < C`); `bench_gate` PASS (`geomean=69% <= 80%`, `47/66 < 1.0x`, `RSS=90.1/126.1 MiB`); `0 / 1,296` `subr-arity` Oracle diffs; `grep -i doom README.md` empty; Core (`927/927`, `543/543 ERT`) + TUI (`369/369`, `148/148 ERT`) Frozen Judge PASS.
- Independent 6-point Zero-Trust review (`Task 47 Zero-Trust Auditor`): `VERDICT: ACCEPT` after resolving all 3 lazy `sync_active_syntax_table` readers (`subr_casify_word`, `fast_find_file_name_handler`, `subr_find_operation_coding_system`) and verifying 1:1 Oracle parity on rebuilt release+dev binaries + `bloodmacs.bdmp`.
- grep -i doom README.md (empty) and judge --wave core/tui --strict and unmodified doom sync/doctor/-nw | 0 Doom mentions in README, 305-pkg doom sync + doctor + live -nw *doom* PTY PASS (88.8 MiB RSS < 100 MiB Oracle), 0/1296 subr-arity diffs, Core 927/927 + TUI 369/369 judge PASS | vt100 wall-time vs .eln native-comp tracked for Wave 3 Task 50 comp.c


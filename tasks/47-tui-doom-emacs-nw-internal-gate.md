---
id: "47"
title: "TUI internal unmodified Doom Emacs -nw gate (doom sync/doctor/-nw & subprocess bench_gate)"
priority: "P0"
status: pending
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

pending

---
id: "48"
title: "WAVE-EXIT TUI Checkpoint: 100% TUI src-tests, live -nw, packages, Doom -nw & bench_gate, owner demo"
priority: "P0"
status: pending
depends_on: ["G47"]
gate_out: "G48"
tz: ["FR-06", "FR-07", "FR-08", "FR-09", "FR-11", "NFR-01", "NFR-02", "NFR-03", "NFR-07", "NFR-10"]
scenarios: ["scenarios/48-wave-exit-tui-checkpoint.feature"]
contracts: ["docs/contracts/acceptance.md", "docs/contracts/display.md", "docs/contracts/package-doom.md", "docs/contracts/perf.md"]
files: ["README.md", "TODO.md"]
verify: ["python3 scripts/judge.py verify-freeze", "python3 scripts/judge.py run --wave core --strict", "python3 scripts/judge.py run --wave tui --strict"]
---

## Outcome

Complete Wave 2 TUI Checkpoint acceptance: 1,296/1,296 Core+TUI DEFUNs, 43/43 Core+TUI `src-tests` PASS, 68/68 `lisp/emacs-lisp` PASS, live `bloodmacs -nw` over `Vm` (zero `cli/tty_app.blood`), unmodified packages + internal Doom `-nw` PASS, honest `bench_gate <= 0.80x` and `RSS <= C`, and live owner demo.

### Paths

- Bad path: when Any TUI test failure, `cli/tty_app.blood` remnant, `bench_gate` regression, or Doom mention in `README.md`, then blocks `G48` and prevents Wave 3 UI from starting; invariant: Wave 2 delivers a complete, usable terminal Emacs replacement before GUI work starts.
- Happy path: when Release build passes Core+TUI frozen judge, live `-nw` PTY verification, packages, internal Doom `-nw`, and honest `bench_gate`, then all exit 0 and `README.md` reports 100% Core + 100% TUI Checkpoint.

## Subtasks

1. Build release `./artifacts/tools/bloodmacs` (`BLOOD_JOBS=4 BLOOD_THREADS=4 nice -n 19 --opt 3 --lto thin`) and regenerate `.bdmp`.
2. Run frozen judge (`--wave core --strict` and `--wave tui --strict`), `./scripts/parity_report.sh`, honest `bench_gate`, and internal Doom `-nw` verification.
3. Complete independent Zero-Trust review, merge `--no-ff` into `main`, push `origin`, and demonstrate live `bloodmacs -nw` to owner.

## Exit gate G48

- Command: `python3 scripts/judge.py verify-freeze && python3 scripts/judge.py run --wave core --strict && python3 scripts/judge.py run --wave tui --strict && ./artifacts/tools/bench_gate`
- Two distinct clean verification passes and an independent 6-point Zero-Trust review recorded in `ledger.jsonl`.

## Verification evidence

pending

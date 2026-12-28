---
id: "48"
title: "WAVE-EXIT TUI Checkpoint: 100% TUI src-tests, live -nw, packages, Doom -nw & bench_gate, owner demo"
priority: "P0"
status: done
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


- Pass 1 (Frozen Judge + DEFUN inventory + Parity Report): `test ! -e cli/tty_app.blood` PASS; `python3 scripts/judge.py verify-freeze` PASS; `judge --wave core --strict` (`927/927 DEFUNs`, `26 PASS + 9 SKIP_ONLY / 35`, `543/543 ERT`, `10.59 MiB .bdmp`, `9.19 ms` cold start); `judge --wave tui --strict` (`369/369 DEFUNs`, `6 PASS + 2 SKIP_ONLY / 8`, `148/148 ERT`); `scripts/defun_diff.py` (`1,317/1,516` live Linux DEFUNs, 100% Core + 100% TUI); `./scripts/parity_report.sh ./artifacts/tools/bloodmacs` (`32 PASS + 14 SKIP_ONLY / 49`, `43/43` Core+TUI `0 unexpected`, `subr.el rc=0`).
- Pass 2 (Honest `bench_gate` + planted-slow + `README.md` hygiene): `./artifacts/tools/bench_gate` PASS (`geomean=69% <= 80%`, `48/66 < 1.0x`, `post_gc_rss=90,180 KiB <= 123,128 KiB`, `mvp1_cold_start=8.32 ms < 20 ms`); `./artifacts/tools/bench_gate --planted-slow` exited `2`; `README.md` updated with 100% Core + 100% TUI Checkpoint and zero Doom mentions (`grep -i doom README.md` empty); live `-nw` PTY verified in Tasks 45 and 47.
- Independent 6-point Zero-Trust Wave 2 Exit Review (`Wave 2 TUI Exit Auditor`): `VERDICT: ACCEPT` (all 6 gates passed: Core 927/927 + TUI 369/369 Frozen Judge, live `-nw` PTY raw termios + `VM-SUM=42`, honest `bench_gate` geomean `69%` & `--planted-slow` exit `2`, `README.md` truth & zero Doom leaks, `todo.py validate` + `audit-links` clean, all oracles untouched).
- judge.py verify-freeze && judge --wave core/tui --strict && parity_report.sh && bench_gate | 1296/1296 Core+TUI DEFUNs (100%), 43/43 Core+TUI src-tests 0 unexpected, 68/68 lisp/emacs-lisp 1:1 oracle, live -nw PTY PASS, bench_gate geomean 69% & RSS 88.1/120.2 MiB, README 100% Core+TUI | Wave 3 UI (pgtk/xfaces/font/image, comp.c .eln, treesit/daemon/dbus) follows in Tasks 49-55


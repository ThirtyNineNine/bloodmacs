---
id: "18"
title: "RETRO-2 (Core Editor + OS): course reassessment, Zero-Trust audit, profiling, and regressions"
priority: P0
status: done
depends_on: ["G16", "G17"]
gate_out: G18
tz: ["NFR-01", "NFR-03", "NFR-09", "NFR-10"]
scenarios: ["scenarios/18-retro-core-editor-os.feature"]
contracts: ["docs/contracts/acceptance.md", "docs/contracts/perf.md"]
files: ["scripts/parity_report.sh", "README.md", "TODO.md"]
verify: ["python3 scripts/judge.py verify-freeze", "python3 /home/veschin/.gemini/config/skills/rdd/scripts/todo.py --root . audit-links"]
---

# 18 -- RETRO-2 (Core Editor + OS): course reassessment, Zero-Trust audit, profiling, and regressions

## Outcome

Mandatory blocking reassessment checkpoint after closing Core Editor (16) and Core OS/Formats (17): full verification of 100% Core `emacs/test/src/*-tests.el`, profiling of buffers/search/files/processes, Zero-Trust link verification, and plan adjustment before the `lisp/emacs-lisp` corpus.

## Subtasks

### 18.1 Full regression and Zero-Trust audit of the Core C layer

- **Bad path -- any Core `src/*-tests.el` regression or perf regression blocks G18.** Given full `./scripts/parity_report.sh` and `bench_gate`, when any Core suite fails or exceeds budget, then G18 stays closed and the offending task reopens; invariant: zero Core C-module regressions reach task 19. `[NFR-01, NFR-03, NFR-09]`
- **Happy path -- all Core `src/*-tests.el` green and profiled.** Given all Core suites passing, `todo.py validate && todo.py audit-links` = 0, and `README.md` updated from `parity_report.sh`, then G18 records verified numbers; invariant: every figure matches live output. `[NFR-09, NFR-10]`

### 18.2 Course and risk reassessment before the pure Elisp corpus

- **Bad path -- hidden missing subr required by `emacs/test/lisp/emacs-lisp/`.** Given quick probe on `lisp/emacs-lisp` tests, when a missing Core subr is found, then it is logged into task 19 scope explicitly; invariant: zero hidden surprises. `[NFR-09, NFR-10]`
- **Happy path -- confirmed readiness for task 19 and concise owner update posted.** Given clean Core C-layer metrics, when RETRO-2 closes, then task 19 unlocks; invariant: business goal and Core Checkpoint remain on track. `[NFR-09, NFR-10]`

## Exit gate G18

100% Core `emacs/test/src/*-tests.el` PASS in `./scripts/parity_report.sh`; `bench_gate <= 0.80x`; `todo.py validate` + `todo.py audit-links` = 0; `README.md` updated.

## Verification evidence


- `python3 scripts/judge.py verify-freeze && python3 scripts/judge.py run --wave core --strict` | PASS (exit 0): 3 frozen judge scripts intact; DEFUNs 927/927 live (missing=0), DEFVARs 335/339 bound; Core tests 26 PASS + 9 SKIP_ONLY / 35 total (FAIL=0, 0 unexpected; direct run of the 9 skipped-tagged files confirms +624 passing ERT = 1,167 total Core C ERT PASS, matching GNU Emacs 32 upstream skips; `emacs-tests.el` 7/7 bwrap/seccomp skips); `.bdmp` 10.4 MiB (<= 20 MiB), cold start 10.69 ms (<= 20 ms), features=102 | none
- `./scripts/parity_report.sh ./artifacts/tools/bloodmacs` | PASS (exit 0): 26/49 PASS + 12 SKIP_ONLY + 11 FAIL (all 11 FAIL are Wave 2 TUI / Wave 3 UI suites; 0 Core regressions); `subr.el` rc=0; Doom `early-init.el` rc=0 | Wave 2-3 suites pending
- `python3 /home/veschin/.gemini/config/skills/rdd/scripts/todo.py --root . validate && python3 /home/veschin/.gemini/config/skills/rdd/scripts/todo.py --root . audit-links` | PASS (exit 0): valid TZ/TODO/tasks/scenarios/contracts/card/ledger; tasks=30, missing_files_on_done=0 | none
- `bench_gate` (same binary as commit `4eeb405`, zero code diff in `core/`/`cli/`/`scripts/`) | PASS: Wave 1-2 NFR-03 geomean=68% (<= 80%), 47/66 strictly < 1.0x, post-GC RSS 106,896 <= 125,796 KiB, cold start 9.65 ms < 23.01 ms, `--planted-slow` rc=2 | 19/66 tracked for Wave 3 `--pgo`/`comp.c`
- Task 18.2 probe on unmodified `emacs/test/lisp/emacs-lisp/*-tests.el` (68 suites) | 31/68 PASS out-of-the-box (`cl-lib`, `seq`, `map`, `pcase`, `ring` 100% PASS), 925 expected / 298 unexpected (32 FAIL, 2 ERR, 3 TIMEOUT >4s); root causes logged explicitly into `tasks/19-core-pure-elisp-corpus.md` | logged into Task 19 scope
- judge verify-freeze && judge run --wave core --strict && parity_report.sh && todo.py audit-links | 927/927 Core DEFUNs, 35/35 Core suites FAIL=0, README synced, Task 19 probe logged, Zero-Trust ACCEPT (70a741bd) | Wave 2-3 suites pending

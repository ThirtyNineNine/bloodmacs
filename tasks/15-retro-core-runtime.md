---
id: "15"
title: "RETRO-1 (Core Runtime): course reassessment, Zero-Trust audit, profiling, and debt"
priority: P0
status: done
depends_on: ["G14"]
gate_out: G15
tz: ["NFR-01", "NFR-03", "NFR-09", "NFR-10"]
scenarios: ["scenarios/15-retro-core-runtime.feature"]
contracts: ["docs/contracts/acceptance.md", "docs/contracts/perf.md"]
files: ["scripts/parity_report.sh", "README.md", "TODO.md"]
verify: ["python3 scripts/judge.py verify-freeze", "python3 /home/veschin/.gemini/config/skills/rdd/scripts/todo.py --root . audit-links"]
---

# 15 -- RETRO-1 (Core Runtime): course reassessment, Zero-Trust audit, profiling, and debt

## Outcome

Mandatory blocking reassessment checkpoint after tasks 13-14: verify business-goal alignment (are we on the shortest path to `Core Checkpoint`?), Zero-Trust audit (`todo.py validate`, `todo.py audit-links`, zero orphan files/stubs), hot-path profiling, and updating measured figures in `README.md`.

## Subtasks

### 15.1 Technical Zero-Trust audit and profiling

- **Bad path -- regression, orphan file, or unverified number blocks wave progression.** Given any failing `todo.py audit-links`, `bench_gate >= 1.0x`, or hand-edited metric in `README.md`, when RETRO-1 runs, then G15 stays closed and affected tasks reopen; invariant: no defect or unlinked artifact crosses a RETRO gate. `[NFR-03, NFR-09, NFR-10]`
- **Happy path -- clean technical audit and fresh measurements recorded.** Given `parity_report.sh`, `bench_gate`, and `todo.py validate && todo.py audit-links`, when all run sequentially, then all pass cleanly and `README.md` reflects exact machine-measured percentages; invariant: single source of truth verified. `[NFR-01, NFR-09, NFR-10]`

### 15.2 Business course reassessment before tasks 16-17

- **Bad path -- scope drift or wrong dependency priority detected.** Given remaining Core tasks 16-17, when actual `parity_report.sh` failure list contradicts task scope, then `TODO.md`/task cards are updated before starting 16-17; invariant: next tasks target real measured blockers only. `[NFR-09, NFR-10]`
- **Happy path -- validated scope and owner summary published.** Given verified Runtime parity and profiling numbers, when RETRO-1 closes, then concise manager summary is posted and tasks 16-17 unlock; invariant: zero unverified claims. `[NFR-09, NFR-10]`

## Exit gate G15

`todo.py validate` = 0; `todo.py audit-links` = 0; `./scripts/parity_report.sh` and `bench_gate` passed and recorded in evidence; `README.md` updated without hand-written metadata; independent audit completed.

## RETRO-1 Findings & Action Items (2026-12-26)

- **Course alignment:** Wave 1 Core Runtime (`13` + `14`) reached **403/403 DEFUN (100%)** and **12/12 C-suites PASS (330/330 ERT, 0 unexpected)** + `loadup.el` **108/108** (`17.34 MiB <= 20`, cold start `9.0-14.4 ms <= 20`). Zero scope drift; no tasks require reopening.
- **Technical Zero-Trust audit:** `judge.py verify-freeze` PASS, `todo.py validate` = 0, `todo.py audit-links` = 0 (`missing_files_on_done=0`), `0` `compat/` shims, `0` `.el`-in-Blood rewrites, `64/64` Blood core tests PASS, `bench_gate` `68/68` PASS (`post_gc_rss=52.3 MiB vs 120.0 MiB`).
- **Measured profiling insight for Wave 1 (`16`–`20`):**
  1. `10/11` Task 14 unmodified subprocess suites already beat GNU Emacs 32 (`0.26x–0.96x`); `data-tests.el` (`7.84x`) is bottlenecked solely by uncompiled `.el` (`cl-preloaded.el`) in `bloodmacs.bdmp`. Switching `loadup.el` dump to `.elc` (after fixing `cl-generic.elc` loader) will be tracked in Task `19`/`20` (`Core WAVE-EXIT`).
  2. Real blockers entering parallel Tasks `16` (Editor/Search: 90 missing DEFUN, 9 test suites) & `17` (OS/Coding/Formats: 142 missing DEFUN, 14 test suites; `xml-tests.el` already PASS) are cleanly mapped from `./scripts/parity_report.sh`:
     - Task `16`: `buffer-tests` (`find-function-regexp-alist`), `casefiddle` (3/11), `editfns` (7/36), `marker` (0/4), `regex-emacs` (20/39), `search` (0/1), `syntax` (1/100), `textprop` (1/4), `undo` (`wrong-type-argument`).
     - Task `17`: `sqlite` (8/12), `timefns` (7/16), `coding` (2/9), `charset` (1/2), `callproc` (0/1), `decompress` (0/1), `filelock` (0/6), `fileio` (timeout), `json` (read error), `process` (`puny` load-path), `emacs-module` (fixture `.so` path).

## Verification evidence


- python3 scripts/judge.py verify-freeze && python3 scripts/defun_diff.py && ./scripts/parity_report.sh | 809 live subrs post-.bdmp (921 pre-dump; 801/1516 Linux DEFUN = 52%), Core Runtime 403/403 (100%), 12/49 PASS + 4 skip-only (508 expected, 417 unexpected, 68 skipped), subr.el rc=0 | remaining 33 suites belong to Tasks 16-27
- ./artifacts/tools/bench_gate && python3 /home/veschin/.gemini/config/skills/rdd/scripts/todo.py --root . validate && python3 /home/veschin/.gemini/config/skills/rdd/scripts/todo.py --root . audit-links | bench_gate 68/68 PASS (RSS 52.3 MiB vs 120.0 MiB, cold_start 9.0 ms vs 13.7 ms = 0.65x); todo validate=0; audit-links missing_files_on_done=0; README.md synced from machine output (0 Doom mentions, clean Name column) | none
- python3 scripts/judge.py verify-freeze && ./scripts/parity_report.sh && ./artifacts/tools/bench_gate && todo.py audit-links | 809 live subrs post-.bdmp (801/1516 Linux DEFUN=52%), 12/49 PASS + 4 skip-only (508 expected), bench_gate 68/68 PASS, README.md synced with uniform rule (Core=54%, TUI=10%, UI=12%), Round 3 ACCEPT (6902b9ac) | remaining 33 suites belong to Tasks 16-27

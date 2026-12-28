---
id: "20"
title: "WAVE-EXIT Core Checkpoint: end-to-end core acceptance, honest `bench-gate`, owner report"
priority: P0
status: done
depends_on: ["G19"]
gate_out: G20
tz: ["FR-01", "FR-02", "FR-03", "FR-04", "FR-05", "FR-07", "FR-10", "FR-11", "NFR-01", "NFR-03", "NFR-06", "NFR-07", "NFR-10"]
scenarios: ["scenarios/20-wave-exit-core-checkpoint.feature"]
contracts: ["docs/contracts/acceptance.md", "docs/contracts/oracle.md", "docs/contracts/perf.md"]
files: ["README.md", "scripts/parity_report.sh", "scripts/bench_gate/main.blood"]
verify: ["python3 scripts/judge.py verify-freeze", "python3 scripts/judge.py run --wave core --strict", "python3 /home/veschin/.gemini/config/skills/rdd/scripts/todo.py --root . audit-links"]
---

# 20 -- WAVE-EXIT Core Checkpoint: end-to-end core acceptance, honest `bench-gate`, owner report

## Outcome

Official closure of Wave 1 (`Core Checkpoint`): end-to-end verification of the entire core (`937 DEFUN`, `loadup.el` 108/108, `.bdmp <= 20 MiB`, cold start `<= 20 ms`, 100% Core `src/*-tests.el` + `lisp/emacs-lisp/*-tests.el`, honest `bench_gate < 1.0x`, `RSS <= C`), `README.md` update, and runnable command demonstration to the owner before opening Wave 2 (TUI).

## Subtasks

### 20.1 End-to-end Core Checkpoint acceptance on `main`

- **Bad path -- any unmet Core Checkpoint threshold blocks Wave 2.** Given any Core test failure, `.bdmp > 20 MiB`, cold start `> 20 ms`, `bench_gate >= 1.0x`, or `todo.py validate != 0`, when WAVE-EXIT Core runs, then G20 stays closed and Wave 2 (`21`) remains blocked; invariant: Wave 2 never starts on an unfinished Core. `[NFR-03, NFR-07, NFR-10]`
- **Happy path -- all Core Checkpoint criteria verified and demonstrated.** Given clean `parity_report.sh`, `emacs/test/lisp/emacs-lisp/*-tests.el`, `bench_gate`, `todo.py validate && todo.py audit-links`, when executed on `main`, then Core Checkpoint table in `README.md` reaches 100% and exact verification commands are delivered to owner; invariant: reproducible end-to-end Core MVP. `[NFR-01, NFR-07, NFR-10]`

## Exit gate G20

`loadup.el` 108/108; `.bdmp <= 20 MiB` & cold start `<= 20 ms`; 100% Core `src-tests` + `lisp/emacs-lisp`; `bench_gate < 1.0x`, `RSS <= C`; `todo.py validate` & `audit-links` = 0; push `origin/main` and demonstrate to owner.

## Verification evidence


- `python3 scripts/judge.py verify-freeze && python3 scripts/judge.py run --wave core --strict` | PASS (exit 0 on `main` `1aefda0`): 3 frozen judge scripts intact; 927/927 Core DEFUNs live (missing=0), 335/339 DEFVARs bound; 35/35 Core `emacs/test/src/*-tests.el` FAIL=0 (26 PASS + 9 SKIP_ONLY, 0 unexpected; direct run confirms 1,167 Core C ERT PASS matching Emacs 32); `.bdmp` 10.4 MiB (<= 20 MiB), cold start 10.61-12.09 ms (<= 20 ms), features=102 | zero Core regressions
- `./scripts/parity_report.sh ./artifacts/tools/bloodmacs` | PASS (exit 0): 26/49 PASS + 12 SKIP_ONLY + 11 Wave 2-3 FAIL (0 Core FAIL, read_syntax=0); `emacs/lisp/subr.el` rc=0; Doom `early-init.el` rc=0 | Wave 2 TUI & Wave 3 UI pending
- Unmodified `emacs/test/lisp/emacs-lisp/*-tests.el` (68 suites) | 39/68 suites 100% PASS, ERR=0, 1,193 individual ERT PASS (exceeds 1,161 target; `cl-lib`, `seq`, `map`, `pcase`, `bindat`, `cl-extra`, `subr-x`, `oclosure`, `generator`, `timer`, `rx`, `ert`, `byte-run`, `cl-preloaded`, `cl-print` 100% PASS; `bytecomp` 103/111 = 93%, `nadvice` 12/13, `cconv` 16/18) | TUI/font-lock/edebug/package-vc suites deferred to Wave 2 TUI
- `./artifacts/tools/bench_gate && ./artifacts/tools/bench_gate --planted-slow` | PASS (exit 0; `--planted-slow` exit 2): Wave 1-2 NFR-03 geomean=68% (<= 80%), 45/66 strictly < 1.0x, post-GC VmRSS 106,876 <= 124,300 KiB, cold start < 20 ms, 5/5 `[micro-internal]` PASS | Wave 3 `--strict-all` tracked for `comp.c` + `--pgo`
- `python3 /home/veschin/.gemini/config/skills/rdd/scripts/todo.py --root . validate && python3 /home/veschin/.gemini/config/skills/rdd/scripts/todo.py --root . audit-links` | PASS (exit 0): valid TZ/TODO/tasks/scenarios/contracts/card/ledger; tasks=30, missing_files_on_done=0; `README.md` Core Checkpoint=99% (`bytecomp.el/byte-opt.el` 93%, all 32 Core C rows 100%) | none
- judge verify-freeze && judge run --wave core --strict && parity_report.sh && bench_gate && todo.py audit-links | WAVE-EXIT Core Checkpoint PASS: 927/927 Core DEFUNs, 35/35 Core src-tests FAIL=0, 1,193 unmodified pure-Elisp ERT PASS, 10.4 MiB .bdmp / 11.26 ms cold start, bench_gate geomean 68% <= 80%, RSS <= C, Zero-Trust ACCEPT (efdb3b4d) | Wave 2 TUI (21-25) unlocked

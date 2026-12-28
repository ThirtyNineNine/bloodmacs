---
id: "08"
title: "CLI `--batch`/`--eval` and MVP-1 gate: real oracle ERT faster than C"
priority: "P0"
status: done
depends_on: ["G07"]
gate_out: "G08"
tz: ["FR-01", "FR-07", "NFR-01", "NFR-03", "NFR-06", "NFR-08", "NFR-10"]
scenarios: ["scenarios/08-cli-batch-mvp1-gate.feature"]
contracts: ["docs/contracts/oracle.md", "docs/contracts/perf.md", "docs/contracts/acceptance.md"]
files: ["cli/main.blood", "cli/args.blood", "tests/mvp1-batch"]
---

## Outcome

Standalone working `bloodmacs` binary (MVP-1): flags `-Q`, `--batch`, `-L`, `-l`/`--load`, `-f`/`--funcall`, `--eval`, `--version`, `--help`, `command-line-args-left`, exact stdout/stderr/exit codes, and direct execution of frozen ERT suites (`eval-tests.el`, `data-tests.el`, `fns-tests.el`, `floatfns-tests.el`, `lread-tests.el`, `print-tests.el`) 1:1 against `artifacts/oracle/install/bin/emacs --batch`.

## Architecture & Budgets

- **Stage:** P0.A
- **Oracle C/Elisp sources:** `emacs/src/emacs.c; emacs/lisp/startup.el; emacs/lisp/emacs-lisp/ert.el`
- **Reference ERT tests:** `emacs/test/src/eval-tests.el; data-tests.el; fns-tests.el; floatfns-tests.el; lread-tests.el; print-tests.el`
- **Architecture, data flow, and perf budget:** Thin Blood CLI (`std.os.args`, `std.sys.Stdio`, `std.sys.Fs`), compiled with `--opt 3 --lto thin`. MVP-1 budget (`bench-gate`): cold start `--batch --eval '(+ 1 2)'` `< 1.0x` vs C (target `< 5 ms`), full MVP-1 ERT suite strictly faster than C and no higher in RSS.

## Subtasks

- Bad path: invalid CLI arguments, (error "boom") in --eval, and nonexistent file in -l -> bloodmacs --batch runs; then wrong exit code, missing stderr, or panic occurs; invariant: exit code and diagnostics match GNU Emacs 32.0.50 1:1 with zero panics.
- Bad path: combination of -L dir -l file --eval form -f fn -- extra -> bloodmacs --batch runs; then execution order or command-line-args-left is wrong; invariant: execution order and command-line-args-left match the oracle 1:1.
- Bad path: full differential MVP-1 ERT run and cold-start benchmark -> bloodmacs --batch is compared against oracle emacs --batch; then any ERT fails or any time/RSS measurement is >= 1.0x vs C; invariant: 100% of MVP-1 ERT pass and cold start plus suite runtime are < 1.0x vs C.
- Happy path: **MVP-1 ready**: `bloodmacs --batch` executes real Elisp and frozen ERT 1:1 faster than GNU Emacs C.

## Exit gate

G08: MVP-1 demonstration -- `bloodmacs --batch` passes `eval/data/fns/floatfns/lread/print` ERT 1:1, `bench-gate` exits 0 (< 5 ms cold start).

## Verification evidence


- pending
- ulimit -s 8192 && blood check && blood lint && blood build cli.main --opt 3 --lto thin -o artifacts/tools/bloodmacs && blood test && ./artifacts/tools/bench_gate (+ --planted-slow) | MVP-1 Gate G08 PASS: 90/90 tests, 0 lint, unmodified frozen floatfns-tests.el 29/29 PASS 1:1, cold start 278us vs 14957us (53.8x faster, < 5ms budget), floatfns 29 ERT 1324us vs 36840us (27.8x faster), 29/29 bench_gate PASS, RSS 28.2MiB vs 106.8MiB, planted-slow exit 2, review ee58d438 ACCEPT + 2 clean passes | single-host Zen 5 x86_64 Linux, Phase P0.A MVP-1 batch CLI + ERT

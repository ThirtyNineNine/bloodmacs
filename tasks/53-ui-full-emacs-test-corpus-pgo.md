---
id: "53"
title: "UI full emacs/test/ corpus (6,914 ERT unmodified) & PGO/LTO release optimization"
priority: "P0"
status: pending
value: "Verify unmodified emacs/test/ corpus passes on Bloodmacs and validate release build budgets"
depends_on: ["G52"]
gate_out: "G53"
tz: ["FR-11", "NFR-01", "NFR-03", "NFR-06", "NFR-08"]
scenarios: ["scenarios/53-ui-full-emacs-test-corpus-pgo.feature"]
contracts: ["docs/contracts/oracle.md", "docs/contracts/perf.md", "docs/contracts/acceptance.md"]
files: ["core/host.blood", "scripts/bench_gate/main.blood"]
integration_point: ["cli/main.blood", "core/host.blood"]
verify: ["python3 scripts/judge.py verify-freeze", "python3 scripts/judge.py run --all --strict"]
---

## Outcome

Run and pass the entire unmodified `emacs/test/` corpus (6,914 ERT tests) with 0 unexpected failures vs GNU Emacs 32.0.50 and apply PGO + LTO release build pipeline confirming `--strict-all` `< 1.0x` on 66/66 workloads and `RSS <= C`.

### Paths

- Bad path: when Any unexpected ERT failure in `emacs/test/` or PGO build slowdown/RSS regression, then fixes root C-primitive defect in Blood without touching `emacs/test/` or adding `compat/` shims; invariant: read-only oracle corpus stays 100% unmodified.
- Happy path: when Full `emacs/test/` corpus (6,914 ERT) and PGO/LTO `bench_gate --strict-all`, then pass 100% matching GNU Emacs 32.0.50 and beating C on 66/66 workloads.

## Subtasks

1. Run the complete unmodified `emacs/test/` suite and resolve any remaining C-primitive parity gaps.
2. Configure reproducible PGO (`--pgo generate` -> `--pgo use`) + `--opt 3 --lto thin` release build.
3. Verify `--strict-all` 66/66 `< 1.0x` and `RSS <= C`.

## Exit gate G53

- Command: `./artifacts/tools/bench_gate --strict-all && ./artifacts/tools/bench_gate --planted-slow || test $? -eq 2`
- Two distinct clean verification passes and an independent 6-point Zero-Trust review recorded in `ledger.jsonl`.

## Risks & Critique

- Full `emacs/test/lisp/` coverage includes 20 suites that fail or exceed 15s even on GNU Emacs 32.0.50 Linux Oracle (e.g., `epg`, `tramp`, `eglot`, `srecode`); parity must be measured strictly against the real Oracle without editing `emacs/test/`.

## Rollback

- Revert `core/host.blood` and affected runtime fixes to the prior green commit on `main`, rebuild `./artifacts/tools/bloodmacs`, and regenerate `./artifacts/tools/bloodmacs.bdmp`.

## Verification evidence

pending

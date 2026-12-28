---
id: "06"
title: "Core C built-ins (`data`, `fns`, `arith`, lists, vectors, strings)"
priority: "P0"
status: done
depends_on: ["G05"]
gate_out: "G06"
tz: ["FR-01", "FR-11", "NFR-01", "NFR-03", "NFR-10"]
scenarios: ["scenarios/06-core-subrs-builtins.feature"]
contracts: ["docs/contracts/elisp-runtime.md", "docs/contracts/perf.md"]
files: ["core/runtime/subr_data.blood", "core/runtime/subr_fns.blood", "core/runtime/subr_arith.blood", "core/runtime/subr_seq.blood", "tests/runtime-subrs"]
---

## Outcome

Complete set of pure C primitives required by standard ERT suites and libraries: `data.c` (predicates, `aref`/`aset`, `car`/`cdr`/`setcar`/`setcdr`, arithmetic, bitwise ops, `floatfns`), `fns.c` (`length`, `nth`, `nthcdr`, `memq`/`member`/`assq`/`assoc`, `append`, `nconc`, `reverse`/`nreverse`, `sort`, `copy-sequence`, `concat`, `vconcat`, `substring`, `mapcar`/`mapc`/`mapconcat`, `equal`, `plist-get`/`plist-put`), and a unified `u16` `Subr` table.

## Architecture & Budgets

- **Stage:** P0.A
- **Oracle C/Elisp sources:** `emacs/src/data.c; emacs/src/fns.c; emacs/src/floatfns.c; emacs/src/bignum.c`
- **Reference ERT tests:** `emacs/test/src/data-tests.el; emacs/test/src/fns-tests.el; emacs/test/src/floatfns-tests.el`
- **Architecture, data flow, and perf budget:** Built-in dispatch by `subr_id: u16` in a flat `match` (zero string comparisons); direct slice access to `Vector`/`RawStr`; stable TimSort/merge-sort in `sort`. Budget (`bench-gate`): arithmetic, `assq`/`memq`, `sort` 10k, and `concat`/`substring` strictly `< 1.0x` vs GNU Emacs C.

## Subtasks

- Bad path: cyclic list, improper list, out-of-range index, or wrong type -> nconc, nreverse, sort, nth, aref, aset, and substring are called; then hang, index panic, or wrong error type occurs; invariant: circular-list/args-out-of-range/wrong-type-argument match the oracle 1:1.
- Bad path: division by 0, negative shifts, bignum+float, Inf/NaN, mod/%/floor/ceiling/truncate/round -> arithmetic and math primitives are called; then Blood compiler trap or rounding/sign divergence from the oracle occurs; invariant: arith-error/range-error and rounding match GNU Emacs 32.0.50 1:1.
- Bad path: two cyclic cons/vector/string/hash-table graphs -> equal is called; then stack overflow or hang occurs; invariant: equal terminates in finite time and matches the oracle 1:1.
- Bad path: bench-gate on sort 10k, assq/memq, concat, mapcar, and arith loop -> runtime and allocations are compared against GNU Emacs C; then any primitive is >= 1.0x vs C; invariant: all measured primitives are strictly < 1.0x vs C.
- Happy path: Core C primitives are complete, pass 1:1 differential tests, and run faster than GNU Emacs C.

## Exit gate

G06: differential tests for `data`/`fns`/`floatfns` are green, `bench-gate` exits 0 (< 1.0x vs C), review, and 2 clean passes.

## Verification evidence


- pending
- ulimit -s 8192 && blood check && blood lint && blood test && ./artifacts/tools/bench_gate (+ --planted-slow) on main | 75/75 tests pass, 0 lint, immediate Subr(u16) + ~180 C-core subrs across subr_data/arith/fns/seq, all 25/25 bench-gate workloads < 1.0x vs byte-compiled Emacs 32 (sort_10k 34%, assq_memq_100k 74%, concat_sub_10k 66%, mapcar_10k 14%, arith_20k 39%, eval RSS 3.5MiB, total RSS 27.6MiB vs 97.5MiB), planted-slow exit 2, independent review ACCEPT + 2 clean passes | single-host Zen 5 x86_64 Linux, Tasks 02-06 batch runtime

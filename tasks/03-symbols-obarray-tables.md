---
id: "03"
title: "Bit-flagged symbols, Obarray, `hash-table`, `char-table`, and `purecopy`"
priority: "P0"
status: done
depends_on: ["G02"]
gate_out: "G03"
tz: ["FR-01", "NFR-01", "NFR-03", "NFR-05", "NFR-09", "NFR-10"]
scenarios: ["scenarios/03-symbols-obarray-tables.feature"]
contracts: ["docs/contracts/elisp-runtime.md", "docs/contracts/perf.md"]
files: ["core/runtime/symbol.blood", "core/runtime/obarray.blood", "core/runtime/tables.blood", "tests/runtime-tables"]
---

## Outcome

Dense symbol table (`SymbolCell` with `flags: u32`: `SPECIAL`/`CONSTANT`/`MACRO`/`INTERNED`/`KEYWORD`/`BOUND`/`FBOUND`, zero `Set<str>`), fast `obarray`, open-addressed `hash-table` (`eq`/`eql`/`equal` + weak modes), compact `char-table` (no `Map` in slots), and `purecopy`.

## Architecture & Budgets

- **Stage:** P0.A
- **Oracle C/Elisp sources:** `emacs/src/lread.c; emacs/src/fns.c; emacs/src/chartab.c; emacs/src/data.c`
- **Reference ERT tests:** `emacs/test/src/fns-tests.el; emacs/test/src/chartab-tests.el; emacs/test/src/data-tests.el`
- **Architecture, data flow, and perf budget:** `SymId = u32` (direct index into `Vec<SymbolCell>`), pre-interned constant IDs for special forms (`let`, `let*`, `if`, `while`, `setq`, `progn`, `quote`, `function`, `lambda`, `condition-case`, `catch`, `unwind-protect`) and standard error conditions -> zero string hashing in `eval`. `hash-table` uses Robin-Hood / open addressing with `u32` indices; `char-table` uses a 2/3-level flat index. Budget (`bench-gate`): `intern`/flag check/`gethash`/`puthash`/`char-table-range` < 1.0x vs C.

## Subtasks

- Bad path: set on nil/t/:kw and unintern of a symbol with live references -> set, makunbound, intern-soft, and unintern execute; then a constant is mutated or a live reference to an uninterned symbol breaks; invariant: setting-constant matches the oracle 1:1, and an uninterned cell stays alive while reachable.
- Bad path: hash-table with eq/eql/equal, cycles, and weakness key/value/key-or-value/key-and-value -> puthash/gethash/remhash/maphash and GC execute; then an infinite loop, wrong hash, or rehash failure occurs; invariant: equality, rehash, and weakness semantics match GNU Emacs 32.0.50 1:1.
- Bad path: char-table with parent, overlapping ranges, and 0..MAX_CHAR bounds -> set-char-table-range, char-table-range, and map-char-table execute; then range precedence is wrong or out-of-range MAX_CHAR is missed; invariant: ranges, inheritance, and errors match the oracle 1:1.
- Bad path: bench-gate on intern, 100k gethash/puthash, and char-table range -> Blood is compared against GNU Emacs C; then any measurement is >= 1.0x vs C or Set<str> is used; invariant: all measurements are < 1.0x vs C and all symbol flags use bitmasks.
- Retro: RETRO-1 after the 02-03 pair: audit pools/GC/tables, `blood profile --alloc`, and `bench-gate` against C.
- Happy path: Symbols, obarray, hash-table, and char-table pass 1:1 tests and run strictly `< 1.0x` against C.

## Exit gate

G03: tests and `bench-gate` < 1.0x vs C, RETRO-1 (02-03) with zero open findings, review, and 2 clean passes.

## Verification evidence


- pending
- blood check && blood lint && blood test && ./artifacts/tools/bench_gate (+ --planted-slow) && blood profile --prove on main | 57/57 tests pass, 0 lint, 124 proved (100.0% loop-proved), all 10 workloads <= 0.36x vs byte-compiled Emacs 32 (intern 35%, puthash 35%, gethash 21%, chartab 29%, RSS 30MiB vs 74MiB), independent review ACCEPT, 2 clean passes, RETRO-1 (02-03) clean with 0 open findings | single-host Zen 5 x86_64 Linux, batch foundation Tasks 02-03 only

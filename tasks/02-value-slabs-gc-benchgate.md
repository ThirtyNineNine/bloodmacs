---
id: "02"
title: "8B tagged Value (62-bit Fixnum), typed pools, exact GC, and `bench-gate`"
priority: "P0"
status: done
depends_on: ["G01"]
gate_out: "G02"
tz: ["FR-01", "NFR-01", "NFR-02", "NFR-03", "NFR-05", "NFR-10"]
scenarios: ["scenarios/02-value-slabs-gc-benchgate.feature"]
contracts: ["docs/contracts/elisp-runtime.md", "docs/contracts/perf.md"]
files: ["core/runtime/value.blood", "core/runtime/pool.blood", "core/runtime/gc.blood", "scripts/bench_gate", "tests/runtime-alloc"]
---

## Outcome

Memory foundation without a 350-byte Slot or O(N) allocator plus an automated speed gate: 8-byte `Value = u64` (2-bit tag for **62-bit signed Fixnum `[-2^61, 2^61-1]`** + 6 three-bit tags), separate dense pools (`Cons = 16 B` with an intrusive O(1) freelist, `Float = 8 B`, `RawBytes`, `VecLike`, `Bignum`), exact mark-sweep/compact GC with explicit roots/weak tables/finalizers, and the `bench-gate` CLI tool (runs Blood `--opt 3 --lto thin` against `artifacts/oracle/install/bin/emacs` and exits 2 on any measurement `>= 1.0x`).

## Architecture & Budgets

- **Stage:** P0.A
- **Oracle C/Elisp sources:** `emacs/src/lisp.h; emacs/src/alloc.c; emacs/src/data.c; emacs/src/bignum.c; emacs/src/floatfns.c`
- **Reference ERT tests:** `emacs/test/src/alloc-tests.el; emacs/test/src/data-tests.el; emacs/test/src/floatfns-tests.el`
- **Architecture, data flow, and perf budget:** Bit layout `Value = u64` (`@derive(Copy)`, `@overflow(wrap)`): `v & 3 == 2` -> 62-bit signed fixnum `(v.to_i64() >> 2)` (exact `[-2^61, 2^61-1]` 1:1 with Emacs 32); `000` Imm (`Nil=0`, `T=8`, `Unbound=16`), `001` `SymId(u32)`, `011` `ConsId(u32)`, `100` `StrId(u32)`, `101` `VecLikeId(u32)`, `111` `FloatId(u32)`. `Cons { car: u64, cdr: u64 }` = 16 B (4 cons per cache line), intrusive free-chain in `cdr` (`free_head: u32`), 0 `gen` checks on hot `car`/`cdr` (external FFI handles validated separately). Budget (`bench-gate --opt 3 --lto thin`): `cons` alloc < 15 ns, `car`/`cdr` < 2 ns (`@budget(max_heap_allocs: 0)`), GC pause p99 < 1.0x C, RSS <= C.

## Subtasks

- Bad path: boundary fixnums MOST_POSITIVE_FIXNUM (2^61-1) and MOST_NEGATIVE_FIXNUM (-2^61) -> pack/unpack, addition, subtraction, multiplication, and unary negation run; then sign-bit loss, wrong range, or missing bignum promotion occurs; invariant: 62-bit fixnum range and fixnum<->bignum promotion/demotion match GNU Emacs 32.0.50 1:1.
- Bad path: large bignums, -0.0, +0.0, Inf, and distinct NaNs -> big_to_f64 and eq/eql/equal comparisons run; then ties-to-even rounding or eq/eql semantics diverge from the oracle; invariant: big_to_f64 and eq/eql/equal match GNU Emacs 32.0.50 1:1.
- Bad path: 1M alloc/gc/free cycles and a strict alloc_budget limit -> the pool reuses slots and hits OOM; then linear allocation slowdown, UAF, or panic occurs instead of memory-full; invariant: allocation is O(1), live roots remain intact, and OOM signals memory-full.
- Bad path: cyclic graph with a weak table and a resurrecting finalizer -> a full GC cycle runs; then a live object is collected, a finalizer runs twice, or a weak entry is not cleared; invariant: finalizers run exactly once before weak tables are cleared.
- Bad path: bench-gate on 1M cons alloc, car/cdr, and GC plus planted slow test -> Blood (--opt 3 --lto thin) is compared against GNU Emacs C; then bench-gate exits 0 on slowed code or a real measurement is >= 1.0x vs C; invariant: bench-gate fails with exit 2 at >= 1.0x, all real measurements are < 1.0x vs C, and car/cdr satisfy @budget(max_heap_allocs: 0).
- Happy path: 8B `Value` (62-bit Fixnum), typed pools, exact GC, and `bench-gate` pass 1:1 tests and run strictly `< 1.0x` against C.

## Exit gate

G02: `blood test`, `bench-gate` exit 0 (all measurements < 1.0x vs C + planted slow check exit 2), `@budget(max_heap_allocs: 0)` on accessors, independent review, and 2 clean passes.

## Verification evidence


- pending
- blood check && blood lint && blood test && ./artifacts/tools/bench_gate (+ --planted-slow) on main | 53/53 tests pass, 0 lint, 1M cons vs byte-compiled Emacs 32: alloc 0.6ns (8%), walk 1.3ns (20%), gc_dead 0us (0%), gc_50pct 1007us (16%), freelist_500k 0.8ns (12%), realloc 0.6ns (7%), RSS 21MiB vs 69MiB, planted-slow exit 2, independent review ACCEPT + 2 clean passes | single-host Zen 5 x86_64 Linux, batch runtime foundation only (Task 03+ pending)

---
id: "04"
title: "Zero-copy `[u8]` Reader, `Bytes` Printer, `format`, and compact Unicode"
priority: "P0"
status: done
depends_on: ["G03"]
gate_out: "G04"
tz: ["FR-01", "NFR-01", "NFR-03", "NFR-04", "NFR-05", "NFR-10"]
scenarios: ["scenarios/04-reader-printer-format.feature"]
contracts: ["docs/contracts/elisp-runtime.md", "docs/contracts/perf.md"]
files: ["core/runtime/reader.blood", "core/runtime/printer.blood", "core/runtime/format.blood", "core/runtime/unicode.blood", "tests/runtime-reader"]
---

## Outcome

Zero-copy scanner over `[u8]` (no copy to `Vec<u32>`), fully iterative reader and printer (depth 10,000+ under an 8 MiB stack), single reusable `std.bytes.Bytes` buffer, fast `format` (raw multibyte/unibyte `Vec<u8>` without replacing surrogates with U+FFFD), and a compact packed Unicode names table (~200 KiB instead of 2.25 MiB of code).

## Architecture & Budgets

- **Stage:** P0.A
- **Oracle C/Elisp sources:** `emacs/src/lread.c; emacs/src/print.c; emacs/src/editfns.c (Fformat); emacs/src/character.c`
- **Reference ERT tests:** `emacs/test/src/lread-tests.el; emacs/test/src/print-tests.el; emacs/test/src/editfns-tests.el`
- **Architecture, data flow, and perf budget:** Reader scans `b: [u8]` with an ASCII fast path and allocates `labels` lazily only on `#n=`; strings are Emacs raw `Vec<u8>` (1:1 support for raw bytes and surrogates). Printer writes slices into a single reusable `Bytes` (`push_bytes`/`push_i64`), with O(N) cycle detection via a dense stamp array (no linear `active_pos`). `bench-gate` thresholds: read `< 3475 ns`, print-20vec `< 2537 ns`, `format` `< 357 ns`, `print-circle` `< 2000 ns`, Unicode `< 8000 ns`, deep-10k `< 3.625 ms`, RSS `< 30 MiB`.

## Subtasks

- Bad path: unclosed parens/strings, malformed escapes, invalid #n#, raw bytes, and surrogates -> read-from-string, prin1-to-string, and format run; then wrong error type, UTF-8 panic, or byte substitution with U+FFFD occurs; invariant: errors and raw string bytes match GNU Emacs 32.0.50 1:1.
- Bad path: list of depth 10,000 and 100,000 under ulimit -s 8192 -> reading and printing run; then stack overflow or recursive traversal occurs; invariant: reader and printer are iterative, 10,000 reads in < 3.625 ms and prints 20,001 chars.
- Bad path: graphs with shared subtrees and cycles across cons/vector/record -> printed with print-circle=t/nil, print-level, and print-length; then infinite loop, wrong #1=/#1# numbering, or O(N^2) behavior occurs; invariant: output matches the oracle 1:1 and cycle detection is O(N).
- Bad path: complex format strings, width/precision flags, missing or wrong-type arguments -> format is called; then formatting or the error condition differs from the oracle; invariant: format output and errors match GNU Emacs 32.0.50 1:1.
- Bad path: bench-gate across all 6 read/print/format/Unicode/deep10k cases -> ns/op and RSS are compared against GNU Emacs C; then any measurement is >= 1.0x vs C or RSS >= 30 MiB; invariant: all 6 measurements are strictly < 1.0x vs C with no 2 MiB unicode_names monolith.
- Happy path: Reader, printer, format, and compact Unicode pass 1:1 tests, deep10k, and run strictly `< 1.0x` against C.

## Exit gate

G04: differential tests and deep10k under an 8 MiB stack are green, `bench-gate` exits 0 (< 1.0x across all 6 workloads), review, and 2 clean passes.

## Verification evidence


- pending
- ulimit -s 8192 && blood check && blood lint && blood test && ./artifacts/tools/bench_gate (+ --planted-slow) on main | 62/62 tests pass (incl deep 10k & 100k), 0 lint, 188 proved (100.0% loop-proved), all 16 workloads < 1.0x vs byte-compiled Emacs 32 (read+print 433ns 31%, print-20vec 576ns 33%, print-circle 144ns 13%, format 107ns 48%, unicode 25ns 13%, deep10k 42us 74%, RSS 23.2MiB < 30MiB vs 92.9MiB), independent review ACCEPT + 2 clean passes | single-host Zen 5 x86_64 Linux, Tasks 02-04 only

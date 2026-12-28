# Contract: Elisp runtime (revision 2026-12-25 v2)

- **Value representation (`Value = u64`, 8 bytes, `@derive(Copy)`, `@overflow(wrap)`):**
  - **2-bit low-tag for Fixnum (`v & 3 == 2`):** 62-bit signed integer `(v.to_i64() >> 2)`, exact range `[-2^61, 2^61 - 1]` — 1:1 with `MOST_NEGATIVE_FIXNUM..MOST_POSITIVE_FIXNUM` in GNU Emacs 32!
  - **Six 3-bit tags for remaining values:** `000` Immediate (`Nil=0`, `T=8`, `Unbound=16`, `Marker/Char`), `001` `SymId(u32)`, `011` `ConsId(u32)`, `100` `StrId(u32)`, `101` `VecLikeId(u32)` (`Vector`/`Closure`/`Record`/`HashTable`/`CharTable`/`Subr`/`Bignum`/`Buffer`/`Window`), `111` `FloatId(u32)`.
- **Typed memory pools (no universal `Slot`):**
  - `Cons { car: u64, cdr: u64 }` = **16 bytes** (4 cells per cache line), O(1) bump-pointer + 64-bit L2-resident bitmap freelist (`tzcnt`/`blsr`, 0 pointer-chasing and 0 writes to `Cons` during sweep, tail-truncation on tail collection); no `gen` checks on the `car`/`cdr` hot path (external FFI refs are validated in a separate `module_refs` table).
  - Separate pools `Vec<f64>`, `Vec<RawStr>`, `Vec<VecLike>`, `Vec<SymbolCell>`; `O(N)` linear search for free slots is **forbidden**.
- **Strings and encodings:** internal representation is Emacs raw multibyte/unibyte `Vec<u8>` (NUL, raw bytes `0x3fff80..0x3fffff`, and surrogates are preserved without U+FFFD replacement and without UTF-8 panics).
- **Symbols and special forms:** `SymbolCell` carries `flags: u32` (`SPECIAL`, `CONSTANT`, `MACRO`, `INTERNED`, `KEYWORD`, `BOUND`, `FBOUND`) and pre-assigned constant `SymId` values for special forms and error conditions. `Set<str>` and `vm.intern(str)` on the `eval`/`signal` hot path are **forbidden**.
- **Unified execution model (`eval` + `bytecode VM`):**
  - Shared `Vm`, `lex_stack`, `specpdl`, and flat `HandlerStack` (`struct Handler`, 16 B, zero-alloc push/pop); `Control` errors are `@derive(Copy)` over `SymId(u32)` + `Value(u64)`.
  - Hybrid `eval`: fast native recursion up to depth 256 (zero allocations, `< 100 ns` for `let+*`), automatic spill to a heap frame-stack at depth `> 256` (handles 100k depth with an 8 MB stack).
- **Reader / Printer:** zero-copy scanner over `[u8]` (no `Vec<u32>`), iterative parsing/printing (depth 10000+ without recursion), single output buffer `std.bytes.Bytes`, O(N) cycle detection.
- **GC roots and effects:** exact explicit roots (globals, eval/VM stack, specpdl, buffers, windows, tables, module refs); external effects strictly via `needs`/`provide`; no conservative C-GC and no UAF.

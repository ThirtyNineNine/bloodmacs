# Contract: Elisp compiler and bytecode

- The compiler accepts `.el` files with lexical-binding/dynamic-binding, special declarations, and GNU Emacs 32.0.50 macros.
- Pipeline: reader -> macroexpand -> cconv/lexical analysis -> bytecomp -> byte-opt -> `.elc`/diagnostics.
- `.elc` format, headers, opcodes, stack, constant vectors, docstrings, and interactive specs are compatible with GNU Emacs 32.0.50.
- Diagnostics (warning/error, text, and conditions) match the oracle; no partial `.elc` file is left behind.
- The compiler and VM must pass compilation and execution of their own core and third-party packages.
- Optimization is permitted only when invariance of observable behavior is proven (differential test).
- The internal VM loader decodes standard GNU Emacs 32 `.elc` files into fixed 64-bit words with quickening superinstruction fusion (proven by PoC-4: 2.0–2.4× faster than `bytecode.c` with 100% on-disk `.elc` compatibility).
- Native compilation later uses the same frontend and semantics contract.

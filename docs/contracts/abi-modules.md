# Contract: dynamic modules ABI

- Supports the GNU Emacs 32.0.50 `emacs-module.h` ABI and env tables for versions 25..32 to the extent of the oracle.
- `emacs_value`, env handles, global refs, and non-local exits are validated at the boundary; an invalid module does not crash the process.
- A module can call Lisp, signal errors, and register functions; errors propagate through the oracle's condition system.
- Module lifecycle, finalizers, global refs, and GC produce no use-after-free and no leaks.
- A C layer is allowed only as an FFI adapter for a declared service, not as the editor core.

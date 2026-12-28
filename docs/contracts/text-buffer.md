# Contract: text, buffer and file layer

- A buffer is a linear sequence of characters/bytes with an explicit gap/rope representation; positions and markers are invalidated on edits according to the oracle's rules.
- Text properties, overlays, intervals, undo-boundary, narrowing, and buffer-locals preserve GNU Emacs 32.0.50 observable behavior.
- The multibyte invariant is never violated; raw bytes pass through `coding-system` and `unibyte`.
- File writes are atomic: temporary file, fsync, rename; on ENOSPC/error, the original file, backup, and autosave are not corrupted.
- Lock/autosave/backup and symlink checks never overwrite foreign files and release locks upon exit.
- File descriptors are linear handles; FD leaks and zombie processes are forbidden.

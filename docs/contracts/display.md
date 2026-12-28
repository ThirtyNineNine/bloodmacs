# Contract: command loop, TTY and display

- Command loop: events, prefix arg, keymaps, remap, function-key-map, minibuffer, completion, and history match the oracle.
- TTY redisplay: screen grid, cursor, mode line, echo area, faces, scrolling, resize, and SIGWINCH match the oracle.
- **Ultra-long lines (O(viewport), without `so-long-mode`):** rendering and layout read strictly the visible window slice `[hscroll .. hscroll + cols]` in O(viewport), never scanning 500k-character lines in full; `bidi` is enabled lazily only when actual RTL characters (`>= 0x0590`) are present, ensuring 0 overhead on LTR code.
- Terminal exit/crash and SIGTSTP/SIGCONT leave the terminal in a valid mode.
- GUI layers X11/PGTK/macOS/Windows share a single frame/window/face/font/image contract and do not break TTY.
- All PTY/GUI checks run against real windows/emulators and snapshots, not stubs.

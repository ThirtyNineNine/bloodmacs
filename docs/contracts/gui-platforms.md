# Contract: GUI and platform backends

- Single internal frame/window/face/font/image/event contract across all platforms.
- X11/Xft, PGTK/Wayland, macOS, Windows, Haiku, Android, and MS-DOS: missing library/protocol produces a fallback or the oracle's error, never a crash.
- Resources (XID, Wayland fd, Cocoa objects, HWND, threads, fonts, images) are freed on frame deletion and GC.
- Platform differences are documented and verified by dedicated scenarios; the TTY contract must not degrade.
- Long-tail features (tree-sitter, media, D-Bus, xwidget, notifications) follow the same resource and error rules.

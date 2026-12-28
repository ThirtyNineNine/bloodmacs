Feature: UI treesit.c, --daemon / emacsclient, D-Bus & lib-src tools

@bad @P0
Scenario: Bad path 1 — Missing tree-sitter grammar `.so`, stale daemon socket, or disconnected 
  Given live ./artifacts/tools/bloodmacs with unmodified emacs/lisp and oracle
  When Missing tree-sitter grammar `.so`, stale daemon socket, or disconnected `emacsclient` peer
  Then signals exact Emacs 32 errors, cleans stale sockets safely, and keeps daemon responsive
  And invariant: tree-sitter edits stay synced with buffer edits with zero stale byte offsets

@happy @P0
Scenario: Happy path 1 — Unmodified `treesit-tests.el`, `dbus-tests.el`, and live `--daemon` + `e
  Given live ./artifacts/tools/bloodmacs with unmodified emacs/lisp and oracle
  When Unmodified `treesit-tests.el`, `dbus-tests.el`, and live `--daemon` + `emacsclient` eval/frame round-trip
  Then pass 100% matching GNU Emacs 32.0.50

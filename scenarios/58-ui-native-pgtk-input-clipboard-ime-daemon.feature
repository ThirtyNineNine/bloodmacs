Feature: UI native PGTK keyboard/mouse/scroll/clipboard/IME input & live daemon/emacsclient -c

@bad @P0
Scenario: Bad path 1 — Unknown keysym, empty clipboard, or abrupt emacsclient disconnect never hangs gui_loop
  Given a live PGTK GUI session and daemon in ./artifacts/tools/bloodmacs
  When an unmapped keysym, empty selection request, or dropped emacsclient -c connection arrives
  Then gui_loop remains responsive and C-g interrupts Lisp execution cleanly
  And invariant: daemon continues serving new frames after a client disconnects

@happy @P0
Scenario: Happy path 1 — Full keyboard, mouse, scroll, clipboard, IME, and emacsclient -c work on live PGTK
  Given a live PGTK GUI session in ./artifacts/tools/bloodmacs
  When keyboard modifiers, IME text, mouse clicks/scrolls, clipboard transfers, and emacsclient -c are exercised
  Then all events dispatch identically to GNU Emacs 32.0.50

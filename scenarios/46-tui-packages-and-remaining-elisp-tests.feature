Feature: TUI unmodified startup.el, package.el, use-package.el, straight.el & TUI emacs-lisp tests

@bad @P0
Scenario: Bad path 1 — Corrupted package archive, missing dependency, or offline network during
  Given live ./artifacts/tools/bloodmacs with unmodified emacs/lisp and oracle
  When Corrupted package archive, missing dependency, or offline network during `package-initialize` / `straight.el` bootstrap
  Then signals exact Emacs 32 errors without corrupting `elpa/` or `straight/` directories
  And invariant: unmodified `.el` package managers run with zero shims or local patches

@happy @P0
Scenario: Happy path 1 — Unmodified `startup.el`, `package.el`, `use-package.el`, `straight.el`, 
  Given live ./artifacts/tools/bloodmacs with unmodified emacs/lisp and oracle
  When Unmodified `startup.el`, `package.el`, `use-package.el`, `straight.el`, and all 68/68 `emacs/test/lisp/emacs-lisp/*-tests.el`
  Then pass 100% matching GNU Emacs 32.0.50

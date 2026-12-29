# TODO — bloodmacs (Zero-Trust Atomic Plan, 55 Tasks, 4 Waves)

> **Single Source of Truth:** deterministically verified by `todo.py validate` + `todo.py audit-links` + `scripts/judge.py verify-freeze` + `./scripts/parity_report.sh`.
> **Zero-Trust Policy:** every module is wired as live `subr` primitives in `./artifacts/tools/bloodmacs`, verified against real read-only `emacs/test/`, closed by 2 distinct clean passes and an independent 6-point Zero-Trust review. `RETRO` and `WAVE-EXIT` are mandatory blocking DAG nodes. All repository artifacts are strictly English.

---

## Foundation (Verified & Closed: `01`–`12`, VM Core + Compiler + `.elc` Gate)

- [x] 01 Oracle, TDD corpus, 1:1 testbed, and build scaffold -- `tasks/01-oracle-tdd.md` -- no deps -> G01 -- `scenarios/01-oracle-tdd.feature`
- [x] 02 8B tagged Value (62-bit Fixnum), typed pools, exact GC, and `bench-gate` -- `tasks/02-value-slabs-gc-benchgate.md` -- G01 -> G02 -- `scenarios/02-value-slabs-gc-benchgate.feature`
- [x] 03 Bit-flagged symbols, Obarray, `hash-table`, `char-table`, and `purecopy` -- `tasks/03-symbols-obarray-tables.md` -- G02 -> G03 -- `scenarios/03-symbols-obarray-tables.feature`
- [x] 04 Zero-copy `[u8]` Reader, `Bytes` Printer, `format`, and compact Unicode -- `tasks/04-reader-printer-format.md` -- G03 -> G04 -- `scenarios/04-reader-printer-format.feature`
- [x] 05 Hybrid zero-alloc evaluator, `lex_stack`/`specpdl`, and unified `HandlerStack` -- `tasks/05-evaluator-control-hybrid.md` -- G04 -> G05 -- `scenarios/05-evaluator-control-hybrid.feature`
- [x] 06 Core C built-ins (`data`, `fns`, `arith`, lists, vectors, strings) -- `tasks/06-core-subrs-builtins.md` -- G05 -> G06 -- `scenarios/06-core-subrs-builtins.feature`
- [x] 07 Macros, backquote, `macroexp`, `load`/`require`/`autoload`, and `load-history` -- `tasks/07-macros-load-env.md` -- G06 -> G07 -- `scenarios/07-macros-load-env.feature`
- [x] 08 CLI `--batch`/`--eval` and MVP-1 gate: real oracle ERT faster than C -- `tasks/08-cli-batch-mvp1-gate.md` -- G07 -> G08 -- `scenarios/08-cli-batch-mvp1-gate.feature`
- [x] 09 Bytecode VM (all Emacs 32 opcodes, shared `HandlerStack`) and `.elc` loader -- `tasks/09-bytecode-vm-elc-loader.md` -- G08 -> G09 -- `scenarios/09-bytecode-vm-elc-loader.feature`
- [x] 10 Native Blood Elisp compiler frontend: macroexp, `cconv`, and IR -- `tasks/10-compiler-frontend-cconv.md` -- G09 -> G10 -- `scenarios/10-compiler-frontend-cconv.feature`
- [x] 11 Bytecode codegen, optimizer (`byte-opt`), and atomic `.elc` emitter -- `tasks/11-compiler-codegen-opt-elc.md` -- G10 -> G11 -- `scenarios/11-compiler-codegen-opt-elc.feature`
- [x] 12 Bidirectional `.elc` Gate (`Blood <-> Emacs 32`) and MVP-2 exit -- `tasks/12-compiler-cross-elc-mvp2-gate.md` -- G11 -> G12 -- `scenarios/12-compiler-cross-elc-mvp2-gate.feature`

---

## Wave 1 — Core Checkpoint (Verified & Closed: `13`–`20`, 927 Core DEFUNs, `loadup.el` 108/108, `.bdmp`, 35/35 Core `src-tests`)

- [x] 13 Core PoC pipeline: `loadup.el` 108/108 and compact `.bdmp` (<= 20 MiB, <= 20 ms) -- `tasks/13-core-loadup-and-dump.md` -- G12 -> G13 -- `scenarios/13-core-loadup-and-dump.feature`
- [x] 14 Core Runtime & Data 100%: `eval`, `data`, `fns`, `lread`, `print`, `bignum`, `bytecode` -- `tasks/14-core-runtime-data-parity.md` -- G13 -> G14 -- `scenarios/14-core-runtime-data-parity.feature`
- [x] 15 RETRO-1 (Core Runtime): course reassessment, Zero-Trust audit, profiling, and debt -- `tasks/15-retro-core-runtime.md` -- G14 -> G15 -- `scenarios/15-retro-core-runtime.feature`
- [x] 16 Core Editor & Search 100%: `buffer`, `editfns`, `marker`, `intervals`, `undo`, `search`, `regex`, `syntax` -- `tasks/16-core-editor-search-parity.md` -- G15 -> G16 -- `scenarios/16-core-editor-search-parity.feature`
- [x] 17 Core OS, Codings & Formats 100%: `fileio`, `process`, `coding`, `charset`, `inotify`, `json`, `zlib`, `sqlite`, `emacs-module` -- `tasks/17-core-os-formats-parity.md` -- G15 -> G17 -- `scenarios/17-core-os-formats-parity.feature`
- [x] 18 RETRO-2 (Core Editor + OS): course reassessment, Zero-Trust audit, profiling, and regressions -- `tasks/18-retro-core-editor-os.md` -- G16, G17 -> G18 -- `scenarios/18-retro-core-editor-os.feature`
- [x] 19 Pure Elisp verification: `emacs/test/lisp/emacs-lisp/*-tests.el` (1,161 unmodified ERT) -- `tasks/19-core-pure-elisp-corpus.md` -- G18 -> G19 -- `scenarios/19-core-pure-elisp-corpus.feature`
- [x] 20 WAVE-EXIT Core Checkpoint: end-to-end core acceptance, honest `bench-gate`, owner report -- `tasks/20-wave-exit-core-checkpoint.md` -- G19 -> G20 -- `scenarios/20-wave-exit-core-checkpoint.feature`

---

## Wave 1.5 — Sterile Core 100% (Atomic Core Parity: `21`–`36`, `bytecomp` 111/111, `gv`, `eieio`, `cl-*`, `multisession`, `syntax`, `track-changes`)

- [x] 21 Core eval_spill & eval_builtin_inner parity (aliases, :success, SymWithPos, bt_frames) -- `tasks/21-core-eval-spill-parity.md` -- G20 -> G21 -- `scenarios/21-core-eval-spill-parity.feature`
- [x] 22 Core read-positioning-symbols uninterned (#:foo/#_foo) & char-literal reader parity -- `tasks/22-core-reader-sympos-uninterned.md` -- G20 -> G22 -- `scenarios/22-core-reader-sympos-uninterned.feature`
- [x] 23 Core SQLite UPSERT (ON CONFLICT DO UPDATE) & multisession-tests.el 5/5 parity -- `tasks/23-core-sqlite-upsert-multisession.md` -- G20 -> G23 -- `scenarios/23-core-sqlite-upsert-multisession.feature`
- [x] 24 RETRO-3 (Sterile Core Batch A): release build, bench_gate, Zero-Trust & regression audit -- `tasks/24-retro-3-sterile-core-batch-a.md` -- G21, G22, G23 -> G24 -- `scenarios/24-retro-3-sterile-core-batch-a.feature`
- [x] 25 Core bytecode stack-set & lexbind parity (bytecomp-tests-lexbind) -- `tasks/25-core-bytecomp-stack-set-lexbind.md` -- G24 -> G25 -- `scenarios/25-core-bytecomp-stack-set-lexbind.feature`
- [x] 26 Core bytecomp resolve_fun SymWithPos, byte-op-error-backtrace & fun-value-as-head -- `tasks/26-core-bytecomp-sympos-backtrace-head.md` -- G25 -> G26 -- `scenarios/26-core-bytecomp-sympos-backtrace-head.feature`
- [x] 27 Core function-put, function-attributes, mountpoint & gv-tests.el 10/10 (bytecomp 111/111) -- `tasks/27-core-bytecomp-gv-function-put-100.md` -- G26 -> G27 -- `scenarios/27-core-bytecomp-gv-function-put-100.feature`
- [x] 28 RETRO-4 (Bytecomp 100% & gv): release build, bench_gate, README 100% & Zero-Trust audit -- `tasks/28-retro-4-bytecomp-100-and-gv.md` -- G27 -> G28 -- `scenarios/28-retro-4-bytecomp-100-and-gv.feature`
- [x] 29 Core macroexp (6/6), cconv (18/18) & nadvice (13/13) closure/advice parity -- `tasks/29-core-macroexp-cconv-nadvice-100.md` -- G28 -> G29 -- `scenarios/29-core-macroexp-cconv-nadvice-100.feature`
- [x] 30 Core cl-macs (79/79), cl-seq (61/61) & cl-generic Core parity -- `tasks/30-core-cl-macs-seq-generic-100.md` -- G28 -> G30 -- `scenarios/30-core-cl-macs-seq-generic-100.feature`
- [x] 31 Core eieio-tests.el (46/46) Record type-error & cl-struct/oclosure parity -- `tasks/31-core-eieio-record-dispatch-100.md` -- G28 -> G31 -- `scenarios/31-core-eieio-record-dispatch-100.feature`
- [x] 32 RETRO-5 (Core Stdlib & EIEIO): release build, bench_gate, Zero-Trust & regression audit -- `tasks/32-retro-5-core-stdlib-eieio.md` -- G29, G30, G31 -> G32 -- `scenarios/32-retro-5-core-stdlib-eieio.feature`
- [x] 33 Core syntax (1/1), lisp (36/36) & lisp-mode (25/25) parse-partial-sexp parity -- `tasks/33-core-syntax-lisp-mode-100.md` -- G32 -> G33 -- `scenarios/33-core-syntax-lisp-mode-100.feature`
- [x] 34 Core pp (5/5), unsafep (5/5) & copyright (4/4) printer/editing parity -- `tasks/34-core-pp-unsafep-copyright-100.md` -- G32 -> G34 -- `scenarios/34-core-pp-unsafep-copyright-100.feature`
- [x] 35 Core track-changes (1/1) & before/after-change-functions hook parity -- `tasks/35-core-track-changes-hooks-100.md` -- G32 -> G35 -- `scenarios/35-core-track-changes-hooks-100.feature`
- [x] 36 WAVE-EXIT Sterile Core 100%: 100% Core src-tests & pure-Elisp corpus, honest bench_gate, owner demo -- `tasks/36-wave-exit-sterile-core-100.md` -- G33, G34, G35 -> G36 -- `scenarios/36-wave-exit-sterile-core-100.feature`

---

## Wave 2 — TUI Checkpoint (Atomic TUI Parity: `37`–`48`, +369 TUI DEFUNs = 1,296, live `-nw` over `Vm`, packages & internal Doom `-nw` gate)

- [x] 37 TUI keymap.c primitives & keymap-tests.el 100% parity -- `tasks/37-tui-keymap-primitives.md` -- G36 -> G37 -- `scenarios/37-tui-keymap-primitives.feature`
- [x] 38 TUI keyboard.c & kbd primitives (keyboard-tests.el / kbd-tests.el 100%) -- `tasks/38-tui-keyboard-input-primitives.md` -- G36 -> G38 -- `scenarios/38-tui-keyboard-input-primitives.feature`
- [x] 39 TUI minibuf.c & completion primitives (minibuf-tests.el 100%) -- `tasks/39-tui-minibuf-completion-primitives.md` -- G36 -> G39 -- `scenarios/39-tui-minibuf-completion-primitives.feature`
- [x] 40 RETRO-6 (TUI Input/Keymap/Minibuf): release build, bench_gate & Zero-Trust audit -- `tasks/40-retro-6-tui-input-keymap-minibuf.md` -- G37, G38, G39 -> G40 -- `scenarios/40-retro-6-tui-input-keymap-minibuf.feature`
- [x] 41 TUI window.c & frame.c primitives (window-tests.el / frame-tests.el 100%) -- `tasks/41-tui-window-frame-primitives.md` -- G40 -> G41 -- `scenarios/41-tui-window-frame-primitives.feature`
- [x] 42 TUI xdisp.c, dispnew.c, indent.c & bidi.c primitives (bidi-tests.el / xdisp-tests.el 100%) -- `tasks/42-tui-xdisp-indent-bidi-primitives.md` -- G40 -> G42 -- `scenarios/42-tui-xdisp-indent-bidi-primitives.feature`
- [x] 43 TUI term.c, terminal.c, cm.c & terminfo primitives (term-tests.el 100%) -- `tasks/43-tui-term-terminal-terminfo-primitives.md` -- G40 -> G43 -- `scenarios/43-tui-term-terminal-terminfo-primitives.feature`
- [x] 44 RETRO-7 (TUI Display/Window/Term): full TUI judge --strict, bench_gate & Zero-Trust audit -- `tasks/44-retro-7-tui-display-window-term.md` -- G41, G42, G43 -> G44 -- `scenarios/44-retro-7-tui-display-window-term.feature`
- [x] 45 TUI live interactive bloodmacs -nw command-loop over Vm (remove cli/tty_app.blood stub) -- `tasks/45-tui-live-nw-command-loop.md` -- G44 -> G45 -- `scenarios/45-tui-live-nw-command-loop.feature`
- [x] 46 TUI unmodified startup.el, package.el, use-package.el, straight.el & TUI emacs-lisp tests -- `tasks/46-tui-packages-and-remaining-elisp-tests.md` -- G45 -> G46 -- `scenarios/46-tui-packages-and-remaining-elisp-tests.feature`
- [x] 47 TUI internal unmodified Doom Emacs -nw gate (doom sync/doctor/-nw & subprocess bench_gate) -- `tasks/47-tui-doom-emacs-nw-internal-gate.md` -- G46 -> G47 -- `scenarios/47-tui-doom-emacs-nw-internal-gate.feature`
- [x] 48 WAVE-EXIT TUI Checkpoint: 100% TUI src-tests, live -nw, packages, Doom -nw & bench_gate, owner demo -- `tasks/48-wave-exit-tui-checkpoint.md` -- G47 -> G48 -- `scenarios/48-wave-exit-tui-checkpoint.feature`

---

## Wave 3 — UI Checkpoint & Final Cutover (Atomic UI: `49`–`55`, +220 UI DEFUNs = 1,516, Linux `pgtk`, `comp.c`, `treesit.c`, `--daemon`, 6,914 ERT, PGO, macOS/Windows)

- [x] 49 UI Linux pgtk GUI (Wayland/X11) + xfaces + font + image primitives -- `tasks/49-ui-linux-pgtk-faces-fonts-images.md` -- G48 -> G49 -- `scenarios/49-ui-linux-pgtk-faces-fonts-images.feature`
- [x] 56 UI native Linux PGTK C-bridge (GTK3/Cairo/Pango/HarfBuzz) & live Wayland/X11 window lifecycle -- `tasks/56-ui-native-pgtk-gtk3-window-lifecycle.md` -- G49 -> G56 -- `scenarios/56-ui-native-pgtk-gtk3-window-lifecycle.feature`
- [x] 57 UI native PGTK glyph/face/font/ligature/image/fringe & childframe renderer -- `tasks/57-ui-native-pgtk-cairo-pango-renderer-childframe.md` -- G56 -> G57 -- `scenarios/57-ui-native-pgtk-cairo-pango-renderer-childframe.feature`
- [x] 58 UI native PGTK keyboard/mouse/scroll/clipboard/IME input & live daemon/emacsclient -c -- `tasks/58-ui-native-pgtk-input-clipboard-ime-daemon.md` -- G57 -> G58 -- `scenarios/58-ui-native-pgtk-input-clipboard-ime-daemon.feature`
- [-] 50 UI native Elisp compilation (comp.c) & bench_gate --strict-all 66/66 < 1.0x -- `tasks/50-ui-native-comp-strict-bench.md` -- G48 -> G50 -- `scenarios/50-ui-native-comp-strict-bench.feature`
- [x] 51 UI treesit.c, --daemon / emacsclient, D-Bus & lib-src tools -- `tasks/51-ui-treesit-daemon-dbus-libsrc.md` -- G48 -> G51 -- `scenarios/51-ui-treesit-daemon-dbus-libsrc.feature`
- [ ] 52 RETRO-8 (UI, Native Comp & Daemon): full 1,516 DEFUN judge --all --strict & Zero-Trust audit -- `tasks/52-retro-8-ui-gui-comp-daemon.md` -- G49, G50, G51 -> G52 -- `scenarios/52-retro-8-ui-gui-comp-daemon.feature`
- [ ] 53 UI full emacs/test/ corpus (6,914 ERT unmodified) & PGO/LTO release optimization -- `tasks/53-ui-full-emacs-test-corpus-pgo.md` -- G52 -> G53 -- `scenarios/53-ui-full-emacs-test-corpus-pgo.feature`
- [ ] 54 UI cross-OS adapters (macOS Cocoa/NS & Windows W32) & rollback verification -- `tasks/54-ui-cross-os-macos-windows-adapters.md` -- G52 -> G54 -- `scenarios/54-ui-cross-os-macos-windows-adapters.feature`
- [ ] 59 RETRO-9 (Live PGTK GUI & Full GNU Emacs 32.0.50 Readiness Audit) -- `tasks/59-retro-9-live-pgtk-gui-full-readiness-audit.md` -- G53, G54, G58 -> G59 -- `scenarios/59-retro-9-live-pgtk-gui-full-readiness-audit.feature`
- [ ] 55 WAVE-EXIT UI Checkpoint & Final Cutover: 6,914 ERT, live PGTK GUI, --strict-all < 1.0x, rollback & release -- `tasks/55-wave-exit-ui-final-cutover.md` -- G53, G54, G59 -> G55 -- `scenarios/55-wave-exit-ui-final-cutover.feature`

---

## M1 Recovery — Wave 0 Detailed (`60`–`65`, Rolling Detail per RDD BP-02)

> **Rolling Wave Rule (`BP-02`):** only Wave 0 (`60`–`65`) is detailed into leaf `tasks/*.toml` files right now. Future waves (Performance & CLI, Unified Display & `-nw`, Daily Modes & Wayland GUI, Birth Defects) will be sliced strictly from real measured judge & probe output at each `WAVE-EXIT` gate — zero speculative future tasks.
> **Audited Debt Cross-Reference (`BP-03`):** historical `[x]` marks on `45`, `47`, `48`, `56`, `57`, `58` are preserved to keep the closed Wave 2–3 DAG acyclic under `todo.py validate`; their interactive/parity gaps (`48` `reopen`, `45`/`47`/`57`/`58` `wire`, `56` `keep`) are tracked explicitly in `docs/audits/2026-12-29-perf-and-tui-audit.md` (§6.1 and §9.3) and governed by the M1 Recovery Waves below.

### Wave 0 — Anti-Theater Audit, Calibrated Real User Judge & Helium PoC #1 (`60`–`65`)

- [x] 60 Anti-theater audit of closed TUI/GUI gates (45,47,48,56-58) and README birth defects -- `tasks/60-probe-anti-theater-audit.toml` -- G48 -> G60 -- inline fail_cases
- [x] 61 Design 3-layer Real User Judge (GUARD + TARGET + BENCH) and planted-bad calibration -- `tasks/61-probe-real-user-judge-design.toml` -- G60 -> G61 -- inline fail_cases
- [x] 62 Extend tui-smoke-suite.py to 15+ scenarios with system Emacs Doom oracle and --planted-bad calibration -- `tasks/62-impl-calibrate-tui-smoke-judge.toml` -- G61 -> G62 -- inline fail_cases
- [x] 63 Root-cause probe of bdoom doctor (:all) crash and straight 9-package startup rebuilds -- `tasks/63-probe-doctor-and-straight-root-cause.toml` -- G60 -> G63 -- inline fail_cases
- [x] 64 RETRO-W0: audit reopened debt, calibrated Real User Judge, and Helium PoC #1 3-axis score -- `tasks/64-gate-retro-w0-judge-and-helium-poc.toml` -- G62, G63 -> G64 -- inline fail_cases
- [x] 65 WAVE-EXIT 0: freeze Real User Judge contract and unlock Wave 1 performance execution -- `tasks/65-gate-wave-exit-0.toml` -- G64 -> G65 -- inline fail_cases

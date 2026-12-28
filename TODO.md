# TODO — bloodmacs (Zero-Trust план, 30 задач, 3 волны)

> **Единственный источник правды:** проверяется детерминированно `todo.py validate` + `todo.py audit-links` + `./scripts/parity_report.sh`.
> **Политика Zero Trust:** каждый модуль подключён как живой `subr` в `./artifacts/tools/bloodmacs`, проверен реальным оракулом `emacs/test/`, закрыт 2 различными чистыми проходами и независимым 6-пунктовым ревью. `RETRO` и `WAVE-EXIT` — обязательные блокирующие узлы графа.

---

## Фундамент (подтверждён и закрыт: `01`–`12`, база VM + компилятор + `.elc` Gate)

- [x] 01 Оракул, TDD-корпус, стенд 1:1 и каркас сборки -- `tasks/01-oracle-tdd.md` -- no deps -> G01 -- `scenarios/01-oracle-tdd.feature`
- [x] 02 8Б tagged Value (62-bit Fixnum), типизированные пулы, точный GC и `bench-gate` -- `tasks/02-value-slabs-gc-benchgate.md` -- G01 -> G02 -- `scenarios/02-value-slabs-gc-benchgate.feature`
- [x] 03 Символы с битовыми флагами, Obarray, `hash-table`, `char-table` и `purecopy` -- `tasks/03-symbols-obarray-tables.md` -- G02 -> G03 -- `scenarios/03-symbols-obarray-tables.feature`
- [x] 04 Zero-copy `[u8]` Reader, `Bytes` Printer, `format` и компактный Unicode -- `tasks/04-reader-printer-format.md` -- G03 -> G04 -- `scenarios/04-reader-printer-format.feature`
- [x] 05 Гибридный zero-alloc вычислитель, `lex_stack`/`specpdl` и единый `HandlerStack` -- `tasks/05-evaluator-control-hybrid.md` -- G04 -> G05 -- `scenarios/05-evaluator-control-hybrid.feature`
- [x] 06 Базовые встроенные функции C-ядра (`data`, `fns`, `arith`, списки, векторы, строки) -- `tasks/06-core-subrs-builtins.md` -- G05 -> G06 -- `scenarios/06-core-subrs-builtins.feature`
- [x] 07 Макросы, backquote, `macroexp`, `load`/`require`/`autoload` и `load-history` -- `tasks/07-macros-load-env.md` -- G06 -> G07 -- `scenarios/07-macros-load-env.feature`
- [x] 08 CLI `--batch`/`--eval` и выход MVP-1: реальные ERT оракула быстрее C -- `tasks/08-cli-batch-mvp1-gate.md` -- G07 -> G08 -- `scenarios/08-cli-batch-mvp1-gate.feature`
- [x] 09 Байткод-VM (все опкоды Emacs 32, общий `HandlerStack`) и `.elc` loader -- `tasks/09-bytecode-vm-elc-loader.md` -- G08 -> G09 -- `scenarios/09-bytecode-vm-elc-loader.feature`
- [x] 10 Нативный Blood-фронтенд компилятора Elisp: macroexp, `cconv` и IR -- `tasks/10-compiler-frontend-cconv.md` -- G09 -> G10 -- `scenarios/10-compiler-frontend-cconv.feature`
- [x] 11 Кодогенерация байткода, оптимизатор (`byte-opt`) и атомарный `.elc` эмиттер -- `tasks/11-compiler-codegen-opt-elc.md` -- G10 -> G11 -- `scenarios/11-compiler-codegen-opt-elc.feature`
- [x] 12 Двусторонний `.elc` Gate (`Blood <-> Emacs 32`) и выход MVP-2 -- `tasks/12-compiler-cross-elc-mvp2-gate.md` -- G11 -> G12 -- `scenarios/12-compiler-cross-elc-mvp2-gate.feature`

---

## Волна 1 — Core Checkpoint (`937 DEFUN`, `loadup.el` 108/108, `.bdmp`, Core `src-tests` + `lisp/emacs-lisp`)

- [x] 13 PoC-конвейер Core: `loadup.el` 108/108 и компактный `.bdmp` (<= 20 МБ, <= 20 мс) -- `tasks/13-core-loadup-and-dump.md` -- G12 -> G13 -- `scenarios/13-core-loadup-and-dump.feature`
- [x] 14 Core Runtime & Data 100%: `eval`, `data`, `fns`, `lread`, `print`, `bignum`, `bytecode` -- `tasks/14-core-runtime-data-parity.md` -- G13 -> G14 -- `scenarios/14-core-runtime-data-parity.feature`
- [x] 15 RETRO-1 (Core Runtime): переоценка курса, Zero-Trust аудит, профиль и долг -- `tasks/15-retro-core-runtime.md` -- G14 -> G15 -- `scenarios/15-retro-core-runtime.feature`
- [x] 16 Core Editor & Search 100%: `buffer`, `editfns`, `marker`, `intervals`, `undo`, `search`, `regex`, `syntax` -- `tasks/16-core-editor-search-parity.md` -- G15 -> G16 -- `scenarios/16-core-editor-search-parity.feature`
- [x] 17 Core OS, Codings & Formats 100%: `fileio`, `process`, `coding`, `charset`, `inotify`, `json`, `zlib`, `sqlite`, `emacs-module` -- `tasks/17-core-os-formats-parity.md` -- G15 -> G17 -- `scenarios/17-core-os-formats-parity.feature`
- [x] 18 RETRO-2 (Core Editor + OS): переоценка курса, Zero-Trust аудит, профиль и регрессии -- `tasks/18-retro-core-editor-os.md` -- G16, G17 -> G18 -- `scenarios/18-retro-core-editor-os.feature`
- [ ] 19 Верификация чистого Elisp: `emacs/test/lisp/emacs-lisp/*-tests.el` (1 161 ERT без правок) -- `tasks/19-core-pure-elisp-corpus.md` -- G18 -> G19 -- `scenarios/19-core-pure-elisp-corpus.feature`
- [ ] 20 WAVE-EXIT Core Checkpoint: сквозная приёмка ядра, честный `bench-gate`, отчёт владельцу -- `tasks/20-wave-exit-core-checkpoint.md` -- G19 -> G20 -- `scenarios/20-wave-exit-core-checkpoint.feature`

---

## Волна 2 — TUI Checkpoint (`+372 DEFUN = 1 309`, живой `-nw`, пакеты и внутренний гейт Doom)

- [ ] 21 TUI C-примитивы 100%: `keymap`, `keyboard`, `minibuf`, `window`, `frame`, `xdisp`, `term`, `bidi` -- `tasks/21-tui-primitives-parity.md` -- G20 -> G21 -- `scenarios/21-tui-primitives-parity.feature`
- [ ] 22 Живой интерактивный `bloodmacs -nw` поверх `Vm` (удаление автономной заглушки `cli/tty_app.blood`) -- `tasks/22-tui-live-nw-command-loop.md` -- G21 -> G22 -- `scenarios/22-tui-live-nw-command-loop.feature`
- [ ] 23 RETRO-3 (TUI): живая проверка терминала, профиль редисплея, Zero-Trust аудит и переоценка -- `tasks/23-retro-tui.md` -- G22 -> G23 -- `scenarios/23-retro-tui.feature`
- [ ] 24 Экосистема пакетов и внутренний гейт Doom `-nw`: `startup`, `package`, `use-package`, `straight`, `doom` -- `tasks/24-tui-packages-and-doom-gate.md` -- G23 -> G24 -- `scenarios/24-tui-packages-and-doom-gate.feature`
- [ ] 25 WAVE-EXIT TUI Checkpoint: сквозная приёмка терминального Emacs и `bench-gate < 1,0x`, показ владельцу -- `tasks/25-wave-exit-tui-checkpoint.md` -- G24 -> G25 -- `scenarios/25-wave-exit-tui-checkpoint.feature`

---

## Волна 3 — UI Checkpoint (`+326 DEFUN = 1 635`, Linux GUI, расширения, полный паритет и выпуск)

- [ ] 26 Linux GUI: реальный `pgtk` (Wayland/X11) + `xfaces` + `font` + `image` -- `tasks/26-ui-linux-pgtk-fonts-images.md` -- G25 -> G26 -- `scenarios/26-ui-linux-pgtk-fonts-images.feature`
- [ ] 27 Расширения ядра: `comp.c` (нативная компиляция) + `treesit.c` + `--daemon`/`emacsclient`/`lib-src` -- `tasks/27-ui-native-comp-treesit-daemon.md` -- G25 -> G27 -- `scenarios/27-ui-native-comp-treesit-daemon.feature`
- [ ] 28 RETRO-4 (UI + Extensions): переоценка курса, проверка графики/компиляции, профиль и долг -- `tasks/28-retro-ui-extensions.md` -- G26, G27 -> G28 -- `scenarios/28-retro-ui-extensions.feature`
- [ ] 29 Полный паритет `emacs/test/` (6 914 ERT), PGO/LTO и адаптеры macOS/Windows -- `tasks/29-ui-full-parity-pgo-cross-os.md` -- G28 -> G29 -- `scenarios/29-ui-full-parity-pgo-cross-os.feature`
- [ ] 30 WAVE-EXIT UI Checkpoint & Final Cutover: итоговая приёмка карточки, откат, выпуск -- `tasks/30-wave-exit-ui-final-cutover.md` -- G29 -> G30 -- `scenarios/30-wave-exit-ui-final-cutover.feature`

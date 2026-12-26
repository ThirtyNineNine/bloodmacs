---
id: "17"
title: "Core OS, Codings & Formats 100%: `fileio`, `process`, `coding`, `charset`, `inotify`, `json`, `zlib`, `sqlite`, `emacs-module`"
priority: P0
status: pending
depends_on: ["G15"]
gate_out: G17
tz: ["FR-03", "FR-05", "FR-10", "NFR-01", "NFR-03", "NFR-04", "NFR-06", "NFR-10"]
scenarios: ["scenarios/17-core-os-formats-parity.feature"]
contracts: ["docs/contracts/text-buffer.md", "docs/contracts/abi-modules.md", "docs/contracts/perf.md"]
files: ["core/host_os.blood", "core/host_libs.blood", "core/os/fileio.blood", "core/os/process.blood", "core/os/file_handlers.blood", "core/os/notify.blood", "core/text/coding_full.blood", "core/libs/json_bridge.blood", "core/libs/xml_bridge.blood", "core/libs/zlib_bridge.blood", "core/libs/sqlite_bridge.blood", "core/abi/module.blood"]
verify: ["python3 scripts/judge.py verify-freeze", "python3 scripts/judge.py run --task 17 --strict"]
---

# 17 -- Core OS, Codings & Formats 100%: `fileio`, `process`, `coding`, `charset`, `inotify`, `json`, `zlib`, `sqlite`, `emacs-module`

## Outcome

Довести до 100% прохождения все эталонные тесты ОС, кодировок, нативных форматов и C ABI в `emacs/test/src/`: `callproc`, `coding`, `decompress`, `emacs-module`, `fileio`, `filelock`, `inotify`, `json`, `process`, `sqlite`, `timefns`, `xml` (`0 unexpected`, реальные ОС-вызовы и FFI).

## Subtasks

### 17.1 Файлы, процессы, время, уведомления и кодировки

- **Bad path -- missing files, symlink loops, ENOSPC/permission errors, broken coding sequences, non-zero subprocess exit.** Given negative cases in `fileio-tests.el`, `filelock-tests.el`, `process-tests.el`, `coding-tests.el`, `timefns-tests.el`, when executed on `bloodmacs`, then exact POSIX/Emacs signals fire with atomic writes intact and zero leaked FDs or temp files; invariant: data durability and POSIX symlink semantics hold. `[FR-03, FR-05, NFR-04]`
- **Happy path -- 100% ERT pass on OS/coding suites.** Given unmodified `callproc`, `coding`, `fileio`, `filelock`, `inotify`, `process`, `timefns` tests, when executed on `bloodmacs`, then all pass with `0 unexpected`; invariant: real OS process/fs calls with zero mocks. `[FR-05, NFR-01, NFR-06]`

### 17.2 Нативные форматы (`json`, `xml`, `decompress`, `sqlite`) и динамические модули (`emacs-module`)

- **Bad path -- malformed JSON/XML/gzip/SQL, invalid dynamic module ABI version or non-local exit across FFI.** Given negative tests in `json-tests.el`, `xml-tests.el`, `decompress-tests.el`, `sqlite-tests.el`, `emacs-module-tests.el`, when executed on `bloodmacs`, then exact error symbols are signaled with zero crashes or leaks; invariant: FFI boundary preserves GC and unwind safety. `[FR-10, NFR-04, NFR-05]`
- **Happy path -- 100% ERT pass on format & module suites under perf budget.** Given unmodified oracle suites and `bench_gate`, when run sequentially, then all pass with `0 unexpected` and `bench_gate <= 0,80x`; invariant: `decompress-tests.el` resolves real test resources via `load-file-name`. `[FR-10, NFR-03, NFR-10]`

## Exit gate G17

Все 12 файлов `emacs/test/src/{callproc,coding,decompress,emacs-module,fileio,filelock,inotify,json,process,sqlite,timefns,xml}-tests.el` проходят `0 unexpected`; `bench_gate <= 0,80x`; `todo.py validate` = 0.


**Машинный манифест задачи (`scripts/defun_diff.py --task 17 --strict`):**
- C-файлы (19): `atimer.c, callproc.c, ccl.c, charset.c, coding.c, decompress.c, dired.c, emacs-module.c, fileio.c, filelock.c, gnutls.c, inotify.c, json.c, process.c, sqlite.c, sysdep.c, thread.c, timefns.c, xml.c`
- Тесты `emacs/test/src/` (14): `callproc-tests.el, charset-tests.el, coding-tests.el, decompress-tests.el, emacs-module-tests.el, fileio-tests.el, filelock-tests.el, inotify-tests.el, json-tests.el, process-tests.el, sqlite-tests.el, thread-tests.el, timefns-tests.el, xml-tests.el`

## Verification evidence

pending

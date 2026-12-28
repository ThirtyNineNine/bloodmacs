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
files: ["bootstrap/dump.blood", "core/host_os.blood", "core/host_os_ext.blood", "core/host_os_fileio_ext.blood", "core/host_os_proc_ext.blood", "core/host_os_coding_ext.blood", "core/host_libs.blood", "core/host_libs_ext.blood", "core/host_ui.blood", "core/os/fileio.blood", "core/os/process.blood", "core/os/file_handlers.blood", "core/os/notify.blood", "core/text/coding_full.blood", "core/text/unicode_props.blood", "core/libs/json_bridge.blood", "core/libs/xml_bridge.blood", "core/libs/zlib_bridge.blood", "core/libs/sqlite_bridge.blood", "core/abi/bridge.blood", "core/abi/c_bridge/abi_trampoline.c", "core/abi/env.blood", "core/abi/module.blood", "core/runtime/load.blood", "tests/abi-modules/abi_modules_tests.blood", "tests/libs-formats/libs_formats_tests.blood", "tests/os-files/os_files_tests.blood", "tests/os-full-files/os_full_files_tests.blood", "tests/text-coding/text_coding_tests.blood"]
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

- python3 scripts/judge.py verify-freeze && python3 scripts/judge.py run --task 17 --strict | PASS: Frozen judge verified; DEFUNs 285/285 live (missing=0); DEFVARs 85/85 bound (missing=0); Tests 10 PASS + 4 SKIP_ONLY / 14 total (FAIL=0, expected=114, unexpected=0; full Wave 1 core: 927/927 DEFUNs, 26 PASS + 9 SKIP_ONLY / 35 total, FAIL=0, expected=543, unexpected=0) | upstream platform/feature conditional skips only
- blood test tests/os-files tests/os-full-files tests/text-coding tests/libs-formats tests/abi-modules | PASS (failed=0, refused=0; 83/83 across Task 16+17 packages) | none
- ./artifacts/tools/bench_gate && ./artifacts/tools/bench_gate --planted-slow | HONEST SUBPROCESS REWRITE (GATE: FAIL exit 2, --planted-slow exit 2): 51/66 subprocess Elisp workloads < 1.0x (dir_files_10k=36%, expand_fname_100k=78%, xml_parse_10mb=56%, sqlite_select_100k=54%, proc_pipe_100mb=11%, proc_call_500=89%, proc_timers_1k=82%, coding_50mb_utf8=11%, coding_bidi_pass=44%, jka_compr_4mb=75%, file_notify_200d=91%, post_gc_rss_kib=107940 KiB vs 126876 KiB PASS); 15/66 still > 1.0x (file_io_50mb=110%, handler_miss_100k=111%, abi_ffi_100k=115%, json_parse_10mb=120%, zlib_decomp_10mb=122%, plus 5 compiler/stdlib workloads 137%–231% & 5 core-subr workloads 103%–128%) | BLOCKED on NFR-03 Gate decision
- blood lint core bootstrap compiler vm cli scripts/bench_gate | exit 0 (0 errors, 0 warnings) | advice only

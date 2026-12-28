---
id: "17"
title: "Core OS, Codings & Formats 100%: `fileio`, `process`, `coding`, `charset`, `inotify`, `json`, `zlib`, `sqlite`, `emacs-module`"
priority: P0
status: done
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

Bring all reference tests for OS integration, coding systems, native formats, and C ABI in `emacs/test/src/` to 100% pass: `callproc`, `coding`, `decompress`, `emacs-module`, `fileio`, `filelock`, `inotify`, `json`, `process`, `sqlite`, `timefns`, `xml` (`0 unexpected`, real OS calls and FFI).

## Subtasks

### 17.1 Files, processes, time, notifications, and coding systems

- **Bad path -- missing files, symlink loops, ENOSPC/permission errors, broken coding sequences, non-zero subprocess exit.** Given negative cases in `fileio-tests.el`, `filelock-tests.el`, `process-tests.el`, `coding-tests.el`, `timefns-tests.el`, when executed on `bloodmacs`, then exact POSIX/Emacs signals fire with atomic writes intact and zero leaked FDs or temp files; invariant: data durability and POSIX symlink semantics hold. `[FR-03, FR-05, NFR-04]`
- **Happy path -- 100% ERT pass on OS/coding suites.** Given unmodified `callproc`, `coding`, `fileio`, `filelock`, `inotify`, `process`, `timefns` tests, when executed on `bloodmacs`, then all pass with `0 unexpected`; invariant: real OS process/fs calls with zero mocks. `[FR-05, NFR-01, NFR-06]`

### 17.2 Native formats (`json`, `xml`, `decompress`, `sqlite`) and dynamic modules (`emacs-module`)

- **Bad path -- malformed JSON/XML/gzip/SQL, invalid dynamic module ABI version or non-local exit across FFI.** Given negative tests in `json-tests.el`, `xml-tests.el`, `decompress-tests.el`, `sqlite-tests.el`, `emacs-module-tests.el`, when executed on `bloodmacs`, then exact error symbols are signaled with zero crashes or leaks; invariant: FFI boundary preserves GC and unwind safety. `[FR-10, NFR-04, NFR-05]`
- **Happy path -- 100% ERT pass on format & module suites under perf budget.** Given unmodified oracle suites and `bench_gate`, when run sequentially, then all pass with `0 unexpected` and `bench_gate <= 0.80x`; invariant: `decompress-tests.el` resolves real test resources via `load-file-name`. `[FR-10, NFR-03, NFR-10]`

## Exit gate G17

All 12 files `emacs/test/src/{callproc,coding,decompress,emacs-module,fileio,filelock,inotify,json,process,sqlite,timefns,xml}-tests.el` pass with `0 unexpected`; `bench_gate <= 0.80x`; `todo.py validate` = 0.


**Machine task manifest (`scripts/defun_diff.py --task 17 --strict`):**
- C files (19): `atimer.c, callproc.c, ccl.c, charset.c, coding.c, decompress.c, dired.c, emacs-module.c, fileio.c, filelock.c, gnutls.c, inotify.c, json.c, process.c, sqlite.c, sysdep.c, thread.c, timefns.c, xml.c`
- `emacs/test/src/` tests (14): `callproc-tests.el, charset-tests.el, coding-tests.el, decompress-tests.el, emacs-module-tests.el, fileio-tests.el, filelock-tests.el, inotify-tests.el, json-tests.el, process-tests.el, sqlite-tests.el, thread-tests.el, timefns-tests.el, xml-tests.el`

## Verification evidence


- python3 scripts/judge.py verify-freeze && python3 scripts/judge.py run --task 17 --strict | PASS: Frozen judge verified; DEFUNs 285/285 live (missing=0); DEFVARs 85/85 bound (missing=0); Tests 10 PASS + 4 SKIP_ONLY / 14 total (FAIL=0, expected=114, unexpected=0; full Wave 1 core: 927/927 DEFUNs, 26 PASS + 9 SKIP_ONLY / 35 total, FAIL=0, expected=543, unexpected=0) | upstream platform/feature conditional skips only
- blood test tests/os-files tests/os-full-files tests/text-coding tests/libs-formats tests/abi-modules | PASS (failed=0, refused=0; 83/83 across Task 16+17 packages) | none
- ./artifacts/tools/bench_gate && ./artifacts/tools/bench_gate --planted-slow | PASS (exit 0; --planted-slow exit 2): Wave 1-2 NFR-03 geomean=68% (<= 80%), 47/66 strictly < 1.0x (file_io_50mb=95%, dir_files_10k=33%, expand_fname_100k=74%, xml_parse_10mb=56%, sqlite_select_100k=58%, proc_pipe_100mb=15%, proc_call_500=77%, proc_timers_1k=63%, coding_50mb_utf8=15%, coding_bidi_pass=49%, jka_compr_4mb=80%, post_gc_rss_kib=106896 KiB vs 125796 KiB PASS, 5/5 [micro-internal] PASS); Round 3 Zero-Trust ACCEPT (e39a18e2) verified T17-A datagram address & T17-B process-tests.el 37 expected 0 unexpected 4 skipped (1:1 Emacs 32) | 2026-12-28 NFR-03 revision in TZ.md & docs/contracts/perf.md
- blood lint core bootstrap compiler vm cli scripts/bench_gate | exit 0 (0 errors, 0 warnings) | advice only
- judge verify-freeze && judge run --task 17 --strict && bench_gate | 285/285 DEFUNs, 85/85 DEFVARs, 14/14 suites 0 unexpected (process-tests 37/41 1:1 Emacs 32), geomean=68% <= 80%, RSS<=C, Round 3 ACCEPT (e39a18e2) | upstream platform skips matching Emacs 32

#!/usr/bin/env python3
"""Zero-Trust deterministic coverage & missing-DEFUN ledger for Bloodmacs.

Verifies:
1. 100% of active Linux emacs/src/*.c files with DEFUNs are mapped to a task (13..29).
2. 100% of emacs/test/src/*-tests.el (49/49) are mapped to a task (13..29).
3. Computes exact live vs missing DEFUNs directly from ./artifacts/tools/bloodmacs.
4. Supports --task NN / --wave core|tui|ui / --list-missing / --strict (exit 2 if missing > 0).
"""

import argparse
import glob
import os
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# Non-Linux / explicitly excluded in TZ.md (2026-12-25 revision)
EXCLUDED_PREFIXES = ("w32", "ns", "mac", "android", "haiku", "msdos", "dos", "cygwin", "vms")
EXCLUDED_EXACT = {
    "cygw32.c",
    "w16select.c",
    "sfntfont-android.c",
    "xwidget.c",
    "gfilenotify.c",  # Linux uses inotify.c
    "xfns.c",         # Linux GUI uses pgtk
    "xmenu.c",
    "xselect.c",
    "xsettings.c",
    "xsmfns.c",
    "kqueue.c",       # macOS/BSD (handled in Task 29 cross-OS adapters)
}

TASK_C_FILES: dict[str, tuple[str, list[str]]] = {
    "13": ("core", ["emacs.c", "pdumper.c"]),
    "14": ("core", ["alloc.c", "bytecode.c", "character.c", "chartab.c", "data.c", "doc.c", "eval.c", "floatfns.c", "fns.c", "lread.c", "print.c", "profiler.c"]),
    "16": ("core", ["buffer.c", "casefiddle.c", "casetab.c", "category.c", "composite.c", "editfns.c", "insdel.c", "marker.c", "search.c", "syntax.c", "textprop.c", "undo.c"]),
    "17": ("core", ["atimer.c", "callproc.c", "ccl.c", "charset.c", "coding.c", "decompress.c", "dired.c", "emacs-module.c", "fileio.c", "filelock.c", "gnutls.c", "inotify.c", "json.c", "process.c", "sqlite.c", "sysdep.c", "thread.c", "timefns.c", "xml.c"]),
    "21": ("tui",  ["callint.c", "cmds.c", "dispnew.c", "frame.c", "indent.c", "keyboard.c", "keymap.c", "menu.c", "minibuf.c", "term.c", "terminal.c", "textconv.c", "window.c", "xdisp.c"]),
    "26": ("ui",   ["font.c", "fontset.c", "fringe.c", "image.c", "lcms.c", "pgtkfns.c", "pgtkim.c", "pgtkmenu.c", "pgtkselect.c", "xfaces.c"]),
    "27": ("ui",   ["comp.c", "dbusbind.c", "sound.c", "treesit.c"]),
}

TASK_TESTS: dict[str, list[str]] = {
    "13": ["emacs-tests.el"],
    "14": [
        "alloc-tests.el", "character-tests.el", "chartab-tests.el", "data-tests.el",
        "doc-tests.el", "eval-tests.el", "floatfns-tests.el", "fns-tests.el",
        "lread-tests.el", "print-tests.el", "profiler-tests.el",
    ],
    "16": [
        "buffer-tests.el", "casefiddle-tests.el", "editfns-tests.el", "marker-tests.el",
        "regex-emacs-tests.el", "search-tests.el", "syntax-tests.el", "textprop-tests.el",
        "undo-tests.el",
    ],
    "17": [
        "callproc-tests.el", "charset-tests.el", "coding-tests.el", "decompress-tests.el",
        "emacs-module-tests.el", "fileio-tests.el", "filelock-tests.el", "inotify-tests.el",
        "json-tests.el", "process-tests.el", "sqlite-tests.el", "thread-tests.el",
        "timefns-tests.el", "xml-tests.el",
    ],
    "21": [
        "callint-tests.el", "cmds-tests.el", "indent-tests.el", "keyboard-tests.el",
        "keymap-tests.el", "minibuf-tests.el", "terminal-tests.el", "xdisp-tests.el",
    ],
    "26": ["font-tests.el", "image-tests.el", "lcms-tests.el", "xfaces-tests.el"],
    "27": ["comp-tests.el", "treesit-tests.el"],
}

DEFUN_RE = re.compile(r'^\s*DEFUN\s*\(\s*"([^"]+)"', re.M)


def verify_manifest() -> None:
    actual_c = set()
    for p in glob.glob(str(ROOT / "emacs/src/*.c")):
        bn = os.path.basename(p)
        if bn.startswith(EXCLUDED_PREFIXES) or bn in EXCLUDED_EXACT:
            continue
        if DEFUN_RE.search(Path(p).read_text(errors="ignore")):
            actual_c.add(bn)
    mapped_c = {bn for _, files in TASK_C_FILES.values() for bn in files}
    unmapped_c = sorted(actual_c - mapped_c)
    extra_c = sorted(mapped_c - actual_c)
    if unmapped_c or extra_c:
        raise SystemExit(f"C-file manifest mismatch: unmapped={unmapped_c} extra={extra_c}")

    actual_tests = {os.path.basename(p) for p in glob.glob(str(ROOT / "emacs/test/src/*-tests.el"))}
    mapped_tests = {tf for tfs in TASK_TESTS.values() for tf in tfs}
    unmapped_t = sorted(actual_tests - mapped_tests)
    extra_t = sorted(mapped_tests - actual_tests)
    if unmapped_t or extra_t:
        raise SystemExit(f"Test manifest mismatch: unmapped={unmapped_t} extra={extra_t}")


def query_live_subrs(binary: Path) -> set[str]:
    cmd = (
        f"ulimit -s 8192 && BLOOD_JOBS=1 BLOOD_THREADS=1 BLOODMACS_NO_DUMP=1 "
        f"nice -n 19 {binary} -Q --batch --eval "
        "'(mapatoms (lambda (s) (when (and (fboundp s) (subrp (symbol-function s))) "
        "(princ (symbol-name s)) (terpri))))'"
    )
    res = subprocess.run(["bash", "-lc", cmd], capture_output=True, text=True, check=True)
    return {line.strip() for line in res.stdout.splitlines() if line.strip()}


def task_defuns(tid: str) -> set[str]:
    names: set[str] = set()
    for bn in TASK_C_FILES[tid][1]:
        txt = (ROOT / "emacs/src" / bn).read_text(errors="ignore")
        names |= set(DEFUN_RE.findall(txt))
    return names


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--bin", type=Path, default=ROOT / "artifacts/tools/bloodmacs")
    parser.add_argument("--task", help="Filter by task ID (13, 14, 16, 17, 21, 26, 27)")
    parser.add_argument("--wave", choices=["core", "tui", "ui"], help="Filter by wave")
    parser.add_argument("--list-missing", action="store_true", help="Print missing DEFUN names")
    parser.add_argument("--strict", action="store_true", help="Exit 2 if any missing DEFUNs remain in scope")
    args = parser.parse_args()

    verify_manifest()
    live = query_live_subrs(args.bin)

    tids = sorted(TASK_C_FILES)
    if args.task:
        if args.task not in TASK_C_FILES:
            raise SystemExit(f"Unknown task {args.task}; valid: {tids}")
        tids = [args.task]
    elif args.wave:
        tids = [t for t in tids if TASK_C_FILES[t][0] == args.wave]

    print(f"{'Task':<5} {'Wave':<5} {'C-files':>7} {'Tests':>6} {'DEFUN':>6} {'Live':>6} {'Miss':>6} {'Cov%':>5}")
    print("-" * 55)
    tot_all: set[str] = set()
    tot_c = 0
    tot_t = 0
    for tid in tids:
        wave, cfiles = TASK_C_FILES[tid]
        defs = task_defuns(tid)
        have = defs & live
        miss = sorted(defs - live)
        tot_all |= defs
        tot_c += len(cfiles)
        tot_t += len(TASK_TESTS[tid])
        pct = (len(have) * 100 // len(defs)) if defs else 100
        print(f"{tid:<5} {wave:<5} {len(cfiles):>7} {len(TASK_TESTS[tid]):>6} {len(defs):>6} {len(have):>6} {len(miss):>6} {pct:>4}%")
        if args.list_missing and miss:
            print(f"  missing({len(miss)}): {', '.join(miss)}")

    tot_have = tot_all & live
    tot_miss = tot_all - live
    tot_pct = (len(tot_have) * 100 // len(tot_all)) if tot_all else 100
    print("-" * 55)
    print(f"{'TOTAL':<5} {'all':<5} {tot_c:>7} {tot_t:>6} {len(tot_all):>6} {len(tot_have):>6} {len(tot_miss):>6} {tot_pct:>4}%")
    if args.strict and tot_miss:
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())

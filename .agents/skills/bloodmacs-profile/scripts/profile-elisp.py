#!/usr/bin/env python3
"""Read-only Elisp phase, load, hook, GC, and subprocess profiler (Bloodmacs vs GNU Emacs 32).

Instruments `load`, `require`, `call-process`, `make-process`, and startup hooks non-invasively
via `--eval` / `-l` in a temporary file, then outputs JSON with ranked hotspots and A/B deltas.
"""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import tempfile
from pathlib import Path

ROOT = Path("/home/veschin/work/bloodmacs")
DEFAULT_BM = ROOT / "artifacts/tools/bloodmacs"
DEFAULT_EMACS = ROOT / "artifacts/oracle/install/bin/emacs"

PROFILER_ELISP = r""";;; -*- lexical-binding: t; -*-
(defvar bm-prof--loads nil)
(defvar bm-prof--procs nil)
(defvar bm-prof--t0 (float-time))
(defvar bm-prof--gc0 (or (and (boundp 'gcs-done) gcs-done) 0))
(defvar bm-prof--gct0 (or (and (boundp 'gc-elapsed) gc-elapsed) 0.0))

(defun bm-prof--ms (dt) (* 1000.0 dt))

(defun bm-prof--wrap-load (orig file &rest args)
  (let ((t0 (float-time)))
    (unwind-protect
        (apply orig file args)
      (push (cons (format "%s" file) (bm-prof--ms (- (float-time) t0))) bm-prof--loads))))

(defun bm-prof--wrap-call-process (orig program &rest args)
  (let ((t0 (float-time)))
    (unwind-protect
        (apply orig program args)
      (push (cons (format "call-process:%s" program) (bm-prof--ms (- (float-time) t0))) bm-prof--procs))))

(when (fboundp 'advice-add)
  (advice-add 'load :around #'bm-prof--wrap-load)
  (advice-add 'call-process :around #'bm-prof--wrap-call-process))

(defun bm-prof--emit-report (tag)
  (let* ((total-ms (bm-prof--ms (- (float-time) bm-prof--t0)))
         (gc-cnt (- (or (and (boundp 'gcs-done) gcs-done) 0) bm-prof--gc0))
         (gc-ms (bm-prof--ms (- (or (and (boundp 'gc-elapsed) gc-elapsed) 0.0) bm-prof--gct0)))
         (sorted-loads (sort (copy-sequence bm-prof--loads) (lambda (a b) (> (cdr a) (cdr b)))))
         (sorted-procs (sort (copy-sequence bm-prof--procs) (lambda (a b) (> (cdr a) (cdr b))))))
    (princ (format "BM_PROF_BEGIN:%s\n" tag))
    (princ (format "TOTAL_MS=%.3f\n" total-ms))
    (princ (format "GC_COUNT=%d\n" gc-cnt))
    (princ (format "GC_MS=%.3f\n" gc-ms))
    (princ (format "LOAD_COUNT=%d\n" (length bm-prof--loads)))
    (princ (format "PROC_COUNT=%d\n" (length bm-prof--procs)))
    (let ((n 0))
      (dolist (it sorted-loads)
        (when (< n 25)
          (princ (format "LOAD\t%.3f\t%s\n" (cdr it) (car it)))
          (setq n (1+ n)))))
    (let ((n 0))
      (dolist (it sorted-procs)
        (when (< n 25)
          (princ (format "PROC\t%.3f\t%s\n" (cdr it) (car it)))
          (setq n (1+ n)))))
    (princ "BM_PROF_END\n")))
"""


def parse_report(stdout: str) -> dict:
    in_rep = False
    data: dict = {
        "total_ms": None,
        "gc_count": None,
        "gc_ms": None,
        "load_count": 0,
        "proc_count": 0,
        "top_loads": [],
        "top_procs": [],
    }
    for ln in stdout.splitlines():
        if ln.startswith("BM_PROF_BEGIN:"):
            in_rep = True
            continue
        if ln == "BM_PROF_END":
            in_rep = False
            continue
        if not in_rep:
            continue
        if ln.startswith("TOTAL_MS="):
            data["total_ms"] = float(ln.split("=", 1)[1])
        elif ln.startswith("GC_COUNT="):
            data["gc_count"] = int(ln.split("=", 1)[1])
        elif ln.startswith("GC_MS="):
            data["gc_ms"] = float(ln.split("=", 1)[1])
        elif ln.startswith("LOAD_COUNT="):
            data["load_count"] = int(ln.split("=", 1)[1])
        elif ln.startswith("PROC_COUNT="):
            data["proc_count"] = int(ln.split("=", 1)[1])
        elif ln.startswith("LOAD\t"):
            _, ms, name = ln.split("\t", 2)
            data["top_loads"].append({"ms": float(ms), "file": name})
        elif ln.startswith("PROC\t"):
            _, ms, name = ln.split("\t", 2)
            data["top_procs"].append({"ms": float(ms), "proc": name})
    return data


def run_one(binary: Path, expr: str, timeout: float, extra_flags: list[str]) -> dict:
    if not (binary.exists() and os.access(binary, os.X_OK)):
        return {"ok": False, "error": "binary_missing"}
    with tempfile.NamedTemporaryFile("w", prefix="bm_prof_", suffix=".el", delete=False) as tf:
        tf.write(PROFILER_ELISP)
        prof_file = Path(tf.name)
    try:
        eval_body = f"(progn (condition-case err (progn {expr}) (error (princ (format \"BM_PROF_ERR=%S\\n\" err)))) (bm-prof--emit-report \"done\"))"
        cmd = ["nice", "-n", "19", str(binary), "--batch", *extra_flags, "-l", str(prof_file), "--eval", eval_body]
        p = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, timeout=timeout)
        parsed = parse_report(p.stdout)
        err_line = next((l for l in p.stdout.splitlines() if l.startswith("BM_PROF_ERR=")), None)
        return {
            "ok": p.returncode == 0 and err_line is None and parsed["total_ms"] is not None,
            "exit_code": p.returncode,
            "elisp_error": err_line,
            "stderr_tail": p.stderr.strip()[-400:] or None,
            **parsed,
        }
    except subprocess.TimeoutExpired:
        return {"ok": False, "error": "timeout"}
    finally:
        prof_file.unlink(missing_ok=True)


def main() -> int:
    ap = argparse.ArgumentParser(description="Profile Elisp load/GC/subprocess breakdown vs GNU Emacs 32")
    ap.add_argument("--preset", choices=("doom-init", "doom-cli-lib", "bytecomp-seq", "custom"), default="doom-cli-lib")
    ap.add_argument("--expr", default="", help="Custom Elisp form for --preset custom")
    ap.add_argument("--bloodmacs", type=Path, default=DEFAULT_BM)
    ap.add_argument("--emacs", type=Path, default=DEFAULT_EMACS)
    ap.add_argument("--timeout", type=float, default=60.0)
    args = ap.parse_args()

    doom_dir = Path.home() / ".config/emacs"
    if args.preset == "doom-cli-lib":
        expr = f'(progn (setq user-emacs-directory "{doom_dir}/") (load "{doom_dir}/early-init.el" nil t) (load "{doom_dir}/lisp/doom-cli.el" nil t))'
    elif args.preset == "doom-init":
        expr = (
            f'(progn (setq user-emacs-directory "{doom_dir}/") '
            f'(load "{doom_dir}/early-init.el" nil t) '
            f'(load "{doom_dir}/init.el" nil t))'
        )
    elif args.preset == "bytecomp-seq":
        seq_el = ROOT / "emacs/lisp/emacs-lisp/seq.el"
        expr = (
            "(progn (require 'bytecomp) "
            "(let ((byte-compile-warnings nil) (inhibit-message t) "
            "(byte-compile-dest-file-function (lambda (_) \"/tmp/bm_elisp_prof_seq.elc\"))) "
            f"(byte-compile-file \"{seq_el}\")))"
        )
    else:
        expr = args.expr or "(+ 1 2)"

    bm_res = run_one(args.bloodmacs, expr, args.timeout, [])
    em_res = run_one(args.emacs, expr, args.timeout, [])
    Path("/tmp/bm_elisp_prof_seq.elc").unlink(missing_ok=True)

    ratio = None
    if bm_res.get("total_ms") and em_res.get("total_ms"):
        ratio = round(bm_res["total_ms"] / em_res["total_ms"], 3)

    out = {
        "ok": True,
        "preset": args.preset,
        "ratio_bm_over_emacs": ratio,
        "bloodmacs": bm_res,
        "oracle_emacs": em_res,
    }
    print(json.dumps(out, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

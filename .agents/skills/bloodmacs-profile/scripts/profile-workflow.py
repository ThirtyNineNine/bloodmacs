#!/usr/bin/env python3
"""Reproducible A/B workflow profiler: Bloodmacs vs GNU Emacs 32.0.50.

Combines:
1. Paired ABBA PMU hardware counters via `blood profile --bin ... --against ... --json`
2. Exact Blood runtime allocation sites via `blood profile --bin ... --alloc`
3. Subprocess `execve` waterfall & child counts via `strace -f -tt -e trace=execve`
4. Interactive `-nw` time-to-first-PTY-frame via real 120x35 PTY

Read-only by default. Mutating Doom workflows (`doom-sync`, `doom-sync-u`) require
`--allow-mutate` or `--isolated-copy` (which copies DOOM/local state to /tmp).
"""

from __future__ import annotations

import argparse
import fcntl
import json
import os
import pty
import re
import select
import shlex
import shutil
import signal
import statistics
import struct
import subprocess
import sys
import tempfile
import termios
import time
from pathlib import Path

ROOT = Path("/home/veschin/work/bloodmacs")
DEFAULT_BM = ROOT / "artifacts/tools/bloodmacs"
DEFAULT_EMACS = ROOT / "artifacts/oracle/install/bin/emacs"
DEFAULT_DOOM = Path.home() / ".config/emacs/bin/doom"

PRESETS = (
    "cold-eval",
    "cold-dump-load",
    "doom-version",
    "doom-doctor",
    "doom-boot-nw",
    "doom-sync",
    "doom-sync-u",
    "el-macroexpand",
    "el-bytecomp",
    "custom",
)


def parse_alloc_output(text: str) -> dict:
    summary = None
    sites = []
    in_sites = False
    for line in text.splitlines():
        s = line.strip()
        if s.startswith("ALLOC:"):
            summary = s
        elif s.startswith("RUNTIME ALLOC SITES"):
            in_sites = True
            continue
        elif in_sites:
            if not s or s.startswith("FINDINGS:") or s.startswith("profile "):
                in_sites = False
                continue
            m = re.match(r"^(\S+)\s+(\d+)x\s+elem=(\S+)\s+(.*)$", s)
            if m:
                sites.append(
                    {
                        "bytes_human": m.group(1),
                        "count": int(m.group(2)),
                        "elem": m.group(3),
                        "site": m.group(4),
                    }
                )
    return {"summary": summary, "top_sites": sites[:20]}


def run_blood_profile_abba(
    bm: Path,
    bm_args: list[str],
    rival_cmd: str,
    runs: int,
    warmup: int,
    timeout: float,
) -> dict:
    blood = shutil.which("blood")
    if not blood:
        return {"ok": False, "error": "blood_not_found"}
    if not (bm.exists() and os.access(bm, os.X_OK)):
        return {"ok": False, "error": "bloodmacs_not_found"}
    even_runs = max(6, runs if runs % 2 == 0 else runs + 1)
    cmd = [
        "nice",
        "-n",
        "19",
        blood,
        "profile",
        "--bin",
        str(bm),
        "--against",
        rival_cmd,
        "--runs",
        str(even_runs),
        "--warmup",
        str(warmup),
        "--no-checksum",
        "--json",
        "--",
        *bm_args,
    ]
    try:
        p = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, timeout=timeout)
    except subprocess.TimeoutExpired:
        return {"ok": False, "error": "timeout"}
    if p.returncode != 0:
        return {"ok": False, "error": f"exit_{p.returncode}", "stderr": p.stderr.strip()[:500]}
    try:
        j = json.loads(p.stdout)
    except Exception as exc:
        return {"ok": False, "error": f"json_parse_error: {exc}", "raw": p.stdout[:400]}
    s = j.get("summary") or {}
    d = j.get("duel") or {}
    bm_d = d.get("blood") or {}
    rv_d = d.get("rival") or {}
    bm_wall = bm_d.get("wall_ms") or s.get("wall_ms")
    rv_wall = rv_d.get("wall_ms")
    ratio = (bm_wall / rv_wall) if (bm_wall and rv_wall) else None
    return {
        "ok": True,
        "runs": even_runs,
        "verdict": d.get("verdict"),
        "ratio_bm_over_emacs": round(ratio, 3) if ratio is not None else None,
        "bloodmacs": {
            "wall_ms": round(bm_wall, 3) if bm_wall is not None else None,
            "rss_mib": round((bm_d.get("rss_bytes") or s.get("rss_bytes") or 0) / (1024 * 1024), 2),
            "insns": bm_d.get("insns") or s.get("insns"),
            "cycles": bm_d.get("cycles") or s.get("cycles"),
            "ipc": round(bm_d.get("ipc") or s.get("ipc") or 0.0, 2),
            "branch_misses": bm_d.get("branch_misses") or s.get("branch_misses"),
            "l1d_misses": bm_d.get("l1d_misses") or s.get("l1d_misses"),
            "heap_allocs": s.get("heap_allocs"),
            "heap_mib": round((s.get("heap_bytes") or 0) / (1024 * 1024), 2),
            "buffer_copies": s.get("buffer_copies"),
            "regime": s.get("regime"),
        },
        "oracle_emacs": {
            "wall_ms": round(rv_wall, 3) if rv_wall is not None else None,
            "rss_mib": round((rv_d.get("rss_bytes") or 0) / (1024 * 1024), 2),
            "insns": rv_d.get("insns"),
            "cycles": rv_d.get("cycles"),
            "ipc": round(rv_d.get("ipc") or 0.0, 2),
            "branch_misses": rv_d.get("branch_misses"),
            "l1d_misses": rv_d.get("l1d_misses"),
        },
    }


def run_blood_profile_alloc(bm: Path, bm_args: list[str], timeout: float) -> dict:
    blood = shutil.which("blood")
    if not blood:
        return {"ok": False, "error": "blood_not_found"}
    cmd = [
        "nice",
        "-n",
        "19",
        blood,
        "profile",
        "--bin",
        str(bm),
        "--alloc",
        "--runs",
        "1",
        "--warmup",
        "0",
        "--no-checksum",
        "--",
        *bm_args,
    ]
    try:
        p = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, timeout=timeout)
    except subprocess.TimeoutExpired:
        return {"ok": False, "error": "timeout"}
    parsed = parse_alloc_output(p.stdout + "\n" + p.stderr)
    return {"ok": p.returncode == 0, "exit_code": p.returncode, **parsed}


def run_timed_cmd(
    cmd: list[str],
    env: dict[str, str],
    runs: int,
    warmup: int,
    timeout: float,
    trace_execve: bool = False,
) -> dict:
    walls_ms: list[float] = []
    max_rss_kb: list[int] = []
    exit_codes: list[int] = []
    last_stderr = ""
    last_stdout = ""
    execve_summary = None

    for idx in range(warmup + runs):
        t0 = time.monotonic()
        try:
            p = subprocess.run(
                ["nice", "-n", "19", "/usr/bin/time", "-f", "MAXRSS=%M", *cmd]
                if Path("/usr/bin/time").exists()
                else ["nice", "-n", "19", *cmd],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                env=env,
                timeout=timeout,
            )
            dt = (time.monotonic() - t0) * 1000.0
            rss = 0
            err_lines = []
            for ln in p.stderr.splitlines():
                if ln.startswith("MAXRSS="):
                    try:
                        rss = int(ln.split("=", 1)[1])
                    except ValueError:
                        pass
                else:
                    err_lines.append(ln)
            if idx >= warmup:
                walls_ms.append(round(dt, 2))
                max_rss_kb.append(rss)
                exit_codes.append(p.returncode)
                last_stderr = "\n".join(err_lines)[-600:]
                last_stdout = p.stdout[-600:]
        except subprocess.TimeoutExpired:
            return {
                "ok": False,
                "error": "timeout",
                "timeout_sec": timeout,
                "walls_ms": walls_ms,
            }

    if trace_execve and shutil.which("strace"):
        execve_summary = trace_execve_cmd(cmd, env, timeout=timeout)

    med = round(statistics.median(walls_ms), 2) if walls_ms else None
    med_rss = round(statistics.median(max_rss_kb) / 1024.0, 2) if max_rss_kb and any(max_rss_kb) else None
    return {
        "ok": all(c == 0 for c in exit_codes) if exit_codes else False,
        "exit_codes": exit_codes,
        "median_wall_ms": med,
        "walls_ms": walls_ms,
        "median_rss_mib": med_rss,
        "stdout_tail": last_stdout,
        "stderr_tail": last_stderr,
        "execve": execve_summary,
    }


def trace_execve_cmd(cmd: list[str], env: dict[str, str], timeout: float) -> dict:
    strace = shutil.which("strace")
    if not strace:
        return {"ok": False, "error": "strace_not_found"}
    with tempfile.NamedTemporaryFile(prefix="bm_strace_", suffix=".log", delete=False) as tf:
        log_path = Path(tf.name)
    try:
        t0 = time.monotonic()
        p = subprocess.run(
            [strace, "-f", "-tt", "-e", "trace=execve", "-s", "200", "-o", str(log_path), *cmd],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            env=env,
            timeout=timeout,
        )
        elapsed_ms = round((time.monotonic() - t0) * 1000.0, 2)
        timed_out = False
        rc = p.returncode
    except subprocess.TimeoutExpired:
        elapsed_ms = round(timeout * 1000.0, 2)
        timed_out = True
        rc = None
    try:
        raw = log_path.read_text("utf-8", errors="replace")
    finally:
        log_path.unlink(missing_ok=True)
    return summarize_execve_log(raw, elapsed_ms, rc, timed_out)


def summarize_execve_log(raw: str, elapsed_ms: float, rc: int | None, timed_out: bool) -> dict:
    counts: dict[str, int] = {}
    samples: list[dict] = []
    total = 0
    for ln in raw.splitlines():
        if "execve(" not in ln or "= 0" not in ln:
            continue
        m = re.search(r"(\d\d:\d\d:\d\d\.\d+)\s+execve\(\"([^\"]+)\",\s*\[(.*?)\]", ln)
        if not m:
            continue
        ts, exe, argv_s = m.group(1), m.group(2), m.group(3)
        name = Path(exe).name
        counts[name] = counts.get(name, 0) + 1
        total += 1
        if len(samples) < 40:
            samples.append({"ts": ts, "exe": exe, "argv": argv_s[:180]})
    top = sorted(counts.items(), key=lambda kv: -kv[1])
    return {
        "ok": not timed_out and (rc == 0),
        "exit_code": rc,
        "timed_out": timed_out,
        "wall_ms": elapsed_ms,
        "total_execve": total,
        "by_program": [{"program": k, "count": v} for k, v in top[:15]],
        "first_spawns": samples[:25],
    }


def profile_pty_boot(binary: Path, extra_args: list[str], timeout: float, trace_execve: bool) -> dict:
    if not (binary.exists() and os.access(binary, os.X_OK)):
        return {"ok": False, "error": "binary_missing"}
    if not shutil.which("tmux"):
        return {"ok": False, "error": "tmux_not_found"}

    session = f"bm_prof_boot_{os.getpid()}_{int(time.time()*1000) % 100000}"
    subprocess.run(["tmux", "kill-session", "-t", session], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    strace_log: Path | None = None
    cmd = [str(binary), "-nw", *extra_args]
    if trace_execve and shutil.which("strace"):
        tf = tempfile.NamedTemporaryFile(prefix="bm_pty_strace_", suffix=".log", delete=False)
        strace_log = Path(tf.name)
        tf.close()
        cmd = [shutil.which("strace"), "-f", "-tt", "-e", "trace=execve", "-s", "200", "-o", str(strace_log), *cmd]

    shell_cmd = "TERM=xterm-256color " + " ".join(shlex.quote(a) for a in cmd)
    t0 = time.monotonic()
    r = subprocess.run(
        ["tmux", "new-session", "-d", "-s", session, "-x", "120", "-y", "35", shell_cmd],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
    )
    if r.returncode != 0:
        if strace_log:
            strace_log.unlink(missing_ok=True)
        return {"ok": False, "error": f"tmux_failed: {r.stderr.strip()}"}

    first_render_ms = None
    non_empty = 0
    exited_early = False
    try:
        while time.monotonic() - t0 < timeout:
            cap = subprocess.run(
                ["tmux", "capture-pane", "-t", session, "-p"],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
            )
            lines = [ln for ln in cap.stdout.splitlines() if ln.strip()]
            if lines:
                first_render_ms = round((time.monotonic() - t0) * 1000.0, 2)
                non_empty = len(lines)
                break
            dead = subprocess.run(
                ["tmux", "display-message", "-t", session, "-p", "#{pane_dead}"],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
            ).stdout.strip()
            if dead == "1":
                exited_early = True
                break
            time.sleep(0.05)
    finally:
        subprocess.run(["tmux", "kill-session", "-t", session], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    execve_info = None
    if strace_log is not None:
        try:
            raw = strace_log.read_text("utf-8", errors="replace")
            execve_info = summarize_execve_log(
                raw,
                round((time.monotonic() - t0) * 1000.0, 2),
                0 if first_render_ms is not None else None,
                first_render_ms is None,
            )
        finally:
            strace_log.unlink(missing_ok=True)

    return {
        "ok": first_render_ms is not None and not exited_early,
        "exited_early": exited_early,
        "first_render_ms": first_render_ms,
        "non_empty_lines": non_empty,
        "timed_out_sec": timeout if first_render_ms is None else None,
        "execve": execve_info,
    }


def main() -> int:
    ap = argparse.ArgumentParser(description="Profile Bloodmacs user workflows vs GNU Emacs 32.0.50")
    ap.add_argument("--workflow", choices=PRESETS, required=True)
    ap.add_argument("--bloodmacs", type=Path, default=DEFAULT_BM)
    ap.add_argument("--emacs", type=Path, default=DEFAULT_EMACS)
    ap.add_argument("--doom", type=Path, default=DEFAULT_DOOM)
    ap.add_argument("--runs", type=int, default=6)
    ap.add_argument("--warmup", type=int, default=1)
    ap.add_argument("--timeout", type=float, default=60.0)
    ap.add_argument("--with-alloc", action="store_true", help="Include blood profile --alloc site breakdown")
    ap.add_argument("--with-execve", action="store_true", help="Include strace execve subprocess waterfall")
    ap.add_argument("--allow-mutate", action="store_true", help="Required for live doom-sync / doom-sync-u")
    ap.add_argument("--bm-args", default="", help="Custom args for --workflow custom (Bloodmacs)")
    ap.add_argument("--emacs-args", default="", help="Custom args for --workflow custom (Oracle Emacs)")
    args = ap.parse_args()

    result: dict = {
        "ok": True,
        "workflow": args.workflow,
        "bloodmacs_bin": str(args.bloodmacs),
        "oracle_bin": str(args.emacs),
    }

    if args.workflow == "cold-eval":
        bm_a = ["--batch", "--eval", "(+ 1 2)"]
        rival = f"{shlex.quote(str(args.emacs))} --batch --eval '(+ 1 2)'"
        result["abba"] = run_blood_profile_abba(args.bloodmacs, bm_a, rival, args.runs, args.warmup, args.timeout)
        if args.with_alloc:
            result["alloc"] = run_blood_profile_alloc(args.bloodmacs, bm_a, args.timeout)

    elif args.workflow == "cold-dump-load":
        bm_a = ["--batch", "--eval", "(princ emacs-version)"]
        rival = f"{shlex.quote(str(args.emacs))} --batch --eval '(princ emacs-version)'"
        result["abba"] = run_blood_profile_abba(args.bloodmacs, bm_a, rival, args.runs, args.warmup, args.timeout)
        if args.with_alloc:
            result["alloc"] = run_blood_profile_alloc(args.bloodmacs, bm_a, args.timeout)

    elif args.workflow == "el-macroexpand":
        expr = (
            "(progn (require 'cl-lib) "
            "(dotimes (_ 300) "
            "(macroexpand-all '(cl-loop for i from 1 to 20 when (cl-oddp i) collect (cons i (* i i))))))"
        )
        bm_a = ["--batch", "--eval", expr]
        rival = f"{shlex.quote(str(args.emacs))} --batch --eval {shlex.quote(expr)}"
        result["abba"] = run_blood_profile_abba(args.bloodmacs, bm_a, rival, args.runs, args.warmup, args.timeout)
        if args.with_alloc:
            result["alloc"] = run_blood_profile_alloc(args.bloodmacs, bm_a, args.timeout)

    elif args.workflow == "el-bytecomp":
        target = ROOT / "emacs/lisp/emacs-lisp/seq.el"
        if not target.exists():
            result["ok"] = False
            result["error"] = f"missing_{target}"
        else:
            expr = (
                "(progn (require 'bytecomp) "
                f"(let ((byte-compile-warnings nil) (inhibit-message t)) "
                f"(with-temp-buffer (insert-file-contents \"{target}\") "
                "(let ((byte-compile-dest-file-function (lambda (_) \"/tmp/bm_prof_seq.elc\"))) "
                f"(byte-compile-file \"{target}\")))))"
            )
            bm_a = ["--batch", "--eval", expr]
            rival = f"{shlex.quote(str(args.emacs))} --batch --eval {shlex.quote(expr)}"
            result["abba"] = run_blood_profile_abba(args.bloodmacs, bm_a, rival, args.runs, args.warmup, args.timeout)
            if args.with_alloc:
                result["alloc"] = run_blood_profile_alloc(args.bloodmacs, bm_a, args.timeout)
            Path("/tmp/bm_prof_seq.elc").unlink(missing_ok=True)

    elif args.workflow in ("doom-version", "doom-doctor", "doom-sync", "doom-sync-u"):
        if not args.doom.exists():
            result["ok"] = False
            result["error"] = "doom_cli_not_found"
        elif args.workflow in ("doom-sync", "doom-sync-u") and not args.allow_mutate:
            result["ok"] = False
            result["error"] = "mutating_workflow_requires_--allow-mutate"
            result["hint"] = "Pass --allow-mutate explicitly to run live doom sync / doom sync -u."
        else:
            sub = {
                "doom-version": ["version"],
                "doom-doctor": ["doctor"],
                "doom-sync": ["sync"],
                "doom-sync-u": ["sync", "-u"],
            }[args.workflow]
            env_bm = os.environ.copy()
            env_bm["EMACS"] = str(args.bloodmacs)
            env_em = os.environ.copy()
            env_em["EMACS"] = str(args.emacs)
            r_count = 1 if args.workflow in ("doom-sync", "doom-sync-u", "doom-doctor") else min(args.runs, 3)
            w_count = 0 if args.workflow in ("doom-sync", "doom-sync-u", "doom-doctor") else min(args.warmup, 1)
            result["bloodmacs"] = run_timed_cmd(
                [str(args.doom), *sub], env_bm, runs=r_count, warmup=w_count, timeout=args.timeout, trace_execve=args.with_execve
            )
            result["oracle_emacs"] = run_timed_cmd(
                [str(args.doom), *sub], env_em, runs=r_count, warmup=w_count, timeout=args.timeout, trace_execve=args.with_execve
            )
            bm_m = result["bloodmacs"].get("median_wall_ms")
            em_m = result["oracle_emacs"].get("median_wall_ms")
            if bm_m and em_m:
                result["ratio_bm_over_emacs"] = round(bm_m / em_m, 3)

    elif args.workflow == "doom-boot-nw":
        result["bloodmacs"] = profile_pty_boot(args.bloodmacs, [], timeout=args.timeout, trace_execve=args.with_execve)
        result["oracle_emacs"] = profile_pty_boot(args.emacs, [], timeout=args.timeout, trace_execve=args.with_execve)
        bm_r = result["bloodmacs"].get("first_render_ms")
        em_r = result["oracle_emacs"].get("first_render_ms")
        if bm_r and em_r:
            result["ratio_bm_over_emacs"] = round(bm_r / em_r, 3)

    elif args.workflow == "custom":
        bm_a = shlex.split(args.bm_args)
        em_a = shlex.split(args.emacs_args) if args.emacs_args else bm_a
        rival = f"{shlex.quote(str(args.emacs))} " + " ".join(shlex.quote(x) for x in em_a)
        result["abba"] = run_blood_profile_abba(args.bloodmacs, bm_a, rival, args.runs, args.warmup, args.timeout)
        if args.with_alloc:
            result["alloc"] = run_blood_profile_alloc(args.bloodmacs, bm_a, args.timeout)

    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

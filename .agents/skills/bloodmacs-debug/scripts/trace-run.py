#!/usr/bin/env python3
"""Read-only deep debugger for a failing or hanging Bloodmacs command.

Runs Bloodmacs (and optionally Oracle GNU Emacs 32) capturing:
- exit code, wall time, stdout/stderr tails
- strace execve subprocess waterfall
- hang diagnostics (/proc/PID/wchan, child process cmdlines, optional gdb backtrace)
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shlex
import shutil
import signal
import subprocess
import tempfile
import time
from pathlib import Path

ROOT = Path("/home/veschin/work/bloodmacs")
DEFAULT_BM = ROOT / "artifacts/tools/bloodmacs"
DEFAULT_EMACS = ROOT / "artifacts/oracle/install/bin/emacs"


def proc_diag(pid: int, use_gdb: bool) -> dict:
    wchan = None
    wp = Path(f"/proc/{pid}/wchan")
    if wp.exists():
        try:
            wchan = wp.read_text().strip()
        except Exception:
            pass
    children = subprocess.run(
        ["ps", "--ppid", str(pid), "-o", "pid=,stat=,pcpu=,cmd="],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
    ).stdout.splitlines()
    bt = None
    if use_gdb and shutil.which("gdb"):
        r = subprocess.run(
            ["gdb", "-batch", "-p", str(pid), "-ex", "thread apply all bt 20"],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            timeout=10.0,
        )
        bt = (r.stdout or r.stderr).strip()[:3000]
    return {"pid": pid, "wchan": wchan, "children": [c.strip() for c in children if c.strip()], "gdb_bt": bt}


def run_traced(binary: Path, args_list: list[str], timeout: float, trace_execve: bool, use_gdb: bool) -> dict:
    if not (binary.exists() and os.access(binary, os.X_OK)):
        return {"ok": False, "error": "binary_missing"}
    strace = shutil.which("strace") if trace_execve else None
    slog: Path | None = None
    cmd = [str(binary), *args_list]
    if strace:
        tf = tempfile.NamedTemporaryFile(prefix="bm_dbg_strace_", suffix=".log", delete=False)
        slog = Path(tf.name)
        tf.close()
        cmd = [strace, "-f", "-tt", "-e", "trace=execve", "-s", "220", "-o", str(slog), *cmd]

    t0 = time.monotonic()
    p = subprocess.Popen(
        cmd,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        start_new_session=True,
    )
    hung = False
    hang_info = None
    try:
        out, err = p.communicate(timeout=timeout)
    except subprocess.TimeoutExpired:
        hung = True
        hang_info = proc_diag(p.pid, use_gdb=use_gdb)
        try:
            os.killpg(p.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
        out, err = p.communicate(timeout=3)
    wall_ms = round((time.monotonic() - t0) * 1000.0, 2)

    execs = []
    if slog is not None:
        try:
            for ln in slog.read_text("utf-8", errors="replace").splitlines():
                if "execve(" in ln and "= 0" in ln:
                    m = re.search(r"(\d\d:\d\d:\d\d\.\d+)\s+execve\(\"([^\"]+)\",\s*\[(.*?)\]", ln)
                    if m:
                        execs.append({"ts": m.group(1), "exe": m.group(2), "argv": m.group(3)[:180]})
        finally:
            slog.unlink(missing_ok=True)

    return {
        "ok": (not hung) and p.returncode == 0,
        "exit_code": p.returncode,
        "hung": hung,
        "wall_ms": wall_ms,
        "stdout_tail": out[-1500:],
        "stderr_tail": err[-1500:],
        "execve_count": len(execs),
        "execve_sample": execs[:30],
        "hang_diag": hang_info,
    }


def main() -> int:
    ap = argparse.ArgumentParser(description="Trace failing or hanging Bloodmacs invocation")
    ap.add_argument("--args", default="", help="CLI arguments string (use --args=\"--batch ...\" or pass after --)")
    ap.add_argument("--bloodmacs", type=Path, default=DEFAULT_BM)
    ap.add_argument("--emacs", type=Path, default=DEFAULT_EMACS)
    ap.add_argument("--compare-oracle", action="store_true")
    ap.add_argument("--timeout", type=float, default=15.0)
    ap.add_argument("--with-execve", action="store_true")
    ap.add_argument("--gdb-on-hang", action="store_true")
    ap.add_argument("cmd_args", nargs=argparse.REMAINDER, help="Alternative to --args: pass after --")
    args = ap.parse_args()

    if args.cmd_args:
        alist = args.cmd_args[1:] if args.cmd_args[0] == "--" else args.cmd_args
    elif args.args:
        alist = shlex.split(args.args)
    else:
        ap.error("provide either --args=... or -- <command args>")
        return 2
    res: dict = {"ok": True, "args": alist}
    res["bloodmacs"] = run_traced(args.bloodmacs, alist, args.timeout, args.with_execve, args.gdb_on_hang)
    if args.compare_oracle:
        res["oracle_emacs"] = run_traced(args.emacs, alist, args.timeout, args.with_execve, False)
    print(json.dumps(res, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

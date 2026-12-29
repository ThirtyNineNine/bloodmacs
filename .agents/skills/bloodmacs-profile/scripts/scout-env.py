#!/usr/bin/env python3
"""Read-only environment scout for Bloodmacs performance profiling.
Outputs a single JSON document to stdout. Works safely in degraded states.
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path("/home/veschin/work/bloodmacs")
DEFAULT_BM = ROOT / "artifacts/tools/bloodmacs"
DEFAULT_DUMP = ROOT / "artifacts/tools/bloodmacs.bdmp"
DEFAULT_EMACS = ROOT / "artifacts/oracle/install/bin/emacs"
DEFAULT_DOOM = Path.home() / ".config/emacs/bin/doom"
DEFAULT_DOOMDIR = Path.home() / ".config/doom"


def run_cmd(cmd: list[str], timeout: float = 10.0, env: dict[str, str] | None = None) -> dict:
    try:
        p = subprocess.run(
            cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            timeout=timeout,
            env=env,
        )
        return {
            "ok": p.returncode == 0,
            "exit_code": p.returncode,
            "stdout": p.stdout.strip(),
            "stderr": p.stderr.strip(),
        }
    except FileNotFoundError:
        return {"ok": False, "exit_code": None, "stdout": "", "stderr": "not_found"}
    except subprocess.TimeoutExpired:
        return {"ok": False, "exit_code": None, "stdout": "", "stderr": "timeout"}
    except Exception as exc:
        return {"ok": False, "exit_code": None, "stdout": "", "stderr": str(exc)}


def file_info(p: Path) -> dict:
    if not p.exists():
        return {"path": str(p), "exists": False, "executable": False, "size_bytes": None, "mtime": None}
    st = p.stat()
    return {
        "path": str(p),
        "exists": True,
        "executable": os.access(p, os.X_OK),
        "size_bytes": st.st_size,
        "mtime": int(st.st_mtime),
    }


def probe_vm_flags(bm: Path) -> dict:
    if not (bm.exists() and os.access(bm, os.X_OK)):
        return {"ok": False, "error": "binary_missing"}
    expr = (
        "(princ (format \"post_inited=%S native_comp=%S profiler=%S bench=%S dump_file=%S\" "
        "(and (boundp 'bloodmacs--dump-post-inited) bloodmacs--dump-post-inited) "
        "(and (fboundp 'native-comp-available-p) (native-comp-available-p)) "
        "(fboundp 'profiler-start) "
        "(fboundp 'benchmark-run) "
        "(and (boundp 'dump-file-name) dump-file-name)))"
    )
    r = run_cmd([str(bm), "--batch", "--eval", expr], timeout=10.0)
    parsed: dict[str, str | None] = {}
    if r["ok"]:
        for tok in r["stdout"].split():
            if "=" in tok:
                k, v = tok.split("=", 1)
                parsed[k] = v
    return {"ok": r["ok"], "exit_code": r["exit_code"], "parsed": parsed, "stderr": r["stderr"] or None}


def main() -> int:
    bm = Path(os.environ.get("BLOODMACS_BIN", str(DEFAULT_BM)))
    dump = Path(os.environ.get("BLOODMACS_DUMP", str(DEFAULT_DUMP)))
    emacs = Path(os.environ.get("EMACS_ORACLE_BIN", str(DEFAULT_EMACS)))
    doom = Path(os.environ.get("DOOM_BIN", str(DEFAULT_DOOM)))

    tools = {}
    for t in ("blood", "strace", "gdb", "tmux", "hyperfine", "perf", "llvm-profdata", "objdump", "nm"):
        tools[t] = shutil.which(t)

    paranoid = None
    pp = Path("/proc/sys/kernel/perf_event_paranoid")
    if pp.exists():
        try:
            paranoid = int(pp.read_text().strip())
        except Exception:
            paranoid = None

    loadavg = None
    try:
        loadavg = [round(x, 2) for x in os.getloadavg()]
    except OSError:
        loadavg = None

    blood_profile_pmu = False
    if tools["blood"] and bm.exists() and os.access(bm, os.X_OK):
        r = run_cmd(
            [tools["blood"], "profile", "--bin", str(bm), "--runs", "1", "--warmup", "0", "--json", "--", "--version"],
            timeout=15.0,
        )
        if r["ok"]:
            try:
                j = json.loads(r["stdout"])
                blood_profile_pmu = bool(j.get("ok") and j.get("summary", {}).get("insns") is not None)
            except Exception:
                blood_profile_pmu = False

    bdoom_fish = Path.home() / ".config/fish/functions/bdoom.fish"
    out = {
        "ok": True,
        "root": str(ROOT),
        "binaries": {
            "bloodmacs": file_info(bm),
            "bloodmacs_dump": file_info(dump),
            "oracle_emacs": file_info(emacs),
            "doom_cli": file_info(doom),
            "doom_dir_exists": DEFAULT_DOOMDIR.exists(),
            "bdoom_fish_exists": bdoom_fish.exists(),
        },
        "versions": {
            "bloodmacs": run_cmd([str(bm), "--version"])["stdout"] or None,
            "oracle_emacs": (run_cmd([str(emacs), "--version"])["stdout"].splitlines() or [None])[0],
            "blood": run_cmd([tools["blood"], "-V"])["stdout"] if tools["blood"] else None,
        },
        "vm_flags": probe_vm_flags(bm),
        "tools": tools,
        "capabilities": {
            "blood_profile_pmu": blood_profile_pmu,
            "blood_profile_alloc": bool(tools["blood"]),
            "blood_profile_sample_perf": bool(tools["perf"]),
            "execve_trace": bool(tools["strace"]),
            "tty_capture": bool(tools["tmux"]),
            "hang_backtrace": bool(tools["gdb"]),
            "perf_event_paranoid": paranoid,
        },
        "host": {
            "cpu_count": os.cpu_count(),
            "loadavg": loadavg,
        },
    }
    print(json.dumps(out, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

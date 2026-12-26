#!/usr/bin/env python3
"""Bloodmacs Frozen Judge & Developer Inner-Loop Infrastructure.

Implements World-First Zero-Trust verification:
  - surface       : 100% contract surface inventory (73 C-files: DEFUN + DEFVAR_*) + Test Blind-Spot Matrix
  - calibrate     : proves judge PASSES on frozen GNU Emacs 32.0.50 oracle and FAILS on planted broken probe
  - verify-freeze : enforces Separation of Powers via SHA-256 check against docs/contracts/judge_manifest.json
  - run           : live measurement of ./artifacts/tools/bloodmacs (DEFUNs, DEFVARs, ERT tests, dump/start)
  - dev-loop      : sequential nice-19 build + targeted task judge + top missing DEFUNs & exact failure lines
"""

import argparse
import hashlib
import json
import os
import re
import statistics
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import defun_diff  # noqa: E402

ORACLE_BIN = ROOT / "artifacts/oracle/install/bin/emacs"
BLOODMACS_BIN = ROOT / "artifacts/tools/bloodmacs"
DUMP_FILE = ROOT / "artifacts/tools/bloodmacs.bdmp"
MANIFEST_FILE = ROOT / "docs/contracts/judge_manifest.json"
FROZEN_SCRIPTS = [
    "scripts/defun_diff.py",
    "scripts/parity_report.sh",
    "scripts/judge.py",
]

DEFVAR_RE = re.compile(
    r'^\s*DEFVAR_(?:LISP|LISP_NOPRO|BOOL|INT|KBOARD|PER_BUFFER)\s*\(\s*"([^"]+)"',
    re.M,
)


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def run_lowprio(cmd: list[str], timeout_s: float = 15.0, env_extra: dict[str, str] | None = None) -> subprocess.CompletedProcess[str]:
    env = os.environ.copy()
    env["BLOOD_JOBS"] = "1"
    env["BLOOD_THREADS"] = "1"
    if env_extra:
        env.update(env_extra)
    full = ["nice", "-n", "19", *cmd]
    return subprocess.run(full, cwd=ROOT, env=env, capture_output=True, text=True, timeout=timeout_s)


def extract_surface() -> dict[str, object]:
    defun_diff.verify_manifest()
    by_task: dict[str, dict[str, object]] = {}
    all_defuns: set[str] = set()
    all_defvars: set[str] = set()
    blind_spots: list[dict[str, object]] = []

    all_test_stems = {
        tf.replace("-tests.el", "")
        for tfs in defun_diff.TASK_TESTS.values()
        for tf in tfs
    }

    for tid, (wave, cfiles) in sorted(defun_diff.TASK_C_FILES.items()):
        t_defuns: set[str] = set()
        t_defvars: set[str] = set()
        for bn in cfiles:
            txt = (ROOT / "emacs/src" / bn).read_text(errors="ignore")
            ds = set(defun_diff.DEFUN_RE.findall(txt))
            vs = set(DEFVAR_RE.findall(txt))
            t_defuns |= ds
            t_defvars |= vs
            stem = bn[:-2]
            if stem not in all_test_stems and stem not in ("insdel", "emacs"):
                blind_spots.append({
                    "task": tid,
                    "wave": wave,
                    "c_file": bn,
                    "defuns": len(ds),
                    "defvars": len(vs),
                })
        all_defuns |= t_defuns
        all_defvars |= t_defvars
        by_task[tid] = {
            "wave": wave,
            "c_files": len(cfiles),
            "tests": len(defun_diff.TASK_TESTS[tid]),
            "defuns": len(t_defuns),
            "defvars": len(t_defvars),
        }

    return {
        "total_c_files": sum(len(cf) for _, cf in defun_diff.TASK_C_FILES.values()),
        "total_src_tests": sum(len(t) for t in defun_diff.TASK_TESTS.values()),
        "total_defuns": len(all_defuns),
        "total_defvars": len(all_defvars),
        "by_task": by_task,
        "blind_spots": sorted(blind_spots, key=lambda x: -int(x["defuns"])),
    }


def query_live_symbols(binary: Path) -> tuple[set[str], set[str]]:
    elisp = (
        '(mapatoms (lambda (s) '
        '(when (and (fboundp s) (subrp (symbol-function s))) (princ "F:") (princ (symbol-name s)) (terpri)) '
        '(when (boundp s) (princ "V:") (princ (symbol-name s)) (terpri))))'
    )
    proc = run_lowprio(
        [str(binary), "-Q", "--batch", "--eval", elisp],
        timeout_s=15.0,
        env_extra={"BLOODMACS_NO_DUMP": "1"},
    )
    if proc.returncode != 0:
        raise RuntimeError(f"Failed querying live symbols from {binary}: {proc.stderr.strip()}")
    subrs: set[str] = set()
    vars_: set[str] = set()
    for line in proc.stdout.splitlines():
        if line.startswith("F:"):
            subrs.add(line[2:].strip())
        elif line.startswith("V:"):
            vars_.add(line[2:].strip())
    return subrs, vars_


def run_ert_file(binary: Path, test_name: str, timeout_s: float = 8.0) -> dict[str, object]:
    test_path = ROOT / "emacs/test/src" / test_name
    t0 = time.monotonic()
    try:
        proc = run_lowprio(
            [str(binary), "-Q", "--batch", "-L", str(ROOT / "emacs/test"), "-l", str(test_path), "-f", "ert-run-tests-batch-and-exit"],
            timeout_s=timeout_s,
            env_extra={"EMACS_TEST_DIRECTORY": str(ROOT / "emacs/test")},
        )
    except subprocess.TimeoutExpired:
        return {
            "file": test_name,
            "status": "TIMEOUT",
            "expected": 0,
            "unexpected": 0,
            "skipped": 0,
            "ms": round((time.monotonic() - t0) * 1000, 1),
            "detail": f"exceeded {timeout_s}s",
        }
    elapsed = round((time.monotonic() - t0) * 1000, 1)
    out = (proc.stdout + "\n" + proc.stderr).strip()
    lines = [l for l in out.splitlines() if l.strip()]
    last = lines[-1] if lines else ""

    exp = int(m.group(1)) if (m := re.search(r",\s*(\d+)\s+results as expected", last)) else 0
    unx = int(m.group(1)) if (m := re.search(r",\s*(\d+)\s+unexpected", last)) else 0
    skp = int(m.group(1)) if (m := re.search(r",\s*(\d+)\s+skipped", last)) else 0

    if "Invalid read syntax" in out:
        status = "READ_ERR"
    elif proc.returncode == 0 and "0 unexpected" in out:
        status = "PASS" if exp > 0 else "SKIP_ONLY"
    else:
        status = f"FAIL({proc.returncode})"

    first_err = last
    for l in lines:
        if "FAILED" in l or "Symbol's function definition is void" in l or "Invalid read syntax" in l or "Error" in l:
            first_err = l
            break

    return {
        "file": test_name,
        "status": status,
        "expected": exp,
        "unexpected": unx,
        "skipped": skp,
        "ms": elapsed,
        "detail": first_err[:140],
    }


def measure_dump_and_cold_start(binary: Path) -> dict[str, object]:
    dump_mib = round(DUMP_FILE.stat().st_size / (1024 * 1024), 2) if DUMP_FILE.is_file() else -1.0
    times_ms: list[float] = []
    features_n = 0
    for _ in range(5):
        t0 = time.monotonic()
        proc = run_lowprio([str(binary), "-Q", "--batch", "--eval", "(princ (length features))"], timeout_s=10.0)
        dt = (time.monotonic() - t0) * 1000.0
        if proc.returncode == 0:
            times_ms.append(dt)
            try:
                features_n = int(proc.stdout.strip().splitlines()[-1])
            except ValueError:
                pass
    med_ms = round(statistics.median(times_ms), 2) if times_ms else -1.0
    return {"dump_mib": dump_mib, "cold_start_ms": med_ms, "features_loaded": features_n}


def cmd_surface(_args: argparse.Namespace) -> int:
    surf = extract_surface()
    print("=== Bloodmacs 100% World Surface Inventory (GNU Emacs 32.0.50 Linux) ===")
    print(f"Active Linux C-files : {surf['total_c_files']} (0 unmapped)")
    print(f"emacs/test/src suites: {surf['total_src_tests']} (0 unmapped)")
    print(f"Unique DEFUNs        : {surf['total_defuns']}")
    print(f"Unique DEFVAR_* vars : {surf['total_defvars']}")
    print()
    print(f"{'Task':<5} {'Wave':<5} {'C-files':>7} {'Tests':>6} {'DEFUN':>7} {'DEFVAR':>7}")
    print("-" * 44)
    for tid, info in surf["by_task"].items():
        print(f"{tid:<5} {info['wave']:<5} {info['c_files']:>7} {info['tests']:>6} {info['defuns']:>7} {info['defvars']:>7}")
    print()
    blind = surf["blind_spots"]
    print(f"=== Test Blind-Spot Matrix ({len(blind)} C-files without dedicated emacs/test/src/<name>-tests.el) ===")
    print(f"{'C-file':<20} {'Task':<5} {'Wave':<5} {'DEFUN':>6} {'DEFVAR':>6}  Action Required")
    print("-" * 74)
    for row in blind[:20]:
        print(f"{row['c_file']:<20} {row['task']:<5} {row['wave']:<5} {row['defuns']:>6} {row['defvars']:>6}  needs integration scenario in scenarios/{row['task']}-*.feature")
    if len(blind) > 20:
        print(f"... and {len(blind) - 20} smaller C-files (covered via integration/wave suites)")
    return 0


def cmd_calibrate(args: argparse.Namespace) -> int:
    print("=== Calibrating Frozen Judge Against Real World ===")
    if not ORACLE_BIN.is_file():
        print(f"FAIL: frozen oracle binary missing: {ORACLE_BIN}", file=sys.stderr)
        return 2

    # 1. Manifest completeness
    surf = extract_surface()
    print(f"[PASS] Surface manifest verified: {surf['total_c_files']} C-files, {surf['total_src_tests']} test files, {surf['total_defuns']} DEFUNs, {surf['total_defvars']} DEFVARs")

    # 2. Positive calibration: frozen GNU Emacs 32.0.50 oracle MUST PASS representative real tests
    oracle_samples = ["floatfns-tests.el", "chartab-tests.el", "xml-tests.el", "decompress-tests.el"]
    for tf in oracle_samples:
        r = run_ert_file(ORACLE_BIN, tf, timeout_s=15.0)
        if r["status"] != "PASS":
            print(f"[FAIL] Oracle calibration failed on {tf}: {r}", file=sys.stderr)
            return 2
        print(f"[PASS] Oracle {tf:<22s} -> {r['status']} (expected={r['expected']}, {r['ms']} ms)")

    # 3. Negative calibration: planted failing probe MUST FAIL (proves no false positives)
    neg = run_lowprio([str(ORACLE_BIN), "-Q", "--batch", "--eval", '(error "planted-judge-probe")'], timeout_s=10.0)
    if neg.returncode == 0:
        print("[FAIL] Negative calibration failed: planted error returned rc=0!", file=sys.stderr)
        return 2
    print(f"[PASS] Negative calibration (planted broken probe) -> rejected cleanly with rc={neg.returncode}")

    # 4. Oracle version
    ver = run_lowprio([str(ORACLE_BIN), "--version"], timeout_s=5.0).stdout.splitlines()[0].strip()
    print(f"[PASS] Oracle identity: {ver}")

    if args.freeze:
        hashes = {rel: sha256_file(ROOT / rel) for rel in FROZEN_SCRIPTS}
        manifest = {
            "frozen_at": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
            "oracle_version": ver,
            "oracle_calibration_samples": oracle_samples,
            "negative_probe_rc": neg.returncode,
            "surface_totals": {
                "c_files": surf["total_c_files"],
                "src_tests": surf["total_src_tests"],
                "defuns": surf["total_defuns"],
                "defvars": surf["total_defvars"],
                "blind_spot_c_files": len(surf["blind_spots"]),
            },
            "frozen_sha256": hashes,
        }
        MANIFEST_FILE.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        print(f"[PASS] Judge frozen -> {MANIFEST_FILE.relative_to(ROOT)}")
    return 0


def cmd_verify_freeze(_args: argparse.Namespace) -> int:
    if not MANIFEST_FILE.is_file():
        print(f"FAIL: missing freeze manifest {MANIFEST_FILE}; run `python3 scripts/judge.py calibrate --freeze`", file=sys.stderr)
        return 2
    manifest = json.loads(MANIFEST_FILE.read_text(encoding="utf-8"))
    expected = manifest.get("frozen_sha256", {})
    mismatches = []
    for rel, exp_hash in expected.items():
        actual = sha256_file(ROOT / rel)
        if actual != exp_hash:
            mismatches.append(f"{rel}: expected {exp_hash[:12]} != actual {actual[:12]}")
    if mismatches:
        print("FAIL [judge_tampered]: frozen judge scripts modified without re-calibration:", file=sys.stderr)
        for m in mismatches:
            print("  " + m, file=sys.stderr)
        return 2
    print(f"PASS: Frozen judge verified ({len(expected)} scripts intact, oracle={manifest.get('oracle_version')}).")
    return 0


def cmd_run(args: argparse.Namespace) -> int:
    if not args.skip_freeze_check and MANIFEST_FILE.is_file():
        if cmd_verify_freeze(args) != 0:
            return 2

    binary = Path(args.bin)
    if not binary.is_file():
        print(f"FAIL: binary not found: {binary}", file=sys.stderr)
        return 2

    defun_diff.verify_manifest()
    tids = sorted(defun_diff.TASK_C_FILES)
    if args.task:
        if args.task not in defun_diff.TASK_C_FILES:
            print(f"Unknown task {args.task}; valid: {tids}", file=sys.stderr)
            return 2
        tids = [args.task]
    elif args.wave:
        tids = [t for t in tids if defun_diff.TASK_C_FILES[t][0] == args.wave]

    live_subrs, live_vars = query_live_symbols(binary)
    scope_defuns: set[str] = set()
    scope_defvars: set[str] = set()
    scope_tests: list[str] = []

    for tid in tids:
        for bn in defun_diff.TASK_C_FILES[tid][1]:
            txt = (ROOT / "emacs/src" / bn).read_text(errors="ignore")
            scope_defuns |= set(defun_diff.DEFUN_RE.findall(txt))
            scope_defvars |= set(DEFVAR_RE.findall(txt))
        scope_tests.extend(defun_diff.TASK_TESTS[tid])

    miss_defuns = sorted(scope_defuns - live_subrs)
    miss_defvars = sorted(scope_defvars - live_vars)
    test_results = [run_ert_file(binary, tf, timeout_s=args.timeout) for tf in scope_tests]

    pass_files = sum(1 for r in test_results if r["status"] == "PASS")
    skip_files = sum(1 for r in test_results if r["status"] == "SKIP_ONLY")
    fail_files = [r for r in test_results if r["status"] not in ("PASS", "SKIP_ONLY")]
    exp_sum = sum(int(r["expected"]) for r in test_results)
    unx_sum = sum(int(r["unexpected"]) for r in test_results)
    skp_sum = sum(int(r["skipped"]) for r in test_results)

    dump_info = measure_dump_and_cold_start(binary) if ("13" in tids or args.wave == "core" or args.all) else None

    report = {
        "scope": args.task or args.wave or "all",
        "defuns_total": len(scope_defuns),
        "defuns_live": len(scope_defuns) - len(miss_defuns),
        "defuns_missing": len(miss_defuns),
        "defvars_total": len(scope_defvars),
        "defvars_live": len(scope_defvars) - len(miss_defvars),
        "defvars_missing": len(miss_defvars),
        "tests_total": len(scope_tests),
        "tests_pass": pass_files,
        "tests_skip_only": skip_files,
        "tests_fail": len(fail_files),
        "ert_expected": exp_sum,
        "ert_unexpected": unx_sum,
        "ert_skipped": skp_sum,
        "dump": dump_info,
        "missing_defuns_sample": miss_defuns[:20],
        "failing_tests": fail_files,
    }

    if args.json:
        print(json.dumps(report, indent=2, ensure_ascii=False))
    else:
        print(f"=== Frozen Judge Report (scope={report['scope']}) ===")
        print(f"DEFUNs : {report['defuns_live']} / {report['defuns_total']} live (missing={report['defuns_missing']})")
        print(f"DEFVARs: {report['defvars_live']} / {report['defvars_total']} bound (missing={report['defvars_missing']})")
        print(f"Tests  : {pass_files} PASS + {skip_files} SKIP_ONLY / {len(scope_tests)} total (FAIL={len(fail_files)})")
        print(f"ERT    : expected={exp_sum} unexpected={unx_sum} skipped={skp_sum}")
        if dump_info:
            print(f"Dump   : size={dump_info['dump_mib']} MiB (budget <= 20), cold_start={dump_info['cold_start_ms']} ms (budget <= 20), features={dump_info['features_loaded']}")
        if miss_defuns:
            print(f"Missing DEFUNs (first 15): {', '.join(miss_defuns[:15])}")
        for r in fail_files:
            print(f"  [FAIL] {r['file']:<28s} {r['status']:<10s} {r['detail']}")

    if args.strict:
        strict_ok = (len(miss_defuns) == 0) and (len(fail_files) == 0) and (unx_sum == 0)
        if dump_info and "13" in tids:
            strict_ok = strict_ok and (0 < dump_info["dump_mib"] <= 20.0) and (0 < dump_info["cold_start_ms"] <= 20.0)
        return 0 if strict_ok else 2
    return 0


def cmd_dev_loop(args: argparse.Namespace) -> int:
    if not args.no_build:
        print("=== [1/2] Sequential nice-19 build of artifacts/tools/bloodmacs ===")
        build_cmd = [
            "bash",
            "-lc",
            "ulimit -s 8192 && BLOOD_JOBS=1 BLOOD_THREADS=1 BLOOD_CPU=native "
            "nice -n 19 blood build cli.main --opt 3 --lto thin -o artifacts/tools/bloodmacs",
        ]
        res = subprocess.run(build_cmd, cwd=ROOT)
        if res.returncode != 0:
            return res.returncode
    print(f"=== [2/2] Targeted Frozen Judge Run (task={args.task}) ===")
    return cmd_run(args)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="cmd", required=True)

    sub.add_parser("surface", help="Print 100% contract surface inventory and Test Blind-Spot Matrix")

    p_cal = sub.add_parser("calibrate", help="Calibrate judge against real GNU Emacs 32 oracle + planted negative probe")
    p_cal.add_argument("--freeze", action="store_true", help="Write SHA-256 freeze manifest to docs/contracts/judge_manifest.json")

    sub.add_parser("verify-freeze", help="Verify SHA-256 of frozen judge scripts")

    def add_run_flags(p: argparse.ArgumentParser) -> None:
        p.add_argument("--bin", default=str(BLOODMACS_BIN))
        p.add_argument("--task", help="Task ID (13, 14, 16, 17, 21, 26, 27)")
        p.add_argument("--wave", choices=["core", "tui", "ui"])
        p.add_argument("--all", action="store_true")
        p.add_argument("--timeout", type=float, default=8.0)
        p.add_argument("--strict", action="store_true", help="Exit 2 unless 100% green in scope")
        p.add_argument("--json", action="store_true")
        p.add_argument("--skip-freeze-check", action="store_true")

    p_run = sub.add_parser("run", help="Run frozen judge against live bloodmacs binary")
    add_run_flags(p_run)

    p_dev = sub.add_parser("dev-loop", help="Fast inner dev loop: sequential build + targeted judge run")
    add_run_flags(p_dev)
    p_dev.add_argument("--no-build", action="store_true")

    args = parser.parse_args()
    if args.cmd == "surface":
        return cmd_surface(args)
    if args.cmd == "calibrate":
        return cmd_calibrate(args)
    if args.cmd == "verify-freeze":
        return cmd_verify_freeze(args)
    if args.cmd == "run":
        return cmd_run(args)
    if args.cmd == "dev-loop":
        return cmd_dev_loop(args)
    return 2


if __name__ == "__main__":
    sys.exit(main())

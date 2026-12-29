#!/usr/bin/env python3
"""Bloodmacs Machine-Extracted Engine & UI Parity Audit.

Replaces hand-waved percentages ("80% done") with 100% machine-extracted
denominators directly from `emacs/src/*.c`, frozen GNU Emacs 32.0.50 oracle,
and the live `./artifacts/tools/bloodmacs` binary.

Usage:
  python3 scripts/engine_parity_audit.py                  # Fast (~5s) full C-engine + obarray + UI audit
  python3 scripts/engine_parity_audit.py --details        # Also list every missing symbol/hook/property
  python3 scripts/engine_parity_audit.py --json           # Machine-readable JSON output
  python3 scripts/engine_parity_audit.py --with-live      # Also include bench_gate + tui-smoke-suite
"""

from __future__ import annotations

import argparse
import json
import pathlib
import re
import subprocess
import sys
from dataclasses import dataclass, field

ROOT = pathlib.Path(__file__).resolve().parent.parent
BM_BIN = ROOT / "artifacts/tools/bloodmacs"
ORACLE_BIN = ROOT / "artifacts/oracle/install/bin/emacs"
EMACS_SRC = ROOT / "emacs/src"

VOLATILE_VAR_PREFIXES = (
    "load-",
    "command-line",
    "emacs-",
    "system-",
    "invocation-",
    "exec-",
    "data-",
    "doc-",
    "source-",
    "shared-",
    "initial-",
    "default-directory",
    "process-environment",
    "features",
    "current-load",
    "native-comp",
    "comp-",
    "byte-compile",
    "gc-",
    "internal--",
)

NON_LINUX_PGTK_C_PREFIXES = ("haiku", "w32", "ns", "dos", "msdos", "android", "xterm", "xfns", "xmenu", "xselect", "xsmfns")


@dataclass
class LayerResult:
    key: str
    label: str
    passed: int
    total: int
    note: str
    missing: list[str] = field(default_factory=list)

    @property
    def pct(self) -> float:
        return (100.0 * self.passed / self.total) if self.total > 0 else 0.0


def run_cmd(cmd: list[str], timeout: int = 30) -> tuple[int, str, str]:
    p = subprocess.run(cmd, cwd=ROOT, text=True, capture_output=True, timeout=timeout)
    return p.returncode, p.stdout, p.stderr


def load_defsyms() -> dict[str, str]:
    q_to_name: dict[str, str] = {}
    pat = re.compile(r'DEFSYM\s*\(\s*(Q[a-zA-Z0-9_]+)\s*,\s*"([^"]+)"\s*\)')
    for p in sorted(EMACS_SRC.glob("*.c")):
        for q, nm in pat.findall(p.read_text(errors="ignore")):
            q_to_name[q] = nm
    return q_to_name


def read_bm_sources() -> dict[str, str]:
    host_red = (ROOT / "core/host_redisplay.blood").read_text(errors="ignore")
    nw = (ROOT / "cli/nw_loop.blood").read_text(errors="ignore") + "\n" + host_red
    gui = (ROOT / "cli/gui_loop.blood").read_text(errors="ignore")
    red = (ROOT / "core/ui/redisplay.blood").read_text(errors="ignore")
    cli_all = "\n".join(p.read_text(errors="ignore") for p in sorted((ROOT / "cli").glob("*.blood")))
    core_paths = (
        sorted((ROOT / "core").glob("*.blood"))
        + sorted((ROOT / "core/runtime").glob("*.blood"))
        + sorted((ROOT / "core/ui").glob("*.blood"))
        + sorted((ROOT / "core/abi").glob("*.blood"))
        + sorted((ROOT / "core/compiler").glob("*.blood"))
    )
    core_all = "\n".join(p.read_text(errors="ignore") for p in core_paths)
    return {
        "nw": nw,
        "gui": gui,
        "red": red,
        "cli": cli_all,
        "core": core_all,
        "all": cli_all + "\n" + core_all,
    }


def audit_defuns(bm_bin: pathlib.Path) -> LayerResult:
    rc, out, err = run_cmd(["python3", "scripts/defun_diff.py", "--bin", str(bm_bin)], timeout=30)
    if rc != 0:
        return LayerResult("c_defuns", "C primitives (emacs/src/*.c DEFUN)", 0, 1516, f"defun_diff failed: {err.strip()}")
    for line in out.splitlines():
        if line.startswith("TOTAL"):
            parts = line.split()
            total = int(parts[4])
            live = int(parts[5])
            miss = int(parts[6])
            return LayerResult("c_defuns", "C primitives (emacs/src/*.c DEFUN)", live, total, f"{miss} missing")
    return LayerResult("c_defuns", "C primitives (emacs/src/*.c DEFUN)", 0, 1516, "unparsed defun_diff output")


def audit_obarray_registries(bm_bin: pathlib.Path, oracle_bin: pathlib.Path) -> list[LayerResult]:
    elisp = r"""(progn
  (require (quote cl-lib))
  (let* ((faces (sort (mapcar (function symbol-name) (face-list)) (function string<)))
         (fparams (sort (mapcar (lambda (p) (symbol-name (car p))) (frame-parameters)) (function string<)))
         (feats (sort (mapcar (function symbol-name) features) (function string<)))
         (cfg (if (boundp (quote system-configuration-features)) system-configuration-features ""))
         (errs nil)
         (vars nil))
    (mapatoms (lambda (s)
      (let ((ec (get s (quote error-conditions)))
            (em (get s (quote error-message))))
        (when (or ec em)
          (push (format "%s|%s|%S" (symbol-name s) (mapconcat (function symbol-name) ec ",") em) errs)))
      (when (default-boundp s)
        (let* ((v (default-value s))
               (ty (cond ((null v) "nil") ((eq v t) "t") ((integerp v) "int")
                         ((floatp v) "float") ((stringp v) "str") ((symbolp v) "sym")
                         ((consp v) "cons") ((vectorp v) "vec") ((hash-table-p v) "ht")
                         ((char-table-p v) "ct") (t "other"))))
          (push (format "%s=%s" (symbol-name s) ty) vars)))))
    (princ (format "FACES=%s\n" (mapconcat (function identity) faces ",")))
    (princ (format "FPARAMS=%s\n" (mapconcat (function identity) fparams ",")))
    (princ (format "FEATS=%s\n" (mapconcat (function identity) feats ",")))
    (princ (format "CFG=%s\n" cfg))
    (princ (format "ERRS=%s\n" (mapconcat (function identity) (sort errs (function string<)) "\t")))
    (princ (format "VARS=%s\n" (mapconcat (function identity) (sort vars (function string<)) "\t")))))"""

    def grab(bin_path: pathlib.Path) -> dict[str, str]:
        rc, out, err = run_cmd([str(bin_path), "-Q", "--batch", "--eval", elisp], timeout=30)
        if rc != 0:
            raise RuntimeError(f"{bin_path} failed ({rc}): {err[:300]}")
        res: dict[str, str] = {}
        for line in out.splitlines():
            if "=" in line:
                k, v = line.split("=", 1)
                res[k] = v
        return res

    ora = grab(oracle_bin)
    bm = grab(bm_bin)

    results: list[LayerResult] = []

    # Faces
    o_faces = sorted(set(ora.get("FACES", "").split(",")) - {""})
    b_faces = set(bm.get("FACES", "").split(",")) - {""}
    miss_faces = [f for f in o_faces if f not in b_faces]
    results.append(LayerResult("obarray_faces", "Built-in faces (face-list)", len(o_faces) - len(miss_faces), len(o_faces), f"{len(miss_faces)} missing", miss_faces))

    # Features
    o_feats = sorted(set(ora.get("FEATS", "").split(",")) - {""})
    b_feats = set(bm.get("FEATS", "").split(",")) - {""}
    miss_feats = [f for f in o_feats if f not in b_feats]
    results.append(LayerResult("obarray_features", "Built-in features (features)", len(o_feats) - len(miss_feats), len(o_feats), f"{len(miss_feats)} missing", miss_feats))

    # Frame parameters
    o_fp = sorted(set(ora.get("FPARAMS", "").split(",")) - {""})
    b_fp = set(bm.get("FPARAMS", "").split(",")) - {""}
    miss_fp = [f for f in o_fp if f not in b_fp]
    results.append(LayerResult("frame_parameters", "Default frame-parameters keys", len(o_fp) - len(miss_fp), len(o_fp), f"{len(miss_fp)} missing", miss_fp))

    # system-configuration-features
    o_cfg = sorted(set(ora.get("CFG", "").split()) - {""})
    b_cfg = set(bm.get("CFG", "").split()) - {""}
    miss_cfg = [f for f in o_cfg if f not in b_cfg]
    results.append(LayerResult("config_features", "system-configuration-features tokens", len(o_cfg) - len(miss_cfg), len(o_cfg), f"{len(miss_cfg)} missing", miss_cfg))

    # Error symbols (exact error-conditions + error-message parity)
    def parse_errs(raw: str) -> dict[str, str]:
        d: dict[str, str] = {}
        for item in raw.split("\t"):
            if "|" in item:
                nm = item.split("|", 1)[0]
                d[nm] = item
        return d

    o_err = parse_errs(ora.get("ERRS", ""))
    b_err = parse_errs(bm.get("ERRS", ""))
    miss_err = [f"{k} (BM={b_err.get(k, 'MISSING')})" for k in sorted(o_err) if o_err[k] != b_err.get(k)]
    results.append(LayerResult("obarray_errors", "Error symbols (conditions + error-message)", len(o_err) - len(miss_err), len(o_err), f"{len(miss_err)} mismatched/missing", miss_err))

    # Global defvar types (default-boundp)
    def parse_vars(raw: str) -> dict[str, str]:
        d: dict[str, str] = {}
        for item in raw.split("\t"):
            if "=" in item:
                k, v = item.split("=", 1)
                if not k.startswith(VOLATILE_VAR_PREFIXES) and not k.startswith(":"):
                    d[k] = v
        return d

    o_var = parse_vars(ora.get("VARS", ""))
    b_var = parse_vars(bm.get("VARS", ""))
    miss_var = [
        f"{k} (ORA={o_var[k]} vs BM={b_var.get(k, 'UNBOUND')})"
        for k in sorted(o_var)
        if b_var.get(k) != o_var[k]
    ]
    results.append(LayerResult("obarray_defvars", "Global defvar default-value types", len(o_var) - len(miss_var), len(o_var), f"{len(miss_var)} mismatched/unbound", miss_var))

    return results


def audit_c_engine_surfaces(bm_src: dict[str, str]) -> list[LayerResult]:
    q_to_name = load_defsyms()
    results: list[LayerResult] = []

    # 1. C-invoked hooks via safe_run_hooks / run_hook* in Linux emacs/src/*.c
    hook_pat = re.compile(
        r"\b(?:safe_run_hooks|run_hook|run_hook_with_args|run_hook_with_args_until_success|run_hook_with_args_until_failure|Frun_hooks)\s*\(\s*(Q[a-zA-Z0-9_]+)"
    )
    hooks: dict[str, set[str]] = {}
    for p in sorted(EMACS_SRC.glob("*.c")):
        if p.name.startswith(NON_LINUX_PGTK_C_PREFIXES):
            continue
        txt = p.read_text(errors="ignore")
        for m in hook_pat.finditer(txt):
            q = m.group(1)
            if q in q_to_name:
                hooks.setdefault(q_to_name[q], set()).add(p.name)

    miss_hooks_all = [f"{nm} ({','.join(sorted(cfs))})" for nm, cfs in sorted(hooks.items()) if bm_src["all"].count(f'"{nm}"') <= 1]
    results.append(
        LayerResult(
            "c_hooks_all",
            "C-invoked *-hook calls (emacs/src/*.c)",
            len(hooks) - len(miss_hooks_all),
            len(hooks),
            f"{len(miss_hooks_all)} unwired (<=1 ref)",
            miss_hooks_all,
        )
    )

    # 2. C-invoked *-function / *-functions callbacks (Linux/PGTK emacs/src/*.c)
    defvar_pat = re.compile(r'DEFVAR_LISP\s*\(\s*"([a-z0-9-]+(?:-(?:hook|functions|function)))"\s*,\s*(V[a-zA-Z0-9_]+)')
    c_callbacks: dict[str, tuple[str, str]] = {}
    inv_map: dict[str, set[str]] = {}
    for p in sorted(EMACS_SRC.glob("*.c")):
        if p.name.startswith(NON_LINUX_PGTK_C_PREFIXES):
            continue
        txt = p.read_text(errors="ignore")
        for nm, vname in defvar_pat.findall(txt):
            c_callbacks[nm] = (p.name, vname)
        for line in txt.splitlines():
            if "V" in line and any(k in line for k in ("call0", "call1", "call2", "call3", "calln", "safe_call", "run_hook", "Frun_hook", "funcall")):
                for v in re.findall(r"\bV[a-z0-9_]+\b", line):
                    inv_map.setdefault(v, set()).add(p.name)

    active_cbs = {nm: inv_map[vname] for nm, (_, vname) in sorted(c_callbacks.items()) if vname in inv_map}
    miss_cbs = [f"{nm} ({','.join(sorted(cfs))})" for nm, cfs in sorted(active_cbs.items()) if bm_src["all"].count(f'"{nm}"') <= 1]
    results.append(
        LayerResult(
            "c_callbacks",
            "C-invoked *-function(s) callbacks (Linux C)",
            len(active_cbs) - len(miss_cbs),
            len(active_cbs),
            f"{len(miss_cbs)} dead (decl only)",
            miss_cbs,
        )
    )

    # 3. xdisp/UI properties queried by emacs/src/{xdisp,dispnew,xfaces,indent,window,frame,pgtk*}.c
    prop_pat = re.compile(
        r"\b(?:Fget_char_property|Fget_text_property|get_char_property_and_overlay|Foverlay_get|lookup_char_property|textget|Fplist_get|plist_get)\s*\([^;]*?(Q[a-zA-Z0-9_]+)"
    )
    xdisp_props: dict[str, set[str]] = {}
    for fname in ["xdisp.c", "dispnew.c", "xfaces.c", "indent.c", "window.c", "frame.c", "pgtkterm.c", "pgtkfns.c"]:
        p = EMACS_SRC / fname
        if not p.exists():
            continue
        txt = p.read_text(errors="ignore")
        for m in prop_pat.finditer(txt):
            q = m.group(1)
            if q in q_to_name:
                xdisp_props.setdefault(q_to_name[q], set()).add(fname)

    nw_red = bm_src["nw"] + "\n" + bm_src["red"]
    gui_red = bm_src["gui"] + "\n" + bm_src["red"]
    miss_nw = [f"{nm} ({','.join(sorted(cfs))})" for nm, cfs in sorted(xdisp_props.items()) if nw_red.count(f'"{nm}"') == 0]
    miss_gui = [f"{nm} ({','.join(sorted(cfs))})" for nm, cfs in sorted(xdisp_props.items()) if gui_red.count(f'"{nm}"') == 0]
    results.append(
        LayerResult(
            "xdisp_props_nw",
            "xdisp.c render properties wired in -nw/redisplay",
            len(xdisp_props) - len(miss_nw),
            len(xdisp_props),
            f"{len(miss_nw)} missing in -nw",
            miss_nw,
        )
    )
    results.append(
        LayerResult(
            "xdisp_props_gui",
            "xdisp.c render properties wired in GUI/redisplay",
            len(xdisp_props) - len(miss_gui),
            len(xdisp_props),
            f"{len(miss_gui)} missing in GUI",
            miss_gui,
        )
    )

    # 4. Interactive loop hooks (pre/post-command-hook, pre-redisplay, focus, window-change)
    loop_hooks = [
        "pre-command-hook",
        "post-command-hook",
        "pre-redisplay-functions",
        "pre-redisplay-function",
        "fontification-functions",
        "window-size-change-functions",
        "window-buffer-change-functions",
        "window-selection-change-functions",
        "focus-in-hook",
        "focus-out-hook",
        "after-focus-change-function",
        "emacs-startup-hook",
        "window-setup-hook",
        "tty-setup-hook",
    ]
    nw_cli = bm_src["nw"] + "\n" + (ROOT / "cli/main.blood").read_text(errors="ignore")
    miss_loop_nw = [h for h in loop_hooks if nw_cli.count(f'"{h}"') == 0]
    miss_loop_gui = [h for h in loop_hooks if bm_src["gui"].count(f'"{h}"') == 0]
    results.append(
        LayerResult(
            "loop_hooks_nw",
            "Interactive loop hooks wired in -nw",
            len(loop_hooks) - len(miss_loop_nw),
            len(loop_hooks),
            f"{len(miss_loop_nw)} missing",
            miss_loop_nw,
        )
    )
    results.append(
        LayerResult(
            "loop_hooks_gui",
            "Interactive loop hooks wired in GUI",
            len(loop_hooks) - len(miss_loop_gui),
            len(loop_hooks),
            f"{len(miss_loop_gui)} missing",
            miss_loop_gui,
        )
    )

    return results


def audit_live_gates() -> list[LayerResult]:
    results: list[LayerResult] = []
    # bench_gate
    bg = ROOT / "artifacts/tools/bench_gate"
    if bg.exists():
        rc, out, _ = run_cmd(["nice", "-n", "19", str(bg), "--strict-all"], timeout=120)
        m = re.search(r"strict_lt_1x=(\d+)/(\d+)\s+geomean=(\d+)%", out)
        if m:
            w, tot, gm = int(m.group(1)), int(m.group(2)), int(m.group(3))
            slow = [ln.strip() for ln in out.splitlines() if re.search(r"ratio=1[0-9]{2}%|ratio=[2-9][0-9]{2}%", ln)]
            results.append(LayerResult("bench_gate", "Performance bench_gate (< 1.0x vs Emacs 32)", w, tot, f"geomean={gm}%", slow))

    # tui-smoke-suite
    smoke = ROOT / ".agents/skills/bloodmacs-debug/scripts/tui-smoke-suite.py"
    if smoke.exists():
        rc, out, _ = run_cmd(["nice", "-n", "19", "python3", str(smoke), "--mode", "all", "--table", "--wait-doom", "15"], timeout=120)
        for mode, key, label in [
            ("VANILLA", "tui_smoke_vanilla", "Interactive TUI Vanilla (-Q -nw)"),
            ("DOOM", "tui_smoke_doom", "Interactive TUI Doom (bdoom -nw)"),
        ]:
            m = re.search(rf"=== TUI SMOKE SUITE: {mode} \(Oracle \d+/\d+ vs Bloodmacs (\d+)/(\d+)\) ===", out)
            if m:
                w, tot = int(m.group(1)), int(m.group(2))
                fails = []
                in_sec = False
                for ln in out.splitlines():
                    if f"TUI SMOKE SUITE: {mode}" in ln:
                        in_sec = True
                        continue
                    if in_sec and ln.startswith("==="):
                        break
                    if in_sec and "| FAIL" in ln:
                        fails.append(ln.split("|")[0].strip())
                results.append(LayerResult(key, label, w, tot, f"{tot - w} failing", fails))
    return results


def main() -> int:
    ap = argparse.ArgumentParser(description="Machine-extracted Bloodmacs engine & UI parity audit")
    ap.add_argument("--bin", type=pathlib.Path, default=BM_BIN)
    ap.add_argument("--oracle", type=pathlib.Path, default=ORACLE_BIN)
    ap.add_argument("--details", action="store_true", help="Print every missing item per layer")
    ap.add_argument("--with-live", action="store_true", help="Also run bench_gate and tui-smoke-suite")
    ap.add_argument("--json", action="store_true", help="Output JSON")
    args = ap.parse_args()

    bm_src = read_bm_sources()
    layers: list[LayerResult] = []
    layers.append(audit_defuns(args.bin))
    layers.extend(audit_obarray_registries(args.bin, args.oracle))
    layers.extend(audit_c_engine_surfaces(bm_src))
    if args.with_live:
        layers.extend(audit_live_gates())

    overall_pct = sum(l.pct for l in layers) / len(layers) if layers else 0.0
    min_layer = min(layers, key=lambda l: l.pct)

    if args.json:
        payload = {
            "overall_parity_pct": round(overall_pct, 2),
            "bottleneck": {"key": min_layer.key, "pct": round(min_layer.pct, 2)},
            "layers": [
                {
                    "key": l.key,
                    "label": l.label,
                    "passed": l.passed,
                    "total": l.total,
                    "pct": round(l.pct, 2),
                    "note": l.note,
                    "missing": l.missing,
                }
                for l in layers
            ],
        }
        print(json.dumps(payload, indent=2))
        return 0

    print("=== Bloodmacs Machine-Extracted Engine & UI Parity Audit ===")
    print(f"Binary: {args.bin}")
    print(f"Oracle: {args.oracle}\n")
    print(f"{'Layer':48s} | {'Done/Tot':11s} | {'Pct':7s} | Notes")
    print("-" * 98)
    for l in layers:
        frac = f"{l.passed}/{l.total}"
        print(f"{l.label:48s} | {frac:11s} | {l.pct:6.1f}% | {l.note}")
    print("-" * 98)
    print(f"{'TOTAL COMPOSITE PARITY (equal-weight mean)':48s} | {len(layers):2d} layers   | {overall_pct:6.1f}% | bottleneck: {min_layer.key} ({min_layer.pct:.1f}%)")

    if args.details:
        print("\n=== Missing / Mismatched Details (< 100% layers) ===")
        for l in layers:
            if l.missing:
                print(f"\n[{l.key}] {l.label}: {l.passed}/{l.total} ({l.pct:.1f}%)")
                for item in l.missing:
                    print(f"  - {item}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

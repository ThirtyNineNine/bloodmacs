#!/usr/bin/env python3
"""Live PTY/tmux screen & state capture comparing Bloodmacs -nw vs GNU Emacs 32 -nw.

Captures time-to-first-render, plain screen, ANSI SGR transitions, cursor position,
interactive key responses, and optional VM state inspection (*Messages*, *Warnings*,
text-properties, overlays, mode-line, window-margins, key-bindings). Read-only.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shlex
import shutil
import subprocess
import tempfile
import time
from pathlib import Path

ROOT = Path("/home/veschin/work/bloodmacs")
DEFAULT_BM = ROOT / "artifacts/tools/bloodmacs"
DEFAULT_EMACS = ROOT / "artifacts/oracle/install/bin/emacs"

SGR_RE = re.compile(r"\x1b\[[0-9;]*m")

INSPECT_ELISP = r"""
(defun bm-dbg--dump-state (out-file)
  (let* ((cur-buf (current-buffer))
         (sel-win (selected-window))
         (margins (and (fboundp 'window-margins) (window-margins sel-win)))
         (ml-eval (condition-case e
                      (if (fboundp 'format-mode-line)
                          (format-mode-line mode-line-format nil sel-win cur-buf)
                        "NO_FBOUND")
                    (error (format "ERR:%S" e))))
         (tp-count 0)
         (disp-count 0)
         (face-count 0)
         (btn-count 0)
         (ov-list (and (fboundp 'overlays-in) (overlays-in (point-min) (point-max))))
         (ov-after 0)
         (ov-before 0))
    (save-excursion
      (let ((p (point-min)) (mx (point-max)) (steps 0))
        (while (and (< p mx) (< steps 2000))
          (let ((props (text-properties-at p)))
            (when props
              (setq tp-count (1+ tp-count))
              (when (plist-get props 'display) (setq disp-count (1+ disp-count)))
              (when (or (plist-get props 'face) (plist-get props 'font-lock-face))
                (setq face-count (1+ face-count)))
              (when (or (plist-get props 'button) (plist-get props 'action))
                (setq btn-count (1+ btn-count)))))
          (setq p (or (next-property-change p nil mx) mx))
          (setq steps (1+ steps)))))
    (dolist (ov ov-list)
      (when (overlay-get ov 'after-string) (setq ov-after (1+ ov-after)))
      (when (overlay-get ov 'before-string) (setq ov-before (1+ ov-before))))
    (let* ((msgs (if (get-buffer "*Messages*")
                     (with-current-buffer "*Messages*"
                       (buffer-substring-no-properties (point-min) (min (point-max) (+ (point-min) 4000))))
                   ""))
           (warns (if (get-buffer "*Warnings*")
                      (with-current-buffer "*Warnings*"
                        (buffer-substring-no-properties (point-min) (min (point-max) 4000)))
                    ""))
           (bt (if (get-buffer "*Backtrace*")
                   (with-current-buffer "*Backtrace*"
                     (buffer-substring-no-properties (point-min) (min (point-max) 4000)))
                 ""))
           (keys (list
                  (cons "RET" (key-binding (kbd "RET")))
                  (cons "SPC" (key-binding (kbd "SPC")))
                  (cons "j" (key-binding (kbd "j")))
                  (cons "k" (key-binding (kbd "k")))
                  (cons "M-x" (key-binding (kbd "M-x")))
                  (cons "C-x C-c" (key-binding (kbd "C-x C-c")))))
           (report (list
                    (cons 'buffer (buffer-name cur-buf))
                    (cons 'major-mode major-mode)
                    (cons 'buffer-size (buffer-size cur-buf))
                    (cons 'point (point))
                    (cons 'frame-width (frame-width))
                    (cons 'frame-height (frame-height))
                    (cons 'window-width (window-width sel-win))
                    (cons 'window-height (window-height sel-win))
                    (cons 'window-margins margins)
                    (cons 'window-count (length (window-list)))
                    (cons 'mode-line-format-bound (boundp 'mode-line-format))
                    (cons 'mode-line-rendered (if (stringp ml-eval) ml-eval (format "%S" ml-eval)))
                    (cons 'text-prop-runs tp-count)
                    (cons 'display-prop-runs disp-count)
                    (cons 'face-prop-runs face-count)
                    (cons 'button-prop-runs btn-count)
                    (cons 'overlay-count (length ov-list))
                    (cons 'overlay-after-string-count ov-after)
                    (cons 'overlay-before-string-count ov-before)
                    (cons 'pre-command-hook-len (length pre-command-hook))
                    (cons 'post-command-hook-len (length post-command-hook))
                    (cons 'evil-mode (and (boundp 'evil-mode) evil-mode))
                    (cons 'keys keys)
                    (cons 'warnings warns)
                    (cons 'backtrace bt)
                    (cons 'messages-tail (if (> (length msgs) 2000) (substring msgs -2000) msgs)))))
      (with-temp-file out-file
        (prin1 report (current-buffer))))))
"""


def tmux_run(args: list[str], timeout: float = 5.0) -> subprocess.CompletedProcess:
    return subprocess.run(["tmux", *args], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, timeout=timeout)


def get_pane_meta(session: str) -> dict:
    r = tmux_run(
        [
            "display-message",
            "-t",
            session,
            "-p",
            "#{pane_pid}\t#{cursor_x}\t#{cursor_y}\t#{pane_width}\t#{pane_height}\t#{pane_dead}",
        ]
    )
    if r.returncode != 0:
        return {}
    parts = r.stdout.strip().split("\t")
    if len(parts) < 6:
        return {}
    return {
        "pid": int(parts[0]) if parts[0].isdigit() else None,
        "cursor_x": int(parts[1]),
        "cursor_y": int(parts[2]),
        "width": int(parts[3]),
        "height": int(parts[4]),
        "dead": parts[5] == "1",
    }


def get_child_procs(pid: int | None) -> list[str]:
    if not pid:
        return []
    r = subprocess.run(["ps", "--ppid", str(pid), "-o", "pid=,pcpu=,cmd="], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    return [ln.strip() for ln in r.stdout.splitlines() if ln.strip()]


def capture_screen(session: str) -> dict:
    plain = tmux_run(["capture-pane", "-t", session, "-p"]).stdout
    ansi = tmux_run(["capture-pane", "-t", session, "-p", "-e"]).stdout
    lines = plain.splitlines()
    non_empty = [ln for ln in lines if ln.strip()]
    sgr_codes = SGR_RE.findall(ansi)
    unique_sgr = sorted(set(sgr_codes))
    # Count non-reset/non-default SGR codes (real colors/bold/inverse)
    rich_sgr = [c for c in sgr_codes if c not in ("\x1b[m", "\x1b[0m", "\x1b[39;49m")]
    meta = get_pane_meta(session)
    return {
        "meta": meta,
        "non_empty_lines": len(non_empty),
        "total_lines": len(lines),
        "sgr_total": len(sgr_codes),
        "sgr_rich_count": len(rich_sgr),
        "sgr_unique_count": len(unique_sgr),
        "sgr_unique_sample": unique_sgr[:20],
        "plain_lines": lines,
    }


def capture_one(
    binary: Path,
    extra_args: list[str],
    cols: int,
    rows: int,
    wait_sec: float,
    keys: list[str],
    inspect: bool,
    tag: str,
) -> dict:
    if not shutil.which("tmux"):
        return {"ok": False, "error": "tmux_not_found"}
    if not (binary.exists() and os.access(binary, os.X_OK)):
        return {"ok": False, "error": "binary_missing"}

    session = f"bm_cap_{tag}_{os.getpid()}"
    tmux_run(["kill-session", "-t", session])

    inspect_el: Path | None = None
    inspect_out: Path | None = None
    cmd_args = [str(binary), "-nw", *extra_args]
    if inspect:
        tf_el = tempfile.NamedTemporaryFile("w", prefix="bm_ins_", suffix=".el", delete=False)
        tf_el.write(INSPECT_ELISP)
        tf_el.close()
        inspect_el = Path(tf_el.name)
        tf_out = tempfile.NamedTemporaryFile("w", prefix="bm_ins_out_", suffix=".sexp", delete=False)
        tf_out.close()
        inspect_out = Path(tf_out.name)
        inspect_out.unlink(missing_ok=True)
        # Schedule inspection on idle timer (0.5s) after interactive startup settles
        eval_str = (
            f'(progn (load "{inspect_el}" nil t) '
            f'(run-with-timer 1.0 nil (lambda () (bm-dbg--dump-state "{inspect_out}"))))'
        )
        cmd_args.extend(["--eval", eval_str])

    shell_cmd = "TERM=xterm-256color " + " ".join(shlex.quote(a) for a in cmd_args)
    t0 = time.monotonic()
    r = tmux_run(["new-session", "-d", "-s", session, "-x", str(cols), "-y", str(rows), shell_cmd])
    if r.returncode != 0:
        return {"ok": False, "error": f"tmux_new_session_failed: {r.stderr.strip()}"}

    first_render_ms = None
    hung_children: list[str] = []
    try:
        deadline = t0 + wait_sec
        while time.monotonic() < deadline:
            sc = capture_screen(session)
            if sc["non_empty_lines"] > 0:
                if first_render_ms is None:
                    first_render_ms = round((time.monotonic() - t0) * 1000.0, 2)
                # Let frame settle 1.2s (and allow inspect timer to fire if enabled)
                if (time.monotonic() - t0) * 1000.0 >= first_render_ms + (1500 if inspect else 600):
                    break
            elif sc["meta"].get("dead"):
                break
            time.sleep(0.1)

        initial_screen = capture_screen(session)
        if initial_screen["non_empty_lines"] == 0:
            hung_children = get_child_procs(initial_screen["meta"].get("pid"))

        key_steps = []
        for k in keys:
            k_trim = k.strip()
            if not k_trim:
                continue
            if k_trim.startswith("TEXT:"):
                tmux_run(["send-keys", "-t", session, "-l", k_trim[5:]])
            else:
                tmux_run(["send-keys", "-t", session, k_trim])
            time.sleep(0.45)
            after = capture_screen(session)
            key_steps.append(
                {
                    "key": k_trim,
                    "cursor": [after["meta"].get("cursor_x"), after["meta"].get("cursor_y")],
                    "dead": after["meta"].get("dead"),
                    "non_empty_lines": after["non_empty_lines"],
                    "last_line": after["plain_lines"][-1] if after["plain_lines"] else "",
                    "mode_line": after["plain_lines"][-2] if len(after["plain_lines"]) >= 2 else "",
                }
            )

        final_screen = capture_screen(session) if keys else initial_screen

        inspect_sexp = None
        if inspect_out is not None and inspect_out.exists():
            inspect_sexp = inspect_out.read_text("utf-8", errors="replace")

        return {
            "ok": first_render_ms is not None,
            "binary": str(binary),
            "first_render_ms": first_render_ms,
            "hung_at_wait_sec": wait_sec if first_render_ms is None else None,
            "hung_children": hung_children,
            "initial_screen": initial_screen,
            "key_steps": key_steps,
            "final_screen": final_screen if keys else None,
            "inspect_sexp": inspect_sexp,
        }
    finally:
        tmux_run(["kill-session", "-t", session])
        if inspect_el:
            inspect_el.unlink(missing_ok=True)
        if inspect_out:
            inspect_out.unlink(missing_ok=True)


def main() -> int:
    ap = argparse.ArgumentParser(description="Capture live -nw screen and VM state (Bloodmacs vs Oracle Emacs 32)")
    ap.add_argument("--bloodmacs", type=Path, default=DEFAULT_BM)
    ap.add_argument("--emacs", type=Path, default=DEFAULT_EMACS)
    ap.add_argument("--only", choices=("both", "bloodmacs", "oracle"), default="both")
    ap.add_argument("--vanilla", action="store_true", help="Pass -Q (skip Doom/user init)")
    ap.add_argument("--cols", type=int, default=120)
    ap.add_argument("--rows", type=int, default=35)
    ap.add_argument("--wait", type=float, default=12.0, help="Max seconds to wait for first render")
    ap.add_argument("--keys", default="", help="Comma-separated tmux keys (use TEXT:abc for literal text)")
    ap.add_argument("--inspect", action="store_true", help="Dump Elisp state (*Messages*, props, overlays, key-bindings)")
    ap.add_argument("--extra-args", default="", help="Extra CLI arguments passed to both editors")
    args = ap.parse_args()

    extra = (["-Q"] if args.vanilla else []) + shlex.split(args.extra_args)
    keys = [k for k in args.keys.split(",") if k.strip()] if args.keys else []

    out: dict = {
        "ok": True,
        "mode": "vanilla" if args.vanilla else "doom",
        "geometry": f"{args.cols}x{args.rows}",
    }
    if args.only in ("both", "oracle"):
        out["oracle_emacs"] = capture_one(args.emacs, extra, args.cols, args.rows, args.wait, keys, args.inspect, "em")
    if args.only in ("both", "bloodmacs"):
        out["bloodmacs"] = capture_one(args.bloodmacs, extra, args.cols, args.rows, args.wait, keys, args.inspect, "bm")

    print(json.dumps(out, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

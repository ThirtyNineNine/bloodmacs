---
name: bloodmacs-orchestrator
description: "Orchestrator playbook (Opus / Gemini) for fanning out Bloodmacs tasks across 3-5 autonomous GLM-5.4 workers (omp --model zai/glm-5.4) in isolated git worktrees, with flock-serialized builds, timeout guards, 3-axis Zero-Trust evaluation (Blood utilization, bench_gate speed, GNU Emacs 32 oracle parity), merge, and strict todo.py closure."
---

# Bloodmacs Orchestrator Playbook (Opus / Gemini -> GLM-5.4 Fleet)

Use this skill when the owner asks you to **batch/parallelize Bloodmacs tasks through GLM-5.4 workers** (including overnight unattended runs) and then audit, merge, verify, and close them cleanly.

---

## 1. Division of Labor (Why Orchestrator + Workers)

- **Orchestrator (Opus / Gemini):** architecture, task decomposition, disjoint file ownership, worktree/runner setup, review of `[glm-5.4]` commits, final integration fixes (the last 5–10% cross-module bugs), `--opt 3 --lto thin` release builds, canonical `.bdmp` dump, Frozen Judge, `bench_gate`, independent review, `todo.py done`, `--no-ff` merge to `main`, and `git push`.
- **Workers (`omp -p --model zai/glm-5.4 --thinking medium --offline`):** high-volume Blood 0.0.22 authoring (new `host_*_ext.blood` modules, large DEFUN batches, per-suite ERT parity fixes) in isolated `git worktree`s. Measured throughput: ~15k LOC across 5 parallel workers in ~2h (~20–22 steps per 5-hour GLM rate-limit window, ~0.006% syntax error rate when reading `bloodmacs-glm-worker`).

---

## 2. Step-by-Step Fleet Launch Recipe

### Step 2.1 — Pre-Flight on Base Branch (MANDATORY)
NEVER fork worker worktrees from a broken tree (otherwise every worker's `blood check` fails on your base error!).
1. Inspect active scope:
   ```sh
   python3 /home/veschin/.gemini/config/skills/rdd/scripts/todo.py --root /home/veschin/work/bloodmacs status
   python3 scripts/defun_diff.py --task NN --list-missing
   python3 scripts/judge.py run --task NN
   ```
2. Run a clean base check and commit checkpoint on your task branch:
   ```sh
   flock /tmp/bloodmacs-build.lock bash -c 'ulimit -s 8192 && BLOOD_JOBS=1 BLOOD_THREADS=1 BLOOD_CPU=native nice -n 19 blood check'
   ```

### Step 2.2 — Partition into 3–5 Strictly Disjoint File Scopes
Hard rules for **0 merge conflicts**:
- **Existing files:** each existing file (`core/runtime/format.blood`, `core/host_os.blood`, `core/host_editor.blood`, etc.) belongs to **AT MOST ONE** worker.
- **New modules (`core/host_*_ext.blood`):** workers creating new modules MUST **NOT** leave edits in `core/host.blood` in their final commits (they may temporarily wire `core/host.blood` to run `blood check`, then MUST `git checkout -- core/host.blood` before committing). The orchestrator wires all new modules into `core/host.blood` in one clean pass after merging!
- **SubrId blocks:** assign non-overlapping `SubrId` ranges to each worker up front (check `core/host.blood` dispatch table and `.agents/skills/bloodmacs-task-loop/SKILL.md` §2).
- **Step sizing (respect GLM speed & 5-hour rate limit):**
  - Target **4–5 workers × 4–5 steps = 20–22 steps** per wave (fits one 5-hour GLM window).
  - Each step = 1 fresh `omp -p` invocation (prevents context bloat), scoped to ~200–1,200 LOC or 1–2 test suites (takes ~3–25 min at `--thinking medium`).
  - Final step of each worker = verify under `flock` (`blood check` + optional `--dev` build & targeted ERT suite), clean temp artifacts, commit fixes.

### Step 2.3 — Create Isolated Worktrees & Detached Runners
Store worktrees, scripts, and logs OUTSIDE the git working tree in `/home/veschin/work/.bloodmacs-glm/`:
```sh
mkdir -p /home/veschin/work/.bloodmacs-glm/logs
for spec in "w1:glm/<branch1>" "w2:glm/<branch2>" "w3:glm/<branch3>" "w4:glm/<branch4>" "w5:glm/<branch5>"; do
  dir="${spec%%:*}"; br="${spec#*:}"
  git worktree remove --force "/home/veschin/work/.bloodmacs-glm/$dir" 2>/dev/null || true
  git branch -D "$br" 2>/dev/null || true
  git worktree add -b "$br" "/home/veschin/work/.bloodmacs-glm/$dir" HEAD
done
```
Each `/home/veschin/work/.bloodmacs-glm/run_wN.sh` MUST follow this exact hardened template:
```bash
#!/usr/bin/env bash
set -u
WT="/home/veschin/work/.bloodmacs-glm/wN"
LOG="/home/veschin/work/.bloodmacs-glm/logs/wN.log"
mkdir -p "$(dirname "$LOG")" "$WT/artifacts/tools"
cp -f /home/veschin/work/bloodmacs/artifacts/tools/bloodmacs.bdmp "$WT/artifacts/tools/bloodmacs.bdmp" 2>/dev/null || true

run_step() {
  local idx="$1"
  local prompt="$2"
  echo "=== [$(date '+%F %T')] wN step $idx/5 START ===" >> "$LOG"
  # 45m hard timeout prevents rare hung omp sessions (0% CPU forever).
  # --tools uses ONLY valid omp built-ins (glob, NOT ls/find!).
  timeout 45m omp -p --model zai/glm-5.4 --thinking medium --offline --no-session \
    --cwd "$WT" \
    --tools read,edit,write,grep,glob,bash \
    "FIRST read .agents/skills/bloodmacs-glm-worker/SKILL.md, .agents/skills/bloodmacs-task-loop/SKILL.md, and .agents/skills/emacs-parity/SKILL.md.
EXCLUSIVE FILES ONLY: <exact file list>.
SUBRID RANGE: <exact range or N/A>.
$prompt" >> "$LOG" 2>&1
  local rc=$?
  echo "=== [$(date '+%F %T')] wN step $idx/5 DONE (rc=$rc) ===" >> "$LOG"
  # If rate-limited (429), parse reset timestamp and sleep until reset + 90s, then retry (up to 3x):
    if tail -n 20 "$LOG" | grep -q 'rate_limit_error'; then
      # Z.ai returns reset timestamps in Beijing time (UTC+8); append +0800 explicitly!
      local reset_ts=$(tail -n 20 "$LOG" | grep -oE 'reset at [0-9-]+ [0-9:]+' | tail -n1 | sed 's/reset at //')
      local wait_s=1800
      if [ -n "$reset_ts" ]; then
        local target=$(date -d "${reset_ts} +0800" +%s 2>/dev/null || echo 0)
        local now=$(date +%s)
        if [ "$target" -gt "$now" ]; then wait_s=$(( target - now + 90 )); fi
      fi
    echo "=== [$(date '+%F %T')] wN RATE-LIMITED (429): sleeping ${wait_s}s until ${reset_ts:-+30m} ===" >> "$LOG"
    sleep "$wait_s"
    return 42
  fi
}
```
Launch **truly detached in independent `systemd --user` cgroups** (survives killing `agy` / `omp` / terminal / quota exhaustion!):
```sh
chmod +x /home/veschin/work/.bloodmacs-glm/run_*.sh
for name in t16 t17b t21a t21b t21c; do
  systemctl --user stop "bloodmacs-glm-${name}.service" 2>/dev/null || true
  systemctl --user reset-failed "bloodmacs-glm-${name}.service" 2>/dev/null || true
  systemd-run --user --unit="bloodmacs-glm-${name}" \
    --description="Bloodmacs GLM-5.4 worker ${name}" \
    --property=KillMode=control-group \
    -p MemoryMax=4G -p MemorySwapMax=0 -p CPUQuota=100% \
    /home/veschin/work/.bloodmacs-glm/run_${name}.sh
done
sleep 6
systemctl --user list-units 'bloodmacs-glm-*' --no-pager
```

---

## 3. Monitoring, Harvest & 3-Axis Zero-Trust Audit

### Step 3.1 — Inspect Progress & Harvest Safely
```sh
ps -ef | grep -E '[r]un_w[1-5]|[o]mp -p --model zai/glm-5\.4' || echo "(none running)"
grep -H '^===' /home/veschin/work/.bloodmacs-glm/logs/w*.log
git log --all --grep='\[glm-5\.4\]' --oneline --decorate
for i in 1 2 3 4 5; do
  echo "--- w$i ---"
  git -C "/home/veschin/work/.bloodmacs-glm/w$i" status --short
done
```
Before merging any worker branch:
1. Kill any hung process (`0% CPU` for > 45m).
2. Delete any untracked test artifacts (`big/`, `emacs`, `artifacts/tools/bloodmacs-dev*`).
3. **Read uncommitted diffs with your own eyes** before deciding whether to commit or discard them (workers interrupted by `429` or `timeout` often leave half-verified logic bugs like shadowed dispatch ranges, missing `found` flags, or missing `ensure_host(mut vm)`).
4. Merge worker branches with `--no-ff` so `[glm-5.4]` commit provenance stays crystal-clear in `git log --grep='\[glm-5\.4\]'`.

### Step 3.2 — Mandatory 3-Axis Evaluation (NEVER Judge Only by Syntax!)
Every harvested wave MUST be judged on all **3 real engineering axes**:

1. **Axis 1 — Blood Utilization & Code Quality:**
   - Zero non-`Copy` struct copies from slices/fields (e.g. `let tbl = vm.host[0].syntax_table`, `let s = vm.strings[i]`).
   - `Vec.with_capacity(...)` before push loops; `@inline(never)` on cold helpers off hot VM/eval paths; 0-alloc `register(mut vm)`; GC rooting in `core/host.blood:gc_mark_host`; zero `TODO`/`stub` fakes.
   - `ulimit -s 8192 && BLOOD_JOBS=1 BLOOD_THREADS=1 BLOOD_CPU=native nice -n 19 blood lint` clean.
2. **Axis 2 — Real Execution Speed & Memory (`NFR-03`):**
   - Sequential release build (`--opt 3 --lto thin`) + canonical `bloodmacs.bdmp` (`<= 20 MiB`, cold start `<= 20 ms`).
   - Rebuild & run `artifacts/tools/bench_gate` (`< 1.0x` vs byte-compiled Emacs 32, `RSS <= C`) AND `./artifacts/tools/bench_gate --planted-slow` (MUST exit `2`).
3. **Axis 3 — Real GNU Emacs 32.0.50 Oracle Parity:**
   - `python3 scripts/judge.py verify-freeze` PASS.
   - `python3 scripts/judge.py run --task NN --strict` EXIT `0` (`100%` DEFUNs, `0 unexpected` across every unmodified `emacs/test/src/*-tests.el` in scope).
   - Regression check on previously closed tasks (`judge.py run --task 14 --strict`, `blood test core`).

### Step 3.3 — Finish, Review, Close & Clean Up
1. Orchestrator fixes the remaining cross-module integration gaps revealed by Axes 1–3.
2. Complete strict `todo.py` closure (update `tasks/NN-*.md`, 2 distinct `clean:` passes, fresh independent 6-point Zero-Trust review, `todo.py review NN "accept: ..."`, `todo.py done NN`, `--no-ff` merge to `main`, `git push origin main`).
3. Remove merged worktrees & branches so `/home/veschin/work/.bloodmacs-glm/` never accumulates stale copies:
   ```sh
   git worktree remove /home/veschin/work/.bloodmacs-glm/wN && git branch -d glm/<branchN>
   ```

---

## 4. Generalized Failure Classes & Hard Defenses (NEVER Repeat)

Every failure class below was observed live during multi-worker GLM-5.4 runs and MUST be prevented systematically across every wave:

| # | Generalized Failure Class | How It Fails in Practice | Mandatory Orchestrator Defense |
|---|---|---|---|
| **O1** | **Poisoned Base Commit** | A dead/uncalled function passes `blood build cli.main` (tree-shaken) but fails `blood check` in ALL 5 worker worktrees. | ALWAYS run full workspace `blood check` (= `ok: check`) on base commit BEFORE creating worktrees. |
| **O2** | **Invalid CLI / Tool Flags** | Passing unavailable tool names (`ls`, `find`) exits all workers in 5s with code 2, wasting the whole overnight window. | Use ONLY verified `--tools read,edit,write,grep,glob,bash` + `--offline --no-session`, wait 6s, and verify `Working...` in every log before leaving. |
| **O3** | **Hung Worker / Infinite Loop** | One worker step or buggy Elisp loop hangs at 0% CPU for 10+ hours, blocking all subsequent steps in that runner. | ALWAYS wrap every step in `timeout 45m omp ...` and instruct workers to wrap every test run in `timeout 15s`. |
| **O4** | **Rate-Limit Cascade (`429`)** | Once the 5-hour GLM quota hits `429 code 1308`, remaining steps fire in 12s and fail/burn cleanly without doing work, leaving half-finished WIP. | Detect `rate_limit_error` after each step and pause/exit cleanly (or sleep until the reset timestamp), never marking skipped steps done. |
| **O5** | **Blind WIP Harvest** | Uncommitted edits left by an interrupted step (`429` / `timeout` / OOM) routinely contain uncompiled bugs (shadowed `sid` dispatch, missing `ensure_host`, `HeapError` returned as `Control`, broken upsert flags). | NEVER commit or merge uncommitted WIP blindly. Either line-review every hunk + run `blood check`, or discard WIP and re-run the step cleanly. |
| **O6** | **Sandbox OOM Bypass** | Inside restricted worker shells (e.g. 384 MiB cap), full `blood check` fails with `arena_out_of_memory`, so workers skip compilation checks. | Let workers run targeted `blood check <file>` when workspace check OOMs, and NEVER skip full workspace `blood check` + `--opt 3 --lto thin` build on the host orchestrator side. |
| **O7** | **Infrastructure Shim Removal Regression** | Removing a shortcut shim (e.g. `ERT_BOOTSTRAP` -> real `ert.el`) exposes hidden hangs/bugs in shared Elisp utilities (`pp`, `find-func`, `load`) on **failing** tests, turning previously passing suites into `TIMEOUT 8.0s` regressions! | Always run BOTH the active task judge AND previous closed task judges (`judge.py run --task 14 --strict`), AND test a deliberately failing ERT case to verify error/backtrace formatting never hangs. |
| **O8** | **Syntax-Only Evaluation Illusion** | `0` Rust-isms and `ok: check` do NOT prove speed, Blood utilization, or oracle parity (a worker can still clone `SyntaxTable`, add overhead to hot loops, or break `loadup.el` with a narrow arg type). | ALWAYS evaluate every harvested wave on all **3 axes**: (1) Blood utilization & `blood lint`, (2) release `--opt 3` + `bench_gate < 1.0x` + `--planted-slow` exit 2, (3) Frozen Judge `--strict` + regression tasks. |
| **O9** | **Worktree Garbage & Secret/Host Leaks** | Workers leave untracked scratch dirs (`big/`, `emacs`, `bloodmacs-dev*`) or accidentally stage `core/host.blood` during temp checks. | Audit `git status --short` in every worktree before harvest, delete temp binaries/dirs, and verify disjoint file lists before `git merge --no-ff`. |
| **O10** | **Unbounded RAM/CPU on the Owner's Desktop** | A `timeout`-only test run of a buggy suite (`fileio-tests.el` on the Task 17 harvest) allocated **18 GB RAM in <60 s** while the owner was using the machine; `nice`/`timeout` do not cap memory. | EVERY `bloodmacs`/`judge.py`/`bench_gate`/ERT run (orchestrator AND workers) goes through a cgroup cap: `systemd-run --user --scope --quiet -p MemoryMax=1G -p MemorySwapMax=0 -p CPUQuota=25% nice -n 19 timeout 40 <cmd>` (exit `137` = cap hit = memory bug to fix, never raise the cap blindly). Worker `run_*.sh` services also get `-p MemoryMax=4G -p CPUQuota=100%`. |

# bloodmacs — Workspace Index

1. Read [TZ.md](TZ.md) (`FR-01..12`, `NFR-01..10`), [AGENTS.md](AGENTS.md), [TODO.md](TODO.md) (55 atomic tasks across Core -> Sterile Core 100% -> TUI -> UI with mandatory `RETRO` and `WAVE-EXIT` gates), and `docs/contracts/`.
2. Verify tracker and frozen judge state (must exit 0):
   ```sh
   python3 /home/veschin/.gemini/config/skills/rdd/scripts/todo.py --root /home/veschin/work/bloodmacs validate
   python3 /home/veschin/.gemini/config/skills/rdd/scripts/todo.py --root /home/veschin/work/bloodmacs audit-links
   python3 scripts/judge.py verify-freeze
   python3 /home/veschin/.gemini/config/skills/rdd/scripts/todo.py --root /home/veschin/work/bloodmacs next
   ```
3. **Fast two-tier build workflow (`NFR-08`):**
   - Inner dev loop (`~2s` incremental): `ulimit -s 8192 && BLOOD_JOBS=1 BLOOD_THREADS=1 BLOOD_CPU=native nice -n 19 blood build cli.main --dev -o artifacts/tools/bloodmacs-dev` + targeted ERT suite (`< 0.3s`).
   - Release gate build (strictly one build at a time, never parallel builds across agents): `ulimit -s 8192 && BLOOD_JOBS=4 BLOOD_THREADS=4 BLOOD_CPU=native nice -n 19 blood build cli.main --opt 3 --lto thin -o artifacts/tools/bloodmacs`.
4. **Zero-Trust Policy:** every file/module must cite a `TZ.md` requirement, wire live `subr` primitives into `./artifacts/tools/bloodmacs`, and pass real oracle verification (`./scripts/parity_report.sh`, `scripts/judge.py`). No `compat/` shims, no `.el` rewrites in Blood, and **English-only** repository artifacts.
5. Read-only oracle (`emacs/`, `emacs/test/`, `artifacts/oracle/`, external packages, Doom Emacs) is never modified.
6. Global skills: `/home/veschin/.gemini/config/skills/rdd/SKILL.md`, `/home/veschin/.gemini/config/skills/blood-lang/SKILL.md`, `.agents/skills/bloodmacs-task-loop/SKILL.md`.

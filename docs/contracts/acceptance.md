# Contract: acceptance, evidence and retirement

- Full parity: emacs/test, test/src, third-party packages, Doom, platform scenarios; skips match the oracle.
- Every task has a reproducible scenario and evidence: `command | observed result | limits`.
- Two consecutive clean passes and an accepted independent review after the last change.
- A RETRO retrospective is mandatory after every pair of tasks: re-run, code review, profiles, defect fixes.
- The build is reproducible offline; three builds yield identical hashes; installation is verified in a clean environment.
- Migration from GNU Emacs/Doom preserves data and has a working rollback; GNU Emacs retirement occurs only after a clean audit.
- Real User Judge (frozen at Wave 0 / `G65`): interactive parity is enforced via `.agents/skills/bloodmacs-debug/scripts/tui-smoke-suite.py` (dual-oracle: GNU Emacs 32.0.50 for Vanilla 9/9, `/usr/bin/emacs` 31.1 for Doom 15/15; `--oracle-strict` exit 0; `--planted-bad` exit 2 rejecting 0/3 Vanilla + 0/8 Doom) and end-to-end allocation/latency parity via `.agents/skills/bloodmacs-profile/scripts/profile-workflow.py`.

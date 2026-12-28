# Contract: acceptance, evidence and retirement

- Full parity: emacs/test, test/src, third-party packages, Doom, platform scenarios; skips match the oracle.
- Every task has a reproducible scenario and evidence: `command | observed result | limits`.
- Two consecutive clean passes and an accepted independent review after the last change.
- A RETRO retrospective is mandatory after every pair of tasks: re-run, code review, profiles, defect fixes.
- The build is reproducible offline; three builds yield identical hashes; installation is verified in a clean environment.
- Migration from GNU Emacs/Doom preserves data and has a working rollback; GNU Emacs retirement occurs only after a clean audit.

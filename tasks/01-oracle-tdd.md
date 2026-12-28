---
id: "01"
title: "Oracle, TDD corpus, 1:1 testbed, and build scaffold"
priority: "P0"
status: done
depends_on: []
gate_out: "G01"
tz: ["NFR-01", "NFR-06", "NFR-07", "NFR-08", "NFR-10"]
scenarios: ["scenarios/01-oracle-tdd.feature"]
contracts: ["docs/contracts/oracle.md", "docs/contracts/acceptance.md"]
files: ["scripts/oracle", "artifacts/baseline", "workspace.blood", "package.blood", "package.lock", "Makefile"]
---

## Outcome

Working 1:1 testbed: built GNU Emacs 32.0.50 from commit 6e3df2a4b3e, frozen `emacs/test`, reproducible Blood 0.0.22 scaffold, and baseline of all metrics. No task starts without G01.

## Analysis

Source of truth: `emacs/configure.ac` (32.0.50), git HEAD `6e3df2a4b3e`, `emacs/test` (709 `.el`, 6,914 ERT, `test/src`), `emacs/lisp/loadup.el`.
Risk: mismatching the oracle binary or test corpus invalidates all downstream comparisons; network access and floating versions are prohibited.

## Subtasks

- Bad path: oracle is not built from commit 6e3df2a4b3e or version is not 32.0.50; then the gate rejects the oracle; invariant: the binary and test tree hashes match the pinned record.
- Bad path: an existing file in `emacs/test` is modified, deleted, or reformatted; then the TDD corpus gate fails; invariant: corpus additions live only in new files outside the frozen tree.
- Bad path: a build or test requires downloading from the network; then the build fails before producing artifacts; invariant: only local dependencies and Blood 0.0.22 are used.
- Bad path: two builds from the same inputs yield different hashes; then the reproducibility gate fails; invariant: artifacts are bit-for-bit reproducible.
- Bad path: the oracle baseline is empty or golden output is missing; then P0 tasks do not open; invariant: all P0..P3 tasks reference a single pinned testbed.
- Bad path: the runner exits 0 when a test fails or is skipped; then the test validation gate fails; invariant: exit code and ERT/assertion counts match the raw run.
- Happy path: the oracle and corpus are frozen, the baseline is recorded, and the Blood build/test scaffold works offline.
- Implementation: Blood 0.0.22 workspace/package, lock file, oracle/baseline scripts, hashes, and golden samples; zero modifications to `emacs/`.

## Exit gate

G01: the testbed is reproducible, all hashes and baselines are recorded, `validate` and the smoke ERT run are green, and artifacts are signed in the ledger.

## Verification evidence


- make check && make test && make g01 | 47/47 Blood tests passed; g01 rc 0: verify ok 32.0.50 commit 6e3df2a4b3e9156cd738b64e08fc28116071f42c oracle sha256 69ebac7f651ad6a531c0cdb5b4fd8245b9849fd18aef2f0cb4205c0994e1d171 corpus 382c75548b6250c3d738e8de253ec046c7fde8afc71daf4174b49ce89c0dfba3 1562 files; ERT smoke ran 27 expected 27 unexpected 0; tool and repro-a repro-b offline all sha256 3da3a791b75db25d97486e784d62254c5c2b9212bfa3049e46e7695f115802c9; baseline byte-stable | 8GB host single thread, g01 about 27s, offline unshare -rn no network, emacs git status clean and emacs/test frozen

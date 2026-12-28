# Contract: oracle and TDD corpus

- Oracle: GNU Emacs 32.0.50, commit 6e3df2a4b3e, sources in `emacs/`.
- Corpus: `emacs/test/` (709 `.el`, 6914 ERT, `test/src/`), frozen in content; existing files are never edited.
- Every run records the command, binary/test-tree hashes, stdout/stderr, exit code, duration, and peak memory.
- A bad-path test must fail on a deliberately wrong implementation before the fix.
- A new scenario is added only as a new file in `scenarios/` or a new test; the baseline is never weakened.
- Differential run of Blood against the oracle: identical inputs, environment, locale, files, and temporary directories.

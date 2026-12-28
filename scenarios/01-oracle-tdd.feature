# src: emacs/configure.ac; emacs/test/; emacs/lisp/loadup.el
# tests: emacs/test/ (709 .el, 6914 ERT); emacs/test/src/; emacs/test/lib-src/
Feature: P0-01 Oracle, TDD Corpus, 1:1 Harness, and Build Skeleton
  @bad @P0
  Scenario: Oracle is not built from the pinned tree
    Given emacs/ sources pinned at commit 6e3df2a4b3e
    When the binary is built from a different commit or the version is not 32.0.50
    Then the gate rejects the oracle
    And invariant: the binary and test tree hashes match the pinned record
  @bad @P0
  Scenario: Test corpus has been modified
    Given the frozen emacs/test snapshot
    When any existing test is modified, deleted, or reformatted
    Then the TDD corpus gate fails
    And invariant: corpus additions are allowed only as new files outside the frozen tree
  @bad @P0
  Scenario: Build requires network access
    Given a clean environment with networking disabled
    When a build or test is executed
    Then the build fails before producing artifacts
    And invariant: only local pinned dependencies and Blood 0.0.22 are used
  @bad @P0
  Scenario: Two builds produce different results
    Given identical inputs and environment
    When the build is run twice
    Then the artifact hashes differ and the gate fails
    And invariant: bit-for-bit reproducible build artifacts
  @bad @P0
  Scenario: Oracle baseline is not recorded
    Given the reference GNU Emacs 32.0.50 binary
    When golden outputs, corpus hash, or performance baseline are missing
    Then P0 tasks cannot be opened
    And invariant: all tasks reference a single pinned harness
  @bad @P0
  Scenario: Runner hides a test failure
    Given a deliberately failing ERT test
    When the runner returns exit code 0 or underreports the assertion count
    Then the test runner gate fails
    And invariant: exit code and ERT/assertion counts match the raw run
  @happy @P0
  Scenario: 1:1 harness and build skeleton are ready
    Given GNU Emacs 32.0.50 and the frozen emacs/test corpus
    When the oracle baseline and offline blood build/test are run
    Then hashes, full test run, golden samples, and baseline metrics are recorded
    And all 42 tasks have access to the oracle and test corpus

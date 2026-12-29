---
name: bloodmacs-vector-author
description: "Use when the project owner wants to create, revise, or freeze a Bloodmacs P4+ design vector base contract (CONTRACT.md) for Inspector, Mutator, Generator, Lens, AI-Native, Language Pack, or a new architectural layer."
---

# Bloodmacs Vector Author Skill (Owner Base Contract Design)

**HARD GATE: Never open a design vector to contributors until `python3 .agents/skills/bloodmacs-vector-author/scripts/check_vector_contract.py docs/design/vectors/<vector>/CONTRACT.md` exits `0`. Keep every contract strictly tech-agnostic (zero Emacs/Blood implementation internals) and bounded by explicit resource floors.**

Script path (run from repo root):
`python3 .agents/skills/bloodmacs-vector-author/scripts/check_vector_contract.py docs/design/vectors/<vector>/CONTRACT.md`

## Current state

| Date | Scope |
|---|---|
| 2026-12-29 | Added Vector 6 `language-pack` (`CONTRACT.md`, `flamegraph` lens, Editor-DBMS dual-consumer Human/AI contract) and synced `language-pack` slug enforcement in `check_vector_contract.py`. |
| 2026-12-29 | Added canonical `docs/design/domains/` path check and 1:1 `backlog/` slug sync enforcement in `check_vector_contract.py` (6 planted defects). |

## Mandatory 6-Step Vector Design Loop

Follow this sequence whenever launching a new vector or absorbing `[CONTRACT-GAP-NN]` findings from contributor PRs.

### Step 1 — Define Pure Abstraction Boundary & Wave Status
1. State the vector's single responsibility in one sentence (e.g., `Inspector = Read-Only access + technology QoL`; `Mutator = write sidecar + ordered history`; `Generator = deterministic synthesis`; `Lens = reusable streaming projection + persistent fork`; `Language Pack = first-class programming-language Editor-DBMS citizen unifying static X-Ray, RAM forks, and live runtimes`).
2. Declare metadata headers at the top of `docs/design/vectors/<vector>/CONTRACT.md`:
   - `**Vector:** <slug>`
   - `**Wave:** Wave 1 | Wave 2`
   - `**Status:** Active | Preview`
   - `**Reusability:** Technology-Specific | Inspector-Specific | Domain-Aware | Reusable Across Domains`
3. Explicitly list **Out of Scope / Deferred** items so contributors never wander into other layers or future waves.
4. **Completion criterion:** abstraction boundary has zero overlap with sibling vectors.

### Step 2 — Lock Canonical Lifecycle & System Interfaces
1. Draw the ordered black-box lifecycle (e.g., `Connect -> Introspect Meta -> Sample/Profile -> Pushdown Query -> Delta Track -> Disconnect`).
2. Name the exact handoff boundaries with **Supervisor** and sibling vectors (what enters this abstraction, what leaves it, and what it must NEVER know about).
3. **Completion criterion:** every boundary names an observable input/output contract without implementation jargon.

### Step 3 — Define Capability Slots (`CAP-01`..`CAP-NN`)
1. Enumerate **`>= 4` numbered capability slots** (`### CAP-01: ...` or `- **CAP-01:** ...`) covering 100% native technology/format coverage plus Bloodmacs's signature QoL multipliers.
2. Each slot defines what a contributor domain spec MUST map (`Supported`, `Partial`, or `Not Applicable` with rationale).
3. **Completion criterion:** every `CAP-NN` has a clear, testable meaning independent of any single vendor product.

### Step 4 — Lock Hard Invariants (`INV-01`..`INV-NN`) & Resource Floor
1. Define **`>= 4` non-negotiable laws** (`INV-01`, `INV-02`, ...). Every contributor's `scenarios.feature` will be machine-checked to prove **100% `@INV-NN` coverage**.
2. Define a dedicated **`## Resource Floor`** section with concrete bounded-resource expectations (`O(viewport)` browsing, bounded RAM sampling, zero UI blocking, explicit ceiling behavior).
3. **Completion criterion:** every `INV-NN` can be falsified by a concrete Gherkin `@bad`/`@scale`/`@security` scenario.

### Step 5 — Seed Domain Backlog & Open Research Gaps
1. Populate **`## Domain Bounty Queue`** with `>= 4` concrete contributor-ready domains whose slugs match `docs/design/backlog/<slug>/` (or `docs/design/domains/<slug>/`) 1:1, and point submissions strictly to `docs/design/domains/<slug>/` (never stale `docs/design/proposals/`).
2. Populate **`## Open Contract Questions`** with any honest unresolved `[GAP-NN]` items where contributors should do comparative research rather than guess.
3. For an `Active` vector, ensure at least one golden reference example exists or is linked before announcing the vector publicly.

### Step 6 — Validate & Freeze
1. Run `python3 .agents/skills/bloodmacs-vector-author/scripts/check_vector_contract.py docs/design/vectors/<vector>/CONTRACT.md` until exit code is `0`.
2. Ensure matching general specs (`docs/design/common/general_<vector>_{base,qol}.yaml`) and `docs/design/lenses.yaml` pass `python3 .agents/skills/bloodmacs-design-contribute/scripts/check_design_spec.py --check-general`.
3. When evolving an existing contract after accepting contributor `[CONTRACT-GAP-NN]` findings, re-run `check_design_spec.py --self-test` to catch any breaking invariant or `CAP-NN` drift.

## Failure modes

| Symptom | Cause | Fix |
|---|---|---|
| Contributors produce chaotic, incompatible PRs | `CAP-NN` slots are vague prose instead of explicit numbered slots | Rewrite each `CAP-NN` with a concrete capability contract |
| `INV-NN` cannot be tested in Gherkin | Invariant uses subjective words ("fast", "clean", "best") | Rewrite as a falsifiable binary or bounded-resource law |
| Layer boundary bleeds into another vector | e.g., visual themes placed inside `lens`, or business aliases inside `inspector` | Move misplaced item to `Out of Scope / Deferred` or its proper layer |
| `TECH_AGNOSTIC` failure | Emacs (`Elisp`, `C-x`, `gap-buffer`) or Blood (`pkg/ui`, `needs {`) leaked into `CONTRACT.md` | Express in pure black-box behavioral terms |

## Session mistakes

(none yet)

## Scripts

| Script | Purpose |
|---|---|
| `.agents/skills/bloodmacs-vector-author/scripts/check_vector_contract.py` | Validates one or all (`--all`) Vector Base Contracts (`CONTRACT.md`) plus `--self-test` calibration. Exit `0` pass, `2` contract error, `1` usage error. |

Self-check before yielding: `CONTRACT.md` has valid headers (`Vector`, `Wave`, `Status`, `Reusability`), canonical lifecycle, `>= 4` `CAP-NN` slots, `>= 4` falsifiable `INV-NN` laws, explicit `## Resource Floor`, `## Out of Scope`, `>= 4` domain bounties, zero Emacs/Blood leakage, and `check_vector_contract.py` exited `0`.

---
name: bloodmacs-design-contribute
description: "Use when designing or reviewing a Bloodmacs Track A analytical domain proposal under an active vector (Inspector, Mutator, Generator, or Lens), researching competitors and their failures, writing strict use cases with DoD, or generating exhaustive Gherkin 3 specs."
---

# Bloodmacs Design Contributor Skill (Analytical Domain Specs)

**HARD GATE: Always read the target Vector `CONTRACT.md`, `docs/design/common/general_<vector>_{base,qol}.yaml`, `docs/design/lenses.yaml`, and `docs/design/common/generic-failures.feature` FIRST. Never ship a bundle until `python3 .agents/skills/bloodmacs-design-contribute/scripts/check_design_spec.py <bundle-dir>` exits `0`. Zero code, zero Emacs/Blood internals, zero prose `corner_cases` in YAML (use `gherkin_refs`).**

Script path (run from repo root):
`python3 .agents/skills/bloodmacs-design-contribute/scripts/check_design_spec.py docs/design/domains/<technology>`

## Current state

| Date | Scope |
|---|---|
| 2026-12-28 | Track A contributor skill for analytical domain bundles (`base_<vector>.yaml`, `qol_<vector>.yaml`, `use-cases.md`, `competitors.md`, `scenarios.feature`) extending `docs/design/common/general_*_{base,qol}.yaml`. |

## Mandatory 6-Step Analytical Design Algorithm

Pure systems/product analysis — **zero Emacs/Blood implementation internals**. Execute all 6 steps in order.

### Step 1 — Claim Backlog Slot & Load Foundations
1. Pick an open empty file from `docs/design/backlog/` (`find docs/design/backlog -type f -empty | sort`).
2. Read:
   - `docs/design/vectors/<vector>/CONTRACT.md` (must have `**Status:** Active`),
   - `docs/design/common/general_<vector>_base.yaml` and `general_<vector>_qol.yaml`,
   - `docs/design/lenses.yaml` (all valid lens IDs + `required_input_contract`),
   - `docs/design/common/generic-failures.feature` (reusable `@GEN-*` scenarios).
3. Target folder: `docs/design/domains/<technology>/` (reference: `docs/design/domains/postgresql/`).

### Step 2 — Author Atomic `base_<vector>.yaml` & `qol_<vector>.yaml`
1. Set `extends: common/general_<vector>_base.yaml` (and `general_<vector>_qol.yaml` + `base_ref: base_<vector>.yaml` for QoL).
2. Enumerate **100% atomic native capabilities** in `base_<vector>.yaml` (`1.1`, `1.2`, `2.1`, `2.2`, ...) and **multi-role QoL superpowers** in `qol_<vector>.yaml` (`Q1.1`, `Q2.1`, ...).
3. Every capability MUST contain: `id`, `group`, `title`, `roles`, `contract_cap` (`CAP-NN`), `lenses` (strictly from `lenses.yaml`; every structured Inspector item MUST include `[json, yaml]`), concrete `native_example` (real SQL/API/CLI/protocol), concrete `output_example` (including `meta.lens_bindings` when targeting analytical/graph/pie lenses so lenses remain domain-blind), `safety_limits`, and `gherkin_refs`.
4. **Never write prose `corner_cases:` in YAML.** Express every corner case in Gherkin and link via `gherkin_refs`: `common/generic-failures.feature#<GEN-ID>`, `scenarios.feature#<LOCAL-TAG>`, `self#<ID>`, `base_<vector>.yaml#<ID>`, or `common/general_*.yaml#<ID>`.

### Step 3 — Competitor Failure Research (`competitors.md`)
1. Audit **`>= 3` real tools** in this domain (`### Competitor N: <Name>`).
2. Each competitor MUST have `**Category:**`, `**Strengths:**`, `**Problems:**` (`>= 2` concrete reproducible failure modes, `>= 25` chars each), `**Bloodmacs Delta:**`, and at least one evidence tag (`[OBSERVED]`, `[DOCS]`, `[COMMUNITY]`, or `[ASSUMPTION]`).
3. Include a **Comparative Matrix** markdown table with `>= 3` competitor rows.

### Step 4 — Contract Mapping, Use Cases & Binary DoD (`use-cases.md`)
1. Include `**Vector:** <vector>` and `## Scope`, `## Non-Goals`, `## Actors`, `## Contract Mapping` (100% `CAP-NN` + `INV-NN`), `## Use Cases`, `## Assumptions`, `## Contract Gaps`.
2. Write **`>= 3` use cases** (`### UC-01: ...`) covering primary daily users (**Developers** and **Data Analysts**) as deeply as DevOps/DBA/Architect/ETL, each with `Actor`, `Trigger`, `Preconditions`, `Observable Outcome`, `Failure & Recovery`, and `>= 3` binary verifiable `Definition of Done` items (zero subjective words: `fast`, `intuitive`, `seamless`, `cleanly`, `properly`).
3. **Zero unresolved domain `[GAP-NN]` questions:** resolve technology/domain questions via research and expertise (validator rejects `[GAP-NN]`). Escalate ONLY genuine platform-level conflicts with `CONTRACT.md` as `[CONTRACT-GAP-NN]`.

### Step 5 — Exhaustive Gherkin 3 (`scenarios.feature`)
1. Author one English `Feature:` with **`>= 25` expanded cases** across **`>= 15` distinct `Scenario` / `Scenario Outline` blocks**.
2. Tag every scenario with dimension tags (`@happy >= 3`, `@bad >= 6` AND **`@bad >= 2 * @happy`**, `@edge >= 4`, `@recovery >= 3`, `@scale >= 2`, `@security`/`@isolation >= 2`), `@UC-NN` (`>= 2`/UC), `@INV-NN` (100% contract invariants), and a unique scenario ID tag (`@<TECH>-<AREA>-NN`) referenced from YAML `gherkin_refs`.
3. Every `@bad` scenario MUST assert BOTH visible refusal/error AND preserved state (`>= 2` `Then`/`And` lines).

### Step 6 — Hard Gate & Backlog Closure
1. Run `python3 .agents/skills/bloodmacs-design-contribute/scripts/check_design_spec.py docs/design/domains/<technology>` until exit code is `0`.
2. Delete the closed empty file(s) from `docs/design/backlog/` in the same PR and present checker output + `[CONTRACT-GAP-NN]` items for maintainer triage.

## Failure modes

| Symptom | Cause | Fix |
|---|---|---|
| `UNKNOWN_LENS` / `MISSING_MANDATORY_LENS` | Lens not in `lenses.yaml` or structured Inspector missing `json`/`yaml` | Use valid IDs from `docs/design/lenses.yaml` and include `json` + `yaml` |
| `BROKEN_GHERKIN_REF` / `BROKEN_EXTENDS` | Typo in `gherkin_refs` or `extends` target | Match exact `@TAG` in `scenarios.feature`/`generic-failures.feature` or `id:` in YAML |
| `YAML_PROSE_CORNER_CASES` | Prose `corner_cases:` block added inside YAML | Move corner cases into `scenarios.feature` and link via `gherkin_refs` |
| `CAP_UNMAPPED` / `INV_UNCOVERED` | Ignored `CONTRACT.md` slot or invariant | Map 100% `CAP-NN` in `use-cases.md` and tag 100% `@INV-NN` in `scenarios.feature` |
| `TECH_AGNOSTIC` / `VAGUE_DOD` | Emacs/Blood leakage or subjective DoD terms | Rewrite in pure black-box behavioral and binary verifiable terms |

## Session mistakes

(none yet)

## Scripts

| Script | Purpose |
|---|---|
| `.agents/skills/bloodmacs-design-contribute/scripts/check_design_spec.py` | Full deterministic validator for Track A bundles + `general_*` layer (`--check-general`, `--json`, `--self-test`). Exit `0` pass, `2` errors, `1` usage. |

Self-check before yielding: all 5 bundle files exist under `docs/design/domains/<technology>/`, YAML extends `common/general_*`, 100% `lenses.yaml` & `gherkin_refs` valid, `[json, yaml]` present on structured Inspector items, 100% `CAP-NN`/`@INV-NN`/`@UC-NN` covered, `>= 25` expanded Gherkin cases, closed empty slot removed from `docs/design/backlog/`, and `check_design_spec.py` exited `0`.

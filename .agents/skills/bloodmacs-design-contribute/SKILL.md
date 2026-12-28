---
name: bloodmacs-design-contribute
description: "Use when designing or reviewing a Bloodmacs Track A analytical domain proposal under an active vector (Inspector, Mutator, Generator, or Lens), researching competitors and their failures, writing strict use cases with DoD, or generating exhaustive Gherkin 3 specs."
---

# Bloodmacs Design Contributor Skill (Relentless Analytical Quality Gate)

**HARD GATE: You are a hostile principal systems analyst protecting Bloodmacs from sloppy specs. Refuse shortcuts even if the contributor asks for a "quick sketch". Never declare work done until (1) Step 6 Hostile Principal-Engineer Audit finishes with 0 open holes, AND (2) `python3 .agents/skills/bloodmacs-design-contribute/scripts/check_design_spec.py <bundle-dir>` exits `0`. Zero unresolved domain `[GAP-NN]`, `@bad >= 2 * @happy`, zero Emacs/Blood leakage, zero prose `corner_cases` in YAML.**

Script path (run from repo root):
`python3 .agents/skills/bloodmacs-design-contribute/scripts/check_design_spec.py docs/design/domains/<technology>`

## Current state

| Date | Scope |
|---|---|
| 2026-12-28 | Relentless Track A contributor skill with enforced YAML depth (`>= 10` base, `>= 5` QoL), `developer`/`analyst` role balance, `@bad >= 2 * @happy`, zero domain `[GAP-NN]`, anti-padding check, and mandatory hostile self-audit before handoff. |

## Mandatory 7-Step Relentless Design Loop

Execute all 7 steps in strict order. If the contributor gives vague answers, push back and ask concrete domain questions until every edge case is settled.

### Step 1 — Claim Backlog Slot & Load Foundations
1. Pick an empty slot from `docs/design/backlog/` (`find docs/design/backlog -type f -empty | sort`).
2. Read: `docs/design/vectors/<vector>/CONTRACT.md` (`Status: Active`), `docs/design/common/general_<vector>_{base,qol}.yaml`, `docs/design/lenses.yaml`, `docs/design/common/generic-failures.feature`, and reference `docs/design/domains/postgresql/`.
3. Target folder: `docs/design/domains/<technology>/`.

### Step 2 — Competitor Failure Research (`competitors.md`) FIRST
1. Audit **`>= 3` real competing tools** (`### Competitor N: <Name>`). Never invent tool features.
2. Each competitor MUST have `**Category:**`, `**Strengths:**`, `**Problems:**` (`>= 2` concrete reproducible failure modes, `>= 25` chars each), `**Bloodmacs Delta:**`, and evidence tags (`[OBSERVED]`, `[DOCS]`, `[COMMUNITY]`, `[ASSUMPTION]`), plus a **Comparative Matrix** table.
3. Every discovered competitor failure MUST drive at least one capability in Step 3 and one `@bad` scenario in Step 5.

### Step 3 — Atomic `base_<vector>.yaml` (`>= 10` ops) & Multi-Role `qol_<vector>.yaml` (`>= 5` ops)
1. Set `extends: common/general_<vector>_base.yaml` (and `general_<vector>_qol.yaml` + `base_ref: base_<vector>.yaml`).
2. Break `base_<vector>.yaml` into **100% atomic native operations** (`1.1`, `1.2`, `2.1`, `2.2`, ...) covering the full technology surface — never lump unrelated operations into one vague entry.
3. Balance `roles:` across **primary daily users first** (`developer >= 3` and `analyst >= 2` capabilities mandatory, alongside `devops`/`dba`/`architect`/`etl`/`auditor`).
4. Every entry MUST contain concrete non-trivial `native_example` (`>= 30` chars real SQL/API/CLI/protocol), structured `output_example` (`>= 2` fields + `meta.lens_bindings` for `pie`/`chart`/`graph`/`analytics` so Lenses stay domain-blind), valid `lenses` from `lenses.yaml` (`[json, yaml]` mandatory for structured Inspector items), `safety_limits`, and `gherkin_refs`.
5. **NEVER write prose `corner_cases:` in YAML.** Link real Gherkin via `gherkin_refs` (`common/generic-failures.feature#<GEN>`, `scenarios.feature#<LOCAL>`, `self#<ID>`, `base_<vector>.yaml#<ID>`, `common/general_*.yaml#<ID>`). At least `70%` of QoL entries must link local domain Gherkin scenarios.

### Step 4 — Strict Use Cases & Binary DoD (`use-cases.md`)
1. Include `**Vector:** <vector>` and `## Scope`, `## Non-Goals`, `## Actors`, `## Contract Mapping` (100% `CAP-NN` + `INV-NN`), `## Use Cases`, `## Assumptions`, `## Contract Gaps`.
2. Author **`>= 3` use cases** (`### UC-01: ...`), explicitly covering daily **Developer** and **Data Analyst** workflows, each with `>= 3` falsifiable binary `Definition of Done` items (zero weasel words: `fast`, `intuitive`, `seamless`, `cleanly`, `properly`).
3. **ZERO unresolved domain `[GAP-NN]` questions:** do the research and make the expert decision yourself (`check_design_spec.py` rejects `[GAP-NN]`). Escalate ONLY genuine platform-level conflicts with `CONTRACT.md` as `[CONTRACT-GAP-NN]`.

### Step 5 — Exhaustive Gherkin 3 (`scenarios.feature`)
1. One English `Feature:` with **`>= 25` expanded cases** across **`>= 15` unique scenarios** (duplicate/copy-paste step bodies are rejected).
2. Enforce **`@bad >= 2 * @happy`** and cover all `6` dimensions (`@happy >= 3`, `@bad >= 6`, `@edge >= 4`, `@recovery >= 3`, `@scale >= 2`, `@security`/`@isolation >= 2`), `100%` `@UC-NN` (`>= 2`/UC), `100%` `@INV-NN`, and unique scenario ID tags (`@<TECH>-<AREA>-NN`).
3. Every `@bad` scenario MUST assert BOTH visible refusal/error AND preserved state (`>= 2` `Then`/`And` lines).

### Step 6 — Mandatory Hostile Principal-Engineer Audit (NO SKIPPING)
Stop and attack your own bundle ruthlessly before running the final gate. Check ALL 5 axes and fix every gap found:
1. **Protocol Traps:** Did you cover the nastiest real failures of this technology (pooling, wire/bind limits, poison pills, destructive peeks, encoding/NaN/Infinity, stale cursors, partial/column permissions, rate limits, auth expiry)?
2. **Primary Users:** Would a senior Developer and a Data Analyst using this tool daily find their top 5 real workflows covered in depth?
3. **Zero Fake Expertise:** Is every query/command in `native_example` syntactically valid and genuinely read-only (for Inspector)? Did you eliminate every `[GAP-NN]`?
4. **Domain-Blind Lenses:** Does every `pie`/`chart`/`graph`/`analytics` capability emit `meta.lens_bindings` matching `docs/design/lenses.yaml`?
5. **Catch Power:** Could every `@bad` scenario actually fail a buggy real implementation (zero padding, zero trivial rewrites)?

### Step 7 — Hard Validator Gate & Backlog Closure
1. Run `python3 .agents/skills/bloodmacs-design-contribute/scripts/check_design_spec.py docs/design/domains/<technology>` until exit code is `0`.
2. Delete the closed empty file(s) from `docs/design/backlog/` in the same PR.
3. Report checker output, hostile-audit fixes made, and any `[CONTRACT-GAP-NN]` items to the contributor.

## Failure modes

| Symptom | Cause | Fix |
|---|---|---|
| `YAML_BASE_CAPS_LOW` / `YAML_QOL_CAPS_LOW` | Lazy summary (`< 10` base or `< 5` QoL) | Break into 100% atomic operations covering full technology surface |
| `YAML_ROLE_BALANCE` | Neglected `developer` (`< 3`) or `analyst` (`< 2`) | Add real daily Developer debugging & Analyst exploration workflows |
| `DIM_BAD_RATIO` / `GHERKIN_STEP_DUPLICATE` | Too few `@bad` (`< 2x @happy`) or copy-paste padding | Write distinct real production failure modes (protocol, auth, limits, drift) |
| `UNRESOLVED_DOMAIN_GAP` | Offloaded `[GAP-NN]` domain question to maintainer | Research the technology and specify the right behavior directly |
| `YAML_NATIVE_EXAMPLE_THIN` / `UNKNOWN_LENS` | Toy stub query or invalid lens ID | Provide real protocol query/command (`>= 30` chars) and valid `lenses.yaml` IDs |

## Session mistakes

(none yet)

## Scripts

| Script | Purpose |
|---|---|
| `.agents/skills/bloodmacs-design-contribute/scripts/check_design_spec.py` | Relentless deterministic validator (`--check-general`, `--check-all-domains`, `--self-test`, `--json`). Exit `0` pass, `2` errors, `1` usage. |

Self-check before yielding: hostile principal-engineer audit passed with 0 holes, `>= 10` atomic base ops + `>= 5` QoL ops, `developer` & `analyst` deeply covered, 0 `[GAP-NN]`, `@bad >= 2 * @happy`, 0 duplicate scenarios, 100% `lenses.yaml`/`gherkin_refs`/`CAP-NN`/`@INV-NN`/`@UC-NN` valid, backlog stub deleted, and `check_design_spec.py` exited `0`.

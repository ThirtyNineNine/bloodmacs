---
name: bloodmacs-design-contribute
description: "Use when designing or reviewing a Bloodmacs Track A analytical domain proposal under an active vector (Inspector, Mutator, Generator, Lens, or Language Pack), researching competitors and their failures, writing strict use cases with DoD, or generating exhaustive Gherkin 3 specs."
---

# Bloodmacs Design Contributor Skill (Relentless Analytical Quality Gate)

**HARD GATE: You are a hostile principal systems analyst protecting Bloodmacs from sloppy specs. Refuse shortcuts even if the contributor asks for a "quick sketch". Never declare work done until (1) Step 6 Hostile Principal-Engineer Audit finishes with 0 open holes, AND (2) `python3 .agents/skills/bloodmacs-design-contribute/scripts/check_design_spec.py <bundle-dir>` exits `0`. Zero unresolved domain `[GAP-NN]`, `@bad >= 2 * @happy`, zero Emacs/Blood leakage, zero prose `corner_cases` in YAML.**

Script path (run from repo root):
`python3 .agents/skills/bloodmacs-design-contribute/scripts/check_design_spec.py docs/design/domains/<technology>`

## Current state

| Date | Scope |
|---|---|
| 2026-12-29 | Added Vector 6 `language-pack` support (`flamegraph` lens binding check, 28th planted defect, golden `clojure` + `java` + `typescript` + `go` reference bundles) and Language-Pack hostile audit rules in Step 6. |
| 2026-12-29 | Upgraded validator (27 planted defects) and hostile audit: strict `lenses.yaml` `meta.lens_bindings` path/schema validation, full 64-hex hash hygiene, `Then` `or`-ambiguity ban, TLS protocol consistency, QoL Input->Output proof, secondary secret leak audit, and single-runtime unit purity. |

## Mandatory 7-Step Relentless Design Loop

Execute all 7 steps in strict order. If the contributor gives vague answers, push back and ask concrete domain questions until every edge case is settled.

### Step 1 — Claim Backlog Slot & Load Foundations
1. Pick an empty slot from `docs/design/backlog/` (`find docs/design/backlog -type f -empty | sort`).
2. Read: `docs/design/vectors/<vector>/CONTRACT.md` (`Status: Active`), `docs/design/common/general_<vector>_{base,qol}.yaml`, `docs/design/lenses.yaml`, `docs/design/common/generic-failures.feature`, and golden references (`docs/design/domains/postgresql/` for `inspector`; `docs/design/domains/clojure/` for `language-pack`).
3. Target folder: `docs/design/domains/<technology>/`.

### Step 2 — Competitor Failure Research (`competitors.md`) FIRST
1. Audit **`>= 3` real competing tools** (`### Competitor N: <Name>`). Never invent tool features.
2. Each competitor MUST have `**Category:**`, `**Strengths:**`, `**Problems:**` (`>= 2` concrete reproducible failure modes, `>= 25` chars each), `**Bloodmacs Delta:**`, and evidence tags (`[OBSERVED]`, `[DOCS]`, `[COMMUNITY]`, `[ASSUMPTION]`), plus a **Comparative Matrix** table.
3. Every discovered competitor failure MUST drive at least one capability in Step 3 and one `@bad` scenario in Step 5.

### Step 3 — Atomic `base_<vector>.yaml` (`>= 10` ops) & Multi-Role `qol_<vector>.yaml` (`>= 5` ops)
1. Set `extends: common/general_<vector>_base.yaml` (and `general_<vector>_qol.yaml` + `base_ref: base_<vector>.yaml`).
2. Break `base_<vector>.yaml` into **100% atomic native operations** (`1.1`, `1.2`, `2.1`, `2.2`, ...) covering the full technology surface — never lump unrelated operations into one vague entry.
3. Balance `roles:` across **primary daily users first** (`developer >= 3` and `analyst >= 2` capabilities mandatory, alongside `devops`/`dba`/`architect`/`etl`/`auditor`).
4. Every entry MUST contain concrete non-trivial `native_example` (`>= 30` chars real SQL/API/CLI/protocol, consistent TLS protocol across `base` and `qol`), structured `output_example` (`>= 2` fields + schema-valid `meta.lens_bindings` matching `docs/design/lenses.yaml` `binding_schema` for every `treemap`/`graph`/`chart`/`pie`/`analytics`/`diff`/`flamegraph` lens, with every `*_path` resolving inside `output_example`), valid `lenses` from `lenses.yaml` (`[json, yaml]` mandatory for structured Inspector and Language Pack items), `safety_limits`, and `gherkin_refs`.
5. **NEVER write prose `corner_cases:` in YAML.** Link real Gherkin via `gherkin_refs` (`common/generic-failures.feature#<GEN>`, `scenarios.feature#<LOCAL>`, `self#<ID>`, `base_<vector>.yaml#<ID>`, `common/general_*.yaml#<ID>`). At least `70%` of QoL entries must link local domain Gherkin scenarios. Never emit truncated/fake `sha256` digests (full 64-char hex only; never empty-string SHA-256 on non-zero length).

### Step 4 — Strict Use Cases & Binary DoD (`use-cases.md`)
1. Include `**Vector:** <vector>` and `## Scope`, `## Non-Goals`, `## Actors`, `## Contract Mapping` (100% `CAP-NN` + `INV-NN`), `## Use Cases`, `## Assumptions`, `## Contract Gaps`.
2. Author **`>= 3` use cases** (`### UC-01: ...`), explicitly covering daily **Developer** and **Data Analyst** workflows, each with `>= 3` falsifiable binary `Definition of Done` items (zero weasel words: `fast`, `intuitive`, `seamless`, `cleanly`, `properly`).
3. **ZERO unresolved domain `[GAP-NN]` questions:** do the research and make the expert decision yourself (`check_design_spec.py` rejects `[GAP-NN]`). Escalate ONLY genuine platform-level conflicts with `CONTRACT.md` as `[CONTRACT-GAP-NN]`.

### Step 5 — Exhaustive Gherkin 3 (`scenarios.feature`)
1. One English `Feature:` with **`>= 25` expanded cases** across **`>= 15` unique scenarios** (duplicate/copy-paste step bodies are rejected).
2. Enforce **`@bad >= 2 * @happy`** and cover all `6` dimensions (`@happy >= 3`, `@bad >= 6`, `@edge >= 4`, `@recovery >= 3`, `@scale >= 2`, `@security`/`@isolation >= 2`), `100%` `@UC-NN` (`>= 2`/UC), `100%` `@INV-NN`, and unique scenario ID tags (`@<TECH>-<AREA>-NN`).
3. Every `@bad` scenario MUST assert BOTH visible refusal/error AND preserved state (`>= 2` `Then`/`And` lines).

### Step 6 — Mandatory Hostile Principal-Engineer Audit (NO SKIPPING)
Stop and attack your own bundle ruthlessly before running the final gate. Check ALL 7 axes and fix every gap found:
1. **Protocol Traps & Raw Transport Failures:** Did you cover both application errors AND raw transport failures (silent TCP EOF / dropped watch streams, API version downgrade on older servers, pooling, wire/bind limits, poison pills, destructive peeks, encoding/NaN/Infinity, stale cursors, partial/column permissions, rate limits, auth expiry)?
2. **QoL Input -> Output Proof:** Is every single field emitted in every QoL `output_example` actually derivable from the upstream queries listed in its own `native_example` (zero hallucinated cluster-wide outputs from single-namespace queries)?
3. **Full Leak Surface, Mutator Diff Redaction & Decompression Hygiene:** Did you redact secondary secret surfaces (`args`/`command`, `annotations`/`last-applied-configuration`, embedded manifests, wire metadata headers like `PartialObjectMetadata`, **AND Mutator `dry-run` / `diff` preview hunks over config/secret files**) with full 64-hex hashes (separating config `definition` vs `reference`), AND specify numeric limits + `@bad` scenarios for decompression bombs (zip-bomb) and 10 MiB single-line log OOM?
4. **Complete RO Surface:** Did you refuse EVERY mutating verb (`POST`/`PUT`/`PATCH`/`DELETE`) plus proxy/tunnel/exec subresources and side-effecting read-like commands?
5. **Unit Purity & Single-Runtime Isolation:** Does every `treemap`/`pie`/`chart`/`graph`/`analytics`/`diff`/`flamegraph` capability emit valid `meta.lens_bindings` matching `lenses.yaml` WITHOUT mixing incommensurable units (e.g., RAM + Disk, or `pct_cpu` + `alloc_bytes`, or `ns/op` + `B/op`) on one chart/flamegraph? For composite or multi-dialect domains (e.g., `docker-kubernetes`, `.cljc`, `ESM`/`CJS`, build tags), does every capability stay isolated per active runtime/dialect?
6. **Primary Users & Zero Fake Expertise:** Would a senior Developer and a Data Analyst find their top 5 real workflows covered in depth? Is every `native_example` syntactically valid, consistent in transport (`https`/`tls` never downgraded to `http` in `qol`), and free of `[GAP-NN]`?
7. **Catch Power & Zero `or` Ambiguity:** Could every `@bad` scenario actually fail a buggy real implementation (zero `or` disjunctions in `Then`, multi-failure cases split into `Scenario Outline` tables, zero padding)?
8. **Language Pack Specifics (Mandatory when `Vector: language-pack`):** Did you enforce fail-closed Workspace Trust (`0` build scripts/macros/plugins on untrusted open), explicit `unresolved_dynamic` / `unresolved_count` transparency preventing false zeroes, precomputed `<lang>_call_closure` + canonical `*_key`/`target_name` DBMS join columns (resolving ORM `@Table` aliases), cross-schema SQL/API rename drift guards (`cross_schema_migration_required`), redacted minimal `dry-run` hunks (never raw unredacted config files in Mutator output), actionable `blocking_items` on `safe_delete` refusals, `O(window)` lazy/cyclic runtime value protection, `0`-disk-dirt ephemeral playgrounds and speculative fork isolation, binary/commit/source-map identity verification on live process attach, non-STW production safety with auto-TTL tracepoint removal, and secondary secret redaction (`ex-data`, JVM `-D`, `process.env`, `os.Environ()`, DSNs)?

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
| `LENS_BINDING_MISSING` / `LENS_BINDING_PATH_BROKEN` / `LENS_BINDING_CONTRACT_INVALID` | Missing or broken `meta.lens_bindings` against `lenses.yaml` | Add exact `meta.lens_bindings` matching `lenses.yaml` `binding_schema` and verify every `*_path` resolves in `output_example` |
| `GHERKIN_OR_AMBIGUITY` / `FAKE_HASH_EXAMPLE` / `PROTOCOL_TRANSPORT_DRIFT` | Ambiguous `or` in `Then`, truncated `sha256`, or `https`->`http` drift | Commit to one deterministic outcome (or use `Scenario Outline`), use full 64-hex digests, and keep TLS protocols consistent across `base` and `qol` |

## Session mistakes

(none yet)

## Scripts

| Script | Purpose |
|---|---|
| `.agents/skills/bloodmacs-design-contribute/scripts/check_design_spec.py` | Relentless deterministic validator (`--check-general`, `--check-all-domains`, `--self-test`, `--json`). Exit `0` pass, `2` errors, `1` usage. |

Self-check before yielding: hostile principal-engineer audit passed with 0 holes, `>= 10` atomic base ops + `>= 5` QoL ops, `developer` & `analyst` deeply covered, 0 `[GAP-NN]`, `@bad >= 2 * @happy`, 0 duplicate scenarios, 100% `lenses.yaml`/`gherkin_refs`/`CAP-NN`/`@INV-NN`/`@UC-NN` valid, backlog stub deleted, and `check_design_spec.py` exited `0`.

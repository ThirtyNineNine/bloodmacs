# Vector 5 Base Contract: AI-Native Co-Author (`ai-native`)

- **Vector:** `ai-native`
- **Wave:** `Wave 2`
- **Status:** `Preview`
- **Reusability:** `Cross-Cutting Co-Author`

> **Wave 2 Gate Notice:** This vector is published in **Preview** so contributors can see the full platform vision. Pull requests targeting `ai-native` open once Wave 1 (`inspector`, `mutator`, `generator`, `lens`) contracts converge.

---

## 1. Purpose and Abstraction Boundary

**AI-Native** applies the **90% deterministic automation / 10% AI control** principle: instead of bolting a hallucination-prone text chat sidebar onto files, the AI operates **the exact same deterministic workspace tools as the human** (`Inspector`, `Lens`, `Generator`, and `Mutator` drafts).

- **Outcome-first co-authoring:** The human explores real data via `Inspector`, forks the exact desired target data or UI diff in a `Lens`, and hands that deterministic target to AI to implement and verify — rather than hoping prose prompts produce the right shape.
- **Deterministic visual rendering:** AI emits structured data and workspace actions into real **Lenses** (tables, visual overlay diffs, source-mapped UI previews, charts) instead of redundant markdown prose dumps.
- **Background execution + Action Timelapse:** AI can run in an isolated background fork/branch while the human keeps working; when ready, the human opens the result and scrubs a **step-by-step Action Timelapse** of every deterministic tool call and state delta before accepting or rolling back.

---

## 2. Canonical Lifecycle

```text
  Capture Structured Context (Inspector schema/meta.stats/sample + Active Lens Fork + Desired Target)
     │
     ▼
  Policy & Routing Check (per-Inspector model policy: Allow / Private-Only / Deny; fail-closed)
     │
     ▼
  Execute Deterministic Tools in Isolated Fork (foreground visible cursor OR background branch)
     │   - Scout via Inspector [RO]
     │   - Render via Lens (visual overlay diffs, source mapping, charts)
     │   - Synthesize fixtures via Generator
     │   - Prepare Mutator Draft + dry-run plan (NEVER auto-confirm external/prod Mutators)
     ▼
  Human Inspection via Action Timelapse & Visual Diff (scrub steps, annotate exact targets)
     │
     ├──► Accept (atomic apply + single-action undo; explicit human confirm for any external Mutator)
     └──► Reject / Rollback (discard isolated fork with zero residual side effects)
```

---

## 3. Capability Slots (`CAP-01`..`CAP-06`)

When Wave 2 opens, domain proposals under `ai-native` MUST map 100% of these slots:

- **CAP-01: 90/10 Deterministic Tool Orchestration** — Restrict AI scouting, data inspection, rendering, and synthesis to the deterministic contracts of `Inspector`, `Lens`, `Generator`, and `Mutator` drafts rather than raw unstructured text generation.
- **CAP-02: Outcome-First Target Specification** — Support defining a concrete desired outcome first (a forked API response payload, a target table shape, or a Figma-to-UI visual overlay diff) and verifying AI's implementation deterministically against that target.
- **CAP-03: Visible Non-Intrusive Co-Presence** — Display a labeled AI cursor, active tool scope, and ghost diffs directly inside Lenses while strictly preserving human input focus and unsaved edits.
- **CAP-04: Background Execution & Scrubbable Action Timelapse** — Run AI tasks in isolated background persistent forks/branches and record an ordered, scrubbable **Action Timelapse** (tool call, state delta, visual frame) so humans verify *how* a result was built in seconds.
- **CAP-05: Per-Inspector Model Routing & Fail-Closed Guard** — Enforce per-Inspector model routing policies (`Deny`, `Private Endpoint Only`, `Approved Cloud`) before sending outbound bytes, with zero silent fallback from private to public providers.
- **CAP-06: Atomic Rollback & Strict External Mutator Boundary** — Allow AI to edit isolated local reversible workspace forks with one-action rollback while strictly requiring explicit human confirmation of a Mutator `dry-run` preview for any external/production/irreversible mutation.

---

## 4. Hard Invariants (`INV-01`..`INV-05`)

- **INV-01: Focus Sovereignty** — AI presence, streaming tool calls, ghost diffs, or background completions MUST NEVER steal keyboard focus, scroll away from the user's cursor, or overwrite unsaved user edits.
- **INV-02: Human-Only External Mutator Confirmation** — AI MUST NEVER autonomously execute an external, production, or irreversible `Mutator`; it may only stage a draft and open a `dry-run` blast-radius preview for human sign-off.
- **INV-03: Fail-Closed Model Routing** — If an Inspector's policy forbids outbound cloud transfer or the configured private endpoint is unreachable, the system MUST block the call and report the exact policy reason with zero silent fallback.
- **INV-04: Complete Timelapse Fidelity & Atomic Reversibility** — Every state transition performed by AI in a foreground or background session MUST appear in the Action Timelapse and be cleanly reversible in a single undo/discard action.
- **INV-05: Structured Context Over Raw Dumping** — Outbound context sent from an Inspector MUST prefer `schema + meta.stats + bounded sample` within an explicit token/size budget rather than blindly dumping huge raw payloads.

---

## 5. Resource Floor

- **Isolated background forks:** Background AI sessions share base workspace snapshots via persistent structural sharing (bounded RAM under Supervisor ceiling) and cancel immediately on user abort.
- **Compact timelapse storage:** Action Timelapses store structural tool events and deltas (not raw video frames) in bounded RAM, with optional disk persistence.
- **Zero UI blocking:** All model streaming, context assembly, and background verification run off the interactive input loop.

---

## 6. Out of Scope / Deferred

- Reversible PII privacy masking (separate dedicated security sub-wave).
- Full-duplex voice assistant ("Jarvis").
- Multi-human CRDT multiplayer and shared AI billing/remote hardware.
- Project RAG and living Wiki indexing (separate knowledge-layer wave).

---

## 7. Domain Bounty Queue (Opens in Wave 2)

| Domain Slug | Co-Authoring Workflow (Wave 2 Preview) | Real Competitors to Audit |
|---|---|---|
| `outcome-first-api-coauthor` | Forking a real API Inspector endpoint response to specify target fields -> AI implements and deterministically verifies live responses against the fork | Cursor Composer, Claude Code, Postman Postbot, Aider |
| `figma-ui-overlay-coauthor` | Figma Inspector -> AI assembles UI kit components -> transparent visual overlay diff -> human points at exact positions -> source-mapped code switch | v0, Cursor + Figma MCP, Builder.io, Storybook Chromatic |
| `background-action-timelapse` | Delegating AI assembly/verification to a background fork, scrubbing the deterministic step-by-step Action Timelapse, commenting on specific steps, and rolling back | Devin replay, Replit Agent checkpoints, Cursor Checkpoints, GitHub Copilot Workspace |
| `per-inspector-model-routing` | Policy inheritance across workspace and Inspector connections, private-only enforcement, and zero silent provider fallback | LiteLLM, Continue.dev, JetBrains AI Enterprise, Windsurf |

---

## 8. Open Contract Questions

- `[GAP-01]` **Local `dev` auto-apply boundary:** Define which local reversible actions (local source edits, local unit test runs, local Generator seeding) are auto-approved inside an AI background fork versus requiring upfront user opt-in.
- `[GAP-02]` **Timelapse retention budget:** Define default maximum step count and RAM budget per background Action Timelapse before older intermediate states compact.

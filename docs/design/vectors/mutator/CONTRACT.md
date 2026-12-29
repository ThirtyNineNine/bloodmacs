# Vector 2 Base Contract: Mutator (`mutator`)

- **Vector:** `mutator`
- **Wave:** `Wave 1`
- **Status:** `Active`
- **Reusability:** `Inspector-Specific`

---

## 1. Purpose and Abstraction Boundary

A **Mutator** is an explicit, policy-gated **write sidecar bound to a specific Inspector's connection**. It turns staged user edits (from a Lens fork, bulk selection, API payload, or command) into a verified, auditable upstream mutation with an honest **dry-run blast-radius preview**, an **ordered per-connection change history**, and **chained rollback** wherever the underlying technology allows it.

- **What a Mutator knows:** the exact write protocols, transactional semantics, lock/cascade hazards, compensating actions, and irreversible boundaries of its paired Inspector technology.
- **What a Mutator NEVER does:** silently execute writes during read-only inspection, pretend an irreversible action has ACID rollback, or mutate a different source outside its bound connection.

---

## 2. Canonical Lifecycle

```text
  Elevate from Inspector Connection (explicit RW session + environment policy check)
     │
     ▼
  Stage Delta (receive compatible local edits / payloads / actions without touching upstream)
     │
     ▼
  Dry-Run Blast-Radius Preview (exact diff, affected count, risk flags, reversibility class, rollback plan)
     │
     ├──► Cancel -> zero upstream writes, staged delta stays editable or discards cleanly
     ▼
  Explicit Confirm -> Execute Exact Verified Plan (optimistic concurrency / conflict check)
     │
     ├──► Append to Ordered Per-Connection Change History (who, when, exact payload, inverse plan)
     └──► Chained Rollback (step-by-step reverse execution across connection history)
```

---

## 3. Capability Slots (`CAP-01`..`CAP-07`)

Every domain proposal under `mutator` MUST map 100% of these slots (`Supported`, `Partial`, or `Not Applicable` with domain justification):

- **CAP-01: Explicit Elevation & Environment Policy Gate** — Separate write elevation from the paired `RO` Inspector, applying environment-scoped policies (`local/dev` fast confirm, `staging` extra guard, `prod` strict approval/limits or hard block).
- **CAP-02: Staged Local Delta & Exact-Plan Dry-Run** — Stage edits locally in RAM and generate a dry-run preview before execution showing exact target count, item-level diff, execution plan/cost estimate, and cascade/side-effect warnings (e.g., `ON DELETE CASCADE`, pod disruption, queue purge).
- **CAP-03: Honest 3-Tier Reversibility Classification** — Classify every mutation explicitly before confirmation as:
  1. `Transactional` (atomic rollback via native transaction),
  2. `Compensatable` (documented inverse action such as reverse scale, previous revision restore, reverse file move), or
  3. `Irreversible` (one-way side effect such as Kafka produce, `HTTP POST /payments`, `SIGKILL`, `TRUNCATE`/`DROP`) with elevated warning and zero fake rollback promise.
- **CAP-04: Optimistic Concurrency & Conflict Detection** — Detect when upstream state changed between preview and commit (or between commit and rollback) and halt safely with conflict details instead of blindly overwriting concurrent changes.
- **CAP-05: Ordered Per-Connection Change History & Chained Rollback** — Maintain a complete chronological journal of mutations per external connection so the user can inspect past actions and roll back steps in reverse chain order (stopping cleanly if an irreversible step or external conflict blocks further rollback).
- **CAP-06: Structured Audit Log** — Record every attempted, confirmed, failed, and rolled-back mutation with timestamp, target connection, exact executed plan/payload, affected count, and outcome (masking raw credentials).
- **CAP-07: Mutator-Specific Safety Limits** — Enforce technology-specific write caps (max affected rows/keys per commit, forbidden unbounded `UPDATE`/`DELETE` without predicate, write timeout, rate cap).

---

## 4. Hard Invariants (`INV-01`..`INV-06`)

Every domain spec's `scenarios.feature` MUST prove 100% of these invariants with `@INV-NN` tags:

- **INV-01: Zero Unconfirmed Upstream Writes** — Staging edits, opening a dry-run preview, or canceling a Mutator MUST send zero mutating commands to the upstream system.
- **INV-02: Exact-Plan Execution Fidelity** — Confirming a preview MUST execute the exact verified targets and payload shown in the preview; if upstream revision/state drifted, execution MUST abort and require fresh preview rather than mutating unexpected items.
- **INV-03: Honest Irreversibility Enforcement** — An `Irreversible` action MUST NEVER display a fake rollback button; it MUST display an explicit irreversibility warning and enforce elevated environment confirmation (or block in restricted `prod` profiles).
- **INV-04: Safe Chained Rollback & Conflict Halting** — Rolling back step `N` in a connection's history MUST verify preconditions and halt before corrupting newer concurrent upstream edits, reporting the exact conflicting items.
- **INV-05: Atomic Partial-Failure Reporting** — When a multi-item batch fails partway on a non-transactional target, the Mutator MUST report exact succeeded items, failed items, remaining skipped items, and exact compensating options (never claiming total success or silent rollback).
- **INV-06: Credential & Policy Fail-Closed** — If an environment policy is missing/corrupt or write credentials expire mid-session, the Mutator MUST fail closed (block execution) and preserve the user's staged local delta so work is not lost.

---

## 5. Resource Floor

- **Bounded staging memory:** Staged diffs store only changed deltas (not full copies of huge tables/directories), respecting the Supervisor's global RAM cap.
- **Bounded preview cost:** Dry-run impact estimation MUST respect technology timeouts (`EXPLAIN`/count caps) and remain cancelable at any time without blocking user input.
- **Compact audit journal:** Per-connection change history uses bounded payload retention (configurable truncation/spilling to optional disk log for huge binary payloads) while keeping structural rollback metadata intact.

---

## 6. Out of Scope / Deferred

- Read-only discovery, sampling, and `meta.stats` profiling (belong to **Vector 1: `inspector`**).
- Visual grid/diff rendering and persistent non-Mutator forks (belong to **Vector 4: `lens`**).
- Synthetic payload generation (belongs to **Vector 3: `generator`**).
- Autonomous AI execution of external/production Mutators (strictly prohibited; AI may only prepare drafts in Wave 2).

---

## 7. Domain Bounty Queue

Pick one bounded domain below (or any empty `*_mutator.yaml` slot in [`docs/design/backlog/`](../../backlog/README.md)) and submit under `docs/design/domains/<domain-slug>/`:

| Domain Slug | Paired Inspector & Write Surface | Real Competitors to Audit |
|---|---|---|
| `postgresql` | Transactional cell/row `UPDATE`/`DELETE`/`INSERT`, missing-PK refusal, `ON DELETE CASCADE` blast radius, DDL/irreversible `TRUNCATE`/`DROP`, chained SQL rollback | DataGrip, DBeaver, pgAdmin, `psql` |
| `os-linux-macos-windows` | Bulk file rename/move/copy/chmod/delete (trash vs permanent), archive repack, OS process signals (`SIGTERM`/`SIGKILL`/`renice`) with conflict preview | `wdired` / `oil.nvim`, Ranger, Midnight Commander, `htop` |
| `docker-kubernetes` | Docker start/stop/remove, K8s `scale`, `rollout restart`, `ConfigMap`/`Secret` diff-edit, pod delete, `exec` guard, revision-based compensating rollback | `k9s`, Headlamp, Lens Desktop, ArgoCD UI, `kubectl` |
| `kafka` | Produce synthetic/edited messages, dead-letter queue (DLQ) replay with idempotency warnings, consumer-group offset reset/seek (compensatable vs irreversible produce) | Conduktor, AKHQ, Offset Explorer, `kcat` |
| `openapi-rest` | Sending non-idempotent `POST`/`PUT`/`PATCH`/`DELETE` calls, env variable/vault injection, `prod` guard, request/response history, shadow-to-staging dry-run | Postman, Insomnia, Bruno, `curl` |

---

## 8. Open Contract Questions

- `[GAP-01]` **Chained rollback across mixed tiers:** When connection history is `[Step 1: Transactional, Step 2: Irreversible, Step 3: Compensatable]` and the user requests rollback to before Step 1, should the Mutator stop strictly at Step 2 or offer selective skip-and-compensate for Step 1?
- `[GAP-02]` **Local `dev` friction balance:** Define the exact confirmation threshold for `local/dev` environments (especially `api-request-mutator`) so Postman-style iteration stays ergonomic without weakening `staging`/`prod` safety.

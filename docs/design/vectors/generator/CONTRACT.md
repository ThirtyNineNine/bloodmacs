# Vector 3 Base Contract: Generator (`generator`)

- **Vector:** `generator`
- **Wave:** `Wave 1`
- **Status:** `Active`
- **Reusability:** `Domain-Aware`

---

## 1. Purpose and Abstraction Boundary

A **Generator** is a **streaming, deterministic, non-AI synthetic data synthesizer** that produces realistic test datasets, adversarial boundary fixtures, and load-test streams as the exact same unified typed stream (`Stream<TypedData, meta>`) emitted by Inspectors.

A Generator builds an automatic baseline (~75–80% coverage) directly from an Inspector's **schema + sanitized `meta.stats`**, and accepts an **optional domain-rules layer** for cross-column invariants, checksum formats, and temporal state machines that raw metadata cannot express.

- **What a Generator knows:** schemas, format grammars, statistical distributions from sanitized `meta.stats`, adversarial boundary recipes, and optional domain-specific generation rules.
- **What a Generator NEVER does:** call an LLM as a mandatory runtime dependency, perform live reversible AI privacy masking (separate deferred Wave 2 concern), or write directly to production sources (output flows into Lenses, DataLake, or an explicit dev Mutator).

---

## 2. Canonical Lifecycle

```text
  Load Blueprint (Schema / Format + optional sanitized meta.stats + optional Domain Rules + Seed)
     │
     ▼
  Validate Feasibility & Constraints (detect conflicting bounds, circular FKs, invalid grammars)
     │
     ▼
  Preview Small Deterministic Sample (instant preview via Lens before full stream)
     │
     ▼
  Stream Synthetic Records (O(1) memory, deterministic by seed, cancelable)
     │
     └──► Composable Output (emit Stream<TypedData, meta> to Lens / Supervisor / Test Mutator / Export)
```

---

## 3. Capability Slots (`CAP-01`..`CAP-06`)

Every domain proposal under `generator` MUST map 100% of these slots (`Supported`, `Partial`, or `Not Applicable` with domain justification):

- **CAP-01: Schema-Only Structural Synthesis** — Generate type-valid records purely from formal schemas (SQL DDL, OpenAPI, JSON Schema, Avro, Protobuf) with zero access to real production data.
- **CAP-02: Adversarial & Boundary Fixture Mode** — Generate targeted edge/negative fixtures (`NULL`, empty strings, `int64` min/max, decimal rounding edges, Unicode/RTL/emoji, leap dates, schema-violating payloads) for rigorous testing.
- **CAP-03: Statistical Profile-Driven Synthesis (Non-AI)** — Synthesize realistic datasets statically from an Inspector's sanitized `meta.stats` (histograms, quantiles, null ratios, string lengths, cardinality, FK multiplicity ratios) without calling an LLM.
- **CAP-04: Domain Rules & Cross-Field Invariants** — Layer explicit domain constraints on top of metadata for rules schemas cannot capture (e.g., `shipped_at >= created_at`, `total == sum(items)`, Luhn/checksum identifiers, ordered event state machines).
- **CAP-05: Deterministic `seed` Reproducibility** — Guarantee bit-for-bit identical output streams for the same `(Blueprint, Seed, Count)` across runs so failing tests and benchmarks reproduce reliably.
- **CAP-06: Streaming Generation & Composable Output** — Emit records lazily as a unified typed stream (`Stream<TypedData, meta>`) that pipes directly into Lenses, Supervisor DataLake joins, file exports, or dev Mutators without buffering the whole dataset in RAM.

---

## 4. Hard Invariants (`INV-01`..`INV-05`)

Every domain spec's `scenarios.feature` MUST prove 100% of these invariants with `@INV-NN` tags:

- **INV-01: Strict Seed Determinism** — Running the same generator configuration with the same `seed` MUST produce identical records in identical order; changing only `seed` produces a distinct stream while preserving all schema/statistical invariants.
- **INV-02: Zero Production PII Leakage** — Statistical synthesis from `meta.stats` MUST NEVER emit verbatim rare/unique production strings or identifiers; rare categories below the suppression threshold MUST be synthesized structurally rather than copied.
- **INV-03: Unsatisfiable Constraint Detection (Fail Fast)** — Contradictory rules (e.g., `min > max`, `NOT NULL` with `null_ratio = 1.0`, cyclic non-nullable FKs, impossible regex) MUST fail deterministically before generation starts with an exact explanation of the conflicting rules (never infinite retry loops).
- **INV-04: Constant-Memory Streaming (`O(1)` per record)** — Generating `1M+` records MUST stream incrementally within bounded RAM (except explicit bounded FK parent-key pools declared in the blueprint) and halt immediately on user cancellation.
- **INV-05: Strict Referential & Ordering Fidelity** — When relational foreign keys or temporal event sequences are configured, 100% of generated child keys MUST reference valid generated parent keys and 100% of ordered events MUST respect declared state transitions.

---

## 5. Resource Floor

- **Constant streaming memory:** Independent record generation MUST run in `O(1)` memory regardless of target row count (`100` rows or `100M` rows).
- **Bounded relational state:** Multi-table FK generation MUST declare bounded parent-key reservoirs or deterministic hash-mapped parent IDs so memory does not grow unbounded with child table size.
- **Zero external AI dependency:** Baseline synthesis MUST execute 100% locally offline with predictable CPU throughput.

---

## 6. Out of Scope / Deferred

- Reversible live PII masking for outbound cloud AI calls (separate Wave 2 `ai-native` security segment).
- LLM-based text generation as a core dependency (optional future add-on only; static non-AI synthesis must stand completely on its own).
- Direct writing into production databases/brokers (output must go through explicit dev Mutators or local exports).

---

## 7. Domain Bounty Queue

| Domain Slug | Synthesis Domain & Research Focus | Real Competitors to Audit |
|---|---|---|
| `relational-fk-generator` | Multi-table SQL synthesis preserving PK/FK fan-out, composite keys, `CHECK` constraints, cross-column formulas, and `meta.stats` distributions without OOM | Synthesized, Tonic.ai, Mockaroo, Faker / FactoryBoy |
| `static-statistical-synthesis-research` | Comparative study & behavioral spec of non-AI statistical synthesis methods (histograms, t-digest quantiles, Gaussian/rank copulas, Markov/regex strings, k-anonymity suppression) | SDV (GaussianCopula), Gretel (static), Faker, Synth (`getsynth`) |
| `openapi-payload-generator` | Generating valid, boundary, and fuzz/negative REST & gRPC request/response payloads from OpenAPI/JSON Schema/Protobuf | Schemathesis, Prism, OpenAPI Generator mocks, Postman Mock Server |
| `event-stream-sequence-generator` | Generating ordered, stateful Kafka/broker event timelines (e.g., `OrderCreated -> Paid -> Shipped`, out-of-order late events, duplicate/poison-pill injection) | ShadowTraffic, `kcat` + jq scripts, Confluent Datagen, k6 |
| `log-telemetry-generator` | Generating realistic multi-GB structured JSONL/text logs with correlated `trace_id`, latency spikes, error bursts, and anomalies for testing Inspectors and Lenses | `flog`, Vector demo logs, OpenTelemetry Telemetrygen, Locust |

---

## 8. Open Contract Questions

- `[GAP-01]` **Best static non-AI algorithms for correlated columns:** Which lightweight statistical methods (e.g., binned joint histograms vs rank copulas) best balance realism, bounded RAM, and deterministic `seed` execution without heavy ML runtimes?
- `[GAP-02]` **FK memory bound for massive parent tables:** Should 100M-row parent tables use deterministic synthetic key ranges (`id = f(seed, i)`) by default so child generation stays strictly `O(1)` memory?

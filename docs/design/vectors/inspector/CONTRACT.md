# Vector 1 Base Contract: Inspector (`inspector`)

- **Vector:** `inspector`
- **Wave:** `Wave 1`
- **Status:** `Active`
- **Reusability:** `Technology-Specific`

---

## 1. Purpose and Abstraction Boundary

An **Inspector** is a strictly **Read-Only (`RO`), technology-native connector** that exposes **100% of a technology's inspectable data** — both control-plane metadata/topology and business/payload data — as a unified typed stream (`Stream<TypedData, meta, meta.stats>`), paired with signature Bloodmacs quality-of-life multipliers (cheap sampling, pushdown + `explain`, safe parallel statistical profiling, isolated tunnels/secrets, and composable DataLake handoff).

- **What an Inspector knows:** everything about its underlying technology (protocols, schemas, catalogs, offsets, labels, query plans, safe technology-specific limits, and internal entity links).
- **What an Inspector NEVER knows:** business semantics/aliases (owned by the human workspace), other Inspectors (cross-source joins are orchestrated by the Supervisor), visual rendering details (owned by Lenses), or write execution (owned by the paired Mutator).

---

## 2. Canonical Lifecycle

```text
  Connect (vault secrets + isolated tunnel/VPN + strict RO mode)
     │
     ▼
  Introspect Topology & Metadata (100% catalog/schema/cluster structure)
     │
     ▼
  Cheap Sample & Safe Parallel Profiling (SAMPLE_SIZE + sanitized meta.stats)
     │
     ▼
  Pushdown Query & Explain (native filter/sort/limit/projection + explain before scan)
     │
     ├──► Internal Bidirectional Traversal (forward & reverse native refs via meta)
     ├──► Delta / Refresh Declaration (cursor, event watch, or snapshot poll for Supervisor store)
     └──► Composable Handoff (emit Stream<TypedData, meta, meta.stats> to Supervisor / Lens / Generator)
     │
     ▼
  Cancel / Disconnect (release sockets, tunnels, and cursors cleanly)
```

---

## 3. Capability Slots (`CAP-01`..`CAP-08`)

Every domain proposal under `inspector` MUST map 100% of these slots (`Supported`, `Partial`, or `Not Applicable` with domain justification):

- **CAP-01: Isolated Connectivity & Secrets** — Connect using external/internal credential vaults (`pass`/vault) and an optional per-Inspector isolated tunnel/VPN profile without altering host-wide networking.
- **CAP-02: 100% Native Data Coverage** — Expose both **control-plane metadata** (schemas, topics, pods, processes, endpoints, permissions, health/locks) and **business/payload data** (rows, messages, files, logs, responses) as unified typed values (`int64`, `decimal`, `timestamp`, `UUID`, `bytes`, maps, lazy sequences) with out-of-band `meta` (origin, identity, native type, links).
- **CAP-03: Cheap Lightweight Sampling & Reified Pipeline Steps** — Support instant row-count/record-count sampling (`SAMPLE_SIZE`) with cached step previews so users inspect any stage of a pipeline without re-querying the full source.
- **CAP-04: Native Pushdown & `explain`** — Declare which predicates, projections, sorts, time windows, and limits execute natively on the upstream source (`longest pushable prefix`) and show the exact translated native request (`explain`) before running heavy scans.
- **CAP-05: Safe Parallel Statistical Profiling (`meta.stats`)** — Compute comprehensive column/field statistics (null ratio, cardinality, min/max, repeats, distributions, patterns) using the safest, cheapest parallel strategy for that technology (system stats catalogs first, or bounded streaming sketches) while sanitizing rare values so raw production PII does not leak into shared profiles.
- **CAP-06: Internal Bidirectional Traversal** — Resolve forward and reverse native links within the same technology (e.g., DB foreign keys, K8s `Deployment <-> Pod <-> Logs`, archive entry -> parent) via typed references in `meta`.
- **CAP-07: Delta & Refresh Mode Declaration** — Declare how incremental updates work for Supervisor-managed RAM/disk tracking: **native cursor** (`offset`, `LSN`, `updated_at`), **event watch** (`Watch`, `inotify`), or **periodic snapshot** (Supervisor computes diffs). When an upstream watch or cursor expires (e.g., `HTTP 410 Gone`, compacted offset, invalidated replication slot), the Inspector MUST perform at most one bounded resync and emit a standardized `reset_snapshot` meta frame to the Supervisor before resuming incremental deltas.
- **CAP-08: Technology-Specific Safety Limits** — Configure and enforce domain-native guardrails (e.g., `statement_timeout`, `lock_timeout`, `read_only` session flag, `max_fetch_bytes`, `EXPLAIN` cost threshold, minimum poll interval, decompression ratio/byte ceilings) tuned per environment (`dev` vs `prod`). On upstream quota or rate-limit throttling (e.g., `HTTP 429` with `Retry-After`), emit a standardized `rate_limited { retry_after_ms, circuit_open }` meta frame to the Supervisor so concurrent tabs pause cooperatively.

---

## 4. Hard Invariants (`INV-01`..`INV-06`)

Every domain spec's `scenarios.feature` MUST prove 100% of these invariants with `@INV-NN` tags:

- **INV-01: Strict Read-Only Zero-Side-Effect Guarantee** — An Inspector MUST NEVER mutate upstream state. If a protocol operation cannot inspect safely without side effects (e.g., destructive queue consumption altering delivery counts or non-idempotent API calls), the Inspector MUST refuse it in `RO` mode with an explicit explanation rather than mutating silently.
- **INV-02: Lossless Typed Data, Redacted Secrets, Provenance `meta` & Mandatory `[json, yaml]` Lenses** — Numeric precision (`int64`, `decimal`), timestamps, nulls vs empty strings, and raw non-secret bytes MUST NOT be silently coerced or lost; every value retains provenance `meta`, and every non-binary, non-raw-stream Inspector capability MUST support at least `json` and `yaml` lenses from `docs/design/lenses.yaml` with schema-valid `meta.lens_bindings` for every analytical/visual/relational/comparison lens. Sensitive secrets (private keys, credentials, auth tokens, secret env/args/annotations) MUST emit a first-class typed `redacted_secret` sentinel (`{ redacted: true, byte_length: uint64, fingerprint_alg: "sha256" | "hmac-sha256", fingerprint: "<64-hex>" }`) — zero truncated hashes, zero plaintext leakage, and zero skipping of secondary leak surfaces (`args`, `annotations`, embedded manifests).
- **INV-03: Bounded Exploration & Explicit Full Materialization** — Opening, browsing, sampling, or profiling a massive source MUST NEVER trigger an unbounded full scan by default; full collection requires explicit user action subject to `MAX_COLLECT_ROWS` / technology limits and supports `explain` beforehand.
- **INV-04: Immediate Cancellation & Non-Blocking Input** — Canceling an in-flight connection, query, profile, or stream MUST stop upstream work (or drop the cursor/socket cleanly), release resources, and leave previous inspected state intact.
- **INV-05: Zero Cross-Inspector Coupling, Single-Runtime Isolation & Zero Business Logic** — An Inspector MUST NOT import, invoke, or hardcode another Inspector or embed business-specific column aliases; it emits clean spec-compliant data to the Supervisor. For composite domain bundles covering two runtimes (e.g., `docker-kubernetes`), each capability MUST preserve single-runtime operation when the sibling runtime is absent, keep transport security consistent (`https` never silently downgraded to `http`), and NEVER combine incommensurable units (e.g., RAM bytes and Disk bytes) on the same proportional visual lens.
- **INV-06: Honest Degradation & Partial Failure Visibility** — Partial permissions, malformed records (e.g., poison-pill messages, unreadable files), missing primary keys, or stale/dropped tunnels MUST surface explicit per-item or per-session status rather than silent truncation or fake empty results.

---

## 5. Resource Floor

All Inspector domain specifications MUST respect strict minimal resource budgets suitable for native high-performance execution:

- **Viewport-bounded browsing:** Browsing a `10 GB` log/file or `10M`-row table MUST operate in `O(viewport)` memory without materializing the full source into RAM.
- **Streaming profiling:** Computing `meta.stats` over `1M+` records MUST use bounded-memory streaming sketches or system catalogs, never buffering all records in memory.
- **Shared RAM/disk responsibility:** Temporary datasets live in RAM by default (managed by the Supervisor under a global host RAM ceiling, with optional user-triggered disk snapshots); Inspectors do not implement custom ad-hoc disk caches.
- **Zero silent OOM:** Reaching either a technology limit (Inspector) or the global host RAM cap (Supervisor) MUST halt cleanly with an explicit limit notice and partial/sampled results preserved.

---

## 6. Out of Scope / Deferred

- Write operations, commits, rollbacks, and mutation history (belong to **Vector 2: `mutator`**).
- Visual charts, tables, diagrams, and interactive forks (belong to **Vector 4: `lens`**).
- Synthetic data generation (belongs to **Vector 3: `generator`**).
- Business-domain aliases and custom team reports (belong to the human workspace layer).
- Host editor internals and target-language implementation code.

---

## 7. Domain Bounty Queue

Pick one bounded domain below (or any empty slot in [`docs/design/backlog/`](../../backlog/README.md)) and submit under `docs/design/domains/<domain-slug>/`:

| Domain Slug | Technology Scope (100% Coverage Target) | Real Competitors to Audit |
|---|---|---|
| `os-linux-macos-windows` | Unified OS connector (`Linux`, `macOS`, `Windows`): filesystem, archives, permissions, disk usage, running processes, sockets, env/FDs, resource telemetry | `htop` / `btop`, `yazi` / `ranger`, Process Explorer, `lsof` / `ncdu` |
| `docker-kubernetes` | Unified `Docker + Kubernetes` connector: containers, images, volumes, namespaces, workloads, pods, events, live logs, manifests, RBAC, metrics (with explicit single-runtime isolation) | `k9s`, Headlamp, Lens Desktop, Docker Desktop, `kubectl` |
| `sqlite` | Local/WAL SQLite files: schema, pragmas, indexes, FKs, `EXPLAIN QUERY PLAN`, streaming reads, safe read-only lock handling | DB Browser for SQLite, DataGrip, Datasette, `sqlite3` CLI |
| `clickhouse` | ClickHouse clusters: MergeTree parts, partitions, system tables, async queries, compression stats, `EXPLAIN`, safe sampling | DataGrip, DBeaver, ClickHouse Play UI, Tabix |
| `greenplum-cloudberry` | Distributed MPP PostgreSQL (`Greenplum / CloudBerry`): segments, distribution keys, skew detection, resource queues, `EXPLAIN` motion plans | DBeaver, pgAdmin, DataGrip, `psql` |
| `kafka` | Apache Kafka: cluster/broker metadata, topics, partitions, consumer group lag, Schema Registry (Avro/Protobuf/JSON), offset/timestamp seek, poison-pill handling | Conduktor, AKHQ, Offset Explorer, `kcat` |
| `rabbitmq` | RabbitMQ: vhosts, exchanges, bindings, streams/mirrors, DLQ inspection, safe-peek refusal on destructive classic AMQP reads | RabbitMQ Management UI, QueueExplorer, `rabbitmqadmin`, `kcat`-style CLI |
| `activemq` | ActiveMQ: broker metadata, `QueueBrowser`, topics, durable subscribers, DLQ inspection, bounded message previews | ActiveMQ Web Console, Hawtio, QueueExplorer, JMXTerm |
| `openapi-rest` | REST APIs via OpenAPI/Swagger: schema browsing, auth/vault profiles, safe-read execution (`GET` + declared idempotent search), response profiling | Postman, Insomnia, Bruno, Hoppscotch |
| `figma` | Figma files/frames/components/design tokens: node hierarchy, styles, spacing/typography metadata, asset export metadata, diffable component tree | Figma Dev Mode, Zeplin, Penpot, Storybook |

> Complete golden reference example: [`docs/design/domains/postgresql/`](../../domains/postgresql/) (`base_inspector.yaml`, `qol_inspector.yaml`, `competitors.md`, `use-cases.md`, `scenarios.feature`). Open empty-file slots: [`docs/design/backlog/`](../../backlog/README.md).

---

## 8. Open Contract Questions

- `[GAP-01]` **Safe peek on classic RabbitMQ queues:** Confirm exact user workflow when a classic AMQP queue has no pre-configured mirror/trace and only destructive `basic.get` exists (refuse strictly in `RO` vs explicit handoff to a dedicated `Mutator` session).
- `[GAP-02]` **Cross-platform OS parity:** Define which `CAP-02` metadata fields are mandatory across all three OS targets (`Linux`, `macOS`, `Windows`) versus marked platform-specific.

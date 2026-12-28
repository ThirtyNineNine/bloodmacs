# Domain Design Specification: PostgreSQL Inspector

- **Vector:** `inspector`
- **Technology:** `postgresql`
- **Capability Specs:** [`base_inspector.yaml`](base_inspector.yaml) (`1.1`..`14.4`, extends `common/general_inspector_base.yaml`) and [`qol_inspector.yaml`](qol_inspector.yaml) (`Q1.1`..`Q8.1`, extends `common/general_inspector_qol.yaml`)
- **Reference Contract:** [`docs/design/vectors/inspector/CONTRACT.md`](../../vectors/inspector/CONTRACT.md)

---

## Scope

Strictly read-only (`RO`), technology-native inspection of PostgreSQL clusters (standalone, streaming/logical replicas, Patroni HA clusters, and PgBouncer-fronted deployments) delivering **100% native control-plane and content coverage** (`base_inspector.yaml`) plus **multi-role operational and analytical QoL superpowers** (`qol_inspector.yaml`). Every capability emits unified typed data supporting at least `[json, yaml]` lenses from [`docs/design/lenses.yaml`](../../lenses.yaml).

## Non-Goals

- Row/cell writes, DDL, `VACUUM`, `TRUNCATE`, or `pg_terminate_backend` (belong to `mutator/postgresql`).
- Visual rendering, theme styling, or persistent fork UI mechanics (belong to `lens`).
- Synthetic dataset generation (belongs to `generator/postgresql`).
- Business-specific column aliases or saved team KPI logic (belong to the human workspace).
- Direct Inspector-to-Inspector coupling (cross-source joins and cross-environment diffs execute in the Supervisor).

## Actors

- **DBA / DevOps / SRE:** inspects HA Patroni/PgBouncer topology, per-replica storage footprint, lock trees, XID wraparound age, unused indexes, and time-window delta metrics safely on production.
- **Architect / Auditor:** audits effective transitive permissions, RLS coverage, SSL sessions, schema drift between staging and production, and cluster topology.
- **ETL / Data Engineer:** inspects partition gaps/skew, logical replication slot WAL retention, and tables without primary keys.
- **Data Analyst / Developer:** explores multi-million-row tables via cheap sampling, zero-scan-first `meta.stats`, deep JSONB schema inference, lazy TOAST previews, and bidirectional FK traversal.

---

## Contract Mapping

Every capability slot and invariant from `docs/design/vectors/inspector/CONTRACT.md` is mapped explicitly below:

| Contract ID | Status | PostgreSQL Mapping (YAML Specs) |
|---|---|---|
| `CAP-01` | Supported | Isolated vault/`pass` secrets, per-Inspector SSH/VPN tunnel, PgBouncer-safe `BEGIN READ ONLY` + `SET LOCAL` (`base_inspector.yaml#1.1`, `#1.3`). |
| `CAP-02` | Supported | 100% PostgreSQL catalog, runtime, WAL/replication, security, HA topology, bloat/XID/sequence/partition audits, and lossless typed rows (`base_inspector.yaml#1.1..14.4`, `qol_inspector.yaml#Q2.1..Q8.1`) with `[json, yaml]` minimum lenses and explicit `meta.lens_bindings`. |
| `CAP-03` | Supported | Instant `SAMPLE_SIZE = 100` sampling and lazy `64 KiB` TOAST/JSONB cell truncation (`base_inspector.yaml#14.1`, `#14.3`). |
| `CAP-04` | Supported | Longest pushable SQL prefix (`WHERE`, projection, `ORDER BY`, `LIMIT`, semi-join `IN ($var)`) with pre-scan `EXPLAIN` cost gate (`base_inspector.yaml#14.2`). |
| `CAP-05` | Supported | Two-tier `meta.stats` (`pg_stats` zero-scan Tier 1 + optional bounded streaming Tier 2 with `k >= 5` PII suppression + `pie`/`chart`/`analytics` lens bindings) plus JSONB path schema inference (`qol_inspector.yaml#Q7.1`, `#Q7.2`). |
| `CAP-06` | Supported | Forward and reverse FK traversal via `pg_constraint` plus recursive lock-blocker tree (`base_inspector.yaml#7.1`, `#7.2`, `#14.4`, `qol_inspector.yaml#Q3.1`). |
| `CAP-07` | Supported | Watermark cursor refresh for monotonic tables and `periodic_snapshot` refresh for `pg_stat_*` / `pg_stat_statements` / progress views (`base_inspector.yaml#12.1`, `#12.2`, `qol_inspector.yaml#Q1.1`, `#Q1.2`, `#Q5.2`). |
| `CAP-08` | Supported | PostgreSQL-native guardrails per environment (`statement_timeout = 5000ms`, `lock_timeout = 500ms`, `EXPLAIN` cost cap, `prod` poll floor `>= 5s`, `3`-timeout auto-pause). |

### Invariant & Resource Floor Alignment

- `INV-01` enforced via `BEGIN READ ONLY` (catching hidden `SELECT volatile_func()` writes on the server) plus client-side refusal of mutating SQL and `pg_terminate_backend`.
- `INV-02` enforced via lossless `bigint`/`numeric`/`timestamptz`/`bytea`/`NULL` vs `""` representation and out-of-band provenance `meta`.
- `INV-03` enforced via default `SAMPLE_SIZE`, zero-scan-first `pg_stats`, and mandatory `EXPLAIN` gate before high-cost full collects.
- `INV-04` enforced via `PQcancel` upstream abort and non-blocking cancellation across queries, profiles, and trackers.
- `INV-05` enforced via Supervisor-orchestrated cross-source joins and cross-environment diffs with zero cross-Inspector coupling or embedded business aliases.
- `INV-06` enforced via explicit `permission_denied` (schema and column levels), `has_primary_key: false`, stale `pg_stats`, and `tunnel_disconnected` indicators.
- **Resource Floor:** `O(window)` streaming cursors, `64 KiB` lazy TOAST preview ceiling, zero-scan Tier 1 `meta.stats`, fixed-memory Tier 2 streaming sketches, and Supervisor global RAM cap.

---

## Use Cases

### UC-01: Safe PgBouncer-Aware Read-Only Connection & Full Catalog Introspection
- **Actor:** Developer / DBA / Auditor
- **Trigger:** User opens a PostgreSQL connection profile (`base_inspector.yaml#1.1..11.1`).
- **Preconditions:** Connection profile exists with vault credentials and optional isolated tunnel.
- **Observable Outcome:** Every read wraps inside `BEGIN READ ONLY` + `SET LOCAL statement_timeout` + `SET LOCAL lock_timeout` (safe under PgBouncer transaction pooling), returning full permitted catalog metadata with `[json, yaml]` lenses while marking restricted schemas or column-level grants explicitly.
- **Failure & Recovery:** Locked vault, bad credentials, dropped tunnel, or server-caught volatile function mutations fail closed with `0` upstream mutations and preserve cached RAM snapshots.
- **Definition of Done:**
  - [ ] Every read transaction applies `BEGIN READ ONLY`, `SET LOCAL statement_timeout`, and `SET LOCAL lock_timeout` so PgBouncer transaction pooling cannot strip read-only protection.
  - [ ] Explicit write SQL, `pg_terminate_backend`, and mutating `SELECT volatile_func()` calls are rejected with `0` upstream row or catalog changes.
  - [ ] Schema-level and column-level `GRANT SELECT` denials return readable siblings alongside explicit `permission_denied` metadata on restricted targets.

### UC-02: Bounded Sampling, Pushdown `EXPLAIN` Gate, Lossless Types & Lazy TOAST
- **Actor:** Data Analyst / Developer
- **Trigger:** User opens a large table, builds filter/sort/projection pipelines, or inspects wide `jsonb`/`bytea` cells (`base_inspector.yaml#14.1`).
- **Preconditions:** Active read-only PostgreSQL session; target table or view exists.
- **Observable Outcome:** Opening a `10,000,000`-row table transfers at most `SAMPLE_SIZE` (`100`) rows, preserves exact `bigint`/`numeric`/`timestamptz`/`NULL`/`""`, lazy-truncates cells above `64 KiB` with on-demand fetch, pushes down predicates into a single SQL query inspectable via `EXPLAIN`, and gates high-cost full collects.
- **Failure & Recovery:** Query timeouts or user cancellation dispatch `PQcancel`, preserve prior cached pipeline step samples, and report exact status.
- **Definition of Done:**
  - [ ] Opening a `10,000,000`-row table transfers at most `100` rows by default and stays within `O(window)` memory.
  - [ ] A `50 MB` `jsonb` or `bytea` cell renders as a `<= 64 KiB` lazy preview with `truncated: true` and `total_bytes` metadata until explicitly fetched.
  - [ ] `bigint > 2^53`, `numeric(20,6)`, `NULL`, and `""` emit with `0` rounding or coercion errors.
  - [ ] User cancel sends `PQcancel` within `1` second and leaves prior cached step samples intact.

### UC-03: Zero-Scan-First `meta.stats` Profiling & Deep JSONB Schema Inference
- **Actor:** Data Analyst / Developer
- **Trigger:** User invokes `Compute stats` or JSONB schema inference (`qol_inspector.yaml#Q7.1`).
- **Preconditions:** Active read-only PostgreSQL session; target table exists.
- **Observable Outcome:** Tier 1 emits column distributions from `pg_stats` at `0` table-scan cost with `last_analyze`; Tier 2 runs opt-in bounded streaming sketches with `k = 5` suppression of rare values; JSONB inference emits all observed nested paths, types, and presence ratios over the bounded sample.
- **Failure & Recovery:** Missing `pg_stats` or column-level privilege restrictions report `stats_unavailable` with exact reason instead of launching an unrequested full scan.
- **Definition of Done:**
  - [ ] Default `Compute stats` performs `0` sequential table scans and attaches `source: pg_stats` plus `last_analyze`.
  - [ ] Opt-in live profiling over `1,000,000` rows suppresses values occurring fewer than `5` times into `other` within fixed streaming memory.
  - [ ] JSONB schema inference outputs nested paths, observed scalar/null types, and presence ratio in `[json, yaml, tree, table]` lenses.

### UC-04: HA Topology, Lock-Tree X-Ray, Bloat/XID & Partition Health Audits
- **Actor:** Architect / DevOps / DBA / ETL Engineer
- **Trigger:** User opens cluster topology (`Q2.1`), lock-blocker tree (`Q3.1`), XID/index/bloat audit (`Q4.1`), or partition health audit (`Q5.1`).
- **Preconditions:** Active read-only PostgreSQL session (plus optional read-only Patroni REST / PgBouncer endpoints).
- **Observable Outcome:** Inspector builds a directed Primary -> Replica topology graph with IPs, lag, and per-replica storage/WAL footprint; resolves recursive `pg_blocking_pids` chains; ranks XID wraparound danger, unused/invalid indexes, and missing FK indexes; and flags missing upcoming partitions, default-partition spillover, and tables without primary keys.
- **Failure & Recovery:** Unavailable Patroni/PgBouncer endpoints or standby-only connections degrade cleanly per field without failing core PostgreSQL inspection.
- **Definition of Done:**
  - [ ] Topology discovery emits primary and standby nodes with IPs, replication lag, and storage/WAL footprint in `[json, yaml, graph, table]` lenses, degrading gracefully if Patroni or PgBouncer is absent.
  - [ ] Lock-tree X-Ray resolves multi-level blocker chains (`root -> waiter -> leaf`) and flags `idle in transaction` root blockers without issuing any kill command.
  - [ ] Audit views surface XID wraparound percentage, `idx_scan = 0` unused indexes, missing upcoming partitions, and `default` partition spillover using catalog-only reads.

### UC-05: Bidirectional FK Traversal & Cross-Environment Drift Diff
- **Actor:** Developer / Architect / Analyst
- **Trigger:** User jumps forward/backward across PostgreSQL FKs (`base_inspector.yaml#7.1`, `#14.1`) or compares two independent PostgreSQL Inspector snapshots (`qol_inspector.yaml#Q8.1`).
- **Preconditions:** Source table has FK metadata in `pg_constraint`; for drift diff, two independent read-only Inspectors have emitted catalog snapshots to the Supervisor.
- **Observable Outcome:** Forward FK jumps execute exact single/composite key pushdowns; reverse FK lists referencing tables first with `0` upfront child scans; Supervisor-level drift diff highlights missing indexes, column type mismatches, RLS gaps, and `pg_settings` differences without coupling Inspectors.
- **Failure & Recovery:** `NULL` FKs or concurrently deleted parent rows return non-destructive status notices and preserve current focus.
- **Definition of Done:**
  - [ ] Composite (`2+` column) forward FK jumps push down exact parameterized predicates and record return breadcrumbs.
  - [ ] Reverse FK inspection enumerates referencing tables from `pg_constraint` with `0` child scans before user selection.
  - [ ] Cross-environment drift diff executes on Supervisor RAM snapshots with `0` direct calls between Inspectors.

### UC-06: Safe Time-Window Delta Metrics & Watermark Tracking
- **Actor:** SRE / DevOps / DBA
- **Trigger:** User activates time-window telemetry (`Q1.1`, `Q1.2`) or indexed watermark tracking (`base_inspector.yaml#12.1`).
- **Preconditions:** Active read-only PostgreSQL session; poll interval satisfies environment policy (`>= 5s` on `prod`).
- **Observable Outcome:** Watermark trackers fetch strictly `WHERE id > $last` with `0` duplicate rows; `pg_stat_database` / `pg_stat_statements` snapshots feed the Supervisor RAM ring buffer to compute TPS, cache hit %, WAL rate, and top query deltas over the chosen window.
- **Failure & Recovery:** Poll intervals below the `prod` floor are rejected upfront; `3` consecutive timeouts pause tracking automatically while preserving collected RAM snapshots.
- **Definition of Done:**
  - [ ] Watermark refresh emits `0` previously fetched rows when upstream has no newer records.
  - [ ] Poll intervals under `5` seconds on `prod` profiles are rejected before any timer starts.
  - [ ] Three consecutive query timeouts pause polling automatically and retain all prior snapshots in Supervisor RAM.

### UC-07: Daily Developer Debugging, Query Inspection & Cross-Table Discovery
- **Actor:** Backend / Full-Stack Developer
- **Trigger:** Developer searches across tables/columns by UUID or business key, inspects parameterized SQL queries, compares `EXPLAIN` plans, jumps from query tables to DDL/indexes/constraints, or inspects edge values (`NaN`, `'infinity'`, `SQL_ASCII`, `WITH NO DATA` materialized views).
- **Preconditions:** Active read-only PostgreSQL session; developer has read permissions on target application schemas.
- **Observable Outcome:** Developer locates matching fields/records across schemas within bounded hits/timeouts, runs safe parameterized queries with exact line/column error reporting on SQL syntax or cast failures, inspects `EXPLAIN` (with `EXPLAIN ANALYZE` blocked on `prod` and opt-in on `dev` inside `BEGIN READ ONLY`), and jumps straight to table DDL, indexes, and FKs.
- **Failure & Recovery:** Syntax errors, `22P02` cast errors, division by zero, ambiguous columns, `lock_timeout` under concurrent DDL, or unpopulated materialized views report exact PostgreSQL SQLSTATE codes and preserve prior cached results.
- **Definition of Done:**
  - [ ] SQL syntax, bad cast (`22P02`), division-by-zero (`22012`), and ambiguous-column errors report the exact SQLSTATE and character offset while leaving prior cached steps intact.
  - [ ] `EXPLAIN ANALYZE` is refused on `prod` profiles even for pure `SELECT` statements, with `0` queries executed.
  - [ ] Unpopulated materialized views (`WITH NO DATA`) report `materialized_view_unpopulated` explicitly rather than returning a misleading `0`-row table.
  - [ ] Special PostgreSQL values (`NaN`, `Infinity`, `-Infinity`, `'infinity'` timestamps) serialize losslessly in `[json, yaml]` without crashing downstream Lenses.

### UC-08: Daily Data Analyst Exploration, Data-Quality Scanning & Supervisor Semi-Join Composition
- **Actor:** Data Analyst / Product Analyst
- **Trigger:** Analyst slices multi-million-row tables, joins Supervisor DataLake variables (`IN ($var)`) against PostgreSQL, explores column distributions via `pie`/`chart`/`analytics` lens bindings, audits JSONB type drift, and checks data-quality anomalies.
- **Preconditions:** Active read-only PostgreSQL session; optional Supervisor `$var` from another Inspector or previous step.
- **Observable Outcome:** Analyst explores distributions through zero-scan `pg_stats` + `lens_bindings`, runs bounded semi-join pushdowns (`IN ($var)`), detects JSONB type drift and trailing-whitespace anomalies on samples, and exports typed slices to Supervisor `$var` without lossy CSV/JSON coercion.
- **Failure & Recovery:** Type mismatches in `IN ($var)`, bind-parameter counts exceeding PostgreSQL's `65535` wire limit, `TABLESAMPLE` on views, or regex search cost spikes fail safely with clear remediation (batching, explicit cast, or `LIMIT` fallback) and zero partial corruption.
- **Definition of Done:**
  - [ ] Semi-join pushdowns with `> 65535` bind values either reject with `bind_parameter_limit_exceeded` or split into explicit bounded chunks without hitting PostgreSQL wire protocol failure.
  - [ ] Type mismatches between `$var` elements and target column types fail before execution with both source and target native types reported.
  - [ ] `TABLESAMPLE SYSTEM` requests against SQL views or CTEs fall back automatically to bounded `LIMIT 100` with `sampling_method: limit_fallback` metadata and `0` database errors instead of throwing `0A000`.

---

## Assumptions

- `[ASM-01]` Default `SAMPLE_SIZE` is `100` rows, default lazy TOAST cell preview cap is `64 KiB`, and default `prod` `statement_timeout` is `5000ms` unless overridden by profile.
- `[ASM-02]` Default live profiling privacy suppression threshold is `k = 5` occurrences per distinct value.
- `[ASM-03]` `EXPLAIN ANALYZE` is unconditionally disabled on `prod` profiles inside `inspector` because it executes the query and consumes server CPU/IO; on `dev` profiles it requires an explicit `allow_explain_analyze: true` flag and still executes strictly inside `BEGIN READ ONLY`.

## Contract Gaps

- `[CONTRACT-GAP-01]` **Tables without a Primary Key (`CAP-02` / `INV-02`):** PostgreSQL heap tables and SQL views can lack a `PRIMARY KEY` and contain identical duplicate rows. Platform decision needed on whether `meta.identity` should emit ephemeral `ctid` (`ephemeral: true`) or `identity: none` across all relational Inspectors.
- `[CONTRACT-GAP-02]` **PgBouncer Transaction Pooling & Session State (`CAP-01` / `CAP-08`):** Platform decision needed on whether `inspector/CONTRACT.md` should require transaction-scoped read-only/timeout settings (`BEGIN READ ONLY` + `SET LOCAL`) for all pooled SQL protocols rather than session-level setup on connect.

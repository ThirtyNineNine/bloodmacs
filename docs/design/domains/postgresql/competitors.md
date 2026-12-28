# Competitor Failure Audit: PostgreSQL Inspector

## Overview

This audit evaluates four widely used PostgreSQL tools against 100% read-only PostgreSQL inspection, multi-role QoL (HA Patroni/PgBouncer topology, lock-tree X-Ray, XID/bloat/partition audits, zero-scan `meta.stats`), and bounded resource execution.

---

### Competitor 1: JetBrains DataGrip
- **Category:** Commercial desktop database IDE (`JVM`)
- **Evidence:** `[OBSERVED]` `[DOCS]`
- **Strengths:**
  - Deep PostgreSQL schema introspection (`pg_catalog`, partitions, constraints, triggers), strong SQL navigation, and visual `EXPLAIN` plans.
  - Convenient forward foreign-key navigation and schema diff tool.
- **Problems:**
  - Heavy baseline RAM footprint (`1.5–4 GB` JVM heap) and UI freezes when opening wide `jsonb`/`bytea` cells or introspecting clusters with thousands of partitions. `[OBSERVED]`
  - Read-only protection is opt-in per data source rather than strict `BEGIN READ ONLY` by default, creating accidental production write hazards. `[DOCS]`
  - Lacks built-in HA Patroni/PgBouncer topology discovery, per-replica WAL/storage footprint comparison, recursive lock-tree X-Ray, and zero-scan `pg_stats` profiling composable into external DataLake joins. `[OBSERVED]`
- **Bloodmacs Delta:**
  - Enforces PgBouncer-safe `BEGIN READ ONLY` + `SET LOCAL` timeouts by default, `O(viewport)` streaming with `64 KiB` lazy TOAST previews, built-in multi-role QoL audits (`Q1..Q8`), and mandatory `[json, yaml]` composable output.

---

### Competitor 2: DBeaver (Community / Enterprise)
- **Category:** Cross-platform desktop database client (`Eclipse / JVM`)
- **Evidence:** `[OBSERVED]` `[COMMUNITY]`
- **Strengths:**
  - Wide DBMS support, integrated SSH tunnel UI, and basic ER diagram generation.
  - Configurable row fetch size for paginated table browsing.
- **Problems:**
  - Client-side sorting/filtering on partially fetched tables either silently sorts only the currently loaded `200`-row page or triggers an unguarded full table scan that exhausts JVM RAM. `[OBSERVED]` `[COMMUNITY]`
  - Canceling a slow PostgreSQL query frequently stalls the UI tab until JDBC timeout, leaving orphaned active queries on production servers. `[COMMUNITY]`
  - Does not provide Patroni/PgBouncer topology, XID wraparound / missing-FK-index / partition-gap audits, or sanitized `meta.stats` profiles for analytics Lenses and Generators. `[OBSERVED]`
- **Bloodmacs Delta:**
  - Explicit SQL pushdown with pre-scan `EXPLAIN` cost gate, deterministic `PQcancel` cancellation, cached reified pipeline steps, and full operational/analytical QoL pack (`Q1..Q8`).

---

### Competitor 3: pgAdmin 4
- **Category:** Official PostgreSQL web administration suite (`Python + Web UI`)
- **Evidence:** `[OBSERVED]` `[DOCS]`
- **Strengths:**
  - Broad PostgreSQL control-plane coverage (roles, tablespaces, replication status, `pg_stat_activity` dashboard, extensions).
  - Maintained alongside upstream PostgreSQL releases.
- **Problems:**
  - Rendering `50,000+` rows or multi-megabyte `jsonb` payloads inside the browser grid causes severe browser tab memory spikes and freezing. `[OBSERVED]`
  - Live server dashboard polling lacks a local Supervisor RAM ring buffer, configurable production poll-floor enforcement, and automatic consecutive-timeout backoff when monitoring overloaded servers. `[DOCS]`
  - No composable cross-source DataLake variables, no deep JSONB schema inference, and no Patroni + PgBouncer unified topology graph. `[OBSERVED]`
- **Bloodmacs Delta:**
  - Preserves 100% PostgreSQL DBA catalog coverage while running in native `O(viewport)` memory, adding unified Patroni/PgBouncer topology, JSONB schema inference, and safe delta telemetry with auto-pause.

---

### Competitor 4: `psql` CLI
- **Category:** Official PostgreSQL terminal client (`C / libpq`)
- **Evidence:** `[OBSERVED]` `[DOCS]`
- **Strengths:**
  - Minimal RAM footprint, instant startup, deterministic `Ctrl-C` (`PQcancel`), and lossless PostgreSQL type formatting.
  - Native `\d+` introspection and scriptable stdout piping.
- **Problems:**
  - Gathering HA topology, per-replica storage footprint, recursive lock trees, XID wraparound, or effective transitive permissions requires memorizing and manually running 10–15 complex catalog SQL queries. `[OBSERVED]`
  - Wide tables (`30+` columns) and nested `jsonb` degrade into unreadable wrapped ASCII with no structured `[json, yaml]` schema/metadata emitted for visual Lenses or cross-source joins. `[OBSERVED]`
  - Isolated per-connection vault secrets and SSH/VPN tunnels must be stitched together externally per shell session. `[COMMUNITY]`
- **Bloodmacs Delta:**
  - Matches `psql`'s lean resource floor, lossless types, and `PQcancel` reliability while packaging 100% catalog + multi-role QoL superpowers into structured `[json, yaml, ...]` streams with isolated vault/tunnel profiles.

---

## Comparative Matrix

| Competitor | PgBouncer-Safe Default RO | `O(viewport)` + Lazy TOAST | Patroni / PgBouncer Topology | Lock-Tree, XID & Partition Audits | `pg_stats` + JSONB Schema QoL | Mandatory `[json, yaml]` Composable Output |
|---|---|---|---|---|---|---|
| **DataGrip** | No (opt-in) | Partial (JVM spikes) | No | Partial (manual SQL) | No | No |
| **DBeaver** | No (opt-in) | Partial (sort/scan trap) | No | No | No | Export only |
| **pgAdmin 4** | No (opt-in) | No (browser freezes) | Partial (basic slots) | Partial (manual SQL) | Raw stats only | Export only |
| **`psql` CLI** | No (role-dependent) | Yes (`FETCH_COUNT`) | Manual SQL + curl | Manual SQL | Manual SQL | Plain text only |
| **Bloodmacs PostgreSQL Inspector** | **Yes (`INV-01`)** | **Yes (`64 KiB` lazy cap)** | **Yes (`Q2.1`)** | **Yes (`Q3..Q6`)** | **Yes (`Q7.1`)** | **Yes (`lenses.yaml`)** |

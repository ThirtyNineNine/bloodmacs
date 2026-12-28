Feature: PostgreSQL Read-Only Inspector Behavioral Contract
  Complete behavioral specification for PostgreSQL Inspector covering 100%
  read-only native capabilities (base_inspector.yaml) and multi-role QoL
  superpowers (qol_inspector.yaml). Universal failure scenarios are shared
  from docs/design/common/generic-failures.feature.

  Background:
    Given a PostgreSQL connection profile "prod-orders" is configured with vault credentials and an isolated SSH tunnel

  # --- UC-01: Safe PgBouncer-Aware Read-Only Connection & Catalog Introspection ---

  @happy @UC-01 @INV-01 @INV-02 @PG-CONN-01
  Scenario: Establish read-only session with safety timeouts and introspect full catalog in JSON and YAML lenses
    Given the vault is unlocked and the "prod-orders" PostgreSQL server is reachable via its isolated tunnel
    When the user opens the "prod-orders" PostgreSQL Inspector
    Then every read transaction begins with BEGIN READ ONLY, SET LOCAL statement_timeout = 5000ms, and SET LOCAL lock_timeout = 500ms
    And the Inspector emits server identity, pg_settings, databases, schemas, tables, views, indexes, constraints, roles, and pg_stat_activity with provenance metadata
    And every structured catalog output is viewable in both json and yaml lenses from lenses.yaml

  @edge @security @UC-01 @INV-01 @PG-PGBOUNCER-01
  Scenario: Enforce transaction-scoped read-only and timeout guards through PgBouncer transaction pooling
    Given the "prod-orders" endpoint routes through PgBouncer in transaction pooling mode
    When the user runs two consecutive catalog and table reads over pooled backend connections
    Then each read explicitly wraps inside BEGIN READ ONLY with SET LOCAL statement_timeout and SET LOCAL lock_timeout instead of relying on session-level SET
    And pooled backend reuse never drops read-only or timeout protection on the second read

  @bad @security @UC-01 @INV-01 @PG-RO-01
  Scenario Outline: Reject explicit mutating SQL and admin termination commands in Read-Only Inspector
    Given an active read-only "prod-orders" PostgreSQL Inspector session
    When the user attempts to execute "<statement>" inside the Inspector
    Then the Inspector rejects execution with a read-only policy refusal pointing to postgresql-mutator
    And zero rows, schemas, or backend sessions are modified on PostgreSQL

    Examples:
      | statement                                       |
      | DELETE FROM orders WHERE id = 42                |
      | UPDATE users SET active = false WHERE id = 7    |
      | DROP TABLE audit_log                            |
      | SELECT pg_terminate_backend(12345)              |

  @bad @security @UC-01 @INV-01 @PG-VOLATILE-01
  Scenario: Block hidden mutation inside SELECT volatile_func() via server-enforced BEGIN READ ONLY
    Given table "public.audit_log" has 100 rows and a PL/pgSQL volatile function "public.mutate_audit()" performs an INSERT
    When the user executes "SELECT public.mutate_audit()" inside the Read-Only PostgreSQL Inspector
    Then PostgreSQL aborts the transaction with a read-only transaction violation and the Inspector reports "read_only_mutation_blocked"
    And table "public.audit_log" still contains exactly 100 rows

  @bad @security @UC-01 @INV-01 @PG-VAULT-01
  Scenario: Fail closed when credential vault is locked (implements GEN-AUTH-01)
    Given the credential vault for "prod-orders" is locked
    When the user opens the "prod-orders" PostgreSQL Inspector
    Then the Inspector refuses to open a network socket and reports "vault_secret_unavailable"
    And zero plaintext secrets appear in logs, error notices, or workspace history

  @bad @UC-01 @INV-06 @PG-PERM-01
  Scenario: Surface schema-level permission denials without aborting readable schemas (implements GEN-PERM-01)
    Given the database role has SELECT on schema "public" but lacks USAGE on schema "billing_private"
    When the user introspects the "prod-orders" catalog
    Then the Inspector returns complete metadata for all objects in schema "public"
    And schema "billing_private" is listed with an explicit "permission_denied" status instead of being silently omitted

  @bad @edge @UC-01 @INV-06 @PG-COLGRANT-01
  Scenario: Handle column-level GRANT SELECT restrictions without failing readable columns
    Given table "public.customers" grants SELECT on columns "id, country" to role "bi_reader" but denies column "tax_id"
    When role "bi_reader" inspects "public.customers" metadata and rows
    Then the Inspector emits values for permitted columns "id" and "country" and marks column "tax_id" as "column_permission_denied"
    And zero unauthorized values from "tax_id" are queried or leaked

  @recovery @UC-01 @INV-04 @INV-06 @PG-TUNNEL-01
  Scenario: Recover cleanly when isolated SSH tunnel drops mid-session (implements GEN-NET-02)
    Given an active "prod-orders" PostgreSQL Inspector session with cached catalog metadata in RAM
    When the isolated SSH tunnel drops mid-session
    Then the Inspector marks connection status "tunnel_disconnected" while keeping cached catalog metadata readable in RAM
    And reconnecting after network recovery re-establishes the isolated tunnel with BEGIN READ ONLY and timeout guards

  # --- UC-02: Bounded Sampling, Pushdown EXPLAIN Gate, Lossless Types & Lazy TOAST ---

  @happy @scale @UC-02 @INV-03 @PG-SAMPLE-01
  Scenario: Opening a 10-million-row table transfers at most SAMPLE_SIZE rows in bounded O(window) memory
    Given table "public.events" contains 10000000 rows
    When the user opens "public.events" with default SAMPLE_SIZE 100
    Then the Inspector transfers at most 100 rows from PostgreSQL
    And memory usage remains bounded to the active stream window and cached sample within the Supervisor RAM ceiling
    And stream metadata marks "sampled: true" with estimated row count from pg_class

  @happy @UC-02 @INV-03 @PG-PUSHDOWN-01
  Scenario: Push down filter, projection, sort, and limit into a single SQL query with explain
    Given table "public.orders" is open in the PostgreSQL Inspector
    When the user applies filter "status = 'paid'", projects "id, total_amount", sorts by "created_at DESC", and requests explain
    Then the Inspector displays one pushed-down SQL query containing WHERE, SELECT id, total_amount, ORDER BY created_at DESC, and LIMIT
    And zero full-table rows are fetched prior to explicit execution

  @edge @UC-02 @INV-02 @PG-TYPES-01
  Scenario Outline: Preserve lossless PostgreSQL scalar types and NULL versus empty string distinction
    Given table "public.typed_values" contains column "<column>" with raw PostgreSQL value "<raw_value>" of type "<pg_type>"
    When the user inspects that row in the PostgreSQL Inspector
    Then the emitted typed value preserves exact representation "<expected_repr>" with native type metadata "<pg_type>"
    And zero numeric rounding or string coercion occurs

    Examples:
      | column      | raw_value                  | pg_type      | expected_repr              |
      | snowflake   | 9007199254740993123        | bigint       | 9007199254740993123        |
      | amount      | 12345678901234.567890      | numeric      | 12345678901234.567890      |
      | empty_note  | ""                         | text         | empty string ""            |
      | null_note   | NULL                       | text         | typed NULL                 |
      | created_at  | 2026-12-28T19:30:00+03:00  | timestamptz  | 2026-12-28T19:30:00+03:00  |

  @edge @scale @UC-02 @INV-02 @INV-03 @PG-TOAST-01
  Scenario: Lazy-truncate oversized 50 MB TOAST JSONB or bytea cell to preserve bounded O(window) memory
    Given table "public.payloads" contains a row whose jsonb column "body" is 52428800 bytes in size
    When the user reads "public.payloads" under default bounded inspection
    Then the Inspector fetches at most a 64 KiB prefix preview for "body" with metadata "truncated: true" and "total_bytes: 52428800"
    And stream memory remains bounded to O(window) until the caller explicitly requests full cell streaming

  @bad @UC-02 @INV-03 @PG-EXPLAIN-GATE-01
  Scenario: Gate high-cost full collect with EXPLAIN plan warning before scanning production table
    Given an unindexed predicate on "public.events" produces an EXPLAIN cost exceeding the "prod-orders" threshold
    When the user triggers explicit full collect on that predicate
    Then the Inspector halts before scanning and displays the EXPLAIN plan and estimated cost warning
    And zero sequential table scan queries execute until the user narrows the predicate or explicitly confirms override

  @bad @recovery @UC-02 @INV-04 @PG-TIMEOUT-01
  Scenario: Enforce statement_timeout on slow query and preserve prior cached pipeline step (implements GEN-TIMEOUT-01)
    Given pipeline step 1 holds a cached 100-row sample of "public.orders"
    And a subsequent filter query on "public.orders" exceeds SET LOCAL statement_timeout 5000ms
    When PostgreSQL aborts the query on timeout
    Then the Inspector reports "statement_timeout_exceeded" with the failing predicate
    And pipeline step 1 retains its cached 100-row sample untouched

  @recovery @scale @UC-02 @INV-04 @PG-CANCEL-01
  Scenario: Cancel in-flight streaming query deterministically via PQcancel (implements GEN-CANCEL-01)
    Given an explicit collect query is streaming rows from "public.events"
    When the user triggers cancel
    Then the Inspector dispatches a PostgreSQL PQcancel request within 1 second and closes the cursor
    And interactive input remains unblocked with zero corrupted partial rows committed

  @edge @UC-02 @INV-06 @PG-EMPTY-NOPK-01
  Scenario: Handle empty table and table without PRIMARY KEY explicitly
    Given table "public.scratch_import" has 0 rows and no PRIMARY KEY constraint
    When the user opens "public.scratch_import"
    Then the Inspector emits an empty typed sequence with complete column schema metadata
    And stream metadata explicitly reports "has_primary_key: false"

  # --- UC-03: Zero-Scan-First meta.stats & Deep JSONB Schema Inference ---

  @happy @UC-03 @INV-03 @PG-STATS-01
  Scenario: Compute column meta.stats from pg_stats at zero table-scan cost
    Given table "public.orders" has fresh planner statistics in pg_stats
    When the user triggers "Compute stats" on "public.orders"
    Then the Inspector emits null ratios, distinct estimates, histogram bounds, and top-K values from pg_stats with 0 sequential table scans
    And emitted meta.stats includes "source: pg_stats" and the last_analyze timestamp

  @bad @UC-03 @INV-03 @INV-06 @PG-STATS-UNAVAIL-01
  Scenario: Refuse silent full scan when pg_stats is missing or hidden by column privileges
    Given table "public.un_analyzed_logs" has no readable rows in pg_stats
    When the user triggers default "Compute stats" on "public.un_analyzed_logs"
    Then the Inspector reports "stats_unavailable" with the exact cause and offers opt-in bounded streaming profiling
    And zero full sequential table scans execute automatically

  @security @scale @UC-03 @INV-02 @PG-STATS-PII-01
  Scenario: Bounded live profiling suppresses rare production values to prevent PII leakage
    Given table "public.customers" has 1000000 rows including 2 unique VIP email addresses occurring once each
    When the user explicitly runs bounded live streaming profiling with suppression threshold k = 5
    Then profiling completes in fixed streaming memory without holding all 1000000 rows in RAM
    And emitted meta.stats excludes both unique email addresses and buckets frequencies below 5 under "other"

  @happy @UC-03 @INV-02 @PG-JSONB-01
  Scenario: Infer nested JSONB schema paths, observed types, and presence ratios from bounded sample
    Given table "public.orders" has a jsonb column "metadata" with heterogeneous nested objects across its 100-row sample
    When the user runs JSONB schema inference on "public.orders.metadata"
    Then the Inspector emits all observed nested JSON paths, value types including null, and presence ratios
    And output is viewable in json, yaml, tree, and table lenses

  @bad @edge @UC-03 @INV-06 @PG-JSONB-BAD-01
  Scenario: Handle JSONB inference gracefully when sampled column contains only NULL values
    Given table "public.orders" has a 100-row sample where every value of column "metadata" is typed NULL
    When the user runs JSONB schema inference on "public.orders.metadata"
    Then the Inspector reports "no_non_null_jsonb_values_in_sample" with null_ratio 1.0 instead of failing
    And other column statistics on "public.orders" remain intact and readable

  # --- UC-04: HA Topology, Lock-Tree X-Ray, Bloat/XID & Partition Health Audits ---

  @happy @UC-04 @INV-02 @INV-06 @PG-TOPO-01
  Scenario: Build HA cluster topology graph with replica lag and storage footprint, degrading cleanly without Patroni
    Given "prod-orders" primary has 2 active streaming standbys in pg_stat_replication and 1 inactive logical slot retaining 17 GiB of WAL
    And the optional Patroni REST endpoint is unreachable
    When the user runs HA topology discovery
    Then the Inspector emits primary and replica nodes with client IPs, sync state, replay lag, and WAL/storage footprint viewable in json, yaml, and graph lenses
    And the unavailable Patroni endpoint is reported as "patroni_unavailable" without failing core PostgreSQL topology output

  @bad @edge @UC-04 @INV-06 @PG-STANDBY-TOPO-01
  Scenario: Handle standby-only connection safely without calling primary-only pg_current_wal_lsn
    Given the Inspector connects directly to a read-only standby where pg_is_in_recovery is true and pg_stat_replication is empty
    When the user runs HA topology and storage footprint discovery
    Then the Inspector uses pg_last_wal_replay_lsn instead of pg_current_wal_lsn and reports node role "standby" with "primary_topology_unavailable_from_standby"
    And zero PostgreSQL recovery-mode SQL errors occur while local standby size metrics remain readable

  @bad @security @UC-04 @INV-06 @PG-REPL-SLOT-DENIED-01
  Scenario: Degrade cleanly when non-privileged role cannot read pg_stat_replication or pg_replication_slots
    Given the connected PostgreSQL role lacks pg_monitor and REPLICATION privileges
    When the user runs HA topology discovery
    Then the Inspector flags replication views with "permission_denied" instead of aborting cluster inspection
    And permitted server identity and database size metrics still emit cleanly in json and yaml lenses

  @happy @UC-04 @INV-01 @PG-LOCKTREE-01
  Scenario: Build recursive lock-blocker tree and highlight idle-in-transaction root blockers
    Given session PID 48219 is "idle in transaction" holding a relation lock that blocks PID 48301 which in turn blocks PID 48315
    When the user runs Lock-Tree X-Ray
    Then the Inspector outputs the ordered blocker tree "48219 -> 48301 -> 48315" with wait durations and query previews
    And zero session termination commands are issued by the Inspector

  @happy @UC-04 @INV-03 @PG-XID-01
  Scenario: Audit XID wraparound age, unused indexes, invalid indexes, and missing FK indexes via catalog reads
    Given table "public.events" has relfrozenxid age at 75 percent of wraparound and 1 unused 12 GiB non-unique index
    When the user runs the storage, index, and vacuum health audit
    Then the Inspector ranks XID wraparound risk, unused indexes, invalid indexes, and unindexed foreign keys using catalog queries only
    And zero full-table bloat scans execute unless explicitly requested

  @happy @edge @UC-04 @INV-01 @PG-SEQ-01
  Scenario: Audit int4 sequence exhaustion risk via pg_sequences without calling nextval
    Given integer sequence "public.legacy_ticket_id_seq" has last_value 1920000000 out of max_value 2147483647
    When the user runs the sequence exhaustion audit
    Then the Inspector reports exhaustion percentage 89.41 percent in json, yaml, and table lenses
    And zero nextval or setval calls execute so last_value remains exactly 1920000000

  @happy @edge @UC-04 @INV-06 @PG-PART-01
  Scenario: Detect missing upcoming monthly partition and default-partition spillover on partitioned table
    Given partitioned table "public.orders" has monthly RANGE partitions ending this month and 48200 rows spilled into "orders_default"
    When the user runs the ETL partitioning health audit
    Then the Inspector flags "missing_next_window" for next month and reports 48200 rows in "orders_default"
    And the audit completes via catalog metadata without scanning partition rows

  # --- UC-05: Bidirectional FK Traversal & Cross-Environment Drift Diff ---

  @happy @UC-05 @INV-02 @INV-05 @PG-FK-FWD-01
  Scenario: Traverse forward across composite foreign key using parameterized pushdown
    Given row "order_items(tenant_id=7, order_id=991)" is focused with composite FK metadata referencing "orders(tenant_id, id)"
    When the user triggers forward FK traversal
    Then the Inspector opens "public.orders" filtered by pushed-down predicate "tenant_id = 7 AND id = 991"
    And the navigation breadcrumb records the origin row for one-step return

  @happy @UC-05 @INV-03 @INV-05 @PG-FK-REV-01
  Scenario: Reverse FK traversal lists referencing tables from pg_constraint before scanning any child table
    Given row "users(id=42)" is focused and referenced by foreign keys from "orders", "invoices", and "audit_events"
    When the user triggers reverse FK traversal
    Then the Inspector lists all 3 referencing tables from pg_constraint with zero upfront child-table queries
    And choosing "orders" executes bounded pushdown "WHERE user_id = 42 LIMIT 100"

  @edge @UC-05 @INV-06 @PG-FK-NULL-01
  Scenario: Handle NULL foreign key gracefully without issuing a database query
    Given row "orders(id=500)" has column "coupon_id" equal to typed NULL
    When the user triggers forward FK traversal on "coupon_id"
    Then the Inspector reports "null_foreign_key" without sending a query to PostgreSQL
    And focus stays on "orders(id=500)"

  @edge @UC-05 @INV-06 @PG-FK-DEL-01
  Scenario: Handle concurrently deleted foreign-key parent row without corrupting origin sample
    Given row "orders(id=501)" references "users(id=88)" which was deleted concurrently after sampling
    When the user triggers forward FK traversal to "users(id=88)"
    Then the Inspector reports "referenced_row_not_found" with missing key "id=88"
    And the origin sample in "orders" stays intact

  @happy @isolation @UC-05 @INV-05 @PG-DRIFT-01
  Scenario: Diff staging and production PostgreSQL snapshots via Supervisor without Inspector coupling
    Given two independent read-only PostgreSQL Inspectors have emitted catalog and pg_settings snapshots for "staging" and "prod" to Supervisor RAM
    When the user runs cross-environment drift diff
    Then the diff reports missing indexes, column type mismatches, and pg_settings deltas viewable in json, yaml, and diff lenses
    And neither PostgreSQL Inspector directly connects to or queries the other Inspector

  @bad @isolation @UC-05 @INV-05 @INV-06 @PG-DRIFT-STALE-01
  Scenario: Refuse misleading drift diff when one environment snapshot is incomplete or disconnected
    Given the "staging" PostgreSQL snapshot is complete in Supervisor RAM while the "prod" snapshot failed mid-introspection due to tunnel drop
    When the user attempts cross-environment drift diff
    Then the Supervisor refuses to emit a partial misleading diff and reports "incomplete_snapshot: prod"
    And the complete "staging" snapshot remains intact in RAM without triggering queries against either Inspector

  @isolation @UC-05 @INV-05 @PG-DECOUPLED-01
  Scenario: PostgreSQL Inspector emits raw technology metadata without invoking other Inspectors or business aliases
    Given row "audit_log(id=9)" contains text column "k8s_pod_name" with value "billing-api-7f9c"
    When PostgreSQL Inspector emits that row to the Supervisor
    Then the record preserves raw column name "k8s_pod_name" with native PostgreSQL metadata and zero calls to any Kubernetes Inspector
    And zero business aliases are embedded inside the PostgreSQL Inspector

  # --- UC-06: Safe Time-Window Delta Metrics & Watermark Tracking ---

  @happy @UC-06 @INV-03 @PG-WATERMARK-01
  Scenario: Track indexed watermark table incrementally with zero duplicate rows
    Given live delta tracking is active on "public.events" with indexed watermark "id" at 10500
    When 3 new rows with ids 10501 through 10503 arrive and the next poll tick fires
    Then the Inspector queries strictly "WHERE id > 10500 ORDER BY id ASC" and emits only those 3 new rows to Supervisor RAM
    And when no newer rows arrive on the following tick, 0 duplicate rows are emitted

  @bad @UC-06 @INV-03 @PG-POLL-FLOOR-01
  Scenario: Reject poll interval below production policy floor
    Given the "prod-orders" profile enforces a minimum poll interval of 5 seconds
    When the user attempts to start a 1-second live telemetry tracker on pg_stat_database
    Then the Inspector rejects the 1-second interval citing the 5-second production floor
    And zero background polling schedules are started

  @bad @recovery @UC-06 @INV-04 @INV-06 @PG-POLL-PAUSE-01
  Scenario: Auto-pause live telemetry after 3 consecutive timeouts while retaining RAM history (implements GEN-POLL-01)
    Given live telemetry tracking on pg_locks has already stored 12 snapshots in Supervisor RAM
    When the next 3 consecutive poll ticks fail with statement_timeout
    Then the Inspector pauses background polling automatically and reports "tracker_paused_after_failures"
    And all 12 prior snapshots remain intact in Supervisor RAM

  @bad @UC-06 @INV-06 @PG-STAT-STMTS-01
  Scenario: Degrade cleanly when pg_stat_statements extension is not installed
    Given the target PostgreSQL database does not have extension "pg_stat_statements" installed
    When the user requests top query performance deltas
    Then the Inspector reports "extension_not_installed: pg_stat_statements" without aborting other telemetry views
    And database-level pg_stat_database metrics remain fully readable

  # --- UC-07: Daily Developer Debugging, Query Inspection & Cross-Table Discovery ---

  @happy @UC-07 @INV-02 @PG-DEV-SEARCH-01
  Scenario: Developer searches across application schemas for a UUID and jumps to table DDL and indexes
    Given schemas "public" and "billing" contain 40 tables with indexed uuid columns
    When the developer runs a bounded value search for UUID "550e8400-e29b-41d4-a716-446655440000"
    Then the Inspector streams matching table hits with canonical URIs in json, yaml, and table lenses
    And selecting a hit opens the table DDL, column definitions, and indexes from catalog metadata

  @bad @UC-07 @INV-06 @PG-SQL-SYNTAX-01
  Scenario: Report exact SQLSTATE and character position on invalid SQL syntax without losing cached step
    Given pipeline step 1 holds a valid 100-row sample of "public.orders"
    When the developer submits malformed read-only SQL "SELECT id, FROM public.orders"
    Then the Inspector reports SQLSTATE "42601" with exact error offset pointing to "FROM"
    And pipeline step 1 retains its cached 100-row sample untouched

  @bad @UC-07 @INV-06 @PG-MISSING-OBJ-01
  Scenario: Report missing relation or search_path mismatch with candidate schema suggestions
    Given table "invoices" exists in schema "billing" but current search_path is only "public"
    When the developer queries "SELECT * FROM invoices LIMIT 10"
    Then the Inspector reports SQLSTATE "42P01" ("relation invoices does not exist") and lists matching candidate "billing.invoices" from catalog metadata
    And zero side effects or search_path mutations are applied automatically

  @bad @UC-07 @INV-02 @PG-BAD-CAST-01
  Scenario: Reject invalid input syntax for typed filter parameter cleanly
    Given column "public.orders.user_id" has native type "uuid"
    When the developer filters by "user_id = 'not-a-valid-uuid'"
    Then the Inspector reports SQLSTATE "22P02" ("invalid input syntax for type uuid") with the offending filter value
    And the previous valid table sample stays intact without corrupting active filters

  @bad @UC-07 @INV-06 @PG-ARITH-ERR-01
  Scenario: Surface runtime division-by-zero error in read-only computed query without aborting session
    Given table "public.metrics" contains a row with denominator column "calls" equal to 0
    When the developer runs "SELECT total_ms / calls FROM public.metrics LIMIT 100"
    Then the Inspector reports SQLSTATE "22012" ("division by zero") and rolls back the read-only transaction cleanly
    And the connection remains usable for subsequent queries without requiring reconnect

  @bad @UC-07 @INV-06 @PG-AMBIG-COL-01
  Scenario: Report ambiguous column reference in read-only join query cleanly
    Given tables "public.orders" and "public.users" both define column "created_at"
    When the developer runs "SELECT created_at FROM public.orders JOIN public.users ON orders.user_id = users.id LIMIT 10"
    Then the Inspector reports SQLSTATE "42702" ("column reference created_at is ambiguous")
    And zero partial rows are emitted into the result stream

  @bad @recovery @UC-07 @INV-04 @PG-LOCK-TIMEOUT-01
  Scenario: Abort cleanly on lock_timeout when target table holds an AccessExclusiveLock during DDL
    Given another session holds an AccessExclusiveLock on "public.orders" during an ALTER TABLE migration
    When the developer opens "public.orders" under SET LOCAL lock_timeout = 500ms
    Then the Inspector aborts within 500ms reporting SQLSTATE "55P03" ("lock_timeout_exceeded") and links to Lock-Tree X-Ray
    And previously cached samples of "public.orders" remain readable in Supervisor RAM

  @bad @security @UC-07 @INV-01 @PG-EXPLAIN-ANALYZE-PROD-01
  Scenario: Refuse EXPLAIN ANALYZE on production profile even for pure SELECT statements
    Given the "prod-orders" profile is tagged environment "prod"
    When the developer attempts to run "EXPLAIN (ANALYZE, BUFFERS) SELECT * FROM public.orders WHERE status = 'paid'"
    Then the Inspector refuses execution with "explain_analyze_forbidden_on_prod" and offers non-executing EXPLAIN instead
    And zero query execution or buffer reads occur on PostgreSQL

  @bad @security @UC-07 @INV-01 @PG-NEXTVAL-RO-01
  Scenario: Block sequence advancement via nextval inside a Read-Only SELECT
    Given sequence "public.orders_id_seq" has last_value 14209881
    When the developer executes "SELECT nextval('public.orders_id_seq')" in the Read-Only Inspector
    Then PostgreSQL aborts inside BEGIN READ ONLY and the Inspector reports "read_only_mutation_blocked"
    And sequence "public.orders_id_seq" remains at last_value 14209881

  @bad @edge @UC-07 @INV-06 @PG-MATVIEW-UNPOP-01
  Scenario: Flag unpopulated materialized view (WITH NO DATA) explicitly instead of showing a fake empty table
    Given materialized view "analytics.mv_pending_build" was created WITH NO DATA (relispopulated = false)
    When the developer opens "analytics.mv_pending_build"
    Then the Inspector reports "materialized_view_unpopulated" (SQLSTATE 55000) alongside its SQL definition
    And the Inspector does not pretend the view contains 0 valid rows and never executes REFRESH MATERIALIZED VIEW

  @bad @edge @UC-07 @INV-02 @PG-INFINITY-01
  Scenario: Handle PostgreSQL NaN and Infinity values safely when emitting JSON and YAML lenses
    Given table "public.forecasts" contains numeric value "NaN", float8 "Infinity", and timestamptz "infinity"
    When the developer inspects "public.forecasts" in json and yaml lenses
    Then the Inspector emits lossless typed sentinel representations with native type metadata instead of failing JSON serialization
    And zero numeric values are silently coerced to null or dropped

  @bad @edge @UC-07 @INV-06 @PG-ENCODING-ERR-01
  Scenario: Surface invalid UTF-8 byte sequence in legacy SQL_ASCII database without crashing stream
    Given a legacy PostgreSQL database uses SQL_ASCII encoding and row 5 contains raw invalid UTF-8 bytes 0xFF 0xFE
    When the developer inspects rows 1 through 10
    Then rows 1 through 4 and 6 through 10 emit complete typed data normally
    And row 5 emits an explicit "encoding_decode_error" marker with hex byte metadata instead of aborting the batch

  @bad @security @UC-07 @INV-01 @PG-SECRET-REDACT-01
  Scenario: Redact FDW user-mapping passwords and refuse pg_authid password-hash queries
    Given a foreign server user mapping contains an authentication password option
    When the developer inspects FDW mappings or queries pg_authid
    Then FDW password options emit as "<redacted>" and pg_authid access is refused with "secret_catalog_restricted"
    And zero password hashes or plaintext secrets enter emitted output or RAM cache

  # --- UC-08: Daily Data Analyst Exploration, Quality Scanning & Semi-Join Composition ---

  @happy @UC-08 @INV-02 @INV-05 @PG-ANALYST-SEMIJOIN-01
  Scenario: Analyst joins Supervisor variable $k8s_pods into PostgreSQL audit_log via pushed-down IN filter
    Given Supervisor variable "$k8s_pods" holds 12 pod names emitted by a separate Kubernetes Inspector
    When the analyst binds "$k8s_pods.name" onto "public.audit_log.pod_name"
    Then PostgreSQL Inspector pushes down a parameterized "WHERE pod_name = ANY($1)" predicate bounded by SAMPLE_SIZE
    And emitted rows include lens_bindings for table, pie, and analytics lenses without PostgreSQL Inspector knowing Kubernetes

  @bad @UC-08 @INV-02 @PG-SEMIJOIN-TYPE-01
  Scenario: Reject Supervisor semi-join pushdown when variable type mismatches target PostgreSQL column type
    Given Supervisor variable "$service_names" contains text strings while target column "public.orders.id" is bigint
    When the analyst attempts to bind "$service_names" onto "public.orders.id"
    Then the Inspector rejects the pushdown before querying with "semi_join_type_mismatch: text vs bigint"
    And zero malformed SQL queries are sent to PostgreSQL

  @bad @scale @UC-08 @INV-03 @PG-BIND-LIMIT-01
  Scenario: Guard against PostgreSQL 65535 wire bind-parameter limit on oversized Supervisor variable join
    Given Supervisor variable "$user_ids" contains 80000 integer IDs exceeding the 65535 bind-parameter protocol limit
    When the analyst binds "$user_ids" onto "public.orders.user_id"
    Then the Inspector halts before failing on the wire protocol and reports "bind_parameter_limit_exceeded" with explicit array-parameter or chunked-batch options
    And zero truncated partial semi-join results are returned silently

  @bad @edge @UC-08 @INV-03 @PG-TABLESAMPLE-VIEW-01
  Scenario: Fall back safely from TABLESAMPLE SYSTEM when target is a SQL view or CTE
    Given "analytics.v_active_orders" is a regular SQL view where PostgreSQL rejects TABLESAMPLE with SQLSTATE 0A000
    When the analyst requests a 100-row sample of "analytics.v_active_orders"
    Then the Inspector detects relkind "v" and executes bounded LIMIT 100 instead of invalid TABLESAMPLE SQL
    And stream metadata reports "sampling_method: limit_fallback" with zero database errors

  @bad @scale @UC-08 @INV-03 @PG-REGEX-GATE-01
  Scenario: Gate unindexed leading-wildcard regex search on huge table before scanning
    Given table "public.events" has 10000000 rows and no pg_trgm index on text column "message"
    When the analyst searches "message ~ '.*timeout.*'" across the full table
    Then the Inspector halts at the EXPLAIN cost gate warning of a full sequential scan and offers bounded sample search instead
    And zero unguarded sequential scans execute on production

  @bad @recovery @UC-08 @INV-06 @PG-SEARCH-TIMEOUT-01
  Scenario: Return explicit partial-result notice when cross-table value search hits statement_timeout
    Given a cross-table search spans 20 tables and table 8 exceeds SET LOCAL statement_timeout 5000ms
    When the timeout triggers on table 8
    Then the Inspector returns all verified hits from tables 1 through 7 with "truncated: true" and marks table 8 as "timed_out"
    And tables 9 through 20 are marked "not_scanned" rather than falsely reported as having 0 matches

  @bad @edge @UC-08 @INV-06 @PG-CURSOR-STALE-01
  Scenario: Handle deleted keyset anchor row cleanly when paging forward across live table
    Given the analyst paged to keyset cursor "id > 10500" and row 10500 was deleted concurrently on PostgreSQL
    When the analyst requests the next page of 100 rows
    Then the Inspector advances cleanly from keyset predicate "id > 10500" without throwing a missing-anchor error and flags "live_drift_possible"
    And zero duplicate rows from the previous page are emitted

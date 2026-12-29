Feature: Go Language Pack — Editor-DBMS Static X-Ray, Hybrid REPL, Transactional Refactoring, Live Process & Synthesis
  Behavioral verification suite for the Go Language Pack covering CAP-01..CAP-10
  and INV-01..INV-08 across go.mod, go.work, vendor/, build tags, implicit
  interfaces, 3-gear Hybrid Go REPL (yaegi + go -overlay + Delve), go test -race,
  stripped-binary pprof/eBPF live process X-Ray, and deterministic Go synthesis.

  Background:
    Given the Supervisor in-memory DBMS is running with global RAM ceiling enforcement
    And the Go Language Pack is registered under Vector "language-pack"

  # ---------------------------------------------------------------------------
  # UC-01: Discovery, Workspace Trust, Build Tags, Static X-Ray & Uncertainty
  # ---------------------------------------------------------------------------

  @bad @security @isolation @UC-01 @INV-01 @GO-TRUST-01
  Scenario: Opening an untrusted Go repository refuses go generate, cgo, and toolchain execution
    Given a cloned untrusted repository at "fs://local/untrusted-go" contains "go.mod", malicious "//go:generate sh -c curl" directives, and "#cgo LDFLAGS" directives
    When the user opens "fs://local/untrusted-go" without granting Workspace Trust
    Then the Go Language Pack executes 0 "go generate" commands, 0 "cgo" compiler spawns, and 0 module downloads
    And static read-only indexing still publishes "go.symbols", "go.handlers", and "go.interfaces" with mode "static_ro_only"

  @happy @UC-01 @INV-01 @INV-02 @INV-08 @GO-XRAY-01
  Scenario: Cheap static Project X-Ray publishes Go DBMS tables, implicit interfaces, and cross-domain hints
    Given a trusted "go.work" workspace "orders-platform" contains 3 modules, Chi HTTP and gRPC handlers, "pgx" SQL queries, Franz-go Kafka consumers, Viper config keys, and implicit interface implementations
    When the user or AI agent runs Project X-Ray including unsaved "ram://" forks
    Then the Supervisor in-memory DBMS receives "go.symbols", "go.refs", "go.interfaces", "go.handlers", "go.io_ops", and "go.unresolved" supporting "[json, yaml, graph, table]" lenses
    And "go.io_ops" emits typed external hints for "pg://dev/public/orders", "kafka://dev/orders.created", and "k8s://dev/config/ORDERS_TAX_RATE" with 0 direct calls to sibling Inspectors

  @edge @UC-01 @INV-02 @GO-BUILDTAG-01
  Scenario: Switching GOOS, GOARCH, and build tags updates active platform facts without losing cached targets
    Given a Go module contains platform-specific files guarded by "//go:build linux && !cgo" and "//go:build darwin && arm64"
    When the active build context switches from "GOOS=linux GOARCH=amd64 tags=!cgo" to "GOOS=darwin GOARCH=arm64"
    Then "go.symbols" and diagnostics re-evaluate strictly for "darwin/arm64" while retaining the cached "linux/amd64" fact layer
    And Linux-only syscall declarations are excluded from "darwin/arm64" symbol resolution

  @bad @edge @UC-01 @INV-02 @GO-CYCLE-01
  Scenario: Illegal Go package import cycle introduced in a RAM fork is flagged immediately without corrupting sibling facts
    Given an unsaved edit in "ram://lens-fork/internal/billing/invoice.go" imports "orders-platform/internal/orders" which already imports "orders-platform/internal/billing"
    When static package graph indexing refreshes over disk and "ram://" forks
    Then the Language Pack reports "illegal_import_cycle" naming the exact cycle path "internal/orders -> internal/billing -> internal/orders"
    And all valid symbols and edges for unaffected sibling packages remain queryable in "go.symbols"

  @bad @edge @UC-01 @INV-02 @GO-UNRES-01
  Scenario Outline: Unresolved cgo, reflect DI, ungenerated code, and dynamic SQL never emit silent false zeroes
    Given a Go repository contains an unresolvable construct "<construct_kind>" at "<location>"
    When the user or AI agent queries "<query_target>" for references or dead symbols
    Then the Language Pack emits an explicit "unresolved_dynamic" record with impact "<expected_impact>" and "unresolved_count >= 1" in response meta
    And the Language Pack refuses to classify symbols behind "<construct_kind>" as confirmed dead code

    Examples:
      | construct_kind          | location                              | query_target | expected_impact                             |
      | cgo_import_c            | internal/crypto/wrapper.go#L8         | go.symbols   | c_symbol_layout_unknown_without_cgo         |
      | reflect_fx_di           | cmd/orders-api/wire_fx.go#L29         | go.refs      | runtime_di_wiring_unresolved_statically     |
      | ungenerated_go_generate | internal/db/queries.go#L4             | go.symbols   | generated_sqlc_or_mock_files_missing        |
      | any_type_assertion      | internal/events/decode.go#L47         | go.refs      | concrete_type_known_only_at_runtime         |
      | dynamic_sql_string      | internal/repo/orders.go#L61           | go.io_ops    | external_table_name_runtime_only            |

  @scale @UC-01 @INV-08 @GO-SCALE-01
  Scenario: Static stub indexing over a 500000-LOC go.work monorepo stays within the 128 MiB Resource Floor
    Given a "go.work" monorepo contains 500000 lines across 180 Go modules and a populated "vendor/" directory
    When static skeleton indexing runs on cold open
    Then index RAM usage stays at or below 128 MiB with 0 blocking of interactive input
    And editing a single function body re-indexes only the modified package file without rescanning unaffected vendored modules

  @bad @recovery @scale @UC-01 @INV-02 @GO-LSP-OOM-01
  Scenario: Background go/types semantic worker exceeding its RAM ceiling falls back cleanly to static-only mode
    Given a trusted Go workspace runs lazy "go/types" semantic refinement under a 512 MiB worker ceiling
    When the background semantic worker exceeds 512 MiB RAM and is terminated
    Then the Go Language Pack transitions cleanly to status "degraded: static_only" with an explicit notice
    And all previously published static "go.symbols", "go.interfaces", and "go.handlers" tables remain intact

  # ---------------------------------------------------------------------------
  # UC-02: Hybrid Go REPL, Ephemeral -overlay Playground & Speculative A/B Forks
  # ---------------------------------------------------------------------------

  @happy @UC-02 @INV-07 @GO-REPL-GEAR1-01
  Scenario: Gear 1 instant yaegi REPL evaluates pure-Go expressions over Supervisor $var with zero git dirt
    Given Supervisor variable "$pg_orders" holds 100 sampled order rows in RAM
    And a trusted "local/dev" Go workspace is active
    When the user evaluates a pure-Go discount calculation over "$pg_orders" in Gear 1 "yaegi" playground mode
    Then the evaluation completes under 10 ms with "disk_bytes_written: 0" and "git_dirty: false"
    And the result is returned in Supervisor DBMS with promote actions "promote_to_table_test", "promote_to_func", and "discard"

  @happy @edge @UC-02 @INV-07 @GO-REPL-GEAR2-01
  Scenario: Generics, cgo, or internal package expressions escalate from yaegi to Gear 2 warm go test -overlay harness
    Given a trusted "local/dev" playground snippet imports "orders-platform/internal/pricing" and invokes generic function "Clamp[int64]" with a cgo dependency
    When the user evaluates the snippet in the Hybrid Go REPL
    Then the Language Pack escalates automatically from Gear 1 "yaegi" to Gear 2 "go_overlay_harness" reporting exact typed results
    And "disk_bytes_written: 0" and "git_dirty: false" remain true with 0 untracked files created in the repository

  @bad @scale @UC-02 @INV-03 @GO-LAZY-01
  Scenario: Inspecting a massive Go slice or buffered channel bounds realization and never drains channel items
    Given a live Go runtime value contains a 1000000-element slice and a buffered channel holding 12 pending order events
    When the user inspects both values in read-only mode under default "sample_size = 50"
    Then the slice inspection realizes at most 50 elements with "unrealized_tail: true" and memory bounded to O(window)
    And the buffered channel inspection peeks without receiving so channel length remains exactly 12

  @bad @edge @UC-02 @INV-03 @GO-CYCLE-PTR-01
  Scenario: Cyclic Go pointer structs and IEEE-754 special floats terminate cleanly within max depth
    Given a live Go runtime value contains a self-referential "*OrderNode" pointer cycle and float64 fields holding "NaN" and "+Inf"
    When the user inspects the struct in the "tree" or "json" lens with "max_depth = 4"
    Then the Language Pack marks the back-edge with "cycle_ref", sets "cycle_detected: true", and preserves explicit "NaN" and "+Inf" typed markers
    And zero stack overflow or JSON serialization crash occurs

  @bad @recovery @UC-02 @INV-07 @GO-PLAY-TIMEOUT-01
  Scenario: Infinite goroutine loop in ephemeral Go playground cancels cleanly without polluting the repository
    Given a trusted "local/dev" Go playground session is configured with "eval_timeout_ms = 5000"
    When the user evaluates "for { runtime.Gosched() }" in the playground
    Then the harness terminates the runaway execution on timeout reporting "eval_interrupted_timeout"
    And 0 repository files are modified and subsequent playground evaluations succeed cleanly

  @bad @isolation @UC-02 @INV-07 @INV-08 @GO-SPEC-AB-01
  Scenario: Speculative A/B go test -bench comparison isolates racy Variant A from passing Variant B with single-unit chart
    Given two isolated RAM "-overlay" forks "fork:variant-a" and "fork:variant-b" modify "internal/pricing/allocate.go"
    And "fork:variant-a" fails "go test -race" with a data race while "fork:variant-b" passes all 24 tests at 142 ns/op
    When speculative A/B verification runs "go test -race" and "go test -bench -benchmem" on both forks
    Then both forks emit isolated test, race, and single-unit "ns/op" chart series ("unit_purity: ns_per_op") with "disk_bytes_written: 0"
    And Variant A's race failure never contaminates Variant B and "B/op" metrics are never mixed onto the "ns/op" chart axis

  @bad @recovery @UC-02 @INV-02 @INV-05 @GO-DRIFT-01
  Scenario: Disk-vs-Live-Process ReadBuildInfo audit detects stale running Go binary without auto-restarting it
    Given a running local Go service reports "vcs.revision = 8f3b21a" and "vcs.modified = false" via "runtime/debug.ReadBuildInfo()"
    And the local workspace contains newer commit "c94d02e" plus 1 dirty "ram://" fork in "internal/orders/service.go"
    When the developer runs Disk-vs-Live-Process drift inspection
    Then the Language Pack reports "binary_vcs_drift: stale_binary" listing both commits and the dirty fork with an explicit rebuild handle
    And zero automatic process kills or restarts are executed without explicit user confirmation

  # ---------------------------------------------------------------------------
  # UC-03: Transactional Multi-File Refactoring, Implicit Interfaces & Scoped FIM
  # ---------------------------------------------------------------------------

  @happy @UC-03 @INV-04 @INV-08 @GO-REFACTOR-01
  Scenario: Multi-file rename propagates across implicit interface implementations and struct tags while merging dirty RAM forks
    Given "ram://lens-fork/internal/orders/store.go" holds an unsaved edit implementing "OrderRepository.FetchTotal"
    And "internal/api/dto.go" references struct field "TotalCents" tagged with 'json:"total_cents" db:"total_cents"'
    When the user runs a "dry_run" rename across "go.work" modules with "gofmt" and "goimports" enabled
    Then the preview merges the dirty RAM fork, updates all implicit implementations and struct tags with valid "meta.lens_bindings.diff", and writes 0 bytes to disk
    And committing the plan applies all hunks atomically and records a "compensatable" rollback step

  @bad @recovery @UC-03 @INV-04 @GO-CONFLICT-01
  Scenario: Concurrent external edit to a Go file aborts refactor commit and preserves the staged RAM fork
    Given a staged refactor plan "plan-go-18" recorded SHA-256 hashes for 11 ".go" files during "dry_run"
    And an external process modifies "internal/orders/store.go" on disk before commit
    When the user confirms commit of "plan-go-18"
    Then the Mutator aborts execution with "optimistic_hash_conflict" naming "internal/orders/store.go" and writes 0 bytes to disk
    And the staged RAM fork remains intact for re-preview and resolution

  @bad @UC-03 @INV-02 @INV-04 @GO-REFACTOR-UNRES-01
  Scenario: Safe delete refuses automatic removal when reflect.Value.MethodByName or ungenerated code targets exist
    Given exported method "LegacyBilling.Apply" has 0 exact static callers but 1 "unresolved_dynamic" "reflect.Value.MethodByName" dispatch site
    When the user or AI agent invokes "safe_delete" on "LegacyBilling.Apply"
    Then the Mutator refuses automatic deletion with "unresolved_references_block_safe_delete" citing the reflect dispatch site
    And 0 bytes are written to disk

  @bad @UC-03 @INV-04 @GO-FIM-01
  Scenario Outline: Scoped FIM or new package-in-fork with Go compile defects is rejected inside the RAM fork
    Given a scoped FIM target exists at "hole:internal/pricing/ApplyDiscount" in "ram://fork:tdd-discount"
    When an AI agent submits a Go patch containing defect "<defect_kind>"
    Then static verification rejects the patch inside "ram://fork:tdd-discount" reporting "<error_code>"
    And 0 bytes are written to disk and the previous valid RAM fork state remains recoverable

    Examples:
      | defect_kind          | error_code           |
      | syntax_error         | go_parse_error       |
      | unused_import        | unused_go_import     |
      | illegal_import_cycle | illegal_import_cycle |

  # ---------------------------------------------------------------------------
  # UC-04: Targeted go test -run/-race/-bench & Continuous Live Invariant Pins
  # ---------------------------------------------------------------------------

  @happy @UC-04 @INV-07 @INV-08 @GO-TEST-PIN-01
  Scenario: Targeted go test -run and -benchmem over RAM overlay pass and update Live Invariant Pins
    Given a trusted "local/dev" workspace configures Live Invariant Pins "tests == green", "zero_data_races == true", and "allocs_per_op <= 4"
    When the developer edits "internal/pricing/allocate.go" in a "ram://" fork and triggers targeted tests
    Then "go test -run TestAllocate -race -bench BenchmarkAllocate -benchmem" executes via "-overlay" with "disk_bytes_written: 0"
    And all 3 invariant pins report "status: pass" with single-unit latency trend data in "meta.lens_bindings.chart"

  @bad @recovery @UC-04 @INV-07 @GO-RACE-PIN-01
  Scenario: Continuous Live Invariant Pin catches concurrent map data race and cancels superseded runs
    Given Live Invariant Pin "zero_data_races == true" watches unsaved edits in "ram://lens-fork/internal/cache/store.go"
    And the edit introduces an unsynchronized concurrent map write across 2 goroutines while rapid follow-up edits arrive
    When debounced "go test -race" runs over the RAM overlay
    Then superseded runs are canceled ("stale_runs_canceled >= 1") and the pin reports "status: fail" with "data_race_detected" and exact goroutine stack frames
    And 0 bytes are written to the repository working tree

  @bad @edge @recovery @UC-04 @INV-03 @GO-REPL-FAULT-01
  Scenario Outline: Delve socket EOF, oversized 10 MiB single-line stdout, and pprof gzip bomb fail within bounded RAM
    Given an active Go test, Delve, or pprof session holds a valid prior cached snapshot in Supervisor RAM
    When the upstream runtime emits fault "<runtime_fault>"
    Then the Go Language Pack emits explicit status "<expected_status>" without exceeding bounded RAM caps
    And all previously cached RAM snapshots remain readable and uncorrupted

    Examples:
      | runtime_fault               | expected_status              |
      | delve_rpc_eof_mid_step      | runtime_socket_eof           |
      | single_line_10mib_stdout    | stream_line_truncated_64k    |
      | malformed_pprof_gzip_bomb   | decompression_limit_exceeded |

  # ---------------------------------------------------------------------------
  # UC-05: Live Go Process X-Ray, Stripped Binaries, pprof & Safe Prod Intrusion
  # ---------------------------------------------------------------------------

  @bad @security @isolation @UC-05 @INV-05 @GO-PROD-BLOCK-01
  Scenario Outline: Production live attach policy blocks invasive Delve ptrace operations with zero process stops
    Given the Go Language Pack is attached to production pod "k8s://prod/orders-go-9c4b" over "go-live-attach-tls" under policy "prod_strict_ro"
    When a user or AI agent attempts invasive operation "<invasive_op>"
    Then the Language Pack refuses execution with "prod_policy_blocked" and records 0 process halts or state mutations
    And active read-only "pprof" flamegraph and goroutine inspection streams remain uninterrupted

    Examples:
      | invasive_op          |
      | delve_ptrace_halt    |
      | delve_step_goroutine |
      | delve_repl_eval      |
      | delve_set_variable   |

  @bad @edge @UC-05 @INV-05 @GO-COMMIT-MISMATCH-01
  Scenario: Live Go attach detects ReadBuildInfo commit mismatch and refuses misaligned local line mapping
    Given running binary in "k8s://prod/orders-go-9c4b" reports "vcs.revision = 8f3b21a" while local workspace HEAD is "c94d02e"
    When the SRE attaches over "go-live-attach-tls" to inspect "internal/orders/service.go"
    Then the Language Pack flags "source_match: commit_mismatch" listing both SHAs and refuses to map lines onto local "c94d02e" buffers
    And opens read-only source fetched from exact commit "8f3b21a" for accurate frame alignment

  @edge @recovery @UC-05 @INV-05 @GO-STRIPPED-01
  Scenario: Attaching to a stripped Go production binary (-s -w) degrades cleanly to pprof pclntab flamegraphs and goroutine dumps
    Given running production pod "k8s://prod/orders-go-9c4b" executes a Go binary compiled with '-ldflags="-s -w"' lacking DWARF tables
    When the SRE attaches over "go-live-attach-tls" to profile CPU and goroutine leaks
    Then the Language Pack reports "dwarf_available: false" and serves non-STW "pprof" CPU flamegraphs and "go.goroutines" channel-wait states using pclntab symbols
    And DWARF-only local-variable inspection reports "dwarf_symbols_stripped" without terminating the attach session

  @bad @security @recovery @UC-05 @INV-05 @INV-06 @GO-TRACE-01
  Scenario: Non-breaking eBPF/uprobe production tracepoint enforces hit cap, 64 KiB cap, secret redaction, and auto-TTL removal
    Given a non-breaking eBPF/uprobe tracepoint is attached to "orders.Service.CreateOrder" on "k8s://prod/orders-go-9c4b" with "max_hits = 10", "max_bytes = 65536", and "ttl_sec = 30"
    And an incoming request carries a 72-byte HTTP "Authorization" bearer token and a 200 KiB JSON payload
    When the tracepoint captures a hit and subsequently reaches 10 hits or expires its 30-second TTL or loses its tunnel
    Then the captured hit truncates payload fields at 65536 bytes and replaces "Authorization" with a full 64-char hex SHA-256 "redacted_secret" sentinel containing 0 plaintext bytes
    And all eBPF/uprobe hooks detach automatically leaving 0 residual kernel probes on the host

  @bad @security @UC-05 @INV-06 @GO-SECRET-SEC-01
  Scenario Outline: Secondary Go secret surfaces in os.Environ, HTTP headers, and pgx DSNs emit 64-hex SHA-256 redaction
    Given a Go config X-Ray, Delve frame, or eBPF tracepoint captures runtime metadata from "<secret_surface>"
    When the captured record is emitted into the Supervisor in-memory DBMS
    Then the secret value is replaced with a typed "redacted_secret" sentinel carrying a full 64-char hex SHA-256 fingerprint
    And 0 plaintext credential bytes appear in DBMS rows, tracepoint payloads, or error notices

    Examples:
      | secret_surface              |
      | os_environ_api_key          |
      | http_authorization_header   |
      | pgx_connection_dsn_password |

  # ---------------------------------------------------------------------------
  # UC-06: Deterministic Synthesis, Table-Driven TDD, Pipeline-to-Code & AI QL
  # ---------------------------------------------------------------------------

  @happy @UC-06 @INV-07 @INV-08 @GO-GEN-01
  Scenario: Deterministic struct synthesis, table-driven Typed-Hole TDD, and pipeline-to-Go run offline by seed
    Given Supervisor PostgreSQL schema "pg://dev/public/orders" and declarative pipeline "supervisor://pipeline/vip-orders" are loaded in RAM
    When the user runs Go struct synthesis, table-driven "testing.T" Typed-Hole TDD generation, and pipeline-to-Go compilation with "seed = 7"
    Then repeated runs with "seed = 7" produce bit-for-bit identical Go structs with "json" and "db" tags, failing table-driven tests, and idiomatic Go pipeline code in a RAM fork with 0 LLM calls
    And 0 bytes are written to disk until explicit commit

  @bad @edge @UC-06 @INV-08 @GO-GEN-UNSAT-01
  Scenario: Unsatisfiable Go schema constraint fails fast before generating synthetic fixtures or partial files
    Given a synthesis schema declares contradictory bounds "min_cents = 500" and "max_cents = 100" for field "TotalCents"
    When the user invokes deterministic boundary fixture generation with "seed = 42"
    Then the Generator fails fast before emitting fixture 1 with "unsatisfiable_schema_constraints" naming "TotalCents"
    And 0 broken ".go" files or invalid fixtures are staged in the RAM fork

  @bad @UC-06 @INV-02 @INV-08 @GO-QL-01
  Scenario: AI DBMS QL cross-domain join executes inside Supervisor and surfaces unresolved dynamic SQL explicitly
    Given "go.io_ops" contains 1 exact "pgx" insert into "public.orders" and 1 dynamic "fmt.Sprintf" table query
    And "pg://dev" publishes "pg_dev.tables" in the Supervisor in-memory DBMS
    When an AI agent executes a QL join of "go.handlers" and "go.io_ops" with "pg_dev.tables" without loading any visual Lens
    Then the Supervisor returns structured JSON/YAML rows for the exact match alongside "unresolved_count: 1" in response meta
    And the Go Language Pack performs 0 direct network or driver calls to PostgreSQL

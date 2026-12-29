Feature: TypeScript and JavaScript Language Pack — Monorepo X-Ray, Bounded Semantics, Refactoring, Playgrounds, V8 Live X-Ray & Synthesis
  Behavioral verification suite for the TypeScript / JavaScript Language Pack
  covering CAP-01..CAP-10 and INV-01..INV-08 across pnpm/npm/yarn/bun/deno
  monorepos, tsconfig project references, ESM/CJS, JSX/TSX, Vitest/Playwright,
  V8 Inspector DAP, live Node/Bun processes, and deterministic synthesis.

  Background:
    Given the Supervisor in-memory DBMS is running with global RAM ceiling enforcement
    And the TypeScript Language Pack is registered under Vector "language-pack"

  # ---------------------------------------------------------------------------
  # UC-01: Untrusted Discovery, Static Stub X-Ray, Semantics & Source-Maps
  # ---------------------------------------------------------------------------

  @bad @security @isolation @UC-01 @INV-01 @TS-TRUST-01
  Scenario Outline: Opening an untrusted TypeScript monorepo refuses lifecycle scripts, plugins, and runtime spawns
    Given a cloned untrusted monorepo at "fs://local/untrusted-ts" contains malicious hook "<malicious_hook>"
    When the user opens "fs://local/untrusted-ts" without granting Workspace Trust
    Then the TypeScript Language Pack executes 0 Node, Bun, or Deno child processes and 0 "<malicious_hook>" hooks
    And static read-only Stub Indexing still publishes manifests, symbols, and routes with mode "static_ro_only"

    Examples:
      | malicious_hook         |
      | postinstall_script     |
      | eslint_config_plugin   |
      | ts_compiler_plugin     |
      | vite_config_exec       |

  @happy @UC-01 @INV-01 @INV-02 @INV-08 @TS-XRAY-01
  Scenario: Cheap static Project X-Ray publishes deterministic DBMS tables and cross-domain hints across disk and ram forks
    Given a trusted TypeScript monorepo "commerce-mono" contains "pnpm-workspace.yaml", "tsconfig.json" references, Fastify and tRPC routes, Prisma models, KafkaJS consumers, and an unsaved "ram://" fork
    When the user or AI agent runs static Project X-Ray across disk and "ram://" forks
    Then the Supervisor in-memory DBMS receives "ts.symbols", "ts.refs", "ts.routes", "ts.io_ops", and "ts.unresolved" supporting "[json, yaml, graph, table]" lenses with valid "meta.lens_bindings.graph"
    And "ts.io_ops" emits typed external hints for "pg://dev/public/orders", "kafka://dev/orders.created", and "k8s://dev/orders-api/env/DATABASE_URL" with 0 direct calls to sibling Inspectors

  @bad @edge @UC-01 @INV-02 @TS-UNRES-01
  Scenario Outline: Deep conditional types, unsafe casts, dynamic imports, eval/Proxy, and missing .d.ts never emit silent false zeroes
    Given a TypeScript monorepo contains an unresolvable construct "<construct_kind>" at "<location>"
    When the user or AI agent queries "<query_target>" for references, types, or unused exports
    Then the Language Pack surfaces an explicit "unresolved_dynamic" record with impact "<expected_impact>" and "unresolved_count >= 1" in response meta
    And the Language Pack refuses to classify symbols behind "<construct_kind>" as confirmed unused exports

    Examples:
      | construct_kind                  | location                                | query_target | expected_impact                            |
      | conditional_type_depth_exceeded | packages/trpc/router.ts#L84             | ts.symbols   | inferred_return_type_truncated_to_structural |
      | unsafe_double_cast_any          | apps/api/src/orders/legacy.ts#L41       | ts.refs      | type_soundness_bypassed                    |
      | dynamic_import_expr             | apps/api/src/plugins/loader.ts#L29      | ts.refs      | target_module_runtime_only                 |
      | eval_proxy_dispatch             | apps/api/src/runtime/hook.ts#L19        | ts.io_ops    | dynamic_dispatch_target_unknown            |
      | missing_dts_declaration         | packages/vendor/untyped-sdk.js#L1       | ts.symbols   | declaration_types_unavailable              |

  @edge @UC-01 @INV-02 @TS-DIALECT-01
  Scenario: Switching tsconfig project reference and ESM/CJS target isolates runtime globals without dropping cached targets
    Given a monorepo has separate "tsconfig.json" project references for "apps/api" targeting "node" ESM and "apps/web" targeting "browser" ESM
    When the active target context switches from "apps/api:node:esm" to "apps/web:browser:esm"
    Then "ts.symbols" and diagnostics re-evaluate strictly under "apps/web/tsconfig.json" globals while retaining cached facts for "apps/api:node:esm"
    And Node-only built-in modules such as "node:fs" are excluded from valid "browser" target completions

  @bad @recovery @scale @UC-01 @INV-02 @TS-TSSERVER-OOM-01
  Scenario: Background tsserver or tsgo exceeding RAM ceiling degrades cleanly to static_only without freezing input
    Given a trusted TypeScript monorepo configures a background "tsserver" worker cap of 1024 MiB RAM
    When a deeply recursive mapped type drives the semantic worker past 1024 MiB or the 15000 ms timeout
    Then the Language Pack terminates the runaway worker and switches to "degraded_mode: static_only" with "unresolved_count >= 1"
    And interactive navigation and previously published static Stub Index tables remain intact and responsive

  @happy @edge @UC-01 @INV-02 @TS-SOURCEMAP-01
  Scenario: Bidirectional source-map and declaration-map resolution maps compiled dist JavaScript back to TypeScript sources
    Given compiled package output "apps/api/dist/orders/service.js" has matching "service.js.map" and "service.d.ts"
    When the user jumps from compiled frame "apps/api/dist/orders/service.js:142:18"
    Then the Language Pack resolves the exact source location "apps/api/src/orders/service.ts:64:12" and declaration "apps/api/dist/orders/service.d.ts:14:1"
    And emits the full 64-char hex "sourcemap_sha256" digest without modifying workspace files

  @bad @edge @UC-01 @INV-02 @TS-SOURCEMAP-CORRUPT-01
  Scenario: Corrupted or truncated .js.map file emits explicit decode error without misaligning source lines
    Given "apps/api/dist/orders/broken.js.map" contains truncated JSON mappings alongside valid sibling source-maps
    When the user resolves a stack location inside "apps/api/dist/orders/broken.js"
    Then the Language Pack reports "sourcemap_decode_error" for "broken.js.map" and refuses to map guessed lines onto ".ts" files
    And valid sibling source-maps continue resolving with exact positions

  @scale @UC-01 @INV-08 @TS-SCALE-01
  Scenario: Static Stub Indexing over a 500000-LOC TypeScript monorepo stays within the 128 MiB Resource Floor
    Given a pnpm monorepo contains 500000 lines across 51240 TypeScript and TSX files in 60 workspace packages
    When static Stub Indexing executes on cold open
    Then static index RAM usage stays at or below 128 MiB with 0 blocking of interactive input
    And editing a single function body re-indexes only that file without re-scanning unaffected packages or "node_modules"

  # ---------------------------------------------------------------------------
  # UC-02: Safe O(window) V8 DAP Inspection & Disk-vs-Live-HMR/Module-Cache Drift
  # ---------------------------------------------------------------------------

  @bad @scale @UC-02 @INV-03 @TS-LAZY-01
  Scenario: Inspecting an infinite JS generator or 100000-item async iterable halts at sample_size without invoking Proxy side effects
    Given an active local V8 Inspector DAP session holds an infinite AsyncGenerator backed by a Proxy with mutating getter traps
    When the user inspects the runtime handle in RO mode under default "sample_size = 50"
    Then the Language Pack realizes at most 50 items, sets "unrealized_tail: true", and invokes 0 mutating Proxy getter traps
    And memory remains bounded to O(window) while returning a lazy next-chunk handle

  @bad @edge @UC-02 @INV-03 @TS-CYCLE-01
  Scenario: Cyclic JS object graphs and special runtime scalars preserve exact values without stack overflow
    Given a live V8 DAP object contains a self-referential cycle "node.self = node", a BigInt "9007199254740993n", "NaN", "Infinity", "null", and "undefined"
    When the user inspects that object with "max_depth = 4"
    Then the Language Pack marks the back-edge with "cycle_ref", sets "cycle_detected: true", and preserves distinct typed encodings for BigInt, NaN, Infinity, null, and undefined
    And zero stack overflow or unbounded heap growth occurs

  @bad @edge @recovery @UC-02 @INV-03 @TS-V8-FAULT-01
  Scenario Outline: Throwing Proxy traps, 10 MiB console lines, decompression-bomb source-maps, and V8 WebSocket EOF degrade cleanly
    Given an active local V8 Inspector DAP session holds a prior valid cached snapshot in Supervisor RAM
    When the runtime stream encounters fault "<runtime_fault>"
    Then the Language Pack surfaces explicit status "<expected_status>" without crashing or exceeding O(window) memory
    And all previously cached RAM snapshots remain readable and uncorrupted

    Examples:
      | runtime_fault                   | expected_status              |
      | proxy_trap_throws_error         | proxy_getter_error_isolated  |
      | single_line_10mib_console_log   | stream_line_truncated_64k    |
      | v8_ws_eof_mid_eval              | runtime_socket_eof           |
      | gzip_decompression_bomb_map     | sourcemap_size_limit_exceeded |

  @bad @recovery @UC-02 @INV-02 @TS-DRIFT-01
  Scenario: Disk-vs-Live-HMR and Module-Cache drift detector exposes stale ESM and CJS modules without silent reloads
    Given "apps/api/src/orders/pricing.ts" was edited on disk and "apps/api/src/routes/legacy.cjs" was deleted after loading into a running Node dev server
    When the user runs Disk-vs-Module-Cache drift inspection against the active V8 DAP session
    Then the Language Pack reports both stale ESM and orphaned CJS entries with SHA-256 hashes and remediation handles "ts.mutator.reload_module" and "ts.mutator.evict_cjs_cache"
    And zero silent reloads or cache evictions execute against the live process until explicit Mutator confirmation

  # ---------------------------------------------------------------------------
  # UC-03: Transactional Multi-File TS/TSX & Barrel Refactoring + Scoped FIM
  # ---------------------------------------------------------------------------

  @happy @UC-03 @INV-04 @INV-08 @TS-REFACTOR-01
  Scenario: Multi-file symbol and React prop rename merges dirty RAM forks and formats via Biome with rollback
    Given "apps/web/src/components/OrderCard.tsx" holds an unsaved edit in a "ram://" fork referencing "order.totalAmount"
    And "packages/domain/src/orders.ts", barrel "packages/domain/src/index.ts", "tsconfig.json" alias consumers, and Vitest specs also reference "totalAmount"
    When the user runs a "dry_run" rename from "totalAmount" to "grossAmount"
    Then the preview merges the dirty RAM fork, outputs exact hunks across ".ts", ".tsx", barrel exports, and specs with valid "meta.lens_bindings.diff", and writes 0 bytes to disk
    And committing the plan formats with repository Biome rules, updates all files atomically, and records a "compensatable" rollback step

  @bad @recovery @UC-03 @INV-04 @TS-CONFLICT-01
  Scenario: Concurrent external disk edit aborts refactor commit and preserves the staged RAM fork
    Given a staged refactor plan "plan-ts-88" recorded SHA-256 hashes for 11 target files during "dry_run"
    And an external process modifies "packages/domain/src/orders.ts" on disk before commit
    When the user confirms commit of "plan-ts-88"
    Then the Mutator aborts commit with "optimistic_hash_conflict" naming "packages/domain/src/orders.ts" and writes 0 bytes to disk
    And the staged RAM fork remains intact for re-preview and resolution

  @bad @UC-03 @INV-02 @INV-04 @TS-REFACTOR-UNRES-01
  Scenario: Safe delete refuses to auto-delete an exported TypeScript symbol when unresolved dynamic import sites exist
    Given "packages/domain/src/plugins/audit.ts#runAudit" has 0 static import references but 1 "unresolved_dynamic" call via "import(pluginPath)"
    When the user or AI agent invokes "safe_delete" on "runAudit"
    Then the Mutator refuses automatic deletion with "unresolved_references_block_safe_delete" referencing "apps/api/src/plugins/loader.ts#L29"
    And 0 bytes are written to disk

  @bad @UC-03 @INV-04 @TS-FIM-01
  Scenario Outline: Scoped FIM or component extraction introducing invalid TSX syntax, strict type errors, or barrel cycles is rejected in RAM
    Given a scoped FIM target exists at "hole:packages/domain/src/pricing.ts#applyDiscount" inside "ram://fork:tdd-discount"
    When an AI agent submits a patch containing defect "<defect_kind>"
    Then RAM-fork verification rejects the patch reporting "<error_code>"
    And 0 bytes are written to disk while the previous valid fork state stays recoverable

    Examples:
      | defect_kind               | error_code                 |
      | unclosed_tsx_tag          | tsx_syntax_error           |
      | missing_required_prop_type | strict_type_mismatch      |
      | circular_barrel_reexport  | circular_import_introduced |

  # ---------------------------------------------------------------------------
  # UC-04: Ephemeral RAM Playground & Speculative Multi-Variant A/B Forks
  # ---------------------------------------------------------------------------

  @happy @UC-04 @INV-07 @TS-PLAY-01
  Scenario: Ephemeral RAM playground evaluates TypeScript against project types and Supervisor $var with zero git dirt
    Given Supervisor variable "$pg_orders" holds 100 sampled rows from PostgreSQL in RAM
    And a trusted "local/dev" warm Bun TypeScript overlay runner is active
    When the user or AI agent evaluates a filter snippet over "$pg_orders" importing "packages/domain/src/pricing.ts" in the ephemeral playground
    Then the result returns in the Supervisor DBMS with "disk_bytes_written: 0" and "git_dirty: false"
    And the user can cleanly discard the playground or promote it into a Vitest test via Mutator

  @bad @recovery @UC-04 @INV-07 @TS-PLAY-TIMEOUT-01
  Scenario: Synchronous infinite loop in the ephemeral playground aborts cleanly on timeout without dirtying git
    Given a trusted "local/dev" playground session is configured with "timeout_ms = 5000"
    When the user evaluates "while (true) {}" in the ephemeral playground
    Then the runner terminates the isolate cleanly reporting "eval_interrupted_timeout"
    And 0 repository files are modified and subsequent playground evaluations succeed cleanly

  @bad @isolation @UC-04 @INV-07 @INV-08 @TS-SPEC-01
  Scenario: Speculative A/B fork comparison isolates failing Variant A from passing Variant B with single-unit latency charts
    Given two parallel RAM forks "fork:variant-a" and "fork:variant-b" modify "packages/domain/src/pricing.ts#allocateOrder"
    And "fork:variant-a" fails 1 Vitest assertion on zero-subtotal input while "fork:variant-b" passes all 18 tests
    When speculative comparison runs Vitest suites and tinybench benchmarks across both forks
    Then both variants report isolated test counts and single-unit latency metrics ("unit: us") with "disk_bytes_written: 0"
    And Variant A's failure never contaminates Variant B's evaluation or writes partial artifacts to the working tree

  # ---------------------------------------------------------------------------
  # UC-05: Live Node/Bun Process X-Ray, V8 Flamegraph & Safe Production Intrusion
  # ---------------------------------------------------------------------------

  @bad @security @isolation @UC-05 @INV-05 @TS-PROD-BLOCK-01
  Scenario Outline: Production Node/Bun live attach policy blocks invasive V8 mutations with zero side effects
    Given the TypeScript Language Pack is attached over "ts-live-attach-tls" to production pod "k8s://prod/orders-api-6c8d" under policy "prod_strict_ro"
    When a user or AI agent attempts invasive operation "<invasive_op>"
    Then the Language Pack refuses execution with "prod_policy_blocked" and reports 0 runtime mutations
    And active read-only V8 CPU flamegraph and event-loop snapshots remain uninterrupted

    Examples:
      | invasive_op              |
      | v8_stw_heap_snapshot     |
      | debugger_pause_execution |
      | runtime_evaluate_mutate  |
      | esm_module_hotswap       |

  @bad @edge @UC-05 @INV-05 @TS-COMMIT-MISMATCH-01
  Scenario: Live Node/Bun attach detects commit or .js.map SHA-256 mismatch and refuses misaligned TypeScript line mapping
    Given running container "k8s://prod/orders-api-6c8d" reports build commit "b72e91f" and a ".js.map" SHA-256 differing from local workspace HEAD "f90a4c2"
    When the operator attaches to inspect "apps/api/src/orders/service.ts#createOrder"
    Then the Language Pack flags "source_match: commit_mismatch" with both SHAs and refuses to map lines onto local "f90a4c2" buffers
    And opens read-only source from exact commit "b72e91f" or compiled JavaScript for accurate line alignment

  @bad @security @recovery @UC-05 @INV-05 @INV-06 @TS-TRACE-01
  Scenario: Non-breaking production Node/Bun tracepoint enforces hit cap, 64 KiB truncation, secret redaction, and auto-TTL detachment
    Given a non-breaking tracepoint is attached to "createOrder" on "k8s://prod/orders-api-6c8d" with "max_hits = 10", "max_bytes = 65536", and "ttl_sec = 30"
    And an incoming request carries a 128-byte "req.headers.authorization" bearer token, a 184-byte JWT cookie, and a 200 KiB JSON body
    When the tracepoint captures a hit and reaches 10 hits or the 30-second TTL expires
    Then the captured hit truncates payload fields at 65536 bytes and replaces both bearer token and JWT cookie with full 64-char hex SHA-256 "redacted_secret" sentinels containing 0 plaintext bytes
    And instrumentation detaches automatically on cap, TTL expiry, or tunnel disconnect leaving 0 residual hooks

  @bad @security @UC-05 @INV-06 @TS-SECRET-SEC-01
  Scenario Outline: Secondary secret surfaces in process.env, auth headers, JWT cookies, and .env files are redacted with 64-hex SHA-256
    Given static X-Ray, V8 DAP inspection, or a live Node/Bun tracepoint captures secret metadata from "<secret_surface>"
    When the captured record is emitted into the Supervisor in-memory DBMS
    Then the secret value is replaced with a typed "redacted_secret" sentinel carrying a full 64-char hex SHA-256 fingerprint
    And 0 plaintext credential bytes appear in DBMS rows, tracepoint logs, or error notices

    Examples:
      | secret_surface                   |
      | process_env_database_url         |
      | req_headers_authorization_bearer |
      | jwt_session_cookie               |
      | dotenv_local_secret_key          |

  # ---------------------------------------------------------------------------
  # UC-06: Deterministic Synthesis, Pipeline-to-TS, AI DBMS QL & Invariant Pins
  # ---------------------------------------------------------------------------

  @happy @UC-06 @INV-07 @INV-08 @TS-GEN-01
  Scenario: Deterministic Zod boundary synthesis, Vitest Typed-Hole TDD, and Pipeline-to-TS execute offline with seed reproducibility
    Given a Supervisor-cached PostgreSQL schema "pg://dev/public/orders" and a declarative Supervisor pipeline are loaded in RAM
    When the user runs Zod boundary fixture synthesis covering NaN, Infinity, BigInt, undefined vs null, and "__proto__", Vitest Typed-Hole scaffolding, and pipeline-to-TypeScript compilation with "seed = 7"
    Then repeated executions with "seed = 7" produce bit-for-bit identical TypeScript files and failing Vitest tests inside a RAM fork with 0 LLM calls and 0 disk writes
    And all synthesized code passes strict TypeScript grammar checks before commit

  @bad @edge @UC-06 @INV-08 @TS-GEN-UNSAT-01
  Scenario Outline: Unsatisfiable Zod constraint or cyclic Supervisor pipeline fails fast before emitting record 1
    Given a deterministic synthesis input contains invalid specification "<invalid_spec>"
    When the user invokes deterministic generation with "seed = 42"
    Then the Generator fails fast before emitting record 1 with "<error_code>" naming the conflicting constraint or node ID
    And 0 invalid fixtures or partial TypeScript files are staged in the RAM fork

    Examples:
      | invalid_spec                         | error_code                     |
      | zod_contradictory_min_100_max_10     | unsatisfiable_schema_constraints |
      | cyclic_supervisor_datalake_pipeline  | cyclic_pipeline_graph_rejected |

  @bad @UC-06 @INV-02 @INV-08 @TS-QL-01
  Scenario: AI DBMS QL cross-domain join executes inside Supervisor and surfaces unresolved dynamic Prisma queries explicitly
    Given "ts.io_ops" contains 1 exact Prisma write to "pg://dev/public/orders" and 1 dynamic runtime query expression
    And "pg_dev.tables" and "k8s_dev.env_keys" are published in the Supervisor in-memory DBMS
    When an AI agent executes a QL join across "ts.routes", "ts.io_ops", "pg_dev.tables", and "k8s_dev.env_keys" without loading any visual Lens
    Then the Supervisor returns structured JSON/YAML rows for the exact match alongside "unresolved_count: 1" in response meta
    And the TypeScript Language Pack executes 0 direct network or driver calls to PostgreSQL or Kubernetes

  @happy @recovery @UC-06 @INV-07 @INV-08 @TS-PINS-01
  Scenario: Debounced Live Invariant Pins cancel stale background Vitest and cycle checks on rapid edits
    Given Live Invariant Pins are configured for affected Vitest suites, circular imports, and module drift with "debounce_ms = 400"
    When the developer saves 3 rapid edits to "packages/domain/src/pricing.ts" within 200 ms
    Then the first 2 superseded pin runs cancel cleanly and only the latest edit executes emitting single-unit ("ms") duration metrics
    And 0 stale pass or fail statuses overwrite the final invariant pin result

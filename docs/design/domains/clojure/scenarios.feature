Feature: Clojure Language Pack — Editor-DBMS Static X-Ray, Safe Runtime, Refactoring, Playgrounds, Live Process & Synthesis
  Behavioral verification suite for the golden reference Clojure Language Pack
  covering CAP-01..CAP-10 and INV-01..INV-08 across JVM Clojure (.clj),
  ClojureScript (.cljs), reader conditionals (.cljc), and Babashka (bb.edn).

  Background:
    Given the Supervisor in-memory DBMS is running with global RAM ceiling enforcement
    And the Clojure Language Pack is registered under Vector "language-pack"

  # ---------------------------------------------------------------------------
  # UC-01: Discovery, Workspace Trust, Cheap Static X-Ray & Honest Uncertainty
  # ---------------------------------------------------------------------------

  @bad @security @isolation @UC-01 @INV-01 @CLJ-TRUST-01
  Scenario: Opening an untrusted Clojure repository refuses JVM startup and macro execution
    Given a cloned untrusted repository at "fs://local/untrusted-clj" contains "deps.edn" with malicious alias ":evil" and custom macros
    When the user opens "fs://local/untrusted-clj" without granting Workspace Trust
    Then the Clojure Language Pack executes 0 JVM processes, 0 dependency downloads, and 0 macro evaluations
    And static read-only indexing still publishes symbols, namespaces, and entrypoints with mode "static_ro_only"

  @happy @UC-01 @INV-01 @INV-02 @INV-08 @CLJ-XRAY-01
  Scenario: Cheap static Project X-Ray publishes deterministic DBMS tables and cross-domain hints
    Given a trusted Clojure repository "orders-svc" contains "deps.edn", 42 namespaces, Reitit routes, Integrant components, HoneySQL writes, and Kafka producers
    When the user or AI agent runs Project X-Ray in dialect ":clj" including unsaved "ram://" forks
    Then the Supervisor in-memory DBMS receives "clj.symbols", "clj.refs", "clj.entrypoints", "clj.flows", "clj.io_ops", and "clj.unresolved" tables supporting "[json, yaml, edn, graph, table]" lenses
    And "clj.io_ops" emits typed external hints for "pg://dev/public/orders" and "kafka://dev/orders.created" with 0 direct calls to sibling Inspectors

  @bad @edge @UC-01 @INV-02 @CLJ-UNRES-01
  Scenario Outline: Unresolved macros, broken syntax, and dynamic external targets never emit silent false zeroes
    Given a Clojure repository contains an unresolvable construct "<construct_kind>" at "<location>"
    When the user or AI agent queries "<query_target>" for references or dead symbols
    Then the Language Pack surfaces an explicit "unresolved_dynamic" record with impact "<expected_impact>" and "unresolved_count >= 1" in response meta
    And the Language Pack refuses to classify symbols behind "<construct_kind>" as confirmed dead code

    Examples:
      | construct_kind       | location                       | query_target | expected_impact                             |
      | unexpanded_macro     | src/orders/macros.clj#L14      | clj.refs     | generated_symbols_unknown_until_trusted_eval |
      | unbalanced_parens    | ram://fork/src/orders/core.clj | clj.symbols  | partial_file_ast_unavailable                |
      | dynamic_sql_table    | src/orders/repo.clj#L52        | clj.io_ops   | external_table_name_runtime_only            |

  @edge @UC-01 @INV-02 @INV-08 @CLJ-PROTO-01
  Scenario: Bidirectional protocol and multimethod graph includes extend-protocol and reify while flagging dynamic extend
    Given "orders.ports/PaymentGateway" has 1 static "defrecord" implementation, 1 "reify" site, and 1 runtime "(extend ...)" call
    When the user or AI agent queries protocol implementations in "clj.symbols" and "clj.refs"
    Then the Language Pack emits both static implementations in "[json, yaml, edn, graph, table]" with valid "meta.lens_bindings.graph"
    And surfaces the runtime "(extend ...)" call as an explicit "unresolved_dynamic" item with "unresolved_count: 1"

  @edge @UC-01 @INV-02 @CLJ-DIALECT-01
  Scenario: Switching active dialect on a .cljc file updates branch-specific symbols and diagnostics
    Given a shared file "src/orders/schema.cljc" contains reader conditionals for ":clj", ":cljs", and ":bb"
    When the active dialect switches from ":clj" to ":cljs"
    Then "clj.symbols" and "clj.diagnostics" re-evaluate strictly under the ":cljs" branch without losing ":clj" cached facts
    And Java-only imports inside "#?(:clj ...)" are excluded from ":cljs" unresolved-symbol diagnostics

  @scale @UC-01 @INV-08 @CLJ-SCALE-01
  Scenario: Static indexing over a 500000-LOC Clojure monorepo stays within the 128 MiB Resource Floor
    Given a Clojure monorepo contains 500000 lines across 3200 namespaces and 140 classpath JAR dependencies
    When static skeleton indexing runs on cold open
    Then index RAM usage stays at or below 128 MiB with 0 blocking of interactive input
    And incremental edits inside a single function body re-index only that file without re-scanning unaffected JARs

  # ---------------------------------------------------------------------------
  # UC-02: Safe LazySeq / EDN Inspection & Disk-vs-Live-REPL Drift
  # ---------------------------------------------------------------------------

  @bad @scale @UC-02 @INV-03 @CLJ-LAZY-01
  Scenario: Inspecting an infinite LazySeq halts at the bounded sample window without side-effect realization
    Given an active local nREPL session evaluates "(map side-effecting-fetch (range))" producing an unrealized LazySeq
    When the user inspects the evaluation result under default "sample_size = 50"
    Then the Language Pack realizes at most 50 items, emits "unrealized_tail: true", and provides a lazy next-chunk handle
    And the remaining infinite tail is never evaluated and memory remains bounded to O(window)

  @bad @edge @UC-02 @INV-03 @CLJ-CYCLE-01
  Scenario: Cyclic Java object references in REPL inspection terminate cleanly with cycle markers
    Given a live Clojure REPL returns a Java object graph containing a self-referential parent-child cycle
    When the user inspects that value in the "edn" or "tree" lens
    Then the Language Pack detects the cycle within "max_depth = 4", marks the back-edge with "cycle_ref", and sets "cycle_detected: true"
    And zero stack overflow or unbounded heap growth occurs

  @happy @UC-02 @INV-03 @INV-08 @CLJ-EDN-01
  Scenario: Lossless EDN inspection preserves Clojure scalars, ratios, sets, and metadata
    Given a live REPL value contains Ratio "1/3", BigDecimal "149.90M", tagged "#uuid", a set "#{:vip :retry}", and attached metadata "{:source :pg}"
    When the value is emitted to the Supervisor DBMS
    Then all scalar types, sets, tagged literals, and out-of-band "(meta x)" fields are preserved with 0 float coercion or metadata loss
    And the record supports "[json, yaml, edn, table, tree]" lenses without altering upstream runtime state

  @bad @recovery @UC-02 @INV-02 @CLJ-DRIFT-01
  Scenario: Disk-vs-Live-REPL drift detector exposes stale JVM vars and orphaned defmethods
    Given "orders.core/old-discount" and "(defmethod orders.core/tax :legacy ...)" were deleted from disk after earlier REPL evaluation
    When the user runs Disk-vs-Runtime drift inspection against the active nREPL session
    Then the Language Pack reports both "stale_vars_in_jvm" and "orphaned_multimethods" with remediation handles "ns_unmap" and "remove_method"
    And zero silent mutations are executed against the JVM until the user invokes the remediation Mutator

  @recovery @edge @UC-02 @INV-03 @CLJ-SOCKREPL-01
  Scenario: Connecting to a plain Socket REPL without cider-nrepl degrades cleanly
    Given a running Clojure process exposes only a plain JVM Socket REPL without "cider-nrepl" or "refactor-nrepl" middleware
    When the user attaches the Clojure Language Pack to that Socket REPL
    Then basic evaluation, bounded EDN inspection, and static Project X-Ray remain functional with "middleware_mode: socket_repl_minimal"
    And middleware-only features report "capability_unavailable_without_middleware" instead of crashing the session

  # ---------------------------------------------------------------------------
  # UC-03: Transactional Multi-File Refactoring & Scoped FIM / Module-in-Fork
  # ---------------------------------------------------------------------------

  @happy @UC-03 @INV-04 @INV-08 @CLJ-REFACTOR-01
  Scenario: Renaming a namespaced keyword merges unsaved RAM forks and previews atomic multi-file hunks
    Given "src/orders/core.clj" has an unsaved edit in a "ram://" Lens fork using "[{:orders.domain/keys [id total]}]"
    And "src/orders/schema.cljc" and "resources/malli-rules.edn" also reference ":orders.domain/total"
    When the user runs a "dry_run" rename from ":orders.domain/total" to ":orders.domain/gross"
    Then the preview merges the dirty RAM fork, outputs exact hunks across ".clj", ".cljc", and ".edn" with valid "meta.lens_bindings.diff", and writes 0 bytes to disk
    And committing the plan updates all affected files atomically and records a "compensatable" rollback step

  @bad @recovery @UC-03 @INV-04 @CLJ-CONFLICT-01
  Scenario: Concurrent external file modification aborts refactor commit and preserves the staged RAM fork
    Given a staged refactor plan "plan-clj-44" recorded SHA-256 hashes for 9 target files during "dry_run"
    And an external process modifies "src/orders/core.clj" on disk before commit
    When the user confirms commit of "plan-clj-44"
    Then the Mutator aborts execution with "optimistic_hash_conflict" naming "src/orders/core.clj" and writes 0 bytes to disk
    And the staged RAM fork remains intact for re-preview and resolution

  @bad @UC-03 @INV-02 @INV-04 @CLJ-REFACTOR-UNRES-01
  Scenario: Safe delete refuses to auto-delete a var when unresolved dynamic keyword or macro sites exist
    Given "orders.core/legacy-hook" has 0 exact static call sites but 1 "unresolved_dynamic" macro call site in "orders.macros/defworkflow"
    When the user or AI agent invokes "safe_delete" on "orders.core/legacy-hook"
    Then the Mutator refuses automatic deletion with "unresolved_references_block_safe_delete" referencing "orders.macros/defworkflow"
    And 0 bytes are written to disk

  @bad @UC-03 @INV-04 @CLJ-FIM-01
  Scenario Outline: Scoped FIM edit introducing invalid Clojure syntax or arity is rejected inside the RAM fork
    Given a scoped FIM target exists at "hole:orders.core/apply-discount" in "ram://fork:tdd-discount"
    When an AI agent submits a FIM body with defect "<defect_kind>"
    Then static verification rejects the FIM patch inside "ram://fork:tdd-discount" reporting "<error_code>"
    And 0 bytes are written to disk and the previous valid fork state remains recoverable

    Examples:
      | defect_kind       | error_code       |
      | unbalanced_parens | unbalanced_sexpr |
      | wrong_call_arity  | arity_mismatch   |

  # ---------------------------------------------------------------------------
  # UC-04: Ephemeral Playground & Speculative Multi-Variant Forks
  # ---------------------------------------------------------------------------

  @happy @UC-04 @INV-07 @CLJ-PLAY-01
  Scenario: Ephemeral RAM playground evaluates against project namespaces and Supervisor $var with zero git dirt
    Given Supervisor variable "$pg_orders" holds 100 sampled rows from PostgreSQL in RAM
    And a trusted "local/dev" Clojure nREPL session is active
    When the user or AI agent evaluates a filter expression over "$pg_orders" using "orders.money/allocate-remainder" in the ephemeral playground
    Then the result returns in the Supervisor DBMS with "disk_bytes_written: 0" and "git_dirty: false"
    And the user can either discard the playground cleanly or promote it into a "deftest" via Mutator

  @bad @recovery @UC-04 @INV-07 @CLJ-PLAY-TIMEOUT-01
  Scenario: Runaway infinite loop in the ephemeral playground cancels cleanly without corrupting the workspace
    Given a trusted "local/dev" playground session is configured with "eval_timeout_ms = 5000"
    When the user evaluates "(loop [i 0] (recur (inc i)))" in the playground
    Then the runtime interrupts evaluation on timeout or cancel with "eval_interrupted_timeout"
    And 0 repository files are modified and subsequent playground evaluations succeed cleanly

  @bad @isolation @UC-04 @INV-07 @INV-08 @CLJ-SPEC-01
  Scenario: Speculative A/B variant comparison isolates failing Variant A from passing Variant B with zero disk writes
    Given two parallel RAM forks "fork:variant-a" and "fork:variant-b" modify "orders.pricing/allocate-order"
    And "fork:variant-a" throws an ArithmeticException on zero-subtotal input while "fork:variant-b" passes all 15 tests
    When speculative verification runs Kaocha tests and p95 latency benchmarks on both forks
    Then both variants report isolated test and single-unit latency results ("unit: ns") with "disk_bytes_written: 0"
    And Variant A's failure never contaminates Variant B's evaluation or writes partial artifacts to the working tree

  # ---------------------------------------------------------------------------
  # UC-05: Live Process X-Ray, Flamegraph & Safe Production Intrusion Policy
  # ---------------------------------------------------------------------------

  @bad @security @isolation @UC-05 @INV-05 @CLJ-PROD-BLOCK-01
  Scenario Outline: Production live process policy blocks invasive runtime mutations with zero side effects
    Given the Clojure Language Pack is attached to production pod "k8s://prod/orders-pod-7f9c" under policy "prod_strict_ro"
    When a user or AI agent attempts invasive operation "<invasive_op>"
    Then the Language Pack refuses execution with "prod_policy_blocked" and reports 0 runtime mutations
    And existing read-only flamegraph and snapshot sessions remain uninterrupted

    Examples:
      | invasive_op          |
      | stw_heap_dump        |
      | suspend_all_threads  |
      | repl_arbitrary_eval  |
      | bytecode_hotswap     |

  @bad @edge @UC-05 @INV-05 @CLJ-COMMIT-MISMATCH-01
  Scenario: Live process attach detects binary commit mismatch and prevents misaligned line mapping
    Given running pod "k8s://prod/orders-pod-7f9c" reports built commit "a91c3f0" while the local workspace HEAD is "d42e8b1"
    When the operator attaches to inspect "orders.core/place-order"
    Then the Language Pack flags "source_match: commit_mismatch" with both SHAs and refuses to map line numbers onto local "d42e8b1" buffers
    And opens read-only source from exact commit "a91c3f0" or runtime bytecode decompilation for accurate alignment

  @bad @security @recovery @UC-05 @INV-05 @INV-06 @CLJ-TRACE-01
  Scenario: Non-breaking production tracepoint enforces hit cap, 64 KiB cap, secret redaction, and auto-TTL removal
    Given a non-breaking tracepoint is attached to "orders.core/place-order" on "k8s://prod/orders-pod-7f9c" with "max_hits = 10", "max_bytes = 65536", and "ttl_sec = 30"
    And an incoming request contains a 64-byte ":auth" bearer token and a 200 KiB payload
    When the tracepoint captures a hit and either reaches 10 hits or the 30-second TTL expires
    Then the captured hit truncates payload fields at 65536 bytes, replaces ":auth" with a 64-char hex SHA-256 "redacted_secret" sentinel containing 0 plaintext bytes
    And instrumentation is removed automatically on cap or TTL expiry leaving 0 residual bytecode hooks

  # ---------------------------------------------------------------------------
  # UC-06: Deterministic Synthesis, Pipeline-to-Code & AI DBMS QL RAG
  # ---------------------------------------------------------------------------

  @bad @edge @UC-06 @INV-08 @CLJ-GEN-UNSAT-01
  Scenario: Unsatisfiable Malli schema constraint fails fast before generating synthetic fixtures
    Given a Malli schema declares contradictory bounds "[:and int? [:>= 100] [:<= 10]]"
    When the user invokes deterministic boundary fixture generation with "seed = 42"
    Then the Generator fails fast before emitting record 1 with "unsatisfiable_schema_constraints" naming the conflicting bounds
    And 0 invalid fixtures or partial files are staged in the RAM fork

  @happy @UC-06 @INV-07 @INV-08 @CLJ-GEN-01
  Scenario: Deterministic Typed-Hole TDD and Pipeline-to-Code synthesis execute offline with seed reproducibility
    Given a PostgreSQL table schema "pg://dev/public/orders" and a declarative Supervisor pipeline are loaded in RAM
    When the user runs Malli schema synthesis, Typed-Hole TDD suite generation, and pipeline-to-Clojure compilation with "seed = 7"
    Then repeated executions with "seed = 7" produce bit-for-bit identical Clojure code and failing "@bad" and "@happy" tests in a RAM fork with 0 LLM calls and 0 disk writes
    And unsupported or cyclic pipeline nodes fail upfront with exact node IDs instead of emitting malformed Clojure

  @bad @edge @recovery @UC-02 @INV-03 @CLJ-EDN-POISON-01
  Scenario Outline: Unknown custom EDN reader tags, oversized single lines, and mid-eval nREPL TCP EOF degrade cleanly
    Given an active local Clojure REPL session holds a prior valid cached snapshot in Supervisor RAM
    When the REPL returns malformed runtime output "<runtime_fault>"
    Then the Language Pack surfaces explicit status "<expected_status>" without crashing or exceeding O(window) memory
    And all previously cached RAM snapshots remain readable and uncorrupted

    Examples:
      | runtime_fault               | expected_status            |
      | unknown_tagged_literal      | unknown_edn_tag_preserved  |
      | single_line_10mib_stdout    | stream_line_truncated_64k  |
      | nrepl_tcp_eof_mid_eval      | runtime_socket_eof         |

  @bad @security @UC-05 @INV-06 @CLJ-SECRET-SEC-01
  Scenario Outline: Secondary secret surfaces in ex-data headers and JVM system properties are redacted with 64-hex SHA-256
    Given a live Clojure tracepoint or REPL inspection captures runtime metadata from "<secret_surface>"
    When the captured record is emitted into the Supervisor in-memory DBMS
    Then the secret value is replaced with a typed "redacted_secret" sentinel carrying a full 64-char hex SHA-256 fingerprint
    And 0 plaintext credential bytes appear in DBMS rows, tracepoint logs, or error notices

    Examples:
      | secret_surface                      |
      | ex_data_authorization_header        |
      | jvm_system_property_db_password     |

  @bad @UC-06 @INV-02 @INV-08 @CLJ-QL-01
  Scenario: AI DBMS QL cross-domain join runs in Supervisor and surfaces unresolved dynamic links without silent omission
    Given "clj.io_ops" contains 1 exact HoneySQL insert into "public.orders" and 1 dynamic runtime table expression
    And "pg://dev" publishes "pg.tables" in the Supervisor in-memory DBMS
    When an AI agent executes a QL join of "clj.io_ops" with "pg.tables" without loading any visual Lens
    Then the Supervisor returns structured YAML/JSON rows for the exact match alongside "unresolved_count: 1" in response meta
    And the Clojure Language Pack performs 0 direct network or driver calls to PostgreSQL

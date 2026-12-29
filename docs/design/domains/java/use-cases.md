# Domain Design Specification: Java Language Pack

- **Vector:** `language-pack`
- **Technology:** `java`
- **Capability Specs:** [`base_language-pack.yaml`](base_language-pack.yaml) (`1.1`..`10.2`, extends `common/general_language-pack_base.yaml`) and [`qol_language-pack.yaml`](qol_language-pack.yaml) (`Q1.1`..`Q9.1`, extends `common/general_language-pack_qol.yaml`)
- **Reference Contract:** [`docs/design/vectors/language-pack/CONTRACT.md`](../../vectors/language-pack/CONTRACT.md)

---

## Scope

First-class 100% open-source enterprise **Java** Language Pack covering **JDK 17/21/25**, **Maven (`pom.xml` multi-module)**, **Gradle (`build.gradle.kts`, toolchains)**, **Spring Boot / Jakarta EE**, **JPA/Hibernate/JPQL**, **Lombok/MapStruct APT**, **JUnit 5 / TestNG / JMH**, **JDWP**, and live JVM observability (**`jattach` / JFR / `async-profiler` / non-breaking tracepoints**). It unifies **(1) static disk sources & `.jar` bytecode**, **(2) unsaved in-memory `ram://` Lens forks**, and **(3) live running JVMs** (local tests, ephemeral playground, JDWP targets, and production pods) inside Bloodmacs's Editor-DBMS architecture. Every structured capability publishes typed facts into the Supervisor in-memory DBMS supporting at least `[json, yaml]` lenses and schema-valid `meta.lens_bindings` from [`docs/design/lenses.yaml`](../../lenses.yaml).

## Non-Goals

- Editor UI themes, window layout chrome, or proprietary vendor-locked language servers (e.g., paywalled JetBrains/Oracle enterprise extensions).
- Direct JDBC, Kafka client, HTTP, or Kubernetes API calls inside the Java Language Pack (all cross-domain joins from `@Entity`/`@Query`, `@KafkaListener`, `@Value`, and `@GetMapping` execute inside the `Supervisor`).
- Autonomous AI execution of production HotSwaps, JDWP expression evaluations, Stop-The-World `jmap` heap dumps, or production deployments (strictly policy-blocked or human-confirmed via `Mutator`).
- Mandatory LLM calls for static stub indexing, Project X-Ray, Record/Bean-Validation/OpenAPI fixture synthesis, Typed-Hole JUnit 5 scaffolding, or declarative Supervisor pipeline-to-Java-Streams compilation.

## Actors

- **Developer:** navigates multi-module Maven/Gradle + Spring Boot codebases across JDK 17/21/25, inspects bytecode and lazy JPA/Stream runtime values, runs transactional multi-file Java/JPQL/YAML refactorings, prototypes in zero-git-dirt `JShell`/in-memory `JavaCompiler` playgrounds, runs JUnit 5/JDWP, and compares speculative A/B JMH forks.
- **Data Analyst / Data Engineer:** profiles `100,000+`-item runtime `List`/`Stream`/Hibernate results in `O(window)` via `table`/`analytics`/`pie` Lenses without triggering lazy proxy explosions, synthesizes boundary fixtures from Bean Validation/OpenAPI/PostgreSQL schemas, and compiles sculpted Supervisor DataLake pipelines into idiomatic Java Records and Streams.
- **Architect / Tech Lead:** inspects deterministic Project X-Ray graphs (Maven/Gradle module dependencies, `@RestController`/`@KafkaListener`/`@Scheduled` entrypoints, Spring `@Bean` wiring, `@Transactional`/`@Cacheable` proxy self-invocation traps, module cycles, dead beans/methods) and enforces continuous `Live Invariant Pins`.
- **SRE / DevOps:** attaches read-only via `java-live-attach-tls` (`jattach`/JFR/`async-profiler`) to production JVM pods with verified JAR/class SHA-256 commit identity, captures non-STW CPU/allocation flamegraphs, HikariPool/monitor deadlock snapshots, and rate-limited auto-TTL Arthas-style tracepoints with full 64-hex secret redaction.
- **AI-Agent Co-Author:** queries deterministic Java DBMS tables (`java.symbols`, `java.refs`, `java.beans`, `java.endpoints`, `java.io_ops`, `java.unresolved`) joined with sibling PostgreSQL/Kafka/K8s tables via Supervisor QL with zero visual Lenses, then mutates strictly via typed `Mutator` refactorings, `Generator` JUnit 5 Typed-Hole scaffolds, and scoped `FIM` / new-class-in-fork handles.

---

## Contract Mapping

Every capability slot and invariant from `docs/design/vectors/language-pack/CONTRACT.md` is mapped explicitly below:

| Contract ID | Status | Java Language Pack Mapping (YAML Specs) |
|---|---|---|
| `CAP-01` | Supported | Zero-config Maven (`pom.xml` multi-module) and Gradle (`build.gradle.kts`, toolchains) discovery under fail-closed Workspace Trust (`0` plugin/script/APT execution on untrusted open), plus active JDK `--release 17/21/25` and Maven/Spring profile (`dev`/`staging`/`prod`) switching (`base_language-pack.yaml#1.1`, `#1.2`). |
| `CAP-02` | Supported | Cheap incremental static stub index (`<= 128 MiB` baseline) over classes, records, annotations (`@RestController`, `@KafkaListener`, `@Scheduled`, `@Entity`, `@Service`, `@Bean`, `@Value`), module/bean cycles, dead candidates, and deterministic Project X-Ray across disk + `ram://` forks (`base_language-pack.yaml#2.1`, `#2.2`, `qol_language-pack.yaml#Q1.1`). |
| `CAP-03` | Supported | Lazy trusted background Lombok/MapStruct APT expansion, read-only Vineflower/FernFlower `.jar`/`.class` bytecode decompilation, and explicit `confidence` + `unresolved_count` transparency for unexpanded APT types, Java reflection (`Class.forName`/`Method.invoke`), dynamic Criteria/QueryDSL SQL, and Spring AOP (`@Transactional`/`@Cacheable`) proxy self-invocation traps (`base_language-pack.yaml#3.1`, `#3.2`, `qol_language-pack.yaml#Q9.1`). |
| `CAP-04` | Supported | Typed cross-domain hints for JPA `@Entity`/`@Table`/`@Query` (`pg://`), `@KafkaListener`/`KafkaTemplate` (`kafka://`), `@Value`/`@ConfigurationProperties` (`yaml`/`k8s://`), and `@GetMapping`/`@RequestMapping` (`openapi-rest`) with `raw_expr` and `resolution_status` for Supervisor-orchestrated joins (`base_language-pack.yaml#4.1`, `qol_language-pack.yaml#Q2.1`). |
| `CAP-05` | Supported | Transactional multi-file refactors (`Rename` syncing getters/setters/JPQL/`application.yml`/tests, `Change Signature`, `Safe Delete`, `Extract Interface`) merging dirty `ram://` forks with optimistic SHA-256 checks and chained rollback, plus Spotless/Google-Java-Format CI-exact formatting and scoped `FIM` / new class/record in fork (`base_language-pack.yaml#5.1`, `#5.2`). |
| `CAP-06` | Supported | Policy-gated JUnit 5 / TestNG execution, JDWP debugging (`local/dev` fast step/eval/HotSwap vs `prod` hard block), safe lazy runtime collection/Hibernate proxy inspection, and Disk-vs-Live-JVM class-redefine/HotSwap drift detection (`base_language-pack.yaml#6.1`, `#6.2`, `#6.3`, `qol_language-pack.yaml#Q3.1`). |
| `CAP-07` | Supported | Ephemeral in-memory RAM playground (`JShell` / warm in-memory `JavaCompiler` + throwaway child `URLClassLoader` over `target/classes` bound to Supervisor `$var` samples, `0` git dirt) and parallel Speculative Multi-Variant A/B JUnit/JMH benchmark forks (`base_language-pack.yaml#7.1`, `qol_language-pack.yaml#Q4.1`). |
| `CAP-08` | Supported | Live JVM Process X-Ray via `java-live-attach-tls` (`jattach`, `JFR`, `async-profiler`) with mandatory JAR/class SHA-256 commit verification, non-STW CPU/allocation/lock flamegraphs, HikariPool/monitor deadlock RO snapshots, Arthas-style auto-TTL tracepoints with 64-hex secret redaction, and hard `prod` block on STW `jmap` heap dumps/suspend/eval/HotSwap (`base_language-pack.yaml#8.1`, `#8.2`, `#8.3`, `qol_language-pack.yaml#Q5.1`). |
| `CAP-09` | Supported | Seed-deterministic boundary fixture synthesis from Java Records, Bean Validation (`jakarta.validation`), JPA `@Entity`, and OpenAPI schemas, runnable JUnit 5 Typed-Hole TDD harnesses reusing project helpers, and declarative Supervisor pipeline -> idiomatic Java Streams/Records compilation with `0` LLM calls (`base_language-pack.yaml#9.1`, `#9.2`, `qol_language-pack.yaml#Q6.1`, `#Q7.1`). |
| `CAP-10` | Supported | Unified Supervisor DBMS catalog (`java.symbols`, `java.refs`, `java.beans`, `java.endpoints`, `java.io_ops`, `java.unresolved`) for AI QL RAG without visual Lenses, mandatory `[json, yaml]` with valid `meta.lens_bindings`, `O(window)` large-collection analytics, and debounced `Live Invariant Pins` (`base_language-pack.yaml#10.1`, `#10.2`, `qol_language-pack.yaml#Q8.1`). |

### Invariant & Resource Floor Alignment

- `INV-01` enforced via strict static-only discovery on untrusted Maven/Gradle repositories (`0` `mvn`/`gradle` launches, `0` Gradle Kotlin DSL script evaluations, `0` Maven plugins, `0` APT annotation processors until explicit Workspace Trust elevation).
- `INV-02` enforced via explicit `confidence` tags (`exact | structural | runtime_observed | unresolved_dynamic`) and non-zero `unresolved_count` metadata whenever Lombok/MapStruct APT codegen, Java reflection (`Class.forName`/`Method.invoke`), dynamic Criteria/QueryDSL SQL, Spring AOP self-invocation, or syntax-broken files cannot be statically resolved.
- `INV-03` enforced via `O(window)` bounded realization of Java `Stream`/`Iterable` sequences, cyclic JPA bidirectional object graphs (`Order -> OrderItem -> Order`), and Hibernate lazy proxies (`unrealized_tail: true`, `0` implicit proxy SQL triggers in `RO` mode).
- `INV-04` enforced via `0`-byte disk writes on refactor `dry_run` and optimistic SHA-256 conflicts, explicit merging of unsaved `ram://` Lens forks, chained `compensatable` rollback records, and hard `prod` write blocking.
- `INV-05` enforced via mandatory JAR/class SHA-256 and Git commit verification on live JVM attach (opening exact matching commit or decompiled RO source on mismatch), hard refusal of STW `jmap` heap dumps, JDWP thread suspension, live eval, and bytecode HotSwap in `prod`, and enforced `max_hits`, `<= 64 KiB` payload cap, and `auto_ttl <= 60 s` tracepoint cleanup.
- `INV-06` enforced via typed `redacted_secret` sentinels carrying full 64-char hex SHA-256 digests across HTTP `Authorization` headers, Spring `Environment` properties (`spring.datasource.password`), `-D` JVM system properties, JDWP frames, and live tracepoints.
- `INV-07` enforced via `0` untracked or modified repository files during ephemeral `JShell`/`JavaCompiler` playground runs and speculative A/B JUnit/JMH comparisons until explicit `promote` or `commit`.
- `INV-08` enforced via mandatory `[json, yaml]` lenses, validated `meta.lens_bindings` with strict single-unit purity on charts and flamegraphs (`pct_cpu`, `ns`, or `bytes` — never mixed), and Supervisor-only cross-domain joins with zero direct Inspector-to-Inspector coupling.
- **Resource Floor:** `<= 128 MiB` static stub-index budget over `500k` LOC multi-module workspaces, bounded background compiler/APT daemons with `degraded: static_only` fallback, `O(window)` live collection inspection, `<= 64 KiB` per-hit / `<= 60 s` TTL tracepoint ceilings, and zip-bomb/10 MiB line decompression guards.

---

## Use Cases

### UC-01: Untrusted Maven/Gradle Discovery, Cheap Static Project X-Ray & Honest APT/Reflection/AOP Uncertainty
- **Actor:** Developer / Architect / AI-Agent Co-Author
- **Trigger:** User or AI agent opens a multi-module Maven (`pom.xml`) or Gradle (`build.gradle.kts`) Spring Boot repository (`base_language-pack.yaml#1.1..4.1`, `qol_language-pack.yaml#Q1.1`, `#Q9.1`).
- **Preconditions:** Repository exists on disk; workspace may be untrusted and may use Lombok/MapStruct APT, Java reflection, dynamic Criteria/QueryDSL SQL, Spring profiles (`dev`/`staging`/`prod`), or unsaved edits in `ram://` forks.
- **Observable Outcome:** Untrusted open executes `0` Maven plugins, `0` Gradle scripts, and `0` annotation processors; static stub indexing publishes `java.symbols`, `java.refs`, `java.beans`, `java.endpoints`, `java.io_ops`, and `java.unresolved` to the Supervisor in-memory DBMS within `<= 128 MiB` RAM; emits typed cross-domain hints (`pg://`, `kafka://`, `yaml`/`k8s://`, `openapi-rest`); and flags every unexpanded Lombok/MapStruct member, reflection call, dynamic Criteria query, and `@Transactional`/`@Cacheable` proxy self-invocation trap with explicit `unresolved_count > 0` and concrete impact.
- **Failure & Recovery:** Corrupt `.class` entries in classpath JARs, syntax-broken `ram://` edits, or missing JDK toolchains emit per-file diagnostics and degrade to `static_only` without discarding valid sibling modules.
- **Definition of Done:**
  - [ ] Opening an untrusted Maven or Gradle repository executes `0` `mvn`/`gradle` processes, `0` Gradle build-script evaluations, and `0` annotation processors prior to explicit Workspace Trust approval.
  - [ ] Project X-Ray publishes `java.symbols`, `java.refs`, `java.beans`, `java.endpoints`, `java.io_ops`, and `java.unresolved` supporting `[json, yaml, graph, table, analytics]` with schema-valid `meta.lens_bindings.graph` and `meta.lens_bindings.analytics`.
  - [ ] Every unexpanded Lombok/MapStruct type, `Class.forName`/`Method.invoke` call, dynamic Criteria/QueryDSL query, and `@Transactional` self-invocation site appears in `unresolved_items` or `aop_traps` with `unresolved_count >= 1` rather than returning silent `0`-reference results.

### UC-02: Safe Lazy JVM Inspection, Targeted JUnit 5 / JDWP & Disk-vs-Live-JVM HotSwap Drift
- **Actor:** Developer / Data Analyst
- **Trigger:** User executes targeted JUnit 5 / TestNG tests over a `ram://` fork, inspects a live `Stream` or Hibernate entity graph in JDWP, or audits live JVM loaded classes against disk (`base_language-pack.yaml#6.1..6.3`, `qol_language-pack.yaml#Q3.1`, `#Q8.1`).
- **Preconditions:** Trusted `local/dev` workspace with compiled `target/classes` or active JDWP target session.
- **Observable Outcome:** Live runtime inspection bounds `java.util.stream.Stream` and `Iterable` realization to `sample_size` (`50`), detects bidirectional JPA cycles at `max_depth = 4` (`cycle_detected: true`), preserves uninitialized Hibernate lazy proxies without firing implicit SQL (`unrealized_tail: true`), and detects Disk-vs-Live-JVM bytecode SHA-256 drift including unsupported structural `RedefineClasses` field additions with explicit Mutator reload handles.
- **Failure & Recovery:** Oversized `10 MiB` single-line stacktraces, zip-bomb JARs, or mid-step JDWP TCP EOF emit explicit fault statuses (`stream_line_truncated_64k`, `archive_expansion_limit_exceeded`, `jdwp_socket_eof`) while preserving all previously cached RAM snapshots.
- **Definition of Done:**
  - [ ] Inspecting an infinite `Stream.iterate(...)` or uninitialized Hibernate `@OneToMany` proxy realizes at most `50` items, sets `unrealized_tail: true`, and triggers `0` implicit lazy SQL queries in `RO` mode.
  - [ ] Inspecting a cyclic `Order -> OrderItem -> Order` object graph halts at `max_depth = 4` with `cycle_detected: true` and `0` stack-overflow errors.
  - [ ] Disk-vs-Live-JVM drift audit compares live loaded `.class` SHA-256 hashes against disk/`ram://` bytecode and tags structural schema changes (added fields/annotations) as `redefine_requires_restart` rather than failing silently during HotSwap.

### UC-03: Transactional Multi-File Java/JPQL/YAML Refactoring, Spotless Formatting & Scoped FIM
- **Actor:** Developer / AI-Agent Co-Author
- **Trigger:** User or AI renames a JPA `@Entity` field across Java getters/setters, `@Query` JPQL, `application.yml`, and JUnit 5 tests, invokes `Change Signature`/`Safe Delete`/`Extract Interface`, or applies a scoped `FIM` / new record inside a `ram://` fork (`base_language-pack.yaml#5.1`, `#5.2`).
- **Preconditions:** Static stub index is populated; one or more affected files may hold unsaved user edits in `ram://` Lens forks.
- **Observable Outcome:** `dry_run` merges dirty `ram://` forks, formats affected hunks per repository Spotless/Google-Java-Format rules, emits valid `meta.lens_bindings.diff` with `0` bytes written to disk; commit verifies optimistic SHA-256 file hashes, applies atomically, and records a `compensatable` rollback step; `Safe Delete` blocks automatically when reflection or Spring `@Qualifier`/`@Value` unresolved references exist.
- **Failure & Recovery:** Concurrent external disk edits abort commit with `optimistic_hash_conflict` and `0` disk bytes written; invalid syntax, type mismatch, or Spotless failure in a scoped `FIM` rejects inside the `ram://` fork while keeping the prior valid fork recoverable.
- **Definition of Done:**
  - [ ] Renaming a JPA `@Entity` field updates Java getters/setters, JPQL `@Query` strings, `application.yml` property bindings, and JUnit tests in one atomic plan while merging unsaved `ram://` forks.
  - [ ] `dry_run` previews, `optimistic_hash_conflict` aborts, and `Safe Delete` unresolved-reference blocks write `0` bytes to disk and keep the staged `ram://` fork intact.
  - [ ] Every committed refactor records a `compensatable` rollback handle restoring exact pre-commit SHA-256 file hashes.

### UC-04: Ephemeral RAM Playground (`JShell` / In-Memory `JavaCompiler`) & Speculative A/B JMH/JUnit Forks
- **Actor:** Developer / Data Analyst / AI-Agent Co-Author
- **Trigger:** User or AI runs an ad-hoc Java snippet over project classes and Supervisor `$pg_orders` / `$kafka_events` samples in RAM, or evaluates `fork:variant-a` vs `fork:variant-b` against JUnit 5 and JMH (`base_language-pack.yaml#7.1`, `qol_language-pack.yaml#Q4.1`).
- **Preconditions:** Trusted `local/dev` workspace with compiled `target/classes`; optional `$var` sample loaded in Supervisor RAM.
- **Observable Outcome:** Playground compiles and runs in RAM via `JShell` or warm in-memory `JavaCompiler` + throwaway child `URLClassLoader` with `disk_bytes_written: 0` and `git_dirty: false`, allowing `discard` or `promote` to a real JUnit 5 test or method via `Mutator`; speculative A/B comparison runs isolated JUnit 5 suites and single-unit JMH benchmarks (`unit_purity: "ns"`) across parallel RAM forks and commits only the explicitly selected winner.
- **Failure & Recovery:** Infinite loops or `OutOfMemoryError` inside the playground interrupt on timeout/memory cap, unload the throwaway child `URLClassLoader`, leave `0` modified or untracked repository files, and keep sibling A/B variants uncontaminated.
- **Definition of Done:**
  - [ ] Ephemeral playground execution resolves project classes from `target/classes` and Supervisor `$var` bindings with `disk_bytes_written: 0` and `git_dirty: false`.
  - [ ] Speculative A/B comparison executes JUnit 5 tests and single-unit JMH benchmarks (`unit: ns`, never mixing latency and allocation bytes on one chart) across `2+` RAM forks with `0` cross-variant contamination.
  - [ ] Interrupting a runaway playground loop terminates evaluation within `1000 ms`, unloads the throwaway child `URLClassLoader`, and leaves `0` repository files modified.

### UC-05: Non-Breaking Production JVM Live Process X-Ray (`jattach`/JFR/`async-profiler`) & Safe Intrusion Policy
- **Actor:** SRE / DevOps / Developer
- **Trigger:** Operator attaches via `java-live-attach-tls` to a running production or staging JVM pod to investigate latency spikes, N+1 Hibernate SQL, HikariPool exhaustion, or thread deadlocks (`base_language-pack.yaml#8.1..8.3`, `qol_language-pack.yaml#Q5.1`).
- **Preconditions:** Isolated tunnel and vault credentials exist; target JVM PID/pod is reachable; environment profile is tagged (`prod`, `staging`, or `local/dev`).
- **Observable Outcome:** Attach verifies running JAR/class SHA-256 and Git commit identity against the workspace (loading exact commit or decompiled RO bytecode on mismatch); streams non-STW `async-profiler`/JFR CPU or allocation flamegraphs (`flamegraph` Lens, strict single-unit purity), read-only HikariPool and monitor deadlock graphs, and Arthas-style bounded auto-TTL tracepoints (`max_hits`, `<= 65536` bytes, `ttl_sec <= 60`) with full 64-hex SHA-256 secret redaction across `Authorization` headers, Spring `Environment`, and `-D` JVM properties; blocks STW `jmap` heap dumps, JDWP thread suspension, live eval, and bytecode HotSwap on `prod`.
- **Failure & Recovery:** Tunnel drops or TTL expiry automatically detach bytecode tracepoints leaving `0` residual instrumentation hooks; commit mismatch refuses misaligned local source mapping and surfaces both commit SHAs.
- **Definition of Done:**
  - [ ] Live attach verifies target JAR/class SHA-256 and commit identity before line mapping and switches to exact matching commit or read-only decompiled bytecode on mismatch.
  - [ ] Under `prod_strict_ro` policy, STW `jmap` heap dumps, JDWP thread suspension, arbitrary expression evaluation, and bytecode HotSwap return `prod_policy_blocked` with `0` runtime mutations.
  - [ ] Non-breaking tracepoints enforce `max_hits`, `<= 65536`-byte payload truncation, automatic hook removal on cap/TTL/disconnect, and full 64-char hex SHA-256 `redacted_secret` digests with `0` plaintext bytes across `Authorization` headers, Spring `Environment`, and `-D` JVM properties.

### UC-06: Deterministic Record/Bean-Validation/OpenAPI Synthesis, Typed-Hole JUnit 5 TDD, Pipeline-to-Streams & AI DBMS QL RAG
- **Actor:** Developer / Data Analyst / AI-Agent Co-Author
- **Trigger:** User or AI generates boundary fixtures and Java 21 `record` / JPA `@Entity` scaffolds from PostgreSQL/OpenAPI schemas, creates a JUnit 5 Typed-Hole TDD harness, compiles a declarative Supervisor pipeline into Java Streams, or runs cross-domain AI DBMS QL joins (`base_language-pack.yaml#9.1..10.2`, `qol_language-pack.yaml#Q2.1`, `#Q6.1`, `#Q7.1`).
- **Preconditions:** Java DBMS tables (`java.symbols`, `java.refs`, `java.beans`, `java.endpoints`, `java.io_ops`, `java.unresolved`) are published in the Supervisor in-memory DBMS; optional sibling `pg://`/`kafka://`/`openapi-rest` schemas exist in Supervisor RAM.
- **Observable Outcome:** Deterministic `Generator` emits bit-for-bit `seed`-reproducible boundary fixtures, runnable JUnit 5 harnesses reusing project test builders bound to a `@hole`, and idiomatic Java Streams/Records compiled from declarative pipelines (`0` LLM calls, `0` disk writes until commit); AI agents execute structured QL `SELECT`/`JOIN` queries across `java.*` and sibling tables with `0` visual Lenses and explicit `unresolved_count` metadata; `Live Invariant Pins` debounce edits and cancel stale runs automatically.
- **Failure & Recovery:** Contradictory Bean Validation annotations (`@Min(100)` + `@Max(10)`) fail fast before generating fixture `1`; unsupported or cyclic pipeline nodes fail upfront with exact node IDs rather than emitting uncompilable Java source.
- **Definition of Done:**
  - [ ] Repeating Bean Validation fixture synthesis, JUnit 5 Typed-Hole TDD generation, or pipeline-to-Java-Streams compilation with identical `seed` produces bit-for-bit identical RAM fork hunks with `0` LLM calls and `0` disk bytes written.
  - [ ] Contradictory validation bounds (`@Min(100)` + `@Max(10)`) and unsupported/cyclic pipeline nodes fail upfront with explicit error codes and conflicting constraint/node IDs, staging `0` invalid files.
  - [ ] AI DBMS QL queries join `java.io_ops` with `pg.tables` or `kafka.topics` inside the Supervisor with `0` direct JDBC/Kafka calls from the Java Language Pack and always emit `unresolved_count` in response `meta`.

---

## Assumptions

- Target Java workspaces use standard JDK `17+` (`--release 17/21/25`), Maven (`pom.xml`), or Gradle (`build.gradle`/`build.gradle.kts` with Gradle Toolchains); when a local JDK or build tool is unavailable, the Language Pack operates strictly in `static_only` mode without crashing.
- Non-breaking production JVM observability relies on standard JVM dynamic attach (`jattach`, `JFR`, `async-profiler`, or bounded instrumentation agent) over isolated `java-live-attach-tls` tunnels; if container security policies (`--read-only`, `SYS_PTRACE` drop, or `-XX:+DisableAttachMechanism`) block attach, the Language Pack reports `attach_permission_denied` explicitly.
- All cross-domain joins (`java.io_ops` joined with `pg://`, `kafka://`, `k8s://`, or `openapi-rest`) execute exclusively inside the `Supervisor` in-memory DBMS; the Java Language Pack emits pure typed hints with `raw_expr` and `resolution_status`.

---

## Contract Gaps

None — all ten `language-pack` capability slots (`CAP-01`..`CAP-10`) and all eight invariants (`INV-01`..`INV-08`) map completely onto open-source enterprise Java workflows without platform-level conflicts.

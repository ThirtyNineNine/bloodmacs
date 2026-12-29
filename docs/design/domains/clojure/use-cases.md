# Domain Design Specification: Clojure Language Pack

- **Vector:** `language-pack`
- **Technology:** `clojure`
- **Capability Specs:** [`base_language-pack.yaml`](base_language-pack.yaml) (`1.1`..`10.2`, extends `common/general_language-pack_base.yaml`) and [`qol_language-pack.yaml`](qol_language-pack.yaml) (`Q1.1`..`Q8.1`, extends `common/general_language-pack_qol.yaml`)
- **Reference Contract:** [`docs/design/vectors/language-pack/CONTRACT.md`](../../vectors/language-pack/CONTRACT.md)

---

## Scope

First-class Language Pack for **Clojure** across **JVM Clojure (`.clj`), ClojureScript (`.cljs`), Reader-Conditional shared code (`.cljc`), and Babashka (`bb.edn`)**, unifying static project indexing (`deps.edn`, `project.clj`, `shadow-cljs.edn`, classpath JARs), unsaved `ram://` Lens forks, and live runtimes (`nREPL`, plain `Socket REPL`, and attached JVM processes) inside Bloodmacs's Editor-DBMS architecture. Every structured capability emits typed records into the Supervisor in-memory DBMS supporting at least `[json, yaml]` lenses (plus `edn` where native) and schema-valid `meta.lens_bindings` from [`docs/design/lenses.yaml`](../../lenses.yaml).

## Non-Goals

- Editor UI themes, custom keymaps, or window layout chrome (belong to the UI shell layer).
- Direct database, message broker, or Kubernetes protocol calls inside the Clojure Language Pack (all cross-domain joins from SQL/HoneySQL, Kafka topics, or config keys run in the `Supervisor`).
- Autonomous AI execution of production `nREPL` mutations, live JVM hot-swaps, or production deployments (strictly human-confirmed via `Mutator` policy gates).
- Mandatory LLM calls for static indexing, Project X-Ray, Malli/spec fixture generation, or declarative pipeline-to-Clojure compilation.

## Actors

- **Developer:** navigates Clojure/ClojureScript/Java-interop codebases, inspects lazy runtime data, runs S-expression and namespaced-keyword refactors, evaluates in ephemeral RAM playgrounds, debugs via REPL, and compares speculative A/B forks.
- **Data Analyst / Data Engineer:** explores `100,000+`-item EDN maps/sequences returned from REPL or `tap>` in `table`/`analytics`/`chart` Lenses, synthesizes boundary Malli/spec fixtures, and compiles sculpted Supervisor DataLake pipelines into idiomatic Clojure code.
- **Architect / Tech Lead:** inspects deterministic Project X-Ray graphs (Reitit/Compojure routes, Integrant/Component wiring, `ns` cycles, dead `var`s, external DB/Kafka boundaries) and enforces continuous `Live Invariant Pins`.
- **SRE / DevOps:** attaches read-only to live production JVM Clojure pods via non-STW `clj-async-profiler`/JFR flamegraphs and rate-limited auto-TTL tracepoints with verified binary commit identity and redacted secrets.
- **AI-Agent Co-Author:** queries Clojure DBMS tables (`clj.symbols`, `clj.refs`, `clj.flows`, `clj.unresolved`, `clj.repl_drift`) joined with sibling Inspector tables via QL with zero visual Lenses, then mutates strictly via typed procedures, `Generator` TDD scaffolds, and scoped `FIM` / module-in-fork handles.

---

## Contract Mapping

Every capability slot and invariant from `docs/design/vectors/language-pack/CONTRACT.md` is mapped explicitly below:

| Contract ID | Status | Clojure Language Pack Mapping (YAML Specs) |
|---|---|---|
| `CAP-01` | Supported | Zero-config discovery of `deps.edn`/`project.clj`/`shadow-cljs.edn`/`bb.edn`, classpath JARs, `.cljc` active dialect selection (`:clj`/`:cljs`/`:bb`), and fail-closed Workspace Trust (`base_language-pack.yaml#1.1`, `#1.2`). |
| `CAP-02` | Supported | Cheap static indexing of `ns`, `def`/`defn`/`defmacro`/`defprotocol`/`defmulti`/`defmethod`, namespaced keywords, and deterministic Project X-Ray across disk + `ram://` forks (`base_language-pack.yaml#2.1`, `#2.2`, `qol_language-pack.yaml#Q1.1`). |
| `CAP-03` | Supported | Lazy/background macroexpansion and Java-interop bytecode decompilation with explicit `confidence` tags and `unresolved_dynamic` reporting for unexpanded macros, broken parens, and dynamic reflection (`base_language-pack.yaml#3.1`, `#3.2`). |
| `CAP-04` | Supported | Typed cross-domain hints for `next.jdbc`/HoneySQL tables, Jackdaw/Kafka topics, Reitit HTTP routes, and Integrant/env config keys with `raw_expr` and `resolution_status` for Supervisor joins (`base_language-pack.yaml#4.1`, `qol_language-pack.yaml#Q2.1`). |
| `CAP-05` | Supported | Transactional structural S-expression transforms, multi-file `var` and namespaced-keyword (`::o/keys`) refactors across `.clj`/`.cljc`/`.edn`, `cljfmt`/`zprint` formatting, scoped `FIM`, and module-in-fork creation merging dirty RAM forks (`base_language-pack.yaml#5.1`, `#5.2`). |
| `CAP-06` | Supported | Policy-gated `nREPL` / `Socket REPL` evaluation (`local/dev` fast streaming vs `prod` hard block), ordered per-session eval journal, `Kaocha`/`clojure.test` runner, form debugger/JDWP control, and Disk-vs-Live-JVM Drift Diff (`base_language-pack.yaml#6.1`, `#6.2`, `#6.3`, `qol_language-pack.yaml#Q3.1`). |
| `CAP-07` | Supported | Ephemeral RAM Playground bound to live `nREPL` + Supervisor `$var` samples (`0` git dirt, discard or promote to `deftest`/`defn`) and parallel Speculative Multi-Variant A/B fork comparison (`base_language-pack.yaml#7.1`, `qol_language-pack.yaml#Q4.1`). |
| `CAP-08` | Supported | Live JVM process attach with commit/bytecode identity verification, non-STW `clj-async-profiler`/JFR flamegraphs, live atom/thread-pool RO snapshots, rate-limited auto-TTL tracepoints, and policy-blocked prod eval/hot-swap (`base_language-pack.yaml#8.1`, `#8.2`, `qol_language-pack.yaml#Q5.1`). |
| `CAP-09` | Supported | Deterministic `Malli`/`clojure.spec` boundary EDN fixture synthesis, live DB/broker schema -> Malli + HoneySQL synthesis, Typed-Hole TDD suite generation, and declarative DataLake pipeline -> idiomatic Clojure compilation (`base_language-pack.yaml#9.1`, `#9.2`, `qol_language-pack.yaml#Q6.1`, `#Q7.1`). |
| `CAP-10` | Supported | Unified Supervisor DBMS table/procedure catalog for AI QL queries (0 visual Lenses required), mandatory `[json, yaml]` + `edn` outputs with valid `meta.lens_bindings`, and debounced `Live Invariant Pins` (`base_language-pack.yaml#10.1`, `#10.2`, `qol_language-pack.yaml#Q8.1`). |

### Invariant & Resource Floor Alignment

- `INV-01` enforced via strict static-only discovery on untrusted repositories (`0` `deps.edn` alias execution, `0` JVM launch, `0` macro evaluation until Workspace Trust elevation).
- `INV-02` enforced via explicit `confidence` fields (`exact | structural | runtime_observed | unresolved_dynamic`) and non-zero `unresolved_count` metadata whenever custom macros, malformed forms, or dynamic SQL/topics cannot be statically resolved.
- `INV-03` enforced via bounded `O(window)` realization of `clojure.lang.LazySeq` and cyclic object graphs, explicit `unrealized_tail: true` sentinels, exact EDN types (`BigDecimal`, `Ratio`, `#uuid`, `(meta x)`), and explicit confirmation before realizing lazy chunks on `prod` sessions.
- `INV-04` enforced via `0`-byte disk writes on refactor `dry_run`, optimistic SHA-256 file hash conflict halting, explicit merging of unsaved RAM `Lens` forks, and `prod` write policy blocking.
- `INV-05` enforced via mandatory VCS commit/class-bytecode verification on live JVM attach (switching to matching commit/decompiled RO view on mismatch), hard refusal of STW heap dumps / thread pause / `eval` / hot-swap in `prod`, and enforced `max_hits` + `max_bytes <= 64 KiB` + auto-TTL tracepoint cleanup.
- `INV-06` enforced via typed `redacted_secret` sentinels with full 64-char hex SHA-256 digests across Integrant secrets, env config, REPL frames, and live tracepoints.
- `INV-07` enforced via `0` untracked or modified repository files during ephemeral playground runs and speculative A/B variant comparisons until explicit `promote` or `commit`.
- `INV-08` enforced via mandatory `[json, yaml]` lenses, validated `meta.lens_bindings` (single-unit purity on charts and flamegraphs), and Supervisor-only cross-domain joins with zero direct Inspector-to-Inspector coupling.
- **Resource Floor:** `<= 128 MiB` static index budget over `500k` LOC, bounded JVM/LSP memory ceilings with `degraded: static_only` fallback, `O(window)` lazy inspection, and `<= 64 KiB` per-hit / `<= 60 s` TTL tracepoint caps.

---

## Use Cases

### UC-01: Untrusted Discovery, Cheap Static Project X-Ray & Honest Macro Uncertainty
- **Actor:** Developer / Architect / AI-Agent Co-Author
- **Trigger:** User or AI agent opens a Clojure repository containing `deps.edn`, `.clj`, `.cljs`, and `.cljc` files (`base_language-pack.yaml#1.1..4.1`, `qol_language-pack.yaml#Q1.1`).
- **Preconditions:** Target repository path exists on disk; workspace may be untrusted and may contain custom macros or malformed edits in RAM forks.
- **Observable Outcome:** Untrusted open runs `0` JVM processes or macro evaluations, indexes static symbols/namespaces/entrypoints/config keys across disk and `ram://` forks, publishes tables (`clj.symbols`, `clj.refs`, `clj.entrypoints`, `clj.flows`, `clj.io_ops`, `clj.unresolved`) to the Supervisor in-memory DBMS, emits cross-domain hints for SQL/Kafka/HTTP, and flags every unexpanded macro or dynamic reference with explicit `unresolved_count > 0` and impact description.
- **Failure & Recovery:** Unbalanced parentheses in an edited file, missing JDK/CLI tools, or unreadable files emit per-file diagnostics and degrade to `static_only` without discarding valid sibling namespaces.
- **Definition of Done:**
  - [ ] Opening an untrusted Clojure repository executes `0` JVM startups, `0` `deps.edn` alias downloads, and `0` macro evaluations before explicit trust approval.
  - [ ] Project X-Ray publishes `entrypoints`, `flows`, `config_surface`, `ns_cycles`, `dead_vars`, and `cross_domain_links` supporting `[json, yaml, edn, graph, table]` with valid `meta.lens_bindings.graph`.
  - [ ] Every custom unexpanded macro, syntax-broken file, and dynamic SQL/topic expression appears in `unresolved_items` with `unresolved_count > 0` rather than returning silent `0`-reference results.

### UC-02: Safe LazySeq / EDN Live Inspection & Disk-vs-Live-REPL Drift Detection
- **Actor:** Developer / Data Analyst
- **Trigger:** User evaluates an expression returning a `100,000+`-item map or infinite `LazySeq`, inspects a `tap>` stream, or audits live REPL state against disk (`base_language-pack.yaml#6.1`, `#6.2`, `qol_language-pack.yaml#Q3.1`).
- **Preconditions:** Trusted workspace connected to a local `nREPL` or plain `Socket REPL` (with or without `cider-nrepl` middleware).
- **Observable Outcome:** Live values stream in `O(window)` memory preserving exact `BigDecimal`, `Ratio`, `#uuid`, sets, and `(meta x)`, halting realization at `sample_size` with `unrealized_tail: true`; Disk-vs-REPL drift diff lists stale JVM `var`s deleted on disk, orphaned `defmethod` dispatch entries, and unsaved `ram://` fork mismatches, with one-step `ns-unmap` / `remove-method` cleanup via `Mutator`.
- **Failure & Recovery:** Infinite lazy sequences, cyclic Java object graphs, or dropped `nREPL` sockets never freeze input or exhaust RAM; cached snapshots stay readable and plain `Socket REPL` degrades cleanly without middleware.
- **Definition of Done:**
  - [ ] Inspecting `(range)` or a `100,000`-element `LazySeq` realizes at most `sample_size` (`50`) items, sets `unrealized_tail: true`, and maintains `O(window)` memory.
  - [ ] Lossless EDN output preserves `Ratio` (`1/3`), `BigDecimal` (`149.90M`), `#uuid`, sets, and `(meta x)` with `0` coercion errors.
  - [ ] Drift inspection detects deleted-on-disk JVM `var`s and orphaned `defmethod` entries and pairs each item with an explicit `Mutator` remediation handle (`ns_unmap` or `remove_method`).

### UC-03: Transactional Multi-File S-Expr & Namespaced-Keyword Refactoring + Scoped FIM
- **Actor:** Developer / AI-Agent Co-Author
- **Trigger:** User or AI renames a `var` or namespaced keyword (`:orders.domain/total` -> `:orders.domain/gross`) across `.clj`/`.cljc`/`.edn`, applies structural S-expr transforms, or fills a scoped `FIM` / new module in a RAM fork (`base_language-pack.yaml#5.1`, `#5.2`).
- **Preconditions:** Static index is loaded; one or more affected files may hold unsaved edits in `ram://` Lens forks.
- **Observable Outcome:** `dry_run` merges dirty RAM forks, computes exact multi-file hunks across destructuring (`{::o/keys [total]}`), `#?(:clj ... :cljs ...)` branches, and EDN config files with `0` bytes written to disk; commit verifies optimistic SHA-256 hashes, applies atomically, formats per `cljfmt`/`zprint` config, and records a `compensatable` chained rollback step.
- **Failure & Recovery:** Concurrent external disk edits abort commit with exact conflicting file hashes while preserving the staged RAM fork; unresolved dynamic keyword construction halts or warns explicitly prior to commit.
- **Definition of Done:**
  - [ ] Renaming a namespaced keyword updates `{::ns/keys [...]}`, qualified literals, `.cljc` dialect branches, and `.edn` schema references in one atomic plan while merging unsaved `ram://` forks.
  - [ ] `dry_run` and optimistic hash conflicts write `0` bytes to disk and preserve all staged edits in the RAM fork.
  - [ ] Every committed refactor records a `compensatable` history step supporting chained rollback to pre-commit file hashes.

### UC-04: Ephemeral In-Project Playground & Speculative Multi-Variant A/B Forks
- **Actor:** Developer / Data Analyst / AI-Agent Co-Author
- **Trigger:** User or AI prototypes an algorithm in RAM bound to a live Supervisor `$var` sample from PostgreSQL/Kafka, or compares `Variant A` vs `Variant B` in parallel forks (`base_language-pack.yaml#7.1`, `qol_language-pack.yaml#Q4.1`).
- **Preconditions:** Trusted `local/dev` workspace with active REPL/test runtime; optional `$var` dataset bound in Supervisor RAM.
- **Observable Outcome:** Playground evaluates expressions against real project namespaces and `$var` samples with `0` bytes written to the git working tree (`git_dirty: false`) and supports `discard` or `promote` to `deftest`/`defn`; speculative comparison executes `Kaocha` tests, benchmarks, allocation counts, and `ns`-cycle checks across isolated RAM forks, rendering single-unit comparison charts and committing only the chosen winner.
- **Failure & Recovery:** Infinite loops, timeouts, or out-of-memory evaluations cancel deterministically, discard throwaway state, and leave the working tree and sibling variants uncorrupted.
- **Definition of Done:**
  - [ ] Ephemeral playground evaluation executes against project namespaces and Supervisor `$var` bindings with `disk_bytes_written: 0` and `git_dirty: false`.
  - [ ] Speculative A/B comparison runs isolated tests and single-unit benchmark metrics (`ns` or `bytes`, never mixed on one chart) across `2+` RAM forks with `0` cross-variant contamination.
  - [ ] Canceling a runaway playground evaluation aborts within `1` second and leaves prior cached results and repository files unchanged.

### UC-05: Non-Breaking Production Live Process X-Ray, Flamegraph & Safe Intrusion Policy
- **Actor:** SRE / DevOps / Developer
- **Trigger:** Operator attaches to a running production or staging JVM Clojure pod to diagnose latency spikes, N+1 SQL queries, or HikariPool exhaustion (`base_language-pack.yaml#8.1`, `#8.2`, `qol_language-pack.yaml#Q5.1`).
- **Preconditions:** Isolated tunnel and vault credentials exist; target JVM PID/pod is reachable; environment profile is tagged (`prod`, `staging`, or `local/dev`).
- **Observable Outcome:** Attach verifies target commit/class bytecode hash against the workspace (loading exact matching commit or decompiled RO source on mismatch); streams non-STW `clj-async-profiler` CPU/allocation flamegraphs (`flamegraph` Lens, strict single-unit purity), live atom/thread-pool snapshots, and bounded non-breaking tracepoints (`max_hits`, `<= 64 KiB`, `ttl_sec <= 60`) with full 64-hex `redacted_secret` digests; blocks STW heap dumps, thread suspension, arbitrary `eval`, and hot-swap on `prod`.
- **Failure & Recovery:** Tunnel drops or TTL expiry automatically detach tracepoints with `0` residual bytecode instrumentation; commit mismatch refuses misaligned source line mapping and surfaces exact commit SHAs.
- **Definition of Done:**
  - [ ] Live attach verifies running JVM commit/bytecode hash before mapping source lines and opens exact matching commit or decompiled RO source on mismatch.
  - [ ] Under `prod` policy, STW heap dumps, thread suspension, arbitrary `eval`, and hot-swap are rejected with `0` invasive runtime mutations.
  - [ ] Non-breaking tracepoints enforce `max_hits`, `<= 64 KiB` payload cap, `auto_ttl` removal on expiry/disconnect, and 64-char hex SHA-256 redaction on secret fields.

### UC-06: Deterministic Malli/Spec Synthesis, Typed-Hole TDD, Pipeline-to-Code & AI DBMS QL RAG
- **Actor:** Developer / Data Analyst / AI-Agent Co-Author
- **Trigger:** User or AI generates Malli schemas and boundary EDN fixtures from a live DB/broker schema, compiles a sculpted DataLake pipeline into idiomatic Clojure, creates a Typed-Hole TDD suite, or executes cross-domain QL queries (`base_language-pack.yaml#9.1..10.2`, `qol_language-pack.yaml#Q2.1`, `#Q6.1`, `#Q7.1`, `#Q8.1`).
- **Preconditions:** Language Pack tables are published in the Supervisor in-memory DBMS; optional sibling Inspector schema/stats (`pg://`, `kafka://`) available in Supervisor RAM.
- **Observable Outcome:** Deterministic `Generator` produces bit-for-bit `seed`-reproducible boundary EDN fixtures, runnable `Kaocha`/`clojure.test` harnesses reusing project test helpers with failing `@bad`/`@happy` tests bound to a `@hole`, and idiomatic Clojure code compiled from declarative Supervisor pipelines (`0` LLM calls required); AI agents execute structured QL `SELECT`/`JOIN` queries across `clj.*` and sibling Inspector tables receiving structured YAML/JSON with explicit `unresolved_count` metadata and `0` visual Lens dependencies.
- **Failure & Recovery:** Unsatisfiable Malli constraints fail fast before generating fixture `1`; unmapped pipeline operators fail explicitly with exact unsupported node IDs rather than emitting broken Clojure syntax.
- **Definition of Done:**
  - [ ] Running Malli/spec fixture synthesis or TDD scaffold generation twice with the same `seed` produces bit-for-bit identical output with `0` LLM calls and `0` bytes written to disk until commit.
  - [ ] Declarative pipeline-to-Clojure compilation rejects unsupported or cyclic pipeline graphs upfront with exact conflicting node IDs and emits syntactically valid Clojure staged in a RAM fork for supported graphs.
  - [ ] AI DBMS QL queries join `clj.*` tables with sibling Inspector tables inside the Supervisor with `0` direct Inspector-to-Inspector imports and always emit `unresolved_count` in response `meta`.

---

## Assumptions

- Target Clojure runtimes follow standard JVM (`Java 11+`), Clojure CLI (`deps.edn`), Leiningen (`project.clj`), `shadow-cljs`, or Babashka (`bb.edn`) conventions; when `cider-nrepl` middleware is absent, the Language Pack operates over plain `Socket REPL` or static-only mode without failing hard.
- Non-breaking production tracepoints and flamegraphs rely on standard JVM dynamic attach (`JFR` / `async-profiler` / bounded instrumentation) over isolated tunnels; when container privileges block attach, the Language Pack surfaces `attach_permission_denied` explicitly.
- All cross-domain joins (`clj.io_ops` joined with `pg://` or `kafka://`) execute inside the `Supervisor` in-memory DBMS; the Clojure Language Pack only emits typed external reference hints.

---

## Contract Gaps

None — all ten `language-pack` capability slots (`CAP-01`..`CAP-10`) and all eight invariants (`INV-01`..`INV-08`) map completely onto Clojure workflows without platform-level conflicts.

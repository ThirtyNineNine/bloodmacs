# Domain Design Specification: TypeScript / JavaScript Language Pack

- **Vector:** `language-pack`
- **Technology:** `typescript`
- **Capability Specs:** [`base_language-pack.yaml`](base_language-pack.yaml) (`1.1`..`10.2`, extends `common/general_language-pack_base.yaml`) and [`qol_language-pack.yaml`](qol_language-pack.yaml) (`Q1.1`..`Q8.1`, extends `common/general_language-pack_qol.yaml`)
- **Reference Contract:** [`docs/design/vectors/language-pack/CONTRACT.md`](../../vectors/language-pack/CONTRACT.md)

---

## Scope

First-class Language Pack for **TypeScript and JavaScript** across **monorepos (`pnpm`, `npm`, `yarn`, `bun`, `deno`), `tsconfig.json` project references, `ESM` and `CJS` module systems, `node`/`browser`/`edge` targets, JSX/TSX, `.js.map` source-maps, and `.d.ts` declaration files**. It unifies static disk sources, unsaved `ram://` Lens forks, and live runtimes (Vitest/Jest/Playwright, Node/Bun V8 Inspector DAP, HMR dev servers, and live production Node/Bun processes) inside Bloodmacs's Editor-DBMS architecture. Every structured capability emits typed facts into the Supervisor in-memory DBMS supporting mandatory `[json, yaml]` lenses plus schema-valid `meta.lens_bindings` from [`docs/design/lenses.yaml`](../../lenses.yaml).

## Non-Goals

- Editor UI themes, color schemes, syntax-theme chrome, or keybinding packs (owned by the UI shell layer).
- Direct database, message broker, HTTP API, or Kubernetes API calls inside the TypeScript Language Pack (all cross-domain joins from Prisma/Drizzle/SQL, KafkaJS/BullMQ, OpenAPI/GraphQL/tRPC, or `process.env` execute inside the `Supervisor`).
- Autonomous AI execution of production `Runtime.evaluate`, Stop-The-World V8 heap dumps, live module hot-swaps, or unconfirmed disk commits (strictly gated behind human-confirmed `Mutator` environment policies).
- Mandatory LLM dependencies for static Stub Indexing, Project X-Ray, Zod/TypeBox/OpenAPI/Prisma boundary fixture generation, Vitest Typed-Hole scaffolding, or declarative pipeline-to-TypeScript compilation.

## Actors

- **Developer:** navigates 50,000-file TypeScript monorepos without `tsserver` OOM stalls, switches `tsconfig` project-ref/module targets, performs transactional multi-file TS/TSX/barrel refactors, inspects lazy JS generators/Proxies safely in V8 DAP, detects stale HMR/module-cache drift, runs zero-git-dirt RAM playgrounds, and compares speculative A/B Vitest/tinybench forks.
- **Data Analyst / Data Engineer:** profiles `100,000+`-item runtime arrays, async iterables, and API JSON payloads in `O(window)` memory via `table`/`analytics`/`pie` Lenses, synthesizes boundary fixtures from Zod/OpenAPI/Prisma schemas, and compiles sculpted Supervisor DataLake pipelines into strict typed TypeScript modules.
- **Architect / Tech Lead:** inspects deterministic zero-LLM Project X-Ray graphs (Express/Fastify/NestJS/Next.js/tRPC routes, Prisma/Drizzle/TypeORM schemas, KafkaJS/BullMQ consumers, barrel-file fan-out, circular imports, unused exports, `process.env` surfaces) and monitors continuous `Live Invariant Pins`.
- **SRE / DevOps:** attaches read-only to live production Node/Bun services over `ts-live-attach-tls` with verified build commit and `.js.map` SHA-256 identity, captures non-STW V8 CPU/sampling-heap flamegraphs, inspects event-loop lag and open handles, and installs bounded auto-TTL non-breaking tracepoints with 64-hex SHA-256 secret redaction.
- **AI-Agent Co-Author:** queries TypeScript DBMS tables (`ts.symbols`, `ts.refs`, `ts.routes`, `ts.io_ops`, `ts.unresolved`, `ts.module_drift`) joined with sibling Inspector tables via Supervisor QL with zero visual Lenses, and applies code changes strictly through typed `Mutator` procedures, `Generator` TDD scaffolds, and scoped `FIM` / module-in-fork handles.

---

## Contract Mapping

Every capability slot and invariant from `docs/design/vectors/language-pack/CONTRACT.md` is mapped explicitly below:

| Contract ID | Status | TypeScript / JavaScript Language Pack Mapping (YAML Specs) |
|---|---|---|
| `CAP-01` | Supported | Zero-config monorepo discovery (`package.json`, `pnpm-workspace.yaml`, `tsconfig.json` project references, `npm`/`pnpm`/`yarn`/`bun`/`deno`) under fail-closed Workspace Trust (`0` `postinstall`, `0` ESLint/Vite/TS-plugin execution) plus multi-target `ESM`/`CJS` and `node`/`browser`/`edge` switching (`base_language-pack.yaml#1.1`, `#1.2`). |
| `CAP-02` | Supported | Incremental cheap static Stub Index across disk and `ram://` forks (`<= 128 MiB` for 500k LOC), barrel-file and circular import graph, unused export detection, and deterministic Project X-Ray of Express/Fastify/NestJS/Next.js/tRPC routes, Prisma/Drizzle/TypeORM models, KafkaJS/BullMQ consumers, and `process.env` surfaces (`base_language-pack.yaml#2.1`, `#2.2`, `#2.3`, `qol_language-pack.yaml#Q1.1`). |
| `CAP-03` | Supported | Bounded lazy/background `tsserver`/`tsgo` semantic refinement with graceful `degraded: static_only` fallback on OOM/timeout, bidirectional `.js` <-> `.js.map` <-> `.d.ts` resolution, and explicit `confidence` + `unresolved_count` reporting for deep conditional/mapped types, `any`/`as unknown as` assertions, dynamic `import(expr)`, `eval`/`Proxy`, and missing `.d.ts` declarations (`base_language-pack.yaml#3.1`, `#3.2`, `#3.3`). |
| `CAP-04` | Supported | Typed cross-domain reference hints for Prisma/Drizzle/SQL (`pg://`), KafkaJS/BullMQ (`kafka://`), OpenAPI/GraphQL/tRPC (`openapi-rest`, `graphql`), and `process.env` (`k8s://`) with `raw_expr` and `resolution_status` for Supervisor-only joins (`base_language-pack.yaml#4.1`, `qol_language-pack.yaml#Q2.1`). |
| `CAP-05` | Supported | Transactional multi-file symbol/prop/file renames across `.ts`/`.tsx`, barrel `index.ts` exports, `tsconfig` path aliases, and Vitest specs, React component/hook extraction, CI-exact Biome/Prettier formatting, dirty `ram://` fork merging, optimistic SHA-256 hash verification, chained rollback, and scoped `FIM` / module-in-fork writes (`base_language-pack.yaml#5.1`, `#5.2`). |
| `CAP-06` | Supported | Policy-gated Vitest/Jest/Playwright targeted test execution, safe `O(window)` V8 Inspector DAP (`local/dev` fast step/eval vs `prod` hard block) guarding generators/Proxies/cycles, ordered execution journal, and Disk-vs-Live-HMR/Module-Cache drift detection (`base_language-pack.yaml#6.1`, `#6.2`, `#6.3`, `qol_language-pack.yaml#Q3.1`). |
| `CAP-07` | Supported | Ephemeral zero-git-dirt RAM Playground on warm Node/Bun TypeScript runner over RAM overlay bound to Supervisor `$var` samples (`pg://`, `openapi-rest`), plus parallel Speculative A/B Vitest/tinybench forks with single-unit latency comparison (`base_language-pack.yaml#7.1`, `qol_language-pack.yaml#Q4.1`). |
| `CAP-08` | Supported | Live Node/Bun process attach over `ts-live-attach-tls` with mandatory build commit + `.js.map` SHA-256 verification, non-STW V8 CPU/sampling-heap flamegraphs, event-loop lag and open-handles snapshots, bounded auto-TTL non-breaking tracepoints, 64-hex SHA-256 redaction of secrets, and hard `prod` block on STW V8 heap snapshots and `Runtime.evaluate` (`base_language-pack.yaml#8.1`, `#8.2`, `qol_language-pack.yaml#Q5.1`). |
| `CAP-09` | Supported | Deterministic `seed`-reproducible Zod/TypeBox/OpenAPI/Prisma boundary JSON/TS fixture synthesis (`NaN`, `Infinity`, `BigInt`, `undefined` vs `null`, `__proto__`), Vitest Typed-Hole TDD harnesses reusing project factories, and Declarative Supervisor Pipeline -> idiomatic typed TypeScript compilation with zero LLM dependency (`base_language-pack.yaml#9.1`, `#9.2`, `qol_language-pack.yaml#Q6.1`, `#Q7.1`). |
| `CAP-10` | Supported | Unified Supervisor DBMS catalog (`ts.symbols`, `ts.refs`, `ts.routes`, `ts.io_ops`, `ts.unresolved`, `ts.module_drift`) and typed Mutator procedures for AI QL RAG, mandatory `[json, yaml]` lenses with valid `meta.lens_bindings`, `O(window)` large-payload analytics, and debounced `Live Invariant Pins` (`base_language-pack.yaml#10.1`, `#10.2`, `qol_language-pack.yaml#Q8.1`). |

### Invariant & Resource Floor Alignment

- `INV-01` enforced via strict static-only monorepo discovery on untrusted repositories (`0` `postinstall` lifecycle scripts, `0` ESLint/Vite/Next/TS-plugin execution, `0` Node/Bun/Deno process spawns until explicit Workspace Trust elevation).
- `INV-02` enforced via explicit `confidence` fields (`exact | structural | runtime_observed | unresolved_dynamic`) and non-zero `unresolved_count` metadata whenever deep conditional/mapped types hit depth caps, `any`/`as unknown as` bypasses typing, dynamic `import(expr)` or `eval`/`Proxy` obscures targets, `.d.ts`/`.js.map` files are missing or corrupt, or `tsserver`/`tsgo` degrades to `static_only`.
- `INV-03` enforced via bounded `O(window)` realization of JavaScript generators, async iterables, massive arrays, and cyclic object graphs in V8 DAP (`sample_size = 50`, `max_depth = 4`, `unrealized_tail: true`, `cycle_ref`), preserving `BigInt`, `NaN`, `Infinity`, and `undefined` vs `null` while refusing side-effecting `Proxy` getter invocations in `RO` mode.
- `INV-04` enforced via `0`-byte disk writes on refactor `dry_run` and optimistic SHA-256 hash conflicts, mandatory merging of dirty `ram://` Lens forks prior to diff/commit, refusal of `safe_delete` when unresolved dynamic refs exist, and hard `prod` mutation blocking.
- `INV-05` enforced via mandatory build commit + `.js.map` SHA-256 identity verification on live Node/Bun attach (falling back to exact matching commit or compiled JS RO view on mismatch), hard refusal of V8 STW heap snapshots, thread pause, `Runtime.evaluate`, and module hot-swap in `prod`, and enforced `max_hits` + `max_bytes <= 64 KiB` + `ttl_sec <= 60` auto-cleanup tracepoints.
- `INV-06` enforced via typed `redacted_secret` sentinels carrying full 64-char hex SHA-256 fingerprints across `process.env`, `.env*` surfaces, `req.headers.authorization`, JWT cookies, and live tracepoint captures with `0` plaintext leakage.
- `INV-07` enforced via `0` untracked or modified repository files (`disk_bytes_written: 0`, `git_dirty: false`) during ephemeral playground runs and speculative A/B Vitest/tinybench variant comparisons until explicit `promote` or `commit`.
- `INV-08` enforced via mandatory `[json, yaml]` lenses, validated `meta.lens_bindings` maintaining single-unit purity (`pct_cpu`, `us`, `ms`) on every chart and flamegraph, and Supervisor-only cross-domain joins with `0` direct Inspector-to-Inspector coupling.
- **Resource Floor:** `<= 128 MiB` static Stub Index RAM ceiling over `500k`-LOC monorepos (`50,000+` files), bounded `tsserver`/`tsgo` worker memory/CPU caps with `degraded: static_only` fallback, `O(window)` live V8 inspection, `<= 64 KiB` per-line/per-hit caps, and decompression-bomb limits on `.js.map` / archive payloads.

---

## Use Cases

### UC-01: Untrusted Monorepo Discovery, Cheap Static Project X-Ray & Graceful `tsserver`/`tsgo` Fallback
- **Actor:** Developer / Architect / AI-Agent Co-Author
- **Trigger:** User or AI agent opens a multi-package TypeScript/JavaScript monorepo containing `package.json`, `pnpm-workspace.yaml`, and `tsconfig.json` project references (`base_language-pack.yaml#1.1..4.1`, `qol_language-pack.yaml#Q1.1`).
- **Preconditions:** Target monorepo path exists on disk; workspace may be untrusted, may contain deep conditional types, dynamic imports, or corrupted `.js.map` files, and may have unsaved edits in `ram://` Lens forks.
- **Observable Outcome:** Untrusted open executes `0` `postinstall` scripts, `0` ESLint/Vite/TS plugins, and `0` Node/Bun spawns; static Stub Indexing publishes `ts.symbols`, `ts.refs`, `ts.routes`, `ts.io_ops`, and `ts.unresolved` across disk and `ram://` forks within `<= 128 MiB` RAM, flags barrel fan-out and circular imports, emits cross-domain hints (`pg://`, `kafka://`, `openapi-rest`, `k8s://`), switches `ESM`/`CJS` and `node`/`browser`/`edge` contexts cleanly, resolves `.js` <-> `.js.map` <-> `.d.ts`, and surfaces every dynamic/unresolved construct explicitly with `unresolved_count > 0`.
- **Failure & Recovery:** If background `tsserver`/`tsgo` hits its configured RAM ceiling or timeout, the daemon terminates and degrades to `degraded: static_only` preserving all static facts; corrupt `.js.map` files or syntax errors emit per-file diagnostics without aborting readable packages.
- **Definition of Done:**
  - [ ] Opening an untrusted monorepo executes `0` `postinstall` scripts, `0` ESLint/Vite/TS plugins, and `0` Node/Bun/Deno child processes before explicit Workspace Trust elevation.
  - [ ] Static Stub Index over a `500,000`-LOC monorepo stays at or below `128 MiB` RAM and publishes `ts.symbols`, `ts.refs`, `ts.routes`, `ts.io_ops`, and `ts.unresolved` supporting `[json, yaml, graph, table]` with valid `meta.lens_bindings.graph`.
  - [ ] Deep conditional-type truncation, `as unknown as` assertions, dynamic `import(expr)`, `eval`/`Proxy`, missing `.d.ts`, and `tsserver`/`tsgo` OOM fallback each emit explicit `unresolved_dynamic` or `degraded: static_only` records with `unresolved_count >= 1`.

### UC-02: Safe `O(window)` V8 DAP Inspection & Disk-vs-Live-HMR/Module-Cache Drift Detection
- **Actor:** Developer / Data Analyst
- **Trigger:** User inspects an infinite generator, `100,000+`-element async iterable, or `Proxy`-wrapped object in V8 DAP, or audits a running Node/Bun/Vite dev server for stale cached modules (`base_language-pack.yaml#6.1..6.3`, `qol_language-pack.yaml#Q3.1`, `#Q8.1`).
- **Preconditions:** Trusted `local/dev` workspace connected to a local V8 Inspector DAP endpoint or running dev server.
- **Observable Outcome:** V8 inspection realizes at most `sample_size` (`50`) items in `O(window)` memory with `unrealized_tail: true`, detects cycles within `max_depth = 4`, preserves exact `BigInt`, `NaN`, `Infinity`, and `undefined` vs `null` values, and skips side-effecting `Proxy` traps in `RO` mode; Disk-vs-Live-HMR drift diff enumerates stale ESM/CJS modules diverging from disk or `ram://` forks with explicit `Mutator` reload handles.
- **Failure & Recovery:** Throwing `Proxy` getters, `10 MiB` single-line `console.log` bursts, decompression-bomb source-maps, or mid-eval V8 WebSocket EOF terminate with explicit status codes while preserving all previously cached RAM snapshots.
- **Definition of Done:**
  - [ ] Inspecting an infinite generator or `100,000`-item async iterable realizes at most `50` items, emits `unrealized_tail: true`, and keeps memory bounded to `O(window)`.
  - [ ] Live value serialization distinguishes `undefined` from `null`, preserves `BigInt`, `NaN`, and `Infinity`, marks cyclic references with `cycle_ref` within `max_depth = 4`, and invokes `0` mutating `Proxy` getters in `RO` mode.
  - [ ] Disk-vs-HMR drift inspection lists every stale ESM/CJS module hash diverging from disk or `ram://` forks and attaches an explicit `Mutator` reload handle with `0` unconfirmed runtime reloads.

### UC-03: Transactional Multi-File TS/TSX & Barrel Refactoring + Scoped FIM / Module-in-Fork
- **Actor:** Developer / AI-Agent Co-Author
- **Trigger:** User or AI renames an exported symbol, React prop, or module file across `.ts`/`.tsx`/barrel `index.ts`/`tsconfig` path aliases/Vitest specs, extracts a React component/hook, or writes a scoped `FIM` patch inside a RAM fork (`base_language-pack.yaml#5.1`, `#5.2`).
- **Preconditions:** Static Stub Index is populated; one or more affected `.ts`/`.tsx` files may contain unsaved edits in `ram://` Lens forks.
- **Observable Outcome:** `dry_run` merges dirty `ram://` forks, calculates exact multi-file hunks including barrel re-exports and `tsconfig` path aliases, formats with workspace Biome/Prettier configuration, and writes `0` bytes to disk; commit checks optimistic SHA-256 hashes, applies atomically, and records a `compensatable` chained rollback entry; scoped `FIM` validates TSX syntax, strict types, and acyclic barrel imports inside the RAM fork before commit.
- **Failure & Recovery:** Concurrent external disk edits halt commit with `optimistic_hash_conflict` naming the exact file while preserving the RAM fork; `safe_delete` refuses deletion when dynamic `import(expr)` or unresolved `any` references exist; invalid TSX/type FIM patches reject inside the RAM fork with `0` bytes written to disk.
- **Definition of Done:**
  - [ ] Renaming a symbol, React prop, or file updates `.ts`, `.tsx`, barrel `index.ts` re-exports, `tsconfig` path aliases, and Vitest specs in one atomic plan while merging unsaved `ram://` forks.
  - [ ] Refactor `dry_run`, optimistic SHA-256 conflicts, unresolved `safe_delete` blocks, and rejected `FIM` patches write `0` bytes to disk and keep the staged RAM fork recoverable.
  - [ ] Every committed refactor formats according to repository Biome/Prettier rules and writes a `compensatable` rollback record restoring pre-commit SHA-256 hashes.

### UC-04: Ephemeral RAM Playground & Speculative Multi-Variant Vitest/Tinybench A/B Forks
- **Actor:** Developer / Data Analyst / AI-Agent Co-Author
- **Trigger:** User or AI prototypes TypeScript transforms in RAM bound to a Supervisor `$var` sample from PostgreSQL/OpenAPI, or evaluates competing `Variant A` vs `Variant B` refactors across isolated RAM forks (`base_language-pack.yaml#7.1`, `qol_language-pack.yaml#Q4.1`).
- **Preconditions:** Trusted `local/dev` workspace with warm Node/Bun TypeScript runner; optional `$var` dataset cached in Supervisor RAM.
- **Observable Outcome:** Ephemeral playground executes TypeScript with full project types and `$var` bindings over a RAM overlay leaving `disk_bytes_written: 0` and `git_dirty: false`, with one-step `discard` or `promote` to Vitest/module code; speculative A/B comparison runs isolated Vitest suites, single-unit tinybench latency (`unit: us`), and circular-import checks across parallel forks, committing only the explicitly selected winner.
- **Failure & Recovery:** Synchronous infinite loops (`while (true) {}`), unhandled Promise rejections, or failing variant assertions terminate cleanly on timeout/cancel with `0` bytes written to the working tree and `0` cross-variant contamination.
- **Definition of Done:**
  - [ ] Ephemeral playground execution runs against project TypeScript types and Supervisor `$var` bindings with `disk_bytes_written: 0` and `git_dirty: false`.
  - [ ] Speculative A/B comparison isolates Vitest results and single-unit latency charts (`unit: us`, never mixing incommensurable units) across `2+` RAM forks with `0` disk writes until explicit commit.
  - [ ] Aborting a runaway synchronous loop or unhandled rejection in the playground terminates within `1` second and leaves repository files and sibling forks untouched.

### UC-05: Non-Breaking Production Node/Bun Process X-Ray, V8 Flamegraph & Secret-Redacted Tracepoints
- **Actor:** SRE / DevOps / Developer
- **Trigger:** Operator attaches over `ts-live-attach-tls` to a live production Node or Bun container to investigate event-loop stalls, open handle leaks, or CPU spikes (`base_language-pack.yaml#8.1`, `#8.2`, `qol_language-pack.yaml#Q5.1`).
- **Preconditions:** Isolated TLS tunnel and vault credentials exist; target Node/Bun process exposes attach endpoint; environment profile is tagged (`prod`, `staging`, or `local/dev`).
- **Observable Outcome:** Attach verifies running build commit SHA and `.js.map` SHA-256 against the workspace before mapping `.ts` source lines (opening exact matching commit or compiled JS RO view on mismatch); captures non-STW V8 CPU or sampling-heap flamegraphs (single-unit purity), event-loop lag + open handles snapshots, and rate-limited auto-TTL non-breaking tracepoints (`max_hits`, `<= 64 KiB`, `ttl_sec <= 60`) with full 64-hex SHA-256 redaction of `process.env`, `req.headers.authorization`, JWTs, and cookies; blocks V8 STW heap snapshots, debugger pause, `Runtime.evaluate`, and module hot-swap on `prod`.
- **Failure & Recovery:** Tunnel drop or TTL expiry automatically detaches all tracepoints leaving `0` residual hooks; commit or `.js.map` mismatch refuses misaligned workspace line mapping and reports both expected and runtime hashes.
- **Definition of Done:**
  - [ ] Live attach verifies both build commit SHA and `.js.map` SHA-256 before mapping `.ts` lines and refuses local workspace line mapping on mismatch.
  - [ ] Under `prod_strict_ro` policy, V8 STW heap snapshots, debugger pause, `Runtime.evaluate`, and module hot-swap are blocked with `prod_policy_blocked` and `0` runtime mutations.
  - [ ] Non-breaking tracepoints enforce `max_hits`, `<= 64 KiB` payload truncation, `auto_ttl` detachment on expiry or disconnect, and full 64-char hex SHA-256 redaction across `process.env`, `req.headers.authorization`, JWTs, and cookies.

### UC-06: Deterministic Zod/OpenAPI/Prisma Synthesis, Typed-Hole TDD, Pipeline-to-TS & AI DBMS QL RAG
- **Actor:** Developer / Data Analyst / AI-Agent Co-Author
- **Trigger:** User or AI generates adversarial boundary fixtures from Zod/TypeBox/OpenAPI/Prisma schemas, scaffolds a Vitest Typed-Hole TDD suite, compiles a declarative Supervisor pipeline to TypeScript, runs cross-domain QL joins, or pins continuous `Live Invariant Pins` (`base_language-pack.yaml#9.1..10.2`, `qol_language-pack.yaml#Q2.1`, `#Q6.1`, `#Q7.1`, `#Q8.1`).
- **Preconditions:** TypeScript DBMS tables (`ts.*`) are published in Supervisor RAM; optional sibling Inspector schemas (`pg://`, `openapi-rest`, `k8s://`) are cached in Supervisor RAM.
- **Observable Outcome:** Deterministic `Generator` produces bit-for-bit `seed`-reproducible boundary fixtures (`NaN`, `Infinity`, `BigInt`, `undefined` vs `null`, `__proto__`), runnable Vitest Typed-Hole suites reusing project factories, and strict typed TypeScript modules from declarative Supervisor pipelines with `0` LLM calls and `0` disk writes until commit; AI agents execute Supervisor QL joins over `ts.*` and sibling tables without loading visual Lenses while receiving `unresolved_count` in response `meta`; debounced `Live Invariant Pins` cancel stale runs automatically on rapid edits.
- **Failure & Recovery:** Contradictory Zod/TypeBox constraints or cyclic/unsupported pipeline nodes fail fast before generating fixture `1` or writing partial files; unresolved dynamic SQL/Prisma queries remain surfaced via `unresolved_count >= 1` in QL response metadata.
- **Definition of Done:**
  - [ ] Running Zod/TypeBox/OpenAPI/Prisma boundary synthesis, Vitest Typed-Hole scaffolding, or pipeline-to-TypeScript compilation twice with the same `seed` produces bit-for-bit identical RAM-fork output with `0` LLM calls and `0` disk writes.
  - [ ] Contradictory schema bounds (`min > max`) and cyclic or unsupported pipeline nodes fail before emitting record `1` with exact conflicting constraint or node IDs.
  - [ ] AI DBMS QL cross-domain joins execute inside the Supervisor with `0` direct sibling Inspector calls, `0` visual Lens dependencies, and explicit `unresolved_count` in response `meta`.

---

## Assumptions

- Monorepo discovery supports standard `package.json` workspaces, `pnpm-workspace.yaml`, `tsconfig.json` (`references`, `extends`, `paths`), `bunfig.toml`, and `deno.json`/`deno.jsonc`; when `tsserver`/`tsgo` is absent or exceeds configured RAM limits, the pack operates in `degraded: static_only` mode using its native Stub Index.
- Live Node/Bun production attachment operates over an authenticated isolated tunnel (`ts-live-attach-tls`) using non-STW V8 CPU/sampling-heap profiling and bounded tracepoint hooks; when container security policies block attach privileges, the pack emits `attach_permission_denied` explicitly.
- All cross-domain joins (`ts.io_ops` joined with `pg://`, `kafka://`, `openapi-rest`, `graphql`, or `k8s://`) execute inside the `Supervisor` in-memory DBMS; the TypeScript Language Pack only emits typed external reference hints.

---

## Contract Gaps

None — all ten `language-pack` capability slots (`CAP-01`..`CAP-10`) and all eight invariants (`INV-01`..`INV-08`) map completely onto TypeScript and JavaScript monorepo workflows without platform-level conflicts.

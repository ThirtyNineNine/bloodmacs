# Domain Design Specification: Go Language Pack

- **Vector:** `language-pack`
- **Technology:** `go`
- **Capability Specs:** [`base_language-pack.yaml`](base_language-pack.yaml) (`1.1`..`10.2`, extends `common/general_language-pack_base.yaml`) and [`qol_language-pack.yaml`](qol_language-pack.yaml) (`Q1.1`..`Q9.1`, extends `common/general_language-pack_qol.yaml`)
- **Reference Contract:** [`docs/design/vectors/language-pack/CONTRACT.md`](../../vectors/language-pack/CONTRACT.md)

---

## Scope

First-class Language Pack for **Go** across single-module `go.mod` repositories, multi-module `go.work` workspaces, `vendor/` trees, and multi-target `//go:build` / `GOOS` / `GOARCH` matrices. Unifies **(1) cheap static AST/stub indexing and Project X-Ray** (including Go's implicit `Interface <-> Concrete Structs` satisfaction graph and illegal import-cycle audit), **(2) unsaved `ram://` Lens forks and zero-git-dirt `go -overlay` playgrounds**, and **(3) live Go runtimes** (3-gear Hybrid Go REPL via `yaegi` + warm `go test -overlay` + `local/dev` Delve, plus non-breaking `pprof`/eBPF live production X-Ray verified via `runtime/debug.ReadBuildInfo()`) inside Bloodmacs's Editor-DBMS architecture. Every structured capability emits typed records into the Supervisor in-memory DBMS supporting at least `[json, yaml]` lenses and schema-valid `meta.lens_bindings` from [`docs/design/lenses.yaml`](../../lenses.yaml).

## Non-Goals

- Editor UI themes, window chrome, status-line styling, or user keymap configuration (owned by the UI shell layer).
- Direct PostgreSQL, Kafka, OpenAPI, gRPC, or Kubernetes network connections inside the Go Language Pack (all cross-domain joins run inside the `Supervisor`).
- Autonomous AI execution of production Delve `ptrace` halts, live variable mutation, or production deployments (strictly gated by `Mutator` environment policies).
- Mandatory LLM runtime dependencies for static indexing, Project X-Ray, struct/fixture synthesis, table-driven TDD generation, or declarative pipeline-to-Go compilation.

## Actors

- **Developer:** navigates `go.work` monorepos and implicit interface graphs, switches `GOOS`/`GOARCH`/`//go:build` targets, prototypes in the 3-gear Hybrid Go REPL over `$var` samples with zero git dirt, runs transactional multi-file refactors across struct tags, executes `go test -race`/`-bench` Live Invariant Pins, and compares speculative A/B `ns/op` benchmark forks.
- **Data Analyst / Data Engineer:** profiles `100,000+`-element live Go slices, maps, and `go.goroutines` wait distributions in `O(window)` via `table`/`analytics`/`pie` Lenses, synthesizes seed-deterministic boundary structs and fixtures from Supervisor database/broker schemas, and compiles sculpted Supervisor DataLake pipelines into idiomatic Go code.
- **Architect / Tech Lead:** audits deterministic Project X-Ray graphs (`net/http`/Chi/Gin/Echo/gRPC handlers, `sqlc`/`GORM`/`pgx` SQL writes, Sarama/Franz-go Kafka consumers, `os.Getenv`/Viper config surface, package import cycles, and implicit interface satisfaction impact across `go.work` modules).
- **SRE / DevOps:** attaches read-only over `go-live-attach-tls` to running Go binaries and Kubernetes pods (including `-ldflags="-s -w"` stripped binaries), verifies `runtime/debug.ReadBuildInfo()` VCS commits, inspects non-STW `pprof` CPU/heap/goroutine/mutex flamegraphs and goroutine leak graphs, and captures bounded auto-TTL eBPF/uprobe tracepoints with full 64-hex SHA-256 secret redaction.
- **AI-Agent Co-Author:** queries Go DBMS tables (`go.symbols`, `go.refs`, `go.interfaces`, `go.handlers`, `go.io_ops`, `go.unresolved`, `go.goroutines`) joined with sibling Inspector tables via structured QL with zero visual Lenses, then mutates strictly via typed `Mutator` procedures, `Generator` table-driven TDD scaffolds, and verified `FIM` / new package-in-fork handles.

---

## Contract Mapping

Every capability slot and invariant from `docs/design/vectors/language-pack/CONTRACT.md` is mapped explicitly below:

| Contract ID | Status | Go Language Pack Mapping (YAML Specs) |
|---|---|---|
| `CAP-01` | Supported | Zero-config discovery of `go.mod`, `go.work`, `vendor/`, Go toolchain, and `//go:build` / `GOOS` / `GOARCH` matrices under fail-closed Workspace Trust (`0` `go generate`, `0` `cgo`/tool execution on untrusted open), plus cached multi-target context switching (`base_language-pack.yaml#1.1`, `#1.2`). |
| `CAP-02` | Supported | Cheap static AST stub indexing across disk and `ram://` forks, deterministic Project X-Ray (`net/http`/Chi/Gin/Echo/gRPC handlers, `os.Getenv`/Viper config surface), package import graph with illegal import-cycle detection, and implicit `Interface <-> Concrete Structs` satisfaction graph (`base_language-pack.yaml#2.1`, `#2.2`, `#2.3`, `qol_language-pack.yaml#Q1.1`). |
| `CAP-03` | Supported | Bounded lazy `go/types` refinement with `degraded: static_only` OOM fallback and explicit `confidence` + `unresolved_count` transparency for `cgo`, `reflect.Value`/Fx/Dig runtime DI, ungenerated `//go:generate` files, `any` dynamic type assertions, and dynamic SQL strings (`base_language-pack.yaml#3.1`, `#3.2`). |
| `CAP-04` | Supported | Typed cross-domain hints for `pgx`/`sqlc`/GORM SQL (`pg://`), Sarama/Franz-go Kafka (`kafka://`), HTTP/gRPC endpoints (`openapi-rest`/`grpc-protobuf`), and `os.Getenv`/Viper keys (`k8s://`) joined solely in Supervisor (`base_language-pack.yaml#4.1`, `qol_language-pack.yaml#Q2.1`). |
| `CAP-05` | Supported | Atomic multi-file symbol/method rename across implicit interface implementations and `json:"..."`/`db:"..."` struct tags, deterministic interface stubbing (`impl`), package move, `gofmt`/`goimports` CI-exact formatting, dirty `ram://` fork merging, scoped `FIM`, and new package-in-fork creation (`base_language-pack.yaml#5.1`, `#5.2`, `#5.3`, `qol_language-pack.yaml#Q9.1`). |
| `CAP-06` | Supported | 3-gear Hybrid Go REPL (Gear 1 `yaegi`, Gear 2 `go test -overlay` warm harness, Gear 3 `local/dev` Delve REPL), `O(window)` lazy slice/map/channel/pointer-cycle inspection, targeted `go test -run`/`-race`/`-bench`, ordered session journal, and Disk-vs-Live-Process `ReadBuildInfo()` VCS drift audit (`base_language-pack.yaml#6.1`, `#6.2`, `#6.3`, `#6.4`, `qol_language-pack.yaml#Q3.1`). |
| `CAP-07` | Supported | Zero-git-dirt ephemeral `-overlay` playground bound to project `internal/` packages and Supervisor `$var` samples (`discard` or `promote` to table-driven test/func) plus parallel Speculative A/B `go test -bench -benchmem` forks with single-unit `ns/op` chart (`base_language-pack.yaml#7.1`, `qol_language-pack.yaml#Q4.1`). |
| `CAP-08` | Supported | Live Go process attach over `go-live-attach-tls` with mandatory `runtime/debug.ReadBuildInfo()` VCS commit verification, DWARF vs stripped (`-ldflags="-s -w"`) detection, non-STW `pprof` CPU/heap/goroutine/mutex flamegraphs, goroutine leak/deadlock detector, rate-limited auto-TTL eBPF/uprobe tracepoints, strict `prod` Delve `ptrace` block, and 64-hex SHA-256 secret redaction (`base_language-pack.yaml#8.1`, `#8.2`, `qol_language-pack.yaml#Q5.1`). |
| `CAP-09` | Supported | Seed-deterministic Go struct (`json`/`db` tags) and boundary fixture synthesis from Supervisor schemas, table-driven `testing.T` Typed-Hole TDD (`[]struct{ name, in, want, wantErr }`), and Declarative Supervisor Pipeline -> idiomatic Go code compilation with `0` LLM calls (`base_language-pack.yaml#9.1`, `#9.2`, `qol_language-pack.yaml#Q6.1`, `#Q7.1`). |
| `CAP-10` | Supported | Unified Supervisor DBMS catalog (`go.symbols`, `go.refs`, `go.interfaces`, `go.handlers`, `go.io_ops`, `go.unresolved`, `go.goroutines`), mandatory `[json, yaml]` + valid `meta.lens_bindings`, `O(window)` slice/goroutine analytics, and debounced continuous `Live Invariant Pins` (`base_language-pack.yaml#10.1`, `#10.2`, `qol_language-pack.yaml#Q8.1`). |

### Invariant & Resource Floor Alignment

- `INV-01` enforced via strict static-only discovery on untrusted repositories (`0` `go generate` invocations, `0` `cgo`/C compiler spawns, `0` external tool downloads or build-script hooks before Workspace Trust elevation).
- `INV-02` enforced via explicit `confidence` tags (`exact | structural | runtime_observed | unresolved_dynamic`) and non-zero `unresolved_count` metadata for `cgo`, `reflect.Value`/Fx/Dig runtime DI, ungenerated `//go:generate` files, `any` dynamic assertions, and dynamic SQL strings.
- `INV-03` enforced via bounded `O(window)` inspection of Go slices, maps, channels (strict non-destructive peek leaving `len(ch)` untouched), and cyclic pointer graphs (`cycle_ref` + `cycle_detected: true` within `max_depth`), preserving exact `int64`/`uint64` and `float64` `NaN`/`+Inf` markers.
- `INV-04` enforced via `0`-byte disk writes on refactor `dry_run` and optimistic SHA-256 hash conflicts, mandatory merging of unsaved `ram://` Lens forks, `compensatable` rollback chaining, and `prod` write policy blocking.
- `INV-05` enforced via mandatory `runtime/debug.ReadBuildInfo()` VCS commit and dirty-tree verification on live attach (refusing misaligned local line mapping on mismatch), graceful DWARF vs stripped `-s -w` degradation, hard `prod` refusal of Delve `ptrace` halt/step/eval/set-var, and enforced `max_hits` + `<= 64 KiB` + `ttl_sec <= 60` eBPF/uprobe auto-detachment.
- `INV-06` enforced via typed `redacted_secret` sentinels carrying full 64-char hex SHA-256 fingerprints across `os.Environ()`, Viper configs, HTTP `Authorization` headers, `pgx` DSNs, Delve frames, and eBPF tracepoints.
- `INV-07` enforced via `go -overlay` RAM-only execution ensuring `disk_bytes_written: 0`, `0` untracked files, and `git_dirty: false` during ephemeral playground runs and speculative A/B benchmark comparisons until explicit `promote` or `commit`.
- `INV-08` enforced via mandatory `[json, yaml]` lenses, schema-valid `meta.lens_bindings` (single-unit purity: never mixing `ns/op` and `B/op` on one chart or CPU and heap on one flamegraph), and zero direct Inspector-to-Inspector coupling.
- **Resource Floor:** `<= 128 MiB` static stub index budget over `500k` LOC `go.work` monorepos, bounded `go/types` background worker ceiling with `degraded: static_only` fallback, `O(window)` live slice/channel inspection, `64 KiB` single-line stream cap, `10 MiB` pprof decompression cap, and `<= 64 KiB` / `<= 60 s` TTL tracepoint ceilings.

---

## Use Cases

### UC-01: Untrusted Go Workspace Discovery, Multi-Target Context & Static Project X-Ray
- **Actor:** Developer / Architect / AI-Agent Co-Author
- **Trigger:** User or AI agent opens a Go repository containing `go.mod`, `go.work`, `vendor/`, and `//go:build` files (`base_language-pack.yaml#1.1..4.1`, `qol_language-pack.yaml#Q1.1`).
- **Preconditions:** Target repository path exists on disk; workspace may be untrusted and may contain `//go:generate`, `cgo`, `reflect` DI, or unsaved `ram://` edits.
- **Observable Outcome:** Untrusted open executes `0` `go generate` commands, `0` `cgo` compiler processes, and `0` module downloads; static indexing publishes `go.symbols`, `go.refs`, `go.interfaces` (`Interface <-> Concrete Structs`), `go.handlers` (`net/http`/Chi/Gin/Echo/gRPC), `go.io_ops` (`pgx`/`sqlc`/GORM/Sarama/Franz-go), and `go.unresolved` to the Supervisor DBMS; switching `GOOS`/`GOARCH`/`//go:build` preserves prior target caches; illegal package import cycles and unresolved dynamic sites surface explicitly.
- **Failure & Recovery:** Syntax errors in a `.go` fork, illegal import cycles, or `go/types` OOM degrade cleanly to `degraded: static_only` without discarding valid sibling package facts.
- **Definition of Done:**
  - [ ] Opening an untrusted Go repository executes `0` `go generate` commands, `0` `cgo`/C compiler spawns, and `0` module network fetches while publishing static `go.*` tables in `mode: static_ro_only`.
  - [ ] Project X-Ray publishes `go.handlers`, `go.interfaces`, `go.io_ops`, `import_cycles`, and `config_surface` supporting `[json, yaml, graph, table, analytics]` with valid `meta.lens_bindings.graph` and `0` direct sibling Inspector calls.
  - [ ] Every `cgo` boundary, `reflect.Value`/Fx/Dig runtime DI site, ungenerated `//go:generate` target, `any` assertion, and dynamic SQL expression appears in `go.unresolved` with `unresolved_count >= 1`.

### UC-02: First-Class Hybrid Go REPL, Ephemeral `-overlay` Playground & Speculative A/B Benchmark Forks
- **Actor:** Developer / Data Analyst / AI-Agent Co-Author
- **Trigger:** User or AI evaluates Go code interactively over project packages and Supervisor `$var` samples, audits live binary VCS drift, or compares competing implementations across isolated RAM forks (`base_language-pack.yaml#6.1`, `#6.2`, `#6.4`, `#7.1`, `qol_language-pack.yaml#Q3.1`, `#Q4.1`).
- **Preconditions:** Trusted `local/dev` workspace with Go toolchain available; optional `$var` sample cached in Supervisor RAM or running dev process.
- **Observable Outcome:** Gear 1 (`yaegi`) evaluates pure-Go expressions in `< 10 ms`; expressions requiring Go generics, `cgo`, `unsafe`, or `internal/` packages escalate automatically to Gear 2 (`go test -overlay` warm harness) with `disk_bytes_written: 0` and `git_dirty: false`; Gear 3 evaluates against paused `local/dev` Delve goroutine frames; live slices/maps/channels/pointer cycles inspect in `O(window)` without draining channels; speculative A/B runs `go test -race` and `go test -bench -benchmem` across isolated forks with a single-unit `ns/op` chart (`unit_purity: ns_per_op`).
- **Failure & Recovery:** Infinite loops, panics, or racy Variant A code abort cleanly on timeout/cancel without modifying git working tree files or contaminating Variant B; VCS `ReadBuildInfo()` drift flags stale binaries with an explicit rebuild handle rather than silently restarting them.
- **Definition of Done:**
  - [ ] Gear 1 `yaegi` pure-Go evaluation and Gear 2 `go test -overlay` generics/`cgo` escalation execute with `disk_bytes_written: 0` and `git_dirty: false`, exposing `promote_to_table_test`, `promote_to_func`, and `discard`.
  - [ ] Live inspection of a `1,000,000`-element slice, buffered channel, or cyclic `*Node` pointer graph caps realization at `sample_size` (`50`), leaves buffered channel `len(ch)` unchanged, and flags `cycle_detected: true` within `max_depth = 4`.
  - [ ] Speculative A/B comparison runs isolated `go test -race` and `go test -bench -benchmem` checks across `2+` RAM forks, emitting strictly single-unit `ns/op` series on `chart` with `0` bytes written to disk.

### UC-03: Transactional Multi-File Go Refactoring, Implicit Interface Propagation & Scoped FIM
- **Actor:** Developer / Architect / AI-Agent Co-Author
- **Trigger:** User or AI renames a Go interface method or struct field across `go.work` modules, generates interface stubs (`impl`), moves a package, formats with `gofmt`/`goimports`, or applies a scoped `FIM` / new package-in-fork (`base_language-pack.yaml#5.1..5.3`, `qol_language-pack.yaml#Q9.1`).
- **Preconditions:** Static index and implicit interface satisfaction graph are loaded; one or more `.go` files may hold unsaved edits in `ram://` Lens forks.
- **Observable Outcome:** `dry_run` merges dirty RAM forks, updates all implicit concrete struct implementations and matching `json:"..."`/`db:"..."` struct tags in one atomic plan with `0` bytes written to disk, formats hunks with `gofmt`/`goimports`, verifies optimistic SHA-256 file hashes on commit, and records a `compensatable` chained rollback step; scoped `FIM` verifies syntax, unused imports, and import cycles in RAM before allowing commit.
- **Failure & Recovery:** External concurrent disk modifications halt commit with `optimistic_hash_conflict` and `0` bytes written while preserving the staged RAM fork; unresolved `reflect.Value.MethodByName` or ungenerated `//go:generate` references block auto `safe_delete`.
- **Definition of Done:**
  - [ ] Renaming an interface method or struct field propagates across all implicit concrete implementations and `json:"..."`/`db:"..."` tags across `go.work` modules while merging unsaved `ram://` forks.
  - [ ] `dry_run`, optimistic SHA-256 conflicts, and invalid `FIM` patches (syntax error, unused import, import cycle) write `0` bytes to disk and keep the prior RAM fork state intact.
  - [ ] Every committed refactor formats output identically to `gofmt`/`goimports` and records a `compensatable` rollback step restoring pre-commit SHA-256 hashes.

### UC-04: Targeted `go test -run`/`-race`/`-bench` Execution & Continuous Live Invariant Pins
- **Actor:** Developer / SRE / AI-Agent Co-Author
- **Trigger:** User or AI runs targeted Go tests/benchmarks or activates continuous background Live Invariant Pins over unsaved `ram://` overlays (`base_language-pack.yaml#6.3`, `#10.2`).
- **Preconditions:** Trusted `local/dev` workspace with Go toolchain and test targets.
- **Observable Outcome:** Targeted `go test -run`, `go test -race`, and `go test -bench -benchmem` execute against RAM `-overlay` forks with streaming output and ordered session journal entries; Live Invariant Pins (`tests == green`, `0 data races`, `allocs/op <= N`, `import_cycles == 0`) debounce edits, automatically cancel superseded runs, and chart single-unit execution trends.
- **Failure & Recovery:** Detected `DATA RACE` failures, Delve/test socket EOF, `10 MiB` single-line stdout floods, or gzip decompression bombs emit explicit fault statuses within bounded RAM (`64 KiB` line cap, `10 MiB` decompression cap) while preserving previous cached snapshots.
- **Definition of Done:**
  - [ ] Targeted `go test -run`, `go test -race`, and `go test -bench -benchmem` execute over `-overlay` forks with `disk_bytes_written: 0` and stream structured pass/fail, race-detector, and `allocs/op` metrics.
  - [ ] Continuous Live Invariant Pins debounce rapid edits, cancel superseded background runs (`stale_runs_canceled >= 1`), and flag any `DATA RACE` with exact file/line stacks.
  - [ ] Single-line `10 MiB` test stdout, mid-run socket EOF, and oversized compressed profile payloads halt within bounded RAM emitting explicit fault statuses while preserving prior cached RAM snapshots.

### UC-05: Live Go Process X-Ray (`ReadBuildInfo`, `pprof`, Goroutine Leaks & Non-Breaking Tracepoints)
- **Actor:** SRE / DevOps / Developer
- **Trigger:** Operator attaches over `go-live-attach-tls` to a running staging or production Go binary/pod (full DWARF or stripped `-ldflags="-s -w"`) to diagnose CPU spikes, heap growth, goroutine leaks, or live request errors (`base_language-pack.yaml#8.1`, `#8.2`, `qol_language-pack.yaml#Q5.1`).
- **Preconditions:** Isolated tunnel and vault credentials exist; target Go process exposes `pprof` or authorized eBPF/uprobe endpoint under an explicit environment policy (`prod_strict_ro`, `staging`, or `local/dev`).
- **Observable Outcome:** Attach verifies `runtime/debug.ReadBuildInfo()` `vcs.revision` and `vcs.modified` against the workspace before mapping source lines (opening exact matching commit RO source on mismatch); detects stripped `-s -w` binaries and degrades cleanly to `pprof` symbol/pclntab flamegraphs + goroutine channel-wait leak graphs (`go.goroutines`); captures bounded non-breaking eBPF/uprobe tracepoints (`max_hits`, `<= 64 KiB`, `ttl_sec <= 60`) with full 64-hex SHA-256 redaction across `os.Environ()`, HTTP `Authorization`, and `pgx` DSNs; blocks Delve `ptrace` stop/step/eval/set-variable on `prod`.
- **Failure & Recovery:** Tunnel disconnect or TTL expiry detaches all kernel/uprobe hooks leaving `0` residual probes; commit mismatch prevents misaligned source line mapping and surfaces both commit SHAs.
- **Definition of Done:**
  - [ ] Live attach verifies `runtime/debug.ReadBuildInfo()` commit identity before line mapping and opens read-only exact-commit source on mismatch; stripped `-s -w` binaries set `dwarf_available: false` and continue serving `pprof` flamegraphs and goroutine dumps.
  - [ ] Under `prod_strict_ro`, Delve `ptrace` halt, goroutine step, live eval, and variable mutation are rejected with `prod_policy_blocked` and `0` process stops.
  - [ ] Non-breaking eBPF/uprobe tracepoints enforce `max_hits`, `<= 64 KiB` payload cap, automatic probe removal on TTL expiry or tunnel drop, and full 64-char hex SHA-256 `redacted_secret` digests on `os.Environ()`, HTTP `Authorization`, and `pgx` DSN passwords.

### UC-06: Deterministic Struct/Table-Driven TDD Synthesis, Pipeline-to-Code & AI DBMS QL RAG
- **Actor:** Developer / Data Analyst / AI-Agent Co-Author
- **Trigger:** User or AI generates Go structs with `json`/`db` tags and boundary fixtures from Supervisor schemas, synthesizes a table-driven `testing.T` Typed-Hole TDD suite, compiles a declarative Supervisor pipeline to idiomatic Go, or executes cross-domain AI QL queries (`base_language-pack.yaml#9.1..10.1`, `qol_language-pack.yaml#Q2.1`, `#Q6.1`, `#Q7.1`, `#Q8.1`).
- **Preconditions:** Go DBMS tables (`go.symbols`, `go.refs`, `go.interfaces`, `go.handlers`, `go.io_ops`, `go.unresolved`, `go.goroutines`) are published in the Supervisor in-memory DBMS; optional sibling Inspector schemas (`pg://`, `kafka://`, `k8s://`, `grpc-protobuf`) are loaded in Supervisor RAM.
- **Observable Outcome:** Deterministic `Generator` emits bit-for-bit `seed`-reproducible Go structs (`json`/`db` tags), adversarial boundary inputs (`nil`, zero struct, `math.MaxInt64`, invalid UTF-8 bytes), runnable `[]struct{ name, in, want, wantErr }` `testing.T` Typed-Hole suites reusing project test helpers, and idiomatic Go pipeline code in a `ram://` fork with `0` LLM calls; AI agents execute QL `SELECT`/`JOIN` queries across `go.*` and sibling tables without visual Lenses, receiving `unresolved_count` metadata; analysts profile `100,000+`-item slices or `go.goroutines` states in `O(window)` via `analytics`/`pie` Lenses.
- **Failure & Recovery:** Unsatisfiable schema bounds or cyclic declarative pipelines fail fast before generating record `1` with exact conflicting field or node IDs and `0` partial `.go` files staged.
- **Definition of Done:**
  - [ ] Running struct/fixture synthesis, table-driven Typed-Hole TDD generation, or pipeline-to-Go compilation twice with the same `seed` yields bit-for-bit identical Go source in a `ram://` fork with `0` LLM calls and `0` bytes written to disk.
  - [ ] Contradictory schema constraints or cyclic declarative pipeline graphs abort before record `1` reporting `unsatisfiable_schema_constraints` or exact unsupported node IDs with `0` partial files staged.
  - [ ] AI DBMS QL joins across `go.handlers`/`go.io_ops` and sibling Inspector tables execute inside the Supervisor with `0` direct Inspector-to-Inspector network calls, `0` visual Lenses required, and explicit `unresolved_count` in response `meta`.

---

## Assumptions

- Target Go projects follow standard Go module (`go.mod`, Go 1.21+), workspace (`go.work`), or `vendor/` layouts; when `go` toolchain binaries or `cgo` C compilers are absent or blocked by untrusted mode, the Go Language Pack operates in full `static_ro_only` mode via its built-in Go AST parser.
- Gear 2 `-overlay` playground and speculative A/B forks leverage Go's standard `-overlay` JSON mapping flag (`go test -overlay=<ram_manifest>`), redirecting modified or virtual files to Supervisor-managed ephemeral storage without touching the repository working tree.
- Non-breaking production eBPF/uprobe tracepoints require authorized host/kernel probe permissions over `go-live-attach-tls`; when kernel probe privileges are unavailable, the Language Pack surfaces `probe_permission_denied` explicitly while keeping HTTP `net/http/pprof` flamegraph and goroutine inspection available.
- All cross-domain joins (`go.io_ops` joined with `pg://`, `kafka://`, `k8s://`, `openapi-rest`, or `grpc-protobuf`) execute exclusively inside the `Supervisor` in-memory DBMS.

---

## Contract Gaps

None — all ten `language-pack` capability slots (`CAP-01`..`CAP-10`) and all eight invariants (`INV-01`..`INV-08`) map cleanly onto Go's static, hybrid-REPL, testing, and live-process workflows without platform-level contract conflicts.

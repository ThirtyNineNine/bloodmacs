# Competitor Failure Audit: TypeScript / JavaScript Language Pack

## Overview

This audit evaluates four dominant TypeScript and JavaScript development tools against Bloodmacs's `language-pack` contract: fail-closed monorepo discovery (`pnpm`/`npm`/`yarn`/`bun`/`deno` and `tsconfig.json` project references), low-memory static Stub Indexing and Project X-Ray, honest handling of Turing-complete conditional types and dynamic imports, transactional multi-file refactoring across `.ts`/`.tsx`/barrels, Disk-vs-Live-HMR/Module-Cache drift detection, non-breaking production V8 profiling/tracepoints with verified `.js.map` source-map identity, deterministic Zod/OpenAPI/Prisma synthesis, and unified DBMS QL access for both human engineers and AI agents.

---

### Competitor 1: VS Code (`tsserver` + ESLint + Prettier + Vitest Extensions)
- **Category:** Electron-based multi-extension editor stack running multiple independent Node/V8 language and tool processes
- **Evidence:** `[OBSERVED]` `[DOCS]` `[COMMUNITY]`
- **Strengths:**
  - Broadest ecosystem coverage for TypeScript, JSX/TSX, ESLint, Prettier, Vitest, and Playwright with low initial setup cost on small single-package repositories.
  - Native bundling of Microsoft's `tsserver` delivers baseline go-to-definition, quick-fixes, and auto-imports out of the box.
- **Problems:**
  - Spawns 5+ independent Node/V8 processes (`tsserver`, `eslint_d`/`vscode-eslint`, `prettier`, `vitest`, framework plugins) that each re-parse 50,000+ monorepo files into disconnected ASTs and module graphs, routinely consuming 4–10 GB RAM and starving laptops during cold warmup. `[OBSERVED]` `[COMMUNITY]`
  - `tsserver`'s single-threaded JavaScript event loop stalls completions, hover, and diagnostics for 5–30+ seconds and hits `FATAL ERROR: Reached heap limit Allocation failed - JavaScript heap out of memory` at 4–8 GB heap on large monorepos with deep conditional/mapped types (such as tRPC, Prisma, and Zod inference chains). `[OBSERVED]` `[COMMUNITY]`
  - `tsconfig.json` project-reference (`composite: true`, `paths`, `extends`) drift between in-editor `tsserver` and CI `tsc -b` causes stale `.d.ts` resolution, ghost diagnostics, and missed ESM/CJS `.js`-extension errors that only break after push. `[OBSERVED]` `[DOCS]`
  - Provides no unified Disk-vs-Live-HMR/Module-Cache drift diff for running dev servers, no cross-domain joins from Prisma/Drizzle/KafkaJS/tRPC code into live database or broker schemas, and no deterministic DBMS QL catalog for AI agents. `[OBSERVED]`
- **Bloodmacs Delta:**
  - Replaces 5 redundant Node parsers with a single cheap static Stub Index (`<= 128 MiB` static RAM floor for 500k LOC), runs `tsserver`/`tsgo` lazily behind hard memory/CPU ceilings with `degraded: static_only` fallback, tracks `tsconfig` project references deterministically, detects Disk-vs-Live-HMR module drift, and publishes typed `ts.*` tables into the Supervisor DBMS.

---

### Competitor 2: JetBrains WebStorm
- **Category:** Commercial proprietary JVM IDE for JavaScript and TypeScript (paid license)
- **Evidence:** `[OBSERVED]` `[DOCS]` `[COMMUNITY]`
- **Strengths:**
  - Deep multi-file refactorings (file/symbol rename, extract React component/hook, barrel import updates), integrated V8 debugger, and rich Vitest/Jest/Playwright test runner UI.
  - Strong static indexing across HTML, CSS, JSX/TSX, and Node tooling inside a single integrated window.
- **Problems:**
  - Commercial paywall subscription paired with a heavy 3–5 GB JVM RAM baseline plus an embedded Node `tsserver` subprocess, producing double-heap overhead and slow re-indexing pauses across `pnpm` and Turborepo monorepos. `[OBSERVED]` `[DOCS]`
  - JetBrains's proprietary TypeScript type evaluator frequently diverges from CI `tsc` on complex mapped/conditional/template-literal types and `moduleResolution: "NodeNext"` / `"Bundler"`, causing the notorious "green in WebStorm, red in CI" failure mode. `[OBSERVED]` `[COMMUNITY]`
  - Lacks zero-git-dirt RAM playgrounds bound to live Supervisor PostgreSQL/OpenAPI `$var` samples, lacks speculative multi-variant A/B Vitest/tinybench fork comparison, and exposes no structured DBMS QL interface for zero-hallucination AI agent queries. `[OBSERVED]`
- **Bloodmacs Delta:**
  - 100% open-source native language pack with `<= 128 MiB` static index budget, honest CI-aligned type diagnostics (`confidence` + `unresolved_count`) instead of divergent proprietary guessing, transactional RAM-fork refactors with Biome/Prettier CI formatting, speculative A/B forks, and first-class AI DBMS QL.

---

### Competitor 3: Zed & Neovim (`vtsls` / `typescript-language-server`)
- **Category:** High-performance native editors delegating TypeScript intelligence to thin LSP wrappers over `tsserver`
- **Evidence:** `[OBSERVED]` `[DOCS]` `[COMMUNITY]`
- **Strengths:**
  - Low editor shell RAM footprint, responsive text editing, and fast tree-sitter syntax highlighting and structural navigation.
  - Clean integration with fast external Rust/Go linters and formatters such as Biome or oxlint.
- **Problems:**
  - Both `vtsls` and `typescript-language-server` remain thin LSP adapters over Node's single-threaded `tsserver`, inheriting the exact same 4–8 GB OOM crashes, GC pauses, and monorepo type-inference stalls on large TypeScript codebases. `[OBSERVED]` `[DOCS]` `[COMMUNITY]`
  - Lack an integrated Vitest/Playwright targeted test loop over RAM forks, V8 Inspector DAP with safe `O(window)` lazy generator/Proxy inspection, non-STW V8 CPU/sampling-heap flamegraphs, and deterministic Zod/OpenAPI/Prisma fixture synthesis. `[OBSERVED]` `[COMMUNITY]`
  - Offer zero cross-domain joins connecting Prisma/Drizzle queries, KafkaJS consumers, OpenAPI/GraphQL/tRPC routes, and `process.env` references to live PostgreSQL, Kafka, OpenAPI, or Kubernetes Inspectors, and zero structured DBMS QL surface for AI agents. `[OBSERVED]`
- **Bloodmacs Delta:**
  - Pairs native low-RAM responsiveness with an end-to-end Editor-DBMS runtime: cheap static Project X-Ray (routes, barrels, cycles, I/O hints), bounded `tsserver`/`tsgo` fallback, integrated Vitest/Playwright/V8 DAP, live Node/Bun flamegraphs, and Supervisor cross-domain QL joins.

---

### Competitor 4: Chrome DevTools & `node --inspect`
- **Category:** Standalone V8 runtime debugger and profiler connected over the Chrome DevTools Protocol (`CDP`)
- **Evidence:** `[OBSERVED]` `[DOCS]` `[COMMUNITY]`
- **Strengths:**
  - Direct access to V8 CPU profiles, sampling heap allocations, async stack traces, event-loop instrumentation, and live remote object handles in Node, Bun, and browsers.
  - Standard built-in protocol requiring no proprietary runtime vendor lock-in.
- **Problems:**
  - Completely disconnected from static TypeScript monorepo graphs, multi-file refactoring Mutators, Vitest/Playwright suites, and Supervisor DBMS QL, forcing engineers to manually copy payloads and stack frames between separate applications. `[OBSERVED]` `[DOCS]`
  - Taking full V8 heap snapshots (`HeapProfiler.takeHeapSnapshot`) or pausing on breakpoints causes Stop-The-World pauses that drop live production requests, while unrestricted `Runtime.evaluate` provides no environment policy gating and leaks plaintext `process.env`, `req.headers.authorization`, JWTs, and cookies. `[OBSERVED]` `[DOCS]`
  - Lacks mandatory build-commit and `.js.map` SHA-256 verification before mapping compiled `dist/*.js` frames back to workspace `.ts` files, silently misaligning breakpoints and flamegraph lines when deployed bundles drift from local `HEAD`. `[OBSERVED]` `[COMMUNITY]`
- **Bloodmacs Delta:**
  - Embeds V8 Inspector observability directly into Bloodmacs under `ts-live-attach-tls` with mandatory build commit + `.js.map` SHA-256 verification, hard `prod` blocking of STW heap snapshots and `Runtime.evaluate`, bounded auto-TTL non-breaking tracepoints, 64-hex SHA-256 secret redaction, and one-step capture into reusable `$var` samples.

---

## Comparative Matrix

| Competitor | Open Source & Bounded RAM | Zero-Exec Untrusted Open & Project X-Ray | Graceful `tsserver`/`tsgo` OOM Fallback | Multi-File TS/TSX & Barrel Refactor | Disk-vs-HMR Drift & Safe `O(window)` V8 DAP | Non-STW Prod V8 X-Ray & Secret Redaction | Deterministic DBMS QL for AI Agents |
|---|---|---|---|---|---|---|---|
| **VS Code (`tsserver` + plugins)** | Open (`4–10 GB` across 5+ Node procs) | Partial (Workspace Trust, no X-Ray) | No (crashes / stalls UI) | Partial (`tsserver` only) | No (manual reload, unsafe Proxy eval) | No (external DevTools) | No |
| **JetBrains WebStorm** | Commercial paywall (`3–5 GB` JVM + Node) | Partial (no zero-LLM X-Ray DBMS) | No (divergent type engine) | Strong | Partial (local DAP only, no HMR drift) | Partial (no prod tracepoints/redaction) | No |
| **Zed / Neovim (`vtsls`)** | Open (editor light, `tsserver` heavy) | Partial (no monorepo X-Ray DBMS) | No (inherits `tsserver` OOM) | Partial (LSP rename only) | No (external plugin patchwork) | No | No |
| **Chrome DevTools / `node --inspect`** | Open (runtime tool only) | No (no static index) | Not applicable | No | Runtime only (no disk drift diff) | Partial (STW heap/eval risk, no redaction) | No |
| **Bloodmacs TypeScript Pack** | **Yes (`<= 128 MiB` static floor)** | **Yes (`CAP-01`, `CAP-02`, `INV-01`)** | **Yes (`CAP-03`, `INV-02`)** | **Yes (`CAP-05`, `INV-04`)** | **Yes (`CAP-06`, `INV-03`)** | **Yes (`CAP-08`, `INV-05`, `INV-06`)** | **Yes (`CAP-10`, `INV-08`)** |

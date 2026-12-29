# Competitor Failure Audit: Clojure Language Pack

## Overview

This audit evaluates four leading Clojure development tools against Bloodmacs's `language-pack` contract: cheap static indexing and Project X-Ray, safe bounded inspection of lazy/massive runtime structures, disk-vs-live-REPL drift detection, namespaced-keyword and `.cljc` refactoring, non-breaking production process observability, deterministic Malli/spec synthesis, and unified DBMS QL access for both humans and AI agents.

---

### Competitor 1: CIDER (Paired with `clojure-lsp` + `clj-kondo`)
- **Category:** Open-source interactive Clojure development environment (`nREPL` middleware + separate static LSP server)
- **Evidence:** `[OBSERVED]` `[DOCS]` `[COMMUNITY]`
- **Strengths:**
  - Deep live `nREPL` evaluation workflow, inline evaluation overlays, macroexpansion stepping, interactive form debugger, and integrated `clojure.test` runner.
  - Mature community conventions for REPL-driven development across JVM Clojure and ClojureScript.
- **Problems:**
  - Printing or inspecting large nested maps, vectors (`100,000+` items), or infinite lazy sequences (`(range)`) stalls the editor UI or exhausts heap when `*print-length*` / `*print-level*` bounds are bypassed or missing. `[OBSERVED]` `[COMMUNITY]`
  - Requires injecting a fragile middleware stack (`cider-nrepl`, `refactor-nrepl`, `orchard`) into the target runtime; version skew across JDK/Clojure breaks features and prevents rich inspection on plain `Socket REPL` or production `nREPL` sessions without pre-installed middleware. `[DOCS]` `[COMMUNITY]`
  - Static analysis (`clojure-lsp`/`clj-kondo`) and live runtime state (`nREPL`) operate as two disconnected worlds that fight over jump-to-definition, completion, and docs, with no automated Disk-vs-Live-REPL drift diff for stale deleted `var`s or orphaned `defmethod` entries. `[OBSERVED]`
- **Bloodmacs Delta:**
  - Unifies cheap static indexing (`deps.edn`/`.clj`/`.cljs`/`.cljc`) and live runtime introspection into one in-memory DBMS (`confidence: structural | exact | runtime_observed`), enforces `O(window)` lazy realization with cycle guards, surfaces Disk-vs-REPL drift directly, and degrades cleanly on plain `Socket REPL` without injected middleware.

---

### Competitor 2: Cursive (JetBrains IntelliJ Plugin)
- **Category:** Commercial JVM IDE plugin for Clojure (proprietary paywall)
- **Evidence:** `[OBSERVED]` `[DOCS]`
- **Strengths:**
  - Strong static symbol resolution, structural S-expression editing, reliable multi-file refactorings, Java interop navigation/decompilation, and integrated JVM JDWP debugger.
  - Solid `deps.edn` and Leiningen project model import with classpath management.
- **Problems:**
  - Commercial paywall subscription paired with a heavy JVM IDE runtime (`3–5 GB` RAM baseline) and slow cold re-indexing on multi-module monorepos. `[OBSERVED]` `[DOCS]`
  - Custom domain macros (`defservice`, `defentity`, `reg-event-db`) require manual per-macro resolution stubs to avoid false-positive unresolved-symbol warnings, and lacks live runtime macroexpansion merging into the static graph. `[DOCS]` `[COMMUNITY]`
  - Lacks native large-data value lenses (`Portal`/`Reveal`-class interactive table/EDN/analytics projection), lacks cross-domain joins from code into live PostgreSQL/Kafka/K8s Inspectors, and exposes no structured DBMS QL interface for AI agents. `[OBSERVED]`
- **Bloodmacs Delta:**
  - 100% open-source native language pack with `<= 128 MiB` static indexing baseline, explicit `unresolved_dynamic` macro transparency upgraded lazily when a trusted REPL attaches, built-in `edn`/`table`/`graph`/`flamegraph` Lenses, and direct Supervisor joins to DB/broker/container Inspectors.

---

### Competitor 3: Calva (VS Code)
- **Category:** Open-source VS Code Clojure/ClojureScript extension (`clojure-lsp` + `nREPL`)
- **Evidence:** `[OBSERVED]` `[DOCS]` `[COMMUNITY]`
- **Strengths:**
  - Low-friction `jack-in` onboarding across `deps.edn`, `shadow-cljs`, and Babashka (`bb.edn`), bundled `clojure-lsp` static linting, and built-in structural editing.
  - Good default ergonomics for single-project JVM and ClojureScript workflows.
- **Problems:**
  - Splits static navigation (`clojure-lsp`) from runtime inspection (`nREPL`) and relies on external webview extensions (`Portal`) for rich data inspection, breaking keyboard flow and preventing composition of live REPL values with external DB or broker datasets. `[OBSERVED]`
  - Multi-file semantic refactorings (especially namespaced keyword renames across `{::ns/keys [...]}`, `.cljc` reader conditionals, and EDN config files) are weaker than Cursive and lack speculative A/B fork comparison or transactional chained rollback. `[COMMUNITY]`
  - Provides no built-in non-STW production process attach (`clj-async-profiler`/JFR flamegraphs + auto-TTL tracepoints with binary-commit verification) and no deterministic Malli/spec Typed-Hole TDD scaffolding. `[OBSERVED]`
- **Bloodmacs Delta:**
  - Replaces fragmented extensions with one coherent Language Pack: transactional multi-file refactors merging unsaved RAM forks, ephemeral zero-git-dirt playground bound to Supervisor `$var` samples, non-breaking production profiling/tracepoints, and deterministic Malli/spec synthesis.

---

### Competitor 4: Portal & Reveal
- **Category:** Standalone Clojure runtime data inspectors and `tap>` viewers (`JVM` / browser / Electron)
- **Evidence:** `[OBSERVED]` `[DOCS]`
- **Strengths:**
  - Excellent value-oriented exploration of Clojure EDN data (`tap>`, metadata `(meta x)`, tables, charts, Vega/diff views) preserving exact keywords, sets, ratios, and tagged literals.
  - Fast interactive drilling into nested runtime structures during REPL sessions.
- **Problems:**
  - Operates as a separate external window/application disconnected from source buffers, static call graphs, refactoring Mutators, and non-Clojure infrastructure sources (PostgreSQL, Kafka, Kubernetes). `[OBSERVED]` `[DOCS]`
  - Requires explicit runtime dependency setup and `(add-tap ...)` plumbing in each project; offers no static Project X-Ray, no Disk-vs-REPL drift detection, no Workspace Trust enforcement, and no structured QL query engine for AI agents. `[OBSERVED]`
- **Bloodmacs Delta:**
  - Embeds lossless `edn`/`table`/`tree`/`analytics`/`diff` Lenses directly over the Supervisor in-memory DBMS so `tap>` streams, lazy sequences, and live runtime snapshots join seamlessly with static code tables and external Inspectors with zero external viewer window.

---

## Comparative Matrix

| Competitor | Open Source & Low RAM | Safe `O(window)` LazySeq + `(meta)` | Unified Static + Live REPL Drift | Namespaced Keyword & `.cljc` Refactor | Non-STW Prod Process X-Ray & Flamegraph | Ephemeral Playground + Speculative Forks | Deterministic DBMS QL for AI Agents |
|---|---|---|---|---|---|---|---|
| **CIDER + `clojure-lsp`** | Open (heavy on huge data) | Partial (UI stall risk) | Disconnected | Partial (`refactor-nrepl`) | No (manual `clj-async-profiler`) | No (`(comment ...)` pollutes git) | No |
| **Cursive (IntelliJ)** | Commercial paywall (`3–5 GB`) | Partial (JVM debugger tree) | Static-heavy (manual macros) | Strong | Partial (Ultimate profiler) | No | No |
| **Calva (VS Code)** | Open (Node + JVM LSP) | Delegates to external Portal | Disconnected | Partial (`clojure-lsp`) | No | No | No |
| **Portal / Reveal** | Open (extra window/runtime) | Strong (runtime only) | Runtime only (no static) | No | No | No | No |
| **Bloodmacs Clojure Pack** | **Yes (`<= 128 MiB` static)** | **Yes (`INV-03` lazy guard)** | **Yes (`CAP-02`, `CAP-06`)** | **Yes (`CAP-05`, `INV-04`)** | **Yes (`CAP-08`, `INV-05`)** | **Yes (`CAP-07`, `INV-07`)** | **Yes (`CAP-10`, `INV-02`)** |

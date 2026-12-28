# Vector 4 Base Contract: Lens (`lens`)

- **Vector:** `lens`
- **Wave:** `Wave 1`
- **Status:** `Active`
- **Reusability:** `Reusable Across Domains`

---

## 1. Purpose and Abstraction Boundary

A **Lens** is a **reusable, streaming data projection and transformer** over unified typed data (`Stream<TypedData, meta, meta.stats>`). It renders data according to format and domain — and allows interactive editing/sculpting of that data by creating **Clojure-style persistent immutable forks in RAM** without ever mutating the upstream source.

- **What a Lens knows:** data shapes, formats, `meta.stats`, streaming incremental updates, interactive transformations, and persistent local fork lineage.
- **What a Lens NEVER knows:** network protocols, database drivers, vault secrets, tunnels (owned by Inspectors), editor chrome/themes/keybinding onboarding profiles (separate UI shell concerns), or direct upstream writes (compatibility handoff goes explicitly through a Mutator).

---

## 2. Canonical Lifecycle

```text
  Attach to Stream<TypedData, meta, meta.stats> (from Inspector, Generator, Supervisor $var, or Fork)
     │
     ▼
  Match & Render Incrementally (stream batches in O(viewport); fallback to base Lens if shape mismatches)
     │
     ├──► Switch Lens (preserve logical item identity, active filters, and local fork state)
     │
     ├──► Edit / Sculpt Data ─► Create Persistent Immutable Fork in RAM (structural sharing + lineage tree)
     │         │
     │         ├──► Diverged structurally (e.g., whiteboard diagram) -> stays pure local data fork
     │         └──► Compatible with paired Mutator -> expose explicit `Apply via Mutator` handoff
     │
     └──► Detach / Close (discard unpinned ephemeral state cleanly, release stream subscription)
```

---

## 3. Capability Slots (`CAP-01`..`CAP-07`)

Every domain proposal under `lens` MUST map 100% of these slots (`Supported`, `Partial`, or `Not Applicable` with domain justification):

- **CAP-01: Format/Shape Matching & Universal Fallback** — Declare exact data shapes/formats this Lens matches and guarantee clean fallback when input is malformed or incompatible (structured data always falls back to a universal JSON/EDN structured Lens; binary and raw stream sources declare dedicated native fallbacks).
- **CAP-02: Mandatory Streaming Incremental Rendering** — Consume incremental data batches and deltas as they arrive so multiple Inspectors run in parallel and the user sees/interacts with partial results immediately without waiting for stream completion.
- **CAP-03: Logical Focus & Filter Preservation on Lens Switch** — Map focus and selection by logical item identity (record PK, path, JSON pointer, timestamp/offset, node ID) when cycling between Lenses over the same object, defining explicit fallback when the target item is absent in the new Lens.
- **CAP-04: Persistent Immutable Forks & Lineage Tree** — Any interactive edit, filter transform, annotation, or restructuring inside a Lens creates a persistent immutable fork in RAM (structural sharing over the base sample/snapshot) with a navigable lineage tree so users can inspect origin, roll back, or fork alternate branches freely.
- **CAP-05: Explicit Mutator Compatibility & Handoff** — Track whether a local fork remains structurally mappable back to a paired Mutator (origin identity intact -> enable explicit `Apply via Mutator` action) versus structurally diverged (e.g., transformed into a freeform diagram -> clearly marked as a local-only fork with `Apply` disabled).
- **CAP-06: `meta` & `meta.stats` Projection** — Project both payload values and Inspector-computed metadata/statistics (distributions, histograms, null ratios, links, interactive range sliders/toggles) without triggering redundant upstream scans.
- **CAP-07: Export & Source-Mapping Bridge** — Support projecting or exporting the Lens's current view/fork cleanly to another representation (e.g., structured JSON/CSV, visual render <-> component tree <-> source mapping where applicable to the Lens domain).

---

## 4. Hard Invariants (`INV-01`..`INV-06`)

Every domain spec's `scenarios.feature` MUST prove 100% of these invariants with `@INV-NN` tags:

- **INV-01: Zero Silent Upstream Mutation** — Editing, dragging, filtering, or restructuring data inside ANY Lens MUST NEVER write directly to an external source; upstream mutation happens ONLY via an explicit user-triggered Mutator handoff.
- **INV-02: Non-Destructive Lens Switching** — Switching from an editable Lens to an analytical/visual Lens and back MUST NEVER silently discard local persistent fork edits or active filters.
- **INV-03: Streaming Non-Blocking Behavior** — A Lens MUST render and accept user navigation/cancellation while upstream batches are still streaming, without freezing on slow or infinite streams.
- **INV-04: Honest Structural Divergence Tracking** — The moment a user's fork breaks structural compatibility with the originating Mutator (e.g., deleting primary-key metadata or turning tabular records into freeform diagram nodes), the Lens MUST visibly mark the branch as `Local Fork Only` and disable direct Mutator apply.
- **INV-05: Graceful Degradation on Malformed or Empty Shapes** — Empty datasets, all-null columns, broken syntax, or mismatched schemas MUST never crash the Lens or corrupt the underlying fork; the Lens MUST explain why the specialized view cannot render and offer the universal fallback Lens.
- **INV-06: Bounded Viewport Memory (`O(viewport)`)** — Rendering a `10M`-row stream or `10 GB` log MUST maintain viewport-bounded render state and respect the Supervisor's global RAM cap.

---

## 5. Resource Floor

- **Streaming-first memory:** Lenses process visible viewport windows and incremental deltas (`O(viewport)`), never cloning full upstream datasets into private view copies.
- **Structural sharing for forks:** Persistent local edits store deltas structurally shared with the base snapshot in RAM (optional disk persistence managed by Supervisor, not per-Lens custom storage).
- **Instant analytics over `meta.stats`:** Interactive toggles, sliders, and histograms operate directly on precomputed `meta.stats` and cached samples without blocking on remote round-trips.

---

## 6. Out of Scope / Deferred

- Editor theme systems, semantic color tokens, and typography customizers (separate UI shell vector).
- First-run onboarding and IDE keybinding profiles (separate UI shell vector).
- Multi-pane UI layout chrome and window-manager specifics (implementation details outside the Lens abstraction).
- Direct network connections, tunnels, or write execution (belong to `inspector` and `mutator`).

---

## 7. Domain Bounty Queue

| Domain Slug | Reusable Lens Projection | Real Competitors to Audit |
|---|---|---|
| `structured-data-edn-json-lens` | Universal fallback Lens for all structured data: collapsible pretty-print, `meta` drawer, type badges, path search, persistent fork editing | Clojure Portal / Reveal, Firefox JSON Viewer, `fx`, jqplay |
| `tabular-card-grid-lens` | Streaming editable table grid <-> single-row detail card with frozen keys, `NULL` vs empty visual distinction, persistent fork deltas, and Mutator handoff | DataGrip Grid, Airtable, Notion Databases, Datasette |
| `analytics-meta-stats-lens` | Interactive data-analysis Lens over `meta.stats`: column histograms, null/outlier bars, instant range sliders, checkboxes/toggles, live metric charts (local Grafana style) | Grafana, Observable Plot, Rill Data, DuckDB UI |
| `directory-tree-miller-lens` | Filesystem/hierarchy projection: editable list <-> tree <-> Miller columns <-> media preview grid <-> disk treemap preserving marks and pending forks | `yazi` / `ranger`, macOS Finder, `ncdu`, `oil.nvim` |
| `unified-diff-merge-lens` | Inline diff <-> side-by-side diff <-> 3-way merge hunk resolver in one surface with hunk-level accept/reject/fork and conflict safety | Beyond Compare, IntelliJ Merge Tool, GitHub PR Diff, Magit / Ediff |
| `visual-whiteboard-diagram-lens` | Projecting JSON/schema/Figma/ER data onto an interactive diagram/whiteboard canvas, transparent visual overlay diff, source-mapping switch, and local branch lineage | Excalidraw, Draw.io, Figma Dev Mode, D2 Playground |

---

## 8. Open Contract Questions

- `[GAP-01]` **Stream backpressure policy:** When an infinite streaming source (e.g., 50k log lines/sec) outpaces a Lens's visual frame rate, should the Lens drop intermediate render frames (coalescing to latest window) while preserving full scrollback in Supervisor's bounded ring buffer?
- `[GAP-02]` **Fork rebase on live refresh:** When the user edits a persistent fork in RAM and the underlying Inspector refreshes with newer upstream data, should the fork remain pinned to its original base snapshot (showing a `behind live` indicator with optional 3-way merge) rather than auto-rebasing?

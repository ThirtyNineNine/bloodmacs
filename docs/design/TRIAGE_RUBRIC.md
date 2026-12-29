# Design Proposal Triage Rubric (Process Controls)

This document defines decision authorities, entry conditions, substantive review criteria, and dispositions for Track A analytical domain proposals. It ensures incomplete or sloppy proposals fail mechanically before maintainer review, and real domain corner cases flow cleanly back into Vector Base Contracts (`CONTRACT.md`).

---

## 1. Roles and Decision Authority

| Role | Authority | Cannot Do |
|---|---|---|
| **Contributor (+ AI Agent)** | Pick an open domain bounty inside an `Active` vector; research competitors; write `use-cases.md`, `competitors.md`, `scenarios.feature`; escalate contract edge cases via `[CONTRACT-GAP-NN]` | Merge own PR, waive automated gate errors, modify `CONTRACT.md` silently, or submit to `Preview` Wave 2 vectors without invitation |
| **Automated Gate (`check_design_spec.py`)** | Deterministically block (`EXIT 2`) missing files, unmapped `CAP-NN` slots, uncovered `@INV-NN` invariants, weak competitor audits, vague DoD terms, under-threshold Gherkin, or Emacs/Blood leakage | Judge domain accuracy or settle `[CONTRACT-GAP-NN]` product decisions |
| **Maintainer** | Issue final disposition (`ACCEPT`, `RETURN`, `PARK`, `REJECT`); resolve `[CONTRACT-GAP-NN]` findings; update `CONTRACT.md` when a domain exposes a real platform blind spot | Accept a PR while `check_design_spec.py` fails or unflagged assumptions remain |

---

## 2. Entry Conditions (Before Maintainer Review Begins)

A design PR enters substantive maintainer review **only** when all four conditions hold:

1. Bundle lives at `docs/design/domains/<technology>/` inside an `Active` vector (`inspector`, `mutator`, `generator`, `lens`, or `language-pack`).
2. Contains the structured YAML capability specs (`base_<vector>.yaml` and `qol_<vector>.yaml` with real native examples, outputs, `lenses.yaml` refs, and `gherkin_refs`) plus `use-cases.md`, `competitors.md`, and `scenarios.feature`.
3. `python3 .agents/skills/bloodmacs-design-contribute/scripts/check_design_spec.py <dir>` exits `0`.
4. Closed empty slot file(s) are removed from `docs/design/backlog/` in the same PR, and PR description includes checker output plus any genuine platform-level `[CONTRACT-GAP-NN]` items (zero unresolved domain `[GAP-NN]` items).

If any entry condition fails, the PR receives an immediate **`RETURN`** without deep review.

---

## 3. Substantive Review Checklist (Maintainer Gate)

| # | Dimension | Pass Criterion | Typical Trigger for `RETURN` / `REJECT` |
|---|---|---|---|
| 1 | **Contract Fidelity & Corner-Case Honesty** | Maps 100% of `CAP-NN` and `INV-NN` faithfully; escalates genuine protocol/domain clashes as `[CONTRACT-GAP-NN]` | Silent hacks around invariants, ignored `Resource Floor`, or leaking into out-of-scope layers |
| 2 | **Competitor Grounding** | `>= 3` real tools with credible, reproducible failures that directly motivate Bloodmacs QoL multipliers | Generic summaries ("tool is slow"), fabricated features, or irrelevant tools |
| 3 | **Use Case, Role Balance & Binary DoD Rigor** | Covers primary daily roles (Developers & Analysts) alongside ops/architects; clear binary DoD; **zero unresolved domain `[GAP-NN]`** | Offloaded domain questions, neglected Developer/Analyst workflows, or subjective DoD terms |
| 4 | **Gherkin Catch Power (`@bad >= 2x @happy`)** | Exhaustive scenarios (`>= 25` cases, `>= 15` blocks, `@bad >= 2 * @happy`) across all 6 dimensions; each scenario catches a real broken implementation | Padding with trivial duplicates, weak `Then` checks, or missing state-preserved assertions on `@bad` cases |
| 5 | **Tech-Agnostic Purity** | Pure behavioral specification readable without Emacs or Blood knowledge | Hidden references to Emacs chords, Elisp evaluation, or Blood types/packages |

---

## 4. Dispositions and Contract Feedback Loop

| Disposition | Meaning | Required Output | Next Action |
|---|---|---|---|
| **`ACCEPT`** | Entry conditions + all 5 dimensions pass; `[CONTRACT-GAP-NN]` decisions recorded | Merge PR; if a corner case revealed a real platform blind spot, update `CONTRACT.md` via `bloodmacs-vector-author` | Spec becomes an official P4+ behavioral & Gherkin acceptance contract |
| **`RETURN`** | Domain is valid and in scope, but specific checks, corner cases, or competitor proofs are weak or missing | Numbered list naming exact failing dimension(s) and concrete missing scenarios | Contributor + agent revise and re-run `check_design_spec.py` |
| **`PARK`** | Valid idea, but belongs to Wave 2 (`ai-native`) or a deferred future layer | Label `parked-future-wave` with concise rationale | Closed for now; revisitable when that wave opens |
| **`REJECT`** | Out of scope, duplicates an accepted spec, fabricated claims / raw AI slop, or Code of Conduct violation | Cite exact violated rule (`CODE_OF_CONDUCT.md` or rubric dimension) | Closed |

---

## 5. Gate Calibration Invariant

Both validators enforce two-sided calibration (`--self-test`):
- `check_vector_contract.py --self-test`: every live `CONTRACT.md` passes (`EXIT 0`), and all planted defective contracts fail (`EXIT 2`).
- `check_design_spec.py --self-test`: the golden bundles (`docs/design/domains/postgresql/` for `inspector` and `docs/design/domains/clojure/` for `language-pack`) pass (`EXIT 0`), and all `28` planted defective bundles (including broken `lenses.yaml` ID, missing `json`/`yaml`, missing/broken `flamegraph`/`graph`/`pie`/`chart` bindings, broken `gherkin_refs` / `self#` ref, unmapped `CAP-NN`, uncovered `@INV-NN`, Preview-wave submission, vague DoD, `or`-ambiguous `Then`, truncated SHA-256, TLS downgrade, and Emacs/Blood leakage) fail (`EXIT 2`).

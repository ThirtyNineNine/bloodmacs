# Code of Conduct

## 1. Purpose

Bloodmacs is an open engineering and product-design community building a high-performance native rewrite of GNU Emacs 32 and a next-generation data/workspace architecture on top of it.

This Code of Conduct governs **both** how people treat one another and how we collaborate on analytical system design — including work produced by contributors partnering with AI agents.

---

## 2. Community Standards

Every participant in issues, pull requests, discussions, reviews, and community channels agrees to:

- **Be respectful and direct.** Critique contracts, scenarios, and assumptions — never people.
- **Give concrete feedback.** Replace vague opinions ("this feels wrong") with a concrete counter-scenario, competitor failure mode, or observable tradeoff.
- **Welcome domain experts new to system design.** A contributor who knows their domain (PostgreSQL, Kafka, Kubernetes, APIs, data visualization, test synthesis) and follows the vector contracts and templates is welcome regardless of familiarity with Emacs or Blood.
- **Protect shared attention.** Keep proposals structured, concise, and verifiable so maintainers can review domain substance and corner cases instead of parsing prose walls.

### Unacceptable Behavior

The following behaviors are not tolerated anywhere in the project:

- Harassment, personal attacks, insults, slurs, trolling, or demeaning remarks.
- Publishing private information (doxxing) or unauthorized sharing of confidential, production, or proprietary data in examples or samples.
- Deliberate bad-faith disruption, spam, or gaming automated validation gates.
- Submitting unreviewed, hallucinated, or fabricated competitor claims as verified facts.

---

## 3. Rules for Human + AI Agent Collaboration

Using AI agents to research competitors, map corner cases, and generate exhaustive Gherkin specifications is **explicitly encouraged** — provided every submission meets five non-negotiable standards:

1. **Human ownership.** You are accountable for every competitor claim, use case, DoD criterion, and Gherkin scenario submitted under your name. Do not dump raw, unreviewed LLM transcripts into issues or pull requests.
2. **Zero fabricated evidence (`No-FLOAT` rule).** Every claim about a competing tool's capability or failure mode must carry an explicit evidence marker (`[OBSERVED]`, `[DOCS]`, `[COMMUNITY]`, or `[ASSUMPTION]`). Invented behavior or fake benchmarks presented as facts will be rejected.
3. **Pure analytical, tech-agnostic boundary in Track A.** Design proposals specify **observable behavior, capabilities, resource bounds, failure modes, and recovery** on top of the author's Vector Contract (`CONTRACT.md`). Do not derail Track A design threads into Emacs C internals, Elisp syntax, or Blood implementation code.
4. **Honest corner-case escalation.** When your domain exposes a flaw or blind spot in the author's `CONTRACT.md`, do not silently invent a hack around it — surface it explicitly as `[CONTRACT-GAP-NN]` so the maintainer can resolve it at the platform level.
5. **Gate honesty.** Every design pull request must pass `check_design_spec.py` cleanly without weakening rules, stuffing duplicate scenarios, or gaming tag counts.

---

## 4. Decision Authority and Scope Governance

To keep Bloodmacs focused and composable:

- **Staged vector waves.** Maintainers control which design vectors are open for contributions (Wave 1: `inspector`, `mutator`, `generator`, `lens`; Wave 2: `ai-native` once Wave 1 contracts converge). See [`docs/design/README.md`](docs/design/README.md).
- **Clear dispositions.** Reviews end in one of four explicit outcomes defined in [`docs/design/TRIAGE_RUBRIC.md`](docs/design/TRIAGE_RUBRIC.md): `ACCEPT`, `RETURN`, `PARK`, or `REJECT`.
- **Maintainer finality.** Maintainers hold final authority on vector contracts, architectural invariants, and enforcement of this Code of Conduct.

---

## 5. Enforcement and Reporting

Violations may result in a warning, comment removal, temporary mute, or permanent ban depending on severity and recurrence.

To report a Code of Conduct violation privately, contact the project maintainer directly via the repository contact channel or maintainer email in commit history. All reports are reviewed confidentially.

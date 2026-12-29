# Open Analytical Design Backlog

Every **empty 0-byte file** in this directory represents an **open design slot** waiting for a contributor + AI agent.

- **Technology & format slots (`<technology>/{base,qol}_{inspector,mutator,generator}.yaml`):** `31` technologies and formats covering OS, containers, DBMSs, message brokers, APIs, data formats, documents, and design tools.
- **Language Pack slots (`<language>/{base,qol}_language-pack.yaml`):** `6` first-class programming language packs (`clojure`, `java`, `go`, `typescript`, `rust`, `python`) targeting [`docs/design/vectors/language-pack/CONTRACT.md`](../vectors/language-pack/CONTRACT.md).
- **Reusable lens slots (`lenses/<lens-id>.yaml`):** `20` standalone reusable lenses matching [`docs/design/lenses.yaml`](../lenses.yaml).

## List All Open Slots

```sh
find docs/design/backlog -type f -empty | sort
```

## How to Claim and Close a Slot

1. Pick an empty slot (for example, `docs/design/backlog/kafka/base_inspector.yaml` + `qol_inspector.yaml`).
2. Read the target Vector Base Contract in [`docs/design/vectors/`](../vectors/) and load [`.agents/skills/bloodmacs-design-contribute/SKILL.md`](../../../.agents/skills/bloodmacs-design-contribute/SKILL.md) into your AI agent.
3. Author the complete specification bundle under `docs/design/domains/<technology>/` (or `docs/design/proposals/<vector>/<slug>/`) and pass `check_design_spec.py` with exit code `0`.
4. Delete the closed empty file(s) from `docs/design/backlog/` in the same Pull Request so the remaining empty files always reflect the exact live open backlog.

> Completed reference slots already removed from backlog: `postgresql/base_inspector.yaml`, `postgresql/qol_inspector.yaml` (see [`docs/design/domains/postgresql/`](../domains/postgresql/)), `clojure/base_language-pack.yaml`, and `clojure/qol_language-pack.yaml` (see [`docs/design/domains/clojure/`](../domains/clojure/)).

## Track

- [ ] **Track A — Analytical Domain Design** (`docs/design/domains/<technology>/`)
- [ ] **Track B — Core Engine Engineering** (GNU Emacs 32 Parity — `AGENTS.md`)

---

## Summary

- **Vector / Task ID:**
- **Domain Slug / Scope:**

---

## Track A Checklist (Design Proposals)

- [ ] Read target `docs/design/vectors/<vector>/CONTRACT.md` (`Status: Active`), `docs/design/lenses.yaml`, and `docs/design/common/generic-failures.feature`
- [ ] Bundle contains `base_<vector>.yaml`, `qol_<vector>.yaml`, `use-cases.md`, `competitors.md`, and `scenarios.feature` (English only, zero Emacs/Blood internals)
- [ ] Deleted closed empty slot file(s) from `docs/design/backlog/`
- [ ] Ran local validator cleanly (`EXIT 0`):
  ```sh
  python3 .agents/skills/bloodmacs-design-contribute/scripts/check_design_spec.py \
    docs/design/domains/<technology>
  ```
- [ ] Pasted exact checker output below
- [ ] Listed any `[CONTRACT-GAP-NN]` or `[GAP-NN]` items requiring maintainer decision below

### Checker Output & Contract Gaps

```text
(paste check_design_spec.py output here)
```

---

## Track B Checklist (Core Engineering)

- [ ] `python3 scripts/judge.py verify-freeze` exited `0`
- [ ] `python3 scripts/judge.py run --task <NN> --strict` exited `0`
- [ ] Honest `bench_gate` within budget (`<= 0.80x`, RSS within cap)
- [ ] Zero unwired modules, zero `compat/` shims, zero untracked files

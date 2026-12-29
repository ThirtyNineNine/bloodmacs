#!/usr/bin/env python3
"""Relentless deterministic quality gate for Bloodmacs Track A design bundles.

Validates:
  - Global general specs (`docs/design/common/general_*_{base,qol}.yaml`)
  - Global reusable Lens registry (`docs/design/lenses.yaml`)
  - Global generic failure scenarios (`docs/design/common/generic-failures.feature`)
  - Target Vector Base Contract (`docs/design/vectors/<vector>/CONTRACT.md`)
  - Domain bundle (`docs/design/domains/<technology>/`):
      base_<vector>.yaml, qol_<vector>.yaml, use-cases.md, competitors.md, scenarios.feature

Exit codes:
  0 -> PASS
  2 -> VALIDATION FAILED
  1 -> USAGE / IO ERROR
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import tempfile
from dataclasses import dataclass, field
from pathlib import Path
from typing import Iterable

import yaml


REQUIRED_MD_FILES = ("use-cases.md", "competitors.md", "scenarios.feature")
VALID_VECTORS = {"inspector", "mutator", "generator", "lens", "ai-native", "language-pack"}

MIN_BASE_CAPS = 10
MIN_QOL_CAPS = 5
MIN_DISTINCT_ROLES = 3
MIN_DEVELOPER_CAPS = 3
MIN_ANALYST_CAPS = 2
MIN_NATIVE_EXAMPLE_CHARS = 30
MIN_QOL_LOCAL_GHERKIN_RATIO = 0.70

MIN_USE_CASES = 3
MIN_DOD_PER_UC = 3
MIN_COMPETITORS = 3
MIN_PROBLEMS_PER_COMPETITOR = 2
MIN_SCENARIO_BLOCKS = 15
MIN_EXPANDED_CASES = 25
MIN_HAPPY = 3
MIN_BAD = 6
MIN_EDGE = 4
MIN_RECOVERY = 3
MIN_SCALE = 2
MIN_SECURITY_OR_ISOLATION = 2
MIN_SCENARIOS_PER_UC = 2

CYRILLIC_RE = re.compile(r"[\u0400-\u04FF]")

PLACEHOLDER_PATTERNS = [
    (re.compile(r"\b(?:TBD|TODO|FIXME|WIP|XXX)\b"), "placeholder token"),
    (re.compile(r"\bLorem ipsum\b", re.IGNORECASE), "Lorem ipsum text"),
    (re.compile(r"\[insert\b", re.IGNORECASE), "unfilled [insert ...] template"),
]

TECH_LEAK_PATTERNS = [
    (re.compile(r"\belisp\b", re.IGNORECASE), "Elisp reference"),
    (re.compile(r"\bemacs-lisp\b", re.IGNORECASE), "Emacs Lisp reference"),
    (re.compile(r"\bdefun\b", re.IGNORECASE), "Emacs C DEFUN reference"),
    (re.compile(r"\bdefvar\b", re.IGNORECASE), "Emacs C DEFVAR reference"),
    (re.compile(r"\bdefcustom\b", re.IGNORECASE), "Emacs defcustom reference"),
    (re.compile(r"\binit\.el\b", re.IGNORECASE), "Emacs init.el reference"),
    (re.compile(r"\bminor-mode\b", re.IGNORECASE), "Emacs minor-mode reference"),
    (re.compile(r"\bmajor-mode\b", re.IGNORECASE), "Emacs major-mode reference"),
    (re.compile(r"\btext-properties\b", re.IGNORECASE), "Emacs text-properties internal"),
    (re.compile(r"\bgap-buffer\b", re.IGNORECASE), "gap-buffer internal"),
    (re.compile(r"\bbloodmacs\.bdmp\b", re.IGNORECASE), "Bloodmacs dump internal"),
    (re.compile(r"\bblood\s+0\.", re.IGNORECASE), "Blood compiler version reference"),
    (re.compile(r"\bblood\s+(?:language|compiler|runtime|syntax|struct|vec)\b", re.IGNORECASE), "Blood implementation detail"),
    (re.compile(r"\bpkg/[a-z0-9_-]+\b", re.IGNORECASE), "Blood internal package path"),
    (re.compile(r"\bsubrid\b", re.IGNORECASE), "VM SubrId internal"),
    (re.compile(r"\bspecpdl\b", re.IGNORECASE), "VM specpdl internal"),
    (re.compile(r"\bneeds\s*\{", re.IGNORECASE), "Blood effect syntax"),
    (re.compile(r"\b(?:c-x|c-c\s+c-c|m-x|spc\s+s\s+s)\b", re.IGNORECASE), "Emacs/Doom key chord"),
    (re.compile(r"\bevil-mc\b", re.IGNORECASE), "Emacs package reference"),
    (re.compile(r"\bfont-lock\b", re.IGNORECASE), "Emacs font-lock internal"),
    (re.compile(r"\bbstate\b", re.IGNORECASE), "internal bstate identifier"),
    (re.compile(r"\bitree\b", re.IGNORECASE), "internal itree data structure"),
]

COMPETITOR_INTERNAL_LEAKS = [
    (re.compile(r"\bpkg/[a-z0-9_-]+\b", re.IGNORECASE), "Blood internal package path"),
    (re.compile(r"\bbloodmacs\.bdmp\b", re.IGNORECASE), "Bloodmacs dump internal"),
    (re.compile(r"\bsubrid\b", re.IGNORECASE), "VM SubrId internal"),
    (re.compile(r"\bspecpdl\b", re.IGNORECASE), "VM specpdl internal"),
    (re.compile(r"\bneeds\s*\{", re.IGNORECASE), "Blood effect syntax"),
]

WEASEL_DOD_WORDS = [
    "fast",
    "quickly",
    "smooth",
    "smoothly",
    "intuitive",
    "intuitively",
    "user-friendly",
    "seamless",
    "seamlessly",
    "modern",
    "cleanly",
    "properly",
    "appropriate",
    "appropriately",
    "as expected",
    "nice",
    "nicely",
    "easy",
    "easily",
    "etc.",
]
WEASEL_DOD_RE = re.compile(
    r"\b(?:" + "|".join(re.escape(w) for w in WEASEL_DOD_WORDS if not w.endswith(".")) + r")\b|etc\.",
    re.IGNORECASE,
)

VAGUE_THEN_RE = re.compile(
    r"\b(?:depends on|maybe|probably|whichever|as appropriate|or similar|should work|works well)\b|etc\.",
    re.IGNORECASE,
)

# Catches ambiguous behavioral disjunctions in Then steps:
#   - reporting "err_code" or splitting / falling / returning / retrying
#   - with "err_a" or "err_b" (two distinct snake_case error/status codes)
AMBIGUOUS_THEN_OR_RE = re.compile(
    r'(?:"[a-z][a-z0-9]*_[a-z0-9_]+"(?:\s+or\s+(?:"[a-z][a-z0-9]*_[a-z0-9_]+"|(?:splitting|falling|returning|retrying|skipping|truncating)\b)))',
    re.IGNORECASE,
)

EMPTY_SHA256_PREFIX = "e3b0c44298fc1c14"
FULL_HEX64_RE = re.compile(r"^[0-9a-fA-F]{64}$")

UI_STEP_LEAK_RE = re.compile(
    r"\b(?:css selector|xpath|dom node|clicks pixel|pixel coordinates)\b",
    re.IGNORECASE,
)

EVIDENCE_TAG_RE = re.compile(r"\[(?:OBSERVED|DOCS|COMMUNITY|ASSUMPTION)\]")


@dataclass
class Finding:
    code: str
    file: str
    message: str
    line: int | None = None

    def to_dict(self) -> dict:
        out = {"code": self.code, "file": self.file, "message": self.message}
        if self.line is not None:
            out["line"] = self.line
        return out


@dataclass
class ScenarioInfo:
    kind: str
    title: str
    line: int
    tags: set[str] = field(default_factory=set)
    steps: list[tuple[int, str, str]] = field(default_factory=list)
    examples_headers: list[tuple[int, list[str]]] = field(default_factory=list)
    examples_row_count: int = 0


def load_lenses_registry(repo_root: Path) -> tuple[set[str], list[str], set[str], dict[str, dict]]:
    lpath = repo_root / "docs" / "design" / "lenses.yaml"
    if not lpath.is_file():
        return set(), [], set(), {}
    doc = yaml.safe_load(lpath.read_text(encoding="utf-8")) or {}
    lenses_map = doc.get("lenses") or {}
    lenses = set(lenses_map.keys())
    mandatory = list(doc.get("mandatory_structured_base") or ["json", "yaml"])
    mandatory_bindings = set(doc.get("mandatory_binding_lenses") or ["treemap", "graph", "chart", "pie", "analytics", "diff"])
    schemas = {k: (v.get("binding_schema") or {}) for k, v in lenses_map.items() if isinstance(v, dict)}
    return lenses, mandatory, mandatory_bindings, schemas


def resolve_output_path(oex: object, path_expr: str) -> tuple[bool, object]:
    if path_expr == "$":
        return True, oex
    cur = oex
    for part in path_expr.split("."):
        if isinstance(cur, dict) and part in cur:
            cur = cur[part]
        else:
            return False, None
    return True, cur


def check_hash_hygiene(obj: object, yname: str, cid: str, findings: list[Finding]) -> None:
    if isinstance(obj, dict):
        byte_len = obj.get("byte_length")
        fp_alg = str(obj.get("fingerprint_alg", "")).lower()
        for k, v in obj.items():
            kl = str(k).lower()
            if isinstance(v, str) and (kl == "sha256" or kl.endswith("_sha256") or (kl == "fingerprint" and "sha256" in fp_alg)):
                raw_hex = v[7:] if v.lower().startswith("sha256:") else v
                if not FULL_HEX64_RE.match(raw_hex):
                    findings.append(
                        Finding(
                            "FAKE_HASH_EXAMPLE",
                            yname,
                            f"Capability '{cid}' field '{k}' has truncated/invalid SHA-256 '{v}' (expected full 64-char hex digest).",
                        )
                    )
                elif raw_hex.lower().startswith(EMPTY_SHA256_PREFIX) and isinstance(byte_len, (int, float)) and byte_len > 0:
                    findings.append(
                        Finding(
                            "FAKE_HASH_EXAMPLE",
                            yname,
                            f"Capability '{cid}' field '{k}' uses empty-string SHA-256 digest while byte_length={byte_len} > 0.",
                        )
                    )
            else:
                check_hash_hygiene(v, yname, cid, findings)
    elif isinstance(obj, list):
        for item in obj:
            check_hash_hygiene(item, yname, cid, findings)


def check_lens_bindings(
    yname: str,
    cid: str,
    lenses: list,
    oex: object,
    mandatory_bindings: set[str],
    binding_schemas: dict[str, dict],
    findings: list[Finding],
    *,
    enforce_mandatory: bool,
) -> None:
    if not isinstance(oex, dict):
        return
    meta = oex.get("meta")
    lb = meta.get("lens_bindings") if isinstance(meta, dict) else None
    if lb is not None and not isinstance(lb, dict):
        findings.append(Finding("LENS_BINDING_CONTRACT_INVALID", yname, f"Capability '{cid}' meta.lens_bindings must be a mapping."))
        return
    lb_map = lb or {}

    if enforce_mandatory:
        for l in lenses:
            if l in mandatory_bindings and l not in lb_map:
                findings.append(
                    Finding(
                        "LENS_BINDING_MISSING",
                        yname,
                        f"Capability '{cid}' declares visual/relational lens '{l}' but omits meta.lens_bindings.{l}.",
                    )
                )

    for lname, bmap in lb_map.items():
        if not isinstance(bmap, dict):
            findings.append(Finding("LENS_BINDING_CONTRACT_INVALID", yname, f"Capability '{cid}' meta.lens_bindings.{lname} must be a mapping."))
            continue
        schema = binding_schemas.get(lname) or {}
        req_keys = schema.get("required") or []
        for rk in req_keys:
            if rk not in bmap or not bmap[rk]:
                findings.append(
                    Finding(
                        "LENS_BINDING_CONTRACT_INVALID",
                        yname,
                        f"Capability '{cid}' meta.lens_bindings.{lname} missing required key '{rk}' (per lenses.yaml).",
                    )
                )
        any_of = schema.get("any_of") or []
        if any_of:
            if not any(all(k in bmap and bmap[k] for k in grp) for grp in any_of):
                opts = " OR ".join("+".join(g) for g in any_of)
                findings.append(
                    Finding(
                        "LENS_BINDING_CONTRACT_INVALID",
                        yname,
                        f"Capability '{cid}' meta.lens_bindings.{lname} must satisfy one of: {opts}.",
                    )
                )

        # Verify every *_path resolves inside output_example
        resolved: dict[str, object] = {}
        for bk, bv in bmap.items():
            if bk.endswith("_path") and isinstance(bv, str):
                ok, target = resolve_output_path(oex, bv)
                if not ok:
                    findings.append(
                        Finding(
                            "LENS_BINDING_PATH_BROKEN",
                            yname,
                            f"Capability '{cid}' meta.lens_bindings.{lname}.{bk}='{bv}' does not exist in output_example.",
                        )
                    )
                else:
                    resolved[bk] = target

        # Verify domain-blind structural field contracts on resolved targets
        if lname == "treemap" and "items_path" in resolved:
            tgt = resolved["items_path"]
            wf = str(bmap.get("weight_field") or schema.get("default_weight_field") or "weight_numeric")
            rows = tgt if isinstance(tgt, list) else ([tgt] if isinstance(tgt, dict) else [])
            if not rows or not all(isinstance(r, dict) and isinstance(r.get(wf), (int, float)) and not isinstance(r.get(wf), bool) and r.get(wf) >= 0 for r in rows):
                findings.append(
                    Finding(
                        "LENS_BINDING_CONTRACT_INVALID",
                        yname,
                        f"Capability '{cid}' treemap items at '{bmap.get('items_path')}' must contain non-negative numeric '{wf}'.",
                    )
                )
        elif lname == "pie" and "slices_path" in resolved:
            tgt = resolved["slices_path"]
            vf = str(bmap.get("value_field") or schema.get("default_value_field") or "value_numeric")
            if not isinstance(tgt, list) or not tgt or not all(
                isinstance(r, dict) and "label" in r and isinstance(r.get(vf), (int, float)) and not isinstance(r.get(vf), bool) and r.get(vf) >= 0
                for r in tgt
            ):
                findings.append(
                    Finding(
                        "LENS_BINDING_CONTRACT_INVALID",
                        yname,
                        f"Capability '{cid}' pie slices at '{bmap.get('slices_path')}' must be a list of {{label, {vf} >= 0}}.",
                    )
                )
        elif lname == "chart":
            if "series_path" in resolved:
                tgt = resolved["series_path"]
                if not isinstance(tgt, list) or not tgt or not all(isinstance(s, dict) and "name" in s and isinstance(s.get("points"), list) for s in tgt):
                    findings.append(
                        Finding(
                            "LENS_BINDING_CONTRACT_INVALID",
                            yname,
                            f"Capability '{cid}' chart series at '{bmap.get('series_path')}' must be a list of {{name, points}}.",
                        )
                    )
            if "buckets_path" in resolved:
                tgt = resolved["buckets_path"]
                if not isinstance(tgt, list) or not tgt or not all(isinstance(b, dict) and "min" in b and "max" in b and "count" in b for b in tgt):
                    findings.append(
                        Finding(
                            "LENS_BINDING_CONTRACT_INVALID",
                            yname,
                            f"Capability '{cid}' chart buckets at '{bmap.get('buckets_path')}' must be a list of {{min, max, count}}.",
                        )
                    )
        elif lname == "graph":
            for k in ("nodes_path", "edges_path"):
                if k in resolved and not isinstance(resolved[k], list):
                    findings.append(
                        Finding(
                            "LENS_BINDING_CONTRACT_INVALID",
                            yname,
                            f"Capability '{cid}' graph '{k}' must resolve to a list.",
                        )
                    )
        elif lname == "flamegraph" and "frames_path" in resolved:
            tgt = resolved["frames_path"]
            wf = str(bmap.get("weight_field") or schema.get("default_weight_field") or "weight_numeric")
            if not isinstance(tgt, list) or not tgt or not all(
                isinstance(r, dict) and "name" in r and isinstance(r.get(wf), (int, float)) and not isinstance(r.get(wf), bool) and r.get(wf) >= 0
                for r in tgt
            ):
                findings.append(
                    Finding(
                        "LENS_BINDING_CONTRACT_INVALID",
                        yname,
                        f"Capability '{cid}' flamegraph frames at '{bmap.get('frames_path')}' must be a list of {{name, {wf} >= 0}}.",
                    )
                )


def load_generic_failure_tags(repo_root: Path) -> set[str]:
    fpath = repo_root / "docs" / "design" / "common" / "generic-failures.feature"
    if not fpath.is_file():
        return set()
    return set(re.findall(r"@(GEN-[A-Z0-9-]+)", fpath.read_text(encoding="utf-8")))


def load_general_yaml_ids(repo_root: Path) -> dict[str, set[str]]:
    common_dir = repo_root / "docs" / "design" / "common"
    out: dict[str, set[str]] = {}
    if not common_dir.is_dir():
        return out
    for p in sorted(common_dir.glob("general_*.yaml")):
        doc = yaml.safe_load(p.read_text(encoding="utf-8")) or {}
        ids = {str(c["id"]) for c in (doc.get("capabilities") or []) if isinstance(c, dict) and "id" in c}
        out[f"common/{p.name}"] = ids
        out[p.name] = ids
    return out


def load_vector_contract(repo_root: Path, vector: str) -> dict | None:
    cpath = repo_root / "docs" / "design" / "vectors" / vector / "CONTRACT.md"
    if not cpath.is_file():
        return None
    text = cpath.read_text(encoding="utf-8")
    m_status = re.search(r"^\s*(?:[-*]\s*)?\*\*Status:\*\*\s*`?([^`\n]+?)`?\s*$", text, re.MULTILINE | re.IGNORECASE)
    status = m_status.group(1).strip().lower() if m_status else "unknown"
    caps = sorted(set(re.findall(r"^(?:###\s+|[-*]\s+\*\*|\|\s*`?)(CAP-\d+)\b", text, re.MULTILINE)))
    invs = sorted(set(re.findall(r"^(?:###\s+|[-*]\s+\*\*|\|\s*`?)(INV-\d+)\b", text, re.MULTILINE)))
    return {
        "path": str(cpath),
        "vector": vector,
        "status": status,
        "caps": caps,
        "invs": invs,
    }


def scan_common(path: Path, text: str, findings: list[Finding], *, is_competitors: bool = False) -> None:
    fname = path.name
    for idx, line in enumerate(text.splitlines(), start=1):
        if CYRILLIC_RE.search(line):
            findings.append(Finding("ENGLISH_ONLY", fname, "Cyrillic text found; all repository design specs must be strictly English.", idx))
            break

    for idx, line in enumerate(text.splitlines(), start=1):
        for pat, desc in PLACEHOLDER_PATTERNS:
            if pat.search(line):
                findings.append(Finding("NO_PLACEHOLDERS", fname, f"Unresolved {desc} found: {line.strip()[:80]}", idx))

    patterns = COMPETITOR_INTERNAL_LEAKS if is_competitors else TECH_LEAK_PATTERNS
    for idx, line in enumerate(text.splitlines(), start=1):
        for pat, desc in patterns:
            m = pat.search(line)
            if m:
                findings.append(
                    Finding(
                        "TECH_AGNOSTIC",
                        fname,
                        f"Implementation leakage ({desc}: '{m.group(0)}'). Keep design specs strictly tech-agnostic.",
                        idx,
                    )
                )


def check_use_cases(
    path: Path,
    text: str,
    repo_root: Path,
    findings: list[Finding],
    *,
    allow_preview: bool = False,
) -> tuple[str | None, dict | None, list[str]]:
    fname = path.name
    lines = text.splitlines()

    vec_match = re.search(r"^\s*(?:[-*]\s*)?\*\*Vector:\*\*\s*`?([a-zA-Z-]+)`?|^\s*Vector:\s*`?([a-zA-Z-]+)`?", text, re.MULTILINE)
    vector: str | None = None
    contract: dict | None = None
    if not vec_match:
        findings.append(Finding("UC_VECTOR_MISSING", fname, "Missing '**Vector:** inspector | mutator | generator | lens' declaration."))
    else:
        vec_val = (vec_match.group(1) or vec_match.group(2)).strip().lower()
        if vec_val not in VALID_VECTORS:
            findings.append(Finding("UC_VECTOR_INVALID", fname, f"Invalid Vector '{vec_val}'. Must be one of: {', '.join(sorted(VALID_VECTORS))}."))
        else:
            vector = vec_val
            contract = load_vector_contract(repo_root, vector)
            if contract is None:
                findings.append(Finding("CONTRACT_MISSING", fname, f"Vector Base Contract not found at docs/design/vectors/{vector}/CONTRACT.md."))
            elif contract["status"] != "active" and not allow_preview:
                findings.append(
                    Finding(
                        "VECTOR_NOT_ACTIVE",
                        fname,
                        f"Vector '{vector}' currently has Status='{contract['status']}' (not Active). Submit proposals only to Active vectors.",
                    )
                )

    h2_headings = [m.group(1).strip().lower() for m in re.finditer(r"^##\s+(.+)$", text, re.MULTILINE)]
    required_h2_groups = [
        ("scope", ("scope", "feature scope")),
        ("non-goals", ("non-goals", "out of scope")),
        ("actors", ("actors",)),
        ("contract mapping", ("contract mapping", "vector contract", "capability mapping")),
        ("use cases", ("use cases",)),
        ("assumptions", ("assumptions", "assumptions and open questions", "assumptions & open questions")),
        ("contract gaps", ("contract gaps", "open questions", "gaps")),
    ]
    for label, aliases in required_h2_groups:
        if not any(any(alias in h for alias in aliases) for h in h2_headings):
            findings.append(Finding("UC_SECTION_MISSING", fname, f"Missing required '## ' section covering '{label}'."))

    for idx, line in enumerate(lines, start=1):
        m_gap = re.search(r"\[GAP-\d+\]", line)
        if m_gap:
            findings.append(
                Finding(
                    "UNRESOLVED_DOMAIN_GAP",
                    fname,
                    f"Unresolved domain question '{m_gap.group(0)}' found. Resolve domain questions via research instead of offloading them to maintainers (only platform-level [CONTRACT-GAP-NN] is allowed).",
                    idx,
                )
            )

    if contract is not None:
        mentioned_caps = set(re.findall(r"\b(CAP-\d+)\b", text))
        for cap in contract["caps"]:
            if cap not in mentioned_caps:
                findings.append(Finding("CAP_UNMAPPED", fname, f"Vector contract slot '{cap}' from {contract['vector']}/CONTRACT.md is not mapped in use-cases.md."))
        mentioned_invs = set(re.findall(r"\b(INV-\d+)\b", text))
        for inv in contract["invs"]:
            if inv not in mentioned_invs:
                findings.append(Finding("INV_UNMAPPED", fname, f"Vector invariant '{inv}' from {contract['vector']}/CONTRACT.md is not addressed in use-cases.md."))

    uc_starts: list[tuple[int, str]] = []
    for idx, line in enumerate(lines, start=1):
        m = re.match(r"^###\s+(UC-\d+)\b", line)
        if m:
            uc_starts.append((idx, m.group(1)))

    if len(uc_starts) < MIN_USE_CASES:
        findings.append(Finding("UC_COUNT_LOW", fname, f"Found {len(uc_starts)} use case(s); at least {MIN_USE_CASES} distinct '### UC-NN:' sections are required."))

    uc_ids: list[str] = []
    seen_ucs: set[str] = set()
    for i, (start_line, uc_id) in enumerate(uc_starts):
        if uc_id in seen_ucs:
            findings.append(Finding("UC_DUPLICATE_ID", fname, f"Duplicate use case ID '{uc_id}'.", start_line))
        seen_ucs.add(uc_id)
        uc_ids.append(uc_id)

        end_idx = uc_starts[i + 1][0] - 1 if i + 1 < len(uc_starts) else len(lines)
        block_lines: list[tuple[int, str]] = []
        for lno in range(start_line, end_idx + 1):
            raw = lines[lno - 1]
            if lno > start_line and raw.startswith("## "):
                break
            block_lines.append((lno, raw))

        block_text = "\n".join(l for _, l in block_lines)

        required_fields = [
            ("Actor", r"(?:\*\*Actor:?\*\*|\bActor:)"),
            ("Trigger", r"(?:\*\*Trigger:?\*\*|\bTrigger:)"),
            ("Preconditions", r"(?:\*\*Preconditions?:?\*\*|\bPreconditions?:)"),
            ("Observable Outcome / Main Flow", r"(?:\*\*(?:Observable Outcome|Main Flow):?\*\*|\b(?:Observable Outcome|Main Flow):)"),
            ("Failure / Recovery", r"(?:\*\*Failure(?:\s*(?:&|and|/)\s*Recovery)?:?\*\*|\bFailure(?:\s*(?:&|and|/)\s*Recovery)?:)"),
            ("Definition of Done (DoD)", r"(?:\*\*(?:Definition of Done|DoD)[^*\n]*\*\*|\b(?:Definition of Done|DoD):|^####\s+(?:Definition of Done|DoD))"),
        ]
        for field_name, pat in required_fields:
            if not re.search(pat, block_text, re.IGNORECASE | re.MULTILINE):
                findings.append(Finding("UC_FIELD_MISSING", fname, f"{uc_id} is missing required field '{field_name}'.", start_line))

        in_dod = False
        dod_items: list[tuple[int, str]] = []
        for lno, raw in block_lines:
            stripped = raw.strip()
            if re.search(r"(?:\*\*(?:Definition of Done|DoD)[^*\n]*\*\*|\b(?:Definition of Done|DoD):|^####\s+(?:Definition of Done|DoD))", stripped, re.IGNORECASE):
                in_dod = True
                continue
            if in_dod:
                if stripped.startswith("###") or stripped.startswith("## ") or re.match(r"^(?:[-*]\s+)?\*\*[A-Za-z][^*\n]+:\*\*", stripped):
                    in_dod = False
                    continue
                if re.match(r"^(?:[-*]\s+(?:\[[ xX]\]\s+)?|\d+\.\s+).+", stripped):
                    dod_items.append((lno, stripped))

        if len(dod_items) < MIN_DOD_PER_UC:
            findings.append(Finding("UC_DOD_LOW", fname, f"{uc_id} has {len(dod_items)} DoD item(s); at least {MIN_DOD_PER_UC} binary verifiable DoD items are required.", start_line))

        for lno, item in dod_items:
            m = WEASEL_DOD_RE.search(item)
            if m:
                findings.append(Finding("VAGUE_DOD", fname, f"{uc_id} DoD contains subjective term '{m.group(0)}'. Replace with a binary or numeric verifiable criterion.", lno))

    return vector, contract, uc_ids


def check_competitors(path: Path, text: str, findings: list[Finding]) -> int:
    fname = path.name
    lines = text.splitlines()

    comp_starts: list[tuple[int, str]] = []
    for idx, line in enumerate(lines, start=1):
        m = re.match(r"^###\s+Competitor\s+\d+:\s*(.+)$", line)
        if m:
            comp_starts.append((idx, m.group(1).strip()))

    if len(comp_starts) < MIN_COMPETITORS:
        findings.append(Finding("COMP_COUNT_LOW", fname, f"Found {len(comp_starts)} competitor section(s) matching '### Competitor N: <Name>'; at least {MIN_COMPETITORS} real competitors are required."))

    seen_names: set[str] = set()
    for i, (start_line, comp_name) in enumerate(comp_starts):
        norm = comp_name.lower()
        if norm in seen_names:
            findings.append(Finding("COMP_DUPLICATE", fname, f"Duplicate competitor '{comp_name}'.", start_line))
        seen_names.add(norm)

        end_idx = comp_starts[i + 1][0] - 1 if i + 1 < len(comp_starts) else len(lines)
        block_lines: list[tuple[int, str]] = []
        for lno in range(start_line, end_idx + 1):
            raw = lines[lno - 1]
            if lno > start_line and raw.startswith("## "):
                break
            block_lines.append((lno, raw))
        block_text = "\n".join(l for _, l in block_lines)

        for label, pat in [
            ("Category", r"(?:\*\*Category:?\*\*|\bCategory:)"),
            ("Strengths", r"(?:\*\*Strengths?:?\*\*|\bStrengths?:)"),
            ("Problems / Failure Modes", r"(?:\*\*(?:Problems?|Failure Modes?|Observed Problems?):?\*\*|\b(?:Problems?|Failure Modes?|Observed Problems?):)"),
            ("Bloodmacs Delta / Design Implication", r"(?:\*\*(?:Bloodmacs Delta|Design Implications?):?\*\*|\b(?:Bloodmacs Delta|Design Implications?):)"),
        ]:
            if not re.search(pat, block_text, re.IGNORECASE | re.MULTILINE):
                findings.append(Finding("COMP_FIELD_MISSING", fname, f"Competitor '{comp_name}' is missing '{label}'.", start_line))

        if not EVIDENCE_TAG_RE.search(block_text):
            findings.append(Finding("COMP_EVIDENCE_MISSING", fname, f"Competitor '{comp_name}' has no evidence tag ([OBSERVED], [DOCS], [COMMUNITY], or [ASSUMPTION]).", start_line))

        in_problems = False
        problem_bullets: list[tuple[int, str]] = []
        for lno, raw in block_lines:
            stripped = raw.strip()
            if re.search(r"(?:\*\*(?:Problems?|Failure Modes?|Observed Problems?):?\*\*|\b(?:Problems?|Failure Modes?|Observed Problems?):)", stripped, re.IGNORECASE):
                in_problems = True
                continue
            if in_problems:
                if stripped.startswith("###") or stripped.startswith("## ") or re.match(r"^(?:[-*]\s+)?\*\*[A-Za-z][^*\n]+:\*\*", stripped):
                    in_problems = False
                    continue
                if re.match(r"^(?:[-*]\s+|\d+\.\s+).+", stripped):
                    body = re.sub(r"^(?:[-*]\s+|\d+\.\s+)", "", stripped)
                    problem_bullets.append((lno, body))

        if len(problem_bullets) < MIN_PROBLEMS_PER_COMPETITOR:
            findings.append(Finding("COMP_PROBLEMS_LOW", fname, f"Competitor '{comp_name}' lists {len(problem_bullets)} problem(s); at least {MIN_PROBLEMS_PER_COMPETITOR} concrete failure modes are required.", start_line))
        for lno, body in problem_bullets:
            if len(body) < 25:
                findings.append(Finding("COMP_PROBLEM_THIN", fname, f"Competitor '{comp_name}' problem statement is too short (< 25 chars): '{body}'.", lno))

    table_blocks = 0
    max_table_rows = 0
    idx = 0
    while idx < len(lines):
        if lines[idx].strip().startswith("|") and idx + 1 < len(lines) and re.match(r"^\s*\|[\s:-]+\|", lines[idx + 1]):
            table_blocks += 1
            rows = 0
            j = idx + 2
            while j < len(lines) and lines[j].strip().startswith("|"):
                rows += 1
                j += 1
            max_table_rows = max(max_table_rows, rows)
            idx = j
        else:
            idx += 1

    if table_blocks == 0 or max_table_rows < MIN_COMPETITORS:
        findings.append(Finding("COMP_MATRIX_MISSING", fname, f"Missing comparative markdown table with at least {MIN_COMPETITORS} competitor rows."))

    return len(comp_starts)


def parse_and_check_gherkin(
    path: Path,
    text: str,
    uc_ids: list[str],
    contract: dict | None,
    findings: list[Finding],
) -> tuple[dict, set[str]]:
    fname = path.name
    lines = text.splitlines()

    feature_count = 0
    feature_tags: set[str] = set()
    rule_tags: set[str] = set()
    pending_tags: set[str] = set()

    background_has_given = False
    in_background = False
    in_docstring = False
    in_examples = False
    current_examples_header: list[str] | None = None
    current_examples_line: int = 0
    current_examples_rows = 0
    current_scenario: ScenarioInfo | None = None
    scenarios: list[ScenarioInfo] = []
    all_scenario_tags: set[str] = set()

    def finalize_examples() -> None:
        nonlocal in_examples, current_examples_header, current_examples_rows
        if in_examples and current_scenario is not None:
            if current_examples_header is None:
                findings.append(Finding("GHERKIN_EXAMPLES_EMPTY", fname, f"Examples block in '{current_scenario.title}' has no header row.", current_examples_line))
            elif current_examples_rows < 2:
                findings.append(Finding("GHERKIN_EXAMPLES_THIN", fname, f"Examples block in '{current_scenario.title}' has {current_examples_rows} row(s); at least 2 concrete rows are required.", current_examples_line))
        in_examples = False
        current_examples_header = None
        current_examples_rows = 0

    for idx, raw in enumerate(lines, start=1):
        stripped = raw.strip()

        if stripped.startswith('"""') or stripped.startswith("```"):
            in_docstring = not in_docstring
            continue
        if in_docstring:
            continue
        if not stripped or stripped.startswith("#"):
            continue

        if stripped.startswith("@"):
            finalize_examples()
            in_background = False
            for tok in stripped.split():
                if not tok.startswith("@") or len(tok) < 2:
                    findings.append(Finding("GHERKIN_TAG_SYNTAX", fname, f"Malformed tag '{tok}'.", idx))
                else:
                    pending_tags.add(tok)
            continue

        m_feat = re.match(r"^Feature:\s*(.*)$", stripped)
        if m_feat:
            finalize_examples()
            feature_count += 1
            if not m_feat.group(1).strip():
                findings.append(Finding("GHERKIN_FEATURE_TITLE", fname, "Feature line must have a non-empty title.", idx))
            feature_tags = set(pending_tags)
            pending_tags.clear()
            rule_tags.clear()
            in_background = False
            current_scenario = None
            continue

        m_rule = re.match(r"^Rule:\s*(.*)$", stripped)
        if m_rule:
            finalize_examples()
            if not m_rule.group(1).strip():
                findings.append(Finding("GHERKIN_RULE_TITLE", fname, "Rule line must have a non-empty title.", idx))
            rule_tags = set(pending_tags)
            pending_tags.clear()
            in_background = False
            current_scenario = None
            continue

        if re.match(r"^Background:\s*", stripped):
            finalize_examples()
            if pending_tags:
                findings.append(Finding("GHERKIN_BACKGROUND_TAGS", fname, "Background cannot carry tags.", idx))
                pending_tags.clear()
            in_background = True
            current_scenario = None
            continue

        m_scen = re.match(r"^(Scenario Outline|Scenario Template|Scenario):\s*(.*)$", stripped)
        if m_scen:
            finalize_examples()
            in_background = False
            kind = "Scenario Outline" if m_scen.group(1) != "Scenario" else "Scenario"
            title = m_scen.group(2).strip()
            if not title:
                findings.append(Finding("GHERKIN_SCENARIO_TITLE", fname, f"{kind} must have a non-empty title.", idx))
            all_tags = feature_tags | rule_tags | pending_tags
            all_scenario_tags.update(t.lstrip("@") for t in all_tags)
            pending_tags.clear()
            current_scenario = ScenarioInfo(kind=kind, title=title, line=idx, tags=all_tags)
            scenarios.append(current_scenario)
            continue

        if re.match(r"^Examples:\s*", stripped):
            finalize_examples()
            if current_scenario is None or current_scenario.kind != "Scenario Outline":
                findings.append(Finding("GHERKIN_EXAMPLES_ORPHAN", fname, "'Examples:' is only valid inside a 'Scenario Outline'.", idx))
            else:
                in_examples = True
                current_examples_line = idx
                current_examples_header = None
                current_examples_rows = 0
                pending_tags.clear()
            continue

        if stripped.startswith("|") and stripped.endswith("|"):
            cells = [c.strip() for c in stripped.strip("|").split("|")]
            if in_examples and current_scenario is not None:
                if current_examples_header is None:
                    current_examples_header = cells
                    current_scenario.examples_headers.append((idx, cells))
                else:
                    if len(cells) != len(current_examples_header):
                        findings.append(Finding("GHERKIN_TABLE_COLS", fname, f"Examples row has {len(cells)} columns, expected {len(current_examples_header)}.", idx))
                    current_examples_rows += 1
                    current_scenario.examples_row_count += 1
            elif not in_background and current_scenario is None:
                findings.append(Finding("GHERKIN_TABLE_ORPHAN", fname, "Data table outside Background or Scenario.", idx))
            continue

        m_step = re.match(r"^(Given|When|Then|And|But|\*)\s+(.+)$", stripped)
        if m_step:
            if in_examples:
                findings.append(Finding("GHERKIN_STEP_IN_EXAMPLES", fname, "Step found inside Examples block.", idx))
                continue
            kw, body = m_step.group(1), m_step.group(2).strip()
            if in_background:
                if kw == "Given":
                    background_has_given = True
            elif current_scenario is not None:
                current_scenario.steps.append((idx, kw, body))
            else:
                findings.append(Finding("GHERKIN_STEP_ORPHAN", fname, f"Step '{kw}' appears outside any Scenario or Background.", idx))
            continue

        if feature_count > 0 and current_scenario is None and not in_background:
            continue

        findings.append(Finding("GHERKIN_SYNTAX", fname, f"Unrecognized Gherkin line: {stripped[:80]}", idx))

    finalize_examples()

    if in_docstring:
        findings.append(Finding("GHERKIN_DOCSTRING_UNCLOSED", fname, "Unclosed docstring delimiter in feature file."))
    if feature_count != 1:
        findings.append(Finding("GHERKIN_FEATURE_COUNT", fname, f"Expected exactly 1 'Feature:' block per file; found {feature_count}."))

    seen_titles: set[str] = set()
    seen_step_signatures: dict[tuple[str, ...], str] = {}
    expanded_cases = 0
    dim_counts = {
        "happy": 0,
        "bad": 0,
        "edge": 0,
        "recovery": 0,
        "scale": 0,
        "security_or_isolation": 0,
    }
    uc_scenario_hits: dict[str, int] = {uc: 0 for uc in uc_ids}
    inv_hits: dict[str, int] = {inv: 0 for inv in (contract["invs"] if contract else [])}

    for sc in scenarios:
        norm_title = re.sub(r"\s+", " ", sc.title.lower()).strip()
        if norm_title in seen_titles:
            findings.append(Finding("GHERKIN_DUPLICATE_TITLE", fname, f"Duplicate scenario title: '{sc.title}'.", sc.line))
        seen_titles.add(norm_title)

        # Anti-padding check: block copy-paste identical step bodies under renamed titles
        sig = tuple(re.sub(r"\s+", " ", body.lower()).strip() for _, _, body in sc.steps)
        if sig and sig in seen_step_signatures:
            findings.append(
                Finding(
                    "GHERKIN_STEP_DUPLICATE",
                    fname,
                    f"Scenario '{sc.title}' duplicates step body of '{seen_step_signatures[sig]}' (anti-padding rule).",
                    sc.line,
                )
            )
        elif sig:
            seen_step_signatures[sig] = sc.title

        if sc.kind == "Scenario Outline":
            if sc.examples_row_count == 0:
                findings.append(Finding("GHERKIN_OUTLINE_NO_EXAMPLES", fname, f"Scenario Outline '{sc.title}' has no Examples rows.", sc.line))
            expanded_cases += max(sc.examples_row_count, 0)
            used_placeholders: set[str] = set()
            for _, _, body in sc.steps:
                for ph in re.findall(r"<([A-Za-z0-9_.-]+)>", body):
                    used_placeholders.add(ph)
            for ph in re.findall(r"<([A-Za-z0-9_.-]+)>", sc.title):
                used_placeholders.add(ph)
            if not used_placeholders:
                findings.append(Finding("GHERKIN_OUTLINE_NO_PLACEHOLDER", fname, f"Scenario Outline '{sc.title}' uses no <placeholder>.", sc.line))
            for hdr_line, hdrs in sc.examples_headers:
                missing = used_placeholders - set(hdrs)
                if missing:
                    findings.append(Finding("GHERKIN_PLACEHOLDER_MISSING", fname, f"Scenario Outline '{sc.title}' placeholder(s) missing from Examples header: {', '.join(sorted(missing))}.", hdr_line))
        else:
            expanded_cases += 1

        has_given = background_has_given
        has_when = False
        has_then = False
        then_assertions = 0
        current_phase = ""

        for lno, kw, body in sc.steps:
            if kw in ("Given", "When", "Then"):
                current_phase = kw
            if current_phase == "Given":
                has_given = True
            elif current_phase == "When":
                has_when = True
            elif current_phase == "Then":
                has_then = True
                then_assertions += 1
                m_vague = VAGUE_THEN_RE.search(body)
                if m_vague:
                    findings.append(Finding("GHERKIN_VAGUE_THEN", fname, f"Unresolved/vague Then assertion ('{m_vague.group(0)}'): {body[:80]}", lno))
                m_amb = AMBIGUOUS_THEN_OR_RE.search(body)
                if m_amb:
                    findings.append(
                        Finding(
                            "GHERKIN_OR_AMBIGUITY",
                            fname,
                            f"Ambiguous 'or' disjunction in Then assertion ('{m_amb.group(0)}'); commit to one behavior or split into Scenario Outline Examples.",
                            lno,
                        )
                    )
            m_ui = UI_STEP_LEAK_RE.search(body)
            if m_ui:
                findings.append(Finding("GHERKIN_UI_COUPLED", fname, f"Low-level UI coupling ('{m_ui.group(0)}') in step; describe observable behavior instead.", lno))

        if not has_given:
            findings.append(Finding("GHERKIN_MISSING_GIVEN", fname, f"Scenario '{sc.title}' has no Given precondition.", sc.line))
        if not has_when:
            findings.append(Finding("GHERKIN_MISSING_WHEN", fname, f"Scenario '{sc.title}' has no When action/event.", sc.line))
        if not has_then:
            findings.append(Finding("GHERKIN_MISSING_THEN", fname, f"Scenario '{sc.title}' has no Then observable assertion.", sc.line))

        lower_tags = {t.lower() for t in sc.tags}
        if "@happy" in lower_tags:
            dim_counts["happy"] += 1
        if "@bad" in lower_tags:
            dim_counts["bad"] += 1
            if then_assertions < 2:
                findings.append(Finding("BAD_ASSERTION_THIN", fname, f"@bad scenario '{sc.title}' has only {then_assertions} Then assertion; must assert BOTH visible refusal/error AND preserved state invariant (>= 2 assertions).", sc.line))
        if "@edge" in lower_tags:
            dim_counts["edge"] += 1
        if "@recovery" in lower_tags:
            dim_counts["recovery"] += 1
        if "@scale" in lower_tags:
            dim_counts["scale"] += 1
        if "@security" in lower_tags or "@isolation" in lower_tags:
            dim_counts["security_or_isolation"] += 1

        for tag in sc.tags:
            m_uc = re.match(r"^@(UC-\d+)$", tag)
            if m_uc:
                uc = m_uc.group(1)
                if uc not in uc_scenario_hits:
                    findings.append(Finding("UNKNOWN_UC_TAG", fname, f"Tag '@{uc}' on '{sc.title}' is not defined in use-cases.md.", sc.line))
                else:
                    uc_scenario_hits[uc] += 1
            m_inv = re.match(r"^@(INV-\d+)$", tag)
            if m_inv and contract is not None:
                inv = m_inv.group(1)
                if inv not in inv_hits:
                    findings.append(Finding("UNKNOWN_INV_TAG", fname, f"Tag '@{inv}' on '{sc.title}' is not defined in {contract['vector']}/CONTRACT.md.", sc.line))
                else:
                    inv_hits[inv] += 1

    if len(scenarios) < MIN_SCENARIO_BLOCKS:
        findings.append(Finding("SCENARIO_BLOCKS_LOW", fname, f"Found {len(scenarios)} distinct Scenario/Outline block(s); minimum is {MIN_SCENARIO_BLOCKS}."))
    if expanded_cases < MIN_EXPANDED_CASES:
        findings.append(Finding("SCENARIO_VOLUME_LOW", fname, f"Found {expanded_cases} expanded test case(s); minimum is {MIN_EXPANDED_CASES}."))
    if dim_counts["happy"] < MIN_HAPPY:
        findings.append(Finding("DIM_HAPPY_LOW", fname, f"Found {dim_counts['happy']} @happy scenario(s); minimum is {MIN_HAPPY}."))
    if dim_counts["bad"] < MIN_BAD:
        findings.append(Finding("DIM_BAD_LOW", fname, f"Found {dim_counts['bad']} @bad scenario(s); minimum is {MIN_BAD}."))
    if dim_counts["bad"] < 2 * dim_counts["happy"]:
        findings.append(Finding("DIM_BAD_RATIO", fname, f"@bad scenarios ({dim_counts['bad']}) must be at least 2x @happy scenarios ({dim_counts['happy']}; need >= {2 * dim_counts['happy']})."))
    if dim_counts["edge"] < MIN_EDGE:
        findings.append(Finding("DIM_EDGE_LOW", fname, f"Found {dim_counts['edge']} @edge scenario(s); minimum is {MIN_EDGE}."))
    if dim_counts["recovery"] < MIN_RECOVERY:
        findings.append(Finding("DIM_RECOVERY_LOW", fname, f"Found {dim_counts['recovery']} @recovery scenario(s); minimum is {MIN_RECOVERY}."))
    if dim_counts["scale"] < MIN_SCALE:
        findings.append(Finding("DIM_SCALE_LOW", fname, f"Found {dim_counts['scale']} @scale scenario(s); minimum is {MIN_SCALE}."))
    if dim_counts["security_or_isolation"] < MIN_SECURITY_OR_ISOLATION:
        findings.append(Finding("DIM_SECURITY_LOW", fname, f"Found {dim_counts['security_or_isolation']} @security/@isolation scenario(s); minimum is {MIN_SECURITY_OR_ISOLATION}."))

    for uc, count in uc_scenario_hits.items():
        if count < MIN_SCENARIOS_PER_UC:
            findings.append(Finding("UNTRACED_UC", fname, f"Use case '{uc}' has only {count} tagged scenario(s) (@{uc}); minimum is {MIN_SCENARIOS_PER_UC}."))

    if contract is not None:
        for inv, count in inv_hits.items():
            if count < 1:
                findings.append(Finding("INV_UNCOVERED", fname, f"Vector invariant '{inv}' from {contract['vector']}/CONTRACT.md has 0 tagged scenarios (@{inv}) in scenarios.feature."))

    return (
        {
            "scenario_blocks": len(scenarios),
            "expanded_cases": expanded_cases,
            "dimensions": dim_counts,
            "uc_coverage": uc_scenario_hits,
            "inv_coverage": inv_hits,
        },
        all_scenario_tags,
    )


def validate_yaml_specs(
    bundle_dir: Path,
    vector: str,
    contract: dict | None,
    local_scenario_tags: set[str],
    repo_root: Path,
    findings: list[Finding],
) -> dict:
    valid_lenses, mandatory_base, mandatory_bindings, binding_schemas = load_lenses_registry(repo_root)
    generic_tags = load_generic_failure_tags(repo_root)
    general_ids = load_general_yaml_ids(repo_root)

    base_yname = f"base_{vector}.yaml"
    qol_yname = f"qol_{vector}.yaml"
    expected_yaml_files = (base_yname, qol_yname)
    loaded: dict[str, dict] = {}
    local_ids: dict[str, set[str]] = {}

    for yname in expected_yaml_files:
        ypath = bundle_dir / yname
        if not ypath.is_file():
            findings.append(Finding("MISSING_YAML_SPEC", yname, f"Required YAML capability spec '{yname}' is missing."))
            continue
        raw = ypath.read_text(encoding="utf-8")
        if not raw.strip():
            findings.append(Finding("EMPTY_FILE", yname, f"YAML spec '{yname}' is empty."))
            continue
        scan_common(ypath, raw, findings, is_competitors=False)
        try:
            doc = yaml.safe_load(raw)
        except yaml.YAMLError as exc:
            findings.append(Finding("YAML_SYNTAX", yname, f"Invalid YAML syntax: {exc}"))
            continue
        if not isinstance(doc, dict):
            findings.append(Finding("YAML_SCHEMA", yname, "Root YAML document must be a mapping."))
            continue
        loaded[yname] = doc
        caps = doc.get("capabilities")
        if not isinstance(caps, list) or not caps:
            findings.append(Finding("YAML_CAPABILITIES_EMPTY", yname, "Missing or empty 'capabilities' list."))
            local_ids[yname] = set()
            continue
        seen: set[str] = set()
        for cap in caps:
            if isinstance(cap, dict) and "id" in cap:
                cid = str(cap["id"])
                if cid in seen:
                    findings.append(Finding("YAML_DUPLICATE_ID", yname, f"Duplicate capability id '{cid}'."))
                seen.add(cid)
        local_ids[yname] = seen

    valid_contract_caps = set(contract["caps"]) if contract else set()
    counts: dict[str, int] = {}
    role_counts: dict[str, int] = {}

    for yname, doc in loaded.items():
        ext = doc.get("extends")
        if not ext or not isinstance(ext, str):
            findings.append(Finding("YAML_EXTENDS_MISSING", yname, "Missing 'extends: common/general_<vector>_{base,qol}.yaml' reference."))
        else:
            ext_path = repo_root / "docs" / "design" / ext
            if not ext_path.is_file():
                findings.append(Finding("BROKEN_EXTENDS", yname, f"'extends' target '{ext}' not found under docs/design/."))

        caps = doc.get("capabilities") or []
        counts[yname] = len(caps)
        if yname == base_yname and len(caps) < MIN_BASE_CAPS:
            findings.append(Finding("YAML_BASE_CAPS_LOW", yname, f"Found {len(caps)} base capability item(s); minimum is {MIN_BASE_CAPS} atomic operations for 100% technology coverage."))
        if yname == qol_yname and len(caps) < MIN_QOL_CAPS:
            findings.append(Finding("YAML_QOL_CAPS_LOW", yname, f"Found {len(caps)} QoL capability item(s); minimum is {MIN_QOL_CAPS} multi-role QoL superpowers."))

        qol_local_ref_hits = 0

        for cap in caps:
            if not isinstance(cap, dict):
                findings.append(Finding("YAML_CAP_TYPE", yname, "Each entry in 'capabilities' must be a mapping."))
                continue
            cid = str(cap.get("id", "<missing>"))

            if "corner_cases" in cap:
                findings.append(Finding("YAML_PROSE_CORNER_CASES", yname, f"Capability '{cid}' uses prose 'corner_cases'; express corner cases directly via 'gherkin_refs' instead."))

            for req in ("id", "group", "title", "roles", "contract_cap", "lenses", "native_example", "output_example", "safety_limits", "gherkin_refs"):
                if not cap.get(req):
                    findings.append(Finding("YAML_FIELD_MISSING", yname, f"Capability '{cid}' missing required non-empty field '{req}'."))

            roles = cap.get("roles")
            if isinstance(roles, list):
                for r in roles:
                    rn = str(r).strip().lower()
                    role_counts[rn] = role_counts.get(rn, 0) + 1

            # Verify non-trivial native_example and structured output_example
            nex = cap.get("native_example")
            if isinstance(nex, dict):
                payload_text = " ".join(str(v) for k, v in nex.items() if k != "protocol").strip()
                if len(payload_text) < MIN_NATIVE_EXAMPLE_CHARS:
                    findings.append(Finding("YAML_NATIVE_EXAMPLE_THIN", yname, f"Capability '{cid}' native_example is too thin (< {MIN_NATIVE_EXAMPLE_CHARS} chars); provide a concrete real query/command/request."))
            elif nex is not None:
                findings.append(Finding("YAML_NATIVE_EXAMPLE_THIN", yname, f"Capability '{cid}' native_example must be a structured mapping (e.g. {{protocol, query/call}})."))

            oex = cap.get("output_example")
            if isinstance(oex, dict):
                if len(oex.keys()) < 2:
                    findings.append(Finding("YAML_OUTPUT_EXAMPLE_THIN", yname, f"Capability '{cid}' output_example must have >= 2 structured fields (including meta)."))
            elif isinstance(oex, list):
                if not oex or not isinstance(oex[0], dict):
                    findings.append(Finding("YAML_OUTPUT_EXAMPLE_THIN", yname, f"Capability '{cid}' output_example list must contain structured record mappings."))
            elif oex is not None:
                findings.append(Finding("YAML_OUTPUT_EXAMPLE_THIN", yname, f"Capability '{cid}' output_example must be a structured mapping or list of mappings."))

            check_hash_hygiene(oex, yname, cid, findings)

            ccap = str(cap.get("contract_cap", ""))
            if valid_contract_caps and ccap and ccap not in valid_contract_caps:
                findings.append(Finding("YAML_UNKNOWN_CAP", yname, f"Capability '{cid}' references unknown contract_cap '{ccap}'."))

            lenses = cap.get("lenses") or []
            if isinstance(lenses, list):
                for l in lenses:
                    if l not in valid_lenses:
                        findings.append(Finding("UNKNOWN_LENS", yname, f"Capability '{cid}' references unknown lens '{l}' (not in docs/design/lenses.yaml)."))
                if vector in ("inspector", "language-pack") and cap.get("data_kind") not in ("binary", "raw_stream"):
                    for req_lens in mandatory_base:
                        if req_lens not in lenses:
                            findings.append(Finding("MISSING_MANDATORY_LENS", yname, f"Structured {vector} capability '{cid}' must include mandatory base lens '{req_lens}'."))
                check_lens_bindings(
                    yname,
                    cid,
                    lenses,
                    oex,
                    mandatory_bindings,
                    binding_schemas,
                    findings,
                    enforce_mandatory=(vector in ("inspector", "language-pack")),
                )

            refs = cap.get("gherkin_refs") or []
            has_local_scen = False
            if isinstance(refs, list):
                for ref in refs:
                    if not isinstance(ref, str) or "#" not in ref:
                        findings.append(Finding("BROKEN_GHERKIN_REF", yname, f"Capability '{cid}' has malformed reference '{ref}' (expected '<target>#<id>')."))
                        continue
                    target, frag = ref.split("#", 1)
                    if target == "common/generic-failures.feature":
                        if frag not in generic_tags:
                            findings.append(Finding("BROKEN_GHERKIN_REF", yname, f"Capability '{cid}' references unknown generic scenario '{ref}'."))
                    elif target == "scenarios.feature":
                        has_local_scen = True
                        if frag not in local_scenario_tags:
                            findings.append(Finding("BROKEN_GHERKIN_REF", yname, f"Capability '{cid}' references unknown local scenario tag '@{frag}' in scenarios.feature."))
                    elif target == "self":
                        if frag not in local_ids.get(yname, set()):
                            findings.append(Finding("BROKEN_GHERKIN_REF", yname, f"Capability '{cid}' has broken self reference '{ref}'."))
                    elif target in local_ids:
                        if frag not in local_ids[target]:
                            findings.append(Finding("BROKEN_GHERKIN_REF", yname, f"Capability '{cid}' has broken sibling YAML reference '{ref}'."))
                    elif target in general_ids:
                        if frag not in general_ids[target]:
                            findings.append(Finding("BROKEN_GHERKIN_REF", yname, f"Capability '{cid}' has broken general YAML reference '{ref}'."))
                    else:
                        findings.append(Finding("BROKEN_GHERKIN_REF", yname, f"Capability '{cid}' references unknown target '{target}' in '{ref}'."))
            if has_local_scen:
                qol_local_ref_hits += 1

        if yname == qol_yname and caps:
            ratio = qol_local_ref_hits / len(caps)
            if ratio < MIN_QOL_LOCAL_GHERKIN_RATIO:
                findings.append(
                    Finding(
                        "YAML_QOL_DOMAIN_GHERKIN_LOW",
                        yname,
                        f"Only {qol_local_ref_hits}/{len(caps)} QoL items reference local scenarios.feature tags; minimum ratio is {int(MIN_QOL_LOCAL_GHERKIN_RATIO * 100)}%.",
                    )
                )

    # Check for silent TLS downgrade (e.g., base uses *-https-* while qol drops to *-http-*)
    if base_yname in loaded and qol_yname in loaded:
        base_https_prefixes: set[str] = set()
        for cap in loaded[base_yname].get("capabilities") or []:
            if isinstance(cap, dict) and isinstance(cap.get("native_example"), dict):
                prot = str(cap["native_example"].get("protocol") or "").lower()
                if "-https-" in prot:
                    base_https_prefixes.add(prot.split("-https-", 1)[0])
        for cap in loaded[qol_yname].get("capabilities") or []:
            if isinstance(cap, dict) and isinstance(cap.get("native_example"), dict):
                prot = str(cap["native_example"].get("protocol") or "").lower()
                if "-http-" in prot:
                    pref = prot.split("-http-", 1)[0]
                    if pref in base_https_prefixes:
                        findings.append(
                            Finding(
                                "PROTOCOL_TRANSPORT_DRIFT",
                                qol_yname,
                                f"Capability '{cap.get('id')}' downgrades protocol to '{prot}' while {base_yname} uses '{pref}-https-*'.",
                            )
                        )

    # Role balance check across base + qol
    if loaded:
        if len(role_counts) < MIN_DISTINCT_ROLES:
            findings.append(Finding("YAML_ROLE_BALANCE", base_yname, f"Only {len(role_counts)} distinct role(s) covered ({sorted(role_counts)}); minimum is {MIN_DISTINCT_ROLES}."))
        if role_counts.get("developer", 0) < MIN_DEVELOPER_CAPS:
            findings.append(Finding("YAML_ROLE_BALANCE", base_yname, f"Role 'developer' covered in only {role_counts.get('developer', 0)} capability(ies); minimum is {MIN_DEVELOPER_CAPS} (do not neglect primary daily users)."))
        if role_counts.get("analyst", 0) < MIN_ANALYST_CAPS:
            findings.append(Finding("YAML_ROLE_BALANCE", base_yname, f"Role 'analyst' covered in only {role_counts.get('analyst', 0)} capability(ies); minimum is {MIN_ANALYST_CAPS} (do not neglect daily analytical users)."))

    return counts


def validate_general_layer(repo_root: Path) -> dict:
    findings: list[Finding] = []
    valid_lenses, mandatory_base, mandatory_bindings, binding_schemas = load_lenses_registry(repo_root)
    generic_tags = load_generic_failure_tags(repo_root)
    common_dir = repo_root / "docs" / "design" / "common"
    general_files = sorted(common_dir.glob("general_*.yaml"))
    if len(general_files) < 8:
        findings.append(Finding("GENERAL_MISSING", "docs/design/common", f"Expected 8 general_*_{{base,qol}}.yaml files; found {len(general_files)}."))

    general_ids = load_general_yaml_ids(repo_root)
    ui_leak = re.compile(r"\b(?:breadcrumbs?|viewport)\b", re.IGNORECASE)
    counts: dict[str, int] = {}

    for p in general_files:
        raw = p.read_text(encoding="utf-8")
        scan_common(p, raw, findings, is_competitors=False)
        m_ui = ui_leak.search(raw)
        if m_ui:
            findings.append(Finding("GENERAL_UI_LEAK", p.name, f"Editor/UI term '{m_ui.group(0)}' found in general abstraction spec."))
        doc = yaml.safe_load(raw) or {}
        caps = doc.get("capabilities") or []
        counts[p.name] = len(caps)
        is_inspector = doc.get("vector") == "inspector"
        for cap in caps:
            cid = str(cap.get("id", "<missing>"))
            for req in ("id", "group", "title", "contract_cap", "lenses", "native_example", "output_example", "safety_limits", "gherkin_refs"):
                if not cap.get(req):
                    findings.append(Finding("YAML_FIELD_MISSING", p.name, f"Capability '{cid}' missing '{req}'."))
            for l in cap.get("lenses") or []:
                if l not in valid_lenses:
                    findings.append(Finding("UNKNOWN_LENS", p.name, f"Capability '{cid}' unknown lens '{l}'."))
            if is_inspector and cap.get("data_kind") not in ("binary", "raw_stream"):
                for req_lens in mandatory_base:
                    if req_lens not in (cap.get("lenses") or []):
                        findings.append(Finding("MISSING_MANDATORY_LENS", p.name, f"General Inspector '{cid}' missing '{req_lens}'."))
            check_lens_bindings(
                p.name,
                cid,
                cap.get("lenses") or [],
                cap.get("output_example"),
                mandatory_bindings,
                binding_schemas,
                findings,
                enforce_mandatory=False,
            )
            check_hash_hygiene(cap.get("output_example"), p.name, cid, findings)
            for ref in cap.get("gherkin_refs") or []:
                if "#" not in ref:
                    findings.append(Finding("BROKEN_GHERKIN_REF", p.name, f"Malformed ref '{ref}' in '{cid}'."))
                    continue
                target, frag = ref.split("#", 1)
                if target == "common/generic-failures.feature":
                    if frag not in generic_tags:
                        findings.append(Finding("BROKEN_GHERKIN_REF", p.name, f"Unknown generic tag '{ref}' in '{cid}'."))
                elif target == "self":
                    if frag not in general_ids.get(p.name, set()):
                        findings.append(Finding("BROKEN_GHERKIN_REF", p.name, f"Broken self ref '{ref}' in '{cid}'."))
                elif target in general_ids:
                    if frag not in general_ids[target]:
                        findings.append(Finding("BROKEN_GHERKIN_REF", p.name, f"Broken sibling ref '{ref}' in '{cid}'."))
                else:
                    findings.append(Finding("BROKEN_GHERKIN_REF", p.name, f"Unknown ref target '{ref}' in '{cid}'."))

    return {"ok": len(findings) == 0, "files": counts, "lenses": len(valid_lenses), "generic_tags": len(generic_tags), "findings": [f.to_dict() for f in findings]}


def validate_bundle(bundle_dir: Path, repo_root: Path, *, allow_preview: bool = False) -> dict:
    findings: list[Finding] = []
    if not bundle_dir.exists() or not bundle_dir.is_dir():
        return {
            "ok": False,
            "bundle": str(bundle_dir),
            "error": f"Bundle directory does not exist: {bundle_dir}",
            "findings": [Finding("MISSING_DIR", str(bundle_dir), "Directory not found.").to_dict()],
        }

    texts: dict[str, str] = {}
    for fname in REQUIRED_MD_FILES:
        fpath = bundle_dir / fname
        if not fpath.exists():
            findings.append(Finding("MISSING_FILE", fname, f"Required artifact '{fname}' is missing."))
        else:
            content = fpath.read_text(encoding="utf-8")
            if not content.strip():
                findings.append(Finding("EMPTY_FILE", fname, f"Required artifact '{fname}' is empty."))
            else:
                texts[fname] = content

    vector: str | None = None
    contract: dict | None = None
    uc_ids: list[str] = []
    comp_count = 0
    gherkin_stats: dict = {}
    local_scenario_tags: set[str] = set()
    yaml_counts: dict[str, int] = {}

    if "use-cases.md" in texts:
        p = bundle_dir / "use-cases.md"
        scan_common(p, texts["use-cases.md"], findings, is_competitors=False)
        vector, contract, uc_ids = check_use_cases(p, texts["use-cases.md"], repo_root, findings, allow_preview=allow_preview)

    if "competitors.md" in texts:
        p = bundle_dir / "competitors.md"
        scan_common(p, texts["competitors.md"], findings, is_competitors=True)
        comp_count = check_competitors(p, texts["competitors.md"], findings)

    if "scenarios.feature" in texts:
        p = bundle_dir / "scenarios.feature"
        scan_common(p, texts["scenarios.feature"], findings, is_competitors=False)
        gherkin_stats, local_scenario_tags = parse_and_check_gherkin(p, texts["scenarios.feature"], uc_ids, contract, findings)

    if vector is not None:
        yaml_counts = validate_yaml_specs(bundle_dir, vector, contract, local_scenario_tags, repo_root, findings)

    return {
        "ok": len(findings) == 0,
        "bundle": str(bundle_dir),
        "vector": vector,
        "summary": {
            "use_cases": len(uc_ids),
            "competitors": comp_count,
            "yaml_capabilities": yaml_counts,
            **gherkin_stats,
        },
        "findings": [f.to_dict() for f in findings],
    }


def check_backlog_sync(repo_root: Path) -> list[str]:
    errors: list[str] = []
    domains_dir = repo_root / "docs" / "design" / "domains"
    backlog_dir = repo_root / "docs" / "design" / "backlog"
    if not domains_dir.is_dir() or not backlog_dir.is_dir():
        return errors
    for tech_dir in sorted(p for p in domains_dir.iterdir() if p.is_dir()):
        for yfile in tech_dir.glob("*.yaml"):
            stale_stub = backlog_dir / tech_dir.name / yfile.name
            if stale_stub.exists():
                errors.append(
                    f"Completed spec '{yfile.relative_to(repo_root)}' still has an open backlog stub at '{stale_stub.relative_to(repo_root)}'. Delete the closed stub."
                )
    return errors


def run_self_test(repo_root: Path) -> int:
    gen_res = validate_general_layer(repo_root)
    if not gen_res["ok"]:
        print("SELF-TEST FAIL: General layer failed validation:", file=sys.stderr)
        for f in gen_res["findings"]:
            print(f"  - [{f['code']}] {f['file']}: {f['message']}", file=sys.stderr)
        return 2
    print(f"  [PASS] general layer passed -> {len(gen_res['files'])} files, {gen_res['lenses']} lenses, {gen_res['generic_tags']} @GEN tags")

    backlog_errs = check_backlog_sync(repo_root)
    if backlog_errs:
        print("SELF-TEST FAIL: Backlog sync errors:", file=sys.stderr)
        for e in backlog_errs:
            print(f"  - {e}", file=sys.stderr)
        return 2
    print("  [PASS] backlog sync clean (0 stale stubs for completed domains)")

    golden = repo_root / "docs" / "design" / "domains" / "postgresql"
    if not golden.is_dir():
        print(f"SELF-TEST ERROR: Golden bundle not found at {golden}", file=sys.stderr)
        return 1

    golden_res = validate_bundle(golden, repo_root)
    if not golden_res["ok"]:
        print("SELF-TEST FAIL: Golden postgresql bundle failed validation:", file=sys.stderr)
        for f in golden_res["findings"]:
            print(f"  - [{f['code']}] {f['file']}: {f['message']}", file=sys.stderr)
        return 2

    golden_clj = repo_root / "docs" / "design" / "domains" / "clojure"
    if golden_clj.is_dir():
        clj_res = validate_bundle(golden_clj, repo_root)
        if not clj_res["ok"]:
            print("SELF-TEST FAIL: Golden clojure language-pack bundle failed validation:", file=sys.stderr)
            for f in clj_res["findings"]:
                print(f"  - [{f['code']}] {f['file']}: {f['message']}", file=sys.stderr)
            return 2
        print(f"  [PASS] golden clojure language-pack bundle passed -> {clj_res['summary']}")

    all_bundle_files = ("base_inspector.yaml", "qol_inspector.yaml", *REQUIRED_MD_FILES)
    golden_files = {name: (golden / name).read_text(encoding="utf-8") for name in all_bundle_files}

    def mutate_case(name: str, mutator, expected_codes: Iterable[str]) -> bool:
        with tempfile.TemporaryDirectory() as tmp:
            td = Path(tmp)
            for fn, content in golden_files.items():
                (td / fn).write_text(content, encoding="utf-8")
            mutator(td)
            res = validate_bundle(td, repo_root)
            codes = {f["code"] for f in res["findings"]}
            expected = set(expected_codes)
            if res["ok"] or not (codes & expected):
                print(
                    f"SELF-TEST FAIL ({name}): expected code in {sorted(expected)}, got ok={res['ok']} codes={sorted(codes)}",
                    file=sys.stderr,
                )
                return False
            print(f"  [PASS] planted defect '{name}' caught -> {sorted(codes & expected)}")
            return True

    print(f"  [PASS] golden postgresql bundle passed -> {golden_res['summary']}")

    def trim_base_to_two(d: Path) -> None:
        doc = yaml.safe_load(golden_files["base_inspector.yaml"])
        doc["capabilities"] = doc["capabilities"][:2]
        (d / "base_inspector.yaml").write_text(yaml.safe_dump(doc, sort_keys=False), encoding="utf-8")

    def drop_dev_analyst_roles(d: Path) -> None:
        for fn in ("base_inspector.yaml", "qol_inspector.yaml"):
            text = re.sub(r"\b(?:developer|analyst)\b", "dba", golden_files[fn])
            (d / fn).write_text(text, encoding="utf-8")

    def thin_native_ex(d: Path) -> None:
        doc = yaml.safe_load(golden_files["base_inspector.yaml"])
        doc["capabilities"][0]["native_example"] = {"protocol": "sql-ro", "query": "SELECT 1"}
        (d / "base_inspector.yaml").write_text(yaml.safe_dump(doc, sort_keys=False), encoding="utf-8")

    checks = [
        ("missing_base_yaml", lambda d: (d / "base_inspector.yaml").unlink(), {"MISSING_YAML_SPEC"}),
        ("too_few_base_caps", trim_base_to_two, {"YAML_BASE_CAPS_LOW"}),
        ("missing_dev_analyst_roles", drop_dev_analyst_roles, {"YAML_ROLE_BALANCE"}),
        ("thin_native_example", thin_native_ex, {"YAML_NATIVE_EXAMPLE_THIN"}),
        (
            "unknown_lens_ref",
            lambda d: (d / "base_inspector.yaml").write_text(
                golden_files["base_inspector.yaml"].replace("[json, yaml, card]", "[json, yaml, hologram3d]", 1),
                encoding="utf-8",
            ),
            {"UNKNOWN_LENS"},
        ),
        (
            "missing_mandatory_yaml_lens",
            lambda d: (d / "base_inspector.yaml").write_text(
                golden_files["base_inspector.yaml"].replace("[json, yaml, card]", "[json, card]", 1),
                encoding="utf-8",
            ),
            {"MISSING_MANDATORY_LENS"},
        ),
        (
            "broken_local_gherkin_ref",
            lambda d: (d / "base_inspector.yaml").write_text(
                golden_files["base_inspector.yaml"].replace("scenarios.feature#PG-CONN-01", "scenarios.feature#PG-DOES-NOT-EXIST", 1),
                encoding="utf-8",
            ),
            {"BROKEN_GHERKIN_REF"},
        ),
        (
            "broken_self_ref",
            lambda d: (d / "base_inspector.yaml").write_text(
                golden_files["base_inspector.yaml"].replace("self#1.1", "self#99.9", 1),
                encoding="utf-8",
            ),
            {"BROKEN_GHERKIN_REF"},
        ),
        (
            "broken_extends",
            lambda d: (d / "base_inspector.yaml").write_text(
                golden_files["base_inspector.yaml"].replace("common/general_inspector_base.yaml", "common/nonexistent.yaml", 1),
                encoding="utf-8",
            ),
            {"BROKEN_EXTENDS"},
        ),
        (
            "prose_corner_cases_rejected",
            lambda d: (d / "base_inspector.yaml").write_text(
                golden_files["base_inspector.yaml"].replace("    safety_limits:", "    corner_cases:\n      - prose\n    safety_limits:", 1),
                encoding="utf-8",
            ),
            {"YAML_PROSE_CORNER_CASES"},
        ),
        ("missing_competitors_file", lambda d: (d / "competitors.md").unlink(), {"MISSING_FILE"}),
        (
            "tech_leak_elisp",
            lambda d: (d / "use-cases.md").write_text(
                golden_files["use-cases.md"] + "\nImplemented via Elisp defun and gap-buffer.\n", encoding="utf-8"
            ),
            {"TECH_AGNOSTIC"},
        ),
        (
            "vague_dod_weasel",
            lambda d: (d / "use-cases.md").write_text(
                golden_files["use-cases.md"].replace("- [ ] ", "- [ ] Works cleanly and fast; ", 1),
                encoding="utf-8",
            ),
            {"VAGUE_DOD"},
        ),
        (
            "unmapped_cap_slot",
            lambda d: (d / "use-cases.md").write_text(
                golden_files["use-cases.md"].replace("CAP-01", "CAP-NONE"), encoding="utf-8"
            ),
            {"CAP_UNMAPPED"},
        ),
        (
            "uncovered_contract_inv",
            lambda d: (d / "scenarios.feature").write_text(
                golden_files["scenarios.feature"].replace("@INV-01", "@OTHER"), encoding="utf-8"
            ),
            {"INV_UNCOVERED"},
        ),
        (
            "preview_wave2_blocked",
            lambda d: (d / "use-cases.md").write_text(
                golden_files["use-cases.md"].replace("**Vector:** `inspector`", "**Vector:** `ai-native`", 1),
                encoding="utf-8",
            ),
            {"VECTOR_NOT_ACTIVE"},
        ),
        (
            "thin_bad_assertion",
            lambda d: (d / "scenarios.feature").write_text(
                golden_files["scenarios.feature"]
                + "\n  @bad @UC-01\n  Scenario: Single-assertion bad path\n    Given a read-only PostgreSQL session is open\n    When the user attempts an unauthorized write\n    Then an error message is shown\n",
                encoding="utf-8",
            ),
            {"BAD_ASSERTION_THIN"},
        ),
        (
            "duplicate_padded_scenario",
            lambda d: (d / "scenarios.feature").write_text(
                golden_files["scenarios.feature"]
                + "\n  @bad @UC-01\n  Scenario: Renamed copy-paste padding\n    Given the credential vault for \"prod-orders\" is locked\n    When the user opens the \"prod-orders\" PostgreSQL Inspector\n    Then the Inspector refuses to open a network socket and reports \"vault_secret_unavailable\"\n    And zero plaintext secrets appear in logs, error notices, or workspace history\n",
                encoding="utf-8",
            ),
            {"GHERKIN_STEP_DUPLICATE"},
        ),
        (
            "unresolved_domain_gap_blocked",
            lambda d: (d / "use-cases.md").write_text(
                golden_files["use-cases.md"] + "\n- `[GAP-99]` Unanswered domain question offloaded to maintainer.\n",
                encoding="utf-8",
            ),
            {"UNRESOLVED_DOMAIN_GAP"},
        ),
        (
            "bad_ratio_under_2x",
            lambda d: (d / "scenarios.feature").write_text(
                golden_files["scenarios.feature"].replace("@bad ", "@happy ", 10),
                encoding="utf-8",
            ),
            {"DIM_BAD_RATIO"},
        ),
        (
            "cyrillic_leak",
            lambda d: (d / "competitors.md").write_text(
                golden_files["competitors.md"] + "\n<!-- заметка -->\n",
                encoding="utf-8",
            ),
            {"ENGLISH_ONLY"},
        ),
        (
            "missing_mandatory_lens_binding",
            lambda d: (d / "qol_inspector.yaml").write_text(
                golden_files["qol_inspector.yaml"].replace('          pie: { slices_path: "stats.status.top_k" }\n', "", 1),
                encoding="utf-8",
            ),
            {"LENS_BINDING_MISSING"},
        ),
        (
            "broken_lens_binding_path",
            lambda d: (d / "qol_inspector.yaml").write_text(
                golden_files["qol_inspector.yaml"].replace("stats.total_amount.histogram", "stats.nonexistent.histogram", 1),
                encoding="utf-8",
            ),
            {"LENS_BINDING_PATH_BROKEN"},
        ),
        (
            "invalid_graph_binding_missing_edges",
            lambda d: (d / "qol_inspector.yaml").write_text(
                golden_files["qol_inspector.yaml"].replace("graph: { nodes_path: \"nodes\", edges_path: \"edges\" }", "graph: { nodes_path: \"nodes\" }", 1),
                encoding="utf-8",
            ),
            {"LENS_BINDING_CONTRACT_INVALID"},
        ),
        (
            "gherkin_then_or_ambiguity",
            lambda d: (d / "scenarios.feature").write_text(
                golden_files["scenarios.feature"]
                + "\n  @bad @UC-01\n  Scenario: Ambiguous or behavior\n    Given a read-only PostgreSQL session is open\n    When the user submits an oversized query\n    Then the Inspector reports \"limit_exceeded\" or splitting into chunks\n    And prior cached samples remain intact\n",
                encoding="utf-8",
            ),
            {"GHERKIN_OR_AMBIGUITY"},
        ),
        (
            "truncated_sha256_hash",
            lambda d: (d / "base_inspector.yaml").write_text(
                golden_files["base_inspector.yaml"].replace('user_mapping_secret: "<redacted>"', 'user_mapping_secret: "<redacted>", sha256: "8c11a2"', 1),
                encoding="utf-8",
            ),
            {"FAKE_HASH_EXAMPLE"},
        ),
        (
            "protocol_https_to_http_drift",
            lambda d: (
                (d / "base_inspector.yaml").write_text(
                    golden_files["base_inspector.yaml"].replace("protocol: sql-ro", "protocol: pg-https-ro", 1),
                    encoding="utf-8",
                ),
                (d / "qol_inspector.yaml").write_text(
                    golden_files["qol_inspector.yaml"].replace("protocol: sql-ro", "protocol: pg-http-ro", 1),
                    encoding="utf-8",
                ),
            ),
            {"PROTOCOL_TRANSPORT_DRIFT"},
        ),
        (
            "missing_flamegraph_lens_binding",
            lambda d: (d / "qol_inspector.yaml").write_text(
                golden_files["qol_inspector.yaml"].replace("[json, yaml, graph, table]", "[json, yaml, graph, table, flamegraph]", 1),
                encoding="utf-8",
            ),
            {"LENS_BINDING_MISSING"},
        ),
    ]

    all_ok = all(mutate_case(n, fn, exp) for n, fn, exp in checks)
    if not all_ok:
        return 2
    print(f"SELF-TEST PASS: general layer ({len(gen_res['files'])} files) + golden postgresql/clojure + {len(checks)}/{len(checks)} planted defects verified.")
    return 0


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description="Relentless validator for Bloodmacs Track A analytical design bundles.")
    parser.add_argument("bundle", nargs="?", help="Path to domain bundle directory (e.g., docs/design/domains/postgresql)")
    parser.add_argument("--json", action="store_true", help="Print machine-readable JSON output")
    parser.add_argument("--check-general", action="store_true", help="Validate all docs/design/common/general_*.yaml files")
    parser.add_argument("--check-all-domains", action="store_true", help="Validate every domain directory under docs/design/domains/* and backlog sync")
    parser.add_argument("--allow-preview", action="store_true", help="Allow validating bundles targeting Preview (Wave 2) vectors")
    parser.add_argument("--self-test", action="store_true", help="Run calibration against general specs, golden postgresql bundle, and 21 planted defects")
    args = parser.parse_args(argv)

    repo_root = Path(__file__).resolve().parents[4]

    if args.self_test:
        return run_self_test(repo_root)

    if args.check_general:
        res = validate_general_layer(repo_root)
        if args.json:
            print(json.dumps(res, indent=2))
        elif res["ok"]:
            print(f"PASS: general layer ({len(res['files'])} files, {res['lenses']} lenses, {res['generic_tags']} @GEN tags)")
        else:
            print(f"FAIL: general layer ({len(res['findings'])} violation(s))")
            for f in res["findings"]:
                print(f"  - [{f['code']}] {f['file']}: {f['message']}")
        return 0 if res["ok"] else 2

    if args.check_all_domains:
        domains_dir = repo_root / "docs" / "design" / "domains"
        dirs = sorted(p for p in domains_dir.iterdir() if p.is_dir()) if domains_dir.is_dir() else []
        if not dirs:
            print("ERROR: No domain bundles found under docs/design/domains/", file=sys.stderr)
            return 1
        all_ok = True
        for d in dirs:
            res = validate_bundle(d, repo_root, allow_preview=args.allow_preview)
            if res["ok"]:
                s = res["summary"]
                print(f"PASS: {d.relative_to(repo_root)} (yaml={s['yaml_capabilities']}, scenarios={s['scenario_blocks']}, cases={s['expanded_cases']})")
            else:
                all_ok = False
                print(f"FAIL: {d.relative_to(repo_root)} ({len(res['findings'])} violation(s))")
                for f in res["findings"]:
                    print(f"  - [{f['code']}] {f['file']}: {f['message']}")
        backlog_errs = check_backlog_sync(repo_root)
        if backlog_errs:
            all_ok = False
            for e in backlog_errs:
                print(f"FAIL [BACKLOG_SYNC]: {e}")
        return 0 if all_ok else 2

    if not args.bundle:
        parser.print_help(sys.stderr)
        return 1

    res = validate_bundle(Path(args.bundle), repo_root, allow_preview=args.allow_preview)
    if args.json:
        print(json.dumps(res, indent=2))
    else:
        if res["ok"]:
            s = res["summary"]
            print(f"PASS: {res['bundle']} (vector={res['vector']})")
            print(
                f"  yaml={s.get('yaml_capabilities', {})} use_cases={s.get('use_cases', 0)} "
                f"competitors={s.get('competitors', 0)} scenarios={s.get('scenario_blocks', 0)} "
                f"expanded_cases={s.get('expanded_cases', 0)} dims={s.get('dimensions', {})}"
            )
        else:
            print(f"FAIL: {res['bundle']} ({len(res['findings'])} violation(s))")
            for f in res["findings"]:
                loc = f":{f['line']}" if "line" in f else ""
                print(f"  - [{f['code']}] {f['file']}{loc}: {f['message']}")
    return 0 if res["ok"] else 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

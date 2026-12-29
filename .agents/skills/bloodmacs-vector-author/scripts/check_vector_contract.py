#!/usr/bin/env python3
"""Deterministic validator for Bloodmacs Vector Base Contracts (CONTRACT.md).

Exit codes:
  0 -> PASS
  2 -> CONTRACT VALIDATION FAILED
  1 -> USAGE / IO ERROR
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import tempfile
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable


VALID_STATUSES = {"active", "preview"}
MIN_CAPS = 4
MIN_INVS = 4
MIN_BOUNTIES = 4

CYRILLIC_RE = re.compile(r"[\u0400-\u04FF]")
PLACEHOLDER_RE = re.compile(r"\b(?:TBD|TODO|FIXME|WIP|XXX)\b|\[insert\b", re.IGNORECASE)

TECH_LEAK_PATTERNS = [
    (re.compile(r"\belisp\b", re.IGNORECASE), "Elisp reference"),
    (re.compile(r"\bemacs-lisp\b", re.IGNORECASE), "Emacs Lisp reference"),
    (re.compile(r"\bdefun\b", re.IGNORECASE), "Emacs DEFUN"),
    (re.compile(r"\bdefvar\b", re.IGNORECASE), "Emacs DEFVAR"),
    (re.compile(r"\binit\.el\b", re.IGNORECASE), "Emacs init.el"),
    (re.compile(r"\bminor-mode\b", re.IGNORECASE), "Emacs minor-mode"),
    (re.compile(r"\bmajor-mode\b", re.IGNORECASE), "Emacs major-mode"),
    (re.compile(r"\bgap-buffer\b", re.IGNORECASE), "gap-buffer internal"),
    (re.compile(r"\bbloodmacs\.bdmp\b", re.IGNORECASE), "Bloodmacs dump internal"),
    (re.compile(r"\bpkg/[a-z0-9_-]+\b", re.IGNORECASE), "Blood internal package path"),
    (re.compile(r"\bsubrid\b", re.IGNORECASE), "VM SubrId"),
    (re.compile(r"\bspecpdl\b", re.IGNORECASE), "VM specpdl"),
    (re.compile(r"\bneeds\s*\{", re.IGNORECASE), "Blood effect syntax"),
    (re.compile(r"\b(?:c-x|c-c\s+c-c|m-x|spc\s+s\s+s)\b", re.IGNORECASE), "Emacs/Doom key chord"),
]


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


def parse_contract_metadata(text: str) -> dict:
    def grab(field: str) -> str | None:
        m = re.search(
            rf"^\s*(?:[-*]\s*)?\*\*{field}:\*\*\s*`?([^`\n]+?)`?\s*$|^\s*{field}:\s*`?([^`\n]+?)`?\s*$",
            text,
            re.MULTILINE | re.IGNORECASE,
        )
        if not m:
            return None
        return (m.group(1) or m.group(2)).strip()

    caps = sorted(set(re.findall(r"\b(CAP-\d+)\b", text)))
    invs = sorted(set(re.findall(r"\b(INV-\d+)\b", text)))
    return {
        "vector": (grab("Vector") or "").lower(),
        "wave": grab("Wave") or "",
        "status": (grab("Status") or "").lower(),
        "reusability": grab("Reusability") or "",
        "caps": caps,
        "invs": invs,
    }


def validate_contract(path: Path, repo_root: Path | None = None) -> dict:
    findings: list[Finding] = []
    if not path.is_file():
        return {
            "ok": False,
            "file": str(path),
            "findings": [Finding("MISSING_FILE", str(path), "CONTRACT.md not found.").to_dict()],
        }

    text = path.read_text(encoding="utf-8")
    lines = text.splitlines()
    fname = str(path)

    for idx, line in enumerate(lines, start=1):
        if CYRILLIC_RE.search(line):
            findings.append(Finding("ENGLISH_ONLY", fname, "Cyrillic text found; contracts must be strictly English.", idx))
            break

    for idx, line in enumerate(lines, start=1):
        m = PLACEHOLDER_RE.search(line)
        if m:
            findings.append(Finding("NO_PLACEHOLDERS", fname, f"Unresolved placeholder '{m.group(0)}'.", idx))
        if "docs/design/proposals/" in line:
            findings.append(
                Finding(
                    "STALE_PROPOSALS_PATH",
                    fname,
                    "Stale path 'docs/design/proposals/' found; use canonical 'docs/design/domains/<slug>/'.",
                    idx,
                )
            )

    for idx, line in enumerate(lines, start=1):
        for pat, desc in TECH_LEAK_PATTERNS:
            m = pat.search(line)
            if m:
                findings.append(Finding("TECH_AGNOSTIC", fname, f"Implementation leakage ({desc}: '{m.group(0)}').", idx))

    meta = parse_contract_metadata(text)
    if not meta["vector"]:
        findings.append(Finding("HEADER_VECTOR_MISSING", fname, "Missing '**Vector:** <slug>' header."))
    if not meta["wave"]:
        findings.append(Finding("HEADER_WAVE_MISSING", fname, "Missing '**Wave:** Wave 1 | Wave 2' header."))
    if meta["status"] not in VALID_STATUSES:
        findings.append(Finding("HEADER_STATUS_INVALID", fname, f"Invalid or missing '**Status:**' ('{meta['status']}'); expected Active or Preview."))
    if not meta["reusability"]:
        findings.append(Finding("HEADER_REUSABILITY_MISSING", fname, "Missing '**Reusability:** ...' header."))

    h2s = [m.group(1).strip().lower() for m in re.finditer(r"^##\s+(.+)$", text, re.MULTILINE)]
    required_sections = [
        ("purpose / boundary", ("purpose", "abstraction", "responsibility", "boundary")),
        ("lifecycle", ("lifecycle", "flow", "execution")),
        ("capability slots", ("capability", "cap-")),
        ("hard invariants", ("invariant", "hard law")),
        ("resource floor", ("resource floor", "resource budget", "minimum resource")),
        ("out of scope / deferred", ("out of scope", "deferred", "non-goals")),
        ("domain bounty queue", ("bounty", "domain queue", "target domain", "domains in scope")),
    ]
    for label, keys in required_sections:
        if not any(any(k in h for k in keys) for h in h2s):
            findings.append(Finding("SECTION_MISSING", fname, f"Missing required '## ' section covering '{label}'."))

    # Require explicit CAP-NN definitions (bullet or heading)
    cap_defs = re.findall(r"^(?:###\s+|[-*]\s+\*\*|\|\s*`?)(CAP-\d+)\b", text, re.MULTILINE)
    unique_cap_defs = sorted(set(cap_defs))
    if len(unique_cap_defs) < MIN_CAPS:
        findings.append(Finding("CAP_COUNT_LOW", fname, f"Defined {len(unique_cap_defs)} CAP-NN slot(s); minimum is {MIN_CAPS}."))
    if len(cap_defs) != len(unique_cap_defs):
        findings.append(Finding("CAP_DUPLICATE", fname, "Duplicate CAP-NN slot definition found."))

    inv_defs = re.findall(r"^(?:###\s+|[-*]\s+\*\*|\|\s*`?)(INV-\d+)\b", text, re.MULTILINE)
    unique_inv_defs = sorted(set(inv_defs))
    if len(unique_inv_defs) < MIN_INVS:
        findings.append(Finding("INV_COUNT_LOW", fname, f"Defined {len(unique_inv_defs)} INV-NN invariant(s); minimum is {MIN_INVS}."))
    if len(inv_defs) != len(unique_inv_defs):
        findings.append(Finding("INV_DUPLICATE", fname, "Duplicate INV-NN invariant definition found."))

    # Check bounty table rows under Domain Bounty Queue
    bounty_rows = 0
    bounty_slugs: list[tuple[int, str]] = []
    in_bounty = False
    idx = 0
    while idx < len(lines):
        s = lines[idx].strip()
        if s.startswith("## "):
            in_bounty = any(k in s.lower() for k in ("bounty", "domain queue", "target domain", "domains in scope"))
            idx += 1
            continue
        if in_bounty and s.startswith("|") and idx + 1 < len(lines) and re.match(r"^\s*\|[\s:-]+\|", lines[idx + 1]):
            j = idx + 2
            while j < len(lines) and lines[j].strip().startswith("|"):
                bounty_rows += 1
                m_slug = re.match(r"^\s*\|\s*`([a-z0-9-]+)`\s*\|", lines[j])
                if m_slug:
                    bounty_slugs.append((j + 1, m_slug.group(1)))
                j += 1
            idx = j
            continue
        idx += 1

    if bounty_rows < MIN_BOUNTIES:
        findings.append(Finding("BOUNTIES_LOW", fname, f"Found {bounty_rows} domain bounty row(s); minimum is {MIN_BOUNTIES}."))

    # Verify backlog/domains slug sync for active technology-bound vectors (inspector, mutator, language-pack)
    if repo_root is not None and meta["status"] == "active" and meta["vector"] in ("inspector", "mutator", "language-pack"):
        backlog_root = repo_root / "docs" / "design" / "backlog"
        domains_root = repo_root / "docs" / "design" / "domains"
        if backlog_root.is_dir():
            valid_slugs = {p.name for p in backlog_root.iterdir() if p.is_dir() and p.name != "lenses"}
            if domains_root.is_dir():
                valid_slugs |= {p.name for p in domains_root.iterdir() if p.is_dir()}
            for lno, slug in bounty_slugs:
                if slug not in valid_slugs:
                    findings.append(
                        Finding(
                            "BOUNTY_SLUG_UNSYNCED",
                            fname,
                            f"Bounty slug '{slug}' does not match any folder in docs/design/backlog/ or docs/design/domains/.",
                            lno,
                        )
                    )

    return {
        "ok": len(findings) == 0,
        "file": fname,
        "metadata": {
            **meta,
            "cap_defs": unique_cap_defs,
            "inv_defs": unique_inv_defs,
            "bounty_rows": bounty_rows,
        },
        "findings": [f.to_dict() for f in findings],
    }


def run_self_test(repo_root: Path) -> int:
    vectors_dir = repo_root / "docs" / "design" / "vectors"
    contracts = sorted(vectors_dir.glob("*/CONTRACT.md"))
    if not contracts:
        print(f"SELF-TEST ERROR: No contracts found under {vectors_dir}", file=sys.stderr)
        return 1

    for c in contracts:
        res = validate_contract(c, repo_root)
        if not res["ok"]:
            print(f"SELF-TEST FAIL: Contract {c} failed validation:", file=sys.stderr)
            for f in res["findings"]:
                print(f"  - [{f['code']}] {f['message']}", file=sys.stderr)
            return 2
        m = res["metadata"]
        print(f"  [PASS] contract '{m['vector']}' ({m['status']}, {len(m['cap_defs'])} CAPs, {len(m['inv_defs'])} INVs, {m['bounty_rows']} bounties)")

    inspector_contract = vectors_dir / "inspector" / "CONTRACT.md"
    sample_text = (inspector_contract if inspector_contract.is_file() else contracts[0]).read_text(encoding="utf-8")

    def mutate(name: str, new_text: str, expected: Iterable[str]) -> bool:
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "CONTRACT.md"
            p.write_text(new_text, encoding="utf-8")
            res = validate_contract(p, repo_root)
            codes = {f["code"] for f in res["findings"]}
            exp = set(expected)
            if res["ok"] or not (codes & exp):
                print(f"SELF-TEST FAIL ({name}): expected {sorted(exp)}, got ok={res['ok']} codes={sorted(codes)}", file=sys.stderr)
                return False
            print(f"  [PASS] planted contract defect '{name}' caught -> {sorted(codes & exp)}")
            return True

    ok = all(
        [
            mutate("missing_resource_floor", re.sub(r"##\s+.*Resource Floor.*", "## Extra Notes", sample_text, flags=re.IGNORECASE), {"SECTION_MISSING"}),
            mutate("tech_leak_elisp", sample_text + "\nUses Elisp defun and pkg/ui internally.\n", {"TECH_AGNOSTIC"}),
            mutate("cyrillic_leak", sample_text + "\nЗаметка на русском.\n", {"ENGLISH_ONLY"}),
            mutate("too_few_invs", re.sub(r"INV-\d+", "RULE-X", sample_text), {"INV_COUNT_LOW"}),
            mutate("stale_proposals_path", sample_text + "\nSubmit under docs/design/proposals/inspector/foo/.\n", {"STALE_PROPOSALS_PATH"}),
            mutate("unsynced_bounty_slug", sample_text.replace("| `sqlite` |", "| `nonexistent-slug` |", 1), {"BOUNTY_SLUG_UNSYNCED"}),
        ]
    )
    if not ok:
        return 2
    print(f"SELF-TEST PASS: {len(contracts)} vector contract(s) + 6/6 planted defects verified.")
    return 0


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description="Validate Bloodmacs Vector Base Contracts (CONTRACT.md).")
    parser.add_argument("contract", nargs="?", help="Path to CONTRACT.md")
    parser.add_argument("--all", action="store_true", help="Validate all docs/design/vectors/*/CONTRACT.md files")
    parser.add_argument("--json", action="store_true", help="Emit JSON output")
    parser.add_argument("--self-test", action="store_true", help="Run calibration against live contracts and planted defects")
    args = parser.parse_args(argv)

    repo_root = Path(__file__).resolve().parents[4]

    if args.self_test:
        return run_self_test(repo_root)

    targets: list[Path] = []
    if args.all:
        targets = sorted((repo_root / "docs" / "design" / "vectors").glob("*/CONTRACT.md"))
        if not targets:
            print("ERROR: No CONTRACT.md files found under docs/design/vectors/", file=sys.stderr)
            return 1
    elif args.contract:
        targets = [Path(args.contract)]
    else:
        parser.print_help(sys.stderr)
        return 1

    results = [validate_contract(t, repo_root) for t in targets]
    all_ok = all(r["ok"] for r in results)

    if args.json:
        print(json.dumps(results if len(results) > 1 else results[0], indent=2))
    else:
        for r in results:
            if r["ok"]:
                m = r["metadata"]
                print(
                    f"PASS: {r['file']} (vector={m['vector']} status={m['status']} "
                    f"caps={len(m['cap_defs'])} invs={len(m['inv_defs'])} bounties={m['bounty_rows']})"
                )
            else:
                print(f"FAIL: {r['file']} ({len(r['findings'])} violation(s))")
                for f in r["findings"]:
                    loc = f":{f['line']}" if "line" in f else ""
                    print(f"  - [{f['code']}]{loc} {f['message']}")
    return 0 if all_ok else 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

#!/usr/bin/env python3
"""Validate the governance roster and its generated CODEOWNERS.

Run from the repository root (CI does this on every PR that touches
the governance paths). Exits non-zero with one line per problem.

Checks:
- governance/maintainers.json parses and carries the required fields.
- The phase is one of the declared phases.
- The founding-terms lock is present and non-empty.
- .github/CODEOWNERS names exactly the roster's maintainers as the
  owners of every governed path (CODEOWNERS is generated from the
  roster at build time; this catches a hand-edit or a stale build).
"""
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROSTER = os.path.join(ROOT, "governance", "maintainers.json")
CODEOWNERS = os.path.join(ROOT, ".github", "CODEOWNERS")

GOVERNED_PATHS = [
    "/governance/",
    "/GOVERNANCE.md",
    "/.github/",
    "/LICENSE",
    "/LICENSE-CODE.md",
    "/BRAND.md",
    "/COPYRIGHT.md",
    "/WHATS-OPEN.md",
]


def main():
    problems = []
    try:
        with open(ROSTER, encoding="utf-8") as f:
            roster = json.load(f)
    except Exception as e:  # noqa: BLE001 — report any parse failure
        print(f"roster does not parse: {e}")
        return 1

    if roster.get("schema") != "loopproof-governance-roster/1":
        problems.append("roster schema is not loopproof-governance-roster/1")
    phase = roster.get("phase", {})
    declared = {p.get("n") for p in phase.get("phases", [])}
    if phase.get("current") not in declared:
        problems.append("phase.current is not one of the declared phases")
    maintainers = roster.get("maintainers", [])
    if not maintainers:
        problems.append("roster lists no maintainers")
    handles = set()
    for m in maintainers:
        h = m.get("github", "").strip()
        if not h:
            problems.append("a maintainer entry has no github handle")
        handles.add(h)
    if roster.get("founder", {}).get("github") not in handles:
        problems.append("the founder is not listed as a maintainer "
                        "(bootstrap invariant)")
    if not roster.get("founding_terms_locked"):
        problems.append("founding_terms_locked is missing or empty")

    if not os.path.exists(CODEOWNERS):
        problems.append(".github/CODEOWNERS is missing")
    else:
        owners = {}
        with open(CODEOWNERS, encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line or line.startswith("#"):
                    continue
                parts = line.split()
                owners[parts[0]] = {p.lstrip("@") for p in parts[1:]}
        for path in GOVERNED_PATHS:
            if path not in owners:
                problems.append(f"CODEOWNERS has no rule for {path}")
            elif owners[path] != handles:
                problems.append(
                    f"CODEOWNERS owners for {path} "
                    f"({sorted(owners[path])}) do not match the roster "
                    f"maintainers ({sorted(handles)}) — rebuild the "
                    f"site so CODEOWNERS is regenerated from the roster")

    for p in problems:
        print("PROBLEM:", p)
    if problems:
        return 1
    print(f"roster OK: phase {phase.get('current')} "
          f"({phase.get('name')}), maintainers {sorted(handles)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""Correct CLEAR measurement-formatting defects in recipes (curation phase, ADR 0002).

This tool fixes only *unambiguous* defects — misspelled or glued unit tokens where
the intended unit is determinable beyond doubt from the text itself. It NEVER
invents a missing value: ingredients whose unit cannot be determined from the
recipe stay flagged in `.working/review-todo.md`, untouched (Rule 3, flag-don't-fix).

Each correction is an explicit allowlist entry (file, old, new, reason) applied as
a literal string replacement to every occurrence (frontmatter + body), so the change
is auditable and the tool is idempotent (a second run is a no-op).

After running this, re-run `tools/add_measurements.py` on the affected recipes so the
now-recognisable units get their metric conversions added.

  python3 tools/fix_measurement_defects.py            # apply
  python3 tools/fix_measurement_defects.py --check     # report only
"""
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent

# (relative path, exact old substring, new substring, reason)
FIXES = [
    ("recipes/cakes/blueberry-lemon-crumble-cake/index.md",
     "2 teasoons lemon juice", "2 teaspoons lemon juice",
     "Misspelled unit 'teasoons' -> 'teaspoons' (unit present, just mistyped)."),
    ("recipes/side-dishes/bbq-red-peppers/index.md",
     "1 tesp. salt", "1 tsp. salt",
     "Misspelled unit 'tesp.' -> 'tsp.' (teaspoon)."),
    ("recipes/cakes/monicas-cheesecake/index.md",
     "3/4 c.sugar", "3/4 c. sugar",
     "Glued cup abbreviation 'c.sugar' -> 'c. sugar' (unit present, missing space)."),
]


def main():
    check = "--check" in sys.argv
    total = 0
    for rel, old, new, reason in FIXES:
        p = REPO / rel
        text = p.read_text()
        n = text.count(old)
        if n == 0:
            # already corrected (idempotent) or text drifted — report if neither old nor new present
            if new not in text:
                print(f"WARN {rel}: target text not found (old or new): {old!r}")
            continue
        total += n
        print(f"{'would fix' if check else 'fixed'} {rel}: {old!r} -> {new!r}  ({n}x) — {reason}")
        if not check:
            p.write_text(text.replace(old, new))
    print(f"\n{'would correct' if check else 'corrected'} {total} occurrence(s) across {len(FIXES)} defect(s).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

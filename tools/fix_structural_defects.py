#!/usr/bin/env python3
"""Reconstruct GARBLED or FRAGMENTED ingredient/step lines (curation, ADR 0002).

Companion to tools/fix_measurement_defects.py. That tool fixes measurement tokens
*within* a line; THIS tool fixes structural defects in the SOURCE text that reorder
or restructure whole lines — a word-order garble, or a single ingredient split/
merged across lines.

Each fix is an explicit (file, old_block, new_block, reason) allowlist entry applied
as a literal block replacement over the whole file, and is idempotent (skip when the
old_block is absent — a second run is a no-op).

IMPORTANT — never rewrite prose that QUOTES a defect string (e.g. the `notes:`
field). Every old_block MUST include the Markdown bullet/quote structure of the
line(s) it targets ('  - "…"' in frontmatter, '- …' in the body). Prose quotes use
plain quotation marks and carry no bullet, so they are never matched.

Reconstructions use the recipe's OWN words wherever possible; where a published
original was consulted to confirm the intended reading, it is cited in the reason
and disclosed on the page by tools/add_source_references.py. Truly indeterminate
content stays flagged in .working/review-todo.md (Rule 3, flag-don't-fix).

  python3 tools/fix_structural_defects.py            # apply
  python3 tools/fix_structural_defects.py --check     # report only
"""
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent

# (relative path, exact old block, new block, reason)
FIXES = [
    # peach-blueberry-cake — the peach line's words are out of order in the source:
    # "6 - 8 firm-ripe peaches sliced lengthwise, and sliced into 8 or 10  pitted".
    # The Gourmet Aug 2005 original (which this recipe follows) reads "…halved
    # lengthwise, pitted, and each half cut lengthwise into fourths or fifths" — i.e.
    # 8 or 10 wedges per peach, confirming Blima's "8 or 10". Reorder Blima's OWN
    # words into the intended instruction; no quantity changed. (frontmatter + body)
    ("recipes/cakes/peach-blueberry-cake/index.md",
     '  - "6 - 8 firm-ripe peaches sliced lengthwise, and sliced into 8 or 10  pitted"',
     '  - "6 - 8 firm-ripe peaches, pitted and sliced lengthwise into 8 or 10 slices each"',
     "Garbled word order reconstructed from the post's own words; confirmed by the "
     "Gourmet Aug 2005 original ('pitted, and each half cut lengthwise into fourths "
     "or fifths' = 8 or 10 wedges per peach). No quantity changed."),
    ("recipes/cakes/peach-blueberry-cake/index.md",
     '- 6 - 8 firm-ripe peaches sliced lengthwise, and sliced into 8 or 10  pitted',
     '- 6 - 8 firm-ripe peaches, pitted and sliced lengthwise into 8 or 10 slices each',
     "(body copy of the reconstructed peach line)"),

    # hot-italian-giardiniera — the olive lines are fragmented in the source: an
    # incomplete "1  jar pimento-stuffed" and an orphaned "green olives, chopped"
    # split apart by the black-olive line. Rejoin into one line using the post's OWN
    # words; the black-olive line is preserved. (frontmatter + body)
    ("recipes/salads/hot-italian-giardiniera/index.md",
     '  - "1  jar pimento-stuffed"\n  - "1 small jar of black olives or a mix of your favorites"\n  - "green olives, chopped"',
     '  - "1 jar pimento-stuffed green olives, chopped"\n  - "1 small jar of black olives or a mix of your favorites"',
     "Fragmented olive lines rejoined from the post's own words into the clearly "
     "intended '1 jar pimento-stuffed green olives, chopped'; corroborated by the "
     "same-titled published recipe (Food.com #409984) and standard giardiniera form."),
    ("recipes/salads/hot-italian-giardiniera/index.md",
     '- 1  jar pimento-stuffed\n- 1 small jar of black olives or a mix of your favorites\n- green olives, chopped',
     '- 1 jar pimento-stuffed green olives, chopped\n- 1 small jar of black olives or a mix of your favorites',
     "(body copy of the rejoined olive lines)"),

    # hot-italian-giardiniera — remove the now-stale in-body garble note (the lines
    # are reconstructed above; an in-page Source reference replaces it).
    ("recipes/salads/hot-italian-giardiniera/index.md",
     "\n\n> Note: the olive ingredients above are garbled in the original post and have\n> been preserved exactly as published; see frontmatter `notes`.",
     "",
     "Remove the in-body garble note now that the olive lines are reconstructed."),

    # pear-cranberry-crumble — the filling STEP uses nutmeg ("…cinnamon, nutmeg,
    # sugar…") but the ingredient list omitted it. Insert a nutmeg line between the
    # cinnamon and sugar lines, quantity from the Leite's Culinaria original
    # ("1/4 teaspoon nutmeg"; filling order vanilla, cinnamon, nutmeg, sugar). The
    # cinnamon+sugar adjacency is the match anchor, so re-runs don't duplicate it.
    # (frontmatter + body)
    ("recipes/cakes/pear-cranberry-crumble/index.md",
     '  - "1/2 teaspoon (2.5 ml) ground cinnamon"\n  - "1/2 cup (120 ml) sugar"',
     '  - "1/2 teaspoon (2.5 ml) ground cinnamon"\n  - "1/4 teaspoon (1 ml) ground nutmeg"\n  - "1/2 cup (120 ml) sugar"',
     "Filling step uses nutmeg but the list omitted it; inserted '1/4 teaspoon "
     "ground nutmeg' from the Leite's Culinaria original (order: cinnamon, nutmeg, "
     "sugar)."),
    ("recipes/cakes/pear-cranberry-crumble/index.md",
     '- 1/2 teaspoon (2.5 ml) ground cinnamon\n- 1/2 cup (120 ml) sugar',
     '- 1/2 teaspoon (2.5 ml) ground cinnamon\n- 1/4 teaspoon (1 ml) ground nutmeg\n- 1/2 cup (120 ml) sugar',
     "(body copy of the inserted nutmeg line)"),
]


def main():
    check = "--check" in sys.argv
    total = 0
    for rel, old, new, reason in FIXES:
        p = REPO / rel
        text = p.read_text()
        if old not in text:
            continue  # idempotent: already applied (or never present)
        cnt = text.count(old)
        total += cnt
        print(f"{'would fix' if check else 'fixed'} {rel}: ({cnt}x) — {reason}")
        if not check:
            p.write_text(text.replace(old, new))
    print(f"\n{'would correct' if check else 'corrected'} {total} block(s) "
          f"across {len(FIXES)} entry(ies).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

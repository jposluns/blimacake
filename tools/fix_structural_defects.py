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

    # honey-barbecued-chicken — the source gives the spice rub and the Honey Glaze but
    # truncates before the grilling method. Reconstruct the cooking steps from the
    # published original (Fine Cooking, via Use Real Butter). °F left bare so
    # add_measurements.py adds the metric in its canonical format. (frontmatter + body)
    ("recipes/main-courses/honey-barbecued-chicken/index.md",
     '  - "In a small bowl, mix all the ingredients. Set aside 1/4 cup (60 ml) of the glaze for drizzling over the cooked chicken."\nimages: []',
     '  - "In a small bowl, mix all the ingredients. Set aside 1/4 cup (60 ml) of the glaze for drizzling over the cooked chicken."\n'
     '  - "The source post ends here; the following cooking steps are reconstructed from the published original (Fine Cooking, via Use Real Butter) — see the in-page Source reference. Prepare a grill for two-zone cooking: brush the grates clean, oil them lightly, and heat the closed grill to about 450°F (230°C)."\n'
     '  - "Place the chicken skin-side down over the hotter zone, close the lid, and cook until browned and the chicken releases easily from the grates, 5 to 10 minutes. Adjust the burners to maintain about 350°F (175°C)."\n'
     '  - "Move the chicken skin-side up to the cooler zone. Brush with some of the glaze, close the lid, and continue cooking, glazing every 5 minutes, until a thermometer reads 165°F (75°C) in the thickest part of the meat (not touching bone), about 25 to 30 minutes."\n'
     '  - "Let rest for 5 minutes, then serve with the reserved glaze."\nimages: []',
     "Reconstruct the missing grilling method from the published original (Fine Cooking). "
     "Metric (°C) baked in to match add_measurements output so the tool stays idempotent."),
    ("recipes/main-courses/honey-barbecued-chicken/index.md",
     '2. In a small bowl, mix all the ingredients. Set aside 1/4 cup (60 ml) of the glaze for drizzling over the cooked chicken.',
     '2. In a small bowl, mix all the ingredients. Set aside 1/4 cup (60 ml) of the glaze for drizzling over the cooked chicken.\n'
     '3. The source post ends here; the following cooking steps are reconstructed from the published original (Fine Cooking, via Use Real Butter) — see the in-page Source reference. Prepare a grill for two-zone cooking: brush the grates clean, oil them lightly, and heat the closed grill to about 450°F (230°C).\n'
     '4. Place the chicken skin-side down over the hotter zone, close the lid, and cook until browned and the chicken releases easily from the grates, 5 to 10 minutes. Adjust the burners to maintain about 350°F (175°C).\n'
     '5. Move the chicken skin-side up to the cooler zone. Brush with some of the glaze, close the lid, and continue cooking, glazing every 5 minutes, until a thermometer reads 165°F (75°C) in the thickest part of the meat (not touching bone), about 25 to 30 minutes.\n'
     '6. Let rest for 5 minutes, then serve with the reserved glaze.',
     "(body copy of the reconstructed grilling steps; °C baked in for idempotency)"),

    # prune-cake — (a) the dry-ingredients step lists cinnamon but the ingredient list
    # omitted it; insert "1/4 teaspoon ground cinnamon" (Ricardo original) after salt.
    # (b) the glaze ingredients are listed but the glaze method step is missing; append
    # it from the Ricardo original. (frontmatter + body for each)
    ("recipes/cakes/prune-cake/index.md",
     '  - "1/4 teaspoon (1 ml) salt"\n  - "1 cup (240 ml) prune purée"',
     '  - "1/4 teaspoon (1 ml) salt"\n  - "1/4 teaspoon (1 ml) ground cinnamon"\n  - "1 cup (240 ml) prune purée"',
     "Dry-ingredients step lists cinnamon but the list omitted it; inserted "
     "'1/4 teaspoon ground cinnamon' from the Ricardo original."),
    ("recipes/cakes/prune-cake/index.md",
     '- 1/4 teaspoon (1 ml) salt\n- 1 cup (240 ml) prune purée',
     '- 1/4 teaspoon (1 ml) salt\n- 1/4 teaspoon (1 ml) ground cinnamon\n- 1 cup (240 ml) prune purée',
     "(body copy of the inserted cinnamon line)"),
    ("recipes/cakes/prune-cake/index.md",
     '  - "In a blender, purée the prunes with the water."\nimages: []',
     '  - "In a blender, purée the prunes with the water."\n'
     '  - "Make the honey glaze (method reconstructed from the published original, Ricardo — the source listed the glaze ingredients but omitted this step; see the in-page Source reference): in a small saucepan or microwave, bring the honey, icing sugar, and butter to a boil, stirring until the sugar has dissolved. Let cool for about 10 minutes, then pour over the cooled cake."\nimages: []',
     "Append the missing honey-glaze method step from the Ricardo original."),
    ("recipes/cakes/prune-cake/index.md",
     '6. In a blender, purée the prunes with the water.',
     '6. In a blender, purée the prunes with the water.\n'
     '7. Make the honey glaze (method reconstructed from the published original, Ricardo — the source listed the glaze ingredients but omitted this step; see the in-page Source reference): in a small saucepan or microwave, bring the honey, icing sugar, and butter to a boil, stirring until the sugar has dissolved. Let cool for about 10 minutes, then pour over the cooled cake.',
     "(body copy of the appended honey-glaze step)"),

    # mango-swirl-cheesecake: the post is truncated mid-word in the final step ("To se").
    # The recipe's published original (The Avid Baker, "Mango Swirl Cheesecake", which
    # matches this recipe word-for-word) ends "To serve, run a paring knife around the
    # edge of the cheesecake and remove ring." Complete the truncated step from it,
    # clearly marked. (frontmatter + body)
    ("recipes/cakes/mango-swirl-cheesecake/index.md",
     '  - "To se"',
     '  - "To serve, run a paring knife around the edge of the cheesecake and remove the ring. (This final step was truncated in the source and completed from the recipe’s published original — see the in-page Source reference.)"',
     "Complete the source's truncated final step ('To se') from the published "
     "original (The Avid Baker), which matches this recipe word-for-word."),
    ("recipes/cakes/mango-swirl-cheesecake/index.md",
     '5. To se',
     '5. To serve, run a paring knife around the edge of the cheesecake and remove the ring. (This final step was truncated in the source and completed from the recipe’s published original — see the in-page Source reference.)',
     "(body copy of the completed final step)"),

    # chocolate-chunk-cookies — truncated: step 4 was just "BitterSweet Chocolate Chips"
    # with no verb, and the chips/oatmeal/pecans are never folded in and there is no
    # shaping/baking step. (a) Complete the fold-in from the recipe's OWN ingredient list
    # (determinable). (b) No published original could be located, so a CONVENTIONAL drop-
    # cookie bake step is added and explicitly labeled as inference, NOT from the source
    # (owner-approved best inference). °F carries the metric add_measurements would add,
    # for idempotency. (frontmatter + body)
    ("recipes/cookies-bars/chocolate-chunk-cookies-everyones-favorite/index.md",
     '  - "BitterSweet Chocolate Chips"',
     '  - "Stir in the chocolate chips, oatmeal, and pecans."\n'
     '  - "No baking instructions were given in the source and no published original could be located; the following is a conventional method for drop cookies of this type, inferred — not from the blimacake source. See the in-page Source reference. Drop rounded spoonfuls of dough, spaced well apart, onto an ungreased or parchment-lined baking sheet and bake at 350°F (175°C) until the edges are golden, about 10 to 12 minutes. Let cool on the sheet for a few minutes, then transfer to a rack."',
     "Complete the fold-in (chips/oatmeal/pecans) from the recipe's own ingredients; "
     "add a conventional drop-cookie bake step labeled as inference (no original found)."),
    ("recipes/cookies-bars/chocolate-chunk-cookies-everyones-favorite/index.md",
     '4. BitterSweet Chocolate Chips',
     '4. Stir in the chocolate chips, oatmeal, and pecans.\n'
     '5. No baking instructions were given in the source and no published original could be located; the following is a conventional method for drop cookies of this type, inferred — not from the blimacake source. See the in-page Source reference. Drop rounded spoonfuls of dough, spaced well apart, onto an ungreased or parchment-lined baking sheet and bake at 350°F (175°C) until the edges are golden, about 10 to 12 minutes. Let cool on the sheet for a few minutes, then transfer to a rack.',
     "(body copy of the completed fold-in + inferred bake step)"),
]


def main():
    check = "--check" in sys.argv
    total = 0
    for rel, old, new, reason in FIXES:
        p = REPO / rel
        text = p.read_text()
        if old not in text or new in text:
            # idempotent: `old` gone means never-present/already-applied; `new`
            # present covers append-style fixes where `old` survives inside `new`.
            continue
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

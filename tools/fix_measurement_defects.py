#!/usr/bin/env python3
"""Correct CLEAR measurement defects in recipes (curation phase, ADR 0002).

Two kinds of correction, both EVIDENCE-BACKED — nothing is invented:

  1. Formatting defects — misspelled or glued unit tokens where the intended unit
     is determinable beyond doubt from the text itself (e.g. 'teasoons'->'teaspoons').

  2. Missing-unit fills — an ingredient with a quantity but no unit, where the unit
     is confirmed either by the recipe's PUBLISHED ORIGINAL (cited in the reason
     and the recipe notes) or by unambiguous RECIPE-INTERNAL evidence (a duplicate
     ingredient line, an adjacent parallel line, or the recipe's own abbreviation
     convention). Per the owner's curation decision, units are taken from sources,
     not guessed.

  3. Best-inference fills — a quantity with no unit, no findable original, and no
     recipe-internal anchor, where only the conventional unit for the ingredient
     remains (e.g. graham-cracker crumbs -> cups). These are filled ONLY at the
     owner's explicit direction (2026-06-23) and each carries an "Inference:" reason.

Truly indeterminate quantities (a missing number, a garbled line) are still left
flagged in `.working/review-todo.md`, untouched (Rule 3, flag-don't-fix).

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

    # --- Missing-unit fills, confirmed by published original ---
    # Maialino's Olive Oil Cake (Food52 #26709 / NYT). Blima's method text matches
    # the published recipe verbatim; units taken from that source.
    ("recipes/cakes/olive-oil-cake-2/index.md",
     "1 1/2 kosher salt", "1 1/2 teaspoons kosher salt",
     "Maialino original: 1 1/2 tsp kosher salt (Food52 #26709)."),
    ("recipes/cakes/olive-oil-cake-2/index.md",
     "1/2  baking soda", "1/2 teaspoon baking soda",
     "Maialino original: 1/2 tsp baking soda (Food52 #26709)."),
    ("recipes/cakes/olive-oil-cake-2/index.md",
     "1/2 baking powder", "1/2 teaspoon baking powder",
     "Maialino original: 1/2 tsp baking powder (Food52 #26709)."),
    ("recipes/cakes/olive-oil-cake-2/index.md",
     "1 1/3 extra-virgin olive oil", "1 1/3 cups extra-virgin olive oil",
     "Maialino original: 1 1/3 cups EVOO (Food52 #26709)."),
    ("recipes/cakes/olive-oil-cake-2/index.md",
     "1 1/4 whole milk", "1 1/4 cups whole milk",
     "Maialino original: 1 1/4 cups whole milk (Food52 #26709)."),
    ("recipes/cakes/olive-oil-cake-2/index.md",
     "1 1/2 grated orange zest", "1 1/2 tablespoons grated orange zest",
     "Maialino original: 1 1/2 tbsp grated orange zest (Food52 #26709)."),
    ("recipes/cakes/olive-oil-cake-2/index.md",
     "1/4 fresh orange juice", "1/4 cup fresh orange juice",
     "Maialino original: 1/4 cup fresh orange juice (Food52 #26709)."),
    ("recipes/cakes/olive-oil-cake-2/index.md",
     "1/4 Grand Marnier", "1/4 cup Grand Marnier",
     "Maialino original: 1/4 cup Grand Marnier (Food52 #26709)."),
    # Momofuku Milk Bar Chocolate-Chocolate Cookies (Christina Tosi). 'C' = cups.
    ("recipes/cookies-bars/momofuku-milk-bar-chocolate-chocolate-cookies/index.md",
     "1½ C sugar", "1½ cups sugar",
     "Momofuku Milk Bar cookbook: 1 1/2 cups sugar ('C' = cups)."),
    # Espresso cookies are the canonical Nestlé Toll House base (2 1/4 c flour,
    # 1 tsp soda, 1 tsp salt, 2 eggs), which calls for 3/4 cup of each sugar.
    ("recipes/cookies-bars/espresso-pecan-chocolate-chip-cookies-adults-onlywink/index.md",
     "3/4 white sugar", "3/4 cup white sugar",
     "Toll House base (exact match): 3/4 cup granulated sugar."),
    ("recipes/cookies-bars/espresso-pecan-chocolate-chip-cookies-adults-onlywink/index.md",
     "3/4 brown sugar", "3/4 cup brown sugar",
     "Toll House base (exact match): 3/4 cup packed brown sugar."),

    # --- Missing-unit fills, confirmed by recipe-internal evidence ---
    # Same recipe lists '1 cup tightly packed light brown sugar' verbatim elsewhere.
    ("recipes/cakes/pecan-toffee-coffee-cake/index.md",
     "1/2 tightly packed light brown sugar", "1/2 cup tightly packed light brown sugar",
     "Recipe's other brown-sugar line is '1 cup tightly packed light brown sugar' — same unit."),
    # Sits directly beside '1 1/2 teaspoons baking powder'; standard leavening pair.
    ("recipes/cakes/coffee-cake/index.md",
     "1 1/2 baking soda", "1 1/2 teaspoons baking soda",
     "Adjacent line is '1 1/2 teaspoons baking powder' — same unit."),
    # Recipe uses single-letter abbreviations ('2 c water', '1/4 c oil'); 't' = teaspoon.
    ("recipes/salads/bulgur-and-lentil-salad-with-fresh-herbs/index.md",
     "1 t salt", "1 tsp salt",
     "Recipe's own abbreviation style ('c' = cup throughout); 't' = teaspoon."),

    # --- Unit typo ---
    ("recipes/main-courses/foolproof-grilled-chicken-with-mediterranean-vinaigrette/index.md",
     "2 tablesdpoons kosher salt", "2 tablespoons kosher salt",
     "Misspelled unit 'tablesdpoons' -> 'tablespoons'."),

    # --- Best-inference fills (owner-approved 2026-06-23) ---
    # These have NO confirmable published original and NO recipe-internal anchor;
    # the unit is the conventional one for the ingredient/preparation. Filled at the
    # owner's explicit direction to apply best inference rather than leave flagged.
    ("recipes/passover/flourless-chocolate-cake/index.md",
     "½ granulated sugar", "½ cup granulated sugar",
     "Inference: granulated sugar by volume in a cake -> cup (½ cup typical for this size)."),
    ("recipes/desserts/loris-low-fat-lemon-mousse/index.md",
     "1 1/2 graham cracker crumbs", "1 1/2 cups graham cracker crumbs",
     "Inference: graham-cracker crumbs for a crust are measured in cups."),
    ("recipes/main-courses/pasta-chicken-risotto-style/index.md",
     "1/2 dry white wine ( or water if u like, but why?)",
     "1/2 cup dry white wine ( or water if u like, but why?)",
     "Inference: wine to deglaze a risotto-style pan -> cup."),
]


import re

# Only replace inside ingredient/step content — list bullets ("  - …", "- …") and
# numbered steps ("1. …"). This deliberately leaves prose fields such as `notes:`
# untouched, even when a note legitimately QUOTES the pre-fix text (e.g. "expanded
# '1½ C sugar' to …"); a whole-file replace would otherwise re-mangle those notes
# on every run.
INGREDIENT_LINE = re.compile(r'^\s*(?:-\s|\d+\.\s)')


def apply_to_ingredient_lines(text, old, new):
    out, n = [], 0
    for ln in text.split("\n"):
        if INGREDIENT_LINE.match(ln) and old in ln:
            n += ln.count(old)
            ln = ln.replace(old, new)
        out.append(ln)
    return "\n".join(out), n


def main():
    check = "--check" in sys.argv
    total = 0
    for rel, old, new, reason in FIXES:
        p = REPO / rel
        text = p.read_text()
        new_text, n = apply_to_ingredient_lines(text, old, new)
        if n == 0:
            # Already corrected — the `old` text is gone from ingredient lines
            # (idempotent). Silent skip; `--check` shows what is still pending.
            continue
        total += n
        print(f"{'would fix' if check else 'fixed'} {rel}: {old!r} -> {new!r}  ({n}x) — {reason}")
        if not check:
            p.write_text(new_text)
    print(f"\n{'would correct' if check else 'corrected'} {total} occurrence(s) across {len(FIXES)} defect(s).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

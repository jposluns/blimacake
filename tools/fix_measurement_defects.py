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

  4. Missing ingredient-NAME fills, confirmed by published original — an ingredient
     line that has a quantity/unit but no name in the WXR source, where the name is
     confirmed by the recipe's published original (cited in the reason, the recipe
     notes, and an in-page source reference added by tools/add_source_references.py).
     Same evidence bar as a missing-unit fill: taken from a source, not guessed.

Each correction is an explicit allowlist entry (file, old, new, reason) applied as
a literal string replacement to every occurrence (frontmatter + body), so the change
is auditable and the tool is idempotent (a second run is a no-op).

An entry may carry an optional 5th element, mode="line", which matches ONLY an
ingredient/step line whose value is EXACTLY `old` (after stripping the bullet/number
prefix and any surrounding quotes). Use it when `old` is a prefix of another line in
the same recipe (e.g. an unnamed "3/4 cup + 1 tbsp" sitting above a "3/4 cup + 1 tbsp
flour" line) so the fill lands on the intended line only.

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

    # --- Missing ingredient-NAME fills, confirmed by published original (2026-06-27) ---
    # Tier A of the review-todo source-defect queue. Each name was absent in the WXR
    # source but is confirmed by the recipe's published original (also cited in the
    # recipe notes and an in-page source reference). mode="line" matches the full
    # ingredient value so a fill never lands on a longer line sharing the prefix.
    ("recipes/main-courses/puttanesca-pasta/index.md",
     "2 teaspoons (10 ml)", "2 teaspoons (10 ml) dried oregano",
     "Name 'dried oregano' from the published original (The Mediterranean Dish, "
     "Pasta Puttanesca: '2 teaspoons dried oregano'); the method already names it.",
     "line"),
    ("recipes/main-courses/salmon-with-soy-maple-and-wasabi/index.md",
     "1/2 cup (Japanese sweet rice wine)", "1/2 cup mirin (Japanese sweet rice wine)",
     "Name 'mirin' from the published original (Epicurious/Gourmet, via Love & Olive "
     "Oil: '1/2 cup mirin (Japanese sweet rice wine)'); the method already names mirin.",
     "line"),
    ("recipes/cookies-bars/rodelle-gooey-fudge-brownies/index.md",
     "1/2 tbsp (7.5 ml)", "1/2 tbsp (7.5 ml) vanilla extract",
     "Name 'vanilla extract' from the published original (Rodelle Kitchen: "
     "'1/2 TBSP vanilla extract'); method step 5 says 'Add Vanilla Extract'.",
     "line"),
    ("recipes/cookies-bars/rodelle-gooey-fudge-brownies/index.md",
     "3/4 cup (180 ml) + 1 tbsp (15 ml)", "3/4 cup (180 ml) + 1 tbsp (15 ml) cocoa powder",
     "Name 'cocoa powder' from the published original (Rodelle Kitchen: '3/4 cup + "
     "1 TBSP cocoa powder'); a Rodelle cocoa recipe whose method sifts 'dry ingredients'.",
     "line"),

    # --- brownie-bottom-cherry-cheesecake-squares: reconcile the drizzle fat to BUTTER ---
    # The drizzle was internally inconsistent: the ingredient list read "1 teaspoon
    # butter" while the method (and the Ghirardelli original) said "shortening". The
    # owner's standing preference is butter over shortening (2026-06-27), and butter is
    # also the recipe's own listed ingredient — so reconcile to butter throughout: keep
    # the listed butter and align the drizzle STEP to butter. The first entry reverts an
    # earlier over-correction (it had aligned the list to shortening) and is a no-op on a
    # fresh import, where the list already reads butter.
    ("recipes/cookies-bars/brownie-bottom-cherry-cheesecake-squares/index.md",
     "1 teaspoon (5 ml) shortening", "1 teaspoon (5 ml) butter",
     "Owner prefers butter; restore the recipe's own listed '1 teaspoon butter' "
     "(reverts a prior align-to-shortening; no-op on a fresh import).",
     "line"),
    ("recipes/cookies-bars/brownie-bottom-cherry-cheesecake-squares/index.md",
     "Baking Chips and the shortening. Microwave",
     "Baking Chips and the butter. Microwave",
     "Owner prefers butter: align the drizzle step's fat to the listed butter "
     "(the Ghirardelli original uses shortening; butter substituted per preference)."),

    # --- Source-text defects WITHIN step lines: glued/dropped/mismatched words ---
    # (2026-06-27). Substring mode is scoped to ingredient/step lines, so the `notes:`
    # prose that quotes these defect strings verbatim is never rewritten.
    # chicken-with-peppers: the source glued "about" onto "Remove", losing the rest
    # time. The published original (Leah Koenig, "Chicken with Peppers"/Portico, via
    # the Philadelphia Tribune) reads "cool enough to handle, about 30 minutes."; the
    # source's orphaned "about" confirms a time was dropped. Restore "30 minutes.".
    ("recipes/main-courses/chicken-with-peppers/index.md",
     "let sit until cool enough to handle, aboutRemove and discard",
     "let sit until cool enough to handle, about 30 minutes. Remove and discard",
     "Glued 'aboutRemove' dropped the rest time; restored 'about 30 minutes.' from "
     "the published original (Leah Koenig, Portico) which the orphaned 'about' confirms."),
    # chicken-with-peppers: a later step dropped the word "juices". The recipe's own
    # prior sentence ("put the tomatoes, with their juices, in the same bowl") and the
    # original ("Add the tomatoes and their juices") both confirm it.
    ("recipes/main-courses/chicken-with-peppers/index.md",
     "Add the tomatoes with their to the pot",
     "Add the tomatoes with their juices to the pot",
     "Dropped word 'juices' restored from the recipe's own prior sentence and the "
     "published original."),
    # grilled-italian-vegetables: the brush-oil step names a lone herb "thyme" that is
    # absent from the ingredient list (which lists dried oregano + dried basil). No
    # single definitive published original was confirmable; comparable published
    # Italian grilled-vegetable recipes consistently use oregano + basil, so the
    # method is reconciled to the recipe's OWN listed herbs (internal consistency).
    ("recipes/salads/grilled-italian-vegetables/index.md",
     "Combine oil, garlic, thyme, and salt and pepper",
     "Combine oil, garlic, oregano and basil, and salt and pepper",
     "Method's lone 'thyme' conflicted with the listed herbs; reconciled to the "
     "recipe's own ingredient list (oregano + basil). No external original confirmed."),

    # --- Truncated/missing ingredient-line completions, confirmed/inferred (2026-06-27) ---
    # ottolenghi grilled-pepper salad: a truncated ingredient read just "¾ tsp" with no
    # item; the serving step calls for "the urfa chilli". The Guardian original lists
    # "¾ tsp urfa chilli". (line-mode: exact ingredient value)
    ("recipes/appetizers/yotam-ottolenghis-grilled-pepper-salad-with-cucumber-and-herbs/index.md",
     "¾ tsp (4 ml)", "¾ tsp (4 ml) urfa chilli",
     "Truncated ingredient '¾ tsp' completed to 'urfa chilli' from the Guardian "
     "original; the serving step calls for the urfa chilli.",
     "line"),
    # berry-brownie-wedgies: the cream-cheese-filling egg line lacked a quantity. The
    # singular "large egg" implies one, and a cream-cheese filling of this size (8 oz
    # cream cheese) standardly uses 1 egg. Filled to "1 large egg" (inferred).
    ("recipes/cookies-bars/berry-brownie-wedgies/index.md",
     "large egg, lightly beaten", "1 large egg, lightly beaten",
     "Inference: missing quantity; singular 'large egg' implies one, and a "
     "cream-cheese filling of this size standardly uses 1 egg.",
     "line"),
]


import re

# Only replace inside ingredient/step content — list bullets ("  - …", "- …") and
# numbered steps ("1. …"). This deliberately leaves prose fields such as `notes:`
# untouched, even when a note legitimately QUOTES the pre-fix text (e.g. "expanded
# '1½ C sugar' to …"); a whole-file replace would otherwise re-mangle those notes
# on every run.
INGREDIENT_LINE = re.compile(r'^\s*(?:-\s|\d+\.\s)')


def apply_to_ingredient_lines(text, old, new, mode="substring"):
    out, n = [], 0
    for ln in text.split("\n"):
        m = INGREDIENT_LINE.match(ln)
        if not m:
            out.append(ln)
            continue
        if mode == "line":
            # Match only when the line's VALUE is exactly `old` (after the bullet/
            # number prefix and any wrapping quotes). Guards against a fill landing
            # on a longer line that merely shares `old` as a prefix.
            core = ln[m.end():].strip()
            inner = core[1:-1] if len(core) >= 2 and core[0] == '"' == core[-1] else core
            if inner == old:
                n += 1
                ln = ln.replace(old, new)
        elif old in ln:
            n += ln.count(old)
            ln = ln.replace(old, new)
        out.append(ln)
    return "\n".join(out), n


def main():
    check = "--check" in sys.argv
    total = 0
    for entry in FIXES:
        rel, old, new, reason = entry[:4]
        mode = entry[4] if len(entry) > 4 else "substring"
        p = REPO / rel
        text = p.read_text()
        new_text, n = apply_to_ingredient_lines(text, old, new, mode)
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

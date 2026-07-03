#!/usr/bin/env python3
"""Append an in-page "Source reference" footer to recipes whose gaps/defects were
resolved with the help of an AI web search (curation phase, ADR 0002).

Why this exists
---------------
Some imported recipes had a genuine gap or error in the WXR source — a missing
ingredient name, a missing unit, a garbled or truncated line. When such a gap is
filled using an *external* recipe found by an AI web search (as opposed to
recipe-internal evidence), the owner's curation rule is to disclose it ON THE PAGE,
honestly and without overclaiming:

  * the blimacake recipe is its own version, archived from blimacake.com;
  * a like-for-like published recipe, located by an AI web search, was used ONLY to
    correct a specific error or fill a specific gap;
  * we never imply the blimacake version is a copy of that source.

Each footer is an explicit allowlist entry, appended after a stable HTML-comment
marker so the tool is idempotent (a second run is a no-op) and auditable. The footer
text is authored per-recipe (the gap and the source differ), but the FORMAT is fixed.

  python3 tools/add_source_references.py            # apply
  python3 tools/add_source_references.py --check     # report only
"""
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent

MARKER = "<!-- source-reference -->"

# (relative path, footer paragraph in Markdown). The paragraph is the disclosure
# text; keep it honest and specific (what was missing, what was consulted, that it
# was used only to fill the gap). Links are inline Markdown.
REFERENCES = [
    ("recipes/main-courses/puttanesca-pasta/index.md",
     "*Curation note (AI-assisted gap fix): this recipe is archived from "
     "blimacake.com and kept as its own version. The source post left one ingredient "
     "line as a bare quantity (“2 teaspoons”) with the name dropped; the method "
     "still calls for “the dried oregano.” During curation an AI web search located a "
     "closely matching published recipe — "
     "[The Mediterranean Dish: Pasta Puttanesca](https://www.themediterraneandish.com/pasta-puttanesca/), "
     "which lists “2 teaspoons dried oregano” — and that was used only to restore the "
     "missing ingredient name. Nothing else was changed.*"),
    ("recipes/main-courses/salmon-with-soy-maple-and-wasabi/index.md",
     "*Curation note (AI-assisted gap fix): this recipe is archived from "
     "blimacake.com and kept as its own version. The source post left one marinade "
     "line as “1/2 cup (Japanese sweet rice wine)” with the ingredient name dropped; "
     "the method still calls for “mirin.” During curation an AI web search located a "
     "matching published version — "
     "[Salmon with Soy-Honey Glaze and Wasabi (from Epicurious/Gourmet), via Love & Olive Oil](https://www.loveandoliveoil.com/2007/10/salmon-with-soy-honey-glaze-and-wasabi.html), "
     "whose line reads “1/2 cup mirin (Japanese sweet rice wine)” — and that was used "
     "only to restore the missing ingredient name. Nothing else was changed.*"),
    ("recipes/cookies-bars/rodelle-gooey-fudge-brownies/index.md",
     "*Curation note (AI-assisted gap fix): this recipe is archived from "
     "blimacake.com and kept as its own version. The source post left two ingredient "
     "lines as bare quantities with the names dropped (“1/2 tbsp” and "
     "“3/4 cup + 1 tbsp”); the method references “Vanilla Extract” and sifting "
     "“dry ingredients.” During curation an AI web search located the recipe’s "
     "published original — Rodelle Kitchen’s “Rodelle Gooey Fudge Brownies” "
     "(rodellekitchen.com), which lists “1/2 TBSP vanilla extract” and "
     "“3/4 cup + 1 TBSP cocoa powder” — and that was used only to restore the two "
     "missing ingredient names. Nothing else was changed.*"),
    ("recipes/cakes/peach-blueberry-cake/index.md",
     "*Curation note (AI-assisted defect fix): this recipe is archived from "
     "blimacake.com and kept as its own version. One ingredient line had its words "
     "out of order in the source (“6 - 8 firm-ripe peaches sliced lengthwise, and "
     "sliced into 8 or 10  pitted”). During curation an AI web search located the "
     "published recipe this one follows — "
     "[Gourmet: Peach Blueberry Cake (Aug 2005)](http://www.gourmet.com.s3-website-us-east-1.amazonaws.com/recipes/2000s/2005/08/peachberrycake.html), "
     "whose peach line reads “halved lengthwise, pitted, and each half cut lengthwise "
     "into fourths or fifths” — which confirmed the intended reading. The line was "
     "reordered using the post’s own words into “6 - 8 firm-ripe peaches, pitted and "
     "sliced lengthwise into 8 or 10 slices each”; no quantity was changed and "
     "nothing else was altered.*"),
    ("recipes/salads/hot-italian-giardiniera/index.md",
     "*Curation note (defect fix, AI-corroborated): this recipe is archived from "
     "blimacake.com and kept as its own version. The olive lines were fragmented in "
     "the source — an incomplete “1  jar pimento-stuffed” and an orphaned "
     "“green olives, chopped” split apart by the black-olive line. They were rejoined "
     "using the post’s OWN words into “1 jar pimento-stuffed green olives, chopped” "
     "(the black-olive line unchanged); no external text was added. An AI web search "
     "corroborated this reading against the same-titled published recipe "
     "(Food.com #409984) and the standard giardiniera form. Nothing else was "
     "changed.*"),
    ("recipes/cakes/pear-cranberry-crumble/index.md",
     "*Curation note (AI-assisted gap fix): this recipe is archived from "
     "blimacake.com and kept as its own version. The filling method calls for nutmeg "
     "(“…cinnamon, nutmeg, sugar…”) but the ingredient list omitted it. During "
     "curation an AI web search located the published recipe this one follows — "
     "[Leite’s Culinaria: Pear-Cranberry Crumble](https://leitesculinaria.com/4188/recipes-pear-cranberry-crumble.html), "
     "which lists “1/4 teaspoon nutmeg” — and that quantity was added to the list so "
     "it matches the method. Nothing else was changed.*"),
    ("recipes/cookies-bars/brownie-bottom-cherry-cheesecake-squares/index.md",
     "*Curation note: this recipe is archived from blimacake.com and kept as its own "
     "version. Its drizzle was internally inconsistent — the ingredient list said "
     "“1 teaspoon butter” while the method (and the recipe’s published original, "
     "Ghirardelli’s “Black Bottom Cherry Cheesecake Bars,” ghirardelli.com) said "
     "“shortening.” An AI web search confirmed the original uses shortening, but this "
     "archive uses butter throughout — the ingredient Blima listed, and the owner’s "
     "preference — so the drizzle step was aligned to butter (a deliberate substitution "
     "from the original; quantity unchanged).*"),
    ("recipes/main-courses/chicken-with-peppers/index.md",
     "*Curation note (AI-assisted defect fix): this recipe is archived from "
     "blimacake.com and kept as its own version. Two words were lost in the source "
     "text — the peppers’ rest time (the source ran “about” straight into “Remove”) "
     "and the word “juices.” During curation an AI web search identified the recipe’s "
     "published original — Leah Koenig’s “Chicken with Peppers” (from her cookbook "
     "Portico) — which reads “cool enough to handle, about 30 minutes” and “add the "
     "tomatoes and their juices,” confirming both. The rest time (“about 30 minutes”) "
     "and “juices” were restored; nothing else was changed.*"),
    ("recipes/salads/grilled-italian-vegetables/index.md",
     "*Curation note (AI-assisted defect fix): this recipe is archived from "
     "blimacake.com and kept as its own version. The brush-oil step named a lone herb, "
     "“thyme,” that does not appear in the ingredient list (which lists dried oregano "
     "and dried basil). No single definitive published original could be confirmed, "
     "but an AI web search found that comparable published Italian grilled-vegetable "
     "recipes consistently use oregano and basil — matching this recipe’s own "
     "ingredient list — so the method’s stray “thyme” was reconciled to the listed "
     "herbs (“oregano and basil”). Nothing else was changed.*"),
    ("recipes/main-courses/honey-barbecued-chicken/index.md",
     "*Curation note (AI-assisted reconstruction): this recipe is archived from "
     "blimacake.com and kept as its own version. The source post gave the spice rub "
     "and the Honey Glaze but truncated before the grilling method. During curation an "
     "AI web search located the recipe’s published original — “Honey Barbecued "
     "Chicken” (Fine Cooking, as published on Use Real Butter) — and the missing "
     "cooking steps were reconstructed from it: two-zone grilling at about 450°F, then "
     "about 350°F while glazing every 5 minutes until the chicken reaches 165°F, with "
     "a 5-minute rest. The reconstructed steps are labeled as such in the method; the "
     "rub and glaze are unchanged.*"),
    ("recipes/cakes/prune-cake/index.md",
     "*Curation note (AI-assisted gap fix): this recipe is archived from blimacake.com "
     "and kept as its own version. Two things were missing from the source: cinnamon "
     "(named in the dry-ingredients step but absent from the list) and the method for "
     "the listed Honey Glaze. During curation an AI web search identified the recipe’s "
     "published original — Ricardo’s “Prune Cake” (ricardocuisine.com) — which lists "
     "“1/4 teaspoon ground cinnamon” and a glaze method (boil the honey, icing sugar "
     "and butter until the sugar dissolves; cool about 10 minutes; pour over the cooled "
     "cake). The cinnamon was added to the list and the glaze step reconstructed and "
     "labeled; nothing else was changed.*"),
    ("recipes/appetizers/yotam-ottolenghis-grilled-pepper-salad-with-cucumber-and-herbs/index.md",
     "*Curation note (AI-assisted gap fix): this recipe is archived from blimacake.com "
     "and kept as its own version. One ingredient line was truncated to just “¾ tsp” "
     "with no item, while the serving step calls for “the urfa chilli.” During curation "
     "an AI web search confirmed the recipe is Yotam Ottolenghi’s grilled pepper salad "
     "(The Guardian), whose ingredient list reads “¾ tsp urfa chilli” — so the missing "
     "item was added. Nothing else was changed.*"),
    ("recipes/cookies-bars/berry-brownie-wedgies/index.md",
     "*Curation note (AI-assisted gap fix): this recipe is archived from blimacake.com "
     "and kept as its own version. The cream-cheese-filling egg line was missing its "
     "quantity (“large egg, lightly beaten”). No exact published original could be "
     "confirmed, but the singular “large egg” and standard cream-cheese fillings of "
     "this size (8 oz cream cheese) use one egg, so it was filled to “1 large egg” as a "
     "best inference (not source-verified). Nothing else was changed.*"),
    ("recipes/cakes/mango-swirl-cheesecake/index.md",
     "*Curation note (AI-assisted reconstruction): this recipe is archived from "
     "blimacake.com and kept as its own version. The source post was truncated mid-word "
     "in its final step. During curation an AI web search located the recipe’s "
     "published original — The Avid Baker’s “Mango Swirl Cheesecake,” which matches this "
     "recipe word-for-word — and the final step was completed from it: “To serve, run a "
     "paring knife around the edge of the cheesecake and remove the ring.” The "
     "completion is labeled in the method; nothing else was changed.*"),
    ("recipes/side-dishes/toasted-israeli-couscous-with-roasted-vegetables/index.md",
     "*Curation note (AI-assisted reconstruction): this recipe is archived from "
     "blimacake.com and kept as its own version. The imported method was truncated — it "
     "stopped after roasting the vegetables and never toasted/cooked the Israeli couscous "
     "or combined the dish, even though the couscous, toasting oil, stock, and parsley "
     "are all in the ingredient list. During curation an AI web search identified the "
     "recipe’s high-confidence published original — Bobby Flay’s “Toasted Israeli "
     "Couscous Salad with Grilled Summer Vegetables” (Food Network; link omitted — the "
     "site blocks automated link-checking) — whose vinaigrette instruction is "
     "word-for-word identical, and the two missing "
     "steps (toast the couscous, cook it in the stock, then toss with the vegetables, "
     "parsley, and remaining dressing) were reconstructed from it. Blima’s version remains "
     "its own adaptation (she halves the vinaigrette, roasts rather than grills, and omits "
     "the basil). The reconstructed steps use only amounts already in this recipe’s "
     "ingredient list; no stock volume or couscous cook time was invented. These steps are "
     "editorial reconstruction, not source-verified transcription.*"),
    ("recipes/cookies-bars/raspberry-oat-squares/index.md",
     "*Curation note (defect fix, AI-corroborated): this recipe is archived from "
     "blimacake.com and kept as its own version. In the mixing step, the food-processor "
     "parenthetical was left unclosed in the source (“(If using food processor … pulse "
     "until mixture resembles damp sand.” with no closing bracket). During curation an AI "
     "web search identified the recipe’s published original — America’s Test Kitchen / "
     "Cook’s Illustrated “Raspberry Streusel Bars” — whose food-processor sentence ends at "
     "that same point; the parenthesis was simply closed. No cook-from value was added or "
     "changed.*"),
    ("recipes/cookies-bars/almond-cookies-2/index.md",
     "*Curation note (incomplete source, preserved): this recipe is archived from "
     "blimacake.com and kept as its own version. The method archived here is incomplete — "
     "the source instructions cover only preparing the sugared, toasted almonds and stop "
     "before the cookie dough is made, shaped, coated, and baked. Ingredient accounting "
     "confirms the truncation: the dough ingredients (flour, baking soda, salt, butter, "
     "sugar, amaretto, vanilla) and about half of the sugared-almond components are never "
     "used by the surviving steps. Two AI web searches (2026-06-27 and 2026-07-03) did not "
     "locate a confirmable published original — the step phrasing resembles a Bon Appétit / "
     "Epicurious recipe, but that could not be verified. Rather than invent the missing "
     "oven temperature, baking time, and yield — values a cook would rely on — the recipe "
     "is preserved as a record of something Blima once made, with those details recorded as "
     "unknown. The owner has confirmed (2026-07-03) that the original is not available, so "
     "this is the recipe’s final archived state, not a pending gap.*"),
    ("recipes/cookies-bars/chocolate-chunk-cookies-everyones-favorite/index.md",
     "*Curation note (AI-assisted reconstruction): this recipe is archived from "
     "blimacake.com and kept as its own version. The source method was truncated — it "
     "ended at “BitterSweet Chocolate Chips” with no instruction, never folding in the "
     "chips, oatmeal, or pecans, and gave no baking step. The fold-in was completed from "
     "the recipe’s own ingredient list. An AI web search did not find a confirmable "
     "published original for this family recipe, so the baking step (drop spoonfuls; "
     "350°F for about 10–12 minutes) is a conventional method for drop cookies of this "
     "type — an inference, not from the source. Everything else is unchanged.*"),
]


def main():
    check = "--check" in sys.argv
    n = 0
    for rel, para in REFERENCES:
        p = REPO / rel
        text = p.read_text()
        if MARKER in text:
            continue  # already has a source-reference footer — idempotent skip
        n += 1
        print(f"{'would add' if check else 'added'} source reference -> {rel}")
        if not check:
            footer = f"\n{MARKER}\n## Source reference\n\n{para}\n"
            # ensure exactly one trailing newline before we append
            p.write_text(text.rstrip("\n") + "\n" + footer)
    print(f"\n{'would add' if check else 'added'} {n} source reference(s) "
          f"({len(REFERENCES) - n} already present).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

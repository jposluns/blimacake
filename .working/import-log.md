<!-- meta: title="Import log" | type="working-log" | archive="blimacake" -->
# Import log

Per-recipe record of how each recipe entered the archive. One section per
import batch. Complements the machine-readable `_meta/source-map.csv`.

Template per recipe:

```text
### <recipe slug>
- Source: <source_url> (wp_guid: <guid>)
- WP categories: [...]  -> archive categories: [...]
- Images imported: N (list filenames)
- Quantities verified against source: yes/no, by whom, date
- Discrepancies / decisions: <none | describe + how flagged>
```

---

## Batch 1 — 2026-06-22 (review batch: first 5 in-scope posts with images)

Note: 5 source posts → 6 recipe files. The Orange Cranberry Coffee Cake post
was split into two recipes (the coffee cake + Julia's Cranberry Sauce) per owner
decision.

Imported via `tools/download_media.py --limit 5` (images) + faithful text
assembly from the WXR `content:encoded` (the source of truth). All risky fields
(quantities, temperatures, times, yields) quote-verified against the source.
Images: best available Flickr size is `_b` (1024×768) — Flickr no longer serves
the larger `_o`/`_k`/`_h` originals for these 2011-era uploads (they return
410 Gone), so `_b` is the correct best-available size. All stored images had
EXIF/metadata stripped (verified: 0 EXIF tags).

```text
### new-years-apple-challah
- Source: https://blimacake.com/new-years-apple-challah/ (wp_guid: http://wordpress.blimacake.com/?p=84)
- WP categories: [Breads] -> archive categories: [Breads]
- Images imported: 1 (new-years-apple-challah-01.jpg, 1024x768, from Flickr 6167325949)
- Quantities verified against source: yes, Claude Code import, 2026-06-22 (pending owner review)
- Discrepancies / decisions: none. Source's three ingredient groupings (dough / apple mixture / egg wash and garnish) preserved in body.

### hot-italian-giardiniera
- Source: https://blimacake.com/hot-italian-giardiniera/ (wp_guid: http://wordpress.blimacake.com/?p=116)
- WP categories: [Salads] -> archive categories: [Salads]
- Images imported: 1 (hot-italian-giardiniera-01.jpg, 1024x768, from Flickr 8032465815)
- Quantities verified against source: yes, Claude Code import, 2026-06-22 (pending owner review)
- Discrepancies / decisions: SOURCE DEFECT preserved & flagged — the olive ingredient lines are garbled ('1  jar pimento-stuffed' is incomplete; 'green olives, chopped' is separated from it by the black-olive line). Confirmed garbled on the public blimacake.com page too; preserved verbatim, flagged in recipe notes, and queued in .working/review-todo.md for owner correction.

### black-bean-salad-with-pineapple
- Source: https://blimacake.com/black-bean-salad-with-pineapple/ (wp_guid: http://wordpress.blimacake.com/?p=131)
- WP categories: [Salads] -> archive categories: [Salads]
- Images imported: 1 (black-bean-salad-with-pineapple-01.jpg, 1024x768, from Flickr 5881336678)
- Quantities verified against source: yes, Claude Code import, 2026-06-22 (pending owner review)
- Discrepancies / decisions: minor source quirks preserved verbatim (trailing comma on '1 can black beans, drained,'; parenthetical 'Juice of 1/2 lime ( didnt have lime, used lemon)'; '1 tablespoons salt'). No correction made.

### orange-cranberry-coffee-cake
- Source: https://blimacake.com/orange-cranberry-coffee-cake/ (wp_guid: http://wordpress.blimacake.com/?p=132)
- WP categories: [Cakes] -> archive categories: [Cakes]
- Images imported: 1 (orange-cranberry-coffee-cake-01.jpg, 1024x768, from Flickr 6241244177)
- Quantities verified against source: yes, Claude Code import, 2026-06-22 (pending owner review)
- Discrepancies / decisions: the post contained a SECOND recipe ('Julia's Cranberry Sauce', credited to 'Julia'). Per owner decision (2026-06-22) it was split into its own recipe (recipes/sauces-rubs/julias-cranberry-sauce) and the coffee cake now references it as an accompanying sauce. Source typo 'Combine four' (for 'flour') preserved verbatim.

### julias-cranberry-sauce
- Source: https://blimacake.com/orange-cranberry-coffee-cake/ (wp_guid: http://wordpress.blimacake.com/?p=132 — published within the Orange Cranberry Coffee Cake post)
- WP categories: [n/a — embedded sub-recipe] -> archive categories: [Sauces & Rubs]
- Images imported: 0 (no image in source)
- Quantities verified against source: yes, Claude Code import, 2026-06-22 (pending owner review)
- Discrepancies / decisions: split out of the coffee cake post per owner decision; attributed to Julia (author: "Julia", rights.status: third_party, source: "Julia"). Cross-referenced from the coffee cake recipe.

### peach-blueberry-cake
- Source: https://blimacake.com/peach-blueberry-cake/ (wp_guid: http://wordpress.blimacake.com/?p=259)
- WP categories: [Cakes] -> archive categories: [Cakes]
- Images imported: 0 — IMAGE UNAVAILABLE UPSTREAM. The embedded Flickr photo (9678418557, 'IMG_3430') no longer exists (photo page returns 404 / is private); every size URL 404s. No binary could be archived. Recorded in recipe notes and _meta/media-map.csv.
- Quantities verified against source: yes, Claude Code import, 2026-06-22 (pending owner review)
- Discrepancies / decisions: SOURCE DEFECT preserved & flagged — the peach line '6 - 8 firm-ripe peaches sliced lengthwise, and sliced into 8 or 10  pitted' is garbled. Confirmed garbled on the public blimacake.com page too; preserved verbatim, flagged in notes, and queued in .working/review-todo.md for owner correction. Source typo '9--inch springform pan' preserved verbatim.
```

## Full image download — 2026-06-22

Ran `tools/download_media.py` over the whole export (357 in-scope posts). Result:
143 images stored (EXIF stripped, named `<slug>-NN.ext`), 11 third-party
hot-linked images recorded by reference only (no binary), 17 Flickr images
**unavailable upstream** (the photos are deleted/private — both the static image
URLs and the photo pages return 404; verified against a known-good control that
returned 200, so this is not rate-limiting). The homepage biscotti branding
image was stored to `assets/branding/`. Full ledger in `_meta/media-map.csv`.

Tool fix applied in the same change: `download_media.py` now decodes HTML
entities in category names before slugifying, so folders are `cookies-bars` /
`sauces-rubs` / `breakfast-brunch` (not `cookies-amp-bars`, etc.), matching
`wxr_to_markdown.py` and the taxonomy.

```text
Recipes whose only Flickr image(s) are gone upstream → imported text-only
(an image can be added later if a copy surfaces):
  chicken-thigh-osso-bucco, double-chocolate-layer-cake (both),
  blueberry-streusel-bars-with-lemon-cream-filling,
  sour-cherry-pie-with-lattice-crust (both), peach-blueberry-pie (both),
  berry-yogurt-pie, chocolate-ripple-orange-cake (both),
  rice-pilaf-with-vegetables, chicken-vegetable-and-barley-soup,
  marble-pound-cake, moms-pickled-salmon, peach-blueberry-cake.
Partial: sticky-cinnamon-buns — image 01 gone, image 02 stored.
```

## Batch 2 — 2026-06-22 (Breads category, completed)

All remaining Breads imported (the category is now complete: 9 recipes incl.
new-years-apple-challah from Batch 1). Text assembled faithfully from the WXR
`content:encoded`; risky fields quote-verified and confirmed verbatim.

```text
### best-banana-bread
- Source: https://blimacake.com/best-banana-bread/ (wp_guid: http://wordpress.blimacake.com/?p=65)
- Images: 0 (none in source). rights: original.
- Notes: source typo 'puree.add' preserved; author note + doubling tip kept in body.

### pizza-hut-style-pizza-dough
- Source: https://blimacake.com/pizza-hut-style-pizza-dough/ (wp_guid: http://wordpress.blimacake.com/?p=92)
- Images: 0 (none in source). rights: original.
- Notes: ingredient quantity/unit were split across lines in source; rejoined per item.

### double-baked-crispsclone-of-raincoast-crisps
- Source: https://blimacake.com/double-baked-crispsclone-of-raincoast-crisps/ (wp_guid: http://wordpress.blimacake.com/?p=63)
- Images: 0 (none in source). rights: adapted (clone of Raincoast Crisps).
- Notes: frontmatter ingredients = base recipe; 4 flavour variations preserved in body.

### chalah-bread
- Source: https://blimacake.com/chalah-bread/ (wp_guid: https://blimacake.com/?p=1544)
- Images: 1 (chalah-bread-01.jpg, Flickr 6167859928). rights: original.

### dakota-bread
- Source: https://blimacake.com/dakota-bread/ (wp_guid: https://blimacake.com/?p=2370)
- Images: 2 (Flickr 15510994440 / 15510995020). rights: adapted (From Cook's Country).
- Notes: ingredient lines preserve run-together 'NNunit' formatting; extra ATK-style notes kept in body.

### zaatar-flatbreads-2
- Source: https://blimacake.com/zaatar-flatbreads-2/ (wp_guid: https://blimacake.com/?p=4720)
- Images: 1 (WordPress upload). rights: original.
- Notes: dough/topping groupings preserved; image alt supplied (source had none).

### olive-bread
- Source: https://blimacake.com/olive-bread/ (wp_guid: https://blimacake.com/?p=4789)
- Images: 1 (WordPress upload, .webp). rights: original.
- Notes: source listed all ingredients run-on with bold quantities; split one per item, verbatim.

### turkish-pide-breads
- Source: https://blimacake.com/turkish-pide-breads/ (wp_guid: https://blimacake.com/?p=4869)
- Images: 1 (WordPress upload). rights: original.
- Notes: ingredient lines preserve run-together 'NNunit' formatting; headnote/hydration note kept in body.
```

## Batch 3 — 2026-06-22 (Drinks, Muffins, Seafood, Pies completed)

Four categories completed (15 recipes). Text assembled faithfully from the WXR
`content:encoded`; risky fields quote-verified and confirmed verbatim.

```text
Drinks (3): ginger-lemonade (img), sour-cherry-vodka-vishnyovka (img),
  this-is-what-sunshine-tastes-like (no image in source).
Muffins (3): apple-muffins-2 (img; '1 eggs' quirk preserved),
  morning-glory-muffins (no image), sour-cream-bran-muffins (no image).
Seafood (1): salmon-with-capers-and-dill (no embedded image in source).
Pies (8): blueberry-ice-cream-pie (img), plum-torte (img),
  raspberry-blueberry-pie-2 (img), graham-wafer-crust (no image),
  berry-yogurt-pie / peach-blueberry-pie / sour-cherry-pie-with-lattice-crust
  (Flickr images gone upstream -> text-only), sour-cherry-crisp (no image;
  source used WP Recipe Maker markup, partly broken -> reassembled to rendered
  text, noted in the recipe).
All rights: original (no third-party citations in this batch).
```

## Batch 4 — 2026-06-22 (Desserts category, completed)

All 13 Desserts imported. Text faithful to the WXR; risky fields quote-verified
and confirmed verbatim (42/42 recipes overall pass the verbatim check).

```text
No image in source (8): lemon-pudding-cake, lemon-yogurt-cake,
  vanilla-rice-pudding-with-dried-cranberries, the-very-best-lemon-squares,
  loris-low-fat-lemon-mousse, hawaiian-tart, strawberry-tiramisu, hot-fudge-recipe.
With image (4): vanilla-rice-pudding, peach-and-blueberry-crisp,
  berry-cobbler (2 imgs), lemon-curd (WordPress upload).
Third-party image (1): frozen-key-lime-pie — original post hot-linked an image
  from rockbridgepiefestival.org; per NOTICE.md no binary stored, the remote
  image is referenced in the body for attribution (host added to .lycheeignore).
Notes:
  - vanilla-rice-pudding-with-dried-cranberries: WXR mojibake (Â¾/Â½/Â¼)
    decoded to ¾/½/¼; logged in review-todo.md.
  - lemon-pudding-cake: a fidelity CATCH — initial draft prefixed two steps with
    group labels ("Lemon Curd:"/"Batter:") not in the source; removed so steps
    are verbatim (grouping shown via body headings only).
All rights: original (no third-party recipe-text citations in this batch).
```

## Batch 5 — 2026-06-22 (Cakes category, completed)

All 88 Cakes complete (86 imported now + 2 from the review batch). Text faithful
to the WXR; risky fields quote-verified and confirmed verbatim (151/151 recipe
files overall pass the verbatim check, with curly/straight quotes and en/em
dashes treated as equivalent glyphs).

```text
Highlights / decisions:
- Numeric WP slugs kept where the post had no text slug: 2702 (CheeseCake),
  1476 (Linda's Favorite Banana Cake).
- Clean slug for a mojibake WP URL: caramel-topped-cheesecakes-oat-pecan-crust
  (source_url preserves the original).
- Text-only (Flickr images gone upstream): chocolate-ripple-orange-cake,
  marble-pound-cake, double-chocolate-layer-cake.
- Third-party image referenced by URL only (NOTICE.md): lemon-meringue-pavlova.
- ~15 recipes credited to external sources -> rights: adapted (e.g. Ina Garten,
  Cook's Illustrated/Country, America's Test Kitchen, Epicurious, David Lebovitz,
  Richard Sax, Rose Levy Beranbaum, Dorie Greenspan, Anna Olson, Emeril Lagasse,
  Maialino, Macrina, CakeBoss). monicas-cheesecake -> third_party (Monica).
- Source defects preserved & flagged in review-todo: olive-oil-cake-2 and
  coffee-cake and pecan-toffee-coffee-cake (missing units); pear-cranberry-crumble
  (nutmeg in step, not in ingredients); mango-swirl-cheesecake (truncated upstream);
  perfect-cheesecake (embedded second recipe).
- Fabrication catches (removed pre-commit, logged in metrics): honey-spice-cake,
  chocolate-nut-upside-down-cake.
```

## Cookies & Bars (56 recipe files from 55 posts) — 2026-06-22

Imported the full **Cookies & Bars** category. 55 in-scope posts → 56 recipe
files: `almond-and-cranberry-biscotti` carried a second, self-contained biscotti
recipe ("Basic Recipe"), split out as `basic-biscotti` with reciprocal
cross-reference links, per the owner's standing rule to split multi-recipe pages.

- **Fidelity**: every ingredient, step, headnote and yield was machine-verified
  verbatim against the WXR (whitespace-normalized substring check) before commit.
  An initial heuristic parser mis-classified the messier posts; its output was
  discarded in favour of a by-hand partition of the cleaned source (logged as an
  `omission` catch in hallucination-metrics).
- **Attributions** (`rights: adapted`): outrageous-oreo-crunch-brownies (Ina
  Garten), chocolate-almond-toffee-bars & creamy-lemon-squares (Anna Olson),
  chocolate-biscotti (Dorie Greenspan), chocolate-oatmeal-bars (Dorie Greenspan,
  *Baking: From My Home to Yours*), cocoa-brownies (Alice Medrich),
  chocolate-chip-cookies-with-brown-butter (Cook's Illustrated),
  chocolate-chip-cookies (Christina Tosi / Milk Bar),
  momofuku-milk-bar-chocolate-chocolate-cookies (Momofuku Milk Bar),
  dangerously-delicious-jumbo-brownies (Food & Wine),
  rodelle-gooey-fudge-brownies (Rodelle).
- **Images**: 22 Flickr/WordPress images across 20 recipes archived in-repo
  (Flickr `source_url`s normalized to photo-page URLs; WordPress-upload alts
  supplied for accessibility). `blueberry-streusel-bars-with-lemon-cream-filling`
  is text-only (Flickr photo gone upstream). `rodelle-gooey-fudge-brownies`
  references a third-party image by URL only (per NOTICE.md). Eight posts link a
  Flickr photo-page via a `flic.kr` short link that was never an embedded image;
  noted, not archived (and `flic.kr` added to `.lycheeignore` as provenance).
- **Source defects flagged** (preserved verbatim, queued in review-todo):
  chocolate-chunk-cookies-everyones-favorite & almond-cookies-2 (truncated
  methods; almond-cookies-2 also had a glued ingredient line),
  rodelle-gooey-fudge-brownies (two unnamed ingredient lines),
  brownie-bottom-cherry-cheesecake-squares (step calls for "shortening" not in
  the ingredient list), berry-brownie-wedgies (egg with no quantity).

## Main Courses (55 recipe files from 54 posts) — 2026-06-22

Imported the full **Main Courses** category. 54 in-scope posts → 55 recipe files.

- **Multi-recipe split**: Emeril's Essence (Creole Seasoning) appeared as a
  "recipe follows" sub-recipe in BOTH `brisket` and
  `sweet-and-spicy-asian-drumsticks`. Per the owner's rule, it was extracted once
  to `recipes/sauces-rubs/emerils-essence-creole-seasoning` and cross-referenced
  from both dishes (each keeps "Essence, recipe follows" as an ingredient).
  Per-dish glazes/marinades/sauces/pastes (e.g. the Honey Barbecue Glaze, the
  beef stir-fry's Marinade/Sauce/Paste, gremolata, salsa verde) were kept inline
  as components of their single titled dish, consistent with how cake frostings
  and the brownie ganache/caramel were handled.
- **Fidelity**: every ingredient, step, headnote and yield machine-verified
  verbatim against the WXR before commit. Glued source lines were separated with
  content unchanged: `corn-risotto` had its entire ingredient list run together
  on one line; `roast-sticky-chicken-rotisserie-style`, `shish-tawook-grilled-chicken`
  and `veggie-balls` had glued pairs.
- **Attributions** (`rights: adapted`): ancho-chile-honey-glazed-salmon &
  honey-mustard-chicken (Bobby Flay), chicken-cacciatore-3 &
  sticky-glazed-chicken-thighs-in-butter-lettuce (Bobby Flay),
  sweet-and-spicy-asian-drumsticks & emerils-essence-creole-seasoning (Emeril
  Lagasse), veggie-balls (The Meatball Shop), chicken-with-peppers (Leah Koenig,
  *Portico*).
- **Images**: 17 Flickr/WordPress images across the category archived in-repo
  (incl. webp/avif uploads). `chicken-thigh-osso-bucco` is text-only (Flickr
  photo gone upstream). `salmon-with-brown-sugar-and-mustard-glaze` (Cooking
  Classy) and `3998`/Pasta with White Clam Sauce (The Spruce Eats) reference
  third-party images by URL only (per NOTICE.md).
- **Slug/title fixes**: `mashed-potatoes-and-sheppard%e2%80%99s-pie` given a
  clean ASCII slug (`source_url` preserves the original); the truncated WP title
  "Pan Seared Beef Tenderloin with Wild Mushroom and Shallot Sa" restored to
  "...Shallot Sauce" from the body heading. Numeric slugs `2185`
  (Grilled Honey Chicken) and `3998` (Pasta with White Clam Sauce) kept.
- **Source defects flagged** (preserved verbatim, queued in review-todo):
  puttanesca-pasta (unnamed `2 teaspoons`), chicken-with-peppers (`aboutRemove`
  glue + missing "juices"), salmon-with-soy-maple-and-wasabi (missing "mirin"
  name), honey-barbecued-chicken (no explicit cooking steps).

## Glaze & marinade forks — Main Courses (16 recipes) — 2026-06-22

Per the owner's rule, every glaze/marinade in the Main Courses category was
extracted into its own standalone recipe in `recipes/sauces-rubs/` (a "fork"),
while **also remaining inline** in the parent dish. Each parent recipe now links
to its standalone glaze/marinade, and each fork notes the dish(es) it came from.

- 16 forks from 17 parent references (the shared `honey-barbecue-glaze` is used
  by both `honey-barbecued-chicken` and Grilled Honey Chicken / `2185`; the
  latter's source lists plain "vinegar" vs. cider vinegar — noted in the fork).
- Forks inherit attribution: `ancho-chile-honey-glaze`, `honey-mustard-glaze`,
  `sticky-glaze` (Bobby Flay), `sweet-and-spicy-asian-glaze` (Emeril Lagasse);
  the rest `original`.
- Every fork's ingredients and method are verbatim subsets of the parent post
  (machine-verified). `soy-maple-salmon-marinade` carries the parent's
  source defect (unnamed "(Japanese sweet rice wine)" = mirin).
- Still pending (separate PRs): sweet/dessert glazes across Cakes and
  Cookies & Bars, per the owner's "all glazes" scope.

## Component forks — Main Courses round 2 (12 recipes) — 2026-06-22

Following the owner's expansion of the fork rule to rubs, sauces, salsa verde,
and any accompanying component, extracted the remaining Main Courses components:
`smoky-spice-rub` (shared by honey-barbecued-chicken + 2185), `sesame-salmon-spice-rub`,
`saki-pan-sauce`, `soy-wasabi-sauce`, `balsamic-port-rosemary-sauce`,
`wild-mushroom-and-shallot-sauce`, `salsa-verde`, `gremolata`,
`black-bean-stir-fry-sauce`, `black-bean-garlic-paste`, `maple-chipotle-spice-rub`,
`baked-chicken-legs-spice-rub`. Each remains inline in its parent dish and is
cross-linked. All ingredients/steps verbatim subsets of the parent posts.
Main Courses is now fully forked under the expanded rule.

## Component forks — Cakes (52 recipes) — 2026-06-23

Extracted 52 accompanying components from the Cakes category into standalone
recipes under `recipes/desserts/` (sweet components → Desserts category), each
kept inline in its parent cake and cross-linked both ways. Components: frostings,
glazes, fillings, streusels/crumb toppings, ganache, lemon curds, syrups, sauces,
icings, whipped creams, caramel/nut toppings, pistachio crunch, mango swirl.
All ingredients/steps are verbatim subsets of the parent posts (machine-verified).
Slug note: the lemon-layer-cake curd fork is `lemon-layer-cake-lemon-curd` to
avoid colliding with the existing standalone `desserts/lemon-curd` recipe.
Skipped as main-body (not accompaniments): tart/cheesecake/crumble primary
fillings, kit-kat-cake (store-bought frosting), 2702 berries-only topping.

## Component forks — Cookies & Bars (11 recipes) — 2026-06-23

Extracted 11 accompanying components from the Cookies & Bars category into
standalone recipes under `recipes/desserts/` (sweet → Desserts), each kept
inline in its parent bar and cross-linked both ways. Components:
`starbucks-black-bottom-cupcakes-cream-cheese-filling`,
`creamy-lemon-squares-filling` (inherits Anna Olson `adapted` attribution),
`fresh-raspberry-bars-lemon-cheesecake-custard`,
`cream-cheese-apple-butter-oat-bars-filling`,
`brownie-bottom-cherry-cheesecake-filling`, `peanut-butter-brownie-frosting`,
`peanut-butter-brownie-ganache`, `chocolate-pecan-caramel-topping`, and the
three cranberry-Amaretto bars components (`cranberry-amaretto-bars-filling`,
`cranberry-amaretto-bars-almond-coconut-topping`,
`cranberry-amaretto-bars-almond-sugar-glaze`). All ingredients/steps are
verbatim subsets of the parent posts (machine-verified). Left inline-only as
non-forkable: reserved-portion streusel/crumb toppings (raspberry-oat-squares,
oatmeal-coconut-raspberry-bars, blueberry-streusel-bars, apple-caramel-streusel-
squares — the topping is a reserved portion of the main dough, with no distinct
ingredient list) and plain melt-and-drizzle chocolate coatings
(chocolate-pecan-caramel-squares, brownie-bottom-cherry-cheesecake-squares).
The pre-existing brownie-bottom butter/shortening source defect remains flagged
in review-todo and preserved verbatim.

## Component forks — smaller imported categories (9 recipes) — 2026-06-23

Reviewed the smaller already-imported categories (Breads, Pies, Muffins, Drinks,
Seafood) and the originally-imported Desserts posts for forkable accompaniments.
Extracted 9 components, each kept inline in its parent and cross-linked both ways:

- `blueberry-ice-cream-pie-blueberry-sauce` and `blueberry-ice-cream-pie-whipped-cream` (Desserts)
- `sour-cherry-crisp-topping` and `peach-and-blueberry-crisp-topping` (crumble toppings → Desserts)
- `lemon-pudding-cake-lemon-curd` (Desserts; distinct from the existing standalone `desserts/lemon-curd`)
- `lemon-yogurt-cake-glaze` (Desserts)
- `the-very-best-lemon-squares-filling` (Desserts)
- `frozen-key-lime-pie-whipped-cream` (Desserts)
- `salmon-capers-dill-marinade` (savory → Sauces & Rubs)

All ingredients/steps are verbatim subsets of the parent posts (machine-verified).
Not forked (no separable accompaniment): Breads (doughs, egg washes, the apple
challah's integral apple filling), Muffins and Drinks (batters/blends), and the
primary fillings/crusts of pies, tarts, crisps, cobbler, mousse, and tiramisu
(main body, per the carve-out). The peach-crisp "vanilla cream"/"ice cream"
serving-suggestion mismatch is a pre-existing minor source quirk left as-is.

## Salads category (25 recipes) + 9 component forks — 2026-06-23

Imported the 25 remaining Salads posts (2 were already done) deterministically
from the WXR via the generalized importer (`.working/import-tools/gen_import.py`),
hand-authored data file `.working/import-data/salads-recipes.txt`, every
ingredient/step/headnote/tail/yield machine-verified a verbatim substring of the
source post. Images that were already downloaded (Flickr + WordPress uploads) were
attached; `arugulaand-caramelized-mushroom-salad` is text-only (its source image
is third-party/Serious Eats, not archived). `mediterranean-chickpea-salad` gives
quantities inline in its steps (no separate ingredient list); the ingredient list
was reconstructed verbatim from those step quantities (noted in the recipe).

Applied the fork rule during import — extracted 9 components into
`recipes/sauces-rubs/`, each kept inline in its parent salad and cross-linked
(`.working/import-data/forks-salads-components.txt`): `spinach-pesto` (a
multi-recipe split: the salad references "1 recipe pesto (following)"),
`quinoa-spinach-salad-dressing`, `barley-grape-salad-lemon-dressing`,
`chopped-mexican-salad-vinaigrette`, `rice-noodle-salad-vinaigrette`,
`pearl-couscous-salad-dressing`, `caesar-salad-portobello-dressing`,
`arugula-mushroom-salad-dressing`, `super-coleslaw-marinade`. Left inline-only
(no clean separable component): integrated 3-ingredient whisk dressings
(tomato-feta, couscous-lentil, bulgur-lentil, roasted-tomato, quinoa-tabbouleh),
the store-bought pesto in avocado-pesto-pasta, and grilled-italian's brush-on
flavoured oil. The standalone dressing posts (italian-salad-dressing,
homemade-caesar-salad-dressing, salad-dressing, hot-honey-vinaigrette) are their
own recipes, not forks. Slug note: the H1 of `2413` ("Barley, Roasted Butternut
& Grape Salad.") drops the trailing period to satisfy MD026; the frontmatter
`title` keeps it verbatim (same convention as `monicas-cheesecake`).

## Passover category (21 recipes) + 5 component forks — 2026-06-23

Imported all 21 Passover posts via `gen_import.py` (data file
`.working/import-data/passover-recipes.txt`), every ingredient/step/headnote/
tail/yield machine-verified a verbatim substring of the source. Added `passover`
to `_meta/taxonomy.yml`. Stored images attached for the 6 posts that had them;
the rest are text-only (source had no archived image). Attributions from source
headnotes: `strawberry-mousse` → adapted (Family Circle); `schmaltz-and-gribenes`
→ adapted (The Second Ave Deli).

Component forks (5; data file `.working/import-data/forks-passover-components.txt`),
each kept inline in its parent and cross-linked: `chocolate-idiot-cake-glaze`,
`passover-pecan-bars-filling`, `easy-flourless-chocolate-cake-whipped-cream`,
`flourless-chocolate-cake-glaze` → Desserts; `roast-chicken-passover-marinade`
→ Sauces & Rubs. Not forked: kugel/cookie/cake main bodies, the marble cake's two
batters, the linzer/coconut tart crusts and the mango-mousse tart's primary
mousse filling (per the carve-out), and plain melt-and-drizzle chocolate (the
flourless cake's milk-chocolate drizzle, the easy-flourless raspberry-preserve).

Encoding fix: `flourless-chocolate-cake` encodes its degree sign as a Symbol-font
private-use glyph (U+F0B0); extended `clean()` in both generators to decode it to
"°" (same class as the existing `Â°`→`°` fix), so "350°F" verifies verbatim and
renders correctly. Source defect flagged in review-todo (`½ granulated sugar`,
missing unit).

## Appetizers category (19 recipes) + 7 component forks — 2026-06-23

Imported the 19 remaining Appetizers posts (1 of the 20, `salsa-verde`, collided
by slug with an existing fork) via `gen_import.py` (data file
`.working/import-data/appetizers-recipes.txt`), every ingredient/step/headnote/
tail/yield machine-verified verbatim. Added `appetizers` to `_meta/taxonomy.yml`.

Slug collision handled: the Appetizers `salsa-verde` post (p=32, a basil-parsley-
cornichon Italian dipping sauce) is a DIFFERENT recipe from the existing
`recipes/sauces-rubs/salsa-verde` (a parsley-mint-caper salsa forked from
grilled-lamb). Imported as `italian-salsa-verde` (from its headnote, "Italy's
quintessential dipping sauce"); the original WP slug `salsa-verde` is preserved
in `source_url` and noted in the recipe.

Text-only (image not archived): moms-pickled-salmon, sweet-and-sour-meatballs,
stuffed-cabbage. Attributions from source: pecan-meatballs → adapted (The Chew);
yotam-ottolenghis-grilled-pepper-salad → adapted (Yotam Ottolenghi).

Component forks (7; data file `.working/import-data/forks-appetizers-components.txt`),
all savory → Sauces & Rubs, each kept inline in its parent and cross-linked:
`spicy-chickpeas` (hummus topping), `pecan-meatballs-tomato-sauce` (The Chew),
`sweet-and-sour-sauce`, `stuffed-cabbage-sauce`, `greek-wings-marinade`,
`greek-wings-sauce`, `marinated-tomatoes-marinade`. Not forked: dips/spreads that
are themselves the recipe (baba ganoush, muhammara, guacamole, bread dipping oil),
the pizza dough, pickling brine (cooking medium), and store-bought/for-serving
items (hummus, applesauce). Source defect flagged in review-todo (Ottolenghi
salad: truncated "¾ tsp" ingredient and an "urfa chilli" referenced in the method
but not fully listed).

## Side Dishes category (18 recipes) + 2 component forks — 2026-06-23

Imported all 18 Side Dishes posts via `gen_import.py` (data file
`.working/import-data/side-dishes-recipes.txt`), every ingredient/step/headnote/
tail/yield machine-verified verbatim. Added `side-dishes` to `_meta/taxonomy.yml`.
`mushroom-barley-risotto` and `mushroom-risotto-2` are distinct recipes (barley vs
rice), both retained. Wrapped multi-line source steps (cauliflower-cheese-pie) were
re-joined into single steps (whitespace-normalized, content verbatim). A hard tab
inside one barley-and-vegetable step (source artifact) was stripped to satisfy
MD010 — incidental whitespace only, content unchanged and still verbatim.

Component forks (2; data file `.working/import-data/forks-side-dishes-components.txt`),
→ Sauces & Rubs, each kept inline in its parent and cross-linked:
`toasted-couscous-balsamic-vinaigrette`, `rice-pilaf-raisin-almond-topping`. Not
forked: integral finishing butters mixed into the dish (roasted-potatoes garlic-herb
butter), pickling brines/marinades that are the dish's own medium (bbq-red-peppers,
the stuffed-pepper simmer liquid), and risotto/pilaf bodies. Minor source typos
preserved verbatim (e.g. bell-pepper-and-rice-pilaf "rice si tender").

## Soups category (14 recipes) + 2 component forks — 2026-06-23

Imported all 14 Soups posts via `gen_import.py` (data file
`.working/import-data/soups-recipes.txt`), every ingredient/step/headnote/tail/
yield machine-verified verbatim. Added `soups` to `_meta/taxonomy.yml`. Attributions
from source headnotes: potato-soup-with-warm-clam-salad → adapted (Michael
Chiarello); tomato-soup-with-grilled-cheese-croutons → adapted (Barefoot Contessa);
creamy-cream-less-cauliflower-soup → adapted (America's Test Kitchen).

Component forks (2; data file `.working/import-data/forks-soups-components.txt`),
→ Sauces & Rubs, each kept inline in its parent and cross-linked:
`warm-clam-salad` (Chiarello), `grilled-cheese-croutons` (Barefoot Contessa). Not
forked: soup bodies/purées, store-bought marinara (vegetable-soup), and the
cauliflower soup's browned-floret garnish (made from the soup's own reserved
florets/butter — integral). Minor source typos preserved verbatim (e.g. short-rib
"soy sace", split-pea-and-lentil "waster").

## Sauces & Rubs category (12 recipes) — 2026-06-23

Imported the 12 actual Sauces & Rubs category posts via `gen_import.py` (data file
`.working/import-data/sauces-rubs-recipes.txt`), every ingredient/step/headnote/
tail/yield machine-verified verbatim. (`recipes/sauces-rubs/` previously held only
the glaze/rub/sauce *forks* extracted from other categories; these 12 are the
category's own standalone posts.) `sauces-rubs` was already in `_meta/taxonomy.yml`.
No further component forks — these recipes ARE sauces/rubs. Attribution from source:
better-bbq-sauce-than-yours-2 → adapted (Bobby Flay). Verbatim notes: butterscotch
sauce retains its U+2044 fraction-slash glyphs and "245°"; minor source quirks
preserved ("1/2cup", "cayene", "soya sauce").

## Breakfast & Brunch category (11 recipes) + 1 component fork — 2026-06-23

Imported all 11 Breakfast & Brunch posts via `gen_import.py` (data file
`.working/import-data/breakfast-brunch-recipes.txt`), every ingredient/step/
headnote/tail/yield machine-verified verbatim. Added `breakfast-brunch` to
`_meta/taxonomy.yml`. **This completes Phase 1: all 16 recipe categories imported.**

Slug normalization: the `mom's granola` post's WordPress slug URL-encodes a curly
apostrophe (`mom%e2%80%99s-granola`); imported under the clean ASCII slug
`moms-granola` (per the archive slug convention), its stored Flickr image dir/file
renamed to match and its `_meta/media-map.csv` row updated; original WP slug kept in
`source_url`. Attributions from source: blueberry-ricotta-breakfast-cake → adapted
(Ina Garten); blueberry-muffins → adapted (Joanne Chang / Flour Bakery).

Component fork (1; data file `.working/import-data/forks-breakfast-brunch-components.txt`):
`sticky-bun-cinnamon-filling` → Desserts, kept inline in sticky-cinnamon-buns and
cross-linked. Not forked: pancake/loaf/muffin/cake bodies, jams/jellies (the recipe
itself), the lemon-sugar soak (made from divided main ingredients), and the prune
puree (trivial 2-ingredient blend, kept inline). Source defects flagged in
review-todo (prune-cake: Honey Glaze ingredients with no method; a step references
"cinnamon" not in the ingredient list).

## Re-categorization (5 recipes) — 2026-06-23 (curation phase)

Per the owner's decision (ADR 0002), moved borderline recipes to better-fitting
categories: butterscotch-sauce (Sauces & Rubs → Desserts); prune-cake,
blueberry-ricotta-breakfast-cake, lemon-blueberry-yogurt-loaf (Breakfast & Brunch
→ Cakes); blueberry-muffins (Breakfast & Brunch → Muffins). Folder moved via
git mv (history preserved); categories frontmatter, source-map.csv path+label,
and media-map.csv category column updated; READMEs regenerated. None were fork
parents (no inbound cross-links). source_url/wp_guid unchanged.

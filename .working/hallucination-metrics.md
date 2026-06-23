# Hallucination metrics

Tracks AI-assistant reliability on this archive. The goal is zero **escapes**
(errors that reach `main`) and a visible record of **catches** (errors stopped
in review).

## Failure-mode classes

| Class | Description |
| --- | --- |
| `quantity` | Wrong/altered ingredient quantity, temperature, time, or yield. **Highest severity** — this is a cook-from failure. |
| `fabrication` | Content not present in source (invented step, ingredient, headnote). |
| `omission` | Source content dropped during import. |
| `provenance` | Wrong/missing `source_url` / `wp_guid`, or misattributed recipe. |
| `scope` | Out-of-scope content imported (dogs, books, non-recipe posts). |
| `image` | Wrong image, missing image, or broken/incorrect reference. |
| `assertion` | Claimed a file/state says something it does not (unverified "done"). |
| `other` | Anything else. |

## Log

| Date | Recipe / Area | Class | Catch or Escape | Where caught | Notes |
| --- | --- | --- | --- | --- | --- |
| 2026-06-22 | — | — | — | — | Log initialised at Phase 0 scaffold. No entries yet. |
| 2026-06-22 | Batch 1 (6 recipe files from 5 posts) | — | n/a | import | No AI fidelity errors (no fabrication/omission/altered quantities) in the review batch. Source-level issues preserved-and-flagged (not AI errors, so not tallied): giardiniera garbled olive lines and peach-blueberry garbled peach line — both confirmed garbled on the live site and queued in review-todo.md; peach-blueberry image gone upstream. Orange Cranberry Coffee Cake split into 2 recipes (coffee cake + Julia's Cranberry Sauce) per owner decision. See import-log Batch 1. |
| 2026-06-22 | Full image download | image | n/a | import | 17 Flickr images across 13 recipes are deleted/private upstream (confirmed 404 vs a 200 control, not rate-limiting) → those recipes imported text-only per owner decision. 11 third-party hot-linked images recorded by reference only. Not AI errors. |
| 2026-06-22 | Tool bug (category slug) | other | Catch | pre-import review | `download_media.py` slugified `&amp;` to `amp` (folders like `cookies-amp-bars`). Caught before any text import; fixed to decode entities. No bad folders reached a commit. |
| 2026-06-22 | Batch 2 (Breads, 8 recipes) | — | n/a | import | No AI fidelity errors; all ingredients/steps confirmed verbatim against the WXR. Run-together 'NNunit' formatting and other source quirks preserved verbatim. |
| 2026-06-22 | Batch 3 (Drinks/Muffins/Seafood/Pies, 15 recipes) | — | n/a | import | No AI fidelity errors; all ingredients/steps confirmed verbatim. sour-cherry-crisp's broken WP Recipe Maker markup reassembled to rendered text (noted in recipe). 3 pies are text-only (Flickr images gone upstream). |
| 2026-06-22 | lemon-pudding-cake (Desserts) | fabrication | Catch | verbatim check | Draft prefixed two steps with group labels ('Lemon Curd:'/'Batter:') not present in the source. Caught by the pre-commit verbatim check and removed before commit. |
| 2026-06-22 | Batch 4 (Desserts, 13 recipes) | — | n/a | import | After the catch above, all ingredients/steps confirmed verbatim. WXR mojibake (Â¾/½/¼) decoded in vanilla-rice-pudding-with-dried-cranberries (logged in review-todo). frozen-key-lime-pie references a third-party image by URL (no binary, per NOTICE.md). |
| 2026-06-22 | honey-spice-cake (Cakes) | fabrication | Catch | verbatim check | Draft prefixed a step with a sub-recipe label ('Honey Whipped Cream:') not contiguous in the source. Caught and removed before commit. |
| 2026-06-22 | chocolate-nut-upside-down-cake (Cakes) | fabrication | Catch | verbatim check | Draft prefixed two steps with section labels ('Make the caramel:'/'Make the cake:') not contiguous in the source. Caught and removed before commit. |
| 2026-06-22 | Cakes category (86 recipes, chunks 1-7) | — | n/a | import | All ingredients/steps confirmed verbatim (curly/straight quote and en/em-dash glyphs normalized). Source defects flagged in review-todo (missing units; truncations; an embedded second recipe). ~15 recipes attributed to external sources marked `adapted`. |
| 2026-06-22 | Cookies & Bars parser (55 posts) | omission | Catch | audit before commit | A heuristic parser mis-classified ingredient/step boundaries on the messier posts (yields read as ingredients, sub-section headers leaking into lists, unheadered ingredient blocks landing in steps). Caught at the audit pass; discarded the heuristic output and authored the partition by hand from the cleaned source, then machine-verified every line verbatim. No mis-classified output reached a commit. |
| 2026-06-22 | Cookies & Bars category (56 recipe files from 55 posts) | — | n/a | import | All ingredients/steps/headnotes/yields machine-confirmed verbatim against the WXR (substring check over the whitespace-normalized source). Source defects flagged in review-todo (truncated/incomplete methods; missing ingredient names; a step ingredient not in the list; a glued ingredient line). `almond-and-cranberry-biscotti` split into two recipes (+ `basic-biscotti`) per the owner's multi-recipe rule. ~9 recipes attributed to external sources marked `adapted`; one residual `Â°` mojibake decoded to `°`. |
| 2026-06-22 | Main Courses category (55 recipe files from 54 posts) | — | n/a | import | All ingredients/steps/headnotes/yields machine-confirmed verbatim against the WXR. Emeril's Essence (a "recipe follows" seasoning duplicated in `brisket` and `sweet-and-spicy-asian-drumsticks`) split once into `sauces-rubs/emerils-essence-creole-seasoning` and cross-referenced from both, per the multi-recipe rule. Several glued source ingredient lines (corn-risotto's entire list on one line; pairs in roast-sticky-chicken, shish-tawook, veggie-balls) were separated with content unchanged (each piece confirmed a verbatim substring). Source defects flagged in review-todo (missing ingredient names; a glued/garbled step; an incomplete method). ~7 recipes attributed to external sources marked `adapted` (Bobby Flay, Emeril Lagasse, The Meatball Shop, Leah Koenig). A truncated WP post title (`...Shallot Sa`) restored from the body heading. |
| 2026-06-22 | Glaze/marinade forks, Main Courses (16) | — | n/a | import | Extracted glazes/marinades into standalone recipes per owner rule; each kept inline in its parent too, with two-way links. All fork ingredients/steps machine-verified verbatim subsets of the parent posts. Two near-identical honey glazes merged into one shared recipe. |
| 2026-06-22 | Component forks, Main Courses rd2 (12) | — | n/a | import | Extracted remaining accompanying components (rubs, pan/finishing sauces, salsa verde, gremolata, paste) into standalone recipes per the owner's expanded rule; each kept inline in its parent with two-way links. All verbatim-verified subsets of parent posts. |
| 2026-06-23 | Component forks, Cakes (52) | — | n/a | import | Extracted 52 dessert components (frostings, glazes, fillings, streusels, ganache, curds, syrups, sauces, icings, whipped creams) into standalone Desserts recipes per the owner's expanded rule; each kept inline in its parent cake with two-way links. All verbatim-verified subsets of parent posts. Caught a slug collision pre-commit (lemon-curd) and qualified the fork slug; the existing desserts/lemon-curd recipe was restored intact. |
| 2026-06-23 | Component forks, Cookies & Bars (11) | — | n/a | import | Extracted 11 dessert components (cream-cheese/cheesecake fillings, a lemon cheesecake custard, peanut butter frosting, chocolate ganache, caramel-pecan topping, and the cranberry-Amaretto bars' filling/almond-coconut topping/almond sugar glaze) into standalone Desserts recipes per the owner's expanded rule; each kept inline in its parent bar with two-way links. All verbatim-verified subsets of parent posts. Reserved-portion streusel/crumb toppings and plain melt-and-drizzle chocolate coatings left inline-only as non-forkable. The pre-existing brownie-bottom butter/shortening source defect (already in review-todo) remains preserved; its plain drizzle was not forked. |
| 2026-06-23 | Component forks, smaller imported categories (9) | — | n/a | import | Extracted 9 components from Pies/Seafood/Desserts (blueberry sauce, two whipped creams, two crumble toppings, a lemon curd, a lemon glaze, a lemon filling → Desserts; a caper-dill marinade → Sauces & Rubs); each kept inline in its parent with two-way links. All verbatim-verified subsets of parent posts. Doughs/batters, pie/tart primary fillings, crusts, mousses, cobbler/tiramisu bodies, and serving suggestions left inline-only as non-forkable. Breads/Muffins/Drinks yielded no forkable accompaniments. |
| 2026-06-23 | Salads category (25 recipes) | — | n/a | import | All ingredients/steps/headnotes/tails/yields machine-confirmed verbatim against the WXR (substring check over whitespace-normalized source). Glued/dual source lines split into separate verbatim bullets (e.g. quinoa-tabbouleh "1/4 cup lemon juice 3 tomatoes, diced"); leading source step numbers ("1.", ".") stripped so the renderer numbers once. `mediterranean-chickpea-salad` had quantities inline in prose steps (no ingredient list); list reconstructed from verbatim step substrings and disclosed in notes. `2413` H1 trailing period dropped for MD026 (title kept verbatim). Source quirk flagged in review-todo (grilled-italian-vegetables ingredient herbs vs step "thyme"). |
| 2026-06-23 | Salads component forks (9) | — | n/a | import | Extracted 9 dressings/vinaigrettes/marinade/pesto into Sauces & Rubs per the fork rule; each kept inline in its parent salad with two-way links. Spinach Pesto handled as a multi-recipe split (parent references "1 recipe pesto (following)"). All verbatim-verified subsets of parent posts. Integrated 3-ingredient whisk dressings and store-bought pesto left inline-only. |
| 2026-06-23 | Passover category (21 recipes) | quantity | Catch | import verify | All ingredients/steps/headnotes/tails/yields machine-confirmed verbatim against the WXR. Caught a temperature transcription error: a Symbol-font degree glyph (U+F0B0) in flourless-chocolate-cake rendered invisibly in the source dump (transcribed as "350F"); the verify substring check flagged the mismatch, and `clean()` was extended to decode U+F0B0→"°" (consistent with the existing Â°→° fix) so the temperature is correct. Glued step labels (passover-brownies) and step-number prefixes stripped/handled. Source defect flagged in review-todo (flourless-chocolate-cake "½ granulated sugar", missing unit). Attributions recorded for strawberry-mousse (Family Circle) and schmaltz-and-gribenes (Second Ave Deli). |
| 2026-06-23 | Passover component forks (5) | — | n/a | import | Extracted a glaze, a filling, two whipped-cream/glaze toppings (→ Desserts) and a marinade (→ Sauces & Rubs) per the fork rule; each kept inline in its parent with two-way links. All verbatim-verified subsets of parent posts. Cake/cookie/kugel bodies, crusts, the marble batters, the tart's primary mango mousse, and plain melt-and-drizzle chocolate left inline-only. |

## Running tally

| Class | Catches | Escapes |
| --- | --- | --- |
| quantity | 1 | 0 |
| fabrication | 3 | 0 |
| omission | 1 | 0 |
| provenance | 0 | 0 |
| scope | 0 | 0 |
| image | 0 | 0 |
| assertion | 0 | 0 |
| other | 1 | 0 |

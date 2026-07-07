<!-- meta: title="Changelog" | type="changelog" | archive="blimacake" -->
# Changelog

All notable changes to this archive are recorded here. The format is based on
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/). Every pull request
adds an entry; there is no skip path (see
[`.claude/rules/change-tracking.md`](.claude/rules/change-tracking.md)).

Recipe imports are logged both here (summary) and in
[`.working/import-log.md`](.working/import-log.md) (per-recipe detail).

## [Unreleased]

### Added

- **Static site: GitHub Pages deploy workflow and custom domain (ADR 0003, PR 4 of the
  site phase).** Added [`.github/workflows/pages.yml`](.github/workflows/pages.yml),
  which builds the Eleventy site and Pagefind index and publishes it to GitHub Pages,
  and a `CNAME` (`new.blimacake.com`) shipped in the built site. Deploys run on
  pushes to `main` that touch the site or recipes, and on manual dispatch. Added
  [`docs/site-deploy.md`](docs/site-deploy.md) with the one-time owner setup (make the
  repo public, set Pages source to GitHub Actions, DNS `CNAME` for
  `new.blimacake.com` pointing at `jposluns.github.io`, custom domain and HTTPS) and
  a note on moving the apex domain later. The deploy step needs Pages enabled first;
  until then it will fail by design.

- **Static site: SEO and Recipe structured data (ADR 0003, PR 3 of the site phase).**
  Each recipe page now carries schema.org `Recipe` JSON-LD (name, author, category,
  ingredients, step-by-step instructions, keywords, yield, and image) so search
  engines can show rich results. Added canonical, Open Graph, and Twitter-card meta to
  every page (recipe pages use their own photo and an `article` type; other pages use
  the biscotti image). Added a generated `sitemap.xml` (507 URLs) and `robots.txt`
  pointing at it. All absolute URLs use the `new.blimacake.com` domain.

- **Static site: full-text search (ADR 0003, PR 2 of the site phase).** Added a
  `/search/` page powered by [Pagefind](https://pagefind.app/), a static search index
  built from the site output (`npm run build` now runs `eleventy && pagefind`). Only
  recipe pages are indexed (`data-pagefind-body`), with a Category filter, clean result
  titles and thumbnails, and highlighted matches. Search assets are self-hosted in the
  generated bundle (no external requests). Verified locally: 487 recipes indexed, and a
  query returns matching recipes with photos.

- **Static site: scaffold, data layer, and first theme (ADR 0003, PR 1 of the site
  phase).** An [Eleventy](https://www.11ty.dev/) site under `site/` that generates a
  recipe-blog website from the existing Markdown: a landing page led by the biscotti
  feature image, category pages, per-recipe pages (photo, ingredients, method, tags,
  source link), and a tag index. The recipes are read (never written) by
  `site/_lib/load.js`; the build is a view over the source of truth. Added
  `eleventy.config.js`, `package.json` (Eleventy, gray-matter, markdown-it), a light
  warm theme in `site/assets/style.css`, and `_site/` to `.gitignore`. Verified: 487
  recipe pages and 16 category pages build, all referenced photos copy (jpg, png,
  webp, avif, gif), and 0 broken internal links. Search (Pagefind), SEO/JSON-LD, and
  the Pages deploy workflow with the `new.blimacake.com` domain follow in later
  PRs. ADR 0003 moved to Accepted with the owner's decisions recorded.

- **Automated e-book release workflow
  ([`.github/workflows/release.yml`](.github/workflows/release.yml)).** Publishing
  the cookbook as a GitHub Release is now a one-step action: push a tag named
  `cookbook-*` (for example `cookbook-2026-07`), or run the **release-ebook** workflow
  from the Actions tab and supply the tag. The workflow rebuilds `BlimaCake.epub` from
  the current Markdown (deterministic build; PyYAML + Pillow) and attaches it to the
  release, so the released file always matches the recipes. It uses a scoped
  `contents: write` permission and does not touch the existing validation gates. The
  maintainer note in [`docs/about-this-archive.md`](docs/about-this-archive.md) was
  updated to describe it.

- **Static-site phase proposal ([ADR 0003](docs/adr/0003-static-site-phase.md)).**
  A scoped, owner-facing proposal to present the archive as a friendly recipe-blog
  website generated from the same Markdown and hosted on GitHub Pages: goal, options
  (Jekyll / Eleventy / Hugo / Astro) with a recommendation, proposed PR breakdown,
  guardrails carried from ADR 0001/0002, a rough effort estimate, and open questions
  (domain, search, theme, analytics). Status is Proposed; nothing is built. Linked
  from [`docs/about-this-archive.md`](docs/about-this-archive.md). Also added a
  maintainer note there on publishing `BlimaCake.epub` as a versioned GitHub Release.

- **Guest-facing front door for going public.** Rewrote the root `README.md` to
  welcome non-technical readers first: a short welcome with Blima's biscotti, then
  clear paths to read the cookbook (download + install guide), browse the recipes
  (by category or tag), the "BlimaCake" story, and plain-language rights. Added
  [`docs/read-the-cookbook.md`](docs/read-the-cookbook.md), a step-by-step guide to
  opening `BlimaCake.epub` on Apple Books, Kindle, Kobo, Google Play Books, and other
  readers, and [`docs/about-this-archive.md`](docs/about-this-archive.md), which now
  holds the technical/provenance/tooling detail moved out of the README so it stays
  available without crowding the front page. Aligned the `NOTICE.md` contact to
  `jeff@posluns.ca`.

- **`tools/normalize_dashes.py` house-style guard.** Fails if any en dash (U+2013)
  or em dash (U+2014) appears in a `*.md` or `*.py` file, so the "no en/em dashes"
  convention cannot silently regress. (The guard stores the two characters via
  `chr()` so the file itself contains no literal dash.)

- **Distributable EPUB e-book + generator (`tools/build_epub.py`).** A
  ready-to-sideload `BlimaCake.epub` now lives at the repo root for
  Kindle/Kobo/Apple Books. It gathers the recipes by category (taxonomy order,
  alphabetised within each), with a navigable EPUB3 table of contents, downscaled
  photos, and a cover featuring Blima's signature biscotti. Component "fork"
  sub-recipes are excluded by default (they appear inline in their parents);
  `--include-forks` / `--no-images` toggle that. The builder is deterministic and
  uses only the standard library plus Pillow (no pandoc); the reader-facing text
  is each recipe's body (curation-internal frontmatter `notes` are not printed).
  Output validated: EPUB3 with `mimetype` stored first, well-formed XHTML
  throughout, and all manifest hrefs present.

- **`tools/check_step_values.py`: cook-from value guard for the readability pass.**
  Compares the multiset of value tokens (numbers, fractions, inline metric
  conversions, °F/°C) in each recipe's `steps:` between a git base ref (default
  `main`) and the working tree, failing if any quantity/temp/time/size was added,
  dropped, or changed. Pure rephrasing leaves these identical, so it catches any
  accidental cook-from change that CI can't see. Run per category before each
  readability PR.

- **Light metadata on every non-recipe doc (curation phase).** Added an invisible
  HTML-comment metadata block (`<!-- meta: title="…" | type="…" | archive="blimacake" -->`)
  to the top of every documentation file (READMEs, CHANGELOG, ADRs, rule modules,
  governance, working logs, the recipe index pages). It renders cleanly (invisibly)
  on GitHub yet is grep-searchable, giving the repo a consistent, machine-readable
  doc layer alongside recipe `tags`. Authored docs are stamped by the idempotent
  `tools/add_doc_metadata.py` (which skips files that carry their own YAML
  frontmatter, e.g. GitHub issue templates); the generated recipe index pages get
  their block from `tools/gen_readmes.py` / `tools/tag_recipes.py`. Recipe pages keep
  their structured YAML frontmatter and are untouched.

- **Controlled tags on every recipe + a tag index (curation phase).** Added a
  controlled tag vocabulary (`_meta/tags.yml`, faceted: course / ingredient /
  technique / occasion) and a deterministic, idempotent tagger
  (`tools/tag_recipes.py`) that assigns tags from evidence in each recipe (its
  category, title, ingredients, and steps), never invented. All 487 recipes now
  carry `tags` (70 distinct tags in use). Generates `recipes/tags.md`, a
  searchable index grouped by facet, linked from `recipes/README.md`. The
  frontmatter validator (`tools/validate_frontmatter.py`) now rejects any tag
  not in the vocabulary, so the vocabulary file is the single source of truth.
  Re-running the tagger is a no-op.

- **Re-categorized borderline recipes (curation phase).** Moved recipes filed under
  a less-fitting category to their natural home: `butterscotch-sauce` → Desserts;
  `prune-cake`, `blueberry-ricotta-breakfast-cake`, `lemon-blueberry-yogurt-loaf` →
  Cakes; `blueberry-muffins` → Muffins. Each move updates the folder, the
  `categories` frontmatter, `_meta/source-map.csv`, `_meta/media-map.csv`, and the
  regenerated README indexes. No recipes are fork parents, so no cross-links broke;
  `source_url`/`wp_guid` are unchanged (provenance intact).

- **Inline metric measurements on every recipe (curation phase).** Added a
  deterministic, idempotent converter `tools/add_measurements.py` and ran it over
  all recipes: every ingredient/step measurement now shows its metric equivalent
  inline: volume → ml/L, weight → g/kg, °F → °C, pan inches → cm
  (dimension-preserving and exact; no volume→weight density estimation). ~9,800
  conversions across 483 recipes. Frontmatter and body stay in sync; re-running
  the tool is a no-op. Converter QA caught and fixed (pre-commit) U+2044
  fraction-slash parsing, temperature double-conversion, and abbreviation-period
  spacing, so no incorrect conversion reached `main`.

- **Curation phase opened (ADR 0002).** Recorded the owner's decision that, with
  the verbatim import complete, a defined set of post-import edits is sanctioned
  (inline metric+imperial conversions, logged corrections of clear defects,
  controlled tags, re-categorization). Reframed `.claude/rules/import-fidelity.md`
  with a "Curation discipline" section and noted the phase in `CLAUDE.md`. The
  verbatim baseline remains preserved in the WXR + git history; CI gates are
  unchanged.

- **Browsing indexes for the recipe archive.** Generated a top-level
  `recipes/README.md` (all 16 categories with counts + a preview thumbnail) and a
  `README.md` inside each category (every recipe as a title link + thumbnail). In
  Desserts and Sauces & Rubs, component "forks" are annotated inline with a link to
  the dish they were extracted from. Added a reusable generator
  [`tools/gen_readmes.py`](tools/gen_readmes.py) that builds all of these from recipe
  frontmatter (re-run after adding recipes), a "Browse the recipes" pointer in the
  root `README.md`, and the missing `cookies-bars` / `main-courses` labels to
  `_meta/taxonomy.yml`.

- Marked Phase 1 import complete in `.working/resume.md` (all 16 categories imported;
  487 recipes; remaining work is owner review of flagged source defects).

- **Breakfast & Brunch category imported (11 recipes) + 1 component fork.** Imported
  all 11 Breakfast & Brunch posts (`recipes/breakfast-brunch/`) from the WXR export,
  quote-verified verbatim, with their available images; added the `breakfast-brunch`
  entry to `_meta/taxonomy.yml`. **This completes the Phase 1 category imports; all
  16 recipe categories are now imported.** Extracted 1 component → `recipes/desserts/`
  (the cinnamon-pecan sticky-bun filling), kept inline in its parent and cross-linked.
  The `mom's granola` post (WordPress slug URL-encodes a curly apostrophe) was
  imported under the clean ASCII slug `moms-granola`, with its image renamed to match
  and the original slug preserved in `source_url`. `blueberry-ricotta-breakfast-cake`
  (Ina Garten) and `blueberry-muffins` (Joanne Chang / Flour Bakery) carry `adapted`
  attributions. All ingredients/steps machine-verified verbatim against the source.

- **Sauces & Rubs category imported (12 recipes).** Imported the 12 actual Sauces &
  Rubs category posts (`recipes/sauces-rubs/`) from the WXR export, quote-verified
  verbatim: BBQ sauces, a piri-piri sauce, butterscotch sauce, apple butter, two
  spice rubs (Magic Dust, Spice Rub), an herb pesto, and a Szechuan peanut sauce.
  These are standalone sauces/rubs (no further forking). `better-bbq-sauce-than-
  yours-2` carries a Bobby Flay `adapted` attribution. The category already held the
  glaze/rub/sauce *forks* extracted from other dishes; these 12 are the category's
  own posts. All ingredients/steps machine-verified verbatim against the source.

- **Soups category imported (14 recipes) + 2 component forks.** Imported all 14
  Soups posts (`recipes/soups/`) from the WXR export, quote-verified verbatim, with
  their available images; added the `soups` entry to `_meta/taxonomy.yml`. Extracted
  2 savory sub-recipes → `recipes/sauces-rubs/` (a warm clam salad from the potato
  soup, and grilled-cheese croutons from the tomato soup), each kept inline in its
  parent and cross-linked both ways. `potato-soup-with-warm-clam-salad` (Michael
  Chiarello), `tomato-soup-with-grilled-cheese-croutons` (Barefoot Contessa), and
  `creamy-cream-less-cauliflower-soup` (America's Test Kitchen) carry `adapted`
  attributions from their source headnotes. All ingredients/steps machine-verified
  verbatim against the source.

- **Side Dishes category imported (18 recipes) + 2 component forks.** Imported all
  18 Side Dishes posts (`recipes/side-dishes/`) from the WXR export, quote-verified
  verbatim, with their available images; added the `side-dishes` entry to
  `_meta/taxonomy.yml`. Extracted 2 components → `recipes/sauces-rubs/` (a
  balsamic-Dijon vinaigrette from the toasted-couscous dish, and a buttered
  raisin-almond topping from the rice pilaf), each kept inline in its parent and
  cross-linked both ways. Integral finishing butters and pickling brines were left
  inline-only. All ingredients/steps machine-verified verbatim against the source.

- **Appetizers category imported (19 recipes) + 7 component forks.** Imported the
  19 remaining Appetizers posts (`recipes/appetizers/`) from the WXR export,
  quote-verified verbatim, with their available images; added the `appetizers`
  entry to `_meta/taxonomy.yml`. The Appetizers `salsa-verde` post (a basil-parsley
  dipping sauce) is imported as `italian-salsa-verde` to avoid colliding with the
  existing `salsa-verde` (a different salsa forked from a Main Course); its original
  WP slug is preserved in `source_url`. Extracted 7 savory components → `recipes/
  sauces-rubs/` (spicy chickpeas, two tomato/sweet-and-sour sauces, a stuffed-cabbage
  sauce, two Greek-wings marinade/finishing sauces, a balsamic herb marinade), each
  kept inline in its parent and cross-linked both ways. `pecan-meatballs` (The Chew)
  and the Ottolenghi pepper salad carry `adapted` attributions. All ingredients/steps
  machine-verified verbatim against the source.

- **Passover category imported (21 recipes) + 5 component forks.** Imported all 21
  Passover posts (`recipes/passover/`) from the WXR export, quote-verified verbatim,
  with their available images; added the `passover` entry to `_meta/taxonomy.yml`.
  Extracted 5 accompanying components, kept inline in their parent and cross-linked
  both ways: an espresso chocolate glaze (chocolate-idiot-cake), a maple-pecan-coconut
  filling (passover-pecan-bars), two whipped-cream/glaze toppings (easy-flourless and
  flourless chocolate cakes) → `recipes/desserts/`; and a vinegar-paprika marinade
  (roast-chicken-with-vegetables) → `recipes/sauces-rubs/`. `strawberry-mousse`
  (Family Circle) and `schmaltz-and-gribenes` (The Second Ave Deli) carry `adapted`
  attributions from their source headnotes. All ingredients/steps machine-verified
  verbatim against the source.

- **Salads category imported (25 recipes) + 9 component forks.** Imported the 25
  remaining Salads posts (`recipes/salads/`) from the WXR export, quote-verified
  verbatim, with their already-downloaded images. Applied the fork rule during
  import: extracted 9 accompanying dressings/vinaigrettes/marinade/pesto into
  standalone `recipes/sauces-rubs/` recipes (quinoa-spinach, barley-grape lemon,
  honey-lime-cumin, mirin-sesame-lime, pearl-couscous, portobello caesar, arugula-
  mushroom dressings; super-coleslaw hot marinade; and the Spinach Pesto sub-recipe,
  a multi-recipe split), each kept inline in its parent salad and cross-linked both
  ways. Simple integrated dressings (3-ingredient whisks, store-bought pesto) left
  inline-only. All ingredients/steps machine-verified verbatim against the source.

- **Components as standalone recipes (smaller imported categories).** Extracted 9
  accompanying components from the Pies, Seafood, and Desserts categories: a
  blueberry sauce and a sweetened whipped cream (blueberry-ice-cream-pie), two
  crumble toppings (sour-cherry-crisp, peach-and-blueberry-crisp), a lemon curd
  (lemon-pudding-cake), a lemon glaze (lemon-yogurt-cake), a lemon filling
  (the-very-best-lemon-squares), and a whipped cream topping (frozen-key-lime-pie)
  → `recipes/desserts/`; plus a savory caper & dill marinade (salmon-with-capers-
  and-dill) → `recipes/sauces-rubs/`. Each kept inline in its parent and
  cross-linked both ways. Not forked: doughs/batters, pie and tart primary
  fillings, crusts, and serving suggestions. All ingredients/steps machine-verified
  verbatim against the source posts.

- **Dessert components as standalone recipes (Cookies & Bars).** Per the owner's
  fork rule, extracted 11 components from the Cookies & Bars category into
  standalone `recipes/desserts/` recipes (cream-cheese/cheesecake fillings, a
  lemon cheesecake custard, a peanut butter frosting, a chocolate ganache, a
  caramel-pecan topping, and the cranberry-Amaretto bars' filling, almond-coconut
  topping, and almond sugar glaze), each kept inline in its parent bar and
  cross-linked both ways. Reserved-portion streusel/crumb toppings (no distinct
  ingredient list of their own) and plain melt-and-drizzle chocolate coatings
  were left inline-only as non-forkable. The `creamy-lemon-squares` filling
  inherits its parent's `adapted` (Anna Olson) attribution. All fork
  ingredients/steps machine-verified verbatim against the source posts.

- Session handoff: `.working/resume.md` (continuation guide) plus the import
  generators (`.working/import-tools/`) and authored data files
  (`.working/import-data/`), so a fresh session can resume the Phase 1 import.

- **Dessert components as standalone recipes (Cakes).** Per the owner's expanded
  fork rule, extracted 52 cake components (frostings, glazes, fillings,
  streusels/crumb toppings, ganache, curds, syrups, sauces, icings, whipped
  creams) into `recipes/desserts/` (a "fork" each), kept inline in the parent
  cake and cross-linked both ways. Adapted attributions inherited (Rose Levy
  Beranbaum, David Lebovitz, Richard Sax, Epicurious, ATK, Cook's Illustrated,
  Macrina, Dorie Greenspan, A Pretty Life). All fork ingredients/steps
  machine-verified verbatim against the source posts.

- **Accompanying components as standalone recipes (Main Courses, round 2).** Per
  the owner's expanded rule (rubs, sauces, salsa verde, and any accompanying
  component), extracted 12 more forks into `recipes/sauces-rubs/` (spice rubs,
  finishing/pan sauces, a soy-wasabi sauce, salsa verde, gremolata, and a black-
  bean paste), each kept inline in its parent and cross-linked both ways. The
  chicken spice rub shared by `honey-barbecued-chicken` and `2185` is one shared
  recipe. All verbatim-verified.

- **Glazes & marinades as standalone recipes (Main Courses).** Per the owner's
  rule, extracted 16 glaze/marinade/sauce "forks" into `recipes/sauces-rubs/`,
  each noting its origin dish; the glaze/marinade also **remains inline** in the
  parent recipe, and every parent now links to the standalone version. The two
  near-identical honey glazes (`honey-barbecued-chicken`, `2185`) were merged
  into one shared `honey-barbecue-glaze` referenced by both. All fork
  ingredients/steps machine-verified verbatim against the source posts.
- Phase 1 **Main Courses** category completed (55 recipe files from 54 posts).
  All ingredients, steps, headnotes and yields machine-verified verbatim against
  the WXR. Per the multi-recipe rule, **Emeril's Essence** (a "recipe follows"
  seasoning duplicated in `brisket` and `sweet-and-spicy-asian-drumsticks`) was
  split once into `recipes/sauces-rubs/emerils-essence-creole-seasoning` and
  cross-referenced from both. ~7 recipes credited to external sources are marked
  `rights: adapted` (Bobby Flay, Emeril Lagasse, The Meatball Shop, Leah Koenig).
  17 images archived in-repo; `chicken-thigh-osso-bucco` is text-only (image gone
  upstream); `salmon-with-brown-sugar-and-mustard-glaze` and `3998` reference
  third-party images by URL only. `mashed-potatoes-and-sheppard%e2%80%99s-pie`
  got a clean ASCII slug (original `source_url` preserved); the truncated WP
  title "…Shallot Sa" was restored from the body. Source defects preserved-and-
  flagged in `.working/review-todo.md`.

- Phase 1 **Cookies & Bars** category completed (56 recipe files from 55 posts).
  All ingredients, steps, headnotes and yields machine-verified verbatim against
  the WXR. Per the standing multi-recipe rule, `almond-and-cranberry-biscotti`
  was split into two recipes (it contained a second "Basic Recipe" biscotti, now
  `basic-biscotti`) with reciprocal cross-references. ~9 recipes credited to
  external sources are marked `rights: adapted` (Ina Garten, Anna Olson, Dorie
  Greenspan, Alice Medrich, Cook's Illustrated, Christina Tosi/Milk Bar, Momofuku
  Milk Bar, Food & Wine, Rodelle). 22 images archived in-repo;
  `blueberry-streusel-bars-with-lemon-cream-filling` is text-only (image gone
  upstream) and `rodelle-gooey-fudge-brownies` references a third-party image by
  URL only. Source defects preserved-and-flagged in `.working/review-todo.md`.
- Split the second recipe out of the Perfect Cheesecake post: the author's own
  sour cherry pie filling is now its own recipe
  (`recipes/sauces-rubs/cherry-pie-filling`), cross-referenced from
  `recipes/cakes/perfect-cheesecake`, per the standing rule to split
  multi-recipe pages and link them. Resolves the corresponding
  `.working/review-todo.md` item.
- Phase 1 **Cakes** category completed (88 recipes; 86 imported here plus the 2
  from the review batch). All quote-verified verbatim against the WXR. ~15
  recipes credited to external sources are marked `rights: adapted` (Ina Garten,
  Cook's Illustrated/Country, America's Test Kitchen, Epicurious, David Lebovitz,
  Richard Sax, Rose Levy Beranbaum, Dorie Greenspan, Anna Olson, Emeril Lagasse,
  Maialino, Macrina, CakeBoss); `monicas-cheesecake` is `rights: third_party`
  (Monica). Numeric WP slugs kept where the source had no text slug (`2702`,
  `1476`); the mojibake URL slug got a clean slug
  (`caramel-topped-cheesecakes-oat-pecan-crust`) with `source_url` preserving the
  original. Three recipes are text-only (Flickr images gone upstream);
  `lemon-meringue-pavlova` references a third-party image by URL. Source defects
  (missing units, an upstream truncation, an embedded second recipe in
  `perfect-cheesecake`) are preserved verbatim and tracked in
  `.working/review-todo.md`. mojibake fractions/symbols (e.g. `peach-cake`)
  decoded to the intended characters.
- Phase 1 full image download: ran `tools/download_media.py` over the whole
  export: 143 recipe images stored (EXIF stripped, `<slug>-NN.ext`), the
  homepage biscotti branding image saved to `assets/branding/`, and the full
  `_meta/media-map.csv` ledger written. 11 third-party hot-linked images are
  recorded by reference only (no binary); 17 Flickr images are gone upstream
  (deleted/private, verified 404 against a 200 control) so those recipes are
  imported text-only (an image can be added later).
- Phase 1 **Desserts** category completed (13 recipes), incl. `lemon-curd`,
  `berry-cobbler`, `frozen-key-lime-pie`, and `hot-fudge-recipe`. One recipe
  (`frozen-key-lime-pie`) references a third-party image by URL only (no binary,
  per NOTICE.md); the WXR's mojibake fractions in
  `vanilla-rice-pudding-with-dried-cranberries` were decoded to ¾/½/¼ (logged in
  `.working/review-todo.md`).
- Phase 1 categories completed: **Drinks** (3), **Muffins** (3), **Seafood**
  (1), and **Pies** (8) imported with quote-verified text and their images.
  Three pies (`berry-yogurt-pie`, `peach-blueberry-pie`,
  `sour-cherry-pie-with-lattice-crust`) are text-only (Flickr images gone
  upstream). `sour-cherry-crisp` was reassembled from broken WP Recipe Maker
  markup to its rendered text (noted in the recipe).
- Phase 1 Breads category completed: imported the remaining 8 Breads
  (`best-banana-bread`, `pizza-hut-style-pizza-dough`,
  `double-baked-crispsclone-of-raincoast-crisps`, `chalah-bread`,
  `dakota-bread`, `zaatar-flatbreads-2`, `olive-bread`, `turkish-pide-breads`)
  with quote-verified text and their images. `dakota-bread` (From Cook's
  Country) and the Raincoast-crisps clone are marked `rights: adapted`.
- Phase 1 review batch: first 5 in-scope posts imported end to end (6 recipe
  files): `new-years-apple-challah` (Breads), `hot-italian-giardiniera` and
  `black-bean-salad-with-pineapple` (Salads), `orange-cranberry-coffee-cake`
  and `peach-blueberry-cake` (Cakes), and `julias-cranberry-sauce`
  (Sauces & Rubs). Text assembled faithfully from the WXR `content:encoded`
  with all risky fields (quantities/temps/times/yields) quote-verified and
  confirmed verbatim; 4 Flickr images downloaded (EXIF stripped, `<slug>-01.jpg`).
  Provenance recorded in `_meta/source-map.csv`, `_meta/media-map.csv`, and
  per-recipe detail in `.working/import-log.md`; `Breads`/`Salads`/`Cakes`/
  `Sauces & Rubs` categories added to `_meta/taxonomy.yml`.
- `orange-cranberry-coffee-cake`: the second recipe embedded in the original
  post ("Julia's Cranberry Sauce") split into its own recipe attributed to
  Julia (`recipes/sauces-rubs/julias-cranberry-sauce`, `rights: third_party`),
  cross-referenced from the coffee cake as an accompanying sauce.
- `.working/review-todo.md`: tracker for source defects deferred for owner
  correction: garbled ingredient lines in `hot-italian-giardiniera` (olives)
  and `peach-blueberry-cake` (peaches), both confirmed present on the public
  blimacake.com pages (not export artifacts) and preserved verbatim for now.
  `peach-blueberry-cake` has no image (the source Flickr photo is deleted/private
  upstream); per owner decision it stays text-only and an image can be added later.

- Phase 0 scaffold: repository structure, governance (`GOVERNANCE.md`,
  `CONTRIBUTING.md`), guard rails (CI validation gates, CODEOWNERS, PR
  template), Claude Code configuration (`.claude/` rules + hardened
  `settings.json`), AI hallucination tracking (`.working/`), frontmatter JSON
  Schema and recipe template, deterministic WXR importer + validator skeletons,
  and ADR 0001 recording the architecture decisions.
- Third-party content & rights handling: `NOTICE.md` (statement that some
  content may be under others' copyright + good-faith correction/takedown
  process), a "Copyright / attribution concern" GitHub issue template, a
  `rights` frontmatter field to flag known third-party items, and matching
  notes in `README.md`, `LICENSE`, and `GOVERNANCE.md`.
- `LICENSE`: full verbatim CC BY 4.0 legal code (canonical SPDX text),
  attributed to Blima Posluns, with a scope note pointing to `NOTICE.md`.
- Phase 1 groundwork: `tools/plan_media.py` resolves each recipe image to its
  best-quality source per host (WordPress upload, Flickr, third-party) with no
  network, classifies provenance/rights, and writes a reviewable
  `_meta/media-manifest.csv`. Importer (`tools/wxr_to_markdown.py`) now decodes
  HTML entities in titles/categories, excludes the "Blog of the Day" category,
  and imports posts only (never pages).
- `tools/download_media.py`: downloads recipe images per the agreed policy:
  WordPress originals and Flickr `_o` originals (photo-page lookup, size-ladder
  fallback) are stored with all metadata stripped and named `<slug>-NN.ext`;
  third-party hot-linked images are recorded by reference only (not
  redistributed). Writes the `_meta/media-map.csv` provenance ledger. Adds
  Pillow + piexif dependencies. (Network-dependent path runs once egress is
  enabled; offline resolution/EXIF-strip/naming are tested.)

### Changed

- **Documentation status refresh (post go-public and site launch).** Brought the
  project docs in line with reality now that import, curation, the e-book, the
  public-readiness pass, and the live website have all shipped and the repo is public.
  Updated `CLAUDE.md` (replaced the stale "Active work / Phase 1 in progress" section
  with a current "Project status"), `GOVERNANCE.md` (publication gate marked
  satisfied; repo public), `docs/about-this-archive.md` ("Looking ahead" replaced with
  "The website"), `docs/phase-1-runbook.md` (marked completed/historical),
  `_meta/taxonomy.yml` and `.working/resume.md` and `.working/README.md` comments,
  `.claude/rules/` notes, `docs/site-deploy.md` and the `pages.yml` header (setup
  complete), and expanded `tools/README.md` to document the curation, build, and guard
  tools. Added a superseding note to [ADR 0001](docs/adr/0001-archive-architecture.md)
  for the go-public decision (the decision record itself is left intact). Standardized
  the public contact on `jeff@posluns.ca` in `GOVERNANCE.md` and the copyright issue
  template. Added the live site link to `README.md`. No recipe content changed.

- **Site landing page: the "A few to start with" row now shows only recipes that have
  a photo** (via a new `withImage` filter), so the featured strip has no placeholder
  tiles.

- **Friendlier generated indexes and per-recipe navigation.** Each category
  README, the recipe index (`recipes/README.md`), and the tag index
  (`recipes/tags.md`) now open with a short welcome line and a navigation row
  linking Home, all recipes, the tag index, and the downloadable cookbook, so a
  visitor can move around the archive without editing URLs. Added
  [`tools/add_breadcrumbs.py`](tools/add_breadcrumbs.py), an idempotent,
  value-guarded tool that inserts a breadcrumb (Home / All recipes / category)
  just under the title of every recipe page (all 487), and ran it. The breadcrumb
  renders as links on GitHub and is stripped from the EPUB build (`build_epub.py`
  ignores the `<!-- nav -->` marker), so the e-book is unchanged in content. No
  cook-from value, ingredient, or method text was touched.

- **EPUB title/about-page typography fixes.** Disabled automatic hyphenation
  (`hyphens: none`) and wrapped the domain in a no-break span so it can no longer
  wrap as "bli-macake.com"; matched the licence-block font size to the body text on
  the title page (it was noticeably smaller); set an explicit centered alignment on
  the title (some readers were left-justifying it); and reduced the title page's
  overall footprint (smaller heading, tighter margins) so the story and licence sit
  together rather than spilling the licence onto its own screen.

- **EPUB title-page rights note expanded.** Replaced the terse rights line with a
  fuller, warmer passage: how Blima gathered recipes from many places (cookbooks,
  magazines, friends, family, the web) and tried, adjusted, and made each her own to
  the taste of her, her friends, and her family; the plain-language CC BY 4.0
  explanation; and a clearer takedown note stating that some items may still belong
  entirely to another author, that the AI which compiled the e-book could not always
  identify a recipe's origin, and that anyone recognizing their copyrighted content
  can write to `jeff@posluns.ca` to have it removed from the next version.

- **EPUB renamed to `BlimaCake.epub` and its title page reworked.** Renamed the book
  file from `Blima-Cake-Recipes.epub` to `BlimaCake.epub` (updated the `--out` default
  and README references). The title page now tells the origin story ("Why BlimaCake?":
  Jeff's schoolfriends asking for "Blima cake", which ran together into one word) and
  moves the licence to the bottom of the page with a plain-language explanation: what
  CC BY 4.0 means (free to copy, share, print, adapt, even commercially, with credit to
  Blima Posluns), a note that not everything originates here (many items were posted on
  blimacake.com with unknown origin), and a takedown contact (`jeff@posluns.ca`).

- **Removed all en/em dashes repo-wide; replaced with proper grammar.** Swept every
  `*.md` and `*.py` file (recipes, docs, working logs, tool source, and the generated
  index READMEs) so the archive and the EPUB use ordinary hyphens where a hyphen is
  required and proper punctuation (commas, semicolons, colons, parentheses, separate
  sentences) elsewhere, never en or em dashes. Numeric ranges became "45 to 50";
  measurement-conversion ranges use a hyphen ("(75-90 ml)"); compound modifiers use a
  hyphen ("golf ball-size"); em-dash asides became commas/semicolons/colons per context
  (no comma splices). This includes Blima's verbatim headnotes, ingredient descriptors,
  and steps (owner-approved), a punctuation-and-grammar-only edit: verified that **no
  number, quantity, unit, temperature, time, or yield changed anywhere** (per-recipe
  number multisets identical to `main`; `check_step_values` reports no drift), that
  frontmatter `steps:` still equals each body list, and that `add_measurements` now emits
  hyphens for future conversions. Regenerating the indexes also synced 4 recipes' tags
  that were stale from earlier reconstructions (prune-cake +cinnamon,
  chocolate-chunk-cookies +baked, rodelle-gooey-fudge-brownies +vanilla,
  honey-barbecued-chicken +grilled) and the EPUB was rebuilt (0 dashes inside it). The
  original punctuation remains in git history and the WXR. Enforced going forward by
  `tools/normalize_dashes.py`.

- **EPUB table of contents, sectioning, and cross-references reworked.** Replaced the
  nested auto-numbered lists (which double-numbered sections and items) with explicit
  three-level locators baked into the text, `S.b.i`, e.g. `4.c.3` (section · bucket
  letter · item), and turned off list auto-numbering. Big categories are sub-bucketed
  alphabetically by title first letter (deterministic; a prototype confirmed thematic
  ingredient grouping neither caps section size nor avoids large "other" buckets, so it
  was not used). Component forks are now **included** in the book: savory forks appear in
  *Sauces & Rubs*, and the 76 sweet forks (frostings/glazes/fillings/streusels/…), which
  are otherwise orphaned under Desserts, get their own **"Frostings, Fillings & Toppings"**
  section, sub-grouped by component type, placed right after Desserts. Each fork stays
  printed inline in its parent recipe **and** is listed on its own, cross-referenced by
  locator both ways (parent → component, component → parent) in the Contents and on the
  pages. Locators also show on each recipe heading. Book now covers all 487 recipes across
  17 sections; the `--include-forks` flag is removed (forks are always included).

- **EPUB cover wording.** Removed the "her signature biscotti" caption and changed
  the tagline from "Recipes by Blima Posluns" to "Tried & tasted by Blima, friends
  and family." (on both the cover image and the title page); rebuilt the book.

- **Session handoff updated (`.working/resume.md`).** Recorded that the
  instruction-readability pass is complete across all 16 recipe categories, and
  logged the additional verbatim source defects it surfaced in `review-todo.md`.

- **Instruction readability pass: Desserts (90 recipes; 52 edited).** Rephrased/
  re-segmented the methods across the category (two halves); run-on steps split,
  glued words/typos fixed ("set it it aside", "1cup", "bowl of sand mixer",
  "small pot the place"), comma-splices repaired, and `###` method sub-headings
  flattened into a single numbered list with folded "To make the …" lead-ins
  (e.g. lemon-pudding-cake). 38 already-clean single-step component forks were
  left as-is. All quantities/temps/times/sizes and inline metric conversions
  verbatim (value guard clean across all 90); cross-link footers to parent
  recipes, Source-reference blocks, notes, and source typos left intact. Several
  source defects left verbatim and flagged in `review-todo.md`
  (sour-cherry-crisp-topping "whisk together all the crumble topping";
  brownie-bottom-cherry-cheesecake-filling orphan "remaining" eggs;
  coffee-cake-walnut-filling "raisons"; hawaiian-tart "275 F"; lemon-pudding-cake
  nested conversion). Per curation rule 6. This completes the readability pass
  across every recipe category in the archive.

- **Instruction readability pass: Cakes (91 recipes).** Rephrased/re-segmented the
  methods across the whole category (worked in two halves); run-on steps split,
  `###` method sub-headings flattened into a single numbered list with "To make
  the …" lead-ins, and body numbered lists synced to the frontmatter `steps:`
  values where they had drifted. All quantities/temps/times/pan sizes and inline
  metric conversions verbatim (value guard clean across all 91); Source-reference
  footers, reconstructed-step markers, cross-link lines, notes, and the separate
  `### Tips` list (strawberry-swiss-roll) left intact; source typos (e.g. "beat 4
  eggs eggs") preserved verbatim. Per curation rule 6.

- **Instruction readability pass: Sauces & Rubs (56 of 64 recipes).** Rephrased/
  re-segmented the methods of the fork recipes (two halves); run-on steps split,
  section labels folded into lead-ins, glued words/typos fixed ("smooth.Pesto"). 8
  recipes that were already a single clean step were left as-is. All quantities/temps/
  times verbatim (value guard clean); cross-link lines and the emerils-essence Source
  reference footer left intact. A bare "350" oven temp (sweet-and-tangy-bbq-sauce) was
  left verbatim and flagged in `review-todo.md`. Per curation rule 6.

- **Instruction readability pass: Cookies & Bars (55 of 56 recipes).** Rephrased/
  re-segmented the methods (two halves); run-on steps split, section/exclamation labels
  folded into lead-ins, clear typos fixed ("stand ixer"→"stand mixer"). All
  quantities/temps/times verbatim (value guard clean); curation footers/markers
  (brownie-bottom, chocolate-chunk inference step, berry-brownie, rodelle) left intact.
  `peanut-butter-chocolate-cookies` left verbatim (interleaved cue-step format) and two
  recipes flagged in `review-todo.md` (it + `raspberry-oat-squares` truncated branch).
  Per curation rule 6.

- **Instruction readability pass: Main Courses (54 recipes).** Rephrased/re-segmented
  the methods of all 54; run-on steps split, section labels (`FOR SAUCE:`, `Make the
  chicken:`, `Marinate salmon`, etc.) folded into lead-ins, clear typos fixed
  ("BBQ till"→"until", "final sevice"→"service", glued "garlic,2 cloves"). All
  quantities/temps/times verbatim (value guard clean); the curation Source-reference
  footers and reconstructed-method marker (chicken-with-peppers, puttanesca-pasta,
  salmon-with-soy-maple-and-wasabi, honey-barbecued-chicken) left intact. Per curation rule 6.

- **Instruction readability pass: Salads (27 recipes).** Rephrased/re-segmented the
  methods of all 27; run-on steps split, section labels folded into lead-ins, mid-sentence
  step openings fixed, small wording glitches smoothed ("with all the with all the…",
  tense). All quantities/temps/times verbatim (value guard clean). The two recipes with
  curation Source-reference footers (`grilled-italian-vegetables`, `hot-italian-giardiniera`)
  left intact. Per curation rule 6.

- **Instruction readability pass: Passover (21 recipes).** Rephrased/re-segmented the
  methods of all 21; run-on steps split, section lead-ins folded into a flat list, typos
  fixed ("Poor schmaltz"→"Pour the schmaltz", "refrigerator overnight"→"refrigerate
  overnight"). All quantities/temps/times verbatim (value guard clean). Three pre-existing
  source defects surfaced and flagged in `review-todo.md` (fresh-fruit-tart cream
  cheese/mascarpone mismatch, linzer-torte bad inline conversion, raspberry-cookies
  truncated step), left verbatim. Per curation rule 6.

- **Instruction readability pass: Appetizers (20 recipes).** Rephrased/re-segmented
  the methods of all 20; run-on steps split, section labels folded into lead-ins, typos
  fixed ("amke"→"make", "bow"→"bowl", glued "strips.now"). `baba-ganoush`'s branching
  "Continue to step N" navigation and the `yotam-ottolenghis…` Source-reference footer
  preserved. All quantities/temps/times verbatim (value guard clean). Per curation rule 6.

- **Instruction readability pass: Side Dishes (18 recipes).** Rephrased/re-segmented
  the methods of all 18; run-on steps split, section labels folded into lead-ins, clear
  typos fixed ("colainder"→"colander", "minuites"→"minutes", "rice si tender"→"rice is
  tender"). All quantities/temps/times verbatim (value guard clean). A truncated method
  (`toasted-israeli-couscous…`, couscous never cooked) was left verbatim and flagged in
  `review-todo.md`. Per curation rule 6.

- **Instruction readability pass: Soups (14 recipes).** Rephrased/re-segmented the
  methods of all 14; run-on steps split, typos fixed ("sace"→"sauce"), an empty
  "Add ," placeholder removed (no ingredient invented), second-component labels folded
  into lead-ins. All quantities/temps/times verbatim (value guard clean). A discovered
  herb mismatch (`vegetable-soup…` step "thyme" vs listed "oregano") was left verbatim
  and flagged in `review-todo.md`. Per curation rule 6.

- **Instruction readability pass: Breads (9 recipes).** Rephrased/re-segmented the
  methods of all 9; run-on steps split, stray punctuation artifacts removed, a
  fragment bake-continuation merged into its bake step (pizza dough). All
  quantities/temps/times/sizes verbatim (value guard clean), incl. preserved source
  quirks (`puree.add`, `(1 cup)`/`(3 cups)`). Per curation rule 6.

- **Instruction readability pass: Pies (8 recipes).** Rephrased/re-segmented the
  methods of all 8; run-on steps split, multi-component `###` sub-headings flattened
  into one numbered list with the component folded into the step lead-in (e.g. "To make
  the crust, …"), typos fixed ("overhand"→"overhang", "on off turns"→"on-off turns").
  All quantities/temps/times/sizes verbatim (value guard clean). Per curation rule 6.

- **Instruction readability pass: Breakfast & Brunch (7 recipes).** Rephrased/
  re-segmented the methods of all 7 (`blueberry-buttermilk-pancakes`, `ginger-lemon-jam`,
  `hash-brown-potatoes`, `hot-pepper-jelly`, `moms-granola`, `perfect-pancakes`,
  `sticky-cinnamon-buns`); run-on steps split, typos fixed (e.g. "yougurt"→"yogurt").
  All quantities/temps/times/sizes verbatim (value guard clean). Per curation rule 6.

- **Instruction readability pass: Muffins (4 recipes).** Rephrased/re-segmented the
  methods of `apple-muffins-2`, `blueberry-muffins`, `morning-glory-muffins`, and
  `sour-cream-bran-muffins` (run-on steps split into discrete steps); all
  quantities/temps/times/sizes verbatim (value guard clean). Per curation rule 6.

- **Instruction readability pass: Drinks (3 recipes).** Rephrased/re-segmented the
  methods of `ginger-lemonade`, `sour-cherry-vodka-vishnyovka`, and
  `this-is-what-sunshine-tastes-like` for grammar and clear step separation; all
  quantities/times verbatim (value guard clean). Per curation rule 6.

- **Instruction readability pass: Seafood (1 recipe).** Rephrased and re-segmented the
  method of `salmon-with-capers-and-dill` (two run-on steps → six clear steps); grammar
  and flow polished, all quantities/times/sizes (incl. `1/3 cup (80 ml)`, `9x12 pan`,
  `2 to 4 hours`, `3 minutes`, `4 to 6 minutes`) verbatim. Per curation rule 6.

- **Sanctioned an instruction-readability pass (owner decision).** Recorded in
  `.claude/rules/import-fidelity.md` (new curation rule 6): the owner approved a full
  rephrase + re-segmentation of recipe **instructions** for readability/grammar/
  consistency, which overrides Rule 4 (preserve voice) for the method/steps only and is
  an explicit exception to the "re-runnable tools" rule (per-recipe editorial work,
  one PR per category). Hard guardrail: **no cook-from value changes**: quantities,
  units, temps, times, yields, sizes, and inline conversions stay verbatim. The
  per-category rephrasing PRs follow.

- Updated `.working/resume.md`: the source-defect editorial queue is resolved
  (PRs #32 to #38) except `almond-cookies-2` (flagged, no confirmable original); noted
  the AI-web-search-with-disclosure workflow and the new curation tools.

- Rewrote `.working/resume.md` as the current session handoff: import + curation
  phase both complete (PRs #3 to #30); the remaining work is owner-facing editorial
  decisions on genuine source defects in `.working/review-todo.md`, not measurement
  gaps. Stale Phase-1-import queue removed (preserved in git history).

- CI gate scope (not weakened) to fit the archive's provenance model, both
  documented here per the gate-discipline rule:
  - `.lycheeignore`: the link checker no longer liveness-checks the archive's
    own source hosts (`blimacake.com`, `wordpress.blimacake.com`, Flickr). These
    are recorded as provenance and point to content that is expected to
    disappear (the premise of this archive); WordPress GUIDs are opaque
    identifiers, not pages. All other links (internal + external docs) are still
    checked with `fail=true`. The hosts of the 11 third-party recipe images that
    the original posts hot-linked are also excluded (they are referenced for
    attribution per NOTICE.md, not links we maintain).
  - `.lycheeignore`: also excluded the `flic.kr` Flickr URL shortener (same
    provenance class as the existing `flickr.com`/`staticflickr.com` exclusions);
    several Cookies & Bars posts record a `flic.kr` photo-page link.
  - `.markdownlint.json`: set `MD025.front_matter_title` to `""` so a recipe's
    frontmatter `title` and its body `# Title` are not double-counted as two
    H1s. Genuine duplicate in-body H1s are still caught.

### Fixed

- **EPUB now opens on the cover.** The navigation's `landmarks` included an
  `epub:type="bodymatter"` "start" entry pointing at the first section (which sits
  just after the Contents page in the reading order); readers treat that as the open
  location, so the book opened past the cover and TOC. Removed the bodymatter start
  hint and added a proper `cover` landmark; with no start hint the reader opens at the
  first spine item, which is the cover. (Exact first-open behavior is still ultimately
  reader-dependent, but the misleading "start here" pointer is gone.)

- **EPUB: removed blank pages before every chapter.** Each recipe/section is its own
  spine document (so it already starts on a fresh page), but the stylesheet also set
  `page-break-before: always` on the recipe/section headings; the doubled break landed
  at the top of an already-fresh page and produced an empty page before each of the ~487
  recipes on most readers. Dropped the redundant `page-break-before`; chapters still start
  on their own page via the file boundary. (Section-divider pages are intentional and
  remain.)

- **Finalized `almond-cookies-2` as an incomplete, preserved recipe (curation
  phase).** The owner confirmed the original is not available, so the recipe is kept
  "as a record of something Blima once made" with its dough/shaping method and bake
  temperature/time/yield recorded as **unknown**, no values invented. Added a visible
  heads-up at the top of the recipe, and reworded the frontmatter `notes` and the
  in-page Source reference from "gap left open for the owner" to this final state.
  The `review-todo.md` entry is now closed.

- **Resolved the remaining flagged source defects: second derivation pass
  (curation phase).** Owner-directed re-attempt to derive each still-open defect from
  similar recipes found online, filling gaps with on-page disclosure or preserving the
  item honestly where nothing is findable. Reconstructed from confirmed originals (with
  an in-page Source reference): `toasted-israeli-couscous-with-roasted-vegetables`
  (truncated method: added the couscous-cooking and assembly steps from Bobby Flay's
  original, no stock volume or cook time invented) and `raspberry-oat-squares` (closed the
  unbalanced food-processor parenthesis per the ATK/Cook's Illustrated original). Derived
  from recipe-internal / cross-recipe evidence: `peanut-butter-chocolate-cookies`
  (rewrote the Joy-of-Cooking interleaved cues to name their ingredients from the recipe's
  own grouped list), `sour-cherry-crisp-topping` (completed "all the crumble topping
  ingredients" to match its parent), `brownie-bottom-cherry-cheesecake-filling` (dropped
  the "remaining" that is orphaned only in the extracted fork), `coffee-cake-walnut-filling`
  and parent `coffee-cake` (typo "raisons"→"raisins"), `fresh-fruit-tart-with-mango-mousse-and-coconut-crust`
  (aligned the method to the declared cream cheese) and `vegetable-soup…` (method herb
  "thyme"→listed "oregano"; cleaned a garbled broth line). Corrected measurement/conversion
  defects (temperatures/quantities unchanged): `sweet-and-tangy-bbq-sauce` bare "350"→"350°F
  (175°C)"; `passover-linzer-torte` wrong "(180 ml)"→"(420 ml)"; `passover-raspberry-cookies`
  truncated step completed + "325-degrees F"→"325°F (165°C)"; `hawaiian-tart` and the tart
  above "275 F"→"275°F (135°C)" and pan "(10 cm)"→"(25 x 10 cm)"; `lemon-pudding-cake` nested
  conversion normalized. `almond-cookies-2`: a second web search again found no confirmable
  original, so its truncated method is preserved "as a record of something Blima once made"
  with a disclosing Source reference (no bake temp/time/yield invented). All items in
  `.working/review-todo.md` are now resolved or preserved; logged in
  `.working/hallucination-metrics.md`.

- **Hardened `tools/check_step_values.py`.** Its step-block parser over-captured the
  `notes:` field when `images:`/`notes:`/`license:` were inline (value on the same line),
  so edits to `notes` registered as false cook-from "drift"; it now parses the `steps:`
  list line-by-line and scopes strictly to the step entries. No behavior change for the
  readability pass; the guard is simply correct when `notes` is edited too. Three new
  `## Source reference` disclosures added to `tools/add_source_references.py`.

- **Reconciled the `brownie-bottom-cherry-cheesecake-squares` drizzle to butter
  (curation phase).** The drizzle fat was inconsistent (ingredient list "butter" vs the
  method/Ghirardelli original "shortening"); a prior pass had aligned it to shortening.
  Per the owner's standing preference for butter, which is also the recipe's own listed
  ingredient, it now uses **butter** throughout: kept `1 teaspoon butter` and changed
  the drizzle step's fat to butter (deliberate substitution from the original; quantity
  unchanged). `notes` and the in-page Source reference reworded; `review-todo.md` and
  `hallucination-metrics.md` updated.

- **Completed a truncated cookie method; flagged one that can't be sourced (curation
  phase).** `chocolate-chunk-cookies-everyones-favorite` was truncated after
  "BitterSweet Chocolate Chips": completed the fold-in (chips, oatmeal, pecans) from
  the recipe's own ingredient list, and added a conventional drop-cookie bake step
  (`350°F`, ~10-12 min) **explicitly labeled as inference, not source-verified** (no
  published original found), with an in-page Source reference. `almond-cookies-2`'s
  missing dough/shaping/baking method has no confirmable original and can't be
  reconstructed without inventing cook-from values, so per flag-don't-fix it stays
  preserved and flagged (note updated in-recipe and in `review-todo.md`).
  `hallucination-metrics.md` updated.

- **Resolved the last source-defect gaps (curation phase).** `mango-swirl-cheesecake`
  was truncated mid-word in its final step; completed to "To serve, run a paring knife
  around the edge of the cheesecake and remove the ring." from the recipe's published
  original (The Avid Baker, a word-for-word match), marked as reconstructed.
  `yotam-ottolenghis-grilled-pepper-salad`'s truncated `¾ tsp` ingredient was completed
  to `¾ tsp urfa chilli` from the Guardian original (the serving step calls for it).
  `berry-brownie-wedgies`'s cream-cheese-filling egg was missing its quantity: filled
  to `1 large egg` by best inference (singular "large egg" + standard filling size),
  labeled not source-verified. Each carries an in-page **Source reference**. Applied via
  `tools/fix_measurement_defects.py` (line-mode) and `tools/fix_structural_defects.py`.
  `review-todo.md` and `hallucination-metrics.md` updated.

- **Reconstructed two recipes' truncated/incomplete methods from their published
  originals (curation phase).** `honey-barbecued-chicken` gave the spice rub and Honey
  Glaze but truncated before the grilling method; the cooking steps (two-zone grill
  ~450°F sear, then ~350°F glazing every 5 min to 165°F, 5-min rest) were reconstructed
  from the Fine Cooking original (via Use Real Butter). `prune-cake` was missing cinnamon
  (named in a step but absent from the list: added `1/4 teaspoon ground cinnamon`) and
  the method for its listed Honey Glaze (appended: boil honey/icing sugar/butter, cool
  ~10 min, pour over the cooled cake), both from the Ricardo original. Added steps are
  explicitly labeled as reconstructed in-recipe and in an in-page **Source reference**.
  Applied via `tools/fix_structural_defects.py` (now idempotent for append-style fixes
  via a new-content guard); `°F` values converted by `add_measurements.py`.
  `review-todo.md` and `hallucination-metrics.md` updated.

- **Corrected garbled/mismatched words inside two recipes' steps (curation phase).**
  `chicken-with-peppers` had two step defects: the source glued "about" onto "Remove"
  (losing the peppers' rest time) and dropped the word "juices". Restored `about 30
  minutes.` from the published original (Leah Koenig, "Chicken with Peppers"/*Portico*;
  the source's orphaned "about" confirms a time was dropped) and `juices` (confirmed by
  the recipe's own prior sentence and the original). `grilled-italian-vegetables`'s
  brush-oil step named a lone herb "thyme" absent from the ingredient list (dried
  oregano + dried basil); with no single definitive original confirmable, the method was
  reconciled to the recipe's own listed herbs ("oregano and basil"), corroborated by
  comparable published recipes. Each carries an in-page **Source reference**. Applied via
  `tools/fix_measurement_defects.py` substring mode (scoped to ingredient/step lines, so
  the `notes` prose quoting the defects stays verbatim). `review-todo.md` and
  `hallucination-metrics.md` updated.

- **Reconciled two recipes' ingredient/method mismatches against their published
  originals (curation phase).** `pear-cranberry-crumble`'s filling step calls for
  nutmeg but the ingredient list omitted it; added `1/4 teaspoon ground nutmeg` (after
  cinnamon) from the Leite's Culinaria original, so the list matches the method.
  `brownie-bottom-cherry-cheesecake-squares`'s drizzle step calls for shortening (as
  does the Ghirardelli original, "Black Bottom Cherry Cheesecake Bars"), but the list's
  lone fat line read `1 teaspoon butter`, the outlier next to the separate `1/2 cup
  unsalted butter`; aligned it to `1 teaspoon shortening` to match the method and the
  original (quantity unchanged). Each carries an in-page **Source reference** disclosing
  the AI web search used. Nutmeg inserted via `tools/fix_structural_defects.py` (anchored
  on the cinnamon+sugar pair so re-runs don't duplicate it); shortening via
  `tools/fix_measurement_defects.py` line-mode. `review-todo.md` and
  `hallucination-metrics.md` updated.

- **Reconstructed two recipes' garbled/fragmented ingredient lines (curation
  phase).** `peach-blueberry-cake` had its peach line's words out of order in the
  source (`… sliced lengthwise, and sliced into 8 or 10  pitted`); reordered using
  the post's own words to `6 - 8 firm-ripe peaches, pitted and sliced lengthwise into
  8 or 10 slices each`, confirmed by the Gourmet Aug 2005 original (no quantity
  changed). `hot-italian-giardiniera` had its olive lines fragmented (an incomplete
  `1  jar pimento-stuffed` and an orphaned `green olives, chopped` split apart by the
  black-olive line); rejoined from the post's own words into `1 jar pimento-stuffed
  green olives, chopped` (black-olive line preserved, no external text added),
  corroborated by the same-titled Food.com recipe. Each carries an in-page **Source
  reference** disclosing the AI web search used to confirm the reading. New
  re-runnable `tools/fix_structural_defects.py` (block replacement scoped by bullet
  structure, so it never rewrites `notes` prose that quotes a defect string).
  `review-todo.md` and `hallucination-metrics.md` updated.

- **Restored three recipes' dropped ingredient names from published originals
  (curation phase).** Three imported recipes had an ingredient line whose name was
  missing in the WXR source: `puttanesca-pasta` (`2 teaspoons` → `2 teaspoons dried
  oregano`), `salmon-with-soy-maple-and-wasabi` (`1/2 cup (Japanese sweet rice wine)`
  → `1/2 cup mirin …`), and `rodelle-gooey-fudge-brownies` (`1/2 tbsp` → vanilla
  extract; `3/4 cup + 1 tbsp` → cocoa powder). Each name was confirmed against a
  closely matching published recipe located by AI web search (The Mediterranean Dish;
  Epicurious/Gourmet via Love & Olive Oil; Rodelle Kitchen) and used only to fill the
  gap; the archived recipes remain their own versions. Each carries an in-page
  **Source reference** disclosing the AI-assisted fill (new idempotent tool
  `tools/add_source_references.py`); fills applied by `tools/fix_measurement_defects.py`
  (extended with an exact-line match mode so a fill never lands on a longer line
  sharing the same prefix). `review-todo.md` and `hallucination-metrics.md` updated.

- **Filled the last missing units by owner-approved inference (curation phase).**
  The three missing-unit ingredients with no confirmable original and no
  recipe-internal anchor were filled with the conventional unit at the owner's
  direction (rather than left flagged): `flourless-chocolate-cake` `½ granulated
  sugar`→`½ cup`, Lori's lemon mousse `1 1/2 graham cracker crumbs`→`1 1/2 cups`,
  `pasta-chicken-risotto-style` `1/2 dry white wine`→`1/2 cup`. Each is labelled an
  explicit `Inference:` in `tools/fix_measurement_defects.py` and the recipe notes
  (owner-approved, not source-verified). `review-todo.md`,
  `hallucination-metrics.md` updated.

- **Filled missing measurement units from original sources (curation phase).** For
  ingredients that had a quantity but no unit, took each unit from the recipe's
  **published original** or unambiguous **recipe-internal** evidence, never guessed
  (the owner's "cross-reference, don't guess" decision). Sourced: `olive-oil-cake-2`
  (8 lines, from Maialino's published recipe, whose method text matches verbatim),
  `momofuku-milk-bar-chocolate-chocolate-cookies` (`1½ C`→`1½ cups`),
  `espresso-pecan-chocolate-chip-cookies` (`¾ cup` each sugar, the canonical Toll
  House base). Recipe-internal: `pecan-toffee-coffee-cake` (a duplicate brown-sugar
  line), `coffee-cake` (the adjacent baking-powder line), `bulgur-and-lentil-salad`
  (`1 t`→`1 tsp`, the recipe's own abbreviation style). Plus a unit typo in
  `foolproof-grilled-chicken` (`tablesdpoons`→`tablespoons`). Ingredients with no
  confirmable source and no internal anchor (`flourless-chocolate-cake`'s
  `½ granulated sugar`, Lori's mousse graham crumbs, a risotto's white wine) stay
  flagged in `.working/review-todo.md`. Applied via `tools/fix_measurement_defects.py`
  (now scoped to ingredient/step lines so it never touches prose notes) +
  `tools/add_measurements.py`; both idempotent.

- **Corrected clear measurement defects + widened the converter (curation phase).**
  Added `tools/fix_measurement_defects.py` (explicit allowlist, idempotent) and
  corrected three unambiguous source unit defects: `teasoons`→`teaspoons`
  (`blueberry-lemon-crumble-cake`), `tesp.`→`tsp.` (`bbq-red-peppers`), and the
  glued `c.sugar`→`c. sugar` (`monicas-cheesecake`). In each case the unit was
  present and the reading certain; no value was invented. Also taught
  `tools/add_measurements.py` four valid-but-unrecognised abbreviations
  (`TBLSP`/`tblsp`, `Tbsps`, `tsps`) so those recipes' amounts now carry metric
  conversions. Genuinely ambiguous missing-unit ingredients (e.g.
  `olive-oil-cake-2`, `coffee-cake`) were left flagged in
  `.working/review-todo.md`, not guessed (ADR 0002 §2). Logged in
  `.working/hallucination-metrics.md`.

- `tools/download_media.py`: decode HTML entities in category names before
  slugifying, so image folders are `cookies-bars` / `sauces-rubs` /
  `breakfast-brunch` (previously `cookies-amp-bars`, etc.), matching
  `tools/wxr_to_markdown.py` and `_meta/taxonomy.yml`.

[Unreleased]: https://github.com/jposluns/blimacake/commits/main

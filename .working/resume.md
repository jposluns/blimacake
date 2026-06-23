<!-- meta: title="Session resume — Blima Cake recipe archive (Phase 1 import)" | type="working-log" | archive="blimacake" -->
# Session resume — Blima Cake recipe archive (Phase 1 import)

**Last session ended:** 2026-06-23.
**Read this first, then `CLAUDE.md`+`.claude/rules/`.** This file is the
authoritative handoff for continuing the Phase 1 import.

---

## ✅ PHASE 1 IMPORT COMPLETE (2026-06-23)

**All 16 recipe categories are imported and merged to `main`.** The historical
queue below (sections 3–4) is kept for provenance but is now fully done.

- **487 recipes** (`find recipes -name index.md`, excludes `_TEMPLATE`). All four
  CI gates green (Frontmatter & images, Markdown lint, Link check, Secret scan);
  `validate_frontmatter` + `check_images` report 0 errors / 0 missing / 0 orphans.
- Per-category: cakes 88, sauces-rubs 65 (12 own posts + 53 forks), cookies-bars 56,
  main-courses 54, salads 27, passover 21, appetizers 20, side-dishes 18, soups 14,
  desserts 89 (originals + dessert-component forks), breakfast-brunch 11, breads 9,
  pies 8, muffins 3, drinks 3, seafood 1.
- This session imported (PRs #12–#20): Cookies & Bars component forks (#12), smaller-
  category component forks (#13), then the remaining category imports — Salads (#14),
  Passover (#15), Appetizers (#16), Side Dishes (#17), Soups (#18), Sauces & Rubs (#19),
  Breakfast & Brunch (#20) — each with its accompanying component forks. Taxonomy
  entries added for main… (already), passover, appetizers, side-dishes, soups,
  breakfast-brunch. New reusable importer: `.working/import-tools/gen_import.py`.

**What remains (owner-facing, NOT blocking):**

- **Owner review of flagged source defects** in `.working/review-todo.md` (missing
  units, incomplete methods, a missing-ingredient reference, etc.). All preserved
  verbatim, never guessed.
- Every recipe's `verification.verified_by` is `"… ; pending owner review"` — an
  owner pass can flip these once spot-checked.
- Optional later phases (per CLAUDE.md): the static-site phase (Phase 3) and any
  re-verification once the owner reviews defects.

---

## 0. CRITICAL prerequisites before doing anything

1. **Re-upload the WXR export.** All importing/forking reads the WordPress
   export. Last session it lived at:
   `/root/.claude/uploads/<id>/0998453f-blimacakecom.WordPress.20260622.xml`A new session will have a **different upload path**. Find the uploaded`*.xml`/`*.wxr`and update the`F=...`path in commands and the hardcoded`WXR`/generator paths. **Never commit the WXR** (git-ignored; contains PII).

2. **`tools/`modules**`plan_media.py`and`download_media.py`provide`pm.in_scope(item)`, `pm.slug_of(item)`, `dm.category_slug(item)`— used by
   every generator. They're in the repo.

3. **lychee** (link checker) was a downloaded binary in the ephemeral scratchpad
   (~19 MB, not committed). Either re-download it, or just rely on the **CI
   "Link check" job** (it runs`lychee`on`./**/*.md`). Local pre-check is nice
   but CI is the gate.

4. **Egress**: image downloads (Flickr/WordPress) need the egress allowlist; not
   needed for text-only forking/importing work.

## 1. What this project is (one paragraph)

Canonical, portable Markdown archive of the **recipes** from blimacake.com,
imported deterministically from the WXR export and **quote-verified verbatim**.
Fidelity to source is the prime directive. Out of scope: dogs (Brie/Jackson/
Chelsea), books/reading. One folder per recipe: `recipes/<category>/<slug>/index.md`(+`images/`). Frontmatter validated by `_meta/recipe.schema.json`. Work on
`claude/<topic>`branches, **never commit to main**.

## 2. Locked-in decisions / rules (owner-approved)

- **Multi-recipe pages → split.** If a source post contains two or more
  standalone recipes, split each into its own recipe with cross-reference links
  both ways. (Done:`basic-biscotti`, `cherry-pie-filling`, Julia's Cranberry
  Sauce, Emeril's Essence.)

- **Accompanying components → fork (the big rule).** Every glaze, marinade,
  **rub, sauce, salsa verde, gremolata, paste, frosting, filling, topping,
  streusel/crumb, ganache, curd, syrup, icing, whipped cream**, etc. becomes its
  **own standalone recipe** AND **also stays inline** in the parent recipe. The
  standalone is a "fork": it notes its origin dish; the parent gets a line like
  `*The <kind> used here is also available as a standalone recipe: [Title](relative-path)._*`

  - **Duplicates merged**: if the same component appears in 2+ dishes, make ONE
    shared recipe referenced by all (e.g. `honey-barbecue-glaze`, `smoky-spice-rub`).

  - **Category for forks**: savory → `Sauces & Rubs`(`recipes/sauces-rubs/`);
    sweet/dessert → `Desserts`(`recipes/desserts/`).

  - **Do NOT fork** the main body of a dish (a tart/cheesecake/crumble's primary
    filling, a braise's cooking liquid), trivial 1-ingredient "components", or
    "store-bought/your favourite" non-recipes.

  - **Rights inherit** from the parent (adapted/original + source).
- **Attribution**: mark `rights: adapted`+ source only when the source text
  credits someone; otherwise`original`. Never invent attributions.

- **Source defects**: preserve verbatim, never silently fix; log in
  `.working/review-todo.md`.

- **Gates are sacred**: never weaken CI/schema to go green.
- **Self-merge authority**: the owner authorized **merging PRs without asking,
  as long as all gates pass green**, for the rest of the imports. Use squash
  merge. Still: one coherent change per PR, CHANGELOG entry, bookkeeping.

## 3. What's DONE (merged to main)

Repo has **321 `index.md`files** (incl. forks;`_TEMPLATE`excluded from gates).

Imported categories (recipe posts → files):

- **Cakes** 88/88 ✓ · **Cookies & Bars** 56 (from 55 posts; +`basic-biscotti`split) ✓
- **Main Courses** 54/54 ✓ · **Breads** 9 ✓ · **Pies** 8 ✓ · **Muffins** 3 ✓
- **Drinks** 3 ✓ · **Seafood** 1 ✓ · **Desserts** ~13 posts ✓ · (review batch seeded Salads 2)

Component/​split forks done:

- **Main Courses**: 16 glaze/marinade forks (PR #8) + 12 more components
  (rubs/sauces/salsa verde/gremolata/paste, PR #9) + Emeril's Essence split.
  **Main Courses is FULLY forked.**

- **Cakes**: 52 dessert-component forks →`recipes/desserts/`(PR #10).
  **Cakes is FULLY forked.**

Merged PRs: #3 (images+6 categories), #4 (Cakes), #6 (Cookies&Bars), #5
(cheesecake split), #7 (Main Courses), #8 (MC glazes/marinades), #9 (MC
components), #10 (Cakes components). (Plus earlier review-batch PRs.)

## 4. What's PENDING (the work queue, in suggested order)

### A. Component forks for already-imported categories (retroactive)

- [ ] **Cookies & Bars components** — fillings/glazes/frostings/crumbles in the
  56 cookie/bar recipes (e.g. raspberry/oat bar fillings, cream-cheese fillings,
  lemon-square filling, oreo/cheesecake layers, drizzles). Same method as Cakes.
  Sweet →`recipes/desserts/`.

- [ ] **Breads / Pies / Muffins / Drinks / Desserts / Seafood components** —
  review each for forkable accompaniments (bread glazes/toppings, pie streusel/
  toppings — NOT the pie's main filling, muffin streusel/glaze). Likely a
  smaller set.

### B. Remaining category IMPORTS (apply the fork rule as you import)

- [ ] **Salads** — 27 posts, 2 done → ~25 remaining
- [ ] **Passover** — 21 (watch cross-listing: a Passover post may also be a
  cake/cookie already imported under its primary category; dedupe by `wp_guid`)

- [ ] **Appetizers** — 20
- [ ] **Side Dishes** — 18 (need taxonomy entry `side-dishes`added to`_meta/taxonomy.yml`)
- [ ] **Soups** — 14 (add `soups`to taxonomy)
- [ ] **Sauces & Rubs** — 12 actual category posts (NONE imported yet; the 31
  files in`recipes/sauces-rubs/`are all forks/splits)

- [ ] **Breakfast & Brunch** — 11 (add`breakfast-brunch`to taxonomy)`_meta/taxonomy.yml`currently lacks:`main-courses`, `cookies-bars`,
`passover`, `appetizers`, `side-dishes`, `soups`, `breakfast-brunch`labels.
The schema does NOT enum-enforce categories, so imports pass, but **add missing
taxonomy entries** for cleanliness (one small PR or fold into each import).

### C. Open review-todo items (owner decisions / source defects)

See`.working/review-todo.md`— includes: puttanesca`2 teaspoons`(unnamed),
chicken-with-peppers`aboutRemove`/missing "juices", salmon-soy-maple missing
"mirin", honey-barbecued-chicken has no explicit cook steps, plus cake/cookie
items. These are flagged, preserved verbatim, awaiting owner.

## 5. How to do the work (proven workflow)

All generators are saved in **`.working/import-tools/`**; data files in
**`.working/import-data/`**.

### Importing a new category (e.g. Salads)

1. Dump cleaned source lines per post and read them (don't transcribe from memory):
   parse WXR, filter `pm.in_scope`+`dm.category_slug(item)=="<cat>"`, strip HTML.
   (See how `main-courses-recipes.txt`was built; the dump script is inline in the
   session history — reproduce it: clean`content:encoded`, number lines.)

2. **Hand-author** a data file (format below) — pick ingredient/step boundaries,
   headnotes, yields, groupings, attributions, image handling. Do NOT trust a
   heuristic parser (it mis-classified Cookies; we author by hand).

3. Generate with the import generator (`gen3.py`-style: it builds frontmatter +
   body and **machine-verifies every ingredient/step/headnote/yield is a verbatim
   substring** of the source post). Fix any reported mismatch.

4. While importing, **fork components** (step below).

### Forking components (`.working/import-tools/gen_forks.py`)

- Data format (one record per component):

  ```text
  @@<unique-slug>
  .dir: desserts            # or omit → defaults to sauces-rubs
  .catname: Desserts        # or "Sauces & Rubs"
  .title: Human Title
  .source_of: <parent-recipe-slug>     # WXR slug to verify against
  .origins: slugA,slugB     # optional; defaults to source_of (use for shared/merged)
  .kind: glaze|marinade|rub|sauce|frosting|filling|streusel|...
  .rights: adapted|Source Name|note     # or  original||
  .notes: optional extra note
  .ings
  <verbatim ingredient line>
  ...
  .steps
  <verbatim step line(s)>
  ```

- Run: `python3 .working/import-tools/gen_forks.py <WXR> .working/import-data/<file>.txt`
- It writes each fork to `recipes/<dir>/<slug>/`, verifies verbatim, patches
  each parent with a cross-ref line before the first `##` heading, and appends
  `_meta/source-map.csv`. Prints `ALL VERBATIM OK` or lists mismatches.

- **Slug uniqueness is critical**: a fork slug that equals an existing recipe slug
  will OVERWRITE it. Always run the collision pre-check (it caught`lemon-curd`):

  ```python
  import re,glob
  slugs=re.findall(r'^@@(.+)$',open(DATAFILE).read(),re.M)
  existing={p.split('/')[-2] for p in glob.glob('recipes/*/*/index.md')}
  print([s for s in slugs if s in existing], len(set(slugs))==len(slugs))
  ```

  Qualify generic component slugs with the parent (e.g. `blimas-berry-cake-lemon-glaze`).

### Gates (run ALL before commit; CI runs the same)

```sh
python3 tools/validate_frontmatter.py recipes/
python3 tools/check_images.py recipes/
npx --yes markdownlint-cli2 "**/*.md" "!recipes/_TEMPLATE/**"   # lint the WHOLE repo, not just changed files
# lychee on changed md (or rely on CI Link check)
```**Markdownlint gotcha (bit us twice):** when appending a row to a table in`.working/*.md`, ensure a real newline before it and a blank line before the
next `##`heading (MD056 column-count / MD022). Lint the whole repo, since CI
globs`**/*.md`including`.working/`.

### Bookkeeping per PR (mandatory, no skip path)

- `CHANGELOG.md`→ add a bullet under`## [Unreleased]`/`### Added`(don't
  create a second`### Added`— MD024).

-`_meta/source-map.csv`→ provenance row per new recipe (gen_forks does this
  for forks; do it for imports).

-`.working/import-log.md`→ per-batch detail.
-`.working/hallucination-metrics.md`→ a row (mind the table newline gotcha).
-`.working/review-todo.md`→ flag any source defects.

### PR + merge

- Branch`claude/<topic>`, push with `-u origin <branch>`(retry on transient
  signing 503s — commit/push can need a couple retries).

- Create PR via`mcp__github__create_pull_request`(repo`jposluns/blimacake`).
- Poll `mcp__github__pull_request_read`get_check_runs; **when all 4 green
  (Frontmatter & images, Markdown lint, Link check, Secret scan), squash-merge
  without asking** (owner-authorized). End commit messages with the
  Co-Authored-By / Claude-Session trailers (see prior commits).

## 6. Data format for IMPORT generator (gen3-style)

Record fields:`@@slug`, optional `.title`/`.slug`/`.source_of`/`.dir`/`.catname`/
`.yield`/`.rights: status|source|note`/`.groups`/`.notes`/`.thirdparty: <url>`/
`.flickr: <url>`/`.noimage: <text>`/`.xref: <text>`, then `.headnote`, `.ings`,
`.steps`, `.tail`blocks. Images come from`_meta/media-map.csv`(filtered by
category in the generator). Third-party images are referenced by URL only (see`NOTICE.md`); dead images → text-only with a `.noimage`note.

## 7. Quick status numbers (as of 2026-06-23)

- 321`index.md` (incl. forks). Categories fully imported: Cakes, Cookies&Bars,
  Main Courses, Breads, Pies, Muffins, Drinks, Seafood, Desserts.

- Fully component-forked: Main Courses, Cakes.
- Biggest remaining: Salads(25), Passover(21), Appetizers(20), Side Dishes(18),
  Soups(14), Sauces&Rubs(12 posts), Breakfast&Brunch(11) + Cookies&Bars component
  forks + smaller-category component forks.

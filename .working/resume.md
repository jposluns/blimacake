<!-- meta: title="Session resume: Blima Cake recipe archive" | type="working-log" | archive="blimacake" -->
# Session resume: Blima Cake recipe archive

**Last session ended:** 2026-06-27 (import + curation + readability). Work has
continued since then; for the current, authoritative status see the **Project status**
section of [`CLAUDE.md`](../CLAUDE.md). This file remains the detailed handoff for the
import and curation phases, plus the 2026-07-07 update below.
**Read this first, then `CLAUDE.md` + `.claude/rules/`.** Work on `claude/<topic>`
branches; **never commit to `main`**.

---

## ✅ STATE: import + curation + instruction-readability pass all complete (2026-06-27)

Everything the owner asked for is merged to `main`. **487 recipes**, all four CI
gates green (Frontmatter & images, Markdown lint, Link check, Secret scan).
`validate_frontmatter` + `check_images` report 0 errors / 0 missing / 0 orphans.

**Update (2026-07-07): more shipped since this handoff was written.** The
distributable EPUB e-book (`BlimaCake.epub`) plus its release workflow; a
public-readiness pass (welcome-first `README.md`, `docs/read-the-cookbook.md`,
`docs/about-this-archive.md`, and navigation breadcrumbs on every recipe); and the
**static website**, now **live at <https://new.blimacake.com>**
([ADR 0003](../docs/adr/0003-static-site-phase.md)) with Pagefind search, Recipe
JSON-LD/SEO, a sitemap, and a GitHub Pages deploy workflow. The **repository is now
public.**

### Phase 1: import (DONE, PRs #3 to #21)

All 16 categories imported verbatim from the WXR export and quote-verified, with
component "forks" extracted (savory → Sauces & Rubs, sweet → Desserts) and
multi-recipe pages split. Per-category counts: cakes 88, sauces-rubs 65, cookies-bars
56, main-courses 54, salads 27, passover 21, appetizers 20, side-dishes 18, soups 14,
desserts 89, breakfast-brunch 11, breads 9, pies 8, muffins 3, drinks 3, seafood 1.

### Curation phase: ADR 0002 (DONE, PRs #22 to #30)

Opened by [ADR 0002](../docs/adr/0002-curation-phase.md): with the verbatim import
complete, a defined set of post-import edits became sanctioned. All shipped:

| PR | What |
| --- | --- |
| #22 | Browsing READMEs: `recipes/README.md` + per-category indexes (`tools/gen_readmes.py`) |
| #23 | Opened curation phase: ADR 0002, reframed `import-fidelity.md`, `CLAUDE.md` phase note |
| #24 | Inline **dual-unit measurements** on every recipe: `tools/add_measurements.py` (exact, dimension-preserving; no volume→weight density) |
| #25 | Re-categorized borderline recipes into their natural homes |
| #26 | **Controlled tags** on all recipes + faceted `recipes/tags.md` index: `_meta/tags.yml`, `tools/tag_recipes.py`; validator now enforces the vocabulary |
| #27 | Measurement accuracy: corrected clear unit defects (typos/glue), widened the converter |
| #28 | **HTML-comment doc metadata** on every non-recipe doc: `tools/add_doc_metadata.py` (owner chose invisible comment over YAML frontmatter) |
| #29 | Missing units filled from **published originals** (Maialino, Momofuku, Toll House) + recipe-internal evidence: `tools/fix_measurement_defects.py` |
| #30 | Last 3 undeterminable units filled by **owner-approved inference**, labelled `Inference:` (not source-verified) |

### Source-defect editorial pass (DONE, PRs #32 to #38) + readability pass (DONE)

After curation, two more owner-directed efforts shipped:

- **Source-defect fixes (PRs #32 to #38)**: gaps/garbles/truncations filled from the
  published original located by **AI web search**, each with an on-page **Source
  reference** footer disclosing the AI-assisted fix (and stating the archived recipe
  remains its own version, not a copy). New re-runnable tools:
  `tools/fix_structural_defects.py`, `tools/add_source_references.py`; and
  `tools/fix_measurement_defects.py` gained an exact-line mode + ingredient-name fills.
  See "What REMAINS" below for the one honestly-flagged exception (`almond-cookies-2`).

- **Instruction-readability pass (DONE 2026-06-27): ALL 16 categories merged.**
  Owner-sanctioned **curation rule 6** ([`import-fidelity.md`](../.claude/rules/import-fidelity.md),
  added this effort): a full **rephrase + re-segmentation of recipe *instructions***
  for grammar/flow/consistency, explicitly overriding "preserve voice" **for the
  method/steps only**. Done **one PR per category** (small categories whole, large
  ones split into halves via subagents), self-merged on green CI. Hard guardrail held:
  **no cook-from value changed**: every quantity, unit, temp, time, yield, pan size
  and inline metric conversion stayed verbatim, enforced by a new deterministic guard
  `tools/check_step_values.py` (compares the multiset of value tokens in each recipe's
  `steps:` between `main` and the working tree; CI cannot see meaning, so this guard
  does). `###` method sub-headings were flattened into a single numbered list with
  "To make the …" lead-ins, and body numbered lists were kept byte-identical to the
  frontmatter `steps:`. Per-category PRs: Seafood #?, Drinks, Muffins, Breakfast &
  Brunch, Pies, Breads, Soups, Side Dishes, Appetizers, Passover, Salads, Main Courses,
  Cookies & Bars, Sauces & Rubs, **Cakes #57**, **Desserts #58** (the last two this
  session). Headnotes/tails, ingredients, notes, Source-reference footers, and
  cross-links were left untouched.

---

## Owner decisions that govern curation (authoritative)

- **Measurements:** inline dual units, **exact dimension-preserving** conversion
  (volume→ml/L, weight→g/kg, °F→°C, inch→cm). No volume→weight density estimation.
- **Accuracy:** auto-correct **clear** defects; for missing units, **cross-reference
  the published original**, and where none is confirmable, **apply best inference**
  (owner's explicit later direction) rather than leave flagged, but label inferences
  as such. Never invent a value with neither a source nor an internal anchor silently.
- **Categories:** re-categorize borderline recipes.
- **Metadata:** controlled tags on recipes (from `_meta/tags.yml`, tool-assigned,
  validator-enforced); **invisible HTML-comment** metadata on docs.
- **Curation edits are made by re-runnable, idempotent tools and logged**, never
  hand-typed recipe-by-recipe. Provenance (`source_url`/`wp_guid`) is permanent.
- **Self-merge authority:** merge PRs without asking once all 4 gates are green
  (squash merge). Still: one coherent change per PR + CHANGELOG + bookkeeping.
- **Gates are sacred:** never weaken CI/schema to go green.

---

## What REMAINS (owner-facing, not blocking)

1. **Source-defect editorial items** in `.working/review-todo.md`: **DONE 2026-06-27**
   (PRs #32 to #38), except one honestly-flagged recipe. The owner directed that gaps be
   filled from the published original located by **AI web search**, with an on-page
   **Source reference** disclosing the AI-assisted fix and stating the archived recipe
   remains its own version (never implying it's a copy). Resolved: missing ingredient
   **names** (`puttanesca-pasta`→dried oregano, `salmon-with-soy-maple-and-wasabi`→mirin,
   `rodelle-gooey-fudge-brownies`→vanilla+cocoa); garbled/fragmented lines
   (`peach-blueberry-cake`, `hot-italian-giardiniera`); ingredient/step mismatches
   (`pear-cranberry-crumble`+nutmeg, `brownie-bottom-cherry-cheesecake-squares`
   butter→shortening, `grilled-italian-vegetables` thyme→oregano/basil,
   `chicken-with-peppers` rest-time+"juices"); truncated **methods** reconstructed from
   originals (`honey-barbecued-chicken`, `prune-cake` glaze+cinnamon,
   `mango-swirl-cheesecake` final step, `chocolate-chunk-cookies-everyones-favorite`);
   truncated ingredients (`yotam-ottolenghis-…-salad`→urfa chilli,
   `berry-brownie-wedgies`→1 egg).
   **Still OPEN (1):** `almond-cookies-2`, whose dough/shaping/baking method has no
   confirmable published original and can't be reconstructed without inventing cook-from
   values (flag-don't-fix). Needs the owner's source (e.g. the original cookbook).
   New re-runnable tools added: `tools/fix_structural_defects.py` (garble/fragment/
   truncation block fixes, idempotent), `tools/add_source_references.py` (in-page
   AI-assist disclosure footers); `tools/fix_measurement_defects.py` gained an
   exact-line match mode and now also does ingredient-name fills/corrections.
   **The readability pass surfaced more verbatim source defects** (all left
   flag-don't-fix, logged in `review-todo.md`): truncated/incomplete methods
   (`toasted-israeli-couscous`, `passover-raspberry-cookies`, `raspberry-oat-squares`),
   ingredient/step mismatches (`vegetable-soup` thyme/oregano, passover
   `fresh-fruit-tart` cream-cheese/mascarpone, `coffee-cake-walnut-filling` "raisons",
   `brownie-bottom-cherry-cheesecake-filling` orphan "remaining" eggs,
   `sour-cherry-crisp-topping` incomplete "whisk … topping"), interleaved
   Joy-of-Cooking cues (`peanut-butter-chocolate-cookies`), and measurement-conversion
   defects (`passover-linzer-torte` wrong `(180 ml)`, `sweet-and-tangy-bbq-sauce` bare
   "350", `hawaiian-tart` "275 F", `lemon-pudding-cake` nested conversion). These need
   either an owner source or a deliberate measurement/structural-defect fix PR.

2. **Verification flip:** every recipe's `verification.verified_by` still reads
   `"… ; pending owner review"`. An owner spot-check can flip these.

3. **Optional later phases** (per CLAUDE.md / `.claude/rules/README.md`): the static
   site is built and live (see the 2026-07-07 update above). What remains optional is
   the verification flip (item 2), re-verification once defects are resolved, and,
   later, pointing the apex `blimacake.com` domain at the site once the WordPress site
   retires. The `grc_library` rule pack and vetted overlays can be layered in for the
   site code if desired.

---

## How to work here (still applies)

- **Curation tools** (operate on the repo directly; the WXR is NOT needed for these):
  `tools/add_measurements.py`, `tools/tag_recipes.py`, `tools/add_doc_metadata.py`,
  `tools/fix_measurement_defects.py`, `tools/gen_readmes.py`. All idempotent: re-run
  after edits; `--check` reports without writing. After changing recipe content that
  affects indexes, re-run `gen_readmes.py` and `tag_recipes.py`.
- **`tools/fix_measurement_defects.py`** is the pattern for any further unit/typo
  corrections: add an explicit `(file, old, new, reason)` allowlist entry. It is
  **scoped to ingredient/step lines** (won't touch prose `notes:` that quote defect
  strings); keep it that way. Then re-run `add_measurements.py` on the affected dir.
- **The WXR export** (`*.xml`/`*.wxr`, git-ignored, contains PII; never commit) is
  only needed for NEW imports/forks, of which **none are pending**. If a new import is
  ever requested, the import/fork generators and their data format live in
  `.working/import-tools/` and the original detailed import runbook is in this file's
  git history (pre-2026-06-23 rewrite) and `.working/import-log.md`.

### Gates (run ALL before commit; CI runs the same)

```sh
python3 tools/validate_frontmatter.py recipes/      # frontmatter + tag vocabulary
python3 tools/check_images.py recipes/
npx --yes markdownlint-cli2 "**/*.md" "#node_modules"   # lint the WHOLE repo
# Link check: rely on the CI "Link check" job (lychee)
```

**Markdownlint gotchas that have bitten us:** (a) only ONE `### Added`/`### Fixed`
per `## [Unreleased]`: merge into the existing section, don't add a second (MD024);
(b) when appending a table row in `.working/*.md`, keep a real newline before it and
a blank line before the next `##` (MD056/MD022). CI globs `**/*.md` incl. `.working/`.

### Bookkeeping per PR (mandatory, no skip path)

- `CHANGELOG.md` → one bullet under `## [Unreleased]` (right `### Added`/`### Fixed`).
- `_meta/source-map.csv` → provenance row per new recipe (imports/forks only).
- `.working/import-log.md` → per-batch import detail (imports only).
- `.working/hallucination-metrics.md` → a row for any fidelity catch/curation edit.
- `.working/review-todo.md` → flag (or resolve) source defects.

### PR + merge

- Branch `claude/<topic>`; `git push -u origin <branch>` (retry on transient signing
  503s). Create PR via `mcp__github__create_pull_request` (repo `jposluns/blimacake`).
- Poll `mcp__github__pull_request_read` `get_check_runs`; when all 4 green, squash-merge
  without asking (owner-authorized). Commit trailers: `Co-Authored-By:` +
  `Claude-Session:` (see prior commits). Do NOT put the model id in any commit/PR/code.

---

## Fork & split conventions (reference, for any future import)

- **Multi-recipe page → split** into separate recipes, cross-linked both ways.
- **Accompanying component → fork**: every glaze/marinade/rub/sauce/salsa/gremolata/
  paste/frosting/filling/topping/streusel/ganache/curd/syrup/icing/whipped-cream
  becomes its own standalone recipe AND stays inline in the parent, with a two-way
  link. Savory → `recipes/sauces-rubs/`; sweet → `recipes/desserts/`. Duplicates
  merged into one shared recipe. Do NOT fork a dish's primary body, trivial
  1-ingredient components, or store-bought items. Rights inherit from the parent.
- **Attribution:** `rights: adapted` + source only when the source text credits
  someone; otherwise `original`. Never invent attributions.
- **Slug uniqueness is critical** when forking: a fork slug equal to an existing
  recipe slug would OVERWRITE it. Pre-check slugs against existing recipe folders.

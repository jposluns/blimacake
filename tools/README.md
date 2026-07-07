<!-- meta: title="Tools" | type="readme" | archive="blimacake" -->
# Tools

Deterministic tooling for building and validating the archive. Install
dependencies once:

```sh
pip install -r tools/requirements.txt
```

## `wxr_to_markdown.py`: importer

Imports recipes from a native WordPress export. **This is the only sanctioned
way recipe content enters the archive**: no hand-typing or paraphrasing. (Used for
the initial import; kept for any future import.)

```sh
# 1. In wp-admin: Tools -> Export -> "All content" -> download the .xml (WXR).
#    Save it under wp-export/ (git-ignored; never commit it).

# 2. See which categories exist, and decide which are recipes:
python tools/wxr_to_markdown.py --input wp-export/blimacake.wxr --list-categories

# 3. Convert the recipe categories into page-bundle stubs:
python tools/wxr_to_markdown.py --input wp-export/blimacake.wxr \
    --categories Desserts Breads --out recipes/
```

The converter emits faithful stubs. You must then **extract and quote-verify**
ingredients/steps/quantities against the source (see
`.claude/rules/import-fidelity.md`), record provenance in
`_meta/source-map.csv`, and log the work in `.working/`.

## `plan_media.py`: image acquisition plan (no network)

Enumerates every image embedded in the in-scope recipes and, per host, resolves
the best-quality candidate URL (WordPress: follow the full-size link / strip the
`-WxH` suffix; Flickr: a largest-first `_k`→`_h`→`_b` size ladder, with the
photo page consulted for the true `_o` original; third-party: flagged for a
rights decision). Writes a manifest you can review before any download.

```sh
python tools/plan_media.py --input wp-export/blimacake.wxr --out _meta/media-manifest.csv
```

## `download_media.py`: image downloader

Downloads recipe images into `recipes/<category>/<slug>/images/` as
`<slug>-NN.ext`, strips all metadata (EXIF/GPS), and records provenance in
`_meta/media-map.csv`. Policy: WordPress + Flickr images (Blima's own) are
stored at highest available quality; third-party hot-linked images are recorded
by reference only and never redistributed.

```sh
python tools/download_media.py --input wp-export/blimacake.wxr --dry-run   # resolve only
python tools/download_media.py --input wp-export/blimacake.wxr --limit 5   # small live batch
```

**Network egress required** (only these, no third-party recipe sites):

- `blimacake.com`
- `www.flickr.com` (photo pages, to find the `_o` original)
- `live.staticflickr.com` and `farm*.static.flickr.com` (the image bytes)

Egress is set by the environment's network policy; adding hosts typically takes
effect in a **new** session.

## `validate_frontmatter.py`: schema gate

```sh
python tools/validate_frontmatter.py recipes/
```

Validates every recipe's frontmatter against `_meta/recipe.schema.json` and
checks that folder names match slugs. Run by CI.

## `check_images.py`: image integrity gate

```sh
python tools/check_images.py recipes/        # missing refs fail; orphans warn
python tools/check_images.py recipes/ --strict   # orphans also fail
```

Ensures every referenced image exists and flags unreferenced files. Run by CI.

## Curation tools (ADR 0002)

These operate directly on the committed recipes; the WXR export is **not** needed.
They are idempotent (safe to re-run), and several support `--check` to report without
writing. See [ADR 0002](../docs/adr/0002-curation-phase.md).

- **`add_measurements.py`**: add inline metric+imperial measurements to recipes. The
  conversions are dimension-preserving and exact, and it never double-converts.
- **`fix_measurement_defects.py`**: correct clear measurement defects from an explicit
  `(file, old, new, reason)` allowlist. Scoped to ingredient/step lines.
- **`fix_structural_defects.py`**: reconstruct garbled or fragmented ingredient/step
  lines (each change logged).
- **`add_source_references.py`**: append an in-page "Source reference" footer to
  recipes whose gaps or defects were reconstructed with the help of outside sources.
- **`tag_recipes.py`**: assign controlled tags from `_meta/tags.yml` and build the tag
  index (`recipes/tags.md`).
- **`add_doc_metadata.py`**: add the light, invisible metadata comment block to every
  non-recipe doc.

## Build and publish

- **`gen_readmes.py`**: generate the browsing indexes (`recipes/README.md` and each
  category README).
- **`add_breadcrumbs.py`**: add the navigation breadcrumb to the top of every recipe
  page (idempotent).
- **`build_epub.py`**: build the distributable `BlimaCake.epub` from the Markdown
  (published as a GitHub Release by `.github/workflows/release.yml`).
- The website (Eleventy) is built with `npm run build` and deployed by
  `.github/workflows/pages.yml`; see [`../docs/site-deploy.md`](../docs/site-deploy.md).

## Guards (run before commit; some also run in CI)

- **`check_step_values.py`**: guard cook-from values (quantities, units, temperatures,
  times) across the instruction-readability pass; fails if any value token was added,
  dropped, or changed.
- **`normalize_dashes.py`**: house-style guard; fails if any en or em dash appears in a
  `*.md` or `*.py` file.

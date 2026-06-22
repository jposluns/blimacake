# Tools

Deterministic tooling for building and validating the archive. Install
dependencies once:

```sh
pip install -r tools/requirements.txt
```

## `wxr_to_markdown.py` — importer (Phase 1+)

Imports recipes from a native WordPress export. **This is the only sanctioned
way recipe content enters the archive** — no hand-typing or paraphrasing.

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

## `plan_media.py` — image acquisition plan (no network)

Enumerates every image embedded in the in-scope recipes and, per host, resolves
the best-quality candidate URL (WordPress: follow the full-size link / strip the
`-WxH` suffix; Flickr: a largest-first `_k`→`_h`→`_b` size ladder, with the
photo page consulted for the true `_o` original; third-party: flagged for a
rights decision). Writes a manifest you can review before any download.

```sh
python tools/plan_media.py --input wp-export/blimacake.wxr --out _meta/media-manifest.csv
```

## `validate_frontmatter.py` — schema gate

```sh
python tools/validate_frontmatter.py recipes/
```

Validates every recipe's frontmatter against `_meta/recipe.schema.json` and
checks that folder names match slugs. Run by CI.

## `check_images.py` — image integrity gate

```sh
python tools/check_images.py recipes/        # missing refs fail; orphans warn
python tools/check_images.py recipes/ --strict   # orphans also fail
```

Ensures every referenced image exists and flags unreferenced files. Run by CI.

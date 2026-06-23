<!-- meta: title="Contributing" | type="contributing" | archive="blimacake" -->
# Contributing

Thank you for helping preserve these recipes accurately. This is an archive, so
**fidelity to the original** matters more than anything else.

## Quick start

1. Create a feature branch off `main`.
2. Add or edit a recipe under `recipes/<category>/<slug>/index.md`, following
   [`recipes/_TEMPLATE/index.md`](recipes/_TEMPLATE/index.md).
3. Put that recipe's images in its `images/` folder; reference them with
   relative paths.
4. Run the validators locally (see [`tools/README.md`](tools/README.md)):

   ```sh
   python tools/validate_frontmatter.py recipes/
   python tools/check_images.py recipes/
   ```

5. Add a [`CHANGELOG.md`](CHANGELOG.md) entry.
6. Open a PR and complete the checklist.

## Recipe rules

- **One folder per recipe** (a "page bundle"): `index.md` + co-located `images/`.
- **Slugs** are lowercase, hyphenated, ASCII (e.g. `chocolate-babka`).
- **Frontmatter** must validate against [`_meta/recipe.schema.json`](_meta/recipe.schema.json).
- **Provenance is required**: `source_url` and, for imported recipes, `wp_guid`.
- **Don't invent or "tidy" quantities, times, or steps.** If the source is
  ambiguous or appears wrong, record it in `notes` and flag it in the PR — do
  not silently correct it.
- **Images** are stored in-repo (not hot-linked to WordPress). Keep originals;
  optimise copies separately if needed later.

## What does NOT belong here

Non-recipe content from the blog — the dogs' pages (Brie, Jackson, Chelsea),
book/reading lists, and general posts — is out of scope and should not be
imported.

## For AI assistants

Read [`CLAUDE.md`](CLAUDE.md) first. You are bound by `.claude/rules/`,
especially import fidelity, evidence-grounded completion, and change tracking.

<!-- meta: title="Project overview" | type="rule-module" | archive="blimacake" -->
# Project overview

## What this archive is

A canonical, portable archive of the **recipes** from blimacake.com. It is a public,
CC BY 4.0 collection that stands alone (it does not depend on the WordPress site) and
is also served as a website at <https://new.blimacake.com>.

## Scope (hard boundary)

**In:** recipes and the images used within them.

**Out:** the dogs' sections (Brie, Jackson, Chelsea), book/reading lists, and
any other non-recipe blog content. If you are unsure whether something is a
recipe, treat it as out of scope and ask.

## Conventions

- One folder per recipe: `recipes/<category>/<slug>/index.md` + `images/`.
- Slugs: lowercase, hyphenated, ASCII; folder name equals frontmatter `slug`.
- Frontmatter validates against `_meta/recipe.schema.json`.
- Categories are drawn from `_meta/taxonomy.yml` (recipes only).
- Every recipe records provenance (`source_url`, and `wp_guid` for imports).
- Images are stored in-repo and referenced by relative path, never hot-linked.

## Source of truth

The WordPress export (WXR) is the source. The rendered website is **not** a
reliable source (it may differ from stored content and is behind a WAF). Import
deterministically with `tools/`, then verify.

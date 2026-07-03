<!-- meta: title="Blima Cake — Recipe Archive" | type="readme" | archive="blimacake" -->
# Blima Cake — Recipe Archive

A durable, public-domain-bound document library of the recipes (and their
images) published on [blimacake.com](https://blimacake.com), my mother's
personal blog.

This repository is the **canonical archive** of the recipes. It is designed to
outlive the WordPress site: every recipe is stored as portable Markdown with
machine-readable metadata, so the collection remains useful whether it is read
on GitHub, rendered as a static website, or migrated elsewhere.

> **Status:** Private. This repository will be made public — and the chosen
> licence applied in full — once blimacake.com ceases operation. See
> [`GOVERNANCE.md`](GOVERNANCE.md) for the publication gate.

## Scope

| In scope | Out of scope |
| --- | --- |
| Recipes | The dogs' sections (Brie, Jackson, Chelsea) |
| Images used **within** recipes | Book / reading lists |
|  | Any other non-recipe blog content |

## What's here

```text
recipes/<category>/<slug>/index.md   # one folder per recipe ("page bundle")
                          images/     # that recipe's images, co-located
_meta/                                # taxonomy, provenance map, frontmatter schema
.working/                             # AI hallucination tracking + import logs
.claude/                              # Claude Code rules, skills config, hardening
.github/                              # CI validation gates, CODEOWNERS, PR template
tools/                                # deterministic WXR -> Markdown importer + validators
docs/adr/                             # architecture decision records
```

A recipe is authored as Markdown with YAML frontmatter aligned to
[schema.org/Recipe](https://schema.org/Recipe). See
[`recipes/_TEMPLATE/index.md`](recipes/_TEMPLATE/index.md) and the schema at
[`_meta/recipe.schema.json`](_meta/recipe.schema.json).

## Browse the recipes

Start at the **[recipe index](recipes/README.md)** for a category-by-category
guide, or jump straight into a category — each has its own README listing every
recipe with a thumbnail. The index files are generated from recipe frontmatter by
[`tools/gen_readmes.py`](tools/gen_readmes.py); re-run it after adding recipes.

## Read it as a book (EPUB)

A ready-to-sideload e-book of the collection lives at the repo root:
**[`Blima-Cake-Recipes.epub`](Blima-Cake-Recipes.epub)** — load it onto a
Kindle, Kobo, or Apple Books. It gathers the recipes into numbered sections with
a navigable table of contents and photos, and it opens on Blima's signature
biscotti. Every entry has a three-level locator like `4.c.3` (section · letter ·
item). Reusable components (frostings, glazes, fillings, streusels, sauces) are
printed **inline** in the recipes that use them and are **also** listed on their
own — savory ones under *Sauces & Rubs*, sweet ones in a *Frostings, Fillings &
Toppings* section — cross-referenced by locator both ways.

The book is generated deterministically from the Markdown by
[`tools/build_epub.py`](tools/build_epub.py) (standard library + Pillow, no
pandoc) — re-run it after content changes:

```sh
python3 tools/build_epub.py                # -> Blima-Cake-Recipes.epub
python3 tools/build_epub.py --no-images    # tiny text-only build
```

## How recipes get here (provenance, not transcription)

Recipes are **not** retyped by hand or by an AI. They are imported from a native
WordPress export (WXR XML) plus the media library by a deterministic converter
in [`tools/`](tools/). Every recipe records its `source_url` and `wp_guid` so it
can always be re-verified against the original. Ingredient quantities are the
highest-risk field; the import-fidelity discipline (see
[`.claude/rules/import-fidelity.md`](.claude/rules/import-fidelity.md)) requires
them to be quote-verified against source, with any discrepancy logged in
[`.working/hallucination-metrics.md`](.working/hallucination-metrics.md).

## Licence & rights

Blima Posluns' own original content here is licensed **CC BY 4.0** (attribution
to the author). The full, verbatim CC BY 4.0 legal code is in
[`LICENSE`](LICENSE).

**Third-party content:** the blog spans many years and may include recipes,
text, or images taken or adapted from other sources that remain under someone
else's copyright. We make no claim over such material, and the CC BY 4.0 licence
applies only to Blima's own work. If you are a rights holder and recognise your
work, please see [`NOTICE.md`](NOTICE.md) — we will correct attribution or
remove it on request.

## Roadmap

- **Phase 0 — Scaffold** *(this commit)*: structure, governance, guard rails, tooling skeleton.
- **Phase 1 — Importer**: WXR → Markdown converter, dry-run + human verification loop.
- **Phase 2 — Full import**: all recipes + images, per-recipe verification.
- **Phase 3 — Site** *(optional)*: static site + GitHub Pages, accessible and fast.
- **Phase 4 — Publish**: flip public, apply licence in full, optionally redirect the domain.

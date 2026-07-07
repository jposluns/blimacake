<!-- meta: title="How this archive was made" | type="about" | archive="blimacake" -->
# How this archive was made

This page is for the curious, and for anyone who would like to help. If you only want
to read the recipes or cook from them, the [front page](../README.md) and the
[cookbook](read-the-cookbook.md) are all you need.

## What this is

A durable, self-contained archive of the recipes from blimacake.com, the personal blog
of **Blima Posluns**. Each recipe is stored as a plain-text Markdown file with its
photos beside it, so the collection stays readable and portable long after the
original website is gone, whether it is read here on GitHub, opened as the e-book,
turned into a website, or moved somewhere else entirely.

## Scope

**In scope:** the recipes and the photos used within them. **Out of scope:** the
blog's non-recipe writing (the family dogs' pages, the book and reading lists, and
other posts).

## What is in the repository

```text
BlimaCake.epub                       # the whole collection as an e-book
README.md                            # the front page
recipes/<category>/<slug>/index.md   # one folder per recipe
                          images/    # that recipe's photos, kept beside it
recipes/README.md, tags.md           # the browsing indexes (generated)
docs/                                # this page, the reading guide, decision records
_meta/                               # taxonomy, provenance map, recipe schema
tools/                               # the deterministic import and build scripts
.working/                            # process and accuracy logs
.claude/, .github/                   # assistant rules and continuous-integration checks
```

Each recipe is Markdown with structured metadata aligned to
[schema.org/Recipe](https://schema.org/Recipe). The template is
[`recipes/_TEMPLATE/index.md`](../recipes/_TEMPLATE/index.md) and the schema is
[`_meta/recipe.schema.json`](../_meta/recipe.schema.json).

## Provenance, not transcription

The recipes were not retyped from memory or copied from the rendered web page. They
were imported from a native WordPress export of the blog, plus its photo library, by
deterministic scripts in [`tools/`](../tools/). Every recipe records where it came
from (`source_url` and `wp_guid`) so it can always be checked against the original.
Ingredient quantities are the highest-risk field, so they were quote-verified against
the source, and any catch or correction is logged in
[`.working/hallucination-metrics.md`](../.working/hallucination-metrics.md).

## Curation

Once the faithful import was complete, a defined set of tidy-ups was made, each by a
re-runnable script and each recorded in the [`CHANGELOG`](../CHANGELOG.md):

- inline metric measurements alongside the original cups and ounces;
- a light, controlled set of tags for browsing;
- corrections of clear defects (missing units, garbled or truncated lines), with a
  short "Source reference" note on the recipe whenever an outside recipe was consulted
  to fill a gap;
- a readability pass over the cooking instructions for grammar and flow;
- consistent punctuation throughout.

The rule that governs all of it: **never change a cook-from value.** The verbatim
baseline is preserved in the WordPress export and in the project's history. The
reasoning is written up in the decision records,
[ADR 0001](adr/0001-archive-architecture.md) and
[ADR 0002](adr/0002-curation-phase.md).

## The e-book

`BlimaCake.epub` is generated from the same Markdown by
[`tools/build_epub.py`](../tools/build_epub.py) (Python standard library plus Pillow,
no other tools required), so it can be rebuilt at any time and always matches the
recipes here. See [Read the cookbook](read-the-cookbook.md) for how to open it.

The file is committed at the repository root, so the download link in the README
always points at the current build. For a tidy versioned copy, the archive also
publishes `BlimaCake.epub` as a **GitHub Release**. This is automated by
[`.github/workflows/release.yml`](../.github/workflows/release.yml): push a tag named
`cookbook-<something>` (for example `cookbook-2026-07`), or run the **release-ebook**
workflow from the Actions tab and supply the tag. The workflow rebuilds the EPUB from
the current Markdown and attaches it to the release, so the released file always
matches the recipes. The release page then carries a permanent, versioned download
link that can be shared on its own.

## Rights

Blima's own work is shared under [CC BY 4.0](../LICENSE). Some items may trace back to
other authors and remain under their copyright; the full statement, and how to ask for
a correction or removal, is in [`NOTICE.md`](../NOTICE.md).

## Contributing and governance

Corrections and additions are welcome. [`CONTRIBUTING.md`](../CONTRIBUTING.md) explains
how to propose a change, and [`GOVERNANCE.md`](../GOVERNANCE.md) explains how changes
are reviewed and how the collection is kept accurate.

## The website

The collection is also a website at <https://new.blimacake.com>, with a feel closer
to a recipe blog: browse by category, search across every recipe, and a clean page
per recipe. It is generated from this same Markdown by an Eleventy build and deployed
to GitHub Pages, so it always matches the archive. The design and decisions are in
[ADR 0003](adr/0003-static-site-phase.md), and the setup and deploy notes are in
[`site-deploy.md`](site-deploy.md).

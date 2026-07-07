<!-- meta: title="Phase 1 import: runbook / session handoff" | type="doc" | archive="blimacake" -->
# Phase 1 import: runbook / session handoff

> **COMPLETED (historical).** Phase 1 (the recipe + image import) is finished: all
> 16 categories and 487 recipes were imported, and the tooling was merged to `main`
> (the `claude/phase-1-import` branch no longer exists). This runbook is kept only as
> a record of how the import was run. The commands below refer to that now-merged
> branch and cannot be run as written. For the current project status see
> [`CLAUDE.md`](../CLAUDE.md).

This file was the memory for the recipe + image import. A fresh Claude Code
session had no prior chat context, so everything needed to resume was here.

**Branch (at the time):** `claude/phase-1-import` (all Phase 1 tooling lived here
before it was merged to `main`). The import session checked it out first:

```sh
git fetch origin claude/phase-1-import && git checkout claude/phase-1-import
```

## Two things a new session does NOT have

1. **The WordPress export.** The WXR XML is **not** in the repo (it's
   git-ignored and may contain private data). The user must **re-upload it** to
   the new session; use whatever path the upload provides as `--input`.
2. **Network egress.** Downloading needs the environment allowlist to include
   `blimacake.com`, `*.blimacake.com`, `*.flickr.com`, `*.staticflickr.com`,
   `*.static.flickr.com` (Custom network access, "include defaults" checked).
   Egress applies at session creation; verify with:

   ```sh
   curl -sS -m 20 -o /dev/null -w "%{http_code}\n" https://blimacake.com/
   ```

   `200`/`301`/`403-from-blimacake` (not `Host not in allowlist`) means it's
   reachable. If the body says `Host not in allowlist`, the allowlist didn't
   apply; start another fresh session.

## Locked decisions (do not re-litigate)

- **Scope:** recipes only. Import `post_type == post`; exclude Pages
  (About/Chelsea/Jackson/Brie/Books) and the `Blog of the Day` category.
- **Licence:** CC BY 4.0, attributed to **Blima Posluns**. (The repository has
  since been made public; it was private during the import.)
- **Images (store):** WordPress-hosted (50) and Flickr (110, Blima's own).
  Download highest quality, **strip ALL metadata/EXIF**, name `<slug>-NN.ext`,
  **commit directly** to the repo (no Git LFS).
  - Flickr quality: fetch the true original (`_o`) via the photo page; fall
    back to the `_k`→`_h`→`_b` size ladder.
- **Images (do NOT store):** ~11 hot-linked from third-party recipe sites
  (epicurious, Serious Eats, Food Network, etc.). Record source URL +
  attribution with `rights: third_party`; **store no binary**, do not request
  those hosts.
- **Branding:** store the homepage biscotti image original
  (`https://blimacake.com/wp-content/uploads/2019/02/biscotti_8074926357_o.jpg`)
  at `assets/branding/biscotti_8074926357_o.jpg` (EXIF stripped).

## Steps

```sh
# 0. checkout branch (above) + deps
pip install -r tools/requirements.txt

# 1. confirm what will be fetched (no network)
python tools/plan_media.py --input <UPLOADED.wxr> --out _meta/media-manifest.csv

# 2. SMALL BATCH FIRST for review (5 recipes, end to end)
python tools/download_media.py --input <UPLOADED.wxr> --limit 5 \
    --recipes recipes/ --media-map _meta/media-map.csv

# 3. once the batch looks right, full image download
python tools/download_media.py --input <UPLOADED.wxr> \
    --recipes recipes/ --media-map _meta/media-map.csv

# 4. branding image
curl -sSL -o assets/branding/biscotti_8074926357_o.jpg \
    https://blimacake.com/wp-content/uploads/2019/02/biscotti_8074926357_o.jpg
#    then strip its metadata (reuse download_media.strip_metadata or exiftool)

# 5. validate
python tools/check_images.py recipes/
```

## Fallback: download images locally (no cloud egress needed)

If the cloud egress allowlist can't be made to work, run the downloader on a
machine that can reach `blimacake.com` and Flickr, then push the images. The
cloud session only needs the WXR (not site access) to assemble recipe text.

```sh
git clone https://github.com/jposluns/blimacake.git
cd blimacake && git checkout claude/phase-1-import
python3 -m pip install -r tools/requirements.txt

# Downloads all WordPress + Flickr images (EXIF stripped, <slug>-NN.ext) and the
# biscotti branding image; writes _meta/media-map.csv. Use --limit 5 first.
python3 tools/download_media.py --input /path/to/blimacake.wxr --branding

python3 tools/check_images.py recipes/
git add recipes/ assets/ _meta/media-map.csv
git commit -m "Phase 1: import recipe images (local download)"
git push origin claude/phase-1-import
```

Then a cloud session assembles recipe text (next section) against a re-uploaded
WXR (no egress required for that part).

## After images: recipe text

The image step does not write recipe text. Next, assemble each recipe's
`index.md` from the WXR `content:encoded` (the source of truth), transcribing
**faithfully** and quote-verifying the risky fields (ingredient quantities,
temperatures, times, yields) per `.claude/rules/import-fidelity.md`. Wire the
downloaded images into the frontmatter `images[]`, set provenance
(`source_url`, `wp_guid`, `original_date`) and `rights`. Log fidelity
catches/escapes in `.working/hallucination-metrics.md` and per-recipe detail in
`.working/import-log.md`; append provenance rows to `_meta/source-map.csv`.

Stubs with empty `ingredients`/`steps` intentionally fail the schema gate;
recipes count as done only after verification.

## Open questions for the user (confirm before the full run)

1. Small batch of 5 for review first (recommended), or full image download in
   one pass with text verification batched after?
2. Third-party recipes: keep the source link + attribution in the recipe with
   `rights: third_party` and **no image**; confirm acceptable.

## Then

Open a PR from `claude/phase-1-import` into `main`, ensure the four CI gates are
green, and request review. Update `CHANGELOG.md`.

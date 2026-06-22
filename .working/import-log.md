# Import log

Per-recipe record of how each recipe entered the archive. One section per
import batch. Complements the machine-readable `_meta/source-map.csv`.

Template per recipe:

```text
### <recipe slug>
- Source: <source_url> (wp_guid: <guid>)
- WP categories: [...]  -> archive categories: [...]
- Images imported: N (list filenames)
- Quantities verified against source: yes/no, by whom, date
- Discrepancies / decisions: <none | describe + how flagged>
```

---

## Batch 1 — 2026-06-22 (review batch: first 5 in-scope posts with images)

Note: 5 source posts → 6 recipe files. The Orange Cranberry Coffee Cake post
was split into two recipes (the coffee cake + Julia's Cranberry Sauce) per owner
decision.

Imported via `tools/download_media.py --limit 5` (images) + faithful text
assembly from the WXR `content:encoded` (the source of truth). All risky fields
(quantities, temperatures, times, yields) quote-verified against the source.
Images: best available Flickr size is `_b` (1024×768) — Flickr no longer serves
the larger `_o`/`_k`/`_h` originals for these 2011-era uploads (they return
410 Gone), so `_b` is the correct best-available size. All stored images had
EXIF/metadata stripped (verified: 0 EXIF tags).

### new-years-apple-challah
- Source: https://blimacake.com/new-years-apple-challah/ (wp_guid: http://wordpress.blimacake.com/?p=84)
- WP categories: [Breads] -> archive categories: [Breads]
- Images imported: 1 (new-years-apple-challah-01.jpg, 1024×768, from Flickr 6167325949)
- Quantities verified against source: yes, Claude Code import, 2026-06-22 (pending owner review)
- Discrepancies / decisions: none. Source's three ingredient groupings (dough / apple mixture / egg wash and garnish) preserved in body.

### hot-italian-giardiniera
- Source: https://blimacake.com/hot-italian-giardiniera/ (wp_guid: http://wordpress.blimacake.com/?p=116)
- WP categories: [Salads] -> archive categories: [Salads]
- Images imported: 1 (hot-italian-giardiniera-01.jpg, 1024×768, from Flickr 8032465815)
- Quantities verified against source: yes, Claude Code import, 2026-06-22 (pending owner review)
- Discrepancies / decisions: SOURCE DEFECT preserved & flagged — the olive ingredient lines are garbled ('1  jar pimento-stuffed' is incomplete; 'green olives, chopped' is separated from it by the black-olive line). Confirmed garbled on the public blimacake.com page too; preserved verbatim, flagged in recipe `notes`, and queued in `.working/review-todo.md` for owner correction.

### black-bean-salad-with-pineapple
- Source: https://blimacake.com/black-bean-salad-with-pineapple/ (wp_guid: http://wordpress.blimacake.com/?p=131)
- WP categories: [Salads] -> archive categories: [Salads]
- Images imported: 1 (black-bean-salad-with-pineapple-01.jpg, 1024×768, from Flickr 5881336678)
- Quantities verified against source: yes, Claude Code import, 2026-06-22 (pending owner review)
- Discrepancies / decisions: minor source quirks preserved verbatim (trailing comma on '1 can black beans, drained,'; parenthetical 'Juice of 1/2 lime ( didnt have lime, used lemon)'; '1 tablespoons salt'). No correction made.

### orange-cranberry-coffee-cake
- Source: https://blimacake.com/orange-cranberry-coffee-cake/ (wp_guid: http://wordpress.blimacake.com/?p=132)
- WP categories: [Cakes] -> archive categories: [Cakes]
- Images imported: 1 (orange-cranberry-coffee-cake-01.jpg, 1024×768, from Flickr 6241244177)
- Quantities verified against source: yes, Claude Code import, 2026-06-22 (pending owner review)
- Discrepancies / decisions: the post contained a SECOND recipe ('Julia's Cranberry Sauce', credited to 'Julia'). Per owner decision (2026-06-22) it was split into its own recipe — see `recipes/sauces-rubs/julias-cranberry-sauce` below — and the coffee cake now references it as an accompanying sauce. Source typo 'Combine four' (for 'flour') preserved verbatim.

### julias-cranberry-sauce
- Source: https://blimacake.com/orange-cranberry-coffee-cake/ (wp_guid: http://wordpress.blimacake.com/?p=132 — published within the Orange Cranberry Coffee Cake post)
- WP categories: [n/a — embedded sub-recipe] -> archive categories: [Sauces & Rubs]
- Images imported: 0 (no image in source)
- Quantities verified against source: yes, Claude Code import, 2026-06-22 (pending owner review)
- Discrepancies / decisions: split out of the coffee cake post per owner decision; attributed to Julia (author: "Julia", rights.status: third_party, source: "Julia"). Cross-referenced from the coffee cake recipe.

### peach-blueberry-cake
- Source: https://blimacake.com/peach-blueberry-cake/ (wp_guid: http://wordpress.blimacake.com/?p=259)
- WP categories: [Cakes] -> archive categories: [Cakes]
- Images imported: 0 — IMAGE UNAVAILABLE UPSTREAM. The embedded Flickr photo (9678418557, 'IMG_3430') no longer exists (photo page returns 404 / is private); every size URL 404s. No binary could be archived. Recorded in recipe `notes` and `_meta/media-map.csv`.
- Quantities verified against source: yes, Claude Code import, 2026-06-22 (pending owner review)
- Discrepancies / decisions: SOURCE DEFECT preserved & flagged — the peach line '6 - 8 firm-ripe peaches sliced lengthwise, and sliced into 8 or 10  pitted' is garbled. Confirmed garbled on the public blimacake.com page too; preserved verbatim, flagged in `notes`, and queued in `.working/review-todo.md` for owner correction. Source typo '9--inch springform pan' preserved verbatim.

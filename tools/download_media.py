#!/usr/bin/env python3
"""Download recipe images from a WordPress (WXR) export into the archive.

Acquisition policy (decided for this project):
  * WordPress uploads  -> download the full-size original (follow the full-size
    link / strip the `-WxH` suffix). rights = original.
  * Flickr (Blima's)   -> fetch the true original (`_o`) by reading the photo
    page; fall back to the largest same-secret size (`_k`->`_h`->`_b`).
    rights = original.
  * Third-party hosts  -> NOT downloaded. We do not redistribute others'
    photos. The source URL + attribution are recorded (rights = third_party)
    for the recipe to reference; no binary is stored.

All stored images have their metadata stripped (EXIF etc.). Files are named
`<slug>-NN.<ext>` and written to recipes/<category>/<slug>/images/. A row per
image is appended to the media-map ledger.

Requires network egress to: blimacake.com, www.flickr.com, and the Flickr
static hosts (live.staticflickr.com / farm*.static.flickr.com). It performs no
requests to third-party recipe sites.

Usage:
    python tools/download_media.py --input wp-export/blimacake.wxr \\
        --recipes recipes/ --media-map _meta/media-map.csv [--limit N] [--dry-run]
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import io
import re
import sys
import time
import urllib.request
import urllib.error
import xml.etree.ElementTree as ET
from pathlib import Path

import plan_media as pm  # resolution logic (no network)

UA = ("Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) "
      "Chrome/124.0 Safari/537.36 (blimacake-archive-importer)")
FLICKR_ORIG_RE = re.compile(
    r"https?://(?:live\.staticflickr\.com|farm\d+\.static(?:\.flickr|flickr)\.com)/"
    r"[^\"'\s]+_o\.(?:jpg|jpeg|png|gif)", re.I)


def http_get(url, timeout=30):
    req = urllib.request.Request(url, headers={"User-Agent": UA,
                                               "Referer": "https://blimacake.com/"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.status, r.headers.get("Content-Type", ""), r.read()


def discover_flickr_original(photo_page_url):
    """Best-effort: read a Flickr photo page and return the `_o` original URL."""
    if not photo_page_url:
        return None
    try:
        status, _ctype, body = http_get(photo_page_url)
    except (urllib.error.URLError, ValueError, TimeoutError):
        return None
    if status != 200:
        return None
    m = FLICKR_ORIG_RE.search(body.decode("utf-8", "ignore"))
    return m.group(0) if m else None


def strip_metadata(data: bytes, ext: str) -> bytes:
    """Remove all embedded metadata. JPEG is stripped losslessly via piexif;
    other formats are re-encoded by Pillow without an info dict."""
    ext = ext.lower()
    if ext in ("jpg", "jpeg"):
        try:
            import piexif
            return piexif.remove(data)
        except Exception:
            pass
    try:
        from PIL import Image
        im = Image.open(io.BytesIO(data))
        out = io.BytesIO()
        fmt = im.format or {"jpg": "JPEG", "jpeg": "JPEG"}.get(ext, ext.upper())
        params = {"quality": 95} if fmt == "JPEG" else {}
        im.save(out, format=fmt, **params)  # no exif= => metadata dropped
        return out.getvalue()
    except Exception:
        return data  # never lose the image; worst case keep original bytes


def image_dims(data: bytes):
    try:
        from PIL import Image
        return Image.open(io.BytesIO(data)).size
    except Exception:
        return ("", "")


def fetch_best(candidates):
    """Try candidates largest-first; return (data, final_url) for the first that
    returns a real image, else (None, None)."""
    for url in candidates:
        try:
            status, ctype, data = http_get(url)
        except (urllib.error.URLError, ValueError, TimeoutError):
            continue
        if status == 200 and (ctype.startswith("image/") or len(data) > 1024):
            return data, url
    return None, None


def category_slug(item):
    import html as _h
    for c in pm.categories(item):
        # Decode HTML entities first (e.g. "Cookies &amp; Bars") so the folder
        # slug matches wxr_to_markdown.py's importer (-> "cookies-bars"), not
        # "cookies-amp-bars". Keep this consistent with the recipe text importer.
        name = _h.unescape(c)
        if name.lower() not in pm.EXCLUDED_CATS:
            slug = re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")
            return slug or "uncategorized"
    return "uncategorized"


def enumerate_images(item):
    body = pm.t(item.find("content:encoded", pm.NS))
    out = []
    n = 0
    for m in pm.IMG_BLOCK_RE.finditer(body):
        block = m.group(0)
        href = pm._html.unescape(m.group(1)) if hasattr(pm, "_html") else (m.group(1) or "")
        sm = pm.SRC_RE.search(block)
        if not sm:
            continue
        import html as _h
        src = _h.unescape(sm.group(1))
        href = _h.unescape(m.group(1) or "")
        alt = _h.unescape(am.group(1)) if (am := pm.ALT_RE.search(block)) else ""
        n += 1
        out.append((n, src, href, alt))
    return out


def main(argv):
    p = argparse.ArgumentParser(description=__doc__,
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--input", required=True)
    p.add_argument("--recipes", default="recipes/")
    p.add_argument("--media-map", default="_meta/media-map.csv")
    p.add_argument("--limit", type=int, default=0, help="max recipes (0 = all)")
    p.add_argument("--sleep", type=float, default=1.0, help="seconds between downloads")
    p.add_argument("--dry-run", action="store_true", help="resolve only; no download/write")
    p.add_argument("--branding", action="store_true",
                   help="also fetch the homepage biscotti branding original to assets/branding/")
    args = p.parse_args(argv[1:])

    root = ET.parse(args.input).getroot()
    posts = [i for i in root.iter("item") if pm.in_scope(i)]
    if args.limit:
        posts = [p_ for p_ in posts if enumerate_images(p_)][:args.limit]

    rows = []
    stored = skipped_tp = failed = 0
    for item in posts:
        slug = pm.slug_of(item)
        cat = category_slug(item)
        img_dir = Path(args.recipes) / cat / slug / "images"
        for n, src, href, alt in enumerate_images(item):
            kind, rights = pm.classify(pm.host_of(src))
            best, candidates, strategy = pm.resolve_best(src, href)
            ext = (pm.IMG_EXT_RE.search(best) or pm.IMG_EXT_RE.search(src))
            ext = ext.group(1).lower().replace("jpeg", "jpg") if ext else "jpg"
            target = f"{slug}-{n:02d}.{ext}"
            row = {"recipe_slug": slug, "category": cat, "n": f"{n:02d}",
                   "target_filename": target, "kind": kind, "rights_status": rights,
                   "source_url": best, "alt": alt, "stored": "no",
                   "sha256": "", "width": "", "height": "", "note": ""}

            if kind == "third_party":
                row["note"] = "not stored (third-party copyright); reference only"
                skipped_tp += 1
                rows.append(row)
                continue
            if args.dry_run:
                rows.append(row)
                continue

            cands = list(candidates)
            if kind == "flickr":
                orig = discover_flickr_original(href)
                if orig:
                    cands = [orig] + cands
                    strategy += "+photo-page-_o"
            data, final_url = fetch_best(cands)
            if not data:
                row["note"] = "DOWNLOAD FAILED (all candidates)"
                failed += 1
                rows.append(row)
                continue
            data = strip_metadata(data, ext)
            img_dir.mkdir(parents=True, exist_ok=True)
            (img_dir / target).write_bytes(data)
            row["stored"] = "yes"
            row["source_url"] = final_url
            row["sha256"] = hashlib.sha256(data).hexdigest()
            row["width"], row["height"] = image_dims(data)
            stored += 1
            rows.append(row)
            print(f"WROTE {cat}/{slug}/images/{target}  ({len(data)} bytes)")
            time.sleep(args.sleep)

    if args.branding and not args.dry_run:
        url = ("https://blimacake.com/wp-content/uploads/2019/02/"
               "biscotti_8074926357_o.jpg")
        data, final_url = fetch_best([url])
        if data:
            data = strip_metadata(data, "jpg")
            dest = Path("assets/branding/biscotti_8074926357_o.jpg")
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(data)
            print(f"WROTE {dest}  ({len(data)} bytes)  sha256={hashlib.sha256(data).hexdigest()[:12]}")
        else:
            print("WARN: branding image download failed")

    if not args.dry_run or True:
        Path(args.media_map).parent.mkdir(parents=True, exist_ok=True)
        with open(args.media_map, "w", newline="", encoding="utf-8") as fh:
            w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()) if rows else
                               ["recipe_slug"])
            w.writeheader()
            w.writerows(rows)
    print(f"\nrecipes: {len(posts)} | images stored: {stored} | "
          f"third-party (reference only): {skipped_tp} | failed: {failed}")
    print(f"media-map -> {args.media_map}")
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))

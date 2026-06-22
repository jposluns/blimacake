#!/usr/bin/env python3
"""Plan recipe image acquisition from a WordPress (WXR) export — no network.

Reads the export, and for every in-scope recipe post enumerates the images
embedded in its body (in document order). For each image it resolves the
best-quality candidate URL per host, classifies provenance/rights, and proposes
a target filename (`<slug>-NN.ext`). Output is a manifest CSV that a human can
review *before* any bytes are downloaded.

This module holds the deterministic resolution logic that the (network-using)
downloader will reuse. It deliberately performs NO downloads.

Usage:
    python tools/plan_media.py --input wp-export/blimacake.wxr --out _meta/media-manifest.csv
"""
from __future__ import annotations

import argparse
import csv
import html
import re
import sys
import xml.etree.ElementTree as ET
from collections import Counter
from urllib.parse import urlparse

NS = {
    "wp": "http://wordpress.org/export/1.2/",
    "content": "http://purl.org/rss/1.0/modules/content/",
}

# Categories that are NOT recipes (case-insensitive). Pages (dogs/books/About)
# are excluded separately by restricting to post_type == "post".
EXCLUDED_CATS = {
    "brie", "jackson", "chelsea", "books", "reading",
    "uncategorized", "blog of the day",
}

IMG_EXT_RE = re.compile(r"\.(jpe?g|png|gif|webp|avif)(?:$|\?)", re.I)
# An <img>, optionally wrapped in <a href="...">
IMG_BLOCK_RE = re.compile(
    r'(?:<a[^>]*\bhref="([^"]*)"[^>]*>\s*)?<img\b[^>]*>', re.I | re.S)
ATTR_RE = lambda name: re.compile(r'\b%s="([^"]*)"' % name, re.I)
SRC_RE, ALT_RE = ATTR_RE("src"), ATTR_RE("alt")
WP_SIZE_SUFFIX = re.compile(r"-\d{2,4}x\d{2,4}(?=\.[A-Za-z0-9]+$)")
# Flickr static URL: .../<server>/<id>_<secret>[_<size>].<ext>
FLICKR_STATIC = re.compile(
    r"^https?://(?:farm\d+\.static\.flickr\.com|live\.staticflickr\.com|"
    r"farm\d+\.staticflickr\.com)/", re.I)
FLICKR_NAME = re.compile(r"^(\d+)_([0-9a-fA-F]+)(?:_[a-z0-9]+)?\.(\w+)$")


def t(el, default=""):
    return el.text if el is not None and el.text is not None else default


def categories(item):
    return [c.text or "" for c in item.findall("category")
            if c.get("domain") == "category"]


def in_scope(item):
    if t(item.find("wp:post_type", NS)) != "post":
        return False
    if t(item.find("wp:status", NS)) != "publish":
        return False
    cats = {c.lower() for c in categories(item)}
    return not (cats & EXCLUDED_CATS)


def host_of(url):
    return urlparse(url).netloc.lower()


def classify(src_host):
    if "blimacake.com" in src_host:
        return "wp_upload", "original"          # Blima's own, on her server
    if "flickr" in src_host:
        return "flickr", "original"             # Blima's Flickr (blima1)
    return "third_party", "third_party"         # hot-linked from another site


def resolve_best(src, href):
    """Return (best_url, candidates, strategy) without touching the network.

    candidates is an ordered list the downloader should try (largest first),
    falling back to `src`.
    """
    src_host = host_of(src)
    kind, _ = classify(src_host)

    if kind == "wp_upload":
        # A direct-image <a href> is usually the full-size original.
        if href and IMG_EXT_RE.search(href) and "blimacake.com" in host_of(href):
            return href, [href, src], "wp:link-to-full"
        # Otherwise strip the WordPress -WxH size suffix to get the upload original.
        full = WP_SIZE_SUFFIX.sub("", src)
        cands = [full] if full != src else []
        cands.append(src)
        return cands[0], cands, "wp:strip-size-suffix"

    if kind == "flickr":
        m = FLICKR_NAME.fullmatch(urlparse(src).path.rsplit("/", 1)[-1])
        if m:
            base = src.rsplit("/", 1)[0]
            ident, secret, ext = m.groups()
            # Same-secret size ladder (largest first). True original (_o) needs
            # the original secret/format from the photo page, so the downloader
            # may consult `href` (the Flickr photo page) to obtain it.
            ladder = [f"{base}/{ident}_{secret}_{s}.{ext}"
                      for s in ("k", "h", "b")]
            cands = ladder + [src]
            return cands[0], cands, "flickr:size-ladder(+photo-page for _o)"
        return src, [src], "flickr:as-is"

    # third_party: prefer a direct-image link if present, else the src as-is.
    if href and IMG_EXT_RE.search(href):
        return href, [href, src], "third-party:link"
    return src, [src], "third-party:as-is"


def slug_of(item):
    name = t(item.find("wp:post_name", NS))
    if name:
        return name
    title = html.unescape(t(item.find("title"))).lower()
    s = re.sub(r"[^a-z0-9]+", "-", title).strip("-")
    return s or "recipe"


def main(argv):
    p = argparse.ArgumentParser(description=__doc__,
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--input", required=True)
    p.add_argument("--out", default="_meta/media-manifest.csv")
    args = p.parse_args(argv[1:])

    root = ET.parse(args.input).getroot()
    posts = [i for i in root.iter("item") if in_scope(i)]

    rows = []
    host_counter, kind_counter = Counter(), Counter()
    for post in posts:
        slug = slug_of(post)
        body = t(post.find("content:encoded", NS))
        n = 0
        for m in IMG_BLOCK_RE.finditer(body):
            block = m.group(0)
            href = m.group(1) or ""
            sm = SRC_RE.search(block)
            if not sm:
                continue
            src = html.unescape(sm.group(1))
            href = html.unescape(href)
            alt = html.unescape(am.group(1)) if (am := ALT_RE.search(block)) else ""
            n += 1
            kind, rights = classify(host_of(src))
            best, cands, strategy = resolve_best(src, href)
            ext = (IMG_EXT_RE.search(best) or IMG_EXT_RE.search(src))
            ext = ext.group(1).lower().replace("jpeg", "jpg") if ext else "jpg"
            rows.append({
                "recipe_slug": slug,
                "n": f"{n:02d}",
                "target_filename": f"{slug}-{n:02d}.{ext}",
                "kind": kind,
                "rights_status": rights,
                "src_host": host_of(src),
                "best_url": best,
                "candidates": " | ".join(cands),
                "strategy": strategy,
                "link_href": href,
                "img_src": src,
                "alt": alt,
            })
            host_counter[host_of(src)] += 1
            kind_counter[kind] += 1

    fieldnames = ["recipe_slug", "n", "target_filename", "kind", "rights_status",
                  "src_host", "best_url", "candidates", "strategy",
                  "link_href", "img_src", "alt"]
    with open(args.out, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=fieldnames)
        w.writeheader()
        w.writerows(rows)

    print(f"in-scope recipe posts: {len(posts)}")
    print(f"images planned: {len(rows)}  ->  {args.out}")
    print("\nby provenance:")
    for k, v in kind_counter.most_common():
        print(f"   {v:>4}  {k}")
    print("\nthird-party hosts (need a rights decision):")
    for h, v in sorted(((h, v) for h, v in host_counter.items()
                        if classify(h)[0] == "third_party"), key=lambda x: -x[1]):
        print(f"   {v:>4}  {h}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))

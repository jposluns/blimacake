#!/usr/bin/env python3
"""Deterministic WordPress (WXR) -> Markdown importer for the recipe archive.

This is the *only* sanctioned way recipe content enters the archive. It reads a
native WordPress export (Tools -> Export -> "All content", a `.wxr`/`.xml`
file) and emits recipe page bundles. It does NOT invent or paraphrase content.

Phase-0 status: `--list-categories` is fully functional and is the first step
of an import — run it to decide which WordPress categories are recipes (vs the
out-of-scope dogs and books). Conversion (`--out`) emits faithful Markdown
stubs that MUST then be quote-verified per `.claude/rules/import-fidelity.md`
before they are considered done.

Usage:
    # Inspect what's in the export (no files written):
    python tools/wxr_to_markdown.py --input wp-export/blimacake.wxr --list-categories

    # Convert selected categories to recipe bundles:
    python tools/wxr_to_markdown.py --input wp-export/blimacake.wxr \\
        --categories Desserts Breads --out recipes/ [--download-images]

Never commit the input export — it is git-ignored (see .gitignore).
"""
from __future__ import annotations

import argparse
import sys
import html as _html
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path
from urllib.parse import urlparse

NS = {
    "wp": "http://wordpress.org/export/1.2/",
    "content": "http://purl.org/rss/1.0/modules/content/",
    "dc": "http://purl.org/dc/elements/1.1/",
    "excerpt": "http://wordpress.org/export/1.2/excerpt/",
}

# Categories that are out of scope for this archive (case-insensitive). Pages
# (dogs/books/About) are excluded separately by importing post_type == "post".
EXCLUDED = {"brie", "jackson", "chelsea", "books", "reading",
            "uncategorized", "blog of the day"}


def text(el, default=""):
    return el.text if el is not None and el.text is not None else default


def item_categories(item) -> list[str]:
    cats = []
    for c in item.findall("category"):
        if c.get("domain") == "category":
            name = c.get("nicename") or (c.text or "")
            if name:
                cats.append(_html.unescape(c.text or name))
    return cats


def published_posts(root):
    for item in root.iter("item"):
        post_type = text(item.find("wp:post_type", NS))
        status = text(item.find("wp:status", NS))
        if post_type in {"post", "page"} and status == "publish":
            yield item


def cmd_list_categories(root) -> int:
    counter: Counter[str] = Counter()
    for item in published_posts(root):
        for cat in item_categories(item):
            counter[cat] += 1
    if not counter:
        print("No categories found on published posts/pages.")
        return 0
    print("WordPress categories on published content (count):\n")
    width = max(len(c) for c in counter)
    for cat, n in sorted(counter.items(), key=lambda kv: (-kv[1], kv[0].lower())):
        flag = "  [excluded by default]" if cat.lower() in EXCLUDED else ""
        print(f"  {cat.ljust(width)}  {n:>4}{flag}")
    print(
        "\nReview this list, then pass the recipe categories to --categories. "
        "Record the mapping in _meta/taxonomy.yml."
    )
    return 0


def slugify(s: str) -> str:
    out = []
    for ch in s.lower().strip():
        if ch.isalnum():
            out.append(ch)
        elif ch in " -_":
            out.append("-")
    slug = "".join(out)
    while "--" in slug:
        slug = slug.replace("--", "-")
    return slug.strip("-") or "recipe"


def html_to_markdown(html: str) -> str:
    try:
        from markdownify import markdownify
        return markdownify(html, heading_style="ATX").strip()
    except ImportError:
        # Fallback: keep raw HTML so nothing is silently lost; flag loudly.
        return (
            "<!-- markdownify not installed; raw HTML preserved. "
            "Run: pip install -r tools/requirements.txt -->\n\n" + html.strip()
        )


def cmd_convert(root, categories: list[str], out: Path, download_images: bool) -> int:
    wanted = {c.lower() for c in categories}
    written = 0
    for item in published_posts(root):
        # Recipes are posts only; pages (dogs/books/About) are out of scope.
        if text(item.find("wp:post_type", NS)) != "post":
            continue
        cats = item_categories(item)
        if not any(c.lower() in wanted for c in cats):
            continue
        if any(c.lower() in EXCLUDED for c in cats):
            print(f"SKIP (excluded category): {_html.unescape(text(item.find('title')))}")
            continue

        title = _html.unescape(text(item.find("title"))).strip()
        link = text(item.find("link"))
        guid = text(item.find("guid"))
        date = text(item.find("wp:post_date", NS))[:10]
        body_html = text(item.find("content:encoded", NS))
        slug = text(item.find("wp:post_name", NS)) or slugify(title)

        category = slugify(cats[0]) if cats else "uncategorized"
        recipe_dir = out / category / slug
        recipe_dir.mkdir(parents=True, exist_ok=True)
        (recipe_dir / "images").mkdir(exist_ok=True)

        body_md = html_to_markdown(body_html)
        fm = [
            "---",
            f'title: "{title}"',
            f'slug: "{slug}"',
            'author: "Blima Posluns"',
            f"categories: {cats!r}",
            "tags: []",
            f'source_url: "{link}"',
            f'wp_guid: "{guid}"',
            f'original_date: "{date}"',
            'imported_date: ""',
            'yield: ""',
            'prep_time: ""',
            'cook_time: ""',
            "ingredients: []   # TODO: extract from body and QUOTE-VERIFY against source",
            "steps: []         # TODO: extract from body and QUOTE-VERIFY against source",
            "images: []        # TODO: list downloaded images",
            'notes: "Imported stub — risky fields not yet verified."',
            'license: "CC-BY-4.0"',
            "verification:",
            "  quantities_verified: false",
            '  verified_by: ""',
            '  verified_date: ""',
            "---",
            "",
            f"# {title}",
            "",
            body_md,
            "",
        ]
        (recipe_dir / "index.md").write_text("\n".join(fm), encoding="utf-8")
        written += 1
        print(f"WROTE {recipe_dir/'index.md'}")
        if download_images:
            print("  (note: image download not yet implemented — see roadmap)")

    print(
        f"\nWrote {written} recipe stub(s). These are NOT done: extract and "
        "quote-verify ingredients/steps/quantities per import-fidelity rules, "
        "fill provenance into _meta/source-map.csv, and log in .working/."
    )
    return 0


def main(argv: list[str]) -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--input", required=True, help="Path to the WXR export (.wxr/.xml)")
    p.add_argument("--list-categories", action="store_true", help="Print categories and counts, then exit")
    p.add_argument("--categories", nargs="*", default=[], help="Category names to import")
    p.add_argument("--out", default="recipes/", help="Output directory (default: recipes/)")
    p.add_argument("--download-images", action="store_true", help="(roadmap) download referenced media")
    args = p.parse_args(argv[1:])

    src = Path(args.input)
    if not src.exists():
        print(f"error: input not found: {src}")
        return 2
    try:
        root = ET.parse(src).getroot()
    except ET.ParseError as exc:
        print(f"error: could not parse WXR XML: {exc}")
        return 2

    if args.list_categories:
        return cmd_list_categories(root)
    if not args.categories:
        print("Nothing to do. Pass --list-categories first, then --categories <names>.")
        return 0
    return cmd_convert(root, args.categories, Path(args.out), args.download_images)


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))

#!/usr/bin/env python3
"""Add a navigation breadcrumb to the top of every recipe page (idempotent).

A guest who lands on a single recipe (from a search engine or a shared link) gets a
way back to the category, the full index, and the home page. The breadcrumb is one
line, prefixed with an HTML comment marker (`<!-- nav -->`) so that:

  * on GitHub it renders as links (the comment is invisible);
  * it is easy to regenerate (the marked line is replaced, never duplicated);
  * the EPUB build strips it (relative repository links do not apply in the book).

It touches only the body, never the frontmatter or the `steps:`/ingredient content,
so cook-from values are untouched.

  python3 tools/add_breadcrumbs.py            # apply
  python3 tools/add_breadcrumbs.py --check     # report only
"""
import re
import sys
from pathlib import Path

import yaml

REPO = Path(__file__).resolve().parent.parent
RECIPES = REPO / "recipes"
MARK = "<!-- nav -->"


def crumb(cat_label: str) -> str:
    return (f"{MARK} [Home](../../../README.md) &middot; "
            f"[All recipes](../../README.md) &middot; "
            f"[{cat_label}](../README.md)")


def main() -> int:
    check = "--check" in sys.argv
    changed = 0
    for md in sorted(RECIPES.rglob("index.md")):
        if "_TEMPLATE" in md.parts:
            continue
        text = md.read_text(encoding="utf-8")
        parts = text.split("---", 2)
        if len(parts) < 3:
            continue
        front = yaml.safe_load(parts[1]) or {}
        cats = front.get("categories") or []
        if not cats:
            continue
        line = crumb(str(cats[0]).strip())
        body_lines = parts[2].split("\n")
        # drop any existing breadcrumb line
        body_lines = [l for l in body_lines if not l.lstrip().startswith(MARK)]
        # insert after the first level-1 heading
        out, inserted = [], False
        for l in body_lines:
            out.append(l)
            if not inserted and re.match(r"#\s+\S", l.strip()):
                out.append("")
                out.append(line)
                inserted = True
        new_body = re.sub(r"\n{3,}", "\n\n", "\n".join(out))
        new_text = parts[0] + "---" + parts[1] + "---" + new_body
        if new_text != text:
            changed += 1
            if not check:
                md.write_text(new_text, encoding="utf-8")
    print(f"{'would update' if check else 'updated'} {changed} recipe(s)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

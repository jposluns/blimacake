#!/usr/bin/env python3
"""Generate browsing READMEs for the recipe archive.

Writes:
  recipes/README.md                 -- index of all categories (count + preview)
  recipes/<category>/README.md      -- index of that category's recipes (title + thumbnail)

Everything is derived from each recipe's frontmatter/body, so the indexes stay
accurate and can be regenerated any time:

    python3 tools/gen_readmes.py

Idempotent; run it after adding/removing/retitling recipes.
"""
import re, html
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
RECIPES = REPO / "recipes"
TAXONOMY = REPO / "_meta" / "taxonomy.yml"
THUMB_H = 90  # px; fixed-height thumbnails keep table rows tidy

def load_labels():
    """slug -> human label, from _meta/taxonomy.yml (best-effort)."""
    labels = {}
    if TAXONOMY.exists():
        txt = TAXONOMY.read_text()
        # only the `categories:` block (stop at the `excluded:` block)
        cat = txt.split("\nexcluded:", 1)[0]
        for m in re.finditer(r'^  ([a-z0-9-]+):\n    label: "([^"]+)"', cat, re.M):
            labels[m.group(1)] = m.group(2)
    return labels

def esc_cell(s):
    """Escape a string for use inside a Markdown table cell."""
    return s.replace("\\", "\\\\").replace("|", "\\|")

def fm_value(text, key):
    m = re.search(rf'^{key}: "(.*)"', text, re.M)
    return m.group(1) if m else ""

def first_image(text):
    """Return the first image filename (e.g. 'images/foo.jpg') or ''."""
    m = re.search(r'^images:\s*\n((?:  - .*\n(?:    .*\n)*)+)', text, re.M)
    if not m:
        return ""
    fm = re.search(r'^  - file: "([^"]+)"', m.group(1), re.M)
    return fm.group(1) if fm else ""

FORK_RE = re.compile(
    r'forked into its own recipe.*?remains inline in (.*?), where it is originally used',
    re.S)
LINK_RE = re.compile(r'\[([^\]]+)\]\((\.\./\.\./[^)]+)\)')

def fork_origins(text):
    """Return list of (parent_title, link_from_category_readme) or []."""
    m = FORK_RE.search(text)
    if not m:
        return []
    out = []
    for title, link in LINK_RE.findall(m.group(1)):
        # fork body links are ../../<dir>/<slug>/index.md (relative to the fork
        # dir); from recipes/<category>/README.md drop one '../'
        out.append((title.strip(), link.replace("../../", "../", 1)))
    return out

def recipe_info(slug_dir):
    text = (slug_dir / "index.md").read_text()
    return {
        "slug": slug_dir.name,
        "title": fm_value(text, "title") or slug_dir.name,
        "image": first_image(text),
        "forks": fork_origins(text),
    }

def thumb(src_rel, alt):
    if not src_rel:
        return "-"
    alt = html.escape(alt, quote=True)
    return f'<img src="{src_rel}" alt="{alt}" height="{THUMB_H}">'

def main():
    labels = load_labels()
    cats = sorted(
        d for d in RECIPES.iterdir()
        if d.is_dir() and d.name != "_TEMPLATE" and (d / ".").exists()
    )
    cat_rows = []
    grand_total = 0

    for cat in cats:
        recs = sorted(
            (recipe_info(s) for s in cat.iterdir()
             if s.is_dir() and (s / "index.md").exists()),
            key=lambda r: r["title"].casefold(),
        )
        if not recs:
            continue
        label = labels.get(cat.name, cat.name.replace("-", " ").title())
        grand_total += len(recs)

        lines = [
            f'<!-- meta: title="{label}" | type="recipe-category-index" | archive="blimacake" -->',
            f"# {label}",
            "",
            "[Home](../../README.md) &middot; [All recipes](../README.md) "
            "&middot; [By tag](../tags.md) &middot; "
            "[Get the cookbook](../../BlimaCake.epub)",
            "",
            f"{len(recs)} {label} recipe{'s' if len(recs) != 1 else ''} from "
            "Blima's kitchen. Open any recipe below for the ingredients and "
            "method, with photos.",
            "",
            "| Recipe | Preview |",
            "| --- | --- |",
        ]
        for r in recs:
            name = f'[{esc_cell(r["title"])}]({r["slug"]}/index.md)'
            if r["forks"]:
                origins = ", ".join(
                    f'[{esc_cell(t)}]({lnk})' for t, lnk in r["forks"])
                name += f' <sub>(component of {origins})</sub>'
            src = f'{r["slug"]}/{r["image"]}' if r["image"] else ""
            lines.append(f'| {name} | {thumb(src, r["title"])} |')
        lines.append("")
        (cat / "README.md").write_text("\n".join(lines))

        # category preview = first recipe in the category that has an image
        prev = next((r for r in recs if r["image"]), None)
        prev_src = f'{cat.name}/{prev["slug"]}/{prev["image"]}' if prev else ""
        cat_rows.append((label, cat.name, len(recs),
                         thumb(prev_src, label)))

    # top-level index
    top = [
        '<!-- meta: title="Recipes" | type="recipe-index" | archive="blimacake" -->',
        "# Recipes",
        "",
        "[Home](../README.md) &middot; [By tag](tags.md) &middot; "
        "[Get the cookbook](../BlimaCake.epub)",
        "",
        f"All of Blima's recipes, **{grand_total}** in total across "
        f"**{len(cat_rows)} categories**. Pick a category to browse, or search "
        "[by tag](tags.md). You can also read the whole collection as a "
        "[downloadable cookbook](../BlimaCake.epub).",
        "",
        "| Category | Recipes | Preview |",
        "| --- | --- | --- |",
    ]
    for label, slug, n, prev in sorted(cat_rows, key=lambda x: x[0].casefold()):
        top.append(f'| [{esc_cell(label)}]({slug}/README.md) | {n} | {prev} |')
    top.append("")
    (RECIPES / "README.md").write_text("\n".join(top))

    print(f"wrote recipes/README.md + {len(cat_rows)} category READMEs "
          f"({grand_total} recipes)")

if __name__ == "__main__":
    main()

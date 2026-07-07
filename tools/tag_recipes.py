#!/usr/bin/env python3
"""Assign controlled tags to recipes and build a tag index (curation phase, ADR 0002).

Tags come ONLY from the vocabulary in _meta/tags.yml and are derived from
evidence in each recipe: its category (course facet), title + ingredients
(ingredient facet), steps (technique facet), and the Passover category
(occasion). Nothing is invented. Deterministic and idempotent.

  python3 tools/tag_recipes.py            # write tags + recipes/tags.md
  python3 tools/tag_recipes.py --check    # report only, write nothing

Re-run after adding/retitling/moving recipes.
"""
import re, sys, yaml
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
RECIPES = REPO / "recipes"
TAGS_YML = REPO / "_meta" / "tags.yml"

def load_vocab():
    data = yaml.safe_load(TAGS_YML.read_text())
    vocab = set()
    for grp in data.values():
        vocab.update(grp)
    return vocab

# category dir -> course tags
COURSE = {
    "appetizers": ["appetizer"], "breads": ["bread"], "breakfast-brunch": ["breakfast"],
    "cakes": ["cake", "dessert"], "cookies-bars": ["cookie", "bar", "dessert"],
    "desserts": ["dessert"], "drinks": ["drink"], "main-courses": ["main-course"],
    "muffins": ["muffin"], "passover": ["passover"], "pies": ["pie", "dessert"],
    "salads": ["salad"], "seafood": ["seafood", "main-course"],
    "side-dishes": ["side-dish"], "soups": ["soup"],
}
# sauces-rubs: refine by title keyword
SR_RULES = [("rub", r"\brub\b|magic dust|spice rub"), ("dressing", r"dressing|vinaigrette"),
            ("marinade", r"marinade"), ("glaze", r"glaze"), ("frosting", r"frosting"),
            ("topping", r"topping|crumble|streusel|croutons"), ("condiment", r"jam|jelly|butter\b|relish"),
            ("sauce", r"")]

ING = {
 'chocolate': r'chocolat|cocoa|cacao', 'lemon': r'lemon', 'lime': r'\blime', 'orange': r'orange',
 'blueberry': r'blueberr', 'raspberry': r'raspberr', 'strawberry': r'strawberr',
 'cranberry': r'cranberr', 'cherry': r'cherr', 'peach': r'peach', 'mango': r'mango',
 'apple': r'\bapple', 'banana': r'banana', 'pumpkin': r'pumpkin', 'avocado': r'avocado',
 'almond': r'almond', 'pecan': r'pecan', 'walnut': r'walnut', 'peanut': r'peanut',
 'coconut': r'coconut', 'cinnamon': r'cinnamon', 'ginger': r'ginger',
 'cream-cheese': r'cream cheese', 'cheese': r'cheese',
 'chicken': r'chicken', 'beef': r'\bbeef\b|short rib|brisket|ground chuck',
 'salmon': r'salmon', 'mushroom': r'mushroom', 'tomato': r'tomato', 'garlic': r'garlic',
 'barley': r'barley', 'rice': r'\brice\b', 'quinoa': r'quinoa', 'lentil': r'lentil',
 'chickpea': r'chickpea|chick pea|garbanzo', 'bean': r'\bbean',
 'potato': r'potato', 'butternut-squash': r'butternut', 'caramel': r'caramel',
 'honey': r'honey', 'maple': r'maple', 'vanilla': r'vanilla', 'oats': r'\boat',
 'coffee': r'coffee|espresso',
}
TECH = {'baked': r'\bbake', 'grilled': r'\bgrill', 'roasted': r'\broast', 'frozen': r'\bfreez'}

def fm_block(text):
    parts = text.split("---", 2)
    return parts[1] if len(parts) >= 3 else ""

def field_lines(fm, key):
    m = re.search(rf'^{key}:\s*\n((?:  - .*\n)*)', fm, re.M)
    if not m: return []
    return re.findall(r'^  - "?(.*?)"?\s*$', m.group(1), re.M)

def tags_for(path, vocab):
    text = path.read_text()
    fm = fm_block(text)
    cat = path.parts[-3]
    title = ""
    mt = re.search(r'^title: "(.*)"', fm, re.M)
    if mt: title = mt.group(1)
    ings = field_lines(fm, "ingredients")
    steps = field_lines(fm, "steps")
    tags = []
    # course
    if cat == "sauces-rubs":
        tl = title.lower()
        for tag, pat in SR_RULES:
            if pat == "" or re.search(pat, tl):
                tags.append(tag); break
    else:
        tags += COURSE.get(cat, [])
    # passover recipes: also infer a dessert/course hint from title
    if cat == "passover":
        tl = title.lower()
        if re.search(r'cake|cookie|brownie|bar|torte|mousse|fruitcake|pecan bars', tl):
            tags.append("dessert")
    blob = (title + " | " + " | ".join(ings)).lower()
    for tag, pat in ING.items():
        if re.search(pat, blob):
            tags.append(tag)
    stepblob = " ".join(steps).lower()
    for tag, pat in TECH.items():
        if re.search(pat, stepblob):
            tags.append(tag)
    # dedupe, keep only vocab, sorted
    seen = []
    for t in tags:
        if t in vocab and t not in seen:
            seen.append(t)
    return sorted(seen)

def write_tags(path, tags, write=True):
    text = path.read_text()
    inline = "[" + ", ".join(f'"{t}"' for t in tags) + "]"
    new, n = re.subn(r'^tags:.*$', f'tags: {inline}', text, count=1, flags=re.M)
    if n and new != text and write:
        path.write_text(new)
    return new != text

def main():
    vocab = load_vocab()
    check = "--check" in sys.argv
    files = [f for f in sorted(RECIPES.glob("*/*/index.md")) if "_TEMPLATE" not in f.parts]
    index = {}   # tag -> list of (title, link)
    changed = 0
    for f in files:
        tags = tags_for(f, vocab)
        if write_tags(f, tags, write=not check):
            changed += 1
        mt = re.search(r'^title: "(.*)"', fm_block(f.read_text()), re.M)
        title = mt.group(1) if mt else f.parts[-2]
        link = "/".join(f.parts[-3:])     # category/slug/index.md
        for t in tags:
            index.setdefault(t, []).append((title, link))
    # build recipes/tags.md
    if not check:
        data = yaml.safe_load(TAGS_YML.read_text())
        out = ['<!-- meta: title="Recipes by tag" | type="recipe-tag-index" | archive="blimacake" -->',
               "# Recipes by tag", "",
               "[Home](../README.md) &middot; [All recipes](README.md) &middot; "
               "[Get the cookbook](../BlimaCake.epub)", "",
               "Find a recipe by what is in it or how it is made. Tap any tag "
               "group below and follow a recipe link.", ""]
        for facet in ("course", "ingredient", "technique", "occasion"):
            out.append(f"## {facet.title()}"); out.append("")
            for tag in data.get(facet, []):
                recs = sorted(index.get(tag, []), key=lambda r: r[0].casefold())
                if not recs: continue
                links = ", ".join(f"[{t}]({l})" for t, l in recs)
                out.append(f"- **{tag}** ({len(recs)}): {links}")
            out.append("")
        (RECIPES / "tags.md").write_text("\n".join(out).rstrip() + "\n")
    verb = "would tag" if check else "tagged"
    distinct = sum(1 for t in index if index[t])
    print(f"{verb} {len(files)} recipes; {changed} frontmatter changes; {distinct} tags in use")

if __name__ == "__main__":
    main()

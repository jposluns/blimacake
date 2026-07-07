#!/usr/bin/env python3
"""Build a distributable EPUB3 of the Blima Cake recipe archive.

Why this exists
---------------
The archive is portable Markdown + frontmatter, designed to stand alone once the
site retires. This tool packages it into a single, e-reader-friendly EPUB3 that
can live at the repo root for people to sideload onto their Kindle/Kobo/Apple
Books. It is deterministic and re-runnable (like the other tools in `tools/`).
No external binaries (no pandoc); an EPUB is a structured ZIP, built here with
the standard library plus PyYAML and Pillow (photos + cover only).

Structure & navigation
-----------------------
* Sections are the taxonomy categories, in taxonomy order, with one addition:
  the sweet component "forks" (frostings, glazes, fillings, streusels, …), which
  are otherwise orphaned under "Desserts", get their own section
  **"Frostings, Fillings & Toppings"** placed right after Desserts and sub-grouped
  by component type. Savory forks stay in **Sauces & Rubs** (their real home).
* Every entry has a three-level locator `S.b.i` (Section number, sub-bucket
  letter, item number) baked into the visible text (list auto-numbering is off),
  e.g. `4.c.3`. In recipe categories the bucket letter is the first letter of the
  (alphabetically sorted) title; in the components section it groups by type.
* Forks are kept **inline** in their parent recipe AND listed on their own in the
  appropriate section, cross-referenced both ways by locator (parent → component,
  component → parent).
* The reader-facing text is each recipe's body; curation-internal frontmatter
  `notes` are not printed.

Usage
-----
    python3 tools/build_epub.py                 # -> BlimaCake.epub
    python3 tools/build_epub.py --no-images     # tiny text-only build
    python3 tools/build_epub.py --out /tmp/book.epub --date 2026-07-03
"""
from __future__ import annotations

import argparse
import html
import io
import re
import uuid
import zipfile
from datetime import date
from pathlib import Path

import yaml

REPO = Path(__file__).resolve().parent.parent
RECIPES = REPO / "recipes"
TAXONOMY = REPO / "_meta" / "taxonomy.yml"

BOOK_TITLE = "Blima Cake"
BOOK_SUBTITLE = "The Recipe Archive"
BOOK_AUTHOR = "Blima Posluns"
BOOK_LANG = "en"
BOOK_RIGHTS = "CC BY 4.0"
SOURCE_SITE = "blimacake.com"
BOOK_ID = "urn:uuid:" + str(uuid.uuid5(uuid.NAMESPACE_URL, "https://blimacake.com/epub"))

FONT_DIR = Path("/usr/share/fonts/truetype/dejavu")
SIGNATURE_PHOTO = REPO / "assets" / "branding" / "biscotti_8074926357_o.jpg"

# Sweet component forks (filed under "Desserts") get their own section.
SWEET_SECTION = "Frostings, Fillings & Toppings"
# Component-type buckets for that section; first regex match wins (priority order).
COMPONENT_TYPES = [
    ("Ganache", r"ganache"),
    ("Whipped Creams", r"whipped cream|chantilly"),
    ("Frostings & Icings", r"frosting|icing|buttercream"),
    ("Fillings & Curds", r"filling|curd|custard"),
    ("Streusels, Crumbles & Toppings", r"streusel|crumble|crumb|topping|crunch"),
    ("Glazes & Syrups", r"glaze|syrup"),
    ("Sauces & Swirls", r"sauce|drizzle|swirl"),
]
# Display order for the component groups (independent of classify priority above).
COMPONENT_ORDER = [
    "Frostings & Icings", "Glazes & Syrups", "Fillings & Curds",
    "Streusels, Crumbles & Toppings", "Whipped Creams", "Ganache",
    "Sauces & Swirls", "Other sweet components",
]


def component_group(title: str) -> str:
    for name, pat in COMPONENT_TYPES:
        if re.search(pat, title, re.I):
            return name
    return "Other sweet components"


# --------------------------------------------------------------------------- #
# Frontmatter / recipe loading
# --------------------------------------------------------------------------- #
def split_frontmatter(text: str):
    parts = text.split("---", 2)
    if len(parts) < 3:
        return {}, text
    try:
        data = yaml.safe_load(parts[1]) or {}
    except yaml.YAMLError:
        data = {}
    return data, parts[2]


def is_fork(front: dict, body: str) -> bool:
    notes = front.get("notes") or ""
    return ('extracted (a "fork")' in notes or "extracted (a “fork”)" in notes
            or "forked into its own recipe per the archive" in body)


def load_taxonomy_labels():
    data = yaml.safe_load(TAXONOMY.read_text(encoding="utf-8")) or {}
    cats = data.get("categories", {})
    return [meta.get("label", slug) for slug, meta in cats.items()]


def load_recipes():
    recipes = {}
    for md in RECIPES.rglob("index.md"):
        if "_TEMPLATE" in md.parts:
            continue
        front, body = split_frontmatter(md.read_text(encoding="utf-8"))
        if not front.get("title"):
            continue
        cat_slug = md.parent.parent.name
        slug = front.get("slug") or md.parent.name
        cats = front.get("categories") or []
        cat_label = cats[0] if cats else "Other"
        fork = is_fork(front, body)
        section = SWEET_SECTION if (fork and cat_label == "Desserts") else cat_label
        recipes[(cat_slug, slug)] = {
            "dir": md.parent, "front": front, "body": body,
            "title": str(front["title"]).strip(),
            "slug": slug, "cat_slug": cat_slug, "cat_label": cat_label,
            "is_fork": fork, "section": section,
            "file": f"{cat_slug}__{slug}.xhtml",
        }
    return recipes


def bucket_letter(title: str) -> str:
    for ch in title:
        if ch.isalpha():
            return ch.lower()
    return "#"


# --------------------------------------------------------------------------- #
# Minimal Markdown -> XHTML renderer
# --------------------------------------------------------------------------- #
_INLINE_IMG = re.compile(r"!\[(?P<alt>[^\]]*)\]\((?P<src>[^)]+)\)")
_LINK = re.compile(r"\[(?P<text>[^\]]+)\]\((?P<href>[^)]+)\)")
_BOLD = re.compile(r"\*\*(?P<t>[^*]+)\*\*")
_ITAL = re.compile(r"(?<!\*)\*(?P<t>[^*]+)\*(?!\*)")


def render_inline(text: str, img_map: dict) -> str:
    imgs = []

    def _stash_img(m):
        alt = html.escape(m.group("alt"), quote=True)
        src = m.group("src").strip()
        epub_src = img_map.get(src)
        if not epub_src:
            return ""
        imgs.append(f'<img src="{epub_src}" alt="{alt}"/>')
        return f"\x00IMG{len(imgs) - 1}\x00"

    text = _INLINE_IMG.sub(_stash_img, text)

    def _link(m):
        label, href = m.group("text"), m.group("href").strip()
        if href.startswith(("http://", "https://")):
            return f'\x01A\x01{html.escape(href, quote=True)}\x01{label}\x01'
        return label  # relative/.md link -> just the text

    text = _LINK.sub(_link, text)
    text = html.escape(text, quote=False)
    text = re.sub(r"\x01A\x01(.*?)\x01(.*?)\x01",
                  lambda m: f'<a href="{m.group(1)}">{m.group(2)}</a>', text)
    text = _BOLD.sub(lambda m: f"<strong>{m.group('t')}</strong>", text)
    text = _ITAL.sub(lambda m: f"<em>{m.group('t')}</em>", text)
    for i, tag in enumerate(imgs):
        text = text.replace(f"\x00IMG{i}\x00", tag)
    return text


def render_body(body: str, img_map: dict) -> str:
    lines = body.splitlines()
    out, i = [], 0
    dropped_h1 = False
    list_stack = []
    para = []

    def close_lists():
        while list_stack:
            out.append(f"</{list_stack.pop()}>")

    def flush_para():
        if para:
            out.append("<p>" + render_inline(" ".join(para).strip(), img_map) + "</p>")
            para.clear()

    while i < len(lines):
        stripped = lines[i].strip()
        if not stripped:
            flush_para(); close_lists(); i += 1; continue
        # drop the GitHub navigation breadcrumb (relative links do not apply in
        # the book) and the fork cross-reference lines (we inject locator notes)
        if (stripped.startswith("<!-- nav -->")
                or "also available as a standalone recipe" in stripped
                or "forked into its own recipe per the archive" in stripped
                or "also remains inline in" in stripped
                or stripped == "<!-- source-reference -->"):
            i += 1; continue

        m_h = re.match(r"^(#{1,6})\s+(.*)$", stripped)
        if m_h:
            flush_para(); close_lists()
            level = len(m_h.group(1))
            if level == 1 and not dropped_h1:
                dropped_h1 = True; i += 1; continue
            tag = f"h{min(level + 1, 6)}"
            out.append(f"<{tag}>{render_inline(m_h.group(2).strip(), img_map)}</{tag}>")
            i += 1; continue

        if stripped in ("---", "***", "___"):
            flush_para(); close_lists(); out.append("<hr/>"); i += 1; continue

        if stripped.startswith("> "):
            flush_para(); close_lists()
            quote = [stripped[2:].strip()]; i += 1
            while i < len(lines) and lines[i].strip().startswith(">"):
                quote.append(lines[i].strip().lstrip(">").strip()); i += 1
            out.append("<blockquote><p>"
                       + render_inline(" ".join(q for q in quote if q), img_map)
                       + "</p></blockquote>")
            continue

        m_ul = re.match(r"^[-*]\s+(.*)$", stripped)
        m_ol = re.match(r"^\d+\.\s+(.*)$", stripped)
        if m_ul or m_ol:
            flush_para()
            want = "ul" if m_ul else "ol"
            if not list_stack or list_stack[-1] != want:
                close_lists(); out.append(f"<{want}>"); list_stack.append(want)
            out.append("<li>" + render_inline((m_ul or m_ol).group(1), img_map) + "</li>")
            i += 1; continue

        m_img = _INLINE_IMG.fullmatch(stripped)
        if m_img:
            flush_para(); close_lists()
            frag = render_inline(stripped, img_map)
            if frag.strip():
                out.append(f"<figure>{frag}</figure>")
            i += 1; continue

        para.append(stripped); i += 1

    flush_para(); close_lists()
    return "\n".join(out)


def meta_line(front: dict) -> str:
    bits = []
    for key, label in (("yield", "Yield"), ("prep_time", "Prep"),
                       ("cook_time", "Cook"), ("total_time", "Total")):
        val = str(front.get(key) or "").strip()
        if val:
            bits.append(f"<strong>{label}:</strong> {html.escape(val)}")
    return '<p class="meta">' + " &#183; ".join(bits) + "</p>" if bits else ""


# --------------------------------------------------------------------------- #
# Images / cover
# --------------------------------------------------------------------------- #
def package_images(recipe, no_images, max_px, quality):
    if no_images:
        return {}, []
    from PIL import Image
    img_map, assets = {}, []
    for spec in (recipe["front"].get("images") or []):
        rel = spec.get("file") if isinstance(spec, dict) else None
        if not rel:
            continue
        src_path = recipe["dir"] / rel
        if not src_path.exists():
            continue
        base = f"{recipe['cat_slug']}__{recipe['slug']}__{Path(rel).name}"
        try:
            im = Image.open(src_path); im.load()
            im = im.convert("RGB")
            w, h = im.size
            scale = min(1.0, max_px / float(max(w, h)))
            if scale < 1.0:
                im = im.resize((max(1, int(w * scale)), max(1, int(h * scale))))
            buf = io.BytesIO()
            im.save(buf, format="JPEG", quality=quality, optimize=True)
            arc_base = Path(base).with_suffix(".jpg").name
        except Exception:
            continue
        arcname = f"OEBPS/images/{arc_base}"
        assets.append((arcname, buf.getvalue(), "image/jpeg"))
        img_map[rel] = f"images/{arc_base}"
    return img_map, assets


def build_cover_png(subtitle_extra: str) -> bytes:
    from PIL import Image, ImageDraw, ImageFont
    W, H = 1400, 2100
    bg, ink, accent = (247, 241, 227), (60, 42, 33), (150, 60, 45)
    img = Image.new("RGB", (W, H), bg)
    d = ImageDraw.Draw(img)

    def font(name, size):
        try:
            return ImageFont.truetype(str(FONT_DIR / name), size)
        except Exception:
            return ImageFont.load_default()

    f_title = font("DejaVuSerif-Bold.ttf", 150)
    f_sub = font("DejaVuSerif.ttf", 72)
    f_small = font("DejaVuSans.ttf", 40)

    def center(text, y, fnt, fill):
        bb = d.textbbox((0, 0), text, font=fnt)
        d.text(((W - (bb[2] - bb[0])) / 2, y), text, font=fnt, fill=fill)

    def center_fit(text, y, name, fill, max_w=W - 240, start=52, floor=28):
        size = start
        while size > floor:
            f = font(name, size)
            bb = d.textbbox((0, 0), text, font=f)
            if bb[2] - bb[0] <= max_w:
                break
            size -= 2
        center(text, y, font(name, size), fill)

    d.rectangle([50, 50, W - 50, H - 50], outline=ink, width=6)
    d.rectangle([78, 78, W - 78, H - 78], outline=accent, width=2)
    center(BOOK_TITLE, 165, f_title, ink)
    d.line([(W / 2 - 200, 360), (W / 2 + 200, 360)], fill=accent, width=4)
    center(BOOK_SUBTITLE, 400, f_sub, accent)

    bw, bh = 1020, 765
    bx, by = (W - bw) // 2, 560
    try:
        photo = Image.open(SIGNATURE_PHOTO).convert("RGB")
        pw, ph = photo.size
        scale = max(bw / pw, bh / ph)
        photo = photo.resize((int(pw * scale) + 1, int(ph * scale) + 1))
        pw, ph = photo.size
        left, top = (pw - bw) // 2, (ph - bh) // 2
        photo = photo.crop((left, top, left + bw, top + bh))
        img.paste(photo, (bx, by))
        d.rectangle([bx - 8, by - 8, bx + bw + 8, by + bh + 8], outline=ink, width=8)
        d.rectangle([bx - 20, by - 20, bx + bw + 20, by + bh + 20], outline=accent, width=2)
    except Exception:
        pass

    center_fit("Tried & tasted by Blima, friends and family.", 1560,
               "DejaVuSerif-Bold.ttf", ink)
    if subtitle_extra:
        center(subtitle_extra, 1650, f_small, (90, 70, 55))
    center(f"Archived from {SOURCE_SITE}", H - 250, f_small, ink)
    center(BOOK_RIGHTS, H - 185, f_small, accent)

    buf = io.BytesIO()
    img.save(buf, format="JPEG", quality=88, optimize=True)
    return buf.getvalue()


# --------------------------------------------------------------------------- #
# XHTML / CSS
# --------------------------------------------------------------------------- #
def xhtml(title: str, body: str, css="style.css") -> str:
    return (
        '<?xml version="1.0" encoding="utf-8"?>\n<!DOCTYPE html>\n'
        '<html xmlns="http://www.w3.org/1999/xhtml" '
        'xmlns:epub="http://www.idpf.org/2007/ops" xml:lang="en" lang="en">\n'
        f"<head><meta charset=\"utf-8\"/><title>{html.escape(title)}</title>"
        f'<link rel="stylesheet" type="text/css" href="{css}"/></head>\n'
        f"<body>\n{body}\n</body>\n</html>\n"
    )


CSS = """body { font-family: Georgia, "DejaVu Serif", serif; line-height: 1.5;
       margin: 0 5%; color: #1a1a1a;
       hyphens: none; -webkit-hyphens: none; -epub-hyphens: none; }
.nowrap { white-space: nowrap; }
h1, h2, h3, h4 { font-family: "Helvetica Neue", "DejaVu Sans", sans-serif;
       line-height: 1.2; color: #3c2a21; }
/* Each recipe/section is its own spine document, so it already begins on a
   fresh page. Do NOT add page-break-before here; combined with the file
   boundary it produces an empty page before every chapter on most readers. */
h1.recipe { border-bottom: 2px solid #963c2d;
       padding-bottom: .2em; margin: 0 0 .3em; font-size: 1.55em; }
h1.section { text-align: center; margin: 22% 0 0;
       font-size: 2.1em; color: #963c2d; }
.loc { color: #963c2d; font-weight: bold; font-family: "DejaVu Sans", sans-serif; }
h1.recipe .loc { font-size: .8em; }
.meta { font-size: .85em; color: #555; margin: .2em 0 1em; }
.byline { text-align: center; color: #555; }
.xref { font-size: .9em; color: #555; background: #faf6ee;
       border-left: 3px solid #c9b79c; padding: .3em .7em; margin: .2em 0 1em; }
ul, ol { margin: .4em 0 .8em 1.2em; padding: 0; }
li { margin: .2em 0; }
figure { margin: 1em 0; text-align: center; }
img { max-width: 100%; height: auto; }
blockquote { border-left: 3px solid #c9b79c; margin: 1em 0; padding: .2em 1em;
       color: #444; background: #faf6ee; }
hr { border: none; border-top: 1px solid #ccc; margin: 1.5em 0; }
a { color: #963c2d; text-decoration: none; }
.titlepage { text-align: center; margin-top: 4%; }
.titlepage h1 { font-size: 2.4em; border: none; text-align: center; margin: 0 0 .1em; }
.titlepage .sub { font-size: 1.35em; color: #963c2d; text-align: center; }
.titlepage .history { text-align: left; margin: 2em auto 0; max-width: 32em; }
.titlepage .history h2 { text-align: center; font-size: 1.2em; }
.titlepage .license { text-align: left; margin: 2em auto 0; max-width: 32em;
       color: #555; border-top: 1px solid #ccc; padding-top: 1em; }
.about { margin-top: 6%; }
nav#toc ol { list-style: none; padding-left: 1.1em; margin: .2em 0; }
nav#toc > ol { padding-left: 0; }
nav#toc li { margin: .12em 0; }
nav#toc .sec { font-weight: bold; margin-top: .6em; }
nav#toc .grp { color: #6b4f3a; font-family: "DejaVu Sans", sans-serif; font-size: .9em; }
nav#toc .xr { color: #999; font-size: .82em; }
"""


# --------------------------------------------------------------------------- #
# OPF / NAV / NCX
# --------------------------------------------------------------------------- #
def build_opf(manifest_items, spine_items, modified, uid_id="bookid"):
    manifest = "\n".join(
        f'    <item id="{i["id"]}" href="{i["href"]}" media-type="{i["type"]}"'
        + (f' properties="{i["props"]}"' if i.get("props") else "") + "/>"
        for i in manifest_items)
    spine = "\n".join(f'    <itemref idref="{sid}"/>' for sid in spine_items)
    return f"""<?xml version="1.0" encoding="utf-8"?>
<package xmlns="http://www.idpf.org/2007/opf" version="3.0" unique-identifier="{uid_id}">
  <metadata xmlns:dc="http://purl.org/dc/elements/1.1/">
    <dc:identifier id="{uid_id}">{BOOK_ID}</dc:identifier>
    <dc:title>{html.escape(BOOK_TITLE)}: {html.escape(BOOK_SUBTITLE)}</dc:title>
    <dc:creator>{html.escape(BOOK_AUTHOR)}</dc:creator>
    <dc:language>{BOOK_LANG}</dc:language>
    <dc:rights>{html.escape(BOOK_RIGHTS)}</dc:rights>
    <dc:source>https://{SOURCE_SITE}/</dc:source>
    <meta property="dcterms:modified">{modified}</meta>
    <meta name="cover" content="cover-img"/>
  </metadata>
  <manifest>
{manifest}
  </manifest>
  <spine toc="ncx">
{spine}
  </spine>
</package>
"""


def build_nav(sections):
    parts = ['<nav epub:type="toc" id="toc"><h1>Contents</h1>', "<ol>"]
    for sec in sections:
        parts.append(
            f'  <li class="sec"><span class="loc">{sec["num"]}</span> '
            f'<a href="{sec["file"]}">{html.escape(sec["label"])}</a>')
        parts.append("    <ol>")
        for b in sec["buckets"]:
            parts.append(
                f'      <li><span class="loc">{sec["num"]}.{b["letter"]}</span> '
                f'<span class="grp">{html.escape(b["heading"])}</span>')
            parts.append("        <ol>")
            for it in b["items"]:
                parts.append(
                    f'          <li><span class="loc">{it["loc"]}</span> '
                    f'<a href="{it["file"]}">{html.escape(it["title"])}</a>'
                    f'{it["xref"]}</li>')
            parts.append("        </ol>")
            parts.append("      </li>")
        parts.append("    </ol>")
        parts.append("  </li>")
    parts.append("</ol>")
    parts.append("</nav>")
    # Landmarks intentionally omit a "bodymatter"/start entry: readers treat that
    # as the open location, which made the book open past the cover and TOC. With
    # no start hint, readers open at the first spine item, which is the cover.
    landmarks = (
        '<nav epub:type="landmarks" hidden=""><ol>'
        '<li><a epub:type="cover" href="cover.xhtml">Cover</a></li>'
        '<li><a epub:type="toc" href="nav.xhtml">Table of Contents</a></li>'
        "</ol></nav>")
    return xhtml("Contents", "\n".join(parts) + "\n" + landmarks)


def build_ncx(sections):
    points, n = [], 0
    for sec in sections:
        n += 1
        points.append(
            f'  <navPoint id="np{n}" playOrder="{n}"><navLabel>'
            f'<text>{sec["num"]}  {html.escape(sec["label"])}</text></navLabel>'
            f'<content src="{sec["file"]}"/></navPoint>')
        for b in sec["buckets"]:
            for it in b["items"]:
                n += 1
                points.append(
                    f'  <navPoint id="np{n}" playOrder="{n}"><navLabel>'
                    f'<text>{it["loc"]}  {html.escape(it["title"])}</text></navLabel>'
                    f'<content src="{it["file"]}"/></navPoint>')
    return f"""<?xml version="1.0" encoding="utf-8"?>
<ncx xmlns="http://www.daisy.org/z3986/2005/ncx/" version="2005-1">
  <head><meta name="dtb:uid" content="{BOOK_ID}"/></head>
  <docTitle><text>{html.escape(BOOK_TITLE)}</text></docTitle>
  <navMap>
{chr(10).join(points)}
  </navMap>
</ncx>
"""


# --------------------------------------------------------------------------- #
# Cross-reference map (parent <-> component fork), from existing cross-links
# --------------------------------------------------------------------------- #
_STANDALONE = re.compile(
    r"also available as a standalone recipe:\s*\[[^\]]*\]\(\.\./\.\./([^/]+)/([^/]+)/index\.md\)")


def build_xref(recipes):
    """parent_key -> [fork_key], and fork_key -> [parent_key]."""
    p2f, f2p = {}, {}
    for key, r in recipes.items():
        for m in _STANDALONE.finditer(r["body"]):
            fork_key = (m.group(1), m.group(2))
            if fork_key in recipes:
                p2f.setdefault(key, []).append(fork_key)
                f2p.setdefault(fork_key, []).append(key)
    return p2f, f2p


# --------------------------------------------------------------------------- #
# Main
# --------------------------------------------------------------------------- #
def main():
    ap = argparse.ArgumentParser(description="Build the Blima Cake recipe EPUB.")
    ap.add_argument("--out", default=str(REPO / "BlimaCake.epub"))
    ap.add_argument("--no-images", action="store_true")
    ap.add_argument("--max-image-px", type=int, default=1200)
    ap.add_argument("--jpeg-quality", type=int, default=80)
    ap.add_argument("--date", default=date.today().isoformat())
    args = ap.parse_args()
    modified = f"{args.date}T00:00:00Z"

    recipes = load_recipes()
    p2f, f2p = build_xref(recipes)

    # section order: taxonomy labels, with SWEET_SECTION inserted right after Desserts
    order = []
    for label in load_taxonomy_labels():
        order.append(label)
        if label == "Desserts":
            order.append(SWEET_SECTION)
    present = {r["section"] for r in recipes.values()}
    order = [s for s in order if s in present] + \
            [s for s in sorted(present) if s not in order]

    # group -> buckets -> items, assigning locators
    sections = []
    for num, label in enumerate(order, start=1):
        recs = [r for r in recipes.values() if r["section"] == label]
        if label == SWEET_SECTION:
            groups = {}
            for r in recs:
                groups.setdefault(component_group(r["title"]), []).append(r)
            ordered = [(g, groups[g]) for g in COMPONENT_ORDER if g in groups]
            buckets = []
            for bi, (heading, items) in enumerate(ordered):
                letter = chr(ord("a") + bi)
                items.sort(key=lambda r: r["title"].lower())
                buckets.append({"letter": letter, "heading": heading, "recs": items})
        else:
            by_letter = {}
            for r in recs:
                by_letter.setdefault(bucket_letter(r["title"]), []).append(r)
            keys = sorted(by_letter, key=lambda c: (c == "#", c))
            buckets = []
            for letter in keys:
                items = sorted(by_letter[letter], key=lambda r: r["title"].lower())
                heading = letter.upper() if letter != "#" else "0-9"
                buckets.append({"letter": letter, "heading": heading, "recs": items})
        # assign locators
        for b in buckets:
            for i, r in enumerate(b["recs"], start=1):
                r["loc"] = f'{num}.{b["letter"]}.{i}'
        sections.append({"num": num, "label": label,
                         "file": f"sec-{num}.xhtml", "buckets": buckets})

    # ---- build files ----
    manifest = [
        {"id": "css", "href": "style.css", "type": "text/css"},
        {"id": "nav", "href": "nav.xhtml", "type": "application/xhtml+xml", "props": "nav"},
        {"id": "ncx", "href": "toc.ncx", "type": "application/x-dtbncx+xml"},
        {"id": "cover-img", "href": "images/cover.jpg", "type": "image/jpeg",
         "props": "cover-image"},
        {"id": "cover", "href": "cover.xhtml", "type": "application/xhtml+xml"},
        {"id": "titlepage", "href": "titlepage.xhtml", "type": "application/xhtml+xml"},
        {"id": "about", "href": "about.xhtml", "type": "application/xhtml+xml"},
    ]
    spine = ["cover", "titlepage", "about", "nav"]
    files, image_assets = {}, []
    nav_sections, n_recipes = [], 0

    def loc_link(key):
        r = recipes[key]
        return f'<a href="{r["file"]}">{html.escape(r["title"])}</a> ' \
               f'(<span class="loc">{r["loc"]}</span>)'

    for sec in sections:
        sid = f"sec-{sec['num']}"
        files[f"OEBPS/{sec['file']}"] = xhtml(
            sec["label"],
            f'<h1 class="section"><span class="loc">{sec["num"]}</span> '
            f'{html.escape(sec["label"])}</h1>')
        manifest.append({"id": sid, "href": sec["file"], "type": "application/xhtml+xml"})
        spine.append(sid)

        nav_buckets = []
        for b in sec["buckets"]:
            nav_items = []
            for r in b["recs"]:
                n_recipes += 1
                key = (r["cat_slug"], r["slug"])
                img_map, assets = package_images(
                    r, args.no_images, args.max_image_px, args.jpeg_quality)
                for arcname, data, media in assets:
                    if arcname not in files:
                        files[arcname] = data
                        image_assets.append((arcname, media))

                # cross-reference note (parent -> components, or component -> parent)
                xref_note, xr_toc = "", ""
                if key in p2f:
                    links = ", ".join(loc_link(fk) for fk in p2f[key])
                    xref_note = ('<p class="xref">Components also listed on their '
                                 f'own: {links}.</p>')
                    xr_toc = ' <span class="xr">→ ' + ", ".join(
                        recipes[fk]["loc"] for fk in p2f[key]) + "</span>"
                elif key in f2p:
                    links = ", ".join(loc_link(pk) for pk in f2p[key])
                    xref_note = ('<p class="xref">A component of '
                                 f'{links}. It also appears inline there.</p>')
                    xr_toc = ' <span class="xr">↳ ' + ", ".join(
                        recipes[pk]["loc"] for pk in f2p[key]) + "</span>"

                page = (
                    f'<h1 class="recipe"><span class="loc">{r["loc"]}</span> '
                    f'{html.escape(r["title"])}</h1>\n'
                    + meta_line(r["front"]) + "\n" + xref_note + "\n"
                    + render_body(r["body"], img_map))
                files[f"OEBPS/{r['file']}"] = xhtml(r["title"], page)
                rid = f"r-{r['cat_slug']}--{r['slug']}"
                manifest.append({"id": rid, "href": r["file"],
                                 "type": "application/xhtml+xml"})
                spine.append(rid)
                nav_items.append({"loc": r["loc"], "title": r["title"],
                                  "file": r["file"], "xref": xr_toc})
            nav_buckets.append({"letter": b["letter"], "heading": b["heading"],
                                "items": nav_items})
        nav_sections.append({"num": sec["num"], "label": sec["label"],
                             "file": sec["file"], "buckets": nav_buckets})

    # cover / title / about
    files["OEBPS/images/cover.jpg"] = build_cover_png(f"{n_recipes} recipes")
    files["OEBPS/cover.xhtml"] = xhtml(
        "Cover",
        '<figure style="margin:0;padding:0;text-align:center;">'
        '<img src="images/cover.jpg" alt="Blima Cake: The Recipe Archive"/></figure>')
    files["OEBPS/titlepage.xhtml"] = xhtml(
        "Title",
        f'<div class="titlepage"><h1>{html.escape(BOOK_TITLE)}</h1>'
        f'<p class="sub">{html.escape(BOOK_SUBTITLE)}</p>'
        "<p>Tried &amp; tasted by Blima, friends and family.</p>"
        f"<p>{n_recipes} recipes across {len(sections)} sections</p>"
        '<div class="history">'
        '<h2>Why "BlimaCake"?</h2>'
        "<p>When Jeff was in school, his friends would often come over and ask "
        "whether there was any “Blima cake.” Over time the two words ran "
        "together into one, and they would just ask, “BlimaCake?” The name "
        "stuck, and it became the name of the blog and of this collection.</p>"
        "</div>"
        '<div class="license">'
        f'<p>Archived from <span class="nowrap">{SOURCE_SITE}</span>.</p>'
        "<p>Over the years Blima gathered recipes from many places: cookbooks, "
        "magazines, friends, family, and the wider web. She rarely left one exactly "
        "as she found it. She tried each, adjusted it, and made it her own, tuning "
        "the seasoning, the sweetness, and the method to what she, her friends, and "
        "her family loved, and quietly setting aside what they did not. What you have "
        "here is the happy result of that long kitchen conversation.</p>"
        "<p>Blima's own work in this collection is released under a Creative Commons "
        f"Attribution 4.0 licence ({BOOK_RIGHTS}). In plain terms, you are free to "
        "copy, share, print, and adapt it, for any purpose including commercially, so "
        "long as you credit Blima Posluns as the source.</p>"
        "<p>Because the collection was assembled from years of posts, some items may "
        "still belong entirely to another author, and the AI that compiled this "
        "e-book could not always tell where a recipe first came from. If you recognize "
        "something here as your own and its copyright does not allow it to be included, "
        'please write to Jeff at <a href="mailto:jeff@posluns.ca">jeff@posluns.ca</a>, '
        "and he will have it removed from the next version of this file.</p>"
        "</div>"
        "</div>")
    files["OEBPS/about.xhtml"] = xhtml(
        "About this archive",
        '<div class="about"><h1>About this collection</h1>'
        f'<p>This is a portable archive of the recipes from '
        f'<em class="nowrap">{SOURCE_SITE}</em>. '
        "Recipes are grouped by section; each entry has a locator such as "
        "<span class=\"loc\">4.c.3</span> (section 4, group c, item 3) shown in the "
        "Contents and on the recipe. Measurements are given in both imperial and "
        "metric.</p>"
        "<p>Reusable components (frostings, glazes, fillings, streusels, sauces) are "
        "printed <em>inline</em> in the recipes that use them and are <em>also</em> "
        "listed on their own (savory ones under Sauces &amp; Rubs; sweet ones under "
        "Frostings, Fillings &amp; Toppings), cross-referenced by locator both ways.</p>"
        "<p>Where the original had a clear gap or defect it was corrected and disclosed "
        "in an in-page “Source reference”; one recipe is kept, knowingly incomplete, as "
        f"a record of something Blima once made. Released under {BOOK_RIGHTS}.</p></div>")

    for arcname, media in image_assets:
        iid = "img-" + re.sub(r"[^A-Za-z0-9]", "-", arcname.split("/")[-1])
        manifest.append({"id": iid, "href": arcname[len("OEBPS/"):], "type": media})

    files["OEBPS/style.css"] = CSS
    files["OEBPS/nav.xhtml"] = build_nav(nav_sections)
    files["OEBPS/toc.ncx"] = build_ncx(nav_sections)
    files["OEBPS/package.opf"] = build_opf(manifest, spine, modified)
    files["META-INF/container.xml"] = (
        '<?xml version="1.0" encoding="utf-8"?>\n'
        '<container version="1.0" '
        'xmlns="urn:oasis:names:tc:opendocument:xmlns:container">\n'
        '  <rootfiles><rootfile full-path="OEBPS/package.opf" '
        'media-type="application/oebps-package+xml"/></rootfiles>\n</container>\n')

    out = Path(args.out)
    with zipfile.ZipFile(out, "w") as z:
        z.writestr("mimetype", "application/epub+zip", zipfile.ZIP_STORED)
        for arcname, data in files.items():
            z.writestr(arcname, data.encode("utf-8") if isinstance(data, str) else data,
                       zipfile.ZIP_DEFLATED)

    size_mb = out.stat().st_size / 1048576
    print(f"Wrote {out}")
    print(f"  {n_recipes} recipes in {len(sections)} sections, "
          f"{len(image_assets)} images, {size_mb:.1f} MB"
          f"{'  (no images)' if args.no_images else ''}")
    print("  sections: " + "; ".join(
        f'{s["num"]} {s["label"]} ({sum(len(b["recs"]) for b in s["buckets"])})'
        for s in sections))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

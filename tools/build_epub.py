#!/usr/bin/env python3
"""Build a distributable EPUB3 of the Blima Cake recipe archive.

Why this exists
---------------
The archive is portable Markdown + frontmatter, designed to stand alone once the
site retires. This tool packages it into a single, e-reader-friendly EPUB3 that
can live at the repo root for people to sideload onto their Kindle/Kobo/Apple
Books. It is deterministic and re-runnable (like the other tools in `tools/`):
re-run it after content changes to regenerate the book.

No external binaries (no pandoc) and no third-party EPUB library — an EPUB is a
structured ZIP, and everything here is built with the Python standard library
plus PyYAML (already a dependency) and Pillow (used only to downscale photos and
draw the cover).

Design choices
--------------
* Recipes are grouped by the category order in `_meta/taxonomy.yml`, alphabetised
  within each category by title.
* Component "forks" (frostings/glazes/fillings extracted into their own recipes)
  are EXCLUDED by default because each already appears inline in its parent
  recipe; including them would duplicate content throughout the book. Pass
  `--include-forks` to include them.
* Photos are downscaled/recompressed for size (the raw set is ~45 MB); pass
  `--no-images` for a tiny text-only book.
* The reader-facing text is each recipe's BODY (headnote, ingredients, method,
  and any in-page "Source reference"); the curation-internal frontmatter `notes`
  are not printed. Yield/prep/cook/total times come from frontmatter.

Usage
-----
    python3 tools/build_epub.py                       # -> Blima-Cake-Recipes.epub at repo root
    python3 tools/build_epub.py --include-forks
    python3 tools/build_epub.py --no-images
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
# Deterministic identifier so rebuilds keep the same book identity.
BOOK_ID = "urn:uuid:" + str(uuid.uuid5(uuid.NAMESPACE_URL, "https://blimacake.com/epub"))

FONT_DIR = Path("/usr/share/fonts/truetype/dejavu")
# Blima's signature dish photo (her biscotti), used on the cover.
SIGNATURE_PHOTO = REPO / "assets" / "branding" / "biscotti_8074926357_o.jpg"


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
    """A component fork extracted from a parent recipe (duplicated inline there)."""
    notes = (front.get("notes") or "")
    if 'extracted (a "fork")' in notes or "extracted (a “fork”)" in notes:
        return True
    if "forked into its own recipe per the archive" in body:
        return True
    return False


def load_taxonomy_order():
    data = yaml.safe_load(TAXONOMY.read_text(encoding="utf-8")) or {}
    cats = data.get("categories", {})
    # dict preserves insertion order (the taxonomy's curated order)
    return [(slug, meta.get("label", slug)) for slug, meta in cats.items()]


def load_recipes(include_forks: bool):
    recipes = []
    for md in RECIPES.rglob("index.md"):
        if "_TEMPLATE" in md.parts:
            continue
        front, body = split_frontmatter(md.read_text(encoding="utf-8"))
        if not front.get("title"):
            continue
        if not include_forks and is_fork(front, body):
            continue
        cats = front.get("categories") or []
        cat_label = cats[0] if cats else "Other"
        recipes.append({
            "dir": md.parent,
            "front": front,
            "body": body,
            "title": str(front["title"]).strip(),
            "slug": front.get("slug") or md.parent.name,
            "cat_label": cat_label,
            "cat_slug": md.parent.parent.name,
        })
    return recipes


# --------------------------------------------------------------------------- #
# Minimal Markdown -> XHTML renderer (for the constrained subset used in bodies)
# --------------------------------------------------------------------------- #
_INLINE_IMG = re.compile(r"!\[(?P<alt>[^\]]*)\]\((?P<src>[^)]+)\)")
_LINK = re.compile(r"\[(?P<text>[^\]]+)\]\((?P<href>[^)]+)\)")
_BOLD = re.compile(r"\*\*(?P<t>[^*]+)\*\*")
_ITAL = re.compile(r"(?<!\*)\*(?P<t>[^*]+)\*(?!\*)")


def render_inline(text: str, img_map: dict) -> str:
    """Escape + apply inline markdown. Relative .md links become plain text."""
    # Pull out images first (placeholder), escape, then reinsert as tags.
    imgs = []

    def _stash_img(m):
        alt = html.escape(m.group("alt"), quote=True)
        src = m.group("src").strip()
        epub_src = img_map.get(src)
        if not epub_src:
            return ""  # image not packaged (shouldn't happen) -> drop
        imgs.append(f'<img src="{epub_src}" alt="{alt}"/>')
        return f"\x00IMG{len(imgs) - 1}\x00"

    text = _INLINE_IMG.sub(_stash_img, text)

    # Links: keep http(s), neutralise inter-recipe relative .md links to plain text.
    def _link(m):
        label, href = m.group("text"), m.group("href").strip()
        if href.startswith("http://") or href.startswith("https://"):
            return f'\x01A\x01{html.escape(href, quote=True)}\x01{label}\x01'
        return label  # relative/.md link -> just the text

    text = _LINK.sub(_link, text)
    text = html.escape(text, quote=False)
    # Restore link markers (href already escaped; label still needs bold/ital pass)
    text = re.sub(r"\x01A\x01(.*?)\x01(.*?)\x01",
                  lambda m: f'<a href="{m.group(1)}">{m.group(2)}</a>', text)
    text = _BOLD.sub(lambda m: f"<strong>{m.group('t')}</strong>", text)
    text = _ITAL.sub(lambda m: f"<em>{m.group('t')}</em>", text)
    for i, tag in enumerate(imgs):
        text = text.replace(f"\x00IMG{i}\x00", tag)
    return text


def render_body(body: str, img_map: dict, drop_first_h1: bool = True) -> str:
    lines = body.splitlines()
    out = []
    i = 0
    dropped_h1 = not drop_first_h1
    list_stack = []  # 'ul' or 'ol'

    def close_lists():
        while list_stack:
            out.append(f"</{list_stack.pop()}>")

    para = []

    def flush_para():
        if para:
            out.append("<p>" + render_inline(" ".join(para).strip(), img_map) + "</p>")
            para.clear()

    while i < len(lines):
        raw = lines[i]
        line = raw.rstrip()
        stripped = line.strip()

        if not stripped:
            flush_para()
            close_lists()
            i += 1
            continue

        # Fork cross-reference lines ("*... also available as a standalone recipe: [..](..)*"
        # and "*A ... forked into its own recipe ...*") are book-irrelevant -> drop.
        if ("also available as a standalone recipe" in stripped
                or "forked into its own recipe per the archive" in stripped):
            i += 1
            continue

        # Source-reference marker comment
        if stripped == "<!-- source-reference -->":
            i += 1
            continue

        m_h = re.match(r"^(#{1,6})\s+(.*)$", stripped)
        if m_h:
            flush_para()
            close_lists()
            level = len(m_h.group(1))
            htext = m_h.group(2).strip()
            if level == 1 and not dropped_h1:
                dropped_h1 = True  # skip the body's own title; chapter uses frontmatter title
                i += 1
                continue
            # demote body headings by one so recipe title (h1) stays the top level
            tag = f"h{min(level + 1, 6)}"
            out.append(f"<{tag}>{render_inline(htext, img_map)}</{tag}>")
            i += 1
            continue

        if stripped in ("---", "***", "___"):
            flush_para()
            close_lists()
            out.append("<hr/>")
            i += 1
            continue

        if stripped.startswith("> "):
            flush_para()
            close_lists()
            quote = [stripped[2:].strip()]
            i += 1
            while i < len(lines) and lines[i].strip().startswith(">"):
                quote.append(lines[i].strip().lstrip(">").strip())
                i += 1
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
                close_lists()
                out.append(f"<{want}>")
                list_stack.append(want)
            item = (m_ul or m_ol).group(1)
            out.append("<li>" + render_inline(item, img_map) + "</li>")
            i += 1
            continue

        # image-only line
        m_img = _INLINE_IMG.fullmatch(stripped)
        if m_img:
            flush_para()
            close_lists()
            frag = render_inline(stripped, img_map)
            if frag.strip():
                out.append(f"<figure>{frag}</figure>")
            i += 1
            continue

        para.append(stripped)
        i += 1

    flush_para()
    close_lists()
    return "\n".join(out)


def meta_line(front: dict) -> str:
    bits = []
    for key, label in (("yield", "Yield"), ("prep_time", "Prep"),
                       ("cook_time", "Cook"), ("total_time", "Total")):
        val = str(front.get(key) or "").strip()
        if val:
            bits.append(f"<strong>{label}:</strong> {html.escape(val)}")
    if not bits:
        return ""
    return '<p class="meta">' + " &#183; ".join(bits) + "</p>"


# --------------------------------------------------------------------------- #
# Images
# --------------------------------------------------------------------------- #
def package_images(recipe: dict, no_images: bool, max_px: int, quality: int):
    """Return (img_map, [(arcname, bytes, media_type)]). img_map maps the body's
    relative src (e.g. 'images/foo.jpg') to the packaged OEBPS path."""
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
            im = Image.open(src_path)
            im.load()
            fmt = (im.format or "").upper()
            if fmt in ("JPEG", "MPO"):
                im = im.convert("RGB")
                ext, media = ".jpg", "image/jpeg"
            else:
                if im.mode in ("P", "RGBA", "LA"):
                    im = im.convert("RGB")
                    ext, media = ".jpg", "image/jpeg"
                else:
                    im = im.convert("RGB")
                    ext, media = ".jpg", "image/jpeg"
            w, h = im.size
            scale = min(1.0, max_px / float(max(w, h)))
            if scale < 1.0:
                im = im.resize((max(1, int(w * scale)), max(1, int(h * scale))))
            buf = io.BytesIO()
            im.save(buf, format="JPEG", quality=quality, optimize=True)
            arc_base = Path(base).with_suffix(ext).name
        except Exception:
            continue
        arcname = f"OEBPS/images/{arc_base}"
        assets.append((arcname, buf.getvalue(), media))
        img_map[rel] = f"images/{arc_base}"
    return img_map, assets


def build_cover_png(subtitle_extra: str) -> bytes:
    from PIL import Image, ImageDraw, ImageFont
    W, H = 1400, 2100
    bg = (247, 241, 227)      # warm cream
    ink = (60, 42, 33)        # deep brown
    accent = (150, 60, 45)    # brick
    img = Image.new("RGB", (W, H), bg)
    d = ImageDraw.Draw(img)

    def font(name, size):
        try:
            return ImageFont.truetype(str(FONT_DIR / name), size)
        except Exception:
            return ImageFont.load_default()

    f_title = font("DejaVuSerif-Bold.ttf", 150)
    f_sub = font("DejaVuSerif.ttf", 72)
    f_cap = font("DejaVuSerif.ttf", 40)
    f_name = font("DejaVuSerif-Bold.ttf", 52)
    f_small = font("DejaVuSans.ttf", 40)

    def center(text, y, fnt, fill):
        bbox = d.textbbox((0, 0), text, font=fnt)
        d.text(((W - (bbox[2] - bbox[0])) / 2, y), text, font=fnt, fill=fill)

    def center_fit(text, y, name, fill, max_w=W - 240, start=52, floor=28):
        size = start
        while size > floor:
            f = font(name, size)
            bb = d.textbbox((0, 0), text, font=f)
            if bb[2] - bb[0] <= max_w:
                break
            size -= 2
        center(text, y, font(name, size), fill)

    # double border
    d.rectangle([50, 50, W - 50, H - 50], outline=ink, width=6)
    d.rectangle([78, 78, W - 78, H - 78], outline=accent, width=2)

    # title block
    center(BOOK_TITLE, 165, f_title, ink)
    d.line([(W / 2 - 200, 360), (W / 2 + 200, 360)], fill=accent, width=4)
    center(BOOK_SUBTITLE, 400, f_sub, accent)

    # signature photo, framed (center-cropped to a 4:3 window)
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
        d.rectangle([bx - 8, by - 8, bx + bw + 8, by + bh + 8],
                    outline=ink, width=8)
        d.rectangle([bx - 20, by - 20, bx + bw + 20, by + bh + 20],
                    outline=accent, width=2)
    except Exception:
        pass  # no photo -> just leave the space

    # attribution block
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
# XHTML wrappers
# --------------------------------------------------------------------------- #
def xhtml(title: str, body: str, css="style.css") -> str:
    return (
        '<?xml version="1.0" encoding="utf-8"?>\n'
        '<!DOCTYPE html>\n'
        '<html xmlns="http://www.w3.org/1999/xhtml" '
        'xmlns:epub="http://www.idpf.org/2007/ops" xml:lang="en" lang="en">\n'
        f"<head><meta charset=\"utf-8\"/><title>{html.escape(title)}</title>"
        f'<link rel="stylesheet" type="text/css" href="{css}"/></head>\n'
        f"<body>\n{body}\n</body>\n</html>\n"
    )


CSS = """@namespace epub "http://www.idpf.org/2007/ops";
body { font-family: Georgia, "DejaVu Serif", serif; line-height: 1.5;
       margin: 0 5%; color: #1a1a1a; }
h1, h2, h3, h4 { font-family: "Helvetica Neue", "DejaVu Sans", sans-serif;
       line-height: 1.2; color: #3c2a21; }
h1.recipe { page-break-before: always; border-bottom: 2px solid #963c2d;
       padding-bottom: .2em; margin-bottom: .3em; font-size: 1.6em; }
h1.section { page-break-before: always; text-align: center; margin-top: 30%;
       font-size: 2.2em; color: #963c2d; }
.meta { font-size: .85em; color: #555; margin: .2em 0 1em; }
.byline { text-align: center; color: #555; }
ul, ol { margin: .4em 0 .8em 1.2em; padding: 0; }
li { margin: .2em 0; }
figure { margin: 1em 0; text-align: center; }
img { max-width: 100%; height: auto; }
blockquote { border-left: 3px solid #c9b79c; margin: 1em 0; padding: .2em 1em;
       color: #444; background: #faf6ee; }
h2 + p, h3 + p { margin-top: .3em; }
.titlepage { text-align: center; margin-top: 20%; }
.titlepage h1 { font-size: 3em; border: none; }
.titlepage .sub { font-size: 1.4em; color: #963c2d; }
.about { margin-top: 8%; }
hr { border: none; border-top: 1px solid #ccc; margin: 1.5em 0; }
a { color: #963c2d; }
"""


# --------------------------------------------------------------------------- #
# OPF / NAV / NCX
# --------------------------------------------------------------------------- #
def build_opf(manifest_items, spine_items, modified, uid_id="bookid"):
    manifest = "\n".join(
        f'    <item id="{i["id"]}" href="{i["href"]}" media-type="{i["type"]}"'
        + (f' properties="{i["props"]}"' if i.get("props") else "")
        + "/>"
        for i in manifest_items
    )
    spine = "\n".join(f'    <itemref idref="{sid}"/>' for sid in spine_items)
    return f"""<?xml version="1.0" encoding="utf-8"?>
<package xmlns="http://www.idpf.org/2007/opf" version="3.0" unique-identifier="{uid_id}">
  <metadata xmlns:dc="http://purl.org/dc/elements/1.1/">
    <dc:identifier id="{uid_id}">{BOOK_ID}</dc:identifier>
    <dc:title>{html.escape(BOOK_TITLE)} — {html.escape(BOOK_SUBTITLE)}</dc:title>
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


def build_nav(cats_with_recipes):
    lis = []
    for cat_label, recs in cats_with_recipes:
        sub = "\n".join(
            f'        <li><a href="{r["file"]}">{html.escape(r["title"])}</a></li>'
            for r in recs
        )
        anchor = recs[0]["section_file"]
        lis.append(
            f'      <li><a href="{anchor}">{html.escape(cat_label)}</a>\n'
            f"        <ol>\n{sub}\n        </ol>\n      </li>"
        )
    body = (
        '<nav epub:type="toc" id="toc"><h1>Contents</h1>\n    <ol>\n'
        + "\n".join(lis)
        + "\n    </ol>\n</nav>\n"
        '<nav epub:type="landmarks" hidden=""><ol>'
        '<li><a epub:type="titlepage" href="titlepage.xhtml">Title</a></li>'
        '<li><a epub:type="bodymatter" href="'
        + cats_with_recipes[0][1][0]["section_file"] + '">Start</a></li>'
        "</ol></nav>"
    )
    return xhtml("Contents", body)


def build_ncx(cats_with_recipes):
    points, n = [], 0
    for cat_label, recs in cats_with_recipes:
        n += 1
        points.append(
            f'  <navPoint id="np{n}" playOrder="{n}">'
            f"<navLabel><text>{html.escape(cat_label)}</text></navLabel>"
            f'<content src="{recs[0]["section_file"]}"/></navPoint>'
        )
        for r in recs:
            n += 1
            points.append(
                f'  <navPoint id="np{n}" playOrder="{n}">'
                f"<navLabel><text>{html.escape(r['title'])}</text></navLabel>"
                f'<content src="{r["file"]}"/></navPoint>'
            )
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
# Main
# --------------------------------------------------------------------------- #
def main():
    ap = argparse.ArgumentParser(description="Build the Blima Cake recipe EPUB.")
    ap.add_argument("--out", default=str(REPO / "Blima-Cake-Recipes.epub"))
    ap.add_argument("--include-forks", action="store_true",
                    help="include the component 'fork' recipes (default: exclude)")
    ap.add_argument("--no-images", action="store_true", help="omit all photos")
    ap.add_argument("--max-image-px", type=int, default=1200)
    ap.add_argument("--jpeg-quality", type=int, default=80)
    ap.add_argument("--date", default=date.today().isoformat(),
                    help="publication date (YYYY-MM-DD); used for dcterms:modified")
    args = ap.parse_args()

    modified = f"{args.date}T00:00:00Z"
    order = load_taxonomy_order()
    label_rank = {label: i for i, (_slug, label) in enumerate(order)}

    recipes = load_recipes(args.include_forks)
    # group by first category, ordered by taxonomy then title
    groups = {}
    for r in recipes:
        groups.setdefault(r["cat_label"], []).append(r)
    cats_sorted = sorted(groups.keys(),
                         key=lambda l: (label_rank.get(l, 999), l))

    manifest = [
        {"id": "css", "href": "style.css", "type": "text/css"},
        {"id": "nav", "href": "nav.xhtml", "type": "application/xhtml+xml",
         "props": "nav"},
        {"id": "ncx", "href": "toc.ncx", "type": "application/x-dtbncx+xml"},
        {"id": "cover-img", "href": "images/cover.jpg", "type": "image/jpeg",
         "props": "cover-image"},
        {"id": "cover", "href": "cover.xhtml", "type": "application/xhtml+xml"},
        {"id": "titlepage", "href": "titlepage.xhtml",
         "type": "application/xhtml+xml"},
        {"id": "about", "href": "about.xhtml", "type": "application/xhtml+xml"},
    ]
    spine = ["cover", "titlepage", "about", "nav"]
    files = {}  # arcname -> str/bytes
    image_assets = []
    cats_with_recipes = []
    n_recipes = 0

    for cat_label in cats_sorted:
        recs = sorted(groups[cat_label], key=lambda r: r["title"].lower())
        cat_slug = recs[0]["cat_slug"]
        section_file = f"sec-{cat_slug}.xhtml"
        section_id = f"sec-{cat_slug}"
        # section title page
        files[f"OEBPS/{section_file}"] = xhtml(
            cat_label,
            f'<h1 class="section" id="{section_id}">{html.escape(cat_label)}</h1>'
            f'<p class="byline">{len(recs)} recipe'
            f'{"s" if len(recs) != 1 else ""}</p>',
        )
        manifest.append({"id": section_id, "href": section_file,
                         "type": "application/xhtml+xml"})
        spine.append(section_id)

        rec_entries = []
        for r in recs:
            n_recipes += 1
            img_map, assets = package_images(
                r, args.no_images, args.max_image_px, args.jpeg_quality)
            for arcname, data, media in assets:
                if arcname not in files:
                    files[arcname] = data
                    image_assets.append((arcname, media))
            rid = f"r-{r['cat_slug']}--{r['slug']}"
            rfile = f"{r['cat_slug']}__{r['slug']}.xhtml"
            body_html = render_body(r["body"], img_map)
            title_html = html.escape(r["title"])
            page = (
                f'<h1 class="recipe" id="{rid}">{title_html}</h1>\n'
                + meta_line(r["front"])
                + "\n" + body_html
            )
            files[f"OEBPS/{rfile}"] = xhtml(r["title"], page)
            manifest.append({"id": rid, "href": rfile,
                             "type": "application/xhtml+xml"})
            spine.append(rid)
            rec_entries.append({"title": r["title"], "file": rfile,
                                "section_file": section_file})
        cats_with_recipes.append((cat_label, rec_entries))

    # cover / titlepage / about
    cover_png = build_cover_png(f"{n_recipes} recipes")
    files["OEBPS/images/cover.jpg"] = cover_png
    files["OEBPS/cover.xhtml"] = xhtml(
        "Cover",
        '<figure style="margin:0;padding:0;text-align:center;">'
        '<img src="images/cover.jpg" alt="Blima Cake — The Recipe Archive"/>'
        "</figure>",
    )
    files["OEBPS/titlepage.xhtml"] = xhtml(
        "Title",
        f'<div class="titlepage"><h1>{html.escape(BOOK_TITLE)}</h1>'
        f'<p class="sub">{html.escape(BOOK_SUBTITLE)}</p>'
        "<p>Tried &amp; tasted by Blima, friends and family.</p>"
        f"<p>{n_recipes} recipes across {len(cats_with_recipes)} categories</p>"
        f'<p style="margin-top:2em;color:#555;">Archived from {SOURCE_SITE}'
        f" &#183; {BOOK_RIGHTS}</p></div>",
    )
    files["OEBPS/about.xhtml"] = xhtml(
        "About this archive",
        '<div class="about"><h1>About this collection</h1>'
        f"<p>This is a portable archive of the recipes from <em>{SOURCE_SITE}</em>, "
        "collected so the recipes stand on their own. Each recipe records where it "
        "came from; ingredient measurements are given in both imperial and metric.</p>"
        "<p>Where the original had a clear gap or defect, it was corrected and the "
        "correction is disclosed in an in-page “Source reference” note. A few "
        "recipes preserve the author’s quirks on purpose, and one is kept, "
        "knowingly incomplete, as a record of something Blima once made.</p>"
        f"<p>Released under {BOOK_RIGHTS}. Component sub-recipes (frostings, glazes, "
        "fillings) appear inline within the recipes that use them.</p></div>",
    )
    for arcname, media in image_assets:
        iid = "img-" + re.sub(r"[^A-Za-z0-9]", "-", arcname.split("/")[-1])
        manifest.append({"id": iid, "href": arcname[len("OEBPS/"):],
                         "type": media})

    files["OEBPS/style.css"] = CSS
    files["OEBPS/nav.xhtml"] = build_nav(cats_with_recipes)
    files["OEBPS/toc.ncx"] = build_ncx(cats_with_recipes)
    files["OEBPS/package.opf"] = build_opf(manifest, spine, modified)
    files["META-INF/container.xml"] = (
        '<?xml version="1.0" encoding="utf-8"?>\n'
        '<container version="1.0" '
        'xmlns="urn:oasis:names:tc:opendocument:xmlns:container">\n'
        '  <rootfiles><rootfile full-path="OEBPS/package.opf" '
        'media-type="application/oebps-package+xml"/></rootfiles>\n'
        "</container>\n"
    )

    out = Path(args.out)
    with zipfile.ZipFile(out, "w") as z:
        # mimetype MUST be first and stored uncompressed
        z.writestr("mimetype", "application/epub+zip", zipfile.ZIP_STORED)
        for arcname, data in files.items():
            if isinstance(data, str):
                data = data.encode("utf-8")
            z.writestr(arcname, data, zipfile.ZIP_DEFLATED)

    size_mb = out.stat().st_size / 1048576
    print(f"Wrote {out}")
    print(f"  {n_recipes} recipes in {len(cats_with_recipes)} categories, "
          f"{len(image_assets)} images, {size_mb:.1f} MB"
          f"{'  (forks included)' if args.include_forks else ''}"
          f"{'  (no images)' if args.no_images else ''}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

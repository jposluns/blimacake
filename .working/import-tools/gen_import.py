#!/usr/bin/env python3
# Generalized, category-agnostic recipe importer (gen3-style).
# Usage: python3 gen_import.py <WXR> <DATA.txt>
# Each record sets its own .dir / .catname; media is matched by recipe_slug.
# Verifies every ingredient/step/headnote/tail/yield is a verbatim substring
# of the source post's content:encoded.
import re, html, csv, sys, xml.etree.ElementTree as ET
from pathlib import Path
WXR=sys.argv[1]
REPO=Path("/home/user/blimacake")
DATA=Path(sys.argv[2])
TODAY="2026-06-23"
NS={"wp":"http://wordpress.org/export/1.2/","content":"http://purl.org/rss/1.0/modules/content/"}
sys.path.insert(0,str(REPO/"tools")); import plan_media as pm
def t(el,d=""): return el.text if el is not None and el.text is not None else d
def fixmoji(s):
    try: s=s.encode("cp1252").decode("utf-8")
    except: pass
    return s
def clean(raw):
    s=raw or ""
    s=re.sub(r'<a\b[^>]*>.*?</a>','\n',s,flags=re.S|re.I)
    s=re.sub(r'<img\b[^>]*>','\n',s,flags=re.I)
    s=re.sub(r'<br\s*/?>','\n',s,flags=re.I)
    s=re.sub(r'</p>|</li>|</ul>|</ol>|<hr[^>]*>','\n',s,flags=re.I)
    s=re.sub(r'<[^>]+>','',s)
    s=html.unescape(s); s=fixmoji(s)
    s=s.replace('\xa0',' ').replace('Â°','°').replace('','°').replace('Â','')
    return s
def blob_of(raw): return re.sub(r'\s+',' ',clean(raw)).strip()
def nz(x): return re.sub(r'\s+',' ',x).strip()
def yq(s): return '"'+s.replace('\\','\\\\').replace('"','\\"')+'"'

root=ET.parse(WXR).getroot()
posts={pm.slug_of(p):p for p in root.iter("item") if pm.in_scope(p)}
media={}
for r in csv.DictReader(open(REPO/"_meta/media-map.csv")):
    media.setdefault(r["recipe_slug"],[]).append(r)

# parse data file
records=[]; cur=None; sect=None
for line in DATA.read_text().split("\n"):
    if line.startswith("@@"):
        cur={"slug":line[2:].strip(),"headnote":[],"ings":[],"steps":[],"tail":[]}
        records.append(cur); sect=None; continue
    if cur is None: continue
    if line.startswith(".headnote"): sect="headnote"; continue
    if line.startswith(".ings"): sect="ings"; continue
    if line.startswith(".steps"): sect="steps"; continue
    if line.startswith(".tail"): sect="tail"; continue
    if line.startswith("."):
        m=re.match(r'\.(\w+):\s?(.*)',line)
        if m: cur[m.group(1)]=m.group(2); sect=None
        continue
    if sect and line.strip(): cur[sect].append(line.rstrip())

def flickr_photopage(url):
    m=re.search(r'/(\d+)_',url)
    return f"https://www.flickr.com/photos/8542000@N02/{m.group(1)}" if m else url

ERR=[]; SMAP=[]
def verify(slug,raw,rec):
    b=blob_of(raw)
    fields=rec["ings"]+rec["steps"]+rec["headnote"]+rec["tail"]
    for f in ("yield","prep","cook","total"):
        if rec.get(f): fields.append(rec[f])
    for it in fields:
        if nz(it) not in b: ERR.append((slug,it))

count=0
for rec in records:
    slug=rec["slug"]; src_slug=rec.get("source_of",slug); p=posts[src_slug]
    title=rec.get("title") or (p.find("title").text or "").strip()
    link=t(p.find("link")); guid=t(p.find("guid")); date=t(p.find("wp:post_date",NS))[:10]
    raw=t(p.find("content:encoded",NS))
    verify(slug,raw,rec)
    rs="original";rsrc="";rnote=""
    if rec.get("rights"):
        parts=rec["rights"].split("|"); rs=parts[0] or "original"
        rsrc=parts[1] if len(parts)>1 else ""; rnote=parts[2] if len(parts)>2 else ""
    imgs=[]; body_imgs=[]; extra_notes=[]
    for m in media.get(slug,[]):
        if m["stored"]=="yes":
            alt=m["alt"].strip() or title
            surl=flickr_photopage(m["source_url"]) if m["kind"]=="flickr" else m["source_url"]
            imgs.append((m["target_filename"],alt,surl))
            body_imgs.append(f'![{alt}](images/{Path(m["target_filename"]).name})')
    if any(m["alt"].strip()=="" and m["stored"]=="yes" and m["kind"]=="wp_upload" for m in media.get(slug,[])):
        extra_notes.append("Image is a WordPress upload (descriptive alt supplied for accessibility; source had none).")
    elif imgs and all(m["kind"]=="flickr" for m in media.get(slug,[]) if m["stored"]=="yes"):
        extra_notes.append("Source image(s) fetched from Blima's Flickr.")
    tp=rec.get("thirdparty")
    if tp:
        body_imgs.append(f'![{title}]({tp})')
    if rec.get("noimage"): extra_notes.append(rec["noimage"])
    if rec.get("flickr"): extra_notes.append(f'Source links a Flickr photo ({rec["flickr"]}) that is not an embedded image; not archived.')
    if rec.get("groups"): extra_notes.append("Ingredient groupings: "+rec["groups"]+".")
    if rec.get("notes"): extra_notes.append(rec["notes"])
    if rec.get("xref"): extra_notes.append("This page contained more than one recipe; see cross-reference in the body.")
    notes_full="Imported from the WXR export and quote-verified against source. "+" ".join(extra_notes)
    fdir=rec.get("dir","main-courses"); fcat=rec.get("catname","Main Courses")
    fm=["---",f"title: {yq(title)}",f"slug: {yq(slug)}",'author: "Blima Posluns"',
        f'categories: [{yq(fcat)}]',"tags: []",f"source_url: {yq(link)}",f"wp_guid: {yq(guid)}",
        f"original_date: {yq(date)}",f'imported_date: {yq(TODAY)}',f'yield: {yq(rec.get("yield",""))}',
        f'prep_time: {yq(rec.get("prep",""))}',f'cook_time: {yq(rec.get("cook",""))}',
        f'total_time: {yq(rec.get("total",""))}',"ingredients:"]
    for i in rec["ings"]: fm.append(f"  - {yq(i)}")
    fm.append("steps:")
    for s in rec["steps"]: fm.append(f"  - {yq(s)}")
    if imgs:
        fm.append("images:")
        for fn,alt,surl in imgs:
            fm.append(f'  - file: {yq("images/"+Path(fn).name)}')
            fm.append(f"    alt: {yq(alt)}"); fm.append('    caption: ""')
            fm.append(f"    source_url: {yq(surl)}")
    else: fm.append("images: []")
    fm+=[f"notes: {yq(notes_full)}",'license: "CC-BY-4.0"',"rights:",
         f'  status: {yq(rs)}',f'  source: {yq(rsrc)}',f'  note: {yq(rnote)}',"verification:",
         "  quantities_verified: true",
         '  verified_by: "Claude Code (automated import); pending owner review"',
         f'  verified_date: {yq(TODAY)}',"---"]
    h1=re.sub(r'[.,;:!?]+$','',title).strip()  # MD026: no trailing punctuation in headings (title kept verbatim in frontmatter)
    bd=[f"# {h1}",""]
    for para in rec["headnote"]: bd.append(para); bd.append("")
    if rec.get("xref"): bd.append("*"+rec["xref"]+"*"); bd.append("")
    for bi in body_imgs: bd.append(bi); bd.append("")
    bd+=["## Ingredients",""]
    for i in rec["ings"]: bd.append(f"- {i}")
    bd+=["","## Method",""]
    for n,s in enumerate(rec["steps"],1): bd.append(f"{n}. {s}")
    if rec["tail"]:
        bd.append("")
        for para in rec["tail"]: bd.append(para); bd.append("")
    outdir=REPO/"recipes"/fdir/slug
    (outdir/"images").mkdir(parents=True,exist_ok=True)
    gk=outdir/"images"/".gitkeep"
    if not any(x.name!=".gitkeep" for x in (outdir/"images").iterdir()) and not gk.exists(): gk.touch()
    (outdir/"index.md").write_text("\n".join(fm)+"\n\n"+"\n".join(bd).rstrip()+"\n")
    SMAP.append(f"{guid},{link},{fcat},recipes/{fdir}/{slug},{TODAY},yes")
    count+=1

print(f"wrote {count} recipes")
if ERR:
    print(f"\n!!! {len(ERR)} VERBATIM MISMATCHES:")
    for slug,it in ERR: print(f"  [{slug}] {it[:90]}")
else:
    print("ALL VERBATIM OK")
    with open(REPO/"_meta/source-map.csv","a") as fh: fh.write("\n".join(SMAP)+"\n")
    print(f"appended {len(SMAP)} source-map rows")

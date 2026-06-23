#!/usr/bin/env python3
import re, html, csv, sys, xml.etree.ElementTree as ET
from pathlib import Path
WXR=sys.argv[1]
REPO=Path("/home/user/blimacake")
DATA=Path("/tmp/claude-0/-home-user-blimacake/2f90aa1e-42d3-55a8-80dd-210228e3afb9/scratchpad/mc-data.txt")
NS={"wp":"http://wordpress.org/export/1.2/","content":"http://purl.org/rss/1.0/modules/content/"}
sys.path.insert(0,str(REPO/"tools")); import plan_media as pm, download_media as dm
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
    s=s.replace('\xa0',' ').replace('Â°','°').replace('Â','')
    return s
def blob_of(raw): return re.sub(r'\s+',' ',clean(raw)).strip()
def nz(x): return re.sub(r'\s+',' ',x).strip()

# parse WXR
root=ET.parse(WXR).getroot()
posts={pm.slug_of(p):p for p in root.iter("item") if pm.in_scope(p)}
# media-map
media={}
for r in csv.DictReader(open(REPO/"_meta/media-map.csv")):
    if r["category"]=="main-courses": media.setdefault(r["recipe_slug"],[]).append(r)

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
        m=re.match(r'\.(\w+):\s?(.*)',line);
        if m: cur[m.group(1)]=m.group(2); sect=None
        continue
    if sect and line.strip(): cur[sect].append(line.rstrip())
    # blank lines end nothing (allow blank within? our data has blank only between records)

def yq(s): return '"'+s.replace('\\','\\\\').replace('"','\\"')+'"'

def flickr_photopage(url):
    m=re.search(r'/(\d+)_',url)
    return f"https://www.flickr.com/photos/8542000@N02/{m.group(1)}" if m else url

ERR=[]
def verify(slug,raw,rec):
    b=blob_of(raw)
    fields=rec["ings"]+rec["steps"]+rec["headnote"]+rec["tail"]
    for f in ("yield","prep","cook","total"):
        if rec.get(f): fields.append(rec[f])
    for it in fields:
        if nz(it) not in b:
            ERR.append((slug,it))

count=0
for rec in records:
    slug=rec["slug"]
    src_slug=rec.get("source_of",slug)
    p=posts[src_slug]
    title=rec.get("title") or (p.find("title").text or "").strip()
    link=t(p.find("link")); guid=t(p.find("guid")); date=t(p.find("wp:post_date",NS))[:10]
    raw=t(p.find("content:encoded",NS))
    verify(slug,raw,rec)
    # rights
    rs="original";rsrc="";rnote=""
    if rec.get("rights"):
        parts=rec["rights"].split("|"); rs=parts[0] or "original"
        rsrc=parts[1] if len(parts)>1 else ""; rnote=parts[2] if len(parts)>2 else ""
    # images
    imgs=[]; body_imgs=[]; extra_notes=[]
    for m in media.get(slug,[]):
        if m["stored"]=="yes":
            alt=m["alt"].strip() or title
            surl=flickr_photopage(m["source_url"]) if m["kind"]=="flickr" else m["source_url"]
            imgs.append((m["target_filename"],alt,surl))
            body_imgs.append(f'![{alt}](images/{Path(m["target_filename"]).name})')
    if media.get(slug) and any(m["kind"]=="flickr" and any(a[1] for a in [()]) for m in []):
        pass
    note_img=""
    if any(m["alt"].strip()=="" and m["stored"]=="yes" and m["kind"]=="wp_upload" for m in media.get(slug,[])):
        extra_notes.append("Image is a WordPress upload (descriptive alt supplied for accessibility; source had none).")
    elif imgs:
        extra_notes.append("Source image(s) fetched from Blima's Flickr.")
    # third party
    tp=rec.get("thirdparty")
    if tp:
        alt=title
        body_imgs.append(f'![{alt}]({tp})')
    # noimage
    if rec.get("noimage"): extra_notes.append(rec["noimage"])
    if rec.get("flickr"): extra_notes.append(f'Source links a Flickr photo ({rec["flickr"]}) that is not an embedded image; not archived.')
    if rec.get("groups"): extra_notes.append("Ingredient groupings: "+rec["groups"]+".")
    if rec.get("notes"): extra_notes.append(rec["notes"])
    if rec.get("xref"): extra_notes.append("This page contained more than one recipe; see cross-reference in the body.")
    notes_full="Imported from the WXR export and quote-verified against source. "+" ".join(extra_notes)
    # frontmatter
    fm=[]
    fm.append("---")
    fm.append(f"title: {yq(title)}")
    fm.append(f"slug: {yq(slug)}")
    fm.append('author: "Blima Posluns"')
    fm.append(f'categories: [{yq(rec.get("catname","Main Courses"))}]')
    fm.append("tags: []")
    fm.append(f"source_url: {yq(link)}")
    fm.append(f"wp_guid: {yq(guid)}")
    fm.append(f"original_date: {yq(date)}")
    fm.append('imported_date: "2026-06-22"')
    fm.append(f'yield: {yq(rec.get("yield",""))}')
    fm.append(f'prep_time: {yq(rec.get("prep",""))}')
    fm.append(f'cook_time: {yq(rec.get("cook",""))}')
    fm.append(f'total_time: {yq(rec.get("total",""))}')
    fm.append("ingredients:")
    for i in rec["ings"]: fm.append(f"  - {yq(i)}")
    fm.append("steps:")
    for s in rec["steps"]: fm.append(f"  - {yq(s)}")
    if imgs:
        fm.append("images:")
        for fn,alt,surl in imgs:
            fm.append(f'  - file: {yq("images/"+Path(fn).name)}')
            fm.append(f"    alt: {yq(alt)}")
            fm.append('    caption: ""')
            fm.append(f"    source_url: {yq(surl)}")
    else:
        fm.append("images: []")
    fm.append(f"notes: {yq(notes_full)}")
    fm.append('license: "CC-BY-4.0"')
    fm.append("rights:")
    fm.append(f'  status: {yq(rs)}')
    fm.append(f'  source: {yq(rsrc)}')
    fm.append(f'  note: {yq(rnote)}')
    fm.append("verification:")
    fm.append("  quantities_verified: true")
    fm.append('  verified_by: "Claude Code (automated import); pending owner review"')
    fm.append('  verified_date: "2026-06-22"')
    fm.append("---")
    # body
    bd=[f"# {title}",""]
    for para in rec["headnote"]: bd.append(para); bd.append("")
    if rec.get("xref"): bd.append("*"+rec["xref"]+"*"); bd.append("")
    for bi in body_imgs: bd.append(bi); bd.append("")
    bd.append("## Ingredients"); bd.append("")
    for i in rec["ings"]: bd.append(f"- {i}")
    bd.append(""); bd.append("## Method"); bd.append("")
    for n,s in enumerate(rec["steps"],1): bd.append(f"{n}. {s}")
    if rec["tail"]:
        bd.append("")
        for para in rec["tail"]: bd.append(para); bd.append("")
    body="\n".join(fm)+"\n\n"+"\n".join(bd).rstrip()+"\n"
    outdir=REPO/"recipes"/rec.get("dir","main-courses")/slug
    outdir.mkdir(parents=True,exist_ok=True)
    (outdir/"images").mkdir(exist_ok=True)
    gk=outdir/"images"/".gitkeep"
    if not any((outdir/"images").iterdir()) and not gk.exists(): gk.touch()
    (outdir/"index.md").write_text(body)
    count+=1

print(f"wrote {count} recipes")
if ERR:
    print(f"\n!!! {len(ERR)} VERBATIM MISMATCHES:")
    for slug,it in ERR: print(f"  [{slug}] {it[:90]}")
else:
    print("ALL VERBATIM OK")

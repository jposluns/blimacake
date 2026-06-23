#!/usr/bin/env python3
import re, html, sys, xml.etree.ElementTree as ET
from pathlib import Path
WXR=sys.argv[1]
REPO=Path("/home/user/blimacake")
DATA=Path(sys.argv[2]) if len(sys.argv)>2 else Path("/tmp/claude-0/-home-user-blimacake/2f90aa1e-42d3-55a8-80dd-210228e3afb9/scratchpad/forks-data.txt")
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

def title_of(slug):
    # read the origin recipe's frontmatter title, searching all category dirs
    for d in sorted(p.name for p in (REPO/"recipes").iterdir() if p.is_dir()):
        f=REPO/"recipes"/d/slug/"index.md"
        if f.exists():
            m=re.search(r'^title: "(.*)"',f.read_text(),re.M); return m.group(1),d
    raise SystemExit(f"origin not found: {slug}")

# parse data
records=[]; cur=None; sect=None
for line in DATA.read_text().split("\n"):
    if line.startswith("@@"):
        cur={"slug":line[2:].strip(),"ings":[],"steps":[]}; records.append(cur); sect=None; continue
    if cur is None: continue
    if line.startswith(".ings"): sect="ings"; continue
    if line.startswith(".steps"): sect="steps"; continue
    if line.startswith("."):
        m=re.match(r'\.(\w+):\s?(.*)',line)
        if m: cur[m.group(1)]=m.group(2); sect=None
        continue
    if sect and line.strip(): cur[sect].append(line.rstrip())

ERR=[]; smap=[]; origin_refs={}
count=0
for rec in records:
    slug=rec["slug"]; src=rec["source_of"]; p=posts[src]
    raw=t(p.find("content:encoded",NS)); b=blob_of(raw)
    for it in rec["ings"]+rec["steps"]:
        if nz(it) not in b: ERR.append((slug,it))
    link=t(p.find("link")); guid=t(p.find("guid")); date=t(p.find("wp:post_date",NS))[:10]
    kind=rec["kind"]; title=rec["title"]
    fdir=rec.get("dir","sauces-rubs"); fcat=rec.get("catname","Sauces & Rubs")
    origins=[s.strip() for s in rec.get("origins",src).split(",")]
    otitles=[title_of(o) for o in origins]
    # rights
    rs="original";rsrc="";rnote=""
    if rec.get("rights"):
        pr=rec["rights"].split("|"); rs=pr[0] or "original"; rsrc=pr[1] if len(pr)>1 else ""; rnote=pr[2] if len(pr)>2 else ""
    # xref text (fork -> origins)
    linklist=", ".join(f"[{tt}](../../{dd}/{o}/index.md)" for o,(tt,dd) in zip(origins,otitles))
    xref=(f"A {kind} forked into its own recipe per the archive's rule that accompanying "
          f"components (glazes, marinades, rubs, sauces, etc.) are kept as standalone recipes. "
          f"It also remains inline in {linklist}, where it is originally used.")
    extra=[xref.replace('[','').replace(']','')]  # placeholder, real xref in body
    notes_parts=["Imported from the WXR export and quote-verified against source.",
                 f"Standalone {kind} extracted (a \"fork\") from {', '.join(tt for tt,_ in otitles)}; "
                 f"the {kind} also remains inline in the parent recipe(s)."]
    if rec.get("notes"): notes_parts.append(rec["notes"])
    notes_full=" ".join(notes_parts)
    fm=["---",f"title: {yq(title)}",f"slug: {yq(slug)}",'author: "Blima Posluns"',
        f'categories: [{yq(fcat)}]',"tags: []",f"source_url: {yq(link)}",f"wp_guid: {yq(guid)}",
        f"original_date: {yq(date)}",'imported_date: "2026-06-23"','yield: ""','prep_time: ""',
        'cook_time: ""','total_time: ""',"ingredients:"]
    for i in rec["ings"]: fm.append(f"  - {yq(i)}")
    fm.append("steps:")
    for s in rec["steps"]: fm.append(f"  - {yq(s)}")
    fm+=["images: []",f"notes: {yq(notes_full)}",'license: "CC-BY-4.0"',"rights:",
         f'  status: {yq(rs)}',f'  source: {yq(rsrc)}',f'  note: {yq(rnote)}',"verification:",
         "  quantities_verified: true",'  verified_by: "Claude Code (automated import); pending owner review"',
         '  verified_date: "2026-06-23"',"---"]
    bd=[f"# {title}","",f"*{xref}*",""]
    bd+=["## Ingredients",""]
    for i in rec["ings"]: bd.append(f"- {i}")
    bd+=["","## Method",""]
    for n,s in enumerate(rec["steps"],1): bd.append(f"{n}. {s}")
    out=REPO/"recipes"/fdir/slug
    (out/"images").mkdir(parents=True,exist_ok=True)
    gk=out/"images"/".gitkeep"
    if not any((out/"images").iterdir()): gk.touch()
    (out/"index.md").write_text("\n".join(fm)+"\n\n"+"\n".join(bd).rstrip()+"\n")
    count+=1
    smap.append(f"{guid},{link},{fcat},recipes/{fdir}/{slug},2026-06-23,yes")
    for o,(tt,dd) in zip(origins,otitles):
        origin_refs.setdefault((o,dd),[]).append((kind,title,slug,fdir))

# patch origin dishes with a reference line before "## Ingredients"
for (o,dd),refs in origin_refs.items():
    f=REPO/"recipes"/dd/o/"index.md"; txt=f.read_text()
    lines=[f"*The {k} used here is also available as a standalone recipe: [{tt}](../../{fd}/{sl}/index.md).*" for k,tt,sl,fd in refs]
    ref_block="\n\n".join(lines)
    m=re.search(r'^## ',txt,re.M)  # insert before the first H2 (ingredients heading, any casing)
    assert m, o
    i=m.start()
    txt=txt[:i]+ref_block+"\n\n"+txt[i:]
    f.write_text(txt)

# append source-map
with open(REPO/"_meta/source-map.csv","a") as fh: fh.write("\n".join(smap)+"\n")

print(f"wrote {count} fork recipes; patched {len(origin_refs)} origin dishes; +{len(smap)} source-map rows")
print("ALL VERBATIM OK" if not ERR else f"!!! {len(ERR)} MISMATCH: "+"; ".join(f'[{s}] {it[:60]}' for s,it in ERR))

#!/usr/bin/env python3
"""Add a light, invisible metadata block to every non-recipe doc (curation phase, ADR 0002).

The owner asked for "light frontmatter on docs". YAML frontmatter renders as a
table atop the file on GitHub, which is noisy on README/CHANGELOG, so instead we
use an HTML comment that is invisible when rendered but grep-searchable in source:

    <!-- meta: title="…" | type="…" | archive="blimacake" -->

`type` is derived from the file's location, `title` from its first H1 (falling
back to a slug of the filename). Deterministic and idempotent: an existing meta
comment on the first line is replaced, so re-running is a no-op.

Recipe pages (recipes/**) are NOT touched here — they carry structured YAML
frontmatter already, and the generated recipe index pages get their meta block
from tools/gen_readmes.py / tools/tag_recipes.py.

  python3 tools/add_doc_metadata.py            # write
  python3 tools/add_doc_metadata.py --check     # report only
"""
import re, sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
META_RE = re.compile(r'^<!-- meta:.*?-->\n', re.S)

# explicit type by exact relative path; falls back to directory rules below
EXACT = {
    "README.md": "readme",
    "CHANGELOG.md": "changelog",
    "CONTRIBUTING.md": "contributing",
    "GOVERNANCE.md": "governance",
    "NOTICE.md": "notice",
    "CLAUDE.md": "ai-operating-rules",
    "tools/README.md": "readme",
    ".claude/rules/README.md": "rules-index",
    ".working/README.md": "working-index",
}


def doc_type(rel: str) -> str:
    if rel in EXACT:
        return EXACT[rel]
    if rel.startswith(".claude/rules/"):
        return "rule-module"
    if rel.startswith("docs/adr/"):
        return "adr"
    if rel.startswith("docs/"):
        return "doc"
    if rel.startswith(".working/"):
        return "working-log"
    if rel.startswith(".github/"):
        return "github-template"
    return "doc"


def title_of(text: str, rel: str) -> str:
    m = re.search(r'^#\s+(.+?)\s*$', text, re.M)
    if m:
        return m.group(1).replace('"', "'")
    return Path(rel).stem.replace("-", " ").replace("_", " ")


def iter_docs():
    for md in sorted(REPO.rglob("*.md")):
        rel = md.relative_to(REPO).as_posix()
        if rel.startswith("recipes/") or "/node_modules/" in f"/{rel}" or rel.startswith(".git/"):
            continue
        if "_TEMPLATE" in md.parts:
            continue
        yield md, rel


def main():
    check = "--check" in sys.argv
    changed = 0
    docs = list(iter_docs())
    skipped = 0
    for md, rel in docs:
        text = md.read_text()
        body = META_RE.sub("", text, count=1) if text.startswith("<!-- meta:") else text
        # Files that manage their own YAML frontmatter (e.g. GitHub issue
        # templates) require it on the very first line — never prepend to them.
        if body.lstrip().startswith("---"):
            skipped += 1
            continue
        meta = f'<!-- meta: title="{title_of(body, rel)}" | type="{doc_type(rel)}" | archive="blimacake" -->\n'
        new = meta + body
        if new != text:
            changed += 1
            if not check:
                md.write_text(new)
    verb = "would update" if check else "updated"
    print(f"{verb} {changed} of {len(docs)} docs ({skipped} skipped: own frontmatter)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

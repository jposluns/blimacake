#!/usr/bin/env python3
"""Check recipe image integrity.

For each recipe (`index.md`):
  - every image referenced (in frontmatter `images[].file` and inline
    `![alt](path)`) must exist on disk;
  - every file under the recipe's `images/` folder should be referenced
    (orphans are reported).

Exits non-zero if any referenced image is missing. Orphans are warnings unless
--strict is passed.

Usage:
    python tools/check_images.py recipes/ [--strict]
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

try:
    import yaml
except ImportError as exc:  # pragma: no cover
    sys.exit(f"Missing dependency: {exc}. Run: pip install -r tools/requirements.txt")

REPO_ROOT = Path(__file__).resolve().parent.parent
SKIP_DIRS = {"_TEMPLATE"}
INLINE_IMG = re.compile(r"!\[[^\]]*\]\(([^)\s]+)")
IMG_EXTS = {".jpg", ".jpeg", ".png", ".gif", ".webp", ".avif"}


def split_frontmatter(text: str):
    if not text.startswith("---"):
        return None, text
    parts = text.split("---", 2)
    if len(parts) < 3:
        return None, text
    return parts[1], parts[2]


def referenced_images(md: Path) -> set[str]:
    text = md.read_text(encoding="utf-8")
    fm_raw, body = split_frontmatter(text)
    refs: set[str] = set()
    if fm_raw:
        try:
            data = yaml.safe_load(fm_raw) or {}
        except yaml.YAMLError:
            data = {}
        for img in data.get("images", []) or []:
            if isinstance(img, dict) and img.get("file"):
                refs.add(img["file"])
    for m in INLINE_IMG.finditer(body):
        ref = m.group(1)
        if not ref.startswith(("http://", "https://")):
            refs.add(ref)
    return refs


def main(argv: list[str]) -> int:
    args = [a for a in argv[1:] if not a.startswith("--")]
    strict = "--strict" in argv
    root = Path(args[0]) if args else REPO_ROOT / "recipes"
    if not root.exists():
        print(f"error: path not found: {root}")
        return 2

    missing = 0
    orphans = 0
    checked = 0
    for md in sorted(root.rglob("index.md")):
        if any(part in SKIP_DIRS for part in md.parts):
            continue
        checked += 1
        recipe_dir = md.parent
        refs = referenced_images(md)

        for ref in sorted(refs):
            if not (recipe_dir / ref).exists():
                print(f"MISSING {md}: references '{ref}' which does not exist")
                missing += 1

        img_dir = recipe_dir / "images"
        if img_dir.is_dir():
            referenced_paths = {(recipe_dir / r).resolve() for r in refs}
            for f in sorted(img_dir.rglob("*")):
                if f.is_file() and f.suffix.lower() in IMG_EXTS:
                    if f.resolve() not in referenced_paths:
                        print(f"ORPHAN  {md}: '{f.relative_to(recipe_dir)}' is not referenced")
                        orphans += 1

    print(f"\nChecked {checked} recipe(s); {missing} missing, {orphans} orphan(s).")
    if missing or (strict and orphans):
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))

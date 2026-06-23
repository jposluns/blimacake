#!/usr/bin/env python3
"""Validate recipe frontmatter against _meta/recipe.schema.json.

Walks the given path for `index.md` recipe files, parses the YAML frontmatter,
and validates it against the JSON Schema. Also checks that each recipe's folder
name matches its `slug`. Exits non-zero if anything fails.

Usage:
    python tools/validate_frontmatter.py recipes/
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

try:
    import yaml
    from jsonschema import Draft7Validator
except ImportError as exc:  # pragma: no cover
    sys.exit(f"Missing dependency: {exc}. Run: pip install -r tools/requirements.txt")

REPO_ROOT = Path(__file__).resolve().parent.parent
SCHEMA_PATH = REPO_ROOT / "_meta" / "recipe.schema.json"
TAGS_PATH = REPO_ROOT / "_meta" / "tags.yml"
SKIP_DIRS = {"_TEMPLATE"}


def load_tag_vocab():
    """Return the set of allowed tags from _meta/tags.yml (all facets flattened)."""
    if not TAGS_PATH.exists():
        return None
    data = yaml.safe_load(TAGS_PATH.read_text(encoding="utf-8")) or {}
    vocab = set()
    for group in data.values():
        vocab.update(group or [])
    return vocab


def split_frontmatter(text: str):
    """Return the YAML frontmatter block from a Markdown file, or None."""
    if not text.startswith("---"):
        return None
    parts = text.split("---", 2)
    if len(parts) < 3:
        return None
    return parts[1]


def iter_recipes(root: Path):
    for md in sorted(root.rglob("index.md")):
        if any(part in SKIP_DIRS for part in md.parts):
            continue
        yield md


def main(argv: list[str]) -> int:
    root = Path(argv[1]) if len(argv) > 1 else REPO_ROOT / "recipes"
    if not root.exists():
        print(f"error: path not found: {root}")
        return 2

    schema = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
    validator = Draft7Validator(schema)
    tag_vocab = load_tag_vocab()

    errors = 0
    checked = 0
    for md in iter_recipes(root):
        checked += 1
        raw = split_frontmatter(md.read_text(encoding="utf-8"))
        if raw is None:
            print(f"FAIL {md}: no YAML frontmatter found")
            errors += 1
            continue
        try:
            data = yaml.safe_load(raw) or {}
        except yaml.YAMLError as exc:
            print(f"FAIL {md}: invalid YAML: {exc}")
            errors += 1
            continue

        for err in sorted(validator.iter_errors(data), key=lambda e: e.path):
            loc = "/".join(str(p) for p in err.path) or "(root)"
            print(f"FAIL {md}: {loc}: {err.message}")
            errors += 1

        slug = data.get("slug")
        folder = md.parent.name
        if slug and slug != folder:
            print(f"FAIL {md}: slug '{slug}' != folder name '{folder}'")
            errors += 1

        if tag_vocab is not None:
            for tag in data.get("tags") or []:
                if tag not in tag_vocab:
                    print(f"FAIL {md}: tag '{tag}' not in _meta/tags.yml vocabulary")
                    errors += 1

    print(f"\nChecked {checked} recipe(s); {errors} error(s).")
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))

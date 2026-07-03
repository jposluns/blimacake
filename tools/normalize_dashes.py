#!/usr/bin/env python3
"""House-style guard: no en (U+2013) or em (U+2014) dashes in the archive.

The project's writing convention uses ordinary hyphens where a hyphen is
grammatically required and proper punctuation (commas, semicolons, colons,
parentheses, or separate sentences) elsewhere, never en or em dashes. This
checker flags any en/em dash so the convention can't silently regress.

The dash characters below are built with chr() on purpose so this guard file
itself contains no literal en/em dash (it would otherwise flag itself).

  python3 tools/normalize_dashes.py            # check the whole repo (*.md, *.py)
  python3 tools/normalize_dashes.py recipes/    # limit to a subtree
"""
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
EN, EM = chr(0x2013), chr(0x2014)
EXTS = {".md", ".py"}


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    roots = [Path(a) for a in args] if args else [REPO]
    bad = []
    for root in roots:
        root = root if root.is_absolute() else (REPO / root)
        files = [root] if root.is_file() else [
            p for p in root.rglob("*")
            if p.suffix in EXTS and "node_modules" not in p.parts]
        for p in sorted(files):
            t = p.read_text(encoding="utf-8", errors="replace")
            e, m = t.count(EN), t.count(EM)
            if e or m:
                try:
                    rel = p.relative_to(REPO)
                except ValueError:
                    rel = p
                bad.append((rel, e, m))
    for rel, e, m in bad:
        print(f"{rel}: en-dash={e} em-dash={m}")
    print(f"\nFAIL: {len(bad)} file(s) contain en/em dashes."
          if bad else "OK: no en/em dashes found.")
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main())

#!/usr/bin/env python3
"""Guard cook-from VALUES across the instruction-readability pass (curation rule 6).

The readability pass rephrases and re-segments recipe instructions. Rule 6's hard
guardrail is that **no cook-from value may change** — quantities, fractions,
temperatures, times, sizes, and the inline metric conversions must stay verbatim.
CI can't see that (it checks schema/images/markdown/links, not recipe meaning), so
this tool provides the missing check.

For every recipe, it compares the multiset of value tokens in the `steps:` block
between a git base ref (default: main) and the working tree, and FAILS if any token
was added, dropped, or changed. Pure rephrasing leaves the value tokens identical;
a changed/dropped quantity shows up immediately.

Value tokens compared (order-independent multiset):
  * numbers — integers, decimals, and fractions (e.g. 350, 0.5, 1/3, 1 1/2)
  * unicode fractions (½ ¼ ¾ ⅓ …)
  * inline metric conversions — (80 ml), (175°C), (5 cm), (1.42 L) …
  * degree markers — °F / °C

Words like "half", "one", "a", section wording etc. are intentionally NOT compared
(rephrasing changes those legitimately).

  python3 tools/check_step_values.py                 # check all recipes vs main
  python3 tools/check_step_values.py recipes/soups/  # limit to a subtree
  python3 tools/check_step_values.py --base HEAD~1    # compare against another ref
"""
import re
import subprocess
import sys
from collections import Counter
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent

UNICODE_FRACTIONS = "½¼¾⅓⅔⅛⅜⅝⅞⅙⅚⅕⅖⅗⅘⅐⅑⅒"
NUM = re.compile(r"\d+(?:\.\d+)?(?:\s*/\s*\d+)?")
FRAC = re.compile("[" + UNICODE_FRACTIONS + "]")
METRIC = re.compile(r"\(\s*\d+(?:\.\d+)?(?:\s*/\s*\d+)?\s*(?:ml|l|g|kg|cm|mm|°c|c)\s*\)", re.IGNORECASE)
DEGREE = re.compile(r"°[FfCc]")


def steps_block(text):
    """Return the raw text of the YAML `steps:` list items (frontmatter), or ''.

    Parses line-by-line: capture the `  - ...` list entries (and their indented
    continuations) directly under `steps:`, stopping at the next top-level key. A
    regex that keyed off the next block-style key over-captured when `images:` /
    `notes:` / `license:` were inline (value on the same line), sweeping their text
    — and any numbers in `notes:` — into the comparison. This scopes strictly to the
    step list so edits to `notes:` never register as cook-from drift.
    """
    out = []
    in_steps = False
    for line in text.splitlines():
        if line == "steps:":
            in_steps = True
            continue
        if in_steps:
            if line.startswith("  - ") or line.startswith("    "):
                out.append(line)
            elif re.match(r"[A-Za-z_]", line):  # next top-level key ends the block
                break
    return "\n".join(out)


def value_tokens(steps_text):
    toks = []
    # metric parentheticals first (so their inner digits aren't double-counted oddly —
    # we count them as whole tokens AND the bare numbers; both are stable under rephrase)
    toks += [re.sub(r"\s+", " ", t.lower()) for t in METRIC.findall(steps_text)]
    toks += NUM.findall(steps_text.replace(" ", " "))
    toks += FRAC.findall(steps_text)
    toks += [d.lower() for d in DEGREE.findall(steps_text)]
    # normalise whitespace inside fraction tokens like "1 / 2" -> "1/2"
    return Counter(re.sub(r"\s*/\s*", "/", t) for t in toks)


def git_show(ref, relpath):
    try:
        return subprocess.run(
            ["git", "show", f"{ref}:{relpath}"],
            cwd=REPO, capture_output=True, text=True, check=True,
        ).stdout
    except subprocess.CalledProcessError:
        return None  # not present in base (new recipe) — nothing to compare


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    base = "main"
    for a in sys.argv[1:]:
        if a.startswith("--base"):
            base = a.split("=", 1)[1] if "=" in a else "main"
    roots = [REPO / a for a in args] if args else [REPO / "recipes"]

    files = sorted({p for root in roots for p in root.rglob("index.md")})
    problems = 0
    checked = 0
    for p in files:
        rel = p.relative_to(REPO).as_posix()
        old = git_show(base, rel)
        if old is None:
            continue
        new = p.read_text()
        old_t = value_tokens(steps_block(old))
        new_t = value_tokens(steps_block(new))
        if old_t == new_t:
            continue
        checked += 1
        if old_t != new_t:
            removed = old_t - new_t
            added = new_t - old_t
            if removed or added:
                problems += 1
                print(f"VALUE DRIFT: {rel}")
                if removed:
                    print(f"    removed: {sorted(removed.elements())}")
                if added:
                    print(f"    added:   {sorted(added.elements())}")
    if problems:
        print(f"\nFAIL: {problems} recipe(s) changed a cook-from value in steps (vs {base}).")
        return 1
    print(f"OK: no step value drift vs {base} (compared all recipes; "
          f"{checked} had value-token changes, all balanced/none).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

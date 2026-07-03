#!/usr/bin/env python3
"""Add inline metric+imperial measurements to recipe files (curation phase, ADR 0002).

Dimension-preserving, EXACT conversions:
  volume  cup/tbsp/tsp/pint/quart/gallon  -> ml / L
  weight  oz / lb                          -> g / kg
  butter  stick                            -> g
  temp    deg F                            -> deg C
  length  inch (pan sizes)                 -> cm

Each measurement is annotated in place, e.g. "1 cup (240 ml) flour".
Idempotent: a measurement already followed by a "(... )" conversion is skipped,
so the script is safe to re-run.

Only ingredient lines and method/step lines are touched (frontmatter
ingredients:/steps: lists and the body's "## Ingredients" bullets + "## Method"
items). Headnotes, notes, yields and tails are left alone.

Usage:
  python3 tools/add_measurements.py recipes/<category>/   # a category
  python3 tools/add_measurements.py recipes/               # everything
  python3 tools/add_measurements.py --check recipes/...    # report, write nothing
"""
import re, sys
from pathlib import Path
from fractions import Fraction

UNI = {'½':'1/2','¼':'1/4','¾':'3/4','⅓':'1/3','⅔':'2/3','⅛':'1/8',
       '⅜':'3/8','⅝':'5/8','⅞':'7/8','⅙':'1/6','⅚':'5/6','⅕':'1/5'}

def qty_to_float(s):
    """Parse '1 1/2', '3/4', '1½', '½', '2', '1.5' -> float (or None)."""
    s = s.strip().replace('⁄', '/')
    for u, a in UNI.items():
        s = s.replace(u, ' ' + a + ' ')
    s = s.strip()
    if not s:
        return None
    total = Fraction(0)
    try:
        for tok in s.split():
            total += Fraction(tok)
    except (ValueError, ZeroDivisionError):
        return None
    return float(total)

def round_nice(x):
    if x < 10:
        v = round(x * 2) / 2          # nearest 0.5
        return int(v) if v == int(v) else v
    if x <= 250:
        return int(round(x / 5.0) * 5)  # nearest 5
    return int(round(x / 10.0) * 10)    # nearest 10

def fmt_ml(ml):
    if ml >= 1000:
        L = ml / 1000.0
        L = round(L * 100) / 100
        return f"{L:g} L"
    return f"{round_nice(ml):g} ml"

def fmt_g(g):
    if g >= 1000:
        kg = round(g / 1000.0 * 100) / 100
        return f"{kg:g} kg"
    return f"{round_nice(g):g} g"

# unit -> (kind, factor-to-base)   base: ml for volume, g for weight
VOL = {'cup':240,'cups':240,'tablespoon':15,'tablespoons':15,'tbsp':15,'tbsps':15,
       'tbls':15,'tblsp':15,'tbs':15,'teaspoon':5,'teaspoons':5,'tsp':5,'tsps':5,
       'teasp':5,'pint':473,'pints':473,
       'pt':473,'quart':946,'quarts':946,'qt':946,'gallon':3785,'gallons':3785}
WT  = {'ounce':28.35,'ounces':28.35,'oz':28.35,'pound':453.6,'pounds':453.6,
       'lb':453.6,'lbs':453.6,'stick':113,'sticks':113}

QTY = r'\d+\s+\d+[/⁄]\d+|\d+\s*[½¼¾⅓⅔⅛⅜⅝⅞⅙⅚⅕]|\d+[/⁄]\d+|[½¼¾⅓⅔⅛⅜⅝⅞⅙⅚⅕]|\d+(?:\.\d+)?'
UNIT = (r'cups?|tablespoons?|tbsps?|tblsp|tbs|tbls|teaspoons?|tsps?|teasp|ounces?|oz|'
        r'pounds?|lbs?|sticks?|pints?|pt|quarts?|qt|gallons?')
SEP = rf'\s*(?:to|{chr(0x2013)}|{chr(0x2014)}|-)\s*'  # matches ASCII hyphen, en dash, em dash

# range: QTY sep QTY UNIT
RANGE_RE = re.compile(rf'(?<![\w(])({QTY}){SEP}({QTY})[\s-]*({UNIT})\b(?!\s*\()', re.I)
# single: QTY UNIT
SINGLE_RE = re.compile(rf'(?<![\w(])({QTY})[\s-]*({UNIT})\b(?!\.?\s*\()\.?', re.I)
# A Fahrenheit temperature, optionally already annotated with a (..°C) conversion.
# The trailing optional group is *consumed* so a re-run is idempotent regardless
# of an intervening "F". The bare-° form only matches when not followed by C/F.
TEMP_RE = re.compile(
    r'(\d{2,3})\s*'
    r'(?:°\s*F\b|°(?!\s*[CF])(?=[\s.,);]|$)|degrees?(?:\s*F)?\b|deg\.?(?:\s*F)?\b)'
    r'(\s*\([^)]*°\s*C\))?', re.I)
# pan dimensions: N x M (x K)?-inch  or N-inch / N inch
PAN_MULTI_RE = re.compile(rf'({QTY})\s*(?:x|×|by)\s*({QTY})(?:\s*(?:x|×|by)\s*({QTY}))?\s*-?\s*inch(?:es)?\b(?!\s*\()', re.I)
PAN_ONE_RE = re.compile(rf'(?<![\w(])({QTY})\s*-?\s*inch(?:es)?\b(?!\s*\()', re.I)
# "c"/"c." abbreviation for cup; lowercase only (so it never matches °C),
# requires a quantity before and whitespace after the boundary.
CUP_ABBR_RE = re.compile(rf'(?<![\w(])({QTY})[\s-]*c\.?(?=\s)(?!\.?\s*\()')

def conv_unit(qstr, unit):
    u = unit.lower()
    q = qty_to_float(qstr)
    if q is None:
        return None
    if u in VOL:
        return fmt_ml(q * VOL[u])
    if u in WT:
        return fmt_g(q * WT[u])
    return None

def in_to_cm(qstr):
    q = qty_to_float(qstr)
    if q is None:
        return None
    cm = round(q * 2.54)
    return f"{cm:g}"

def convert_text(s):
    # temperatures first (independent of unit regex)
    def temp_sub(m):
        if m.group(2):                 # already has a (..°C) conversion
            return m.group(0)
        head = m.group(0)
        f = int(m.group(1))
        c = int(round((f - 32) * 5.0 / 9.0 / 5.0) * 5)
        return f"{head} ({c}°C)"
    s = TEMP_RE.sub(temp_sub, s)

    # pan multi-dimension: 9x13-inch -> 9x13-inch (23x33 cm)
    def pan_multi(m):
        dims = [in_to_cm(g) for g in m.groups() if g]
        if any(d is None for d in dims):
            return m.group(0)
        return f"{m.group(0)} ({'x'.join(dims)} cm)"
    s = PAN_MULTI_RE.sub(pan_multi, s)

    # ranges: 4-5 cups -> 4-5 cups (960-1200 ml)
    def range_sub(m):
        a, b, unit = m.group(1), m.group(2), m.group(3)
        ca, cb = conv_unit(a, unit), conv_unit(b, unit)
        if not ca or not cb:
            return m.group(0)
        # share the trailing unit label (ml/g/L/kg)
        ua, va = ca.split(' ', 1)[::-1] if False else (ca.rsplit(' ',1))
        # ca like "960 ml"; cb like "1200 ml"
        va, ua = ca.rsplit(' ', 1)
        vb, ub = cb.rsplit(' ', 1)
        label = ub if ua == ub else None
        if label:
            return f"{m.group(0)} ({va}-{vb} {label})"
        return f"{m.group(0)} ({ca}-{cb})"
    s = RANGE_RE.sub(range_sub, s)

    # single QTY UNIT
    def single_sub(m):
        c = conv_unit(m.group(1), m.group(2))
        return f"{m.group(0)} ({c})" if c else m.group(0)
    s = SINGLE_RE.sub(single_sub, s)

    # single pan inch: 9-inch -> 9-inch (23 cm)
    def pan_one(m):
        cm = in_to_cm(m.group(1))
        return f"{m.group(0)} ({cm} cm)" if cm else m.group(0)
    s = PAN_ONE_RE.sub(pan_one, s)

    # "c"/"c." abbreviation for cup
    def cup_abbr(m):
        q = qty_to_float(m.group(1))
        return f"{m.group(0)} ({fmt_ml(q*240)})" if q is not None else m.group(0)
    s = CUP_ABBR_RE.sub(cup_abbr, s)
    return s

SECTION_RE = re.compile(r'^##\s+(.+?)\s*$')
BODY_SECTIONS = ("ingredient", "method", "direction", "preparation", "instruction")

def process_file(path: Path, write=True):
    """Convert measurements in a recipe's ingredient/step lines (frontmatter +
    body). Returns the number of lines changed."""
    lines = path.read_text().split("\n")
    out = []
    in_fm = False
    fm_done = False
    fm_key = None
    body_section = None
    changed = 0
    for ln in lines:
        new = ln
        if ln == "---" and not fm_done:
            in_fm = not in_fm
            if not in_fm:
                fm_done = True
            out.append(ln); continue
        if in_fm:
            mkey = re.match(r'^(\w[\w-]*):', ln)
            if mkey:
                fm_key = mkey.group(1)
            elif fm_key in ("ingredients", "steps"):
                m = re.match(r'^(  - ")(.*)("\s*)$', ln)
                if m:
                    conv = convert_text(m.group(2))
                    if conv != m.group(2):
                        new = m.group(1) + conv + m.group(3)
        else:
            ms = SECTION_RE.match(ln)
            if ms:
                body_section = ms.group(1).lower()
            elif body_section and any(k in body_section for k in BODY_SECTIONS):
                mb = re.match(r'^(- )(.*)$', ln)          # ingredient bullet
                mn = re.match(r'^(\d+\.\s+)(.*)$', ln)     # numbered step
                if mb:
                    conv = convert_text(mb.group(2))
                    if conv != mb.group(2):
                        new = mb.group(1) + conv
                elif mn:
                    conv = convert_text(mn.group(2))
                    if conv != mn.group(2):
                        new = mn.group(1) + conv
        if new != ln:
            changed += 1
        out.append(new)
    if changed and write:
        path.write_text("\n".join(out))
    return changed

def selftest():
    tests = [
        "1 cup all-purpose flour", "1/2 cup butter", "1 1/2 cups sugar",
        "¼ cup olive oil", "2 tablespoons Worcestershire sauce",
        "1 teaspoon salt", "8 ounces cream cheese", "1 pound dried split peas",
        "1 stick unsalted butter", "Bake at 350°F", "preheat to 425 degrees",
        "450 degree F. oven", "a 9x13-inch baking pan", "an 8-inch springform pan",
        "2 1/2 to 3 cups water", "4-5 cups broth", "3/4 teaspoon dried thyme",
        "1 cup (240 ml) already converted",
    ]
    for t in tests:
        print(f"{t!r}\n  -> {convert_text(t)!r}")

if __name__ == "__main__":
    args = sys.argv[1:]
    if "--selftest" in args:
        selftest(); sys.exit(0)
    check = "--check" in args
    paths = [a for a in args if not a.startswith("--")]
    files = []
    for p in paths:
        pp = Path(p)
        files += sorted(pp.glob("**/index.md")) if pp.is_dir() else [pp]
    files = [f for f in files if "_TEMPLATE" not in f.parts]
    total_lines = 0; total_files = 0
    for f in files:
        n = process_file(f, write=not check)
        if n:
            total_files += 1; total_lines += n
    verb = "would change" if check else "changed"
    print(f"{verb} {total_lines} lines across {total_files} of {len(files)} recipes")

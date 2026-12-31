#!/usr/bin/env python3
"""Explore patterns cut to six (Council review, Halley 19 Dec 2026): installs wheel-patterns.js on every Wheel page.

Adds two things to each wheel*.html that has the lens script (wheel.html, secret share pages; not *trial* pages):
  1. <script id="wheel-patterns-19dec" src="wheel-patterns.js"> just before the lens script;
  1b. <script id="households-19dec" src="households-data.js"> before it, when the archive has that file
      (Research Desk-verified households for the One household pattern), and
      <script id="children-30dec" src="children-data.js"> when the archive has that file (documented totals of
      children, Research frog 30 Dec 2026, for the Number of children pattern);
  2. one line after the lens set-up, `if (window.FFPatterns) FFPatterns.install();`, which reorders the stepper
     and replaces the key row with the pattern's choice row.
wheel-patterns.js itself is identical in georgeson-hiam, harris-ledford-archive and mustermann-vandersample.

  python3 -I tools/wheel_patterns_19dec.py            install (safe to run again)
  python3 -I tools/wheel_patterns_19dec.py --check    exit 1 if a page lacks it
  python3 -I tools/wheel_patterns_19dec.py --remove   take it out again
Then: tools/secret_share.py pages (gh/hl), tools/version_tags.py LAST.
"""
import glob, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TAG = '<script id="wheel-patterns-19dec" src="wheel-patterns.js"></script>\n'
TAG_RE = re.compile(r'<script id="wheel-patterns-19dec" src="wheel-patterns\.js(?:\?v=[^"]*)?"></script>\n')
# Optional data files, loaded before wheel-patterns.js when the archive has them:
#   households-data.js (FF_HOUSEHOLDS, One household), children-data.js (FF_CHILDREN_TOTALS, Children),
#   birth-kind-data.js (FF_BIRTH_KIND, Birthdays) and work-data.js (FF_WORK, Work), all Council 30 Dec
DATA = [('households-19dec', 'households-data.js'), ('children-30dec', 'children-data.js'), ('birthkind-30dec', 'birth-kind-data.js'), ('work-30dec', 'work-data.js')]
def data_tag(i, f): return '<script id="%s" src="%s"></script>\n' % (i, f)
def data_re(i, f): return re.compile(r'<script id="%s" src="%s(?:\?v=[^"]*)?"></script>\n' % (re.escape(i), re.escape(f)))
LENS_OPEN = re.compile(r'(  <!-- More ways to colour the wheel\.[^\n]*\n)?(  <script>\n    const LENS_BLANK = )')
HOOK_AFTER = "WHEEL_LENSES.forEach((l) => { if (l.sets) lensUseSet(l, 0); if (l.key === 'signs' && !Object.keys(STAR_SUN).length) l.hidden = true; });\n"
HOOK = "    if (window.FFPatterns) FFPatterns.install();   // PATTERNS-19DEC: tools/wheel_patterns_19dec.py\n"


def pages():
    for f in sorted(glob.glob(os.path.join(ROOT, 'wheel*.html'))):
        if 'trial' in os.path.basename(f):
            continue
        t = open(f, encoding='utf-8').read()
        if 'const LENS_BLANK = ' in t and 'const WHEEL_LENSES = [' in t:
            yield f, t


def remove(t):
    t = TAG_RE.sub('', t)
    for i, f in DATA:
        t = data_re(i, f).sub('', t)
    return t.replace(HOOK, '')


def has(f):
    return os.path.isfile(os.path.join(ROOT, f))


def done(t):
    return bool(TAG_RE.search(t)) and (HOOK_AFTER + HOOK) in t and all(bool(data_re(i, f).search(t)) == has(f) for i, f in DATA)


def install(t):
    if done(t):
        return t   # already in (keeps version_tags.py's ?v= stamp)
    t = remove(t)
    if not LENS_OPEN.search(t) or HOOK_AFTER not in t:
        return None
    t = LENS_OPEN.sub(lambda m: (m.group(1) or '') + ''.join(data_tag(i, f) for i, f in DATA if has(f)) + TAG + m.group(2), t, count=1)
    return t.replace(HOOK_AFTER, HOOK_AFTER + HOOK, 1)


def main():
    mode = 'check' if '--check' in sys.argv else 'remove' if '--remove' in sys.argv else 'install'
    bad = 0
    if mode != 'remove' and not os.path.isfile(os.path.join(ROOT, 'wheel-patterns.js')):
        print('wheel-patterns.js missing'); sys.exit(1)
    # Halley 31 Dec 2026 ("the christopher option should be below explore patterns and the generations navigation"):
    # a pattern's own picker never joins the Explore patterns / Depth row. The 31 Dec one-row rule did that; never again.
    if mode == 'check':
        js = open(os.path.join(ROOT, 'wheel-patterns.js'), encoding='utf-8').read()
        if re.search(r"#wh-bar\{display:flex", js) or '#wh-bar > #wh-row2{flex:' in js:
            print('wheel-patterns.js: the pattern picker is put in the top row (keep it on its own row below)'); bad += 1
    for f, t in pages():
        name = os.path.basename(f)
        n = remove(t) if mode == 'remove' else install(t)
        if n is None:
            print(f'{name}: anchors not found'); bad += 1; continue
        if mode == 'check':
            if done(t):
                print(f'{name}: ok')
            else:
                print(f'{name}: needs install'); bad += 1
        elif n != t:
            open(f, 'w', encoding='utf-8').write(n); print(f'{name}: {mode}ed')
        else:
            print(f'{name}: unchanged')
    sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main()

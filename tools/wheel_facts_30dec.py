#!/usr/bin/env python3
"""Person-card facts from Council's whole-Wheel review (30 Dec 2026; Halley agreed its picks the same day).

Identical in georgeson-hiam, harris-ledford-archive and mustermann-vandersample.
  - loads card-facts-data.js (per archive, from the Research frog) and wheel-facts.js (shared) before wheel-card.js;
    work-data.js, children-data.js and birth-kind-data.js are loaded by tools/wheel_patterns_19dec.py
  - wheel.html: age at death from FFFacts.age (worked out from the dates), Work from FFFacts.work, Children from FFFacts.kids
  - wheel-card.js: the heading leads with the name they were known by + birth surname, "Recorded as …" under it;
    the short line uses the first recorded trade
Run after the Wheel builders and tools/wheel_patterns_19dec.py, then tools/secret_share.py pages (where present) and
tools/version_tags.py. --check fails if anything is missing.
"""
import os, re, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TAGS = '<script id="card-facts-30dec" src="card-facts-data.js"></script>\n<script id="wheel-facts-30dec" src="wheel-facts.js"></script>\n'
TAG_RE = re.compile(r'<script id="card-facts-30dec" src="card-facts-data\.js(?:\?v=[^"]*)?"></script>\n<script id="wheel-facts-30dec" src="wheel-facts\.js(?:\?v=[^"]*)?"></script>\n')
CARD_TAG = re.compile(r'<script id="wheel-card-14dec" src="wheel-card\.js')
HTML = [
    ("        const ageStr = p.ageAtDeath ? ` (age ~${p.ageAtDeath})` : '';",
     "        const ageStr = window.FFFacts ? (FFFacts.age(p) ? ` (${FFFacts.age(p)})` : '') : (p.ageAtDeath ? ` (age ~${p.ageAtDeath})` : '');   // FACTS-30DEC"),
    ("      if (p.occupation) {\n        facts.push({ label: 'Occupation', value: p.occupation });\n      }",
     "      if (window.FFFacts && window.FF_WORK) { const w = FFFacts.work(p); if (w) facts.push({ label: 'Work', value: w }); }   // FACTS-30DEC\n"
     "      else if (p.occupation) {\n        facts.push({ label: 'Occupation', value: p.occupation });\n      }\n"
     "      if (window.FFFacts && FFFacts.kids(p)) facts.push({ label: 'Number of children', value: FFFacts.kids(p) });"),
    ("        facts.push({ label: 'Born', value:",
     "        facts.push({ label: window.FFFacts ? FFFacts.bornWord(p) : 'Born', value:"),
    # a lead reads once as "Possible military service", without "Possible:" again on the line under it (06 L-cf-f)
    ("      v.line = v.line.replace(/^Not stated\\b.*$/i, '');",
     "      v.line = v.line.replace(/^Not stated\\b.*$/i, '').replace(/^Possible(?::\\s*|$)/i, '');   // FACTS-30DEC"),
]
CARD = [
    ("    if (p.birthDate || p.birthPlace) sum.push('Born' + ",
     "    if (p.birthDate || p.birthPlace) sum.push((window.FFFacts ? FFFacts.bornWord(p) : 'Born') + "),
    # the short line under the name: the archives' wheel-card.js differ here, so either form is accepted
    (["    var rel = p.occupation || '';", "    var rel = [anchor, p.occupation || ''].filter(Boolean).join(' · ');"],
     ["    var rel = window.FFFacts && window.FF_WORK ? FFFacts.workShort(p) : (p.occupation || '');   // FACTS-30DEC",
      "    var rel = [anchor, window.FFFacts && window.FF_WORK ? FFFacts.workShort(p) : (p.occupation || '')].filter(Boolean).join(' · ');   // FACTS-30DEC"]),
    ("<h2 id=\"wc-name\" tabindex=\"-1\">' + esc(p.name) + '</h2>'",
     "<h2 id=\"wc-name\" tabindex=\"-1\">' + esc(window.FFFacts ? FFFacts.heading(p).h : p.name) + '</h2>' + (window.FFFacts && FFFacts.heading(p).sub ? '<p class=\"wc-rec\" style=\"margin:2px 0;font-size:15px\">' + esc(FFFacts.heading(p).sub) + '</p>' : '')"),
]
def pages():
    out = []
    for f in sorted(os.listdir(ROOT)):
        if re.match(r'^wheel(-[a-z0-9-]+)?\.html$', f) and 'trial' not in f: out.append(f)
    return out
def done(t, b): return any(x in t for x in b) if isinstance(b, list) else b in t
def apply(t, pairs, name):
    for a, b in pairs:
        if done(t, b): continue
        alts = list(zip(a, b)) if isinstance(a, list) else [(a, b)]
        hit = [(x, y) for x, y in alts if t.count(x) == 1]
        if len(hit) != 1: raise SystemExit('%s: cannot find: %s' % (name, (a if isinstance(a, str) else a[0])[:70]))
        t = t.replace(hit[0][0], hit[0][1])
    return t
def main():
    check = '--check' in sys.argv; bad = 0
    for f in pages():
        p = os.path.join(ROOT, f); t = open(p, encoding='utf-8').read()
        if not CARD_TAG.search(t): continue
        if check:
            ok = bool(TAG_RE.search(t)) and all(b in t for a, b in HTML)
            print(f + (': ok' if ok else ': MISSING')); bad += not ok; continue
        n = apply(t, HTML, f)
        if not TAG_RE.search(n): n = CARD_TAG.sub(lambda m: TAGS + m.group(0), n, count=1)
        print(f + (': installed' if n != t else ': unchanged'))
        if n != t: open(p, 'w', encoding='utf-8').write(n)
    c = os.path.join(ROOT, 'wheel-card.js'); t = open(c, encoding='utf-8').read()
    if check:
        ok = all(done(t, b) for a, b in CARD); print('wheel-card.js' + (': ok' if ok else ': MISSING')); bad += not ok
        sys.exit(1 if bad else 0)
    n = apply(t, CARD, 'wheel-card.js')
    if n != t: open(c, 'w', encoding='utf-8').write(n)
    print('wheel-card.js' + (': installed' if n != t else ': unchanged'))
if __name__ == '__main__':
    main()

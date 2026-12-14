"""No counts of hidden people on Wheel cards (Council review 13 Dec 2026, privacy item 2).
"and 1 not shown (living or private)" under a named person's Children or Siblings reveals the very person and
relationship being protected. This removes the counts from the published FAMILY data ("sx" = hidden siblings,
"kx" = hidden children) and stops the card from printing them. Identical in all three archives.
Run from the archive root: python3 tools/no_hidden_counts_14dec.py [--check]"""
import sys, re, json, glob
CHECK = '--check' in sys.argv
OLD = "${extra ? `<div class=\"text-[11px] text-muted italic py-0.5\">and ${extra} not shown (living or private)</div>` : ''}"
NEW = "${''}"   # hidden people are never counted (Council 13 Dec)
bad = 0
for f in sorted(glob.glob('*.html')):
    t = open(f, encoding='utf-8').read()
    m = re.search(r'const FAMILY = ', t)
    if not m: continue
    fam, n = json.JSONDecoder().raw_decode(t[m.end():])
    raw = t[m.end():m.end() + n]
    left = sum(1 for v in fam.values() for k in ('sx', 'kx') if k in v) + t.count(OLD)
    if CHECK:
        print('%s: %s' % (f, 'OK' if not left else '%d hidden-people counts left' % left)); bad += bool(left); continue
    if not left: print(f, 'already clean'); continue
    for v in fam.values(): v.pop('sx', None); v.pop('kx', None)
    sep = (', ', ': ') if '", "' in raw or '": ' in raw else (',', ':')
    t = t[:m.end()] + json.dumps(fam, ensure_ascii=False, separators=sep) + t[m.end() + n:]
    t = t.replace(OLD, NEW)
    t = t.replace("const block = (title, list, extra) => (list && list.length) || extra ?", "const block = (title, list) => (list && list.length) ?")
    open(f, 'w', encoding='utf-8').write(t); print(f, 'cleaned', left)
sys.exit(1 if bad else 0)

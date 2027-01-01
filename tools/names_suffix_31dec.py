#!/usr/bin/env python3
"""Jr., Sr., II, III and IV stay on a Wheel name wherever they fit (31 Dec 2026), so Isaac Boardman Jr. and his father
Isaac Boardman Sr. read differently. The middle names go first, then the Jr.; it never sits on a line of its own, and the comma
in "Reyes, Jr." goes. "(III)" loses its brackets where only "III" fits. It never stands without a surname. Sizes and layout come from the shortest form, so nobody else's name moves.
   python3 -I tools/names_suffix_31dec.py [--check]
Same file in every archive. Edits each wheel*.html that names_lead_31dec.py has done. Stops if a line it needs is missing.
Idempotent. Run after names_lead_31dec, before version_tags; then secret_share.py pages. Test: node tools/names_lead_test.js"""
import glob, os, sys
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CHECK = '--check' in sys.argv
MARK = 'NAMES-SUFFIX-31DEC'
AT = "    function ffNameChoices(p) {\n"
FN = r'''    // NAMES-SUFFIX-31DEC: "Reyes, Jr." -> the name without it, the Jr., and the whole name with the two joined and no comma.
    function ffSuffix(name) {
      const t = String(name || '').replace(/\s+/g, ' ').replace(/[,\s]+$/, '').trim(), m = t.match(/^(.*?[^\s,]),?\s+(\(?(?:Jr|Sr|Jnr|Snr)\.?\)?|\(?(?:II|III|IV)\)?|V$)(?=\s|$)/);
      return m ? { bare: m[1] + t.slice(m[0].length), suf: '\u00A0' + m[2].replace(/[()]/g, ''), full: m[1] + '\u00A0' + m[2] + t.slice(m[0].length) } : { bare: t, suf: '', full: t };
    }
'''
EDITS = [
    (AT, FN + AT),
    ("      const raw = ffKnownPart(p.name).replace(/\\s+/g, ' ').trim();\n      const known = ffKnownAs(p);\n",
     "      const { bare: raw, suf, full } = ffSuffix(ffKnownPart(p.name));\n      const known = ffKnownAs(p);\n"),
    ("      const sur = String(p.surname || '').trim();\n", "      const sur = ffSuffix(p.surname).bare;\n"),
    ("      const out = [glue(raw.split(' ')", "      const out = [glue(full.split(' ')"),
    ("      if (known && last) out.push(known + ' ' + last);   // KNOWN-AS-30DEC: before the first name\n"
     "      out.push(glue(words.join(' ')));\n      if (called && last) out.push(called + ' ' + last);\n      if (given && last) out.push(given + ' ' + last);\n",
     "      const forms = [known && last ? known + ' ' + last : '',   // KNOWN-AS-30DEC: before the first name\n"
     "        glue(words.join(' ')), called && last ? called + ' ' + last : '', given && last ? given + ' ' + last : ''].filter(Boolean);\n"
     "      if (suf && last) out.push(...forms.map((t) => t + suf));\n      out.push(...forms);\n"),
    (" || ffKnownPart(p.name).split(' ').slice(1).join(' ');\n",
     " || ffKnownPart(p.name).split(' ').slice(1).join(' ');\n            const restS = p.goesBy || !p.surname ? rest : ffSuffix(rest).bare + ffSuffix(p.name).suf;   // the centre keeps a Jr. too\n"),
    (".text(truncateLabel(rest, 14));", ".text(truncateLabel(restS.length > 14 ? rest : restS, 14));"),
    ("(q.surname ? ' ' + q.surname : '')", "(q.surname ? ' ' + ffSuffix(q.surname).bare + ffSuffix(q.name).suf : '')"),
]
changed, bad = [], []
for f in sorted(glob.glob('wheel*.html')):
    s = open(f, encoding='utf-8').read()
    if 'NAMES-LEAD-31DEC' not in s or MARK in s:
        continue
    for a, b in EDITS:
        if s.count(a) != 1:
            bad.append(f'{f}: found {s.count(a)} of {a.strip()[:70]!r}')
        s = s.replace(a, b)
    changed.append((f, s))
if bad:
    sys.exit('not recognised, nothing written: ' + '; '.join(bad))
if not CHECK:
    for f, s in changed:
        open(f, 'w', encoding='utf-8').write(s)
print(('would change: ' if CHECK else 'changed: ') + (', '.join(f for f, _ in changed) or 'nothing'))
sys.exit(1 if CHECK and changed else 0)

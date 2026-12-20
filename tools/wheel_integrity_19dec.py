#!/usr/bin/env python3
"""Wheel integrity fixes from the Council's Explore patterns review (Halley, 19 Dec 2026).

1. Proof: a blank or unknown confidence rating is no longer shown as "Proven by records". It is
   "Not rated yet", as Harris-Ledford already does, and the Proof pattern is taken off the menu
   (Council: "Remove immediately").
2. Alive in a year: someone with no recorded death year is no longer drawn as alive for 100 years
   after birth. From their birth year they are "Death year not on record" (not lit as Alive); only
   past 120 years, longer than anyone has lived, are they shown as having died. "Could have met"
   uses the same 120-year bound instead of 100.

Patches every wheel*.html that has the lens script. Identical in georgeson-hiam,
harris-ledford-archive and mustermann-vandersample.

  python3 tools/wheel_integrity_19dec.py           patch
  python3 tools/wheel_integrity_19dec.py --check   exit 1 if any page still needs it
Then: tools/secret_share.py pages (gh/hl) and tools/version_tags.py.
"""
import glob, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

ALIVE_OLD = ("bands: [['Alive', '#2E5E4E'], ['Not born yet', '#BCD2E8'], ['Had died', '#8F877B'], ['No dates', LENS_BLANK]],\n"
             "        band: (p) => { const [b, d] = lensSpan(p); if (b === null) return 3; const y = state.lensYear; return y < b ? 1 : (d !== null ? y > d : y > b + 100) ? 2 : 0; } },")
ALIVE_NEW = ("bands: [['Alive', '#2E5E4E'], ['Not born yet', '#BCD2E8'], ['Had died', '#8F877B'], ['Death year not on record', '#D8D2C6'], ['No dates', LENS_BLANK]],\n"
             "        // INTEGRITY-19DEC: no death year = not shown as alive; past 120 years (longer than anyone has lived) = had died\n"
             "        band: (p) => { const [b, d] = lensSpan(p); if (b === null) return 4; const y = state.lensYear; if (y < b) return 1; if (d !== null) return y > d ? 2 : 0; return y > b + 120 ? 2 : 3; } },")
INIT_OLD = "return b !== null && y >= b && (d !== null ? y <= d : y <= b + 100); }).length;"
INIT_NEW = "return b !== null && d !== null && y >= b && y <= d; }).length;"
MET = [("if ((d !== null ? d : b + 100) < tb) return 3;", "if ((d !== null ? d : b + 120) < tb) return 3;"),
       ("if (b > (td !== null ? td : tb + 100)) return 4;", "if (b > (td !== null ? td : tb + 120)) return 4;")]
PROOF_BAND_RE = re.compile(r"(\['Educated guess', '#B5544A'\])\],\n(\s*)band: \(p\) => \(\{ 'Probable': 1, 'Working Theory': 2, 'Educated Guess': 3 \}\)\[p\.uncertainty\] \|\| 0 \}")
PROOF_BAND_NEW = r"\1, ['Not rated yet', LENS_BLANK]],\n\2band: (p) => ({ 'Proven': 0, 'Proven by records': 0, 'Probable': 1, 'Working Theory': 2, 'Educated Guess': 3 })[p.uncertainty] ?? 4 }"
PROOF_KEY_RE = re.compile(r"\{ key: 'proof', group:")


def patch(t):
    t = t.replace(ALIVE_OLD, ALIVE_NEW).replace(INIT_OLD, INIT_NEW)
    for a, b in MET:
        t = t.replace(a, b)
    t = PROOF_BAND_RE.sub(PROOF_BAND_NEW, t)
    t = PROOF_KEY_RE.sub("{ key: 'proof', hidden: true, group:", t)   # INTEGRITY-19DEC: off the menu
    return t


def main():
    check = '--check' in sys.argv
    bad = 0
    for f in sorted(glob.glob(os.path.join(ROOT, 'wheel*.html'))):
        t = open(f, encoding='utf-8').read()
        if "key: 'alive'" not in t:
            continue
        n = patch(t)
        left = [s for s in ('b + 100', 'tb + 100', "'Proven by records', '#3F6B57'], ['Probable', '#DDBB5C'], ['Working theory', '#D58A5A'], ['Educated guess', '#B5544A']],") if s in n]
        if "{ key: 'proof', group:" in n:
            left.append('proof on menu')
        name = os.path.basename(f)
        if left:
            print(f'{name}: pattern not found for {left}'); bad += 1
        if n != t:
            if check:
                print(f'{name}: needs patch'); bad += 1
            else:
                open(f, 'w', encoding='utf-8').write(n); print(f'{name}: patched')
        else:
            print(f'{name}: ok')
    sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main()

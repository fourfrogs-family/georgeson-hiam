#!/usr/bin/env python3
"""Halley 31 Dec 2026: "i don't think the distant cousin markers need to be on the wheel."
Takes the diamond mark off the Wheel and Fan for someone who fills two slices (cousins married), gives names back the
space it kept, and drops the diamond from the card line (the line itself stays). Idempotent.
Usage: python3 tools/wheel_no_cousin_marks_31dec.py [--check]   then run version_tags, secret_share pages, version_tags."""
import glob, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EDITS = [
    ("if (ffTw.length > 1 && !p.private) {",
     "if (false /* Halley 31 Dec: no distant-cousin marks on the Wheel */ && ffTw.length > 1 && !p.private) {"),
    ("const inR = d.innerR + (d.twin ? 15 : 0), deep = d.outerR - inR;   // the diamond of someone on the Wheel twice keeps its own place",
     "const inR = d.innerR, deep = d.outerR - inR;   // no cousin diamond (Halley 31 Dec), so names use the whole slice"),
    ('<span aria-hidden="true" style="color:#351f38">&#9670;</span> ', ''),
]
def main():
    check = '--check' in sys.argv; bad = 0
    pages = [p for p in glob.glob(os.path.join(ROOT, 'wheel*.html'))]
    for p in sorted(pages):
        s = open(p, encoding='utf-8').read(); o = s
        for a, b in EDITS:
            if a in s:
                if check: print(os.path.basename(p) + ': still has a cousin mark: ' + a[:50]); bad += 1
                else: s = s.replace(a, b)
        if s != o: open(p, 'w', encoding='utf-8').write(s); print(os.path.basename(p) + ': cousin marks removed')
    if check: print('cousin marks: ' + ('none' if not bad else str(bad))); sys.exit(1 if bad else 0)
if __name__ == '__main__': main()

#!/usr/bin/env python3
"""FLAT-15DEC (Halley, 15 Dec 2026, card "Turn them flat when they fit"; Clint's feedback FF-B2JA-45BM):
a Wheel name that would stand nearly upright (its line within 30 degrees of vertical) lies flat instead, running
out from the centre, when the whole name fits that way. Otherwise it stays as it was (14 Dec rule: never upside down).
Patches every page in this archive that carries the Wheel label code (wheel.html and its share copies).
Idempotent. --check exits 1 if a page still needs it. Identical in georgeson-hiam, harris-ledford-archive and
mustermann-vandersample: change all three together."""
import glob, os, sys

MARK = 'FLAT-15DEC'
A_OLD = "    function ffRadialIn(a) { const x = ffDeg(a); return !(x > -10 && x <= 170); }    // text across the ring: run it inwards\n"
A_NEW = A_OLD + ("    // FLAT-15DEC (Halley, 15 Dec 2026): a name whose line would stand within 30 degrees of upright lies flat instead\n"
                 "    // (out from the centre, so it reads left to right) whenever the whole name fits that way.\n"
                 "    function ffNearUpright(a) { const x = Math.abs(ffDeg(a)); return x > 60 && x < 120; }\n")
B_OLD = "        if (fa || fr) { pick = c; useAlong = fa && fr ? wide : fa; break; }\n"
B_NEW = "        if (fa || fr) { pick = c; useAlong = fa && fr ? (ffNearUpright(d.midAngle) ? false : ffNearUpright(d.midAngle - Math.PI / 2) ? true : wide) : fa; break; }   // FLAT-15DEC: the flat way wins\n"
C_OLD = ("        } else {\n"
         "          // Radial orientation for outer rings (Gen 4–7)\n")
C_NEW = ("          // FLAT-15DEC: on the inner rings too, a nearly upright name lies flat when the whole name (and its years) fit\n"
         "          const ffName = nameText.select('textPath').text();   // the name as it fits now (never cut)\n"
         "          if (ffNearUpright(d.midAngle) && ffName) {\n"
         "            const ffDepth = d.outerR - d.innerR, ffWide = (d.endAngle - d.startAngle) * rMid;\n"
         "            const ffRot = (d.midAngle * 180 / Math.PI) - 90 + (ffRadialIn(d.midAngle) ? 180 : 0);\n"
         "            const gF = labelG.append('g').attr('class', 'wedge-label').attr('data-ahn', d.ahn)\n"
         "              .attr('transform', `translate(${rMid * Math.sin(d.midAngle)}, ${-rMid * Math.cos(d.midAngle)}) rotate(${ffRot})`);\n"
         "            const tF = gF.append('text').attr('text-anchor', 'middle').attr('dominant-baseline', 'central').attr('fill', textColor)\n"
         "              .attr('font-size', `${fontPx}px`).attr('font-weight', '500').attr('font-family', 'Inter, sans-serif');\n"
         "            tF.append('tspan').attr('x', 0).attr('dy', twoLines ? '-0.5em' : 0).text(ffName);\n"
         "            if (twoLines) tF.append('tspan').attr('x', 0).attr('dy', '1.35em').attr('font-size', '8px').attr('opacity', 0.85).text(String(p.lifespan).replace(/ – /g, '–'));\n"
         "            let ffFits = false;\n"
         "            try { const bb = tF.node().getBBox(); ffFits = bb.width <= ffDepth - 5 && bb.height <= ffWide * 0.9; } catch (e) { ffFits = false; }\n"
         "            if (ffFits) gText.remove(); else gF.remove();\n"
         "          }\n") + C_OLD

def patch(s):
    if MARK in s: return s, 'already'
    for o in (A_OLD, B_OLD, C_OLD):
        if s.count(o) != 1: return s, 'skip'
    return s.replace(A_OLD, A_NEW).replace(B_OLD, B_NEW).replace(C_OLD, C_NEW), 'patched'

def main():
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    check = '--check' in sys.argv; need = 0
    for f in sorted(glob.glob(os.path.join(root, '*.html'))):
        s = open(f, encoding='utf-8').read()
        if 'function ffDeepName' not in s: continue
        n, st = patch(s)
        if st == 'skip': print('SKIP (anchors not found once):', os.path.basename(f)); continue
        if st == 'patched':
            need += 1
            if not check: open(f, 'w', encoding='utf-8').write(n)
        print(st if not (check and st == 'patched') else 'NEEDS', os.path.basename(f))
    if check and need: sys.exit(1)

if __name__ == '__main__': main()

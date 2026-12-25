#!/usr/bin/env python3
"""Photos list their people the way records do (Halley, 25 Dec 2026: "why does one have People in this record and the other
doesn't"). Idempotent; the same file in all three archives.   python3 tools/photo_people_25dec.py [--check]
  discoveries.html  Under a photo's caption: "People in this photo", each with years and one relation. The People button goes to
                    that list. A photo whose people are not certain says "Possibly in this photo".
                    A record kept as typed text only opens on its text ("tx" in album-records-data.js), not on a blank title card.
Run again after a page rebuild, then tools/linker_25dec.py and tools/version_tags.py."""
import os, sys
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CHECK = '--check' in sys.argv
EDITS = [
    ("(window.FF_RECORDS || []).forEach(function (r) { if (r.f) PC_REC[pdBase(r.f)] = 1; });",
     "(window.FF_RECORDS || []).forEach(function (r) { if (r.f) PC_REC[pdBase(r.f)] = 'record'; });\n"
     "  (window.FF_ALBUM || []).forEach(function (r) { if (r.f) PC_REC[pdBase(r.f)] = 'photo'; });   // PHOTO-PEOPLE-25DEC\n"
     "  function pcHead(d) { return !d ? 'People' : d.np ? 'People in this article' : PC_REC[pdBase(d.f)] !== 'photo' ? 'People in this record' : d.maybe ? 'Possibly in this photo' : 'People in this photo'; }"),
    ("(d.np ? 'People in this article' : 'People in this record') + '</span>' + ids.map(", "pcHead(d) + '</span>' + ids.map("),
    ("b.setAttribute('aria-label', d && d.np ? 'People in this article' : 'People in this record');", "b.setAttribute('aria-label', pcHead(d));"),
    ("t: x.t, c: x.c, sx: x.sx, pp: arPeople(x)", "t: x.t, c: x.c, sx: x.sx, tx: x.tx, maybe: x.maybe, pp: arPeople(x)"),
]
AUTO = ("    vfCaption();\n  };\n  VHL.addEventListener",
        "    vfCaption();\n    if (d.tx && d.tx.only) showPanel('read');   // PHOTO-PEOPLE-25DEC: the text is the record\n  };\n  VHL.addEventListener")
CSS = '''<style id="photo-people-25dec">
/* a fuller caption and the people under it both show; the box is one size for every picture */
@media (min-width: 641px) and (min-height: 700px) { #viewer:not(.np):not(.np) #v-caption, #viewer:not(.np):not(.np) #v-caption.pc { height: clamp(7.2em, 20vh, 10.4em); } }
@media (max-width: 640px) and (min-height: 740px) { #viewer:not(.np):not(.np) #v-caption, #viewer:not(.np):not(.np) #v-caption.pc { height: 7.75em; } }
/* Read the text takes the empty Names and Highlight slots, so Source and People stay in the row */
@media (min-width: 641px) { #viewer:not(.np) .vbtns > #v-read-btn:not([hidden]) ~ #v-name-btn[hidden], #viewer:not(.np) .vbtns > #v-read-btn:not([hidden]) ~ #v-hl-btn[hidden] { display: none !important; } }
/* zoom starts the row; on a tablet the empty slots go, so the row never wraps */
@media (min-width: 641px) { #viewer:not(.np) .vbtns > #v-zg { margin-right: auto; } }
@media (min-width: 641px) and (max-width: 1100px) { #viewer:not(.np) .vbtns > #v-name-btn[hidden], #viewer:not(.np) .vbtns > #v-hl-btn[hidden] { display: none !important; } }
@media (max-width: 640px) { #viewer:not(.np) .vbtns > #v-read-btn { grid-column: 1 / 5 !important; } }
</style>
'''
f = 'discoveries.html'
s0 = s = open(f, encoding='utf-8').read()
for a, b in EDITS + [AUTO]:
    if b in s: continue
    assert s.count(a) == 1, (a[:70], s.count(a)); s = s.replace(a, b)
if 'id="photo-people-25dec"' not in s:
    i = s.index('<style id="viewer-fit-25dec">') if 'id="viewer-fit-25dec"' in s else s.index('</head>'); s = s[:i] + CSS + s[i:]
if s != s0 and not CHECK: open(f, 'w', encoding='utf-8').write(s)
print('changed: ' + f if s != s0 else 'up to date')
sys.exit(1 if CHECK and s != s0 else 0)

#!/usr/bin/env python3
"""Halley, 25 Dec 2026 (Clint's Collections viewer). Same file in all three archives. Idempotent; --check exits 1 if anything would change.

1. Every viewer control sits in the button row under the picture, sitewide (discoveries.html, photo-tags.js): the zoom
   buttons (Zoom out, Fit, Zoom in) and Tag no longer float on the picture.
2. "People in this record" is never cut off: the fixed caption slot is taller where the screen allows, and the people list
   is always reachable (People scrolls to it).
3. A place written as a chain ("Hopewell Township, Cumberland County, New Jersey") is ONE link, to its most specific
   place (the first one); a state or country after it joins the same link (discoveries.html, tools/stories/story_people.py).
4. Caption and story links (24 Dec rule): a place chain ending in a state or country ("Estill County, Kentucky") links to the
   most specific place the family map has, down to the state alone; a surname written in other capitals ("McGuire" for
   "Mcguire") still links the whole name; a full date ("11 December 1823") opens the Calendar on that day.
   People who are not in the archive (an officiant, a witness) stay plain text: they have no page to open.
5. Highlight names shows only where a scan has its names marked; it never marks the caption.
"""
import sys, pathlib
ROOT = pathlib.Path(__file__).resolve().parent.parent
MARK = 'VIEWER-FOOTER-25DEC'
SUR_OLD = "spSurnames(SP_BY[id]).some(function (sn) { return sn.slice(0, 4) === nx[1].slice(0, 4); })"
SUR_NEW = "spSurnames(SP_BY[id]).some(function (sn) { return sn.slice(0, 4).toLowerCase() === nx[1].slice(0, 4).toLowerCase(); })"
DECL_OLD = "SP_PLACE_IDS = /*PLACE-IDS*/"
DECL_NEW = "SP_PLACE_ALL = /*PLACE-ALL*/{}/*PLACE-ALL-END*/, SP_PLACE_IDS = /*PLACE-IDS*/"
SORT_OLD = "    hits.sort(function (a, b) { return a[0] - b[0]; });\n"
SORT_NEW = ("    // VIEWER-FOOTER-25DEC: a place chain ending in a state or country links to the most specific place on the family map (down to the state)\n"
 "    var SPRG = 'Alabama|Alaska|Arizona|Arkansas|California|Colorado|Connecticut|Delaware|Florida|Georgia|Hawaii|Idaho|Illinois|Indiana|Iowa|Kansas|Kentucky|Louisiana|Maine|Maryland|Massachusetts|Michigan|Minnesota|Mississippi|Missouri|Montana|Nebraska|Nevada|New Hampshire|New Jersey|New Mexico|New York|North Carolina|North Dakota|Ohio|Oklahoma|Oregon|Pennsylvania|Rhode Island|South Carolina|South Dakota|Tennessee|Texas|Utah|Vermont|Virginia|Washington|West Virginia|Wisconsin|Wyoming|England|Scotland|Wales|Ireland|United Kingdom|Germany|Norway|Sweden|Denmark|Belgium|Netherlands|France|Luxembourg|Canada|Czech Republic|Bohemia|Moravia';\n"
 "    var spN = function (x) { return x.replace(/\\b(Township|Twp\\.?)(?![A-Za-z])/g, '').replace(/\\s+/g, ' ').replace(/ ,/g, ',').trim().toLowerCase(); };\n"
 "    var reC = new RegExp('((?:[A-Z][\\\\w\\\\u00c0-\\\\u024f.\\'-]*(?: [A-Z][\\\\w\\\\u00c0-\\\\u024f.\\'-]*){0,3}, ){0,3})(' + SPRG + ')(?![\\\\w\\\\u00c0-\\\\u024f]| [A-Z])', 'g'), mc;\n"
 "    while ((mc = reC.exec(t))) {\n"
 "      var parts = (mc[1] + mc[2]).split(', '), st = mc.index, en = mc.index + mc[0].length, off = 0;\n"
 "      for (var pi = 0; pi < parts.length; pi++) { var pp2 = SP_PLACE_ALL[spN(parts.slice(pi).join(', '))];\n"
 "        if (pp2 && add(st + off, en, 'storymap.html?place=' + encodeURIComponent(pp2[0]) + '&branch=' + encodeURIComponent(pp2[1]), 'place')) break;\n"
 "        off += parts[pi].length + 2; }\n"
 "    }\n"
 "    // ...and a full date opens the Calendar on that day\n"
 "    var SPM = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December'], md;\n"
 "    var reD = /(?:\\b(\\d{1,2}) (January|February|March|April|May|June|July|August|September|October|November|December),? (\\d{4})|\\b(January|February|March|April|May|June|July|August|September|October|November|December) (\\d{1,2}),? (\\d{4}))\\b/g;\n"
 "    while ((md = reD.exec(t))) { var mo = SPM.indexOf(md[2] || md[4]) + 1, dy = +(md[1] || md[5]); if (dy >= 1 && dy <= 31) add(md.index, md.index + md[0].length, 'calendar.html?d=' + mo + '-' + dy, 'date'); }\n"
 + SORT_OLD)

MERGE_OLD = "    hits = hits.filter(function (h) { return h[2]; });\n"
MERGE_NEW = (MERGE_OLD +
 "    // VIEWER-FOOTER-25DEC (Halley: \"need to be two different locations? no\"): a place chain is one link, to its most specific place\n"
 "    var REGION = /^(Alabama|Alaska|Arizona|Arkansas|California|Colorado|Connecticut|Delaware|Florida|Georgia|Hawaii|Idaho|Illinois|Indiana|Iowa|Kansas|Kentucky|Louisiana|Maine|Maryland|Massachusetts|Michigan|Minnesota|Mississippi|Missouri|Montana|Nebraska|Nevada|New Hampshire|New Jersey|New Mexico|New York|North Carolina|North Dakota|Ohio|Oklahoma|Oregon|Pennsylvania|Rhode Island|South Carolina|South Dakota|Tennessee|Texas|Utah|Vermont|Virginia|Washington|West Virginia|Wisconsin|Wyoming|USA|United States|England|Scotland|Wales|Ireland|United Kingdom|Germany|Norway|Sweden|Denmark|Belgium|Netherlands|France|Luxembourg|Canada|Czech Republic|Bohemia|Moravia)(?![A-Za-z\\u00c0-\\u024f])/;\n"
 "    var isPl = function (h) { return /^storymap\\.html\\?place=/.test(h[2]); };\n"
 "    for (var hi = 0; hi < hits.length; hi++) { var h0 = hits[hi]; if (!isPl(h0)) continue;\n"
 "      for (;;) { var nx = hits[hi + 1], gap = t.slice(h0[1], nx ? nx[0] : t.length);\n"
 "        if (nx && isPl(nx) && /^,\\s+$/.test(gap)) { h0[1] = nx[1]; hits.splice(hi + 1, 1); continue; }\n"
 "        var rg = t.slice(h0[1]).match(/^,\\s+/), rw = rg && t.slice(h0[1] + rg[0].length).match(REGION);\n"
 "        if (rw && (!nx || nx[0] >= h0[1] + rg[0].length + rw[0].length)) { h0[1] += rg[0].length + rw[0].length; continue; }\n"
 "        break; } }\n")

ZG_OLD = "    host.appendChild(g);\n    window.addEventListener('resize', zSync);"
ZG_NEW = ("    var row = document.querySelector('#viewer .vbtns');   // VIEWER-FOOTER-25DEC: in the button row, never on the picture\n"
          "    if (row) row.insertBefore(g, row.firstChild); else host.appendChild(g);\n    window.addEventListener('resize', zSync);")
SYNC_OLD = "    g.hidden = off;\n    if (!off) { g.style.left"
SYNC_NEW = "    g.hidden = false; g.style.visibility = off ? 'hidden' : '';   // VIEWER-FOOTER-25DEC: keeps its slot, so the row never moves\n    if (false) { g.style.left"
CSS = """/* VIEWER-FOOTER-25DEC: zoom in the button row, styled like its neighbours; a taller fixed caption so its people list shows */
#v-zg { position: static !important; left: auto !important; top: auto !important; box-shadow: none; border: 1px solid #2a1a2c; border-radius: 999px; background: #fff; order: -1; flex: none; }
#v-zg button { min-height: 44px; min-width: 44px; padding: 0 11px; font: 600 12px Inter, system-ui, sans-serif; color: #2a1a2c; border-left-color: #d9d0bf; }
#v-zg button span { font-size: 15px; }
#v-zg .zl { position: absolute; width: 1px; height: 1px; overflow: hidden; clip: rect(0 0 0 0); white-space: nowrap; }
#v-zfit { min-width: 44px; }
#viewer #v-tag-btn.in-row { position: static !important; left: auto !important; top: auto !important; order: -1; background: #fff; color: #2a1a2c; border: 1px solid #2a1a2c; min-height: 44px; padding: 0 13px; font: 600 12px Inter, system-ui, sans-serif; box-shadow: none; }
#viewer #v-tag-btn.in-row[aria-pressed="true"] { background: #2a1a2c; color: #fff; }
#viewer #v-tag-btn.in-row[hidden] { display: inline-flex !important; visibility: hidden; }   /* the slot stays, so the row never moves */
@media (min-width: 641px) { #viewer .vbtns > #v-name-btn[hidden], #viewer .vbtns > #v-hl-btn[hidden] { display: inline-flex !important; visibility: hidden; } }   /* 06 F-vf-a: Names and Highlight keep their slots too */
@media (min-width: 641px) and (min-height: 700px) { #viewer:not(.np) #v-caption, #viewer:not(.np) #v-caption.pc { height: 7.2em; } }
@media (max-width: 640px) {
  #viewer:not(.np) .vbtns { grid-template-rows: 44px 44px 44px; }
  #viewer:not(.np) #v-zg { grid-area: 1 / 1 / 2 / 5; display: flex; }
  #viewer:not(.np) #v-zg button { flex: 1 1 0; min-width: 0; min-height: 44px; }
  #viewer:not(.np) .vbtns > #v-tag-btn.in-row { grid-area: 1 / 5 / 2 / 7 !important; justify-content: center; min-height: 44px; }
  #viewer:not(.np) .vbtns > .zoom-btn:not(#v-src-btn):not(#v-ppl-btn):not(#v-zoom-btn) { grid-row: 2; }
  #viewer:not(.np) #v-src-btn { grid-area: 3 / 1 / 4 / 3; } #viewer:not(.np) #v-ppl-btn { grid-area: 3 / 3 / 4 / 5; } #viewer:not(.np) #v-zoom-btn { grid-area: 3 / 5 / 4 / 7; }
}
"""
# photo-tags.js: Tag joins the viewer's own button row (any site viewer), else stays on the photo as before
PT_OLD = "  label(); VB.insertBefore(btn, (function (n) { while (n && n.parentNode !== VB) n = n.parentNode; return n; })(BOX));"
PT_NEW = ("  var ROW = (function () { var r = V.querySelector('#v-read-btn, #lb-read-btn, #lightbox-read-btn, .vbtns'); return r ? (r.classList.contains('vbtns') ? r : r.parentNode) : null; })();   // VIEWER-FOOTER-25DEC: Tag sits in the button row with the other controls (Halley: everything in the footer, sitewide)\n"
          "  if (ROW) { btn.classList.add('in-row', 'zoom-btn'); label(); ROW.insertBefore(btn, (ROW.querySelector('#v-zg') || {}).nextSibling || ROW.firstChild); }\n"
          "  else { label(); VB.insertBefore(btn, (function (n) { while (n && n.parentNode !== VB) n = n.parentNode; return n; })(BOX)); }")
PB_OLD = "    if (btn.hidden) return;\n    var at = boxAt()"
PB_NEW = "    if (btn.hidden || ROW) return;   // VIEWER-FOOTER-25DEC: in the row, nothing to place\n    var at = boxAt()"
PT_CSS_OLD = "    '#v-tag-btn[hidden]{display:none!important}',"
PT_CSS_NEW = ("    '#v-tag-btn[hidden]{display:none!important}',\n"
              "    '#v-tag-btn.in-row{position:static!important;background:#fff;color:#2a1a2c;border:1px solid #2a1a2c;box-shadow:none;min-height:44px;padding:0 13px;font:600 12px Inter,system-ui,sans-serif}#v-tag-btn.in-row:hover{background:#f4efe4}#v-tag-btn.in-row[aria-pressed=\"true\"]{background:#2a1a2c;color:#fff}#v-tag-btn.in-row[hidden]{display:inline-flex!important;visibility:hidden}',   /* VIEWER-FOOTER-25DEC */")

HL_OLD = "    if (d.pp && d.pp.length && !d.hlx) { if (!d.names) d.names = pdNames({ who: d.pp }); d.hlx = true; if (!d.bx) d.bx = []; }"
HL_NEW = "    if (!d.bx) d.bx = []; d.hlx = !!d.bx.length;   // VIEWER-FOOTER-25DEC (Halley: highlight the names in the image, not the caption): only scans with marked names"
VFC_OLD = "    vfUnmark(cap); if (pd.hl && d.hlx && d.names && d.names.length) vfMark(cap, d.names);"
VFC_NEW = "    vfUnmark(cap);   // VIEWER-FOOTER-25DEC: the caption is never marked; names are marked on the scan itself"

def place_all(s):
    import json, re
    ph = json.loads(re.search(r'const PH = (\[.*?\]);\n', (ROOT / 'storymap.html').read_text(encoding='utf-8')).group(1))
    def n(x): return re.sub(r'\s+', ' ', re.sub(r'\b(Township|Twp\.?)(?![A-Za-z])', '', x)).replace(' ,', ',').strip().lower()
    tab = {}
    for p in ph:
        if p.get('b') and n(p['n']) not in tab: tab[n(p['n'])] = [p['id'], p['b']]
    return re.sub(r'/\*PLACE-ALL\*/\{.*?\}/\*PLACE-ALL-END\*/', lambda m: '/*PLACE-ALL*/' + json.dumps(tab, ensure_ascii=False, separators=(',', ':'), sort_keys=True) + '/*PLACE-ALL-END*/', s, count=1)

def patch(path, pairs, extra=None):
    p = ROOT / path; s = p.read_text(encoding='utf-8'); o = s
    if MARK not in s:
        for a, b in pairs:
            assert s.count(a) == 1, '%s changed near: %s' % (path, a.strip()[:60])
            s = s.replace(a, b)
        if extra: s = extra(s)
    if path == 'discoveries.html': s = place_all(s)
    return p, s, o

def css_in(s):
    i = s.rfind('</style>', 0, s.find('</head>')); return s[:i] + CSS + s[i:]

def main():
    LINK = [(MERGE_OLD, MERGE_NEW), (SUR_OLD, SUR_NEW), (DECL_OLD, DECL_NEW), (SORT_OLD, SORT_NEW)]
    jobs = [patch('discoveries.html', LINK + [(ZG_OLD, ZG_NEW), (SYNC_OLD, SYNC_NEW), (HL_OLD, HL_NEW), (VFC_OLD, VFC_NEW)], css_in),
            patch('tools/stories/story_people.py', LINK),
            patch('photo-tags.js', [(PT_OLD, PT_NEW), (PB_OLD, PB_NEW), (PT_CSS_OLD, PT_CSS_NEW)])]
    ch = [str(p.relative_to(ROOT)) for p, s, o in jobs if s != o]
    if '--check' in sys.argv:
        if ch: print('would change', ', '.join(ch)); sys.exit(1)
        print('up to date'); return
    for p, s, o in jobs:
        if s != o: p.write_text(s, encoding='utf-8')
    print('changed: ' + ', '.join(ch) if ch else 'up to date')
if __name__ == '__main__': main()

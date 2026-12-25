#!/usr/bin/env python3
"""Founder QC leftovers, 25 Dec 2026 (items 23, 24 and handbook issue 16). Same file in all three archives; edits
discoveries.html only. Idempotent; --check exits 1 if anything would change.

1. Close returns to the item on show: after Previous/Next in the viewer, closing it focuses (and scrolls to) that item's
   own tile on the page, for photos, records and Gazette articles alike; the first tile only when nothing else matches.
2. A story picture that fails to load is treated like no picture: the facing page offers "Add a photo".
3. 44 px targets (Design Bible 07 F3 / 09 S3): the viewer's Close/Back, a story's Source button, the find arrows.
"""
import sys, pathlib
MARK = 'VIEWER-RETURN-25DEC'
EDITS = [
("    viewer.list = list; viewer.pos = pos || 0; viewer.c = colour || ''; viewer.back = from || null;",
 "    viewer.list = list; viewer.pos = pos || 0; viewer.c = colour || ''; viewer.back = from || null; viewer.pos0 = viewer.pos;   // VIEWER-RETURN-25DEC"),
("    if (back && back.isConnected) back.focus();",
 """    var cur = viewer.list && viewer.list[viewer.pos];   // VIEWER-RETURN-25DEC: after Previous/Next, go back to the item on show
    if (cur && viewer.pos !== viewer.pos0) {
      var mine = null;
      if (cur._pp != null) mine = document.querySelector('[data-pp="' + cur._pp + '"]');
      if (!mine && cur.f) { var base = String(cur.f).split('/').pop();
        mine = Array.prototype.find.call(document.querySelectorAll('button img, a img'), function (im) { return !im.closest('#viewer') && im.getClientRects().length && String(im.getAttribute('src') || '').split('/').pop() === base; });
        if (mine) mine = mine.closest('button, a'); }
      if (mine && mine.getClientRects().length) back = mine;
    }
    if (back && back.isConnected) { back.focus({ preventScroll: true }); if (back.scrollIntoView) back.scrollIntoView({ block: 'center' }); /* clear of the phone's bottom bar (06 L-vr-a) */ }"""),
("    pd.at = i; try {",
 "    list.forEach(function (d, j) { d._pp = ppGlobal(L[j]); });   // VIEWER-RETURN-25DEC: each article knows its tile\n    pd.at = i; try {"),
]
JS_END = '</body>'
JS = """<script id="viewer-return-25dec">/* VIEWER-RETURN-25DEC: a story picture that fails to load is treated like no picture */
document.addEventListener('error', function (e) {
  var im = e.target; if (!im || im.tagName !== 'IMG' || !im.closest('#bookstage .pic')) return;
  var pic = im.closest('.pic'), btn = im.closest('button.open'); if (btn) { var n = btn.getAttribute('data-view-pic'); btn.hidden = true;
    Array.prototype.forEach.call(pic.querySelectorAll('.ss-enl[data-view-pic="' + n + '"]'), function (b) { b.hidden = true; }); }
  if (pic.querySelector('button.open:not([hidden]) img')) return;
  var who = (pic.closest('.openbook') || document).querySelector('a[href^="wheel.html?person="]'), id = who ? who.getAttribute('href').split('person=')[1] : '';
  pic.className = 'pic blank'; pic.innerHTML = '<p>No picture goes with this story yet.</p><a class="btn" href="share.html?kind=photo' + (id ? '&amp;person=' + id : '') + '">Add a photo</a>';
}, true);
</script>
"""
CSS = """/* VIEWER-RETURN-25DEC: 44 px targets */
#v-close { min-height: 44px; min-width: 44px; }
.openbook .where > .ss-btn { min-height: 44px; min-width: 44px; }
#fr-sur .ff-nav button, .dz-nav button { flex: none; min-width: 44px; min-height: 44px; }
"""
def main():
    p = pathlib.Path(__file__).resolve().parent.parent / 'discoveries.html'; s = p.read_text(encoding='utf-8'); o = s
    if MARK not in s:
        mv_close = "    if (viewer.back && viewer.back.isConnected) viewer.back.focus();"   # the example archive's shorter closeViewer
        if s.count(mv_close) == 1: s = s.replace(mv_close, "    var back = viewer.back;\n    if (back && back.isConnected) back.focus();")
        for a, b in EDITS:
            assert s.count(a) == 1, 'discoveries.html changed near: ' + a.strip()[:60]
            s = s.replace(a, b)
        i = s.rfind('</style>', 0, s.find('</head>')); s = s[:i] + CSS + s[i:]
        j = s.rfind(JS_END); s = s[:j] + JS + s[j:]
    if s != o:
        if '--check' in sys.argv: print('would change discoveries.html'); sys.exit(1)
        p.write_text(s, encoding='utf-8'); print('patched discoveries.html')
    else: print('discoveries.html already up to date')
if __name__ == '__main__': main()

#!/usr/bin/env python3
"""MYST-VIEWER-29DEC (Halley, 29 Dec 2026): the picture viewer inside Family Mysteries gets the same row of buttons as every
other viewer (ff-viewer2.js, BAR-29DEC): Read the text, Highlight, Source, People or Tag, zoom in steps, flag. Always there,
dimmed when a picture has nothing to show. The flag opens this question's own "Something wrong here?" form, as before.
Same file in all three archives; edits mysteries-page.js. Run before viewer_round2_26dec.py (which loads ff-viewer2.js on
mysteries.html) and version_tags.py. Idempotent; --check exits 1 if anything would change.
"""
import pathlib, sys
F = pathlib.Path(__file__).resolve().parent.parent / 'mysteries-page.js'
MARK = 'MYST-VIEWER-29DEC'
PAIRS = [
 ("""    '<div class="vbar"><p id="v-caption"></p>' +
""", """    '<div class="vbar"><p id="v-caption"></p><div class="vbtns">' +   // MYST-VIEWER-29DEC: the shared row (ff-viewer2.js)
    '<button type="button" class="zoom-btn" id="v-read-btn" aria-expanded="false" hidden><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 6v13M12 6C9.500 4.300 6.500 4.300 4 5.500v13c2.500-1.200 5.500-1.200 8 .5M12 6c2.500-1.700 5.500-1.700 8-.5v13c-2.500-1.200-5.500-1.200-8 .5"/></svg><span> Read the text</span></button>' +
"""),
 ("""class="zoom-btn" id="v-wrong-btn"><svg""", """class="zoom-btn ff2-flag" id="v-wrong-btn" title="Something wrong here?"><svg"""),
 ("""<span> Something wrong here?</span></button>'""", """<span class="my-sr">Something wrong here?</span></button>'"""),
 ("""class="zoom-btn" id="v-zoom-btn"><svg""", """class="zoom-btn" id="v-zoom-btn" data-zoom-for="v-img"><svg"""),
 ("""<span> Zoom in</span></button></div>' +
""", """<span> Zoom in</span></button></div></div>' +
"""),
 ("""    var img = $('#v-img'), box = img.parentNode;
    img.classList.toggle('is-zoomed', on);
""", """    var img = $('#v-img'), box = img.parentNode;
    if (window.FFViewer2) { FFViewer2.level('v-img', on ? 1 : 0); requestAnimationFrame(placeMarks); return; }   // zoom in steps, as in every viewer
    img.classList.toggle('is-zoomed', on);
"""),
 ("""    if (on && ev && ev.target === img) { var r = img.getBoundingClientRect(); fx = (ev.clientX - r.left) / r.width; fy = (ev.clientY - r.top) / r.height; }
    setZoom(on);
""", """    if (window.FFViewer2) { FFViewer2.step('v-img', ev); return; }
    if (on && ev && ev.target === img) { var r = img.getBoundingClientRect(); fx = (ev.clientX - r.left) / r.width; fy = (ev.clientY - r.top) / r.height; }
    setZoom(on);
"""),
 ("""  function hlButton() { var b = $('#v-hl-btn');""", """  function textOf(d) { var T = window.FF_PAPER_TEXT || {}, f = String(d && d.f || ''); return isTile() ? [] : (T.texts || {})[f.slice(f.lastIndexOf('/') + 1).split('?')[0]] || []; }
  function hlButton() { $('#v-read-btn').hidden = !textOf(V.list[V.pos]).length; var b = $('#v-hl-btn');"""),
 ("""    if (V.open === 'src') h = """, """    if (V.open === 'read') h = '<h4>The text</h4>' + textOf(d).map(function (t) { return '<p>' + esc(t) + '</p>'; }).join('');
    if (V.open === 'src') h = """),
 ("""    ['src', 'ppl'].forEach(function (j) { $('#v-' + j + '-btn').setAttribute('aria-expanded', String(V.open === j)); });""",
  """    ['read', 'src', 'ppl'].forEach(function (j) { $('#v-' + j + '-btn').setAttribute('aria-expanded', String(V.open === j)); });"""),
 ("""    ['src', 'ppl'].forEach(function (j) { $('#v-' + j + '-btn').setAttribute('aria-expanded', 'false'); });""",
  """    ['read', 'src', 'ppl'].forEach(function (j) { $('#v-' + j + '-btn').setAttribute('aria-expanded', 'false'); });"""),
 ("""  $('#v-src-btn').addEventListener('click', function () { showPanel('src'); });
""", """  if (window.ResizeObserver) new ResizeObserver(function () { if (!vEl.hidden) placeMarks(); }).observe($('#v-img'));   // marks follow the zoom steps
  $('#v-read-btn').addEventListener('click', function () { showPanel('read'); });
  $('#v-src-btn').addEventListener('click', function () { showPanel('src'); });
"""),
 ("""    var d = b.closest('details.my'); if (!d) return;
    var data = qdata(d);""", """    var d = b.closest('details.my') || (b.closest('#my-stage') && curD()); if (!d) return;   // the open question's card is a copy outside the list, and its records did nothing
    var data = qdata(d);"""),
]
s = o = F.read_text(encoding='utf-8')
if MARK not in s:
    for a, b in PAIRS:
        assert s.count(a) == 1, 'mysteries-page.js changed near: ' + a.strip()[:70]
        s = s.replace(a, b)
if '--check' in sys.argv:
    print('would change' if s != o else 'up to date'); sys.exit(1 if s != o else 0)
if s != o: F.write_text(s, encoding='utf-8')
print('changed' if s != o else 'up to date')

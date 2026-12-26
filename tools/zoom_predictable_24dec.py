#!/usr/bin/env python3
"""Founder QC item 24 (predictable zoom) and item 23 (stories without pictures), 24 Dec 2026.
Same file in all three archives; edits discoveries.html only. Idempotent; --check exits 1 if anything would change.

Item 24, the one picture viewer used by Stories, Photos, Records and the Gazette:
- Zoom in, Zoom out and Fit to window are three labelled buttons that always sit in the same corner of the picture,
  like the Wheel and Map. Their labels never change; a button that can't act is dimmed, not moved or removed.
- Zoom steps: fit, then three steps larger. Zoom in and out keep the middle of the view in place. A tap on the picture
  zooms in one step at that point (at the largest step it fits again). Two-finger pinch steps in and out; dragging or
  scrolling pans. Navigation (Previous, Next) stays separate from zoom.
- The old Zoom in / Fit to window toggle in the button row is kept only for typed articles ("Bigger text"); for pictures
  its slot stays empty, so the other buttons do not move.
- In an open story, each picture has a visible "Enlarge photo" button; tapping the picture does the same.
- While the viewer is open over a story book, the book is set inert, so screen readers meet one dialog; closing the
  viewer gives the book back.
Item 23: a story whose picture list is empty now gets the same facing page as a story with no pictures, with
"Add a photo" (share page, photo, with the story's first person chosen).
"""
import sys, pathlib

MARK = '/* ZOOM-PREDICTABLE-24DEC */'

OLD_ZOOM = """  function setZoom(on) {
    var img = document.getElementById('v-img'), box = img.parentNode;
    img.classList.toggle('is-zoomed', on);
    box.style.alignItems = on ? 'flex-start' : ''; box.style.justifyContent = on ? 'flex-start' : '';
    if (!on) { box.scrollTop = 0; box.scrollLeft = 0; }
    document.getElementById('v-zoom-btn').lastChild.textContent = on ? ' Fit to window' : ' Zoom in';
  }
  function toggleZoom(ev) {
    var img = document.getElementById('v-img'), on = !img.classList.contains('is-zoomed'), fx = .5, fy = .5;
    if (on && ev && ev.target === img) { var r = img.getBoundingClientRect(); fx = (ev.clientX - r.left) / r.width; fy = (ev.clientY - r.top) / r.height; }
    setZoom(on);
    if (on) requestAnimationFrame(function () { var box = img.parentNode; box.scrollLeft = img.offsetWidth * fx - box.clientWidth / 2; box.scrollTop = img.offsetHeight * fy - box.clientHeight / 2; });
  }
"""
NEW_ZOOM = """  """ + MARK + """
  // Founder QC item 24: fit (0) and three steps larger. Labels never change; the zoom group stays in one corner.
  var ZSTEP = [0, 125, 150, 200, 300];   /* VIEWER2-26DEC: smaller steps */
  function zLevel() { return +(document.getElementById('v-img').getAttribute('data-z') || 0); }
  function setZoom(on, fx, fy) {
    var img = document.getElementById('v-img'), box = img.parentNode, was = zLevel();
    var z = on === true ? 1 : !on ? 0 : Math.max(0, Math.min(ZSTEP.length - 1, +on));
    if (fx == null) {   // keep the middle of the view where it is
      fx = was && img.offsetWidth ? (box.scrollLeft + box.clientWidth / 2) / img.offsetWidth : .5;
      fy = was && img.offsetHeight ? (box.scrollTop + box.clientHeight / 2) / img.offsetHeight : .5;
    }
    img.setAttribute('data-z', String(z));
    img.classList.toggle('is-zoomed', z > 0);
    img.style.width = z ? ZSTEP[z] + '%' : '';
    box.style.alignItems = z ? 'flex-start' : ''; box.style.justifyContent = z ? 'flex-start' : '';
    if (!z) { box.scrollTop = 0; box.scrollLeft = 0; }
    else requestAnimationFrame(function () { box.scrollLeft = img.offsetWidth * fx - box.clientWidth / 2; box.scrollTop = img.offsetHeight * fy - box.clientHeight / 2; });
    zSync();
  }
  function zSync() {
    var z = zLevel(), g = document.getElementById('v-zg'); if (!g) return;
    var img = document.getElementById('v-img'), off = img.hidden, box = img.parentNode;
    g.hidden = off;
    if (!off) { g.style.left = (box.offsetLeft + 8) + 'px'; g.style.top = (box.offsetTop + 8) + 'px';
      var pv = document.getElementById('v-prev');   // a short picture box: keep the row clear of Previous's column
      if (pv && pv.offsetParent) { var a = pv.getBoundingClientRect(), r = g.getBoundingClientRect();
        if (!(a.right <= r.left || a.left >= r.right || a.bottom <= r.top || a.top >= r.bottom)) g.style.left = (parseFloat(g.style.left) + a.right - r.left + 8) + 'px'; } }   // 06 F-zp-b: top corner of the picture, clear of Previous, Next and the button row
    document.getElementById('v-zin').disabled = off || z >= ZSTEP.length - 1;
    document.getElementById('v-zout').disabled = off || z <= 0;
    document.getElementById('v-zfit').disabled = off || z <= 0; var zf = document.getElementById('v-zfit'); zf.firstChild.nodeValue = z ? ZSTEP[z] + '%' : 'Fit'; zf.setAttribute('aria-label', z ? 'Zoomed to ' + ZSTEP[z] + '%. Back to fit' : 'Fit to window');   /* VIEWER2-26DEC */
  }
  function toggleZoom(ev) {
    var img = document.getElementById('v-img'), z = zLevel(), fx = null, fy = null;
    if (ev && ev.target === img) { var r = img.getBoundingClientRect(); fx = (ev.clientX - r.left) / r.width; fy = (ev.clientY - r.top) / r.height; }
    setZoom(z >= ZSTEP.length - 1 ? 0 : z + 1, fx, fy);
  }
  (function zGroup() {
    var img = document.getElementById('v-img'), box = img.parentNode, host = box.parentNode;
    if (getComputedStyle(host).position === 'static') host.style.position = 'relative';
    var g = document.createElement('div'); g.id = 'v-zg'; g.setAttribute('role', 'group'); g.setAttribute('aria-label', 'Zoom');
    g.innerHTML = '<button type="button" id="v-zin"><span aria-hidden="true">+</span><b class="zl"> Zoom in</b></button>' +
      '<button type="button" id="v-zout"><span aria-hidden="true">\\u2212</span><b class="zl"> Zoom out</b></button>' +
      '<button type="button" id="v-zfit">Fit<b class="zl"> to window</b></button>';
    host.appendChild(g);
    window.addEventListener('resize', zSync);
    document.getElementById('v-zin').addEventListener('click', function (e) { e.stopPropagation(); setZoom(zLevel() + 1); });
    document.getElementById('v-zout').addEventListener('click', function (e) { e.stopPropagation(); setZoom(zLevel() - 1); });
    document.getElementById('v-zfit').addEventListener('click', function (e) { e.stopPropagation(); setZoom(0); });
    var p0 = 0;   // two-finger pinch steps the zoom; one finger pans (the box scrolls)
    function dist(t) { return Math.hypot(t[0].clientX - t[1].clientX, t[0].clientY - t[1].clientY); }
    box.addEventListener('touchstart', function (e) { if (e.touches.length === 2) p0 = dist(e.touches); }, { passive: true });
    box.addEventListener('touchmove', function (e) {
      if (e.touches.length !== 2 || !p0) return; e.preventDefault();
      var r = dist(e.touches) / p0;
      if (r > 1.3) { setZoom(zLevel() + 1); p0 = dist(e.touches); } else if (r < .77) { setZoom(zLevel() - 1); p0 = dist(e.touches); }
    }, { passive: false });
    box.addEventListener('touchend', function (e) { if (e.touches.length < 2) p0 = 0; });
  })();
"""

OLD_OPEN = """  function openViewer(list, pos, colour, from) {
    viewer.list = list; viewer.pos = pos || 0; viewer.c = colour || ''; viewer.back = from || null;"""
NEW_OPEN = """  function openViewer(list, pos, colour, from) {
    var bs0 = document.getElementById('bookstage'); if (bs0 && bs0.innerHTML) bs0.inert = true;   // item 24: one dialog at a time
    viewer.list = list; viewer.pos = pos || 0; viewer.c = colour || ''; viewer.back = from || null;"""
OLD_CLOSE = """  function closeViewer() {
    document.getElementById('viewer').hidden = true; document.body.style.overflow = '';"""
NEW_CLOSE = """  function closeViewer() {
    document.getElementById('viewer').hidden = true; document.body.style.overflow = '';
    var bs1 = document.getElementById('bookstage'); if (bs1) bs1.inert = false;"""

OLD_PIC = """      (x.f ? '<div class="pic">' + x.f.map(function (f, n) { return '<button type="button" class="open" data-view-pic="' + n + '" aria-label="' + esc('Open in the viewer: ' + f.t) + '"><img alt="' + esc(f.t) + '" src="' + src(f.f) + '"></button>'; }).join('') +"""
NEW_PIC = """      (x.f && x.f.length ? '<div class="pic">' + x.f.map(function (f, n) { return '<button type="button" class="open" data-view-pic="' + n + '" aria-label="' + esc('Enlarge photo: ' + f.t) + '"><img alt="' + esc(f.t) + '" src="' + src(f.f) + '"></button><button type="button" class="ss-enl" data-view-pic="' + n + '" aria-label="' + esc('Enlarge photo: ' + f.t) + '"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 9V4h5M20 9V4h-5M4 15v5h5M20 15v5h-5"/></svg>Enlarge photo</button>'; }).join('') +"""
OLD_BLANK = """<p>No picture goes with this story yet.</p><a class="btn" href="share.html">Share a photo or document</a></div>');"""
NEW_BLANK = """<p>No picture goes with this story yet.</p><a class="btn" href="share.html?kind=photo' + ((x.who || []).filter(function (id) { return SP_BY[id]; })[0] ? '&amp;person=' + encodeURIComponent((x.who || []).filter(function (id) { return SP_BY[id]; })[0]) : '') + '">Add a photo</a></div>');"""

OLD_SHOW = """    setZoom(false);
    document.getElementById('v-img').src = fileSrc(d.f); document.getElementById('v-img').alt = d.t;"""
NEW_SHOW = """    setZoom(false);
    document.getElementById('v-img').src = fileSrc(d.f); document.getElementById('v-img').alt = d.t;
    document.getElementById('v-zoom-btn').hidden = true;   // item 24: pictures use the zoom group; the row slot stays (typed articles show Bigger text there)
    setTimeout(zSync, 0);"""

CSS_AT = '</style>'
CSS = MARK + """
#v-zg { position: absolute; left: 10px; top: 10px; z-index: 3; display: flex; flex-direction: row; background: #fffdf8; border: 1px solid #d9d0bf; border-radius: 10px; box-shadow: 0 2px 8px rgba(29,27,25,.18); overflow: hidden; }
#v-zg[hidden] { display: none !important; }
#v-zg button { min-height: 44px; min-width: 44px; padding: 0 12px; border: 0; border-left: 1px solid #e4dccf; background: transparent; color: #1d1b19; font: 600 14px/1 Inter, system-ui, sans-serif; display: flex; align-items: center; justify-content: center; gap: 6px; cursor: pointer; white-space: nowrap; }
#v-zg button:first-child { border-left: 0; }
#v-zg b { font-weight: inherit; }
#v-zg button span { display: inline-block; width: 1em; text-align: center; font-size: 17px; }
#v-zg button:hover:not(:disabled) { background: #f4efe4; }
#v-zg button:focus-visible { outline: 3px solid #351f38; outline-offset: -3px; }
#v-zg button:disabled { color: #8a8290; cursor: default; }
#v-img.is-zoomed { flex: none !important; max-width: none !important; max-height: none !important; }
@media (max-width: 640px), (max-height: 480px) { #v-zg { left: 6px; top: 6px; } #v-zg button { padding: 0 10px; font-size: 13px; } #v-zg .zl { position: absolute; width: 1px; height: 1px; overflow: hidden; clip: rect(0 0 0 0); white-space: nowrap; } }
.openbook .pic .ss-enl { display: inline-flex; align-items: center; gap: 6px; margin: 8px auto 0; min-height: 40px; padding: 0 14px; border: 1px solid #1d1b19; border-radius: 999px; background: #fffdf8; color: #1d1b19; font: 600 13px/1 Inter, system-ui, sans-serif; cursor: pointer; }
.openbook .pic .ss-enl svg { width: 15px; height: 15px; fill: none; stroke: currentColor; stroke-width: 2.2; stroke-linecap: round; stroke-linejoin: round; }
.openbook .pic .ss-enl:focus-visible { outline: 3px solid #351f38; outline-offset: 2px; }
.openbook .pic { text-align: center; }
"""


OLD_NPZ = "    var zb = document.getElementById('v-zoom-btn'); zb.hidden = false; zb.disabled = false;"
NEW_NPZ = "    var zb = document.getElementById('v-zoom-btn'); zb.hidden = false; zb.disabled = !d.art; zb.style.visibility = d.art ? '' : 'hidden';   // item 24: scans use the zoom group; the slot keeps its place"


def patch(root):
    p = root / 'discoveries.html'; s = p.read_text(encoding='utf-8'); o = s
    if MARK not in s:
        for a, b in ((OLD_ZOOM, NEW_ZOOM), (OLD_OPEN, NEW_OPEN), (OLD_CLOSE, NEW_CLOSE), (OLD_PIC, NEW_PIC), (OLD_BLANK, NEW_BLANK), (OLD_SHOW, NEW_SHOW), (OLD_NPZ, NEW_NPZ)):
            assert s.count(a) == 1, 'discoveries.html changed near: ' + a.strip()[:60]
            s = s.replace(a, b)
        i = s.rfind(CSS_AT, 0, s.find('</head>'))
        s = s[:i] + CSS + s[i:]
    if s != o:
        if '--check' in sys.argv: print('would change discoveries.html'); sys.exit(1)
        p.write_text(s, encoding='utf-8'); print('patched discoveries.html')
    else:
        print('discoveries.html already up to date')


if __name__ == '__main__':
    patch(pathlib.Path(__file__).resolve().parent.parent)

#!/usr/bin/env python3
"""VIEWER-STEADY-25DEC: the Collection viewer keeps still, and one photo shows once.

Halley, 25 Dec 2026, looking through Collection:
  "right hand navigation jumped way up when i was going through the collection."
  "do we need both of these in collections? maybe we show one photo and link to the other one like it."
  "these should be consecutive as much as possible"
  "how do we better signify that you can scroll down for 'back then'"

1. Read the text, Source and People open their panel OVER the picture, so the picture box keeps
   its size and the button row under it never moves (her fixed-controls rule, 13 Dec).
2. A restored copy is not a second item: album-records-data.js keeps the original (the evidence)
   and gives it "alt", the restored copy. The viewer shows the original with a link
   "See the restored copy" (and back, "See the original"). A pair is: same people, and the
   copy's title is the original's title + ", restored copy". A copy cut from a larger photo is a
   crop and never shows (tools/crop_rule_25dec.py), so it has no link.
3. When the caption box holds more than it shows (People in this photo, Back then), a small
   "More" button sits at its bottom edge and scrolls it; it goes once the end is in view.

Run after tools/album_records_13dec.py and the other album tools, before crop_rule, linker,
version_tags and secret_share pages. --check fails if a page or the data is out of date.
"""
import json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAGE = os.path.join(ROOT, 'discoveries.html')
DATA = os.path.join(ROOT, 'album-records-data.js')
MARK = 'VIEWER-STEADY-25DEC'
SUFFIX = ', restored copy'

AR_OLD = "function arView(x) { return { f: x.f, k: x.k, "
AR_NEW = "function arView(x) { return { alt: x.alt, f: x.f, k: x.k, "   # VIEWER-STEADY-25DEC

BLOCK = r'''<style id="viewer-steady-25dec">/* VIEWER-STEADY-25DEC (tools/viewer_steady_25dec.py): panels open over the picture, so the row never moves */
#viewer:not(.np) .vbox { position: relative; }
#viewer:not(.np) #v-tx.vs-over { position: absolute; left: 0; right: 0; z-index: 4; max-height: none; margin: 0; border-top: 0; border-bottom: 1px solid #e4dccf; overflow: auto; overscroll-behavior: contain; box-shadow: 0 6px 16px rgba(29,27,25,.12); }
#viewer .vbar { position: relative; }
#viewer .v-more { position: absolute; z-index: 5; display: inline-flex; align-items: center; gap: 4px; min-height: 36px; padding: 0 13px; border: 1px solid #2a1a2c; border-radius: 999px; background: #fffdf8; color: #2a1a2c; font: 600 12.5px/1 Inter, system-ui, sans-serif; cursor: pointer; box-shadow: 0 2px 6px rgba(29,27,25,.14); }
#viewer .v-more[hidden] { display: none; }
#viewer .v-more:hover { background: #f4efe4; }
#viewer .v-more:focus-visible { outline: 3px solid #351f38; outline-offset: 2px; }
#viewer .v-more span { font-size: 14px; }
#v-caption .pc-alt { display: block; margin: 4px 0 0; }
#v-caption .pc-alt a { font-weight: 600; color: inherit; text-decoration: underline; text-decoration-thickness: 1.5px; text-underline-offset: 2px; }
</style>
<script id="viewer-steady-25dec-js">/* VIEWER-STEADY-25DEC: see the style above */
(function () {
  var V = document.getElementById('viewer'); if (!V) return;
  var tx = document.getElementById('v-tx'), cap = document.getElementById('v-caption'), img = document.getElementById('v-img');
  var frame = V.querySelector('.viewer-frame') || V.querySelector('.vbox > .zoom-box'), bar = V.querySelector('.vbar'), title = document.getElementById('v-title');
  if (!tx || !cap || !frame || !bar) return;
  var calm = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  /* 1. a panel lies over the picture box, the same size as it */
  function place() {
    var over = !V.classList.contains('np') && !tx.hidden;
    tx.classList.toggle('vs-over', over);
    if (over) { tx.style.top = frame.offsetTop + 'px'; tx.style.height = frame.offsetHeight + 'px'; }
    else { tx.style.top = ''; tx.style.height = ''; }
  }
  new MutationObserver(place).observe(V, { attributes: true, attributeFilter: ['class'] });
  /* 2. one photo, a link to its restored copy */
  var alt = { on: false, d: null };
  function item() {
    var t = (title.textContent || '').trim(), A = window.FF_ALBUM || [];
    if (alt.d && (alt.d.t === t || alt.d.t + ', restored copy' === t)) return alt.d;
    for (var i = 0; i < A.length; i++) if (A[i].alt && A[i].t === t) return A[i];
    return null;
  }
  function base(f) { return String(f || '').split('/').pop(); }
  function link() {
    var d = item(), have = cap.querySelector('.pc-alt');
    if (!d) { if (have) have.remove(); alt.d = null; alt.on = false; return; }
    if (alt.d !== d) { alt.d = d; alt.on = false; }
    var words = alt.on ? 'See the original' : 'See the restored copy';
    if (have && have.textContent === words) return;
    if (have) have.remove();
    var s = document.createElement('span'); s.className = 'pc-alt';
    var a = document.createElement('a'); a.href = '#'; a.textContent = words; a.setAttribute('role', 'button');
    a.addEventListener('click', function (e) { e.preventDefault(); swap(); });
    s.appendChild(a);
    var who = cap.querySelector('.pc-who, .pc-back, .pc-see');
    cap.insertBefore(s, who || null);
  }
  function swap() {
    var d = alt.d; if (!d) return;
    alt.on = !alt.on;
    var f = alt.on ? d.alt.f : d.f, src = img.getAttribute('src') || '';
    img.src = src.replace(base(src), base(f));
    title.textContent = alt.on ? d.t + ', restored copy' : d.t;
    img.alt = title.textContent;
    link();
    var a = cap.querySelector('.pc-alt a'); if (a) a.focus();
  }
  /* 3. "More" at the foot of any box that holds more than it shows: the caption (People in this
     photo, Back then, any details) and an open Read the text / Source / People panel */
  function makeCue(box, host, label) {
    var b = document.createElement('button'); b.type = 'button'; b.className = 'v-more'; b.hidden = true;
    b.innerHTML = 'More <span aria-hidden="true">\u2193</span>'; b.setAttribute('aria-label', label);
    b.addEventListener('click', function () { box.scrollBy({ top: Math.max(40, box.clientHeight - 32), behavior: calm ? 'auto' : 'smooth' }); });
    host.appendChild(b);
    function upd() {
      var left = box.scrollHeight - box.clientHeight - box.scrollTop;
      var show = !V.hidden && !box.hidden && box.clientHeight > 0 && left > 6;
      b.hidden = !show; if (!show) return;
      b.style.top = (box.offsetTop + box.offsetHeight - b.offsetHeight - 8) + 'px';
      b.style.left = (box.offsetLeft + box.offsetWidth - b.offsetWidth - 16) + 'px';
    }
    box.addEventListener('scroll', upd, { passive: true });
    return upd;
  }
  var capCue = makeCue(cap, bar, 'Show more about this item'), txCue = makeCue(tx, tx.parentNode, 'Show more of this panel');
  function cue() { capCue(); txCue(); }
  var busy = false;
  function all() { if (busy) return; busy = true; try { link(); place(); cue(); } finally { busy = false; } }
  new MutationObserver(function () { setTimeout(all, 0); }).observe(cap, { childList: true, subtree: true, characterData: true });
  new MutationObserver(function () { setTimeout(all, 0); }).observe(title, { childList: true, characterData: true, subtree: true });
  new MutationObserver(function () { setTimeout(all, 60); }).observe(V, { attributes: true, attributeFilter: ['hidden'] });
  new MutationObserver(function () { setTimeout(all, 0); }).observe(tx, { childList: true, subtree: true, attributes: true, attributeFilter: ['hidden'] });
  window.addEventListener('resize', all);
})();
</script>
<!-- /VIEWER-STEADY-25DEC -->
'''


def crops():
    # a copy cut from a larger photo is a crop: it shows only as a profile picture (crop rule)
    out = set()
    for name in ('crop-rule.json', 'photo-crops.json'):
        fp = os.path.join(ROOT, 'tools', name)
        if os.path.exists(fp):
            try:
                j = json.load(open(fp, encoding='utf-8'))
            except ValueError:
                continue
            keys = j.get('crops', j) if isinstance(j, dict) else {}
            out.update(os.path.basename(k) for k in (keys if isinstance(keys, (dict, list)) else []))
    return out


def pair_album(js):
    cut = crops()
    m = re.search(r'window\.FF_ALBUM = (\[.*?\]);\n', js, re.S)
    if not m:
        return js, 0
    album = json.loads(m.group(1))
    by_t = {}
    for x in album:
        by_t.setdefault(x.get('t'), []).append(x)
    drop, n = set(), 0
    for i, x in enumerate(album):
        t = x.get('t') or ''
        if not t.endswith(SUFFIX) or os.path.basename(x.get('f', '')) in cut:
            continue
        ids = sorted(q[1] for q in x.get('pp', []) if len(q) > 1)
        for o in by_t.get(t[:-len(SUFFIX)], []):
            if sorted(q[1] for q in o.get('pp', []) if len(q) > 1) == ids:
                o['alt'] = {'f': x['f'], 'th': x.get('th', '')}
                drop.add(i); n += 1
                break
    if not n:
        return js, 0
    album = [x for i, x in enumerate(album) if i not in drop]
    out = 'window.FF_ALBUM = ' + json.dumps(album, ensure_ascii=False, separators=(',', ':')) + ';\n'
    return js[:m.start()] + out + js[m.end():], n


def build():
    page = open(PAGE, encoding='utf-8').read()
    new = page
    if AR_OLD in new and AR_NEW not in new:
        new = new.replace(AR_OLD, AR_NEW, 1)
    new, k = re.subn(r'<style id="viewer-steady-25dec">.*?<!-- /VIEWER-STEADY-25DEC -->\n', lambda m: BLOCK, new, flags=re.S)   # in place: other tools' end-of-page blocks keep their order
    if not k:
        new = new.replace('</body>', BLOCK + '</body>', 1)
    data = open(DATA, encoding='utf-8').read() if os.path.exists(DATA) else ''
    ndata, n = pair_album(data) if data else (data, 0)
    return page, new, data, ndata, n


def main():
    page, new, data, ndata, n = build()
    if AR_NEW not in new:
        print('viewer_steady: arView not found'); sys.exit(1)
    if '--check' in sys.argv:
        bad = []
        if new != page: bad.append('discoveries.html')
        if ndata != data: bad.append('album-records-data.js (%d restored copies still separate)' % n)
        if bad:
            print('viewer_steady: out of date: ' + ', '.join(bad)); sys.exit(1)
        print('viewer_steady: up to date'); return
    if new != page: open(PAGE, 'w', encoding='utf-8').write(new)
    if ndata != data: open(DATA, 'w', encoding='utf-8').write(ndata)
    print('viewer_steady: page %s, %d restored copies joined to their originals' % ('updated' if new != page else 'unchanged', n))


if __name__ == '__main__':
    main()

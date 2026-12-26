#!/usr/bin/env python3
"""A place link keeps the reader's family (Halley, 25 Dec 2026: "Keep the reader's branch and place in the experience").

A place link (storymap.html?place=X&branch=Y) carries one fixed family, so opening a town from Gibson could turn the
whole site to Lunsford. On arrival StoryMap now
  1. stays with the reader's own family when that place is on its map;
  2. otherwise shows the place on the family that has it for this visit only: the reader's choice comes back when they
     leave the page, unless they picked another family while there.
Same block in every archive; the place list is read from the page's own PH. Rerun after story_people.py or place_links.
    python3 tools/place_visit_25dec.py [--check]
"""
import json, re, sys
P = 'storymap.html'
s = open(P, encoding='utf-8').read()
A, Z = '<script id="place-visit-25dec">', '</script><!-- PLACE-VISIT-END -->\n'
m = re.search(r'const PH = (\[\{"id".*?\}\]);', s) or re.search(r'const PH = (\[.*?\]);\n', s, re.S)
PH = json.loads(m.group(1))
br = {p['id']: (p.get('br') or [p['b']]) for p in PH}
js = A + """
/* tools/place_visit_25dec.py: a place link keeps the reader's family */
(function () {
  var BR = %s;
  var q = new URLSearchParams(location.search), id = q.get('place'), to = q.get('branch');
  if (!id || !to || !BR[id]) return;
  var base = location.pathname.replace(/[^/]*$/, ''), key = 'ff-explore:' + base, visit = 'ff-visit:' + key, S = null, had = {};
  try {
    had.v = sessionStorage.getItem(visit); had.l = localStorage.getItem(key);
    S = JSON.parse(had.v || had.l || 'null') || {};
  } catch (e) { return; }
  var mine = Array.isArray(S.cmp) ? S.cmp.map(function (k) { return String(k).split('|')[0]; }) : S.b ? [S.b] : [];
  var here = mine.filter(function (b) { return BR[id].indexOf(b) >= 0; })[0];
  if (here && here !== to) { q.set('branch', here); to = here; try { history.replaceState(history.state, '', location.pathname + '?' + q + location.hash); } catch (e) {} }
  if (mine.length === 1 && mine[0] === to) return;   // already the reader's family
  addEventListener('pagehide', function () {
    try {
      var now = JSON.parse(sessionStorage.getItem(visit) || localStorage.getItem(key) || 'null') || {};
      if (now.b !== to || now.l || now.p || now.cmp) return;   // the reader chose something else here: keep that
      if (had.v !== null) sessionStorage.setItem(visit, had.v); else if (had.l !== null) localStorage.setItem(key, had.l); else localStorage.removeItem(key);
    } catch (e) {}
  });
})();
""" % json.dumps(br, separators=(',', ':'), sort_keys=True) + Z
t = re.sub(re.escape(A) + r'.*?' + re.escape(Z), '', s, flags=re.S)
i = t.index('<!-- EXPLORE-NAV-14DEC'); i = t.rfind('\n', 0, i) + 1
t = t[:i] + js + t[i:]
if '--check' in sys.argv: print('up to date' if t == s else 'would change'); sys.exit(t != s)
if t != s: open(P, 'w', encoding='utf-8').write(t)
print('storymap.html', 'updated' if t != s else 'already up to date', len(br), 'places')

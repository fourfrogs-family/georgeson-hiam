#!/usr/bin/env python3
"""Journey maps on engine v1.5.0 (founder feedback 13 Dec 2026). Same tool in every archive; idempotent.

    python3 -I tools/journey_maps_v15.py [--check]

  - across.html: each crossing gives ways {land, sea} and the engine picks the vehicle for each stretch from the land
    shape (no more train across the Atlantic); the card's top line comes from the engine (place-name rule);
    base.ll turns on the shared map detail (rivers, period borders, region names).
  - every page with a journey map loads /assets/engine/v1.5.0/map-detail.js just before journeys.js.
  - picked family lines that leave a map empty now say so on the map, with a button to show all lines.
Run tools/historic_routes.py afterwards (archives that have it): it rebuilds the historic maps from across.html.
Then pin the engine: python3 -I <brand>/tools/engine/pin_engine.py . v1.5.0
"""
import re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
check = '--check' in sys.argv
changed = []


def sub1(s, old, new, name):
    if new in s:
        return s
    if s.count(old) != 1:
        sys.exit('%s: expected one match, found %d' % (name, s.count(old)))
    return s.replace(old, new)


NONE_OLD = """    var st = document.getElementById('fstatus'); if (st && window.FFLines && FFLines.active().length && /^Showing 0 /.test(st.textContent)) st.textContent = 'No %s on the lines picked'; }   // 06 I-59a"""
NONE_NEW = """    var st = document.getElementById('fstatus'), none = !!(st && window.FFLines && FFLines.active().length && /^Showing 0 /.test(st.textContent));
    if (none) st.textContent = 'No %s on the lines picked';   // 06 I-59a
    // the same words on the map itself, with a way back (founder, 13 Dec 2026: an empty map looked broken)
    var box = document.querySelector('.j-mapbox'), note = document.getElementById('j-none');
    if (none && box && !note) {
      note = document.createElement('p'); note.id = 'j-none'; note.className = 'j-none';
      note.style.cssText = 'position:absolute;left:50%%;top:50%%;transform:translate(-50%%,-50%%);margin:0;max-width:86%%;padding:10px 16px;border-radius:14px;background:#f8f5ee;color:#351f38;font:600 15px/1.4 Inter,system-ui,sans-serif;text-align:center;box-shadow:0 2px 8px rgba(0,0,0,.25);z-index:2';
      note.innerHTML = 'None of these %s are on the family lines you picked. <button type="button" style="margin-left:6px;font:inherit;min-height:44px;padding:0 14px;border-radius:999px;border:2px solid #351f38;background:#cad942;color:#351f38;cursor:pointer">Show all lines</button>';
      note.querySelector('button').addEventListener('click', function () { var c = document.querySelector('#ff-lines .fl-clear'); if (c) c.click(); });
      box.appendChild(note);
    } else if (!none && note) note.remove(); }   // 06 I-59a"""

for path in sorted(ROOT.glob('*.html')):
    s = t = path.read_text(encoding='utf-8')
    if '/journeys.js"' not in s:
        continue
    # map detail data, just before the engine
    s = re.sub(r'(<script src="/assets/engine/(v[0-9.]+)/journeys\.js"></script>)',
               lambda m: m.group(1) if 'map-detail.js' in s else '<script src="/assets/engine/%s/map-detail.js"></script>\n%s' % (m.group(2), m.group(1)), s, count=1)
    # the place-name rule for the cards' top lines (06 F-md-b); the place-names PR may add the same tag: one is kept
    if 'place-names.js' not in s:
        s = re.sub(r'(<script src="/assets/engine/(v[0-9.]+)/map-detail\.js"></script>)',
                   lambda m: '<script src="/assets/engine/%s/place-names.js"></script>\n%s' % (m.group(2), m.group(1)), s, count=1)
    # an empty engine file from a cache (Cloudflare served 0-byte journeys.js on 13 Dec 2026) is asked for once more,
    # past the cache; same for journeys.css (C7 agreed)
    GUARD = ('<script>/* engine guard (13 Dec 2026): a 0-byte cached copy is fetched once more past the cache */'
             '(function(){var v=(document.querySelector(\'script[src*="/journeys.js"]\')||{}).src||"";'
             'if(!window.JM&&v){var s=document.createElement("script");s.src=v.split("?")[0]+"?r="+Date.now();document.body.appendChild(s);}'
             'var m=document.querySelector(".jmap"),c=document.querySelector(\'link[href*="/journeys.css"]\');'
             'if(m&&c&&!getComputedStyle(m).getPropertyValue("--purple")){var l=document.createElement("link");l.rel="stylesheet";l.href=c.href.split("?")[0]+"?r="+Date.now();document.head.appendChild(l);}})();</script>')
    if 'engine guard (13 Dec 2026)' not in s:
        s = re.sub(r'(<script src="/assets/engine/v[0-9.]+/journeys\.js"></script>)', lambda m: m.group(1) + '\n' + GUARD, s, count=1)
    if path.name == 'across.html':
        # a record with no linked people (e.g. names not yet public on the Wheel) follows its branch: shown when a line
        # in its branch is picked (06/C7, 13 Dec 2026: To the Volga showed nothing with any lines picked)
        s = sub1(s, "  function lines() { (window.JM_DATA.journeys || []).forEach(function (j) { j.groups = !window.FFLines || FFLines.keep(j.pids, j.group) ? [j.group] : []; }); }",
                 "  function lines() { (window.JM_DATA.journeys || []).forEach(function (j) { var a = window.FFLines ? FFLines.active() : []; j.groups = !a.length || (j.pids && j.pids.length ? FFLines.keep(j.pids, j.group) : a.some(function (k) { return k.split('|')[0] === j.group; })) ? [j.group] : []; }); }", 'across lines')
        s = sub1(s, "    var modes = c.path.slice(1).map(function (_, k) { return k < i ? land : k < j ? sea : land; });\n",
                 "    // v1.5.0: the engine reads each stretch against the land shape: land is by `land`, sea by `sea` (13 Dec 2026)\n", 'across modes')
        s = sub1(s, "      eyebrow: c.from.split(', ').pop() + ' to ' + c.to.split(', ').pop(), from: c.from,",
                 "      from: c.from,", 'across eyebrow')
        s = sub1(s, "pts: c.path, modes: modes, art: shipArt(c, sea), guess: modes.map(function () { return theory; }) };",
                 "pts: c.path, ways: { land: land, sea: sea }, art: shipArt(c, sea), guess: c.path.slice(1).map(function () { return theory; }) };", 'across ways')
        s = s.replace("base: { sea: true, land: L.d, ll: ll, bounds: [a[0], a[1], z[0], z[1]], labels: CFG.labels",
                      "base: { sea: true, land: L.d, ll: ll, landBox: [0, 0, L.w, L.h], bounds: [a[0], a[1], z[0], z[1]], labels: CFG.labels")
        s = sub1(s, "    base: { sea: true, land: L.d, bounds: [a[0], a[1], z[0], z[1]], labels: CFG.labels",
                 "    base: { sea: true, land: L.d, ll: ll, landBox: [0, 0, L.w, L.h], bounds: [a[0], a[1], z[0], z[1]], labels: CFG.labels", 'across ll')
        s = sub1(s, NONE_OLD % 'crossings', NONE_NEW % ('crossings', 'crossings'), 'across none')
    if s != t:
        changed.append(path.name)
        if not check:
            path.write_text(s, encoding='utf-8')
print(('would change ' if check else 'changed ') + str(len(changed)) + ': ' + ' '.join(changed))
sys.exit(1 if check and changed else 0)

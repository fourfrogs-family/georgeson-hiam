#!/usr/bin/env python3
"""Discoveries as three equal, playful blocks (Halley, 19 Dec 2026, ~11:25 am PT):
  "the discoveries page should be fun. 1. surprising finds as it[ is]. Mysteries designed more like the surprising
   finds block, with the first mystery ready to solve. third block should be of equal design and size as the other
   two for numbers and charts. Boat race can go below that ... its own row/block." Trading cards come off the
  Discoveries page (they stay a chip on Graphs and charts), "and the weird navigation removed from trading cards".

discoveries.html (Discoveries part only, no ?view):
  1. A surprising find  (#fr-sur, unchanged; built by the page's FFReveal)
  2. A family mystery   (.dz-card#dz-myst: one mystery at a time from mysteries.html, < n of N >, "Solve this mystery")
  3. Numbers and charts (.dz-card#dz-num: one chart at a time, < n of N >, "Open this chart")
  4. Boat race          (.dz-card#dz-boat, its own row, "Start the race"), when across.html exists
  The old Family Mysteries row (.fr-myst) and the Explore & Play list (.fr-play) are hidden on Discoveries.
  The frame copies #fr-sur's look (dark card, gold hairline, gold caps heading with a rule) so the blocks match.
cards.html (gh, hl): the old "Migrations and maps / Bookshelf / Graphs and charts" row is removed; Back goes to
  Graphs and charts; the heading is one slim row (compact page header rule, 14 Dec).

Per-archive: tools/discoveries_blocks_site.json {"mystery_first": "<mysteries.html details id>"} (optional).
Run AFTER disc_split_19dec.py. Identical in all three archives. Idempotent. --check exits 1 if anything would change.
"""
import sys, re, json, pathlib
ROOT = pathlib.Path(__file__).resolve().parent.parent
M = 'DISC-BLOCKS-19DEC'
SITE = ROOT / 'tools' / 'discoveries_blocks_site.json'
cfg = json.loads(SITE.read_text(encoding='utf-8')) if SITE.exists() else {}
FIRST = cfg.get('mystery_first', '')
HAS_BOAT = (ROOT / 'across.html').exists()
# 30 Dec 2026 (Council): an archive with tools/across_accounts.json offers one family's journey, not a race
_AC = ROOT / 'tools' / 'across_accounts.json'
_AT = __import__('json').loads(_AC.read_text(encoding='utf-8')).get('teaser') if _AC.exists() else None
BOAT = ('Across the ocean', 'One family at a time', _AT['text'], _AT['go']) if _AT else ('Boat race', 'Every ocean crossing', 'Every ocean crossing in the family sets sail at once. Watch which ship reaches land first.', 'Start the race')

# the chart views that exist in this archive (charts-14dec.js), each with the question its block asks
CHART_Q = {
    'age': 'Your ancestors at your age',
    'world': 'Shared lifetimes and how long they overlapped',
    'year': 'One year for the whole family',
    'two': 'Two lives side by side',
    'names': 'First names that keep coming back',
    'cal': 'The days of the year full of family dates',
    'countries': 'The countries the family comes from',
}
ch = (ROOT / 'charts-14dec.js').read_text(encoding='utf-8') if (ROOT / 'charts-14dec.js').exists() else ''
views = [(k, t) for k, t in re.findall(r"\['([a-z]+)', '([^']+)', '[^']+'\]", ch) if k in CHART_Q]
if not views: views = [('age', 'At your age')]
CHARTS = [[k, t, CHART_Q[k]] for k, t in views]

CSS = '''<style id="disc-blocks-19dec">/* ''' + M + ''': tools/discoveries_blocks_19dec.py. The frame copies #fr-sur so all blocks match. */
#view-cards[data-part="disc"] .fr-myst,#view-cards[data-part="disc"] .fr-play{display:none!important}
#view-cards[data-part="coll"] .dz{display:none!important}
.dz{display:grid;gap:12px;margin:0 0 14px}
.dz-card{position:relative;overflow:hidden;border-radius:20px;background:#2e1b32;color:#fffbef;padding:12px clamp(14px,1.8vw,22px);box-shadow:0 4px 9px #39243c19}   /* slim (Halley 19 Dec 3:55 pm: more above the fold) */
.dz-card:after{content:"";position:absolute;inset:5px;border:1px solid #ffda8a45;border-radius:14px;pointer-events:none}
.dz-card *{box-sizing:border-box}.dz-card h2,.dz-card p{margin:0}.dz-card[hidden]{display:none}
.dz-head{display:flex;align-items:center;flex-wrap:wrap;gap:4px 12px}
.dz-card h2{flex:1 0 auto;max-width:100%;display:flex;align-items:center;gap:9px;color:#ffda8a;font:700 15px/1.4 system-ui;letter-spacing:.13em;text-transform:uppercase}
.dz-card h2 svg{width:30px;height:28px;flex:none}.dz-card h2:after{content:"";height:1px;flex:1;background:#ffda8a42;margin-left:9px}
.dz-nav{display:flex;align-items:center;gap:6px;margin-left:auto;font:500 15px system-ui;font-variant-numeric:tabular-nums}
.dz-nav button{padding:0;width:44px;min-height:44px;background:transparent;color:inherit;font-size:25px;border:0;cursor:pointer}
.dz-nav button:disabled{opacity:.38;cursor:default}
.dz-row{display:grid;grid-template-columns:26% minmax(0,1fr);gap:clamp(16px,2vw,26px);align-items:center;margin:4px 0 2px}
.dz-board{position:relative;display:flex;align-items:center;justify-content:center;gap:14px;width:100%;aspect-ratio:4.2;min-height:56px;max-height:84px;color:#ffda8a;overflow:hidden;padding:4px 10px}
.dz-board svg{height:78%;width:auto;max-width:40%;flex:none}
.dz-board b{font:700 clamp(15px,1.3vw,17px)/1.2 Georgia,serif;color:#fffdf4;text-align:left}
.dz-copy{display:grid;align-content:start;justify-items:start;gap:6px;min-width:0}
.dz-copy .q{font:normal clamp(18px,1.45vw,22px)/1.22 Georgia,serif;overflow-wrap:anywhere}
.dz-copy .need{font:15px/1.4 system-ui;color:#eadcf0}
.dz-copy .need b{color:#ffda8a;font-weight:650;margin-right:6px}
.dz-acts{display:flex;align-items:center;flex-wrap:wrap;gap:6px 18px;margin-top:2px}
.dz-go{display:inline-flex;align-items:center;min-height:44px;padding:6px 14px;color:#2d1a2a!important;background:#f4cb69;border:1px solid #efb742;border-radius:9px;text-decoration:none!important;font:700 16px/1.3 system-ui}
.dz-go:hover{background:#ffda8a}
.dz-more{color:#ffe0a4!important;font:650 15px system-ui;text-decoration:underline;text-underline-offset:4px}
.dz-card :focus-visible{outline:3px solid #ffda8a;outline-offset:3px}
@media(max-width:680px){.dz-row{display:flex;flex-direction:column;gap:10px;align-items:stretch}.dz-board{max-width:300px;max-height:64px;align-self:center}.dz-card h2{font-size:15px;letter-spacing:.07em}.dz-nav{margin:auto}.dz-card h2 svg{width:35px}.dz-go{width:100%;justify-content:center}}
</style>
'''

MAG = ('<svg viewBox="0 0 40 40" aria-hidden="true"><circle cx="17" cy="17" r="10" fill="none" stroke="#ffda8a" stroke-width="3.5"/>'
       '<path d="M25 25l9 9" stroke="#ffda8a" stroke-width="4" stroke-linecap="round"/><text x="17" y="22" text-anchor="middle" '
       'font-family="Georgia,serif" font-size="14" font-weight="700" fill="#ffda8a">?</text></svg>')
BARS = ('<svg viewBox="0 0 40 40" aria-hidden="true"><rect x="5" y="20" width="7" height="14" rx="2" fill="#ffda8a"/>'
        '<rect x="16" y="12" width="7" height="22" rx="2" fill="#f4cb69"/><rect x="27" y="6" width="7" height="28" rx="2" fill="#ffe9b8"/></svg>')
SHIP = ('<svg viewBox="0 0 40 40" aria-hidden="true"><path d="M4 30c6 3 12 3 16 0s10-3 16 0" fill="none" stroke="#ffda8a" stroke-width="2.4" '
        'stroke-linecap="round"/><path d="M11 25h18l-3 5H14z" fill="#ffda8a"/><path d="M20 7v17M20 8l9 12h-9" fill="none" stroke="#ffe9b8" stroke-width="2"/></svg>')
NAV = ('<span class="dz-nav"><button type="button" class="dz-prev" aria-label="Previous {w}">&#8249;</button>'
       '<span class="dz-pos" aria-live="polite"></span><button type="button" class="dz-next" aria-label="Next {w}">&#8250;</button></span>')

HTML = ('<!-- ' + M + ': tools/discoveries_blocks_19dec.py -->\n<div class="dz" id="dz">\n'
  '  <section class="dz-card" id="dz-myst" aria-labelledby="dz-myst-h" hidden><div class="dz-head"><h2 id="dz-myst-h">' + MAG + 'A family mystery</h2>' + NAV.format(w='mystery') + '</div>\n'
  '    <div class="dz-row"><div class="dz-board" aria-hidden="true">' + MAG + '<b class="dz-fam"></b></div>\n'
  '      <div class="dz-copy"><p class="q"></p><p class="need"></p><p class="dz-acts"><a class="dz-go" href="mysteries.html">Solve this mystery</a><a class="dz-more" href="mysteries.html">See every mystery</a></p></div></div></section>\n'
  '  <section class="dz-card" id="dz-num" aria-labelledby="dz-num-h"><div class="dz-head"><h2 id="dz-num-h">' + BARS + 'Numbers and charts</h2>' + NAV.format(w='chart') + '</div>\n'
  '    <div class="dz-row"><div class="dz-board" aria-hidden="true">' + BARS + '<b class="dz-t"></b></div>\n'
  '      <div class="dz-copy"><p class="q"></p><p class="dz-acts"><a class="dz-go" href="discoveries.html?view=numbers">Open this chart</a><a class="dz-more" href="discoveries.html?view=numbers">See every chart</a></p></div></div></section>\n'
  + ('  <section class="dz-card" id="dz-boat" aria-labelledby="dz-boat-h"><div class="dz-head"><h2 id="dz-boat-h">' + SHIP + BOAT[0] + '</h2></div>\n'
     '    <div class="dz-row"><div class="dz-board" aria-hidden="true">' + SHIP + '<b>' + BOAT[1] + '</b></div>\n'
     '      <div class="dz-copy"><p class="q">' + BOAT[2] + '</p><p class="dz-acts"><a class="dz-go" href="across.html">' + BOAT[3] + '</a></p></div></div></section>\n'
     if HAS_BOAT else '') +
  '</div>\n'
  '<script>/* ' + M + ' */\n(function () {\n'
  '  var FIRST = ' + json.dumps(FIRST) + ', CHARTS = ' + json.dumps(CHARTS, ensure_ascii=False) + ';\n'
  '  function $(s, r) { return (r || document).querySelector(s); }\n'
  '  function deck(card, list, draw, start) {\n'
  '    var i = Math.max(0, start || 0), pos = $(\'.dz-pos\', card), pv = $(\'.dz-prev\', card), nx = $(\'.dz-next\', card);\n'
  '    function show() { if (!list.length) return; i = (i + list.length) % list.length; pos.textContent = (i + 1) + \' of \' + list.length; pv.disabled = nx.disabled = list.length < 2; draw(list[i]); }\n'
  '    /* the block keeps the height of its tallest item, so the blocks below never move as you step (06 L-db-b, fixed rule) */\n'
  '    var row = $(\'.dz-row\', card), rt = 0;\n'
  '    function reserve() { if (!list.length || !row.offsetParent) return; row.style.minHeight = \'\'; var h = 0; list.forEach(function (x) { draw(x); h = Math.max(h, Math.ceil(row.getBoundingClientRect().height)); }); row.style.minHeight = h + \'px\'; draw(list[i]); }\n'
  '    addEventListener(\'resize\', function () { clearTimeout(rt); rt = setTimeout(reserve, 150); });\n'
  '    if (window.ResizeObserver) new ResizeObserver(function () { clearTimeout(rt); rt = setTimeout(reserve, 150); }).observe(document.documentElement);\n'
  '    pv.onclick = function () { i--; show(); }; nx.onclick = function () { i++; show(); };\n'
  '    show(); reserve(); return { set: function (l, s) { list = l; i = Math.max(0, s || 0); show(); reserve(); } };\n'
  '  }\n'
  '  /* Numbers and charts: one chart at a time */\n'
  '  var num = $(\'#dz-num\');\n'
  '  deck(num, CHARTS, function (c) { $(\'.dz-t\', num).textContent = c[1]; $(\'.q\', num).textContent = c[2];\n'
  '    $(\'.dz-go\', num).href = \'discoveries.html?view=numbers&chart=\' + c[0]; $(\'.dz-go\', num).setAttribute(\'aria-label\', \'Open this chart: \' + c[1]); });\n'
  '  /* A family mystery: read from the Mysteries page itself, so it is never out of date; the family picked on the page is respected */\n'
  '  var my = $(\'#dz-myst\'), all = [], dk = null; if (my) my.remove(); return;   /* NO-QUESTIONS-25DEC: mysteries appear only in Family Mysteries */\n'
  '  function picked() { try { return (window.FFExplore && FFExplore.branches ? FFExplore.branches() : window.FFLines && FFLines.branches ? FFLines.branches() : []) || []; } catch (e) { return []; } }\n'
  '  function fill() {\n'
  '    var b = picked(), S = window.FFShare, l = all.filter(function (m) {\n'
  '      if (S && S.on && m.b && S.known.indexOf(m.b) >= 0 && S.keys.indexOf(m.b) < 0) return false;   /* a branch share: same rule as mysteries.html (06 F-db-a) */\n'
  '      return !b.length || !m.b || b.indexOf(m.b) >= 0; });\n'
  '    my.hidden = !l.length; if (!l.length) return;\n'
  '    var s = 0; l.forEach(function (m, k) { if (m.id === FIRST) s = k; });\n'
  '    if (!dk) dk = deck(my, l, function (m) { $(\'.q\', my).textContent = m.q; $(\'.dz-fam\', my).textContent = m.fam || \'Family Mysteries\';\n'
  '      var n = $(\'.need\', my); n.innerHTML = \'\'; if (m.need) { var lb = document.createElement(\'b\'); lb.textContent = \'What we need\'; n.append(lb, document.createTextNode(m.need)); } n.hidden = !m.need;\n'
  '      $(\'.dz-go\', my).href = \'mysteries.html?open=\' + encodeURIComponent(m.id); $(\'.dz-go\', my).setAttribute(\'aria-label\', \'Solve this mystery: \' + m.q); }, s);\n'
  '    else dk.set(l, s);\n'
  '  }\n'
  '  fetch(\'mysteries.html\', { credentials: \'same-origin\' }).then(function (r) { return r.ok ? r.text() : \'\'; }).then(function (t) {\n'
  '    var d = new DOMParser().parseFromString(t, \'text/html\');\n'
  '    all = Array.prototype.map.call(d.querySelectorAll(\'li > details.my[id]\'), function (x) {\n'
  '      var q = x.querySelector(\'summary .q\'), need = x.querySelector(\'.my-need\'), fam = x.querySelector(\'summary .s1\');\n'
  '      var nt = need ? need.cloneNode(true) : null; if (nt) { var lab = nt.querySelector(\'.lab\'); if (lab) lab.remove(); }\n'
  '      return { id: x.id, b: x.parentNode.getAttribute(\'data-b\') || \'\', q: q ? q.textContent.trim() : \'\', need: nt ? nt.textContent.trim() : \'\', fam: fam ? fam.textContent.trim() : \'\' };\n'
  '    }).filter(function (m) { return m.q; });\n'
  '    fill();\n'
  '  }).catch(function () {});\n'
  '  document.addEventListener(\'ff-family-change\', function () { if (all.length) fill(); });\n'
  '})();\n</script>\n<!-- /' + M + ' -->\n')

def disc(s):
    if '<style id="disc-blocks-19dec">' not in s:
        a = '<style id="disc-split-19dec">'
        if s.count(a) != 1: sys.exit('discoveries_blocks: run disc_split_19dec.py first')
        s = s.replace(a, CSS + a)
    else:
        s = re.sub(r'<style id="disc-blocks-19dec">.*?</style>\n', lambda m: CSS, s, count=1, flags=re.S)
    if '<!-- ' + M + ':' in s:
        s = re.sub(r'<!-- ' + M + r':.*?<!-- /' + M + ' -->\n', lambda m: HTML, s, count=1, flags=re.S)
    else:
        a = '<!-- /FINDS-ROOM-14DEC -->\n</main>'
        if s.count(a) != 1: sys.exit('discoveries_blocks: no room end')
        s = s.replace(a, '<!-- /FINDS-ROOM-14DEC -->\n' + HTML + '</main>')
    return s

def cards(s):
    s = re.sub(r'<div class="bar" id="disc-sub">.*?</span></div>\n', '', s, count=1, flags=re.S)
    s = s.replace('<a class="cd-back" href="discoveries.html">&lsaquo; Back</a>', '<a class="cd-back" href="discoveries.html?view=numbers">&lsaquo; Graphs and charts</a>')
    a = '  .cd-head h1 { margin:0; font:700 26px/1.15 \'Playfair Display\',Georgia,serif; }'
    if a in s: s = s.replace(a, '  .cd-head h1 { margin:0; font:700 20px/1.2 \'Playfair Display\',Georgia,serif; }   /* compact page header (14 Dec): one slim row */')
    s = s.replace('  @media (min-width:900px) { .cd-head h1 { font-size:32px; } }', '')
    return s

def run(check):
    changed = []
    for name, fn in (('discoveries.html', disc), ('cards.html', cards)):
        p = ROOT / name
        if not p.exists(): continue
        o = p.read_text(encoding='utf-8'); s = fn(o)
        if s != o:
            changed.append(name)
            if not check: p.write_text(s, encoding='utf-8')
    if check:
        print('discoveries_blocks_19dec: ' + ('OK' if not changed else 'DRIFT in ' + ', '.join(changed))); sys.exit(1 if changed else 0)
    print('discoveries_blocks_19dec: ' + ('wrote ' + ', '.join(changed) if changed else 'nothing to change'))

if __name__ == '__main__':
    run('--check' in sys.argv)

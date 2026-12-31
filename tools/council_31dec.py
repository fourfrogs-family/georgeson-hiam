"""Collection and Discoveries: Council's fixes of 30 Dec 2026. Identical in every family archive; this archive's own words and
data are in tools/council_31dec.json. Safe to run again. Run from the archive root, then tools/version_tags.py:
    python3 -I tools/council_31dec.py [--check]
"edits": [files, old, new] is a plain replacement; every file must hold the old or the new words. "moments": true installs the one-family-moment card (family-moments.js, moments-data.js)."""
import glob, json, os, re, sys
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CHECK = '--check' in sys.argv
SITE = json.load(open('tools/council_31dec.json', encoding='utf-8'))
read = lambda f: open(f, encoding='utf-8').read()
texts, bad = {}, []


def get(f):
    if f not in texts: texts[f] = [read(f)] * 2
    return texts[f][1]


def rep(f, old, new, must=True):
    t = get(f)
    if not new: texts[f][1] = t.replace(old, ''); return
    if old not in t and new not in t:
        if must: bad.append('%s: words not found: %s' % (f, old[:70]))
        return
    texts[f][1] = t.replace(new, '\0').replace(old, new).replace('\0', new)


D = 'discoveries.html'
# 5. Countries is withdrawn from the charts; an old link opens the first chart
CH = [f for f in ('charts-14dec.js', 'clint-patterns-1812b.js') if os.path.exists(f)]
for f in CH:
    rep(f, "['cal', 'Family calendar', 'Find patterns'], ['countries', 'Countries', 'Find patterns']]", "['cal', 'Family calendar', 'Find patterns']]")
    rep(f, "cards: 'age', alive: 'year' }", "cards: 'age', alive: 'year', countries: 'age' }")
    rep(f, "['age', 'At your age', 'Compare lives']", "['age', 'At this age', 'Compare lives']")
    rep(f, "text-decoration:underline; cursor:pointer; min-height:32px; }", "text-decoration:underline; cursor:pointer; min-height:44px; min-width:44px; text-align:left; }")
    # 2. a disputed birth year gives no ages
    if SITE.get('noage'): rep(f, "function personMoments(p) { return oneAge", "function personMoments(p) { if (p.noage) return []; return oneAge")
    if SITE.get('noage'): rep(f, "    personMoments(p).forEach(function (m) { L.push([m.y, 'At '", "    if (p.noage) { (p.ev || []).forEach(function (e) { L.push([e[2], cap(what(p, e)).replace(/^Is in the/, 'In the'), e]); }); if (p.d) L.push([p.d.y, 'Died']); return L; }\n    personMoments(p).forEach(function (m) { L.push([m.y, 'At '")
    if SITE.get('noage'): rep(f, "return 'turned ' + ab + (Y - p.b.y) + ' this year'; };", "return p.noage ? 'living this year' : 'turned ' + ab + (Y - p.b.y) + ' this year'; };", must=False)
    if SITE.get('noage'): rep(f, "return 'died this year, ' + ab + (Y - p.b.y);", "return p.noage ? 'died this year' : 'died this year, ' + ab + (Y - p.b.y);")
    if SITE.get('noage'): rep(f, "var ageThen = function (p, y) { return", "var ageThen = function (p, y) { return p.noage ? 'Birth year disputed' :")
    rep(f, "'<h2 class=\"ffc-q\">Who was alive in ' + Y + '?</h2>", "'<h2 class=\"ffc-q\">The family in ' + Y + '</h2>")
if 'charts-14dec.js' in CH:
    rep('charts-14dec.js', "    if (S.v === 'countries') h = '<span class=\"ffc-lab\">As before, for now. Next: places named as they were at the time.</span>';\n", '')
rep(D, ', ["countries", "Countries", "The countries the family comes from"]]', ']')
rep(D, '["age", "At your age", "Your ancestors at your age"]', '["age", "At this age", "What the family was doing at one age"]')
# 8. Oldest first is truly oldest first, undated books together at the end
rep(D, "    if (kitchen) shelf.list.sort(function (a, b) { return (a.y || 9999) - (b.y || 9999); });   // undated last",
       "    shelf.list.sort(function (a, b) { return (a.y || 9999) - (b.y || 9999); });   // oldest first, undated last (Council 30 Dec)", must=False)
t = get(D)
if 'undated last (Council 30 Dec)' not in t:   # archives without the Kitchen shelf
    m = re.search(r"\n    shelf\.list = \(window\.DISCOVERY_STORIES \|\| \[\]\)\.filter\([^\n]*\n", t)
    if m: texts[D][1] = t[:m.end()] + "    shelf.list.sort(function (a, b) { return (a.y || 9999) - (b.y || 9999); });   // oldest first, undated last (Council 30 Dec)\n" + t[m.end():]
    else: bad.append('shelf order')
rep(D, "shelf.list.slice().sort(function(a,b){return a.y-b.y;})", "shelf.list.slice()", must=False)
rep(D, "time: ['Oldest first', function (x, S) { var c", "time: ['Oldest first', function (x, S) { if (!x.y) return 'Date not recorded'; var c", must=False)
rep(D, 'rest.sort(function (a, b) { return a.y - b.y; })', 'rest.sort(function (a, b) { return (a.y || 9999) - (b.y || 9999); })')
# 9. the newspaper opens on its front page
rep(D, "at: null, all: true, has: {} };", "at: null, all: false, has: {} };", must=False)
# the Collection's search says what it found, and its button says what it does
rep(D, "'Discoveries for “' + fr.q.trim()", "'Results for “' + fr.q.trim()")
rep(D, 'id="fr-more" hidden>Show more finds</button>', 'id="fr-more" hidden>Show more</button>')
# the tab row fits a phone with every name whole
CSS = '<style id="council-31dec">/* COUNCIL-31DEC */\n@media (max-width:480px){html body #disc-sub .dseg{flex-wrap:wrap!important;overflow:visible!important;row-gap:4px}html body #disc-sub .dseg .site-tab{flex:1 0 auto!important;min-width:0!important;min-height:44px;justify-content:center;padding:7px 8px!important;white-space:nowrap}}\n</style>\n'
t = get(D); t0 = re.sub(r'<style id="council-31dec">.*?</style>\n', '', t, flags=re.S)
i = t0.index('</head>'); texts[D][1] = t0[:i] + CSS + t0[i:]
# 4. a person's age beside a headline that gets it wrong ("fact" on the article)
if SITE.get('fact'):
    rep(D, "'</span><span class=\"pd-h\">' + esc(x.head) + '</span><span class=\"pd-pic\">'", "'</span><span class=\"pd-h\">' + esc(x.head) + '</span>' + (x.fact ? '<span class=\"pd-t\"><b>' + esc(x.fact) + '</b></span>' : '') + '<span class=\"pd-pic\">'")
    rep(D, "'</p><h4 class=\"lb\">' + esc(x.head) + '</h4>'", "'</p>' + (x.fact ? '<p class=\"ct\"><b>' + esc(x.fact) + '</b></p>' : '') + '<h4 class=\"lb\">' + esc(x.head) + '</h4>'")
# 2. no age at death where the birth year is disputed
rep('wheel-facts.js', "    if (!p || p.private) return '';\n    var note", "    if (!p || p.private || (window.FF_AGE_NONE || {})[p.pid]) return '';\n    var note")
# 10. one family moment
if SITE.get('moments'):
    TAG = '<!-- FAMILY-MOMENT-31DEC --><script src="moments-data.js"></script><script src="family-moments.js"></script>\n'
    t = re.sub(r'<!-- FAMILY-MOMENT-31DEC -->[^\n]*\n', '', get(D))
    i = t.index('<main id="view-cards">'); t = t[:i] + TAG + t[i:]
    t = re.sub(r'<nav class="fm-more"[^\n]*</nav>\n', '', t)
    end = '<!-- /DISC-BLOCKS-19DEC -->\n'; i = t.index(end) + len(end)
    t = t[:i] + '<nav class="fm-more" id="fm-more" aria-label="More to explore"><a href="discoveries.html?view=numbers">Compare lives and names</a><a href="cards.html">Family trading cards</a><a class="s" href="hide-and-seek.html">Family hide and seek</a></nav>\n' + t[i:]
    t = t.replace('/* COUNCIL-31DEC */\n', '/* COUNCIL-31DEC */\n#view-cards .dz{display:none!important}   /* the promotional blocks give way to three plain links */\n#view-cards[data-part="coll"] .fm-more{display:none}\n.fm-more{display:flex;flex-wrap:wrap;gap:10px 12px;margin:0 0 18px}.fm-more a{display:inline-flex;align-items:center;justify-content:center;min-height:48px;box-sizing:border-box;padding:8px 18px;border:1.5px solid #6b4a70;border-radius:10px;background:#fffdf6;color:#2e1b32;font:600 16px/1.3 system-ui,sans-serif;text-decoration:none}.fm-more a:hover{background:#f3e9dc}.fm-more a:focus-visible{outline:3px solid #6b4a70;outline-offset:3px}.fm-more .s{border-color:transparent;background:none;text-decoration:underline;text-underline-offset:4px;font-weight:500;padding:8px 10px}\n@media (max-width:480px){.fm-more a{width:100%}}\n')
    a, b = '  if (window.FFReveal) {\n    const card=', '  if (window.FFMoments) { frSurprise = function () { FFMoments.show({ seen: storySeen, has: has, matches: matchesPerson, lines: window.FFLines && FFLines.active ? FFLines.active() : [], people: pick() }); }; }\n  else if (window.FFReveal) {\n    const card='
    if b not in t:
        if a not in t: bad.append('moment hook')
        t = t.replace(a, b)
    texts[D][1] = t
# this archive's own corrections
for files, old, new in SITE['edits']:
    for f in files:
        if '*' in f:   # a pattern covers the shared copies of a page, which are never named here
            for g in sorted(glob.glob(f)): rep(g, old, new, must=False)
            continue
        if not os.path.exists(f): bad.append('missing ' + f); continue
        rep(f, old, new)
for f, l in SITE.get('regex', {}).items():
    for pat, new in l:
        t = get(f); t2 = re.sub(pat, new, t)
        texts[f][1] = t2
stamp = re.compile(r'\?v=[0-9a-f]{8}(?=")')
dirty = [f for f, (a, b) in texts.items() if stamp.sub('', a) != stamp.sub('', b)]
if CHECK or bad:
    print('council_31dec:', 'OK' if not dirty and not bad else 'NOT APPLIED %s %s' % (dirty, bad)); sys.exit(1 if dirty or bad else 0)
for f in dirty: open(f, 'w', encoding='utf-8').write(texts[f][1])
print('council_31dec: changed', dirty)

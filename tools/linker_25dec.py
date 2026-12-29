#!/usr/bin/env python3
"""LINKER-25DEC: one linking rule for every caption, story, card and Gazette article.

Halley, 25 Dec 2026 (card "Use this one linking rule everywhere?" -> "Yes, roll it out").
Rule: engineering-handbook standards/linking-in-text.md.

  1. People in the archive: the whole name as written, first mention in each text. A first
     name alone is linked when the text's own people include exactly one person by that name.
  2. Places: the whole place phrase is one link, to that place on the family map, or to its
     state or country when the map lacks it.
  3. Full dates open the Calendar on that day.
  Left plain: people not in the archive, places not on the map, month-only or year-only dates,
  churches, ships and businesses. One look: a thin underline in the text colour, never bold.

This tool (the same file in every archive):
  - writes ff-linker.js: the archive's one linker, lifted from the discoveries.html story linker
    (tools/stories/story_people.py) so every page uses the same code;
  - writes ff-linker-data.js: the keeper lists from discoveries.html plus the people who have a
    Wheel card (DISCOVERY_PEOPLE with their family ties, and dated FF_PEOPLE entries);
  - wires discoveries.html (stories, captions, Gazette articles), every Wheel page (card notes),
    storymap.html (map and Timeline text) and cards.html (card stories).

Run it again after tools/stories/story_people.py, tools/place_links_24dec.py or
tools/viewer_footer_25dec.py change discoveries.html.   python3 tools/linker_25dec.py [--check]
"""
import glob, json, os, re, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CHECK = '--check' in sys.argv
VERSION = '1.0.0'
changed = []


def rd(p):
    with open(os.path.join(ROOT, p), encoding='utf-8') as f:
        return f.read()


def _stamper():
    """tools/version_tags.py stamp() when this archive has it, so the linker scripts carry ?v= like every other script."""
    vt = os.path.join(ROOT, 'tools', 'version_tags.py')
    if os.path.isfile(vt):
        src = open(vt, encoding='utf-8').read()
        if 'def stamp(' in src and "__name__ == '__main__'" in src:
            import importlib.util
            spec = importlib.util.spec_from_file_location('ff_version_tags', vt)
            mod = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(mod)
            return lambda t: mod.stamp(t, ROOT)
    return lambda t: t


STAMP = None


def wr(p, t):
    global STAMP
    if p.endswith('.html'):
        STAMP = STAMP or _stamper()
        t = STAMP(t)
    if os.path.exists(os.path.join(ROOT, p)) and rd(p) == t:
        return
    changed.append(p)
    if not CHECK:
        with open(os.path.join(ROOT, p), 'w', encoding='utf-8') as f:
            f.write(t)


def sub1(t, old, new, where, need=True):
    if new in t:
        return t
    n = t.count(old)
    if n != 1:
        if need:
            sys.exit('%s: expected 1 of %r, found %d' % (where, old[:80], n))
        return t
    return t.replace(old, new)


disc = rd('discoveries.html')

# ---------------------------------------------------------------- the engine
A = '  var SP_BY = {}, SP_PAR = {};'
B = '  function spWho(x)'
blk = disc[disc.index(A):disc.index(B)]
blk = blk.replace('  function spText(x) { return window.FFLink ? FFLink.html(x.d, x.who, x.self) : spTextLocal(x); }   // LINKER-25DEC: the one linking rule (ff-linker.js)\n', '')
blk = blk.replace('  function spText(x) { return window.FFLink ? FFLink.html(x.d, x.who, x.self, x.yr) : spTextLocal(x); }   // LINKER-25DEC: the one linking rule (ff-linker.js)\n', '')
blk = blk.replace('  function spText(x) { return window.FFLink ? FFLink.html(x.d, x.who, x.self, x.yr || x.y) : spTextLocal(x); }   // LINKER-25DEC: the one linking rule (ff-linker.js)\n', '')
blk = blk.replace('  function spTextLocal(x) {', '  function spText(x) {')
blk = re.sub(r'  var SP_AKA = /\*NAME-ALIASES\*/.*?/\*NAME-PLAIN-END\*/;\n',
             '  var SP_AKA = D.aka || {}, SP_LINKS = D.links || [], SP_PLACE_ALL = D.placeAll || {}, SP_PLACE_IDS = D.placeIds || {}, SP_PLAIN = D.plain || [];\n',
             blk, count=1, flags=re.S)
assert 'D.aka' in blk, 'data line not found'
# the duplicated SP_PAR line in the page block builds parents twice; once is enough here
dup = "  PEOPLE.forEach(function (p) { (p.ev || []).forEach(function (e) { if (e[1] === 'child' && SP_BY[e[4]]) (SP_PAR[e[4]] = SP_PAR[e[4]] || []).push(p.id); }); });\n"
if blk.count(dup) == 2:
    blk = blk.replace(dup + '\n' + dup, dup, 1)
# rule 1: a first name followed by a surname that is not this person's is someone else ("Margaret McGuire")
OLD_OTHER = "    var nx = t.slice(e).match(/^ ([A-Z\\u00C0-\\u024F][a-z\\u00C0-\\u024F]+) ([A-Z\\u00C0-\\u024F][a-z\\u00C0-\\u024F-]+)/);\n"
NEW_OTHER = ("    var n1 = t.slice(e).match(/^ ([A-Z\\u00C0-\\u024F][a-z\\u00C0-\\u024F'\\u2019-]+)/);   // LINKER-25DEC: \"Margaret McGuire\" is not Margaret Lunsford\n"
             "    if (n1 && !SP_TITLE.test(n1[1]) && !SP_WORD.test(n1[1]) && !spMine(n1[1], mine) && !spSurnames(p).some(function (sn) { return sn.slice(0, 4).toLowerCase() === n1[1].slice(0, 4).toLowerCase(); })) return true;\n"
             + OLD_OTHER)
assert blk.count(OLD_OTHER) == 1, 'spOther anchor'
blk = blk.replace(OLD_OTHER, NEW_OTHER)
blk = blk.replace("  function spOther(t, s, e, f, p) {",
                  "  var SP_WORD = /^(And|But|Or|Was|Were|Is|Had|Has|Lived|Died|Married|Born|With|Who|Whose|She|He|They|Their|His|Her|It|A|An|The|In|On|At|Of|To|From|For|By|As|Street|Road|Avenue|County|Township|Church|Cemetery|Creek|River|Mountain|Valley|Hill|School|Farm|Mill|Hospital|Company|Store|Ward|Precinct|District|City|Town|Village|Station|Lake|Island|Park|Grove|Springs|Branch|Fork|Ridge|Run|Hollow|Gap)$/;\n  function spOther(t, s, e, f, p) {", 1)
assert 'SP_WORD = ' in blk
# the rule links people, places and dates only: keeper-list people and events with no Wheel card stay plain
OLD_TL = "      add(at[0], at[1], 'storymap.html?view=timeline&tlq=' + encodeURIComponent(l[2] || l[0]), l[1]);\n"
assert blk.count(OLD_TL) == 1, 'timeline link'
blk = blk.replace(OLD_TL, "      add(at[0], at[1], null, 'plain');   // LINKER-25DEC: not in the archive, so plain (and never part of another link)\n")
# "Mr. and Mrs. August Brandt" names him too ("Mrs. Clitus Georgeson" alone is his wife)
OLD_MRS = "    if (p.s !== 'F' && /Mrs\\.?\\s$/.test(before)) return true;\n"
assert blk.count(OLD_MRS) == 1, 'Mrs anchor'
blk = blk.replace(OLD_MRS, "    if (p.s !== 'F' && /Mrs\\.?\\s$/.test(before) && !/\\bMr\\.? and Mrs\\.?\\s$/.test(t.slice(Math.max(0, s - 14), s))) return true;\n")
# a whole name matches whatever its letter case ("Margaret McGuire" is P054 "Margaret Mcguire"); one word stays exact ("May" the month)
OLD_RE = "')(?![A-Za-zÀ-ɏ])', 'g'), m;"
assert blk.count(OLD_RE) == 1, 'find regex'
blk = blk.replace(OLD_RE, "')(?![A-Za-zÀ-ɏ])', f.indexOf(' ') >= 0 ? 'gi' : 'g'), m;")
OLD_ALL = "t.indexOf(f) >= 0 && ids.indexOf"
assert blk.count(OLD_ALL) == 1, 'spAll find'
blk = blk.replace(OLD_ALL, "t.toLowerCase().indexOf(f.toLowerCase()) >= 0 && ids.indexOf")
# a whole name in a text from 100+ years after that person died is someone else (06 F-lr-a: a 1957 ad's "John Davidson")
OLD_YR = "    Object.keys(all).forEach(function (f) { if (all[f] !== '-' && !owner[f] && t.toLowerCase().indexOf(f.toLowerCase()) >= 0 && ids.indexOf(all[f]) < 0) { owner[f] = all[f]; forms.push(f); } });\n"
NEW_YR = '    var tyr = +x.yr || 9999;   // LINKER-25DEC (06 F-lr-a): the year of a paper or record (stories honour people of any age: a 1989 plaque names 1600s settlers)\n    Object.keys(all).forEach(function (f) { var q = SP_BY[all[f]]; if (all[f] !== \'-\' && !owner[f] && t.toLowerCase().indexOf(f.toLowerCase()) >= 0 && ids.indexOf(all[f]) < 0 && !(q && q.dy && tyr < 9999 && tyr > q.dy + 100)) { owner[f] = all[f]; forms.push(f); } });   // a 1957 ad\'s "John Davidson" is not the man who died in 1850\n'
assert blk.count(OLD_YR) == 1, 'untagged names year'
blk = blk.replace(OLD_YR, NEW_YR)
# rule 2: the WHOLE place phrase is one link, to its most specific place on the map (Halley: "even if we just bring them to kentucky")
OLD_CH = ("      for (var pi = 0; pi < parts.length; pi++) { var pp2 = SP_PLACE_ALL[spN(parts.slice(pi).join(', '))];\n"
          "        if (pp2 && add(st + off, en, 'storymap.html?place=' + encodeURIComponent(pp2[0]) + '&branch=' + encodeURIComponent(pp2[1]), 'place')) break;\n"
          "        off += parts[pi].length + 2; }\n")
NEW_CH = ("      while (parts.length > 1 && parts[0].indexOf(' ') > 0 && SP_TITLE.test(parts[0].split(' ')[0])) { var w0 = parts[0].split(' ')[0]; st += w0.length + 1; parts[0] = parts[0].slice(w0.length + 1); }   // \"In Clay County\" starts at Clay\n"
          "      var href = null, pp0 = parts.length > 2 && SP_PLACE_ALL[spN(parts[0] + ', ' + parts[parts.length - 1])];   // \"Goose Rock, Clay County, Kentucky\" is Goose Rock\n"
          "      if (pp0) { href = 'storymap.html?place=' + encodeURIComponent(pp0[0]) + '&branch=' + encodeURIComponent(pp0[1]); off = 0; }\n"
          "      else\n"
          "      for (var pi = 0; pi < parts.length; pi++) { var pp2 = SP_PLACE_ALL[spN(parts.slice(pi).join(', '))];\n"
          "        if (pp2) { href = 'storymap.html?place=' + encodeURIComponent(pp2[0]) + '&branch=' + encodeURIComponent(pp2[1]); break; }\n"
          "        off += parts[pi].length + 2; }\n"
          "      if (href) { hits = hits.filter(function (h) { return !(h[3] === 'place' && h[0] >= st && h[1] <= en); });   // LINKER-25DEC: one link for the whole phrase\n"
          "        if (!add(st, en, href, 'place')) add(st + off, en, href, 'place'); }\n")
assert blk.count(OLD_CH) == 1, 'chain loop'
blk = blk.replace(OLD_CH, NEW_CH)
# rule 2, a phrase with no state: "Hopewell, Cumberland County" is one place when the map knows a place that starts that way
OLD_OUT = "    hits.forEach(function (h) {\n      var out ="
assert blk.count(OLD_OUT) == 1, 'output loop'
blk = blk.replace(OLD_OUT, ("    hits.forEach(function (h, k) {   // LINKER-25DEC\n"
  "      if (!/^storymap\\.html\\?place=/.test(h[2])) return;\n"
  "      var m = t.slice(0, h[0]).match(/([A-Z][\\w\\u00c0-\\u024f.'-]*(?: [A-Z][\\w\\u00c0-\\u024f.'-]*){0,3}), $/); if (!m) return;\n"
  "      var seg = m[1], s0 = h[0] - m[0].length; while (seg.indexOf(' ') > 0 && SP_TITLE.test(seg.split(' ')[0])) { s0 += seg.split(' ')[0].length + 1; seg = seg.slice(seg.split(' ')[0].length + 1); }\n"
  "      if (SP_TITLE.test(seg) || (k && hits[k - 1][1] > s0)) return;\n"
  "      var pre = spN(seg + ', ' + t.slice(h[0], h[1])), key = SP_PLACE_ALL[pre] ? pre : Object.keys(SP_PLACE_ALL).filter(function (x) { return x.indexOf(pre + ', ') === 0; })[0];\n"
  "      h[0] = s0; if (key) { var pp3 = SP_PLACE_ALL[key]; h[2] = 'storymap.html?place=' + encodeURIComponent(pp3[0]) + '&branch=' + encodeURIComponent(pp3[1]); }   // the town joins the link; it goes to the town if the map has it\n"
  "    });\n") + OLD_OUT)
# never link someone to their own card from their own card
OLD_HITS = "    var hits = [], done = {};\n"
assert blk.count(OLD_HITS) == 1, 'hits anchor'
blk = blk.replace(OLD_HITS, "    if (x.self) forms = forms.filter(function (f) { return owner[f] !== x.self; });   // LINKER-25DEC: no link to the card you are on\n" + OLD_HITS)
# one look: every link the linker makes carries ff-ln and its kind
OLD_A = "'<a class=\"who\" href=\"' + esc(h[2]) + '\"' + out + '>'"
assert blk.count(OLD_A) == 1, 'anchor output'
blk = blk.replace(OLD_A, "'<a class=\"who ff-ln\" data-ln=\"' + esc(h[3] === 'who' ? 'person' : h[3]) + '\" href=\"' + esc(h[2]) + '\"' + out + '>'")

ENGINE = '''/* ff-linker.js %s: the archive's ONE linker (LINKER-25DEC). Same file in every archive.
   Rule: engineering-handbook standards/linking-in-text.md (Halley, 25 Dec 2026).
   Written by tools/linker_25dec.py from the story linker in discoveries.html; do not edit by hand.
   FFLink.html(text, whoIds, selfId) -> escaped HTML with links; FFLink.paras(list, whoIds, selfId) -> one
   text in paragraphs (first mention counts across the whole text). Data: ff-linker-data.js. */
(function () {
  var D = window.FF_LINK_DATA || {}, built = null;
  function build() {
    var PEOPLE = D.people || window.DISCOVERY_PEOPLE || [];
    var esc = function (t) { return String(t == null ? '' : t).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;'); };
%s    return spText;
  }
  function html(t, who, self, yr) { built = built || build(); return built({ d: String(t == null ? '' : t), who: who || [], self: self || '', yr: yr || 0 }); }
  function paras(list, who, self, yr) { return html((list || []).join('\\n\\n'), who, self, yr).split('\\n\\n'); }
  function nodes(el, who, self) {   // the text pieces of an element already on the page (Mysteries, journey stops)
    if (!el) return;
    [].slice.call(el.childNodes).forEach(function (n) {
      if (n.nodeType !== 3 || !/[A-Za-z0-9]/.test(n.nodeValue)) return;
      var s = document.createElement('span'); s.innerHTML = html(n.nodeValue, who, self);
      while (s.firstChild) el.insertBefore(s.firstChild, n); el.removeChild(n);
    });
  }
  var css = 'a.ff-ln,a.ff-ln:visited{color:inherit!important;font-weight:inherit!important;background:none!important;text-decoration:underline!important;text-decoration-color:currentColor!important;text-decoration-thickness:1px!important;text-underline-offset:2px!important}' +
    'a.ff-ln:hover{text-decoration-thickness:2px!important}a.ff-ln:focus-visible{outline:2px solid currentColor;outline-offset:2px}';
  function style() { if (document.getElementById('ff-ln-css')) return; var s = document.createElement('style'); s.id = 'ff-ln-css'; s.textContent = css; (document.head || document.documentElement).appendChild(s); }
  if (typeof document !== 'undefined') style();
  window.FFLink = { version: '%s', html: html, paras: paras, nodes: nodes };
})();
''' % (VERSION, '\n'.join(('  ' + l) if l else l for l in blk.split('\n')), VERSION)
wr('ff-linker.js', ENGINE)

# ---------------------------------------------------------------- the data


def marker(name):
    m = re.search(r'/\*%s\*/(.*?)/\*%s-END\*/' % (name, name), disc, re.S)
    assert m, name
    return m.group(1)


node = r'''
global.window = global; const fs = require('fs');
require(process.argv[1] + '/discoveries-data.js');
try { require(process.argv[1] + '/explore-people-data.js'); } catch (e) {}
const by = {}, out = [];
(window.DISCOVERY_PEOPLE || []).forEach(p => { by[p.id] = 1; const o = { id: p.id, n: p.n };
  if (p.s) o.s = p.s; const on = p.on || p.otherNames; if (on) o.on = on;
  const ev = (p.ev || []).filter(e => e[1] === 'wed' || e[1] === 'child').map(e => [0, e[1], 0, 0, e[4]]);
  if (ev.length) o.ev = ev; out.push(o); });
// LINKER-25DEC (06 F-lr-a): each person's death year, from the Wheel card lifespan ("1777 – 1850", "d. c. 1850")
const dyOf = y => { y = String(y || ''); const m = y.match(/[\u2013-]\s*(?:c\.\s*)?(\d{4})/) || y.match(/^d\.\s*(?:c\.\s*)?(\d{4})/); return m ? +m[1] : 0; };
const FY = {}; (Array.isArray(window.FF_PEOPLE) ? window.FF_PEOPLE : Object.values(window.FF_PEOPLE || {})).forEach(p => { if (p && p.id && dyOf(p.y)) FY[p.id] = dyOf(p.y); });
// people with a Wheel card who are not in the stories list: dated (never a living or private card), one person per card
(Array.isArray(window.FF_PEOPLE) ? window.FF_PEOPLE : Object.values(window.FF_PEOPLE || {})).forEach(p => {
  if (!p || by[p.id] || !/^P\d+$/.test(p.id) || !p.y || !/\d/.test(p.y) || /&| and /.test(p.n || '')) return;
  by[p.id] = 1; out.push({ id: p.id, n: p.n }); });
out.forEach(o => { if (FY[o.id]) o.dy = FY[o.id]; });
process.stdout.write(JSON.stringify(out));
'''
people = subprocess.run(['node', '-e', node, ROOT], capture_output=True, text=True, check=True).stdout
# people the archive keeps off the Wheel (georgeson-hiam calendar.html GH_NO_WHEEL_PROFILE) are never linked
NO_CARD = set()
if os.path.exists(os.path.join(ROOT, 'calendar.html')):
    for m in re.finditer(r'NO_WHEEL_PROFILE = new Set\((\[[^\]]*\])\)', rd('calendar.html')):
        NO_CARD |= set(json.loads(m.group(1)))
people = json.dumps([p for p in json.loads(people) if p['id'] not in NO_CARD], ensure_ascii=False, separators=(',', ':'))
# a map place kept with its county ("manchester, clay county, kentucky") also answers to town and state (06 L-vf-c)
_pa = json.loads(marker('PLACE-ALL'))
for _k in list(_pa):
    _pp = _k.split(', ')
    if len(_pp) >= 3:
        _ts = _pp[0] + ', ' + _pp[-1]
        if _ts not in _pa and not any(x != _k and x.split(', ')[0] == _pp[0] and x.split(', ')[-1] == _pp[-1] and len(x.split(', ')) >= 3 for x in _pa):
            _pa[_ts] = _pa[_k]   # only when one place has that town and state
PLACE_ALL = json.dumps(_pa, ensure_ascii=False, separators=(',', ':'))
DATA = ('/* ff-linker-data.js: what the one linker may link (LINKER-25DEC). Written by tools/linker_25dec.py from\n'
        '   discoveries.html (keeper lists: tools/stories/name_links.json, place links) and the people with a Wheel card. */\n'
        'window.FF_LINK_DATA = {"aka":%s,"links":%s,"placeAll":%s,"placeIds":%s,"plain":%s,\n"people":%s};\n'
        % (marker('NAME-ALIASES'), marker('NAME-LINKS'), PLACE_ALL, marker('PLACE-IDS'), marker('NAME-PLAIN'), people))
wr('ff-linker-data.js', DATA)

TAGS = '<script src="ff-linker-data.js"></script><script src="ff-linker.js"></script>'


def tags(t, where):
    if re.search(r'<script src="ff-linker\.js(\?v=\w+)?">', t):
        return t
    m = re.search(r'<script src="discoveries-data\.js[^"]*"></script>', t)
    if m:
        return t[:m.end()] + TAGS + t[m.end():]
    m = re.search(r'<script src="explore-people-data\.js[^"]*"></script>', t)
    if m:
        return t[:m.end()] + TAGS + t[m.end():]
    assert t.count('</head>') == 1, where + ': no place for the linker scripts'
    return t.replace('</head>', TAGS + '\n</head>')


# ---------------------------------------------------------------- discoveries.html
OLD_SP = '  function spText(x) {   // the story text, with the first mention of each person linked to their Wheel card\n'
NEW_SP = ('  function spText(x) { return window.FFLink ? FFLink.html(x.d, x.who, x.self, x.yr) : spTextLocal(x); }   // LINKER-25DEC: the one linking rule (ff-linker.js)\n'
          '  function spTextLocal(x) {   // the story text, with the first mention of each person linked to their Wheel card\n')
OLD_PC = """.replace(/<a class="who" href="wheel\\.html/g, '<a class="pc-n" href="wheel.html')"""
NEW_PC = """.replace(/<a class="who( ff-ln)?"( data-ln="person")? href="wheel\\.html/g, '<a class="pc-n$1"$2 href="wheel.html')"""
IDS = "pdWho(x).map(function (w) { return w[1]; }).filter(Boolean)"
GZ = [
    ("<div class=\"body\">' + x.body.map(function (t) { return '<p>' + ppText(t) + '</p>'",
     "<div class=\"body\">' + ppParas(x).map(function (t) { return '<p>' + t + '</p>'"),
    ("(x.cap ? '<p class=\"pp-note\">' + esc(x.cap) + '</p>' : '')",
     "(x.cap ? '<p class=\"pp-note\">' + spText({ d: x.cap, who: " + IDS + ", yr: x.y }) + '</p>' : '')"),
    ("(x.body || []).map(function (t) { return '<p>' + esc(t) + '</p>'; }).join('')",
     "(window.FFLink ? FFLink.paras(x.body || [], " + IDS + ", '', x.y) : (x.body || []).map(esc)).map(function (t) { return '<p>' + t + '</p>'; }).join('')"),
    ("(held ? '<p>' + esc(x.cap || '') + '</p>",
     "(held ? '<p>' + spText({ d: x.cap || '', who: " + IDS + ", yr: x.y }) + '</p>"),
    ("  function ppText(t) { var h = esc(t); return papers.hl ? h.replace(PP_NAMES, '<mark>$1</mark>') : h; }\n",
     "  function ppText(t) { var h = esc(t); return papers.hl ? h.replace(PP_NAMES, '<mark>$1</mark>') : h; }\n"
     "  function ppParas(x) { return papers.hl || !window.FFLink ? x.body.map(function (t) { return ppText(t); }) : FFLink.paras(x.body, " + IDS + ", '', x.y); }   // LINKER-25DEC: the article is one text\n"),
]
PREV = "pdWho(x).map(function (w) { return w[1]; }).filter(Boolean)"
YR = [   # earlier runs wrote these lines without the text's year (06 F-lr-a): move them on first
    ("FFLink.html(x.d, x.who, x.self, x.yr || x.y) : spTextLocal(x)", "FFLink.html(x.d, x.who, x.self, x.yr) : spTextLocal(x)"),
    ("FFLink.html(x.d, x.who, x.self) : spTextLocal(x)", "FFLink.html(x.d, x.who, x.self, x.yr) : spTextLocal(x)"),
    ("spText({ d: x.cap, who: " + PREV + " })", "spText({ d: x.cap, who: " + PREV + ", yr: x.y })"),
    ("spText({ d: x.cap || '', who: " + PREV + " })", "spText({ d: x.cap || '', who: " + PREV + ", yr: x.y })"),
    ("FFLink.paras(x.body || [], " + PREV + ")", "FFLink.paras(x.body || [], " + PREV + ", '', x.y)"),
    ("FFLink.paras(x.body, " + PREV + ")", "FFLink.paras(x.body, " + PREV + ", '', x.y)"),
]
PC_YR = [   # the paper and record cards pass their year too
    ("  function pcText(t, ids) {", "  function pcText(t, ids, yr) {"),
    ("    return spText({ d: String(t || ''), who: ids || [] }).replace(", "    return spText({ d: String(t || ''), who: ids || [], yr: yr }).replace("),
    ("(d.c ? pcText(d.c, ids) : '')", "(d.c ? pcText(d.c, ids, d.y || (d.x && d.x.y)) : '')"),
]
for o, n in YR:
    disc = disc.replace(o, n)
for o, n in PC_YR:
    disc = sub1(disc, o, n, 'discoveries pcText year', need=False)
d = disc
d = sub1(d, OLD_SP, NEW_SP, 'discoveries spText')
d = sub1(d, OLD_PC, NEW_PC, 'discoveries pcText')
for o, n in GZ:
    d = sub1(d, o, n, 'discoveries Gazette')
d = tags(d, 'discoveries.html')
wr('discoveries.html', d)

# the generators that write those blocks keep the same lines
for p, pairs in (('tools/stories/story_people.py', [(OLD_SP, NEW_SP)]), ('tools/papers_daily_15dec.py', [(OLD_PC, NEW_PC)])):
    if os.path.exists(os.path.join(ROOT, p)):
        t = rd(p)
        t = t.replace(YR[0][0], YR[0][1]).replace(YR[1][0], YR[1][1])
        for o, n in pairs + PC_YR:
            t = sub1(t, o, n, p, need=False)
        wr(p, t)

# ---------------------------------------------------------------- Wheel pages: card notes
OLD_NOTE = '    function ffNoteHtml(str) {\n      let h = escapeHtml(ffVisitorText(str));\n'
NEW_NOTE = ('    function ffNoteHtml(str, pid) {\n'
            '      if (window.FFLink && pid !== false) return FFLink.html(ffVisitorText(str), [], pid || \'\');   // LINKER-25DEC: the one linking rule (ff-linker.js)\n'
            '      let h = escapeHtml(ffVisitorText(str));\n')
for p in sorted(glob.glob(os.path.join(ROOT, 'wheel*.html'))):
    p = os.path.basename(p)
    t = rd(p)
    if OLD_NOTE not in t and NEW_NOTE not in t:
        continue
    t = sub1(t, OLD_NOTE, NEW_NOTE, p)
    # prose fields link; source lines stay as written
    t = re.sub(r'ffNoteHtml\((window\.FFPlace \? FFPlace\.prose\((p|m)\.(notes|proofNote)\) : \2\.\3)\)', r'ffNoteHtml(\1, p.pid)', t)
    t = t.replace('ffNoteHtml(p.source)', 'ffNoteHtml(p.source, false)')
    t = tags(t, p)
    wr(p, t)

# ---------------------------------------------------------------- StoryMap: map and Timeline text
if os.path.exists(os.path.join(ROOT, 'storymap.html')):
    t = rd('storymap.html')
    OLD_SM = "      if (!m || !html) return html || '';\n"
    NEW_SM = ("      if (window.FFLink && html) return FFLink.html(String(html).replace(/&lt;/g, '<').replace(/&gt;/g, '>').replace(/&quot;/g, '\"').replace(/&amp;/g, '&'), m ? Object.values(m) : []);   // LINKER-25DEC\n"
              + OLD_SM)
    t = sub1(t, OLD_SM, NEW_SM, 'storymap')
    if not re.search(r'<script src="ff-linker\.js(\?v=\w+)?">', t):
        m = re.search(r'<script src="explore-people-data\.js[^"]*"></script>', t)
        t = t[:m.end()] + TAGS + t[m.end():]
    wr('storymap.html', t)

# ---------------------------------------------------------------- Cards: the card stories
if os.path.exists(os.path.join(ROOT, 'cards.html')):
    t = rd('cards.html')
    OLD_CD = "  function links(t) { return esc(t)"
    NEW_CD = ("  function links(t) { if (window.FFLink) { var ids = []; return FFLink.html(String(t || '').replace(/\\[\\[(P\\d+)\\|([^\\]]+)\\]\\]/g, function (m, pid, nm) { ids.push(pid); return nm; }), ids); }   // LINKER-25DEC\n"
              "    return esc(t)")
    t = sub1(t, OLD_CD, NEW_CD, 'cards')
    t = tags(t, 'cards.html')
    wr('cards.html', t)

# ---------------------------------------------------------------- Calendar: card text, names and places
if os.path.exists(os.path.join(ROOT, 'calendar.html')):
    t = rd('calendar.html')
    OLD_CP = "function calPlace(pl) { const pp = CAL_PLACE_IDS[pl]; return pp ? `<a href=\"storymap.html?place=${encodeURIComponent(pp[0])}&amp;branch=${encodeURIComponent(pp[1])}\" title=\"Show on the family map\">${esc(pl)}</a>` : esc(pl); }"
    NEW_CP = ("function calPlace(pl) { const pp = CAL_PLACE_IDS[pl]; return pp ? `<a class=\"ff-ln\" data-ln=\"place\" href=\"storymap.html?place=${encodeURIComponent(pp[0])}&amp;branch=${encodeURIComponent(pp[1])}\" title=\"Show on the family map\">${esc(pl)}</a>` : window.FFLink ? FFLink.html(pl, []) : esc(pl); }   // LINKER-25DEC: else the place phrase links to its state on the map\n"
              "function calText(s, e) { return window.FFLink ? FFLink.html(s, e.p.map((p) => p[1]).filter(Boolean)) : esc(s); }   // LINKER-25DEC")
    t = sub1(t, OLD_CP, NEW_CP, 'calendar calPlace')
    OLD_WHO = "`<a href=\"wheel.html?person=${esc(p[1])}\" title=\"Open on the Wheel\">"
    NEW_WHO = "`<a class=\"ff-ln\" data-ln=\"person\" href=\"wheel.html?person=${esc(p[1])}\" title=\"Open on the Wheel\">"
    if OLD_WHO in t:
        t = t.replace(OLD_WHO, NEW_WHO)
    if 'CAL-DAY-29DEC' not in t:   # the day card is written, with its links, by calendar_day_29dec.py
     t = sub1(t, "${e.t ? `<p>${esc(e.t)}</p>` : ''}${(e.n || []).map((x) => `<div class=\"bap\">${esc(x)}</div>`).join('')}",
             "${e.t ? `<p>${calText(e.t, e)}</p>` : ''}${(e.n || []).map((x) => `<div class=\"bap\">${calText(x, e)}</div>`).join('')}", 'calendar text')
    t = tags(t, 'calendar.html')
    wr('calendar.html', t)

# ---------------------------------------------------------------- Mysteries and journey stops: text already on the page
IDS_JS = "function (r) { return r ? [].map.call(r.querySelectorAll('a[href*=\"person=\"]'), function (a) { return (a.getAttribute('href').match(/person=(P\\d+)/) || [])[1]; }).filter(Boolean) : []; }"
MYST = ("<script>/*LINKER-25DEC: question text follows the one linking rule (ff-linker.js)*/(function () { var ids = " + IDS_JS + ";\n"
        "  function go() { if (!window.FFLink) return; document.querySelectorAll('details.my').forEach(function (d) { var w = ids(d.querySelector('.links'));\n"
        "    d.querySelectorAll('p.inf, ul.next > li, p.my-need').forEach(function (el) { if (!el.hasAttribute('data-ln')) { el.setAttribute('data-ln', '1'); FFLink.nodes(el, w); } }); }); }\n"
        "  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', go); else go(); })();</script>\n")
JOUR = ("<script>/*LINKER-25DEC: journey stop text follows the one linking rule (ff-linker.js)*/(function () { var ids = " + IDS_JS + ";\n"
        "  function run() { if (!window.FFLink) return; document.querySelectorAll('.j-tx:not([data-ln])').forEach(function (el) { el.setAttribute('data-ln', '1');\n"
        "    var c = el.parentNode, w = null; for (var k = 0; k < 4 && c && c.querySelector && !(w = c.querySelector('.j-who')); k++) c = c.parentNode; FFLink.nodes(el, ids(w)); }); }\n"
        "  new MutationObserver(run).observe(document.documentElement, { childList: true, subtree: true }); })();</script>\n")


def body_end(t, snip, where):
    if snip.split('*/')[0] in t:
        return t
    assert t.count('</body>') == 1, where + ': </body>'
    return t.replace('</body>', snip + '</body>')


if os.path.exists(os.path.join(ROOT, 'mysteries.html')):
    t = rd('mysteries.html')
    t = body_end(tags(t, 'mysteries.html'), MYST, 'mysteries.html')
    wr('mysteries.html', t)
for p in sorted(glob.glob(os.path.join(ROOT, '*.html'))):
    p = os.path.basename(p)
    t = rd(p)
    if not re.search(r'<script src="/assets/engine/v[\d.]+/journeys\.js', t) or p.startswith('wheel'):
        continue
    t = body_end(tags(t, p), JOUR, p)
    wr(p, t)

if CHECK:
    print('up to date' if not changed else 'OUT OF DATE: ' + ', '.join(changed))
    sys.exit(1 if changed else 0)
print('changed: ' + (', '.join(changed) or 'nothing'))

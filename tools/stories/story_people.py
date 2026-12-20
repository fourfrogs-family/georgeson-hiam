#!/usr/bin/env python3
"""Make every Bookshelf story stand on its own (Halley, 13 Dec 2026).

A story opened through "Surprise me" lands cold, so the open book now shows:
  * the names in the story text linked to each person's Wheel card (first mention only);
  * "People in this story": each person's name (linked), years, and one neutral tie: spouse or
    parents, picked to connect them to the others in the story where it can be. Never a tie to
    the viewer ("Clint's great-grandmother"), because we don't know who is reading;
  * "Back then": a short piece of history with its source, when the story has one
    (tools/stories/story_context.json, keyed by story title; Research Desk checks each one first).

The same file is used in all three archives (harris-ledford-archive, georgeson-hiam,
mustermann-vandersample): change all three together.

  python3 tools/stories/story_people.py           patch discoveries.html, the build script and discoveries-data.js
  python3 tools/stories/story_people.py --check   exit 1 if anything is out of date
"""
import json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
PAGE = os.path.join(ROOT, 'discoveries.html')
DATA = os.path.join(ROOT, 'discoveries-data.js')
BUILD = os.path.join(ROOT, 'tools', 'build_discoveries.py')
CTX = os.path.join(ROOT, 'tools', 'stories', 'story_context.json')

CSS_ANCHOR = '.openbook .pic .pfoot { text-align:center; }\n'
CSS = '''/*STORY-PEOPLE-CSS*/
.openbook .page p a.who { color:inherit; text-decoration:underline; text-decoration-color:var(--c, #4a4250); text-decoration-thickness:1.5px; text-underline-offset:2px; }
.openbook .whois, .openbook .backthen { margin:12px 0 0; padding-top:10px; border-top:1px solid rgba(42,26,44,.14); }
.openbook .whois h4, .openbook .backthen h4 { margin:0 0 4px; font:600 11px/1.4 Inter,sans-serif; letter-spacing:.08em; text-transform:uppercase; color:#4a4250; }
.openbook .whois ul { list-style:none; margin:0; padding:0; }
.openbook .whois li { margin:0 0 3px; font:400 14px/1.45 Inter,sans-serif; }
.openbook .whois li a { font-weight:600; }
.openbook .whois li span { color:#4a4250; }
.openbook .backthen p { margin:0 0 4px; font-size:15px; line-height:1.5; }
.openbook .backthen .src { font:400 13px/1.45 Inter,sans-serif; color:#4a4250; }
/*STORY-PEOPLE-CSS-END*/
'''

JS_ANCHOR = '  function openBook(i, quiet) {\n'
JS = r'''  /*STORY-PEOPLE-JS: names link to the Wheel, "People in this story", "Back then" (tools/stories/story_people.py) */
  var SP_BY = {}, SP_PAR = {};
  PEOPLE.forEach(function (p) { SP_BY[p.id] = p; });
  PEOPLE.forEach(function (p) { (p.ev || []).forEach(function (e) { if (e[1] === 'child' && SP_BY[e[4]]) (SP_PAR[e[4]] = SP_PAR[e[4]] || []).push(p.id); }); });
  function spOf(p, kind) { var o = []; (p.ev || []).forEach(function (e) { if (e[1] === kind && SP_BY[e[4]] && o.indexOf(e[4]) < 0) o.push(e[4]); }); return o; }
  function spYears(p) {
    var b = p.b && p.b.y, d = p.d && p.d.y, ab = function (q) { return q && q.q === 'c' ? 'about ' : ''; };
    if (b && d) return ab(p.b) + b + '–' + ab(p.d) + d;
    if (b) return 'born ' + ab(p.b) + b;
    if (d) return 'died ' + ab(p.d) + d;
    return '';
  }
  function spLink(id) { var p = SP_BY[id]; return '<a href="wheel.html?person=' + esc(id) + '">' + esc(p.n) + '</a>'; }
  function spWord(p, f, m, n) { return p.s === 'F' ? f : p.s === 'M' ? m : n; }
  function spAnd(ids) { return ids.map(spLink).join(' and '); }
  function spTie(p, ids) {   // one neutral tie: to someone else in the story if possible, else parents, else spouse
    var wed = spOf(p, 'wed'), kids = spOf(p, 'child'), par = SP_PAR[p.id] || [];
    var others = ids.filter(function (q) { return q !== p.id; });
    var inPar = par.filter(function (q) { return others.indexOf(q) >= 0; });
    if (inPar.length) return spWord(p, 'daughter', 'son', 'child') + ' of ' + spAnd(inPar);
    for (var k = 0; k < others.length; k++) {
      if (wed.indexOf(others[k]) >= 0) return spWord(p, 'wife', 'husband', 'spouse') + ' of ' + spLink(others[k]);
      if (kids.indexOf(others[k]) >= 0) return spWord(p, 'mother', 'father', 'parent') + ' of ' + spLink(others[k]);
    }
    if (par.length) return spWord(p, 'daughter', 'son', 'child') + ' of ' + spAnd(par.slice(0, 2));
    if (wed.length) return spWord(p, 'wife', 'husband', 'spouse') + ' of ' + spLink(wed[0]);
    if (kids.length) return spWord(p, 'mother', 'father', 'parent') + ' of ' + spLink(kids[0]);
    return '';
  }
  function spForms(p) {   // ways the story text may write this person's name, longest first
    var n = String(p.n), out = [n], nick = n.match(/["(]([^")]+)[")]/), plain = n.replace(/\s*["(][^")]+[")]\s*/g, ' ').replace(/\s+/g, ' ').trim();
    var base = plain.replace(/,?\s+(Jr|Sr|II|III|IV)\.?$/, ''), w = base.split(' '), last = w[w.length - 1];   // "Isaac Hoisington Jr.": Jr. is not a name
    out.push(plain); out.push(base);
    if (nick) out.push(nick[1] + ' ' + last);
    if (w.length > 2) { out.push(w[0] + ' ' + last); out.push(w[w.length - 2] + ' ' + last); out.push(w.slice(0, -1).join(' ')); }
    // single names last ("Lucy", "Bud", "Lizzie"): used only when no one else in the story shares them
    if (nick) out.push(nick[1]);
    w.slice(0, -1).forEach(function (g) { if (/^[A-Z\u00C0-\u024F][a-z\u00C0-\u024F]{2,}$/.test(g)) out.push(g); });
    return out.filter(function (f, k) { return out.indexOf(f) === k; });
  }
  var SP_MONTHS = /^(January|February|March|April|May|June|July|August|September|October|November|December)$/;
  function spSkip(t, s, f, p) {   // a match that is not this person: "Mrs. Clitus Georgeson" is his wife; "the third of June" is a month
    var before = t.slice(Math.max(0, s - 6), s), after = t.slice(s + f.length, s + f.length + 3);
    if (p.s !== 'F' && /Mrs\.?\s$/.test(before)) return true;
    if (/^,?\sJr\b/.test(t.slice(s + f.length, s + f.length + 5))) return true;   // "Thomas Sawyer Jr." is the son
    if (/\bthe name\s$/i.test(t.slice(Math.max(0, s - 9), s))) return true;   // "bore the name Isaac Hoisington" is the name, not one man
    return SP_MONTHS.test(f) && (/((\bof|\d)\s|['"\u2018\u201C])$/.test(before) || /^\s\d/.test(after));
  }
  var SP_SURS = null, SP_TITLE = /^(Mr|Mrs|Ms|Miss|Dr|Col|Rev|Capt|Gen|Sgt|Deacon|Uncle|Aunt|Grandma|Grandpa|The|When|Then|In|On|At|By|After|Before|And|But|While|As|Of|For|To|From|With|Both|Young|Old|Little|Widow|Sister|Brother|Father|Mother)$/;
  function spSurs() { if (!SP_SURS) { SP_SURS = {}; Object.keys(SP_BY).forEach(function (k) { var p = SP_BY[k]; [String(p.n || '')].concat(String(p.on || p.otherNames || '').split(/[,;]/)).forEach(function (nm) { var w = nm.replace(/["(][^")]*[")]/g, ' ').trim().split(/\s+/); w = w.length > 1 ? w[w.length - 1] : ''; if (/^[A-Z\u00C0-\u024F][a-z\u00C0-\u024F-]{2,}$/.test(w)) SP_SURS[w] = 1; }); }); } return SP_SURS; }
  function spOne(a, b) { if (a.length < b.length) { var c = a; a = b; b = c; } for (var i = 0; i < b.length && a[i] === b[i]; i++); return a.slice(i + 1) === b.slice(i); }
  function spSur(w) { var s = spSurs(); return !!s[w] || (w.length >= 6 && Object.keys(s).some(function (k) { return k.length >= 6 && Math.abs(k.length - w.length) === 1 && spOne(k, w); })); }   // "Georgson" is a spelling of "Georgeson"
  function spMine(w, mine) { return mine.indexOf(w) >= 0 || new RegExp('(^|\\s)' + w.charAt(0) + '\\.(\\s|$)').test(mine); }   // "Josef" is the "J." in "Clitus J. Georgeson"
  function spOther(t, s, e, f, p) {   // 06 F-sf-d: "Johann" inside "Johann Georg Mustermann" is someone else when "Georg" is not one of this person's names
    if (f.indexOf(' ') >= 0) return false;
    var mine = String(p.n || '') + ' ' + String(p.on || p.otherNames || ''), pw = (t.slice(0, s).match(/([A-Z\u00C0-\u024F][A-Za-z\u00C0-\u024F'\u2019]*)\.? $/) || [])[1];
    if (pw && !SP_TITLE.test(pw) && !spMine(pw, mine)) return true;
    var nx = t.slice(e).match(/^ ([A-Z\u00C0-\u024F][a-z\u00C0-\u024F]+) ([A-Z\u00C0-\u024F][a-z\u00C0-\u024F-]+)/);
    return !!(nx && !spMine(nx[1], mine) && !spSur(nx[1]) && spSur(nx[2]));
  }
  function spText(x) {   // the story text, with the first mention of each person linked to their Wheel card
    var t = String(x.d || ''), ids = (x.who || []).filter(function (id) { return SP_BY[id]; }), forms = [], owner = {};
    ids.forEach(function (id) { spForms(SP_BY[id]).forEach(function (f) { if (owner[f] && owner[f] !== id) owner[f] = '-'; else owner[f] = id; forms.push(f); }); });
    forms = forms.filter(function (f, k) { return owner[f] !== '-' && forms.indexOf(f) === k; }).sort(function (a, b) { return b.length - a.length; });
    var hits = [], done = {};
    forms.forEach(function (f) {
      var id = owner[f]; if (done[id]) return;
      var re = new RegExp('(^|[^A-Za-zÀ-ɏ])(' + f.replace(/[.*+?^${}()|[\]\\]/g, '\\$&') + ')(?![A-Za-zÀ-ɏ])', 'g'), m;
      while ((m = re.exec(t)) && (spSkip(t, m.index + m[1].length, f, SP_BY[id]) || spOther(t, m.index + m[1].length, m.index + m[0].length, f, SP_BY[id]))) {}
      if (!m) return;
      var s = m.index + m[1].length, e = s + m[2].length;
      var nx = f.indexOf(' ') < 0 && t.slice(e).match(/^ ([A-Z\u00C0-\u024F][a-z\u00C0-\u024F-]+)(?: ([A-Z\u00C0-\u024F][a-z\u00C0-\u024F-]+))?/), mn = String(SP_BY[id].n || '') + ' ' + String(SP_BY[id].on || SP_BY[id].otherNames || '');   // Halley 19 Dec: a first name followed by a family surname links as the whole name ("Margaret Hoisington", "Anna Berg's")
      if (nx && spSur(nx[1])) e += nx[1].length + 1;
      else if (nx && nx[2] && spMine(nx[1], mn) && spSur(nx[2])) e += nx[0].length;   // "Clitus Josef Georgsen"
      if (hits.some(function (h) { return s < h[1] && e > h[0]; })) return;
      hits.push([s, e, id]); done[id] = 1;
    });
    hits.sort(function (a, b) { return a[0] - b[0]; });
    var html = '', at = 0;
    hits.forEach(function (h) { html += esc(t.slice(at, h[0])) + '<a class="who" href="wheel.html?person=' + esc(h[2]) + '">' + esc(t.slice(h[0], h[1])) + '</a>'; at = h[1]; });
    return html + esc(t.slice(at));
  }
  function spWho(x) {
    var ids = (x.who || []).filter(function (id) { return SP_BY[id]; });
    if (!ids.length) return '';
    return '<div class="whois"><h4>People in this story</h4><ul>' + ids.map(function (id) {
      var p = SP_BY[id], y = spYears(p), t = spTie(p, ids), bits = [y, t].filter(Boolean).join(', ');
      return '<li>' + spLink(id) + (bits ? ' <span>(' + bits + ')</span>' : '') + '</li>';
    }).join('') + '</ul></div>';
  }
  function spBack(x) {
    if (!x.ctx) return '';
    var src = (x.src || []).filter(function (s) { return s && s[0]; });
    return '<div class="backthen"><h4>Back then</h4><p>' + esc(x.ctx) + '</p>' + (src.length ? '<p class="src">Source: ' + src.map(function (s) {
      return s[1] ? '<a href="' + esc(s[1]) + '" target="_blank" rel="noopener">' + esc(s[0]) + '</a>' : esc(s[0]);
    }).join('; ') + '</p>' : '') + '</div>';
  }
  /*STORY-PEOPLE-JS-END*/
'''

OLD_BODY = "(x.pl ? '<div class=\"where\">' + PIN + '<span>' + esc(x.pl) + '</span></div>' : '') + '<p>' + esc(x.d) + '</p><div class=\"pfoot k\">'"
NEW_BODY = "(x.pl ? '<div class=\"where\">' + PIN + '<span>' + esc(x.pl) + '</span></div>' : '') + '<p>' + spText(x) + '</p>' + spWho(x) + spBack(x) + '<div class=\"pfoot k\">'"

BUILD_ANCHOR = "        f.write('window.DISCOVERY_STORIES=' + json.dumps(stories, ensure_ascii=False, separators=(',', ':')) + ';\\n')\n"
BUILD_HOOK = '''        # "Back then" history notes for stories (tools/stories/story_context.json, Research Desk-checked; story_people.py)
        _ctx_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'stories', 'story_context.json')
        if os.path.exists(_ctx_path):
            _ctx = json.load(open(_ctx_path, encoding='utf-8')).get('stories', {})
            for _s in stories:
                _c = _ctx.get(_s.get('t'))
                if _c and _c.get('ctx'):
                    _s['ctx'] = _c['ctx']
                    _s['src'] = _c.get('src', [])
'''


def patch_page(s):
    if '/*STORY-PEOPLE-CSS*/' in s:
        s = re.sub(r'/\*STORY-PEOPLE-CSS\*/.*?/\*STORY-PEOPLE-CSS-END\*/\n', lambda m: CSS, s, flags=re.S)
    else:
        assert s.count(CSS_ANCHOR) == 1, 'CSS anchor not found once'
        s = s.replace(CSS_ANCHOR, CSS_ANCHOR + CSS)
    if '/*STORY-PEOPLE-JS' in s:
        s = re.sub(r'  /\*STORY-PEOPLE-JS:.*?/\*STORY-PEOPLE-JS-END\*/\n', lambda m: JS, s, flags=re.S)
    else:
        assert s.count(JS_ANCHOR) == 1, 'openBook not found once'
        s = s.replace(JS_ANCHOR, JS + JS_ANCHOR)
    if NEW_BODY not in s and "'<p>' + spText(x) + '</p>' + spWho(x) + spBack(x)" not in s:   # story_sources.py may have changed the place line since
        assert s.count(OLD_BODY) == 1, 'story body line not found once'
        s = s.replace(OLD_BODY, NEW_BODY)
    return s


def patch_build(s):
    if '"Back then" history notes for stories' in s:
        return s
    assert s.count(BUILD_ANCHOR) == 1, 'build write line not found once'
    if not re.search(r'^import .*\bos\b', s, re.M):
        s = s.replace('import json', 'import json, os', 1)
    return s.replace(BUILD_ANCHOR, BUILD_HOOK + BUILD_ANCHOR)


def load_ctx():
    if not os.path.exists(CTX):
        return {}
    d = json.load(open(CTX, encoding='utf-8'))
    return d.get('stories', {})


def patch_data(s, ctx):
    m = re.search(r'window\.DISCOVERY_STORIES=(\[.*?\]);\n', s, re.S)
    assert m, 'DISCOVERY_STORIES not found'
    stories = json.loads(m.group(1))
    titles = {x['t'] for x in stories}
    unknown = [t for t in ctx if t not in titles]
    if unknown:
        sys.exit('story_context.json names stories that are not on the shelf: ' + '; '.join(unknown))
    for x in stories:
        x.pop('ctx', None); x.pop('src', None)
        c = ctx.get(x['t'])
        if c and c.get('ctx'):
            x['ctx'] = c['ctx']
            x['src'] = c.get('src', [])
    body = 'window.DISCOVERY_STORIES=' + json.dumps(stories, ensure_ascii=False, separators=(',', ':')) + ';\n'
    return s[:m.start()] + body + s[m.end():]


def out_of_life(s):
    """Story people whose lifespan does not reach the story's year (06, 13 Dec 2026: a 1846 story named a
    Konrad who died in 1798). Listed for a person to look at; a story may rightly name someone long dead."""
    def get(name):
        m = re.search(r'window\.' + name + r'=(\[.*?\]);\n', s, re.S)
        return json.loads(m.group(1)) if m else []
    people = {p['id']: p for p in get('DISCOVERY_PEOPLE')}
    out = []
    for x in get('DISCOVERY_STORIES'):
        y = x.get('y')
        for pid in x.get('who') or []:
            p = people.get(pid)
            if not p or not isinstance(y, int):
                continue
            b = (p.get('b') or {}).get('y'); d = (p.get('d') or {}).get('y')
            if (b and b > y) or (d and d < y):
                out.append('%s (%s): %s %s, %s-%s' % (x.get('t'), y, pid, p.get('n'), b or '?', d or ''))
    return out


def main():
    check = '--check' in sys.argv
    for w in out_of_life(open(DATA, encoding='utf-8').read()):
        print('look at (story year outside this life): ' + w)
    ctx = load_ctx()
    jobs = [(PAGE, patch_page), (BUILD, patch_build), (DATA, lambda s: patch_data(s, ctx))]
    stale = []
    for path, fn in jobs:
        old = open(path, encoding='utf-8').read()
        new = fn(old)
        if new != old:
            stale.append(os.path.relpath(path, ROOT))
            if not check:
                open(path, 'w', encoding='utf-8').write(new)
    if check:
        print('out of date: ' + ', '.join(stale) if stale else 'up to date')
        sys.exit(1 if stale else 0)
    print('updated: ' + ', '.join(stale) if stale else 'nothing to change')


if __name__ == '__main__':
    main()

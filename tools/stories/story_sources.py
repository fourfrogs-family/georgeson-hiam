#!/usr/bin/env python3
"""A plain "Source" button on every open Bookshelf book (Halley, 14 Dec 2026).

Visitor text stays plain: source lines such as "(As told by ... , 1999.)" come out of the story text,
and each open book gets one small "Source" button, in the same place and at the same size on every story
(the row under the title). It opens a short "Where this story comes from" note.

Where the note comes from, in order:
  1. tools/stories/story_sources.json "stories": {title: [[line, url], ...]}   (url may be "": no link)
  2. the story's own pictures: each picture's title + its "sx" source line, with "See the record",
     which opens that picture in the viewer (a copy of the record itself)
  3. the archive's "default" line in the same file.
A copy of a letter or record is linked only when it may be shown publicly (share status in the sheet).
Private family letters (living people named, or the family has not agreed) get a plain line and no link.

The same file is used in harris-ledford-archive, georgeson-hiam and mustermann-vandersample: change all three together.
  python3 tools/stories/story_sources.py           apply
  python3 tools/stories/story_sources.py --check   exit 1 if anything is out of date, or an inline source line is left
"""
import json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
PAGE = os.path.join(ROOT, 'discoveries.html')
DATA = os.path.join(ROOT, 'discoveries-data.js')
BUILD = os.path.join(ROOT, 'tools', 'build_discoveries.py')
CONF = os.path.join(ROOT, 'tools', 'stories', 'story_sources.json')
INLINE = re.compile(r'\s?\((?:As told|Told) by [^)]{3,200}\)')
TEXT_EXT = ('.html', '.js', '.json', '.py', '.md', '.csv', '.txt')

CSS_ANCHOR = '/*STORY-PEOPLE-CSS-END*/\n'
CSS = '''/*STORY-SOURCE-CSS: the "Source" button on an open book (tools/stories/story_sources.py) */
.openbook .page { position:relative; }
.openbook .page > h3 { padding-right:84px; }   /* the button sits at the title's right, so it never takes a row of its own (06 L-ss-c) */
.openbook .where > .ss-btn { position:absolute; top:4px; right:0; margin:0; min-height:28px; padding:3px 12px; border:1px solid #8a7f8c; border-radius:999px; background:transparent; color:#4a4250; font:600 12px/1.2 Inter,sans-serif; letter-spacing:.04em; cursor:pointer; }
.openbook .where > .ss-btn::after { content:''; position:absolute; inset:-8px -4px; }
.openbook .where > .ss-btn:hover, .openbook .where > .ss-btn[aria-expanded="true"] { background:#f1ebdf; border-color:#4a4250; }
.openbook .where > .ss-btn:focus-visible { outline:3px solid #2a1a2c; outline-offset:2px; }
.openbook .where > .ss-pop { position:absolute; top:42px; right:0; z-index:6; width:min(360px, 100%); padding:12px 14px; background:#FFFDF8; border:1px solid #cfc3ae; border-radius:8px; box-shadow:0 12px 28px -12px rgba(42,26,44,.45); color:#2a1a2c; font:400 14px/1.45 Inter,sans-serif; text-transform:none; letter-spacing:0; }
.openbook .where > .ss-pop[hidden] { display:none; }
.openbook .where > .ss-pop h4 { margin:0 0 6px; font:600 12px/1.3 Inter,sans-serif; letter-spacing:.07em; text-transform:uppercase; color:#4a4250; }
.openbook .where > .ss-pop p { margin:0 0 6px; }
.openbook .where > .ss-pop p:last-child { margin-bottom:0; }
.openbook .where > .ss-pop a, .openbook .where > .ss-pop .ss-see { display:inline-block; margin-left:4px; padding:0; border:0; background:none; color:#2a1a2c; font:600 14px/1.45 Inter,sans-serif; text-decoration:underline; text-underline-offset:2px; cursor:pointer; }
@media (max-width:640px) {   /* a phone: the button goes back into the place row, so long titles keep the full width (06 L-ss-e) */
  .openbook .page > h3 { padding-right:0; }
  .openbook .page > .where { position:relative; }
  .openbook .where > .ss-btn { position:relative; top:auto; order:9; margin-left:auto; }
  .openbook .where > .ss-pop { top:calc(100% + 8px); }
}
/*STORY-SOURCE-CSS-END*/
'''

JS_ANCHOR = '  /*STORY-PEOPLE-JS-END*/\n'
JS_TMPL = '''  /*STORY-SOURCE-JS: a plain "Source" button on every open book (tools/stories/story_sources.py) */
  var SS_DEFAULT = %s;
  function ssList(x) {
    if (x.so && x.so.length) return x.so.map(function (s) { return { t: s[0], u: s[1] || '' }; });
    var out = [], seen = {};
    (x.f || []).forEach(function (f, n) {
      var sx = String(f.sx || '').replace(/^Source:\\s*/, '').trim(); if (!sx) return;
      var t = (f.t ? f.t.replace(/[.\\s]+$/, '') + '. ' : '') + sx;
      if (seen[t]) return; seen[t] = 1; out.push({ t: t, pic: n });
    });
    return out.length ? out : [{ t: SS_DEFAULT }];
  }
  function ssHtml(x) {
    return '<button type="button" class="ss-btn" aria-expanded="false" aria-controls="ss-pop">Source</button>' +
      '<div class="ss-pop" id="ss-pop" role="region" aria-label="Where this story comes from" hidden><h4>Where this story comes from</h4>' + ssList(x).map(function (s) {
        return '<p>' + esc(s.t) + (s.u ? ' <a href="' + esc(s.u) + '">See the record</a>' : '') +
          (s.pic != null ? ' <button type="button" class="ss-see" data-view-pic="' + s.pic + '">See the record</button>' : '') + '</p>';
      }).join('') + '</div>';
  }
  function ssShow(on) {
    var b = document.querySelector('#bookstage .ss-btn'), p = document.getElementById('ss-pop');
    if (!b || !p) return;
    p.hidden = !on; b.setAttribute('aria-expanded', String(on));
  }
  document.addEventListener('click', function (e) {
    if (e.target.closest('.ss-btn')) { var p = document.getElementById('ss-pop'); ssShow(!!(p && p.hidden)); return; }
    var see = e.target.closest('.ss-see');
    if (see && shelf.open >= 0) {   // the note closes as the record opens; closing the viewer comes back to Source (06 F-ss-a)
      e.stopImmediatePropagation(); ssShow(false);
      var st = shelf.list[shelf.open]; openViewer(st.f, +see.getAttribute('data-view-pic'), col(st.b), document.querySelector('#bookstage .ss-btn'));
      return;
    }
    if (!e.target.closest('.ss-pop')) ssShow(false);
  });
  window.addEventListener('keydown', function (e) {   // Escape closes the note first, then (next press) the book
    var p = document.getElementById('ss-pop'), v = document.getElementById('viewer');
    if (v && !v.hidden) return;   // the viewer is on top: its own Escape comes first
    if (e.key === 'Escape' && p && !p.hidden) { e.stopPropagation(); e.preventDefault(); ssShow(false); var b = document.querySelector('#bookstage .ss-btn'); if (b) b.focus(); }
  }, true);
  /*STORY-SOURCE-JS-END*/
'''

OLD_WHERE = "(x.pl ? '<div class=\"where\">' + PIN + '<span>' + esc(x.pl) + '</span></div>' : '')"
NEW_WHERE = "'<div class=\"where\">' + (x.pl ? PIN + '<span>' + esc(x.pl) + '</span>' : '') + ssHtml(x) + '</div>'"

BUILD_ANCHOR = "        f.write('window.DISCOVERY_STORIES=' + json.dumps(stories, ensure_ascii=False, separators=(',', ':')) + ';\\n')\n"
BUILD_HOOK = '''        # "Source" notes for stories (tools/stories/story_sources.json; story_sources.py)
        _so_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'stories', 'story_sources.json')
        if os.path.exists(_so_path):
            _so = json.load(open(_so_path, encoding='utf-8')).get('stories', {})
            for _s in stories:
                if _so.get(_s.get('t')):
                    _s['so'] = _so[_s['t']]
'''


def conf():
    return json.load(open(CONF, encoding='utf-8'))


def patch_page(s, c):
    js = JS_TMPL % json.dumps(c['default'], ensure_ascii=False)
    if '/*STORY-SOURCE-CSS' in s:
        s = re.sub(r'/\*STORY-SOURCE-CSS:.*?/\*STORY-SOURCE-CSS-END\*/\n', lambda m: CSS, s, flags=re.S)
    else:
        assert s.count(CSS_ANCHOR) == 1, 'CSS anchor not found once'
        s = s.replace(CSS_ANCHOR, CSS_ANCHOR + CSS)
    if '/*STORY-SOURCE-JS' in s:
        s = re.sub(r'  /\*STORY-SOURCE-JS:.*?/\*STORY-SOURCE-JS-END\*/\n', lambda m: js, s, flags=re.S)
    else:
        assert s.count(JS_ANCHOR) == 1, 'story-people JS end not found once'
        s = s.replace(JS_ANCHOR, JS_ANCHOR + js)
    if NEW_WHERE not in s:
        assert s.count(OLD_WHERE) == 1, 'open-book place line not found once'
        s = s.replace(OLD_WHERE, NEW_WHERE)
    return patch_rerender(s)


RS_A = "    shelf.list = (window.DISCOVERY_STORIES || []).filter(function (x) { return has(x.b); });\n"
RS_A2 = "    var wasOpen = shelf.open >= 0 && document.querySelector('#bookstage .openbook') ? shelf.list[shelf.open] : null;   // a re-render keeps the open book (06 F-ss-b: ?book= links)\n"
RS_B = "    order.forEach(function (k) { groups[k].forEach(function (x, n) { shelf.list.push(x); shelf.label.push(n ? '' : k); }); });\n"
RS_B2 = "    if (wasOpen) { shelf.open = shelf.list.indexOf(wasOpen); if (shelf.open < 0) closeBook(false); }\n"


def patch_rerender(s):
    if RS_A2 not in s:
        assert s.count(RS_A) == 1 and s.count(RS_B) == 1, 'renderStories lines not found once'
        s = s.replace(RS_A, RS_A2 + RS_A).replace(RS_B, RS_B + RS_B2)
    return s


def patch_build(s, c):
    if '"Source" notes for stories' in s:
        return s
    assert s.count(BUILD_ANCHOR) == 1, 'build write line not found once'
    if not re.search(r'^import .*\bos\b', s, re.M):
        s = s.replace('import json', 'import json, os', 1)
    return s.replace(BUILD_ANCHOR, BUILD_HOOK + BUILD_ANCHOR)


def patch_data(s, c):
    m = re.search(r'window\.DISCOVERY_STORIES=(\[.*?\]);\n', s, re.S)
    assert m, 'DISCOVERY_STORIES not found'
    stories = json.loads(m.group(1))
    so = c.get('stories', {})
    unknown = [t for t in so if t not in {x['t'] for x in stories}]
    if unknown:
        sys.exit('story_sources.json names stories that are not on the shelf: ' + '; '.join(unknown))
    for x in stories:
        if so.get(x['t']):
            x['so'] = so[x['t']]   # set in place, so the order of keys stays put (story_people.py also rewrites this list)
        else:
            x.pop('so', None)
    body = 'window.DISCOVERY_STORIES=' + json.dumps(stories, ensure_ascii=False, separators=(',', ':')) + ';\n'
    return s[:m.start()] + body + s[m.end():]


def text_files():
    for d, dirs, files in os.walk(ROOT):
        dirs[:] = [x for x in dirs if x not in ('.git', 'node_modules', 'images', 'vendor')]
        for f in files:
            p = os.path.join(d, f)
            if f.endswith(TEXT_EXT) and os.path.abspath(p) != os.path.abspath(CONF) and os.path.abspath(p) != os.path.abspath(__file__):
                yield p


def strip_inline(s):
    return INLINE.sub('', s)


def main():
    check = '--check' in sys.argv
    c = conf()
    stale = []
    for path, fn in [(PAGE, patch_page), (BUILD, patch_build), (DATA, patch_data)]:
        old = open(path, encoding='utf-8').read()
        new = fn(old, c)
        if new != old:
            stale.append(os.path.relpath(path, ROOT))
            if not check:
                open(path, 'w', encoding='utf-8').write(new)
    left = []
    for p in text_files():
        try:
            old = open(p, encoding='utf-8').read()
        except UnicodeDecodeError:
            continue
        if not INLINE.search(old):
            continue
        left.append(os.path.relpath(p, ROOT))
        if not check:
            open(p, 'w', encoding='utf-8').write(strip_inline(old))
    if check:
        if left:
            print('inline source lines left in: ' + ', '.join(left))
        print('out of date: ' + ', '.join(stale) if stale else 'up to date')
        sys.exit(1 if (stale or left) else 0)
    print('updated: ' + ', '.join(stale + left) if (stale or left) else 'nothing to change')


if __name__ == '__main__':
    main()

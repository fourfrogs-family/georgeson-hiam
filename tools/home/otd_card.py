"""On this day card (home page) + steady StoryMap header.
usage: python3 otd_card.py index.html [storymap.html]
- index: card text centred against the date leaf, a plain-English verb for every
  event type, the place (or the record note) on a quiet second line, and a
  'Full calendar' link on the right.
- storymap: the branch pills sit at the same height as on the Wheel (no hop when
  you switch pages)."""
import sys, re
CSS = """<style id="otd-tidy-css">
  #otd{align-items:center;gap:16px;padding:14px 18px 14px 14px}
  #otd .leaf{align-self:center}
  #otd .lab{margin:0 0 6px}
  #otd .ln{margin:0;padding-left:15px}
  #otd .ln i{margin-left:-15px}
  #otd .ln + .ln{margin-top:8px}
  #otd .ln .sub{display:block;margin:1px 0 0;font-size:13px;line-height:1.35;color:var(--muted)}
  #otd .more{flex:none;align-self:center;font:600 13px/1 Inter,system-ui,sans-serif;color:var(--ink);text-decoration:none;white-space:nowrap;padding:9px 12px;border:1px solid var(--hair);border-radius:999px;background:#fff}
  #otd .more:hover{border-color:var(--ink)}
  @media(max-width:640px){#otd{flex-wrap:wrap;gap:12px}#otd .lines{flex:1 1 0}#otd .more{flex:1 0 100%;text-align:center}}
</style>"""
HDR = """<style id="hdr-steady-css">
  /* pills sit where they sit on the Wheel, so switching pages does not hop */
  @media(max-width:1199px){body>header.shrink-0{align-content:flex-start}}
  @media(min-width:1200px){body>header.shrink-0>[role=tablist]{margin-top:-2px}}
</style>"""
def put(src, block, bid):
    src = re.sub(r'<style id="%s">.*?</style>\n?' % bid, '', src, flags=re.S)
    return src.replace('</head>', block + '\n</head>', 1)
def index(path):
    s = open(path).read()
    s = put(s, CSS, 'otd-tidy-css')
    old_sec = '<span class="lines"><span class="lab" style="display:block">On this day in the family</span><span id="otd-list"></span></span>'
    new_sec = old_sec + '\n      <a class="more" id="otd-more" href="calendar.html">Full calendar &rarr;</a>'
    if 'id="otd-more"' not in s:
        assert old_sec in s; s = s.replace(old_sec, new_sec, 1)
    a = "Engagement: ['was engaged', 'were engaged'],"
    b = a + " 'Declaration of intention': ['took the first step toward citizenship', 'took the first step toward citizenship'], Land: ['was granted land', 'were granted land'], 'Birth and death': ['was born and died the same day', 'were born and died the same day'], Census: ['was counted in the census', 'were counted in the census'], Military: ['served', 'served'], Milestone: ['', ''],"
    if 'Declaration of intention' not in s.split('var VERB')[1][:900]:
        assert a in s; s = s.replace(a, b, 1)
    o1 = "var text = v ? who + ' ' + v[e.p.length > 1 ? 1 : 0] : esc(e.e) + ': ' + who;"
    n1 = ("var vb = v ? v[e.p.length > 1 ? 1 : 0] : '', note = (e.e === 'Military' || e.e === 'Milestone') && e.t ? e.t : e.pl;\n"
          "    var text = (vb && e.e !== 'Military') ? who + ' ' + vb : who;\n"
          "    if (note && note.length > 110) note = note.slice(0, 107).replace(/[ ,;]+\\S*$/, '') + '\\u2026';\n"
          "    text += note ? '<span class=\"sub\">' + esc(note) + '</span>' : '';")
    if o1 in s: s = s.replace(o1, n1, 1)
    o2 = "document.getElementById('otd-dd').textContent = d;"
    n2 = o2 + "\n  document.getElementById('otd-more').href = 'calendar.html?d=' + m + '-' + d;"
    if 'otd-more\').href' not in s:
        assert o2 in s; s = s.replace(o2, n2, 1)
    open(path, 'w').write(s)
def storymap(path):
    s = open(path).read(); s = put(s, HDR, 'hdr-steady-css'); open(path, 'w').write(s)
if __name__ == '__main__':
    for p in sys.argv[1:]:
        (storymap if 'storymap' in p else index)(p); print('ok', p)

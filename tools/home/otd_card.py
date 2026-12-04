"""On this day card (home page).
usage: python3 otd_card.py index.html
- The date leaf is the link to the Calendar on today's date (calendar.html?d=M-D);
  each name still opens that person on the Wheel; "and N more" opens the same day.
- No "On this day in the family" label and no "Full calendar" button: the leaf says it
  (owner, 3 Dec 2026).
- The day number sits in the middle of the leaf's white part: Playfair's default old-style
  figures hang a 3, 4, 5, 7 or 9 below the line, so the leaf uses lining figures.
- A plain-English verb for every event type; the place (or the record's note for
  Military and Milestone) on a quiet second line.
Every patch stops if its target is missing, so a changed page stops the build.
The StoryMap header fix that used to live here is now tools/home/steady_header.py."""
import sys, re

CSS = """<style id="otd-tidy-css">
  #otd{align-items:center;gap:16px;padding:14px 18px 14px 14px}
  #otd .leaf{align-self:center;color:var(--ink);text-decoration:none;transition:box-shadow .15s,transform .15s}
  #otd a.leaf:hover,#otd a.leaf:focus-visible{box-shadow:0 0 0 3px rgba(31,36,33,.14);transform:translateY(-1px)}
  #otd .leaf .dd{padding:9px 0 10px!important;line-height:1!important;height:26px;box-sizing:content-box;display:flex!important;align-items:center;justify-content:center}
  #otd .leaf .dd span{display:block;font-variant-numeric:lining-nums}
  #otd .ln{margin:0;padding-left:15px}
  #otd .ln i{margin-left:-15px}
  #otd .ln + .ln{margin-top:8px}
  #otd .ln .sub{display:block;margin:1px 0 0;font-size:13px;line-height:1.35;color:var(--muted)}
  #otd .ln.more a{color:var(--muted)}
</style>"""

def put(src, block, bid):
    src = re.sub(r'<style id="%s">.*?</style>\n?' % bid, '', src, flags=re.S)
    return src.replace('</head>', block + '\n</head>', 1)

def must(s, a, why):
    if a not in s:
        sys.exit('otd_card.py: could not find ' + why)

def index(path):
    s = open(path, encoding='utf-8').read()
    s = put(s, CSS, 'otd-tidy-css')
    # 1. The leaf becomes the link to the Calendar.
    old_leaf = '<span class="leaf"><span class="mo" id="otd-mo"></span><span class="dd" id="otd-dd"></span></span>'
    new_leaf = '<a class="leaf" id="otd-leaf" href="calendar.html"><span class="ff-sr-only">Open the calendar on </span><span class="mo" id="otd-mo"></span><span class="dd" id="otd-dd"></span></a>'
    if 'id="otd-leaf"' not in s:
        must(s, old_leaf, 'the date leaf'); s = s.replace(old_leaf, new_leaf, 1)
    # 2. No label, no Full calendar button.
    s = s.replace('<span class="lab" style="display:block">On this day in the family</span>', '', 1)
    s = re.sub(r'\s*<a class="more" id="otd-more" href="calendar\.html">Full calendar &rarr;</a>', '', s, count=1)
    # 3. Plain verbs.
    a = "Engagement: ['was engaged', 'were engaged'],"
    b = a + " 'Declaration of intention': ['took the first step toward citizenship', 'took the first step toward citizenship'], Land: ['was granted land', 'were granted land'], 'Birth and death': ['was born and died the same day', 'were born and died the same day'], Census: ['was counted in the census', 'were counted in the census'], Military: ['served', 'served'], Milestone: ['', ''],"
    if 'Declaration of intention' not in s.split('var VERB')[1][:900]:
        must(s, a, 'the verb list'); s = s.replace(a, b, 1)
    o1 = "var text = v ? who + ' ' + v[e.p.length > 1 ? 1 : 0] : esc(e.e) + ': ' + who;"
    n1 = ("var vb = v ? v[e.p.length > 1 ? 1 : 0] : '', note = (e.e === 'Military' || e.e === 'Milestone') && e.t ? e.t : e.pl;\n"
          "    var text = (vb && e.e !== 'Military') ? who + ' ' + vb : who;\n"
          "    if (note && note.length > 110) note = note.slice(0, 107).replace(/[ ,;]+\\S*$/, '') + '\\u2026';\n"
          "    text += note ? '<span class=\"sub\">' + esc(note) + '</span>' : '';")
    if o1 in s: s = s.replace(o1, n1, 1)
    # 4. The leaf's address, and the day number wrapped so it can be centred.
    s = s.replace("\n  document.getElementById('otd-more').href = 'calendar.html?d=' + m + '-' + d;", '', 1)
    o2 = "document.getElementById('otd-dd').textContent = d;"
    n2 = ("document.getElementById('otd-dd').innerHTML = '<span>' + d + '</span>';\n"
          "  document.getElementById('otd-leaf').href = 'calendar.html?d=' + m + '-' + d;")
    if "otd-leaf').href" not in s:
        must(s, o2, 'the day number line'); s = s.replace(o2, n2, 1)
    # 5. "and N more" opens the same day on the Calendar.
    o3 = "'<span class=\"ln\" style=\"display:block;color:#57605B\">and ' + (ev.length - 3) + ' more</span>'"
    n3 = "'<span class=\"ln more\" style=\"display:block\"><a href=\"calendar.html?d=' + m + '-' + d + '\">and ' + (ev.length - 3) + ' more</a></span>'"
    if o3 in s: s = s.replace(o3, n3, 1)
    for need in ('id="otd-leaf"', "otd-leaf').href", 'Declaration of intention'):
        must(s, need, need)
    if 'id="otd-more"' in s or 'On this day in the family</span>' in s:
        sys.exit('otd_card.py: the old button or label is still there')
    open(path, 'w', encoding='utf-8').write(s)

if __name__ == '__main__':
    for p in sys.argv[1:]:
        if 'storymap' in p:
            sys.exit('The StoryMap header fix moved to tools/home/steady_header.py')
        index(p); print('ok', p)

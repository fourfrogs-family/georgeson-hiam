#!/usr/bin/env python3
"""The Newspapers filter on the Calendar (Halley, 2 Jan 2027: "incorporate newspapers into calendar? Add it as a filter").

Writes calendar-papers-data.js (window.FAMILY_PAPERS: every newspaper article with the day it was printed) from papers-data.js,
with the headlines papers-text.js gives them, and puts the button and files into calendar.html. Same file in every archive.
  i = its number in Newspapers, y m d = printed (m and d are 0 when the day is not known), t = headline, p = paper,
  b = families, w = people. An "on this day" list (a phone widget, say) can read the same file: match m and d.
Held articles and asides are left out. Articles kept in the private store are not written here ("more": the page asks for
them itself). Rerun after papers-data.js or papers-text.js change, then version_tags.py.
    python3 tools/calendar_papers_2jan.py [--check]"""
import datetime, json, os, re, subprocess, sys
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
MON = 'Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split(); MO = '|'.join(MON)
RX = re.compile(r'\b(?:(\d{1,2}) (%s)[a-z]*\.?,? (\d{4})|(%s)[a-z]*\.? (\d{1,2}), (\d{4}))\b' % (MO, MO))
DAYS = 'Monday Tuesday Wednesday Thursday Friday Saturday Sunday'.split()
JS = '''global.window=global;const fs=require("fs"),vm=require("vm");
for(const f of ["papers-data.js","papers-text.js"])if(fs.existsSync(f))vm.runInThisContext(fs.readFileSync(f,"utf8"));
process.stdout.write(JSON.stringify(window.DISCOVERY_PAPERS))'''
papers = json.loads(subprocess.run(['node', '-e', JS], capture_output=True, text=True, check=True).stdout)


def printed(x):
    """(month, day) the paper came out: the first full date of its citation, only when it is in the article's own year."""
    iso = re.fullmatch(r'(\d{4})-(\d\d)-(\d\d)', x.get('date') or '')
    if iso: y, m, d = map(int, iso.groups())
    else:
        g = RX.search(x.get('date') or '') or RX.search(x.get('cite') or '')
        if not g: return 0, 0
        d, m, y = (int(g[1]), MON.index(g[2]) + 1, int(g[3])) if g[1] else (int(g[5]), MON.index(g[4]) + 1, int(g[6]))
        said = re.search(r'\b(%s),? $' % '|'.join(DAYS), g.string[:g.start()])
        if said and DAYS[datetime.date(y, m, d).weekday()] != said[1]: sys.exit('weekday and date disagree: ' + x['head'])
    if y != x['y']: print('left without a day, its citation is from another year:', x['head']); return 0, 0
    datetime.date(y, m, d)
    return m, d


def paper(x):
    if x.get('mast'): return 'The ' + x['mast']
    c = re.sub(r'^Source:\s*', '', x.get('cite') or '')
    if re.match(r'[^,]+, [^,]+, newspaper', c): return ''   # names the town, not the paper
    c = re.sub(r'^[^,“]+, “[^”]*”\s*', '', c)   # a writer and a title come before the paper's name
    p = re.split(r'\s*[,(;]', c)[0].strip()
    if re.search(r'clipping|obituar|unidentified|^newspaper', p, re.I): return ''
    return p[:1].upper() + p[1:]


out = []
for i, x in enumerate(papers):
    if not x or x.get('privacyHold') or x.get('aside') or not x.get('y'): continue
    m, d = printed(x)
    out.append({'i': i, 'y': x['y'], 'm': m, 'd': d, 't': x['head'], 'p': paper(x), 'b': x.get('bs') or [x['b']],
                'w': [w[1] if isinstance(w, list) else w for w in x.get('who') or [] if not isinstance(w, list) or w[1]]})
more = os.path.exists('papers-gift.js')
data = ('/* Every newspaper article and the day it was printed, for the Calendar. From papers-data.js by tools/calendar_papers_2jan.py;\n'
        '   do not edit by hand. */\nwindow.FAMILY_PAPERS = {"n":%d,"more":%s,"list":[\n%s\n]};\n'
        % (len(papers), str(more).lower(), ',\n'.join(json.dumps(r, ensure_ascii=False, separators=(',', ':')) for r in out)))

s = s0 = open('calendar.html', encoding='utf-8').read()
def once(old, new):
    global s
    if new in s: return
    assert s.count(old) == 1, old
    s = s.replace(old, new)
ICON = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M7 3h7l4 4v14H7zM14 3v4h4M10 12h5M10 16h5"/></svg>'
once('id="v-yrs">Year by year</button></span></div>', 'id="v-yrs">Year by year</button></span><button type="button" id="cal-papers" aria-pressed="false">%sNewspapers</button></div>' % ICON)
if 'const shown = (e) => e.paper || ' not in s and 'const shown = e => e.paper || ' not in s:
    s, n = re.subn(r'const shown = (\(e\)|e) => (.*?);(   //)', r'const shown = \1 => e.paper || (\2);\3', s, count=1); assert n == 1
TAGS = [('link', 'calendar-papers.css')] + [('script', f) for f in (['family-media-list.js', 'papers-gift.js'] if more else []) + ['calendar-papers-data.js', 'calendar-papers.js']]
if 'src="calendar-papers.js' not in s:
    i = s.rindex('</head>'); s = s[:i] + '<link rel="stylesheet" href="calendar-papers.css">' + s[i:]
    at = s.index('</script>', s.index('<script id="fl-calendar">')) + len('</script>')
    s = s[:at] + '\n' + ''.join('<script src="%s"></script>' % f for k, f in TAGS if k == 'script') + s[at:]
same = s == s0 and os.path.exists('calendar-papers-data.js') and open('calendar-papers-data.js', encoding='utf-8').read() == data
if '--check' in sys.argv: print('up to date' if same else 'would change'); sys.exit(not same)
if s != s0: open('calendar.html', 'w', encoding='utf-8').write(s)
open('calendar-papers-data.js', 'w', encoding='utf-8').write(data)
print(len(out), 'articles,', sum(1 for r in out if r['d']), 'with the day they were printed')

#!/usr/bin/env python3
"""A date link opens a day that shows what it promised (Halley, 25 Dec 2026).

Full dates in articles, records and stories open the Calendar on that day. The Calendar only knew births, weddings and
deaths, so most of those days said "Nothing is recorded for this day yet". Each day now also lists the articles, records
and stories that name it, each with a link to open it, for the families in view. Days already on the Calendar for that
year and those people are not repeated. Rerun after papers-data, album-records-data or discoveries-data change.
    python3 tools/calendar_mentions_25dec.py [--check]"""
import json, os, re, sys
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
MN = 'January February March April May June July August September October November December'.split()
MO = '|'.join(MN)
RX = re.compile(r'\b(?:(\d{1,2}) (%s),? (\d{4})|(%s) (\d{1,2}), (\d{4}))\b' % (MO, MO))
def days(t):
    for m in RX.finditer(t or ''):
        d, mo, y = (m[1], m[2], m[3]) if m[1] else (m[5], m[4], m[6])
        if 1 <= int(d) <= 31: yield MN.index(mo) + 1, int(d), int(y)
def arr(f, rx):
    s = open(f, encoding='utf-8').read(); m = re.search(rx, s)
    try: return json.JSONDecoder().raw_decode(s[m.end():].lstrip())[0]
    except ValueError:   # a data file written as JavaScript (the example family's papers): read it the way the page does
        import subprocess
        name = re.sub(r'\\s\*=\\s\*$', '', rx)
        js = 'global.window=global;require("vm").runInThisContext(require("fs").readFileSync(process.argv[1],"utf8"));process.stdout.write(JSON.stringify(window[process.argv[2]]))'
        return json.loads(subprocess.run(['node', '-e', js, f, name], capture_output=True, text=True, check=True).stdout)
out, seen = [], set()
def add(texts, title, kind, href, bs):
    for t in texts:
        for k in days(t):
            if (k, href) in seen: continue
            seen.add((k, href)); out.append({'m': k[0], 'd': k[1], 'y': k[2], 't': title, 'k': kind, 'h': href, 'b': bs})
for i, p in enumerate(arr('papers-data.js', r'DISCOVERY_PAPERS\s*=\s*')):
    if not p.get('privacyHold') and not p.get('aside'): add([p.get('cap')], p['head'], 'Newspaper', 'discoveries.html?view=papers&paper=%d' % i, p.get('bs') or [p.get('b')])
for r in arr('album-records-data.js', r'FF_RECORDS\s*=\s*'):
    add([r.get('c'), r.get('yl')], r['t'], 'Record', 'discoveries.html?view=records&photo=' + r['f'].lstrip('./'), r['bs'])
for i, b in enumerate(arr('discoveries-data.js', r'DISCOVERY_STORIES\s*=\s*')):
    add([b.get('d')], b['t'], 'Story', 'discoveries.html?view=stories&book=%d' % i, [b['b']])
out.sort(key=lambda e: (e['m'], e['d'], e['y'], e['t']))
A, Z = '/* CAL-MENTIONS-25DEC */', '/* CAL-MENTIONS-25DEC-END */\n'
JS = A + """
const MENTIONS = %s;
function mentions(m, d) {
  let fam = []; try { fam = (window.FFExplore && FFExplore.branches && FFExplore.branches()) || []; } catch (e) {}
  const S = window.FFShare;
  return MENTIONS.filter((x) => x.m === m && x.d === d && (!fam.length || x.b.some((b) => fam.includes(b))) && !(S && S.on && !x.b.some((b) => S.keys.includes(b))));
}
function mentionList(list) {
  return `<div class="ment"><h3>Named in the collection</h3><ul>${list.map((x) => `<li><a href="${esc(x.h)}">${esc(x.t)}</a> <span>${x.k} \\u00b7 ${x.y}</span></li>`).join('')}</ul></div>`;
}
""" % json.dumps(out, ensure_ascii=False, separators=(',', ':')) + Z
CSS_A, CSS_Z = '/* CAL-MENTIONS-CSS */', '/* CAL-MENTIONS-CSS-END */\n'
CSS = CSS_A + """
  .ment { margin:12px 0 0; }
  .ment h3 { margin:0 0 4px; font:600 16px/1.4 Inter,sans-serif; color:var(--ink); }
  .ment ul { list-style:none; margin:0; padding:0; }
  .ment li { padding:8px 0; border-top:1px solid #E4DDCF; }
  .ment a { display:block; padding:6px 0; font:600 16px/1.4 Inter,sans-serif; color:var(--ink); text-underline-offset:.2em; }
  .ment span { font:400 15px/1.4 Inter,sans-serif; color:var(--muted); }
""" + CSS_Z
s0 = s = open('calendar.html', encoding='utf-8').read()
for a, z in ((A, Z), (CSS_A, CSS_Z)): s = re.sub(re.escape(a) + '.*?' + re.escape(z), '', s, flags=re.S)
i = s.index('function renderDay() {'); s = s[:i] + JS + s[i:]
i = s.index('  .none-msg {'); i = s.rfind('\n', 0, i) + 1; s = s[:i] + CSS + s[i:]
def once(a, b):
    global s
    if b in s: return
    assert s.count(a) == 1, a; s = s.replace(a, b)
once("  const ev = onDay(state.m, state.d);\n  document.getElementById('day-title')", "  const ev = onDay(state.m, state.d), men = mentions(state.m, state.d);   /* CAL-MENTIONS-25DEC */\n  document.getElementById('day-title')")
if "style.display = ev.length ? '' : 'none';\n  if (!ev.length) {" in s or 'men.length ? \'\' : \'none\'' in s:
    once("style.display = ev.length ? '' : 'none';\n  if (!ev.length) {", "style.display = ev.length || men.length ? '' : 'none';\n  if (!ev.length && men.length) box.innerHTML = mentionList(men);\n  else if (!ev.length) {")
else:   # a Calendar that keeps the day's heading on show
    once("  if (!ev.length) {\n    const n = nearest(state.m, state.d);", "  if (!ev.length && men.length) box.innerHTML = mentionList(men);\n  else if (!ev.length) {\n    const n = nearest(state.m, state.d);")
once("box.innerHTML = ev.map((e) => card(e, false)).join('');", "box.innerHTML = ev.map((e) => card(e, false)).join('') + (men.length ? mentionList(men) : '');")
if '--check' in sys.argv: print('up to date' if s == s0 else 'would change'); sys.exit(s != s0)
if s != s0: open('calendar.html', 'w', encoding='utf-8').write(s)
print('calendar.html', 'updated' if s != s0 else 'already up to date', len(out), 'mentions')

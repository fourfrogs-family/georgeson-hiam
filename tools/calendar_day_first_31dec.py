#!/usr/bin/env python3
"""Calendar on phones: the day first, the month one tap away (31 Dec 2026). Adds the day row to calendar.html.
Run again any time (nothing changes twice); --check only looks. Run tools/version_tags.py after it."""
import sys, pathlib
P = pathlib.Path(__file__).resolve().parent.parent / 'calendar.html'
ROW = '''<div id="cdf" role="group" aria-label="Choose a day"><!-- CAL-DAY-FIRST-31DEC -->
  <button type="button" id="cdf-prev">&lsaquo;</button>
  <button type="button" id="cdf-date" aria-expanded="false" aria-controls="cdf-month"><span id="cdf-day"></span> <span aria-hidden="true">&#9662;</span></button>
  <button type="button" id="cdf-next">&rsaquo;</button>
  <button type="button" id="cdf-today">Today</button>
</div>
'''
def edits(s):
    if 'CAL-DAY-FIRST-31DEC' in s: return near(s)
    for a, b in [('<main id="calmain">\n  <section', '<main id="calmain">\n' + ROW + '  <section id="cdf-month"'),
                 ('</head>', '<link rel="stylesheet" href="calendar-day-first.css"></head>'),
                 ('</body>', '<script src="calendar-day-first.js"></script></body>')]:
        if s.count(a) != 1: sys.exit('calendar_day_first: %r found %d times' % (a, s.count(a)))
        s = s.replace(a, b)
    return near(s)
# Halley, 31 Dec 2026, card "Choose what the Calendar shows on a day with no family events": "One nearby reading"
NEAR = '''/* CAL-NEARBY-31DEC: on a day with nothing of its own, one thing to read from the closest day within a week, with its real date */
function nearby(m, d) {
  const at = (a, b) => Date.UTC(2024, a - 1, b) / 864e5, off = (x) => { const n = Math.abs(at(x.m, x.d) - at(m, d)); return Math.min(n, 366 - n); };
  const kind = { Story: 0, Newspaper: 1, Record: 2 };
  return MENTIONS.filter((x) => x.d && off(x) > 0 && off(x) <= 7 && mentions(x.m, x.d).includes(x)).sort((a, b) => off(a) - off(b) || kind[a.k] - kind[b.k])[0];
}
'''
def near(s):
    if 'CAL-NEARBY-31DEC' in s: return s
    for a, b in [('function renderDay() {\n', NEAR + 'function renderDay() {\n'),
                 ("    const n = nearest(state.m, state.d);\n", "    const n = nearest(state.m, state.d), r = nearby(state.m, state.d);\n"),
                 ("""Nothing is recorded for this day yet.${n ? ` The next date with something on it is ${relDay""", """No family events recorded for this day.${n ? `<br>Next family date: ${relDay"""),
                 ("""${n.d} ${MN[n.m - 1]}</button>.` : ''}</div>`;""", """${n.d} ${MN[n.m - 1]}</button>` : ''}</div>${r ? `<div class="near"><h3>Nearby: <a href="${esc(r.h)}">${esc(r.t)}</a></h3><p>${r.d} ${MN[r.m - 1]} ${r.y}</p></div>` : ''}`;""")]:
        if s.count(a) != 1: sys.exit('calendar_day_first: %r found %d times' % (a, s.count(a)))
        s = s.replace(a, b)
    return s
old = P.read_text(encoding='utf-8'); new = edits(old)
if old == new: print('calendar_day_first: up to date')
elif '--check' in sys.argv: sys.exit('calendar_day_first: calendar.html is out of date')
else: P.write_text(new, encoding='utf-8'); print('calendar_day_first: calendar.html updated')

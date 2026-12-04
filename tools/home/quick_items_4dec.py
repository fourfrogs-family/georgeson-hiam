"""Quick items from the rules keeper's fourth merge (4 Dec 2026), for both family sites.

1. Proof note seal: the leaf wreath seal (no frog face) replaces the frog seal, so the "Made by" band's
   frog is the only frog on the screen (rules §24, decision 213).
2. Near dates said the way a person would (§5): "Next: tomorrow, 4 December", "Next: Saturday, 6 December"
   within a week, the plain date beyond that. The date stays the link. Home card and Calendar (page and
   tools/build_calendar.py where it exists).
3. Home totals are doors (§10, §23 size follows value): each total links to where those things are, is
   about half as tall, and looks tappable (underlined label, arrow, hover and focus state). The markup
   keeps `<b>N</b><span>label</span>`, so tools/build_whats_new.py still refreshes the numbers.

Run from the repo root: python3 -I tools/home/quick_items_4dec.py [harris]
Safe to run twice.
"""
import os
import re
import sys

HARRIS = len(sys.argv) > 1 and sys.argv[1] == 'harris'

WREATH = ('<svg class="seal" viewBox="0 0 34 34" aria-hidden="true" style="height:38px">'
          + ''.join('<path transform="rotate(%d 17 17)" d="M17 17 q5.425 -7.75 0 -15.5 q-5.425 7.75 0 15.5z" fill="%s"/>'
                    % (a, '#cad942' if i % 2 == 0 else '#688243') for i, a in enumerate(range(0, 360, 30)))
          + '<circle cx="17" cy="17" r="8.5" fill="#351f38"/>'
          + '<path d="M13.4 17.2l2.5 2.5 4.8-5" fill="none" stroke="#f1e7cf" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round"/></svg>')

# "tomorrow, " / "Saturday, " / "" for a month and day, counted from today (wraps into next year)
REL_JS = ("function relDay(m, d) { var t = new Date(); t.setHours(0, 0, 0, 0); var x = new Date(t.getFullYear(), m - 1, d); "
          "if (x < t) x.setFullYear(x.getFullYear() + 1); var n = Math.round((x - t) / 864e5); "
          "return n === 1 ? 'tomorrow, ' : (n > 1 && n < 7 ? ['Sunday','Monday','Tuesday','Wednesday','Thursday','Friday','Saturday'][x.getDay()] + ', ' : ''); }")

if HARRIS:   # no Discoveries page; the four family stories sit on the StoryMap
    LINKS = {'ancestors on the Wheel': 'wheel.html', 'records and photos': 'storymap.html?branch=all&amp;show=everyone',
             'family stories': 'storymap.html', 'dated events': 'storymap.html?view=timeline'}
else:
    LINKS = {'ancestors on the Wheel': 'wheel.html', 'records and photos': 'storymap.html?branch=all&amp;show=everyone',
             'family stories': 'discoveries.html?view=stories', 'dated events': 'storymap.html?view=timeline'}

TALLY_OLD = ['''  .wn-tally div { padding: 16px 14px; border: 1px solid var(--hair); border-radius: 14px; background: var(--paper); text-align: center; }
  .wn-tally b { display: block; font: 700 30px/1 'Playfair Display', Georgia, serif; color: var(--ink); }
  .wn-tally span { display: block; margin-top: 8px; font: 500 12.5px/1.3 Inter, system-ui, sans-serif; color: var(--muted); }''']
TALLY_NEW = '''  /* totals are doors (Halley, 3 Dec 2026): about half as tall as before, each one a link that looks tappable */
  .wn-tally a { display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 1px; padding: 7px 8px; border: 1px solid var(--hair); border-radius: 12px; background: var(--paper); text-align: center; text-decoration: none; color: var(--ink); }
  .wn-tally a:hover { background: #F3EEE3; border-color: #B9B1A2; }
  .wn-tally a:focus-visible { outline: 3px solid #351f38; outline-offset: 2px; }
  .wn-tally b { font: 700 21px/1.05 'Playfair Display', Georgia, serif; color: var(--ink); }
  .wn-tally span { font: 500 13px/1.25 Inter, system-ui, sans-serif; color: var(--ink); text-decoration: underline; text-decoration-color: #B9B1A2; text-underline-offset: 3px; }
  .wn-tally span::after { content: "\\00A0\\203A"; }'''


def load(p):
    return open(p, encoding='utf-8').read()


def save(p, s):
    open(p, 'w', encoding='utf-8').write(s)


def once(s, old, new, label):
    if new in s:
        print('  already:', label); return s
    assert s.count(old) == 1, f'{label}: target found {s.count(old)} times'
    print('  done:', label); return s.replace(old, new)


# ---- index.html
p = 'index.html'; s = load(p); print(p)
m = re.search(r'<svg class="seal" viewBox="0 0 36 40".*?</svg>', s, re.S)
if m:
    assert s.count('<svg class="seal"') == 1
    s = s.replace(m.group(0), WREATH); print('  done: leaf wreath seal')
else:
    assert WREATH in s, 'seal not found'; print('  already: leaf wreath seal')
s = once(s, "    box.innerHTML = '<span class=\"ln\" style=\"display:block;color:#57605B\">Nothing recorded for today. Next: <a href=\"calendar.html?d=' + n.m + '-' + n.d + '\">'",
         "    " + REL_JS + "\n    box.innerHTML = '<span class=\"ln\" style=\"display:block;color:#57605B\">Nothing recorded for today. Next: ' + relDay(n.m, n.d) + '<a href=\"calendar.html?d=' + n.m + '-' + n.d + '\">'",
         'home card: tomorrow / weekday wording')
s = once(s, TALLY_OLD[0], TALLY_NEW, 'totals: compact, tappable look')
for label, href in LINKS.items():
    pat = re.compile(r'      <div>(<b>[\d,]+</b><span>%s</span>)</div>' % re.escape(label))
    if pat.search(s):
        assert len(pat.findall(s)) == 1
        s = pat.sub(lambda mm: '      <a href="%s">%s</a>' % (href, mm.group(1)), s); print('  done: total links:', label)
    else:
        assert re.search(r'<a href="%s"><b>[\d,]+</b><span>%s</span></a>' % (re.escape(href), re.escape(label)), s), 'total not found: ' + label
        print('  already: total links:', label)
save(p, s)

# ---- Calendar: page and builder
CAL_OLD = "The next date with something on it is <button class=\"linkbtn\" id=\"jump\">${n.d} ${MN[n.m - 1]}</button>.` : ''}</div>`;"
CAL_NEW = "The next date with something on it is ${relDay(n.m, n.d)}<button class=\"linkbtn\" id=\"jump\">${n.d} ${MN[n.m - 1]}</button>.` : ''}</div>`;"
FN_OLD = 'function nearest(m, d) {'
for p in ['calendar.html', 'tools/build_calendar.py']:
    if not os.path.exists(p):
        continue
    s = load(p); print(p)
    s = once(s, CAL_OLD, CAL_NEW, 'calendar: tomorrow / weekday wording')
    s = once(s, FN_OLD, REL_JS + '\n' + FN_OLD, 'calendar: relDay helper')
    save(p, s)
print('Quick items done.')

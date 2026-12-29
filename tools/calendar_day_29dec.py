"""Calendar, the day's list (Halley, 28-29 Dec 2026: "messy messy", "clitus shows 2x too"). Identical in every archive.

What it does to calendar.html (safe to run again; --check exits 1 if anything would change):
  names     the big name style belongs to the heading only. Links inside a note carry the class "who" (ff-linker.js),
            so the heading's class is now "nm" and a note's links read like the note.
  one look  name first, then one quiet line (event, year, years ago, place), then the note. A hairline between
            events instead of a thick coloured bar; the icon keeps the branch colour.
  once      a note never repeats the name, date or place above it. The full note stays in the data as "t"; what the
            page shows is "s", from tools/calendar_notes.json ({"full note": "shown note"}). A note with no entry
            there is shown in full. "" shows nothing. Year by year: an opened row does not repeat its own line, and holds the links (a link inside
            the row that opens it could not be reached by every screen reader).
  lined up  the calendar starts at the same left edge as the switch above it; the day's heading matches the month's.
Home's On this day line uses the shown note too. calendar_dupes_15dec.py then copies "s" into calendar-data.js.
Run after calendar_links_25dec.py, calendar_mentions_25dec.py and linker_25dec.py.
"""
import json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAGE = os.path.join(ROOT, 'calendar.html')
NOTES = os.path.join(ROOT, 'tools', 'calendar_notes.json')
P = 'html body:not(#cd-a):not(#cd-b):not(#cd-c)'

CSS = '''<style id="cal-day-29dec">
/* tools/calendar_day_29dec.py: the day's list, one quiet row per event */
@ main#calmain { max-width: 1600px !important; margin: 0 !important; }
@ #years { max-width: 1320px !important; margin: 0 !important; }
@ aside h2#day-title { display: flex; align-items: center; min-height: 44px; margin: 0 !important; font: 700 20px/1.3 'Playfair Display', Georgia, serif !important; font-variant-numeric: lining-nums !important; }
@ .dow, @ .yr .t, @ .ystarts > span { text-transform: none !important; letter-spacing: 0 !important; }
@ .day .n, @ .yr .y { font-variant-numeric: lining-nums; }
@ .ev, @ #calmain #day-list article.ev { position: relative; margin: 0 !important; padding: 12px 0 12px 28px !important; border-top: 1px solid var(--hair) !important; }
@ .ev > svg { position: absolute; left: 0; top: 16px; width: 18px; height: 18px; color: var(--c); }
@ .ev .nm { font: 700 19px/1.3 'Playfair Display', Georgia, serif !important; color: var(--ink); }
@ .ev .nm a.ff-ln { text-decoration-color: #A79C8C !important; text-underline-offset: .2em !important; }
@ .ev .nm a.ff-ln:hover { text-decoration-color: currentColor !important; }
@ .ev .k { display: block; margin: 2px 0 0; font: 400 15px/1.45 Inter, system-ui, sans-serif !important; letter-spacing: 0 !important; text-transform: none !important; color: var(--muted) !important; }
@ .ev p { margin: 6px 0 0 !important; font: 400 15px/1.5 Inter, system-ui, sans-serif !important; }
@ .ev .bap { margin: 2px 0 0 !important; font: 400 15px/1.45 Inter, system-ui, sans-serif !important; color: var(--muted) !important; }
@ .yr > .ev { margin: 0 12px 0 15px !important; padding: 2px 0 12px !important; border-top: 0 !important; }
@ .ment { margin: 0 !important; padding: 12px 0 12px 28px; border-top: 1px solid var(--hair); }
@ .ment h3 { margin: 0 !important; font: 400 15px/1.45 Inter, system-ui, sans-serif !important; color: var(--muted) !important; }
@ .ment ul { margin: 0; }
@ .ment li { padding: 0 !important; border-top: 0 !important; }
@ .ment li a { display: inline-block; padding: 6px 0; margin-right: 6px; }
@ .day-add { margin: 0 !important; padding-left: 28px; border-top: 1px solid var(--hair); }
@ .none-msg { margin: 0 !important; padding: 12px 0 !important; border: 0 !important; border-top: 1px solid var(--hair) !important; border-radius: 0 !important; font: 400 15px/1.5 Inter, system-ui, sans-serif !important; }
@ .none-msg .linkbtn { min-height: 0 !important; margin: -12px 0; padding: 12px 0 !important; font: 600 15px/1.5 Inter, system-ui, sans-serif !important; }
@ .none-msg + .day-add { padding-left: 0; }
@ .adddate { max-width: none !important; margin: 0 !important; text-align: left !important; }
</style>
'''.replace('@ ', P + ' ')

# the card: heading, one quiet line, note
CARD = '''    const wheel = [...who.matchAll(/(<a [^>]*>)(.*?)<\\/a>/g)];
    const onWheel = wheel.map((x) => x[1] + (wheel.length > 1 ? x[2] + ' on the Wheel' : 'Open on the Wheel') + '</a>').join(' &middot; ');
    const mapLink = (pl) => { const a = calPlace(pl), m = /^(<a [^>]*>)[^<]*<\\/a>$/.exec(a); return m ? m[1] + 'Show on the family map</a>' : ''; };   // Year by year: the row above already names the place
    const SAY = { Birth: 'Born', Death: 'Died', Marriage: 'Married', Burial: 'Buried', Baptism: 'Baptized', Engagement: 'Engaged' };
    const kind = (SAY[e.e] || e.e) + (when ? ' ' + when : ''), note = e.s === undefined ? e.t : e.s;   /* CAL-DAY-29DEC */
    const line = [esc(full ? when : kind), ago !== null ? ago + ' years ago' : '', e.q ? esc(e.q) : '', e.pl ? (full ? mapLink(e.pl) : calPlace(e.pl)) : '', full ? onWheel : ''].filter(Boolean).join(' &middot; ');
    return `<article class="ev" style="--c:${c}"@ARIA@>${full ? '' : iconFor(e.e) + `<div class="nm">${who}</div>`}<div class="k">${line}</div>${note ? `<p>${calText(note, e)}</p>` : ''}${(e.n || []).map((x) => `<div class="bap">${calText(x, e)}</div>`).join('')}</article>`;
'''


def notes(t):
    shown = json.load(open(NOTES, encoding='utf-8')) if os.path.exists(NOTES) else {}
    used = set()

    def one(m):
        rows = json.loads(m.group(2))
        for e in rows:
            e.pop('s', None)
            if e.get('t') in shown:
                used.add(e['t'])
                if shown[e['t']] != e['t']:
                    e['s'] = shown[e['t']]
        return m.group(1) + json.dumps(rows, ensure_ascii=False, separators=(',', ':')) + m.group(3)
    t = re.sub(r'^(const (?:EVENTS|UNDATED) = )(\[.*?\])(;?[ \t]*)$', one, t, flags=re.M)
    for k in shown:
        if k not in used:
            print('  note no longer on the calendar:', k[:80])
    return t


def card(m):   # the branch's spoken name is written per archive: keep it as it is
    return CARD.replace('@ARIA@', re.search(r'--c:\$\{c\}"(\$\{BR\[.*?` : \'\'\})>', m.group(0)).group(1))


def build(t):
    t = notes(t)
    if 'CAL-DAY-29DEC' in t:
        t = re.sub(r"^    const (?:wheel|mapLink) = .*?</article>`;\n", card, t, flags=re.M | re.S)
    else:
        t, n = re.subn(r'^    return `<article class="ev".*?</article>`;\n', card, t, flags=re.M)
        assert n == 1, 'card not found'
    t = t.replace('.ev .who', '.ev .nm')
    # Year by year: the row is the button that opens, so its names are plain; the opened row links to the Wheel
    a, b = t.index('function yearRow('), t.index('function renderYears(')
    t = t[:a] + re.sub(r'  const who = e\.p\.map\(.*\n', "  const who = e.p.map((p) => esc(p[0])).join(' &amp; ');\n", t[a:b], count=1) + t[b:]
    t = t.replace('${x.k} \\u00b7 ${x.d} ${MN[x.m - 1]} ${x.y}', '${x.k} \\u00b7 ${x.y}')   # the day is the heading
    t = re.sub(r'<style id="cal-day-29dec">.*?</style>\n', '', t, flags=re.S)
    at = t.index('<script src="family-lines-data.js')
    return t[:at] + CSS + t[at:]


HOME = os.path.join(ROOT, 'index.html')
H0 = "e.e === 'Milestone') && e.t ? e.t : e.pl"
H1 = "e.e === 'Milestone') && e.t ? (e.s === undefined ? e.t : e.s) : e.pl"


if __name__ == '__main__':
    late = []
    for path, fix in ((PAGE, build), (HOME, lambda t: t.replace(H0, H1))):
        old = open(path, encoding='utf-8').read()
        new = fix(old)
        if new != old:
            late.append(os.path.basename(path))
            if '--check' not in sys.argv:
                open(path, 'w', encoding='utf-8').write(new)
    print('calendar_day:', ('OUT OF DATE ' if '--check' in sys.argv else 'written ') + ', '.join(late) if late else 'up to date')
    sys.exit(1 if late and '--check' in sys.argv else 0)

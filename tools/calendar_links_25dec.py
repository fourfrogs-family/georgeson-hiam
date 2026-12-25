#!/usr/bin/env python3
"""Founder QC leftovers (25 Dec 2026, item 20 follow-up + handbook issue 16): in the Calendar's event cards (a day's list and
the opened rows of Year by year), the place opens this archive's own family map at that place. Same file in all three archives. Edits calendar.html only. Idempotent; re-run it after the StoryMap
places or the Calendar's events change (it refreshes the place table). --check exits 1 if anything would change.

- Exact full names only (the Calendar's place is the StoryMap place's whole name, and that place has a family), so two
  places with one short name never mix. Anything else stays plain text for reconciliation; no outside map search.
- The row headings in Year by year stay plain (they open and close the row).
"""
import sys, json, re, pathlib
ROOT = pathlib.Path(__file__).resolve().parent.parent
MARK = 'CAL-LINKS-25DEC'
OLD_FN = "function card(e, full) {\n"
NEW_FN = ("const CAL_PLACE_IDS = /*PLACE-IDS*/{}/*PLACE-IDS-END*/;   // CAL-LINKS-25DEC: StoryMap place for each Calendar place (exact full name)\n"
          "function calPlace(pl) { const pp = CAL_PLACE_IDS[pl]; return pp ? `<a href=\"storymap.html?place=${encodeURIComponent(pp[0])}&amp;branch=${encodeURIComponent(pp[1])}\" title=\"Show on the family map\">${esc(pl)}</a>` : esc(pl); }\n"
          "function card(e, full) {\n")
OLD_PL = "<circle cx=\"12\" cy=\"11\" r=\"2\"/></svg>${esc(e.pl)}</div>"
NEW_PL = "<circle cx=\"12\" cy=\"11\" r=\"2\"/></svg>${calPlace(e.pl)}</div>"
CSS = ".ev .where a { color: inherit; text-decoration: underline; text-decoration-thickness: 1px; text-underline-offset: 2px; }   /* CAL-LINKS-25DEC */\n"

def main():
    p = ROOT / 'calendar.html'; s = p.read_text(encoding='utf-8'); o = s
    if MARK not in s:
        for a, b in ((OLD_FN, NEW_FN), (OLD_PL, NEW_PL)):
            assert s.count(a) == 1, 'calendar.html changed near: ' + a.strip()[:60]
            s = s.replace(a, b)
        i = s.find('</style>'); s = s[:i] + CSS + s[i:]
    ph = json.loads(re.search(r'const PH = (\[.*?\]);\n', (ROOT / 'storymap.html').read_text(encoding='utf-8')).group(1))
    by = {x['n']: [x['id'], x['b']] for x in ph if x.get('b')}
    pls = set(re.findall(r'"pl":\s*"((?:[^"\\]|\\.)*)"', s))
    table = {k: by[k] for k in sorted(pls) if k in by}
    s = re.sub(r'/\*PLACE-IDS\*/\{.*?\}/\*PLACE-IDS-END\*/', lambda m: '/*PLACE-IDS*/' + json.dumps(table, ensure_ascii=False, separators=(',', ':'), sort_keys=True) + '/*PLACE-IDS-END*/', s, count=1)
    if s != o:
        if '--check' in sys.argv: print('would change calendar.html'); sys.exit(1)
        p.write_text(s, encoding='utf-8'); print('patched calendar.html (%d linked places)' % len(table))
    else: print('calendar.html already up to date (%d linked places)' % len(table))
if __name__ == '__main__': main()

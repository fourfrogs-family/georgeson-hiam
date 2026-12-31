#!/usr/bin/env python3
"""Calendar: signing up for the draft is not military service (Halley, 29 Dec 2026). Identical where it is used.

tools/military_29dec.py put this right on the Wheel. The Calendar still headed draft registrations "Military", with the
service star. This tool, in calendar.html and calendar-data.js, names those rows "Draft registration" (a paper icon),
and gives Home's "On this day" line the words "registered for the draft". Service rows are not touched.
Places is brought into line too. Only a row whose own note says "registered ... draft" is changed. Dates, people, places and notes stay as they are.
Safe to run again; run after build_calendar.py, before version_tags.py.
    python3 -I tools/draft_rows_31dec.py [--check]    # --check exits 1 if anything would change
"""
import json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KIND = 'Draft registration'
ROW = re.compile(r'"e":"Military(?: service)?"((?:(?!"e":).)*?"t":"((?:[^"\\]|\\.)*)")')
DRAFT = re.compile(r'\bregistered\b.*\bdraft\b', re.I)
ICON = ("const ICON_FOR = { Cremation:", "const ICON_FOR = { '" + KIND + "': 'Paper', Cremation:")
VERB = ("Military: ['served', 'served'],", "Military: ['served', 'served'], '" + KIND + "': ['registered for the draft', 'registered for the draft'],")


def rows(s):
    return ROW.sub(lambda m: '"e":"' + KIND + '"' + m.group(1) if DRAFT.search(m.group(2)) else m.group(0), s)


def places(s, cal):
    """Places says the same: a row for the same people and date reads "registered for the draft"."""
    for m in re.finditer(r'"m":(\d+),"d":(\d+),"y":(\d+),"e":"' + KIND + r'","p":(\[\[.*?\]\])', cal):
        row = re.compile(r'("y":%s,"m":%s,"d":%s,"e":"Military(?: service)?","p":%s,"b":"[^"]*","k":")[^"]*' % (m[3], m[1], m[2], re.escape(m[4])))
        s = row.sub(lambda x: x.group(1) + '{w} registered for the draft', s)
    return s


def once(s, pair, name):
    if pair[1] in s:
        return s
    if s.count(pair[0]) != 1:
        raise SystemExit(f'{name}: expected one "{pair[0]}"')
    return s.replace(pair[0], pair[1])


def main():
    check, changed = '--check' in sys.argv, []
    cal = rows(open(os.path.join(ROOT, 'calendar.html'), encoding='utf-8').read())
    for name in ('calendar.html', 'calendar-data.js', 'index.html', 'places.html'):
        path = os.path.join(ROOT, name)
        old = open(path, encoding='utf-8', newline='').read()
        new = once(old, VERB, name) if name == 'index.html' else places(old, cal) if name == 'places.html' else rows(old)
        if name == 'calendar.html':
            new = once(new, ICON, name)
        if new != old:
            changed.append(name)
            if not check:
                open(path, 'w', encoding='utf-8', newline='').write(new)
    print('draft_rows:', ('would change ' if check else 'changed ') + ', '.join(changed) if changed else 'up to date')
    return 1 if check and changed else 0


sys.exit(main())

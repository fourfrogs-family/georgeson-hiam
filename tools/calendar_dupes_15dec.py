#!/usr/bin/env python3
"""One calendar row per person and one-time event (FQC-017, G1 QC review 15 Dec 2026; C8 Research Desk check).

The family calendar carried two or three rows for the same birth or death of the same person, for example
Deborah Jennings (P031) died "21 Dec 1859" and "24 Dec 1859". A birth, death, burial, baptism or marriage
happens once, so this tool groups the calendar by (event, people) and keeps one row:

  * Rows with the same date: keep the one whose place matches the Family Wheel, then a sourced row over one
    flagged "From a family tree", then the fuller place. A different place on a dropped row is kept on the
    kept row as a variant ("v"), never thrown away.
  * Rows with different dates: never guessed. tools/calendar_fixes.json says which date stands and why
    (Research's best evidence, or the Wheel). The other dates stay on the kept row as variants ("v").
    A fix may set "d": 0 for a month-only date: it stays in the year list but off every day, so it is out of
    "On this day", "Later this month" and the calendar's day boxes (no disputed anniversary is highlighted).

The calendar data lives twice: calendar-data.js (window.FAMILY_EVENTS, read by Home and Finds) and the
`const EVENTS = [...]` copy inside calendar.html. Each copy is checked and rewritten with the same fixes.

Identical in georgeson-hiam, harris-ledford-archive and mustermann-vandersample.
Run from the archive root:  python3 -I tools/calendar_dupes_15dec.py [--check]
--check exits 1 if a duplicate is left or a file would change. Idempotent.
"""
import json
import os
import re
import sys

ROOT = os.getcwd()
ONE_TIME = {'Birth', 'Death', 'Burial', 'Baptism', 'Christening', 'Marriage'}
TREE_FLAG = 'From a family tree'
MN = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November',
      'December']
DATA_RE = re.compile(r'(window\.FAMILY_EVENTS\s*=\s*)(\[.*?\])(;)', re.S)
PAGE_RE = re.compile(r'(const EVENTS = )(\[.*?\])(;\n)', re.S)


def rd(p):
    with open(os.path.join(ROOT, p), encoding='utf-8') as f:
        return f.read()


def dump(events):
    return json.dumps(events, ensure_ascii=False, separators=(',', ':'))


def wheel():
    """pid -> {Birth: (date, place), Death: (date, place)} from the Family Wheel, the site's shown facts."""
    try:
        s = rd('wheel.html')
    except OSError:
        return {}
    m = re.search(r'const ANCESTORS = (\{.*?\});\n', s, re.S)
    out = {}
    for a in (json.loads(m.group(1)).values() if m else []):
        out[a.get('pid')] = {'Birth': (a.get('birthDate', ''), a.get('birthPlace', '')),
                             'Death': (a.get('deathDate', ''), a.get('deathPlace', ''))}
    return out


def key(e):
    pids = tuple(sorted(p[1] for p in e.get('p', []) if len(p) > 1 and p[1]))
    return (e['e'], pids) if e.get('e') in ONE_TIME and pids else None


def when(e):
    return ' '.join(str(x) for x in ([e['d']] if e.get('d') else []) + ([MN[e['m'] - 1]] if e.get('m') else []) + [e.get('y', '')]).strip()


def variant(e):
    src = 'a family tree' if TREE_FLAG in (e.get('q') or '') else 'the family records'
    return f'{when(e)}{", " + e["pl"] if e.get("pl") else ""} ({src})'


def best_same_date(rows, wp):
    def rank(e):
        pl = e.get('pl') or ''
        return (bool(wp) and pl.split(',')[0].strip() == wp.split(',')[0].strip(), TREE_FLAG not in (e.get('q') or ''), len(pl))
    return max(rows, key=rank)


def fix_group(k, rows, fixes, W):
    """The one row to keep, or None when a decision is missing (reported)."""
    pid = k[1][0] if len(k[1]) == 1 else None
    wd, wp = (W.get(pid, {}).get(k[0], ('', '')) if pid else ('', ''))
    fx = fixes.get(f'{"+".join(k[1])} {k[0]}')
    dates = {(e.get('y'), e.get('m'), e.get('d')) for e in rows}
    if fx:
        pick = tuple(fx['pick'])   # [y, m, d] of the row whose words stand; "set" then changes what it says
        base = [e for e in rows if (e.get('y'), e.get('m'), e.get('d')) == pick]
        if not base:
            raise SystemExit(f'calendar_fixes: {k} has no row dated {pick}')
        keep = dict(best_same_date(base, wp))
        keep.update(fx.get('set', {}))
    elif len(dates) == 1:
        keep = dict(best_same_date(rows, wp))
    else:
        return None
    if fx and 'v' in fx:   # the fix names its variants and their sources itself
        keep['v'] = fx['v']
        return keep
    v = list(keep.get('v', []))
    for e in rows:
        same_date = (e.get('y'), e.get('m'), e.get('d')) == (keep.get('y'), keep.get('m'), keep.get('d'))
        same_place = (e.get('pl') or '') in (keep.get('pl') or '')
        if not (same_date and same_place):
            x = variant(e)
            if x not in v:
                v.append(x)
    if v:
        keep['v'] = v
    return keep


def resolve(events, fixes, W):
    groups, order = {}, []
    for i, e in enumerate(events):
        k = key(e)
        if k is None:
            order.append(('one', i))
            continue
        if k not in groups:
            groups[k] = []
            order.append(('grp', k))
        groups[k].append(e)
    out, missing = [], []
    for kind, x in order:
        if kind == 'one':
            out.append(events[x])
            continue
        rows = groups[x]
        if len(rows) == 1:   # already one row (a fix applies only while there are duplicates, so reruns change nothing)
            out.append(rows[0])
            continue
        keep = fix_group(x, rows, fixes, W)
        if keep is None:
            missing.append((x, rows))
            out.extend(rows)
        else:
            out.append(keep)
    return out, missing


# A month-only row ("d": 0) is never a day: the "next date with something on it" pickers skip it.
SKIP_MONTH_ONLY = [
    ('calendar.html', 'return EVENTS.filter(shown).slice().sort((a, b) => key(a) - key(b))[0];',
     'return EVENTS.filter((e) => e.d && shown(e)).sort((a, b) => key(a) - key(b))[0];   /* FQC-017: month-only rows are not days */'),
    ('index.html', 'var n = E.slice().sort(function (a, b) { return key(a) - key(b); })[0];',
     'var n = E.filter(function (e) { return e.d; }).sort(function (a, b) { return key(a) - key(b); })[0];   /* FQC-017: month-only rows are not days */'),
]


def page_edits(check, pending):
    todo = []
    for name, old, new in SKIP_MONTH_ONLY:
        if not os.path.exists(os.path.join(ROOT, name)):
            continue
        text = pending.get(name) or rd(name)
        if new in text:
            continue
        if text.count(old) != 1:
            raise SystemExit(f'{name}: expected one "next date" picker')
        print(f'{name}: month-only rows skipped by the next-date picker' + (' (would change)' if check else ''))
        todo.append((name, text.replace(old, new)))
    return todo


def main():
    check = '--check' in sys.argv
    fp = os.path.join(ROOT, 'tools', 'calendar_fixes.json')
    fixes = {k: v for k, v in (json.load(open(fp, encoding='utf-8')) if os.path.exists(fp) else {}).items() if not k.startswith('_')}
    W, bad, todo = wheel(), False, []
    for name, rx in (('calendar-data.js', DATA_RE), ('calendar.html', PAGE_RE)):
        if not os.path.exists(os.path.join(ROOT, name)):
            continue
        text = rd(name)
        m = rx.search(text)
        if not m:
            raise SystemExit(f'{name}: no calendar events found')
        events = json.loads(m.group(2))
        new, missing = resolve(events, fixes, W)
        for k, rows in missing:
            print(f'{name}: needs a decision in tools/calendar_fixes.json: {k[0]} {"+".join(k[1])}: '
                  + '; '.join(variant(e) for e in rows))
        bad = bad or bool(missing)
        if new != events:
            print(f'{name}: {len(events)} rows -> {len(new)}' + (' (would change)' if check else ''))
            todo.append((name, text[:m.start(2)] + dump(new) + text[m.end(2):]))
    pages = page_edits(check, dict(todo))
    todo = [t for t in todo if t[0] not in dict(pages)]
    if check:
        sys.exit(1 if (todo or pages or bad) else 0)
    for name, text in todo + pages:
        with open(os.path.join(ROOT, name), 'w', encoding='utf-8') as f:
            f.write(text)
    if not todo and not pages and not bad:
        print('calendar: one row per person and event')
    sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main()

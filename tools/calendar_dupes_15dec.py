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

26 Dec 2026 (Halley: one person had several births on the Timeline). The Timeline also lists `const UNDATED = [...]`
(events with no full date), which this tool never read. Now:
  * calendar.html is checked as one list, EVENTS and UNDATED together. A year-only row beside a fuller row for the same
    year is folded into the fuller one. The kept row takes the first row's place in the list, and calendar-data.js
    gets the same kept row.
  * the life rows on every Wheel page are checked: one couple married twice, a second birth or death, a birth or death
    year that differs from the card, and "Lived here" after a death. "_life" in calendar_fixes.json says what each
    wrong row becomes (null removes it).
  * a birth or death year or month on the calendar that differs from the Wheel card fails the check.

Identical in georgeson-hiam, harris-ledford-archive and mustermann-vandersample.
Run from the archive root:  python3 -I tools/calendar_dupes_15dec.py [--check]
--check exits 1 if a duplicate is left or a file would change. Idempotent.
"""
import glob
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
UNDATED_RE = re.compile(r'(const UNDATED = )(\[.*?\])(;\n)', re.S)
PEOPLE_RE = re.compile(r'(const ANCESTORS = )(\{.*?\})(;\n)', re.S)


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


def finest(rows):
    """The rows with the fullest date, when every other row says the same with less detail; else None."""
    def dt(e):
        return (e.get('y'), e.get('m') or 0, e.get('d') or 0)
    top = max((dt(e) for e in rows), key=lambda t: (bool(t[1]), bool(t[2])))
    if all(dt(e)[0] == top[0] and dt(e)[1] in (0, top[1]) and dt(e)[2] in (0, top[2]) for e in rows):
        return [e for e in rows if dt(e) == top]
    return None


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
    elif finest(rows):   # "1838" beside "20 May 1838": the same event, less exactly dated
        keep = dict(best_same_date(finest(rows), wp))
        if not keep.get('pl'):
            keep['pl'] = max((e.get('pl') or '' for e in rows), key=len)
    else:
        return None
    if fx and 'v' in fx:   # the fix names its variants and their sources itself
        keep['v'] = fx['v']
        return keep
    v = list(keep.get('v', []))
    for e in rows:
        same_date = (e.get('y'), e.get('m'), e.get('d')) == (keep.get('y'), keep.get('m'), keep.get('d'))
        same_place = (e.get('pl') or '') in (keep.get('pl') or '')
        less = same_place and e.get('y') == keep.get('y') and e.get('m') in (0, keep.get('m')) and e.get('d') in (0, keep.get('d'))
        if not (same_date and same_place) and not less:   # the same date with less detail is not another version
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


def year(t):
    m = re.search(r'\b(\d{4})\b', str(t or ''))
    return int(m.group(1)) if m else None


def life_problems(people):
    """What is wrong in the life rows of one Wheel page: [(person ids, words)]."""
    out, seen = [], set()
    by = {a.get('ahn'): a for a in people.values()}
    for a in people.values():
        life = [x for x in a.get('life') or [] if isinstance(x, list)]
        if a.get('private') or not life:
            continue
        for word, field in (('Born', 'birthDate'), ('Died', 'deathDate')):
            rows = [x for x in life if x[0] == word]
            if len(rows) > 1:
                out.append((a['pid'], f'{len(rows)} "{word}" rows'))
            if any(year(x[1]) and year(a.get(field)) and year(x[1]) != year(a.get(field)) for x in rows):
                out.append((a['pid'], f'"{word}" row and card differ'))
        died = year(a.get('deathDate'))
        if died and any(x[0] == 'Lived here' and year(x[1]) and year(x[1]) > died for x in life):
            out.append((a['pid'], '"Lived here" after the death'))
        wife = by.get((a.get('ahn') or 0) + 1) if (a.get('ahn') or 0) % 2 == 0 else None
        if wife:
            shared = [x for x in life if x[0] == 'Married' and x in (wife.get('life') or [])]
            pair = a['pid'] + '+' + wife['pid']
            if len(shared) > 1 and pair not in seen:
                seen.add(pair)
                out.append((pair, f'one couple married {len(shared)} times'))
    return out


def fix_life(text, people, fixes):
    """Rewrites only the life list of the people named in "_life", so the rest of the page keeps its bytes."""
    for a in people.values():
        life = a.get('life') or []
        new = []
        for x in life:
            y = next((n for old, n in fixes.get(a.get('pid'), []) if old == x), x)
            if y is not None and y not in new:
                new.append(y)
        if new == life:
            continue
        old_text = '"life":' + dump(life)
        i = text.index(old_text, text.index('"pid":"' + a['pid'] + '"'))
        text = text[:i] + '"life":' + dump(new) + text[i + len(old_text):]
    return text


def wheels(check, life_fixes):
    """(changed pages, problem left?) for every page that carries the Wheel people."""
    todo, bad = [], False
    for name in sorted(os.path.basename(p) for p in glob.glob(os.path.join(ROOT, 'wheel*.html'))):
        text = rd(name)
        shown = re.sub(r'wheel-[0-9a-z-]{8,}', 'wheel*', name)
        m = PEOPLE_RE.search(text)
        if not m:
            continue
        new = fix_life(text, json.loads(m.group(2)), life_fixes)
        if new != text:
            print(f'{shown}: life rows corrected' + (' (would change)' if check else ''))
            todo.append((name, new))
        for who, what in life_problems(json.loads(PEOPLE_RE.search(new).group(2))):
            print(f'{shown}: {who}: {what}')
            bad = bad or 'trial' not in name
    return todo, bad


def against_wheel(events, W):
    """Calendar births and deaths whose year or month is not the card's."""
    out = []
    for e in events:
        k = key(e)
        if k and len(k[1]) == 1 and k[0] in ('Birth', 'Death'):
            card = W.get(k[1][0], {}).get(k[0], ('', ''))[0]
            y, m = year(card), next((n for n, w in enumerate(MN, 1) if w in card), 0)
            if y and e.get('y') and (e['y'] != y or (m and e.get('m') and e['m'] != m)):
                out.append(f'{k[1][0]} {k[0]}: calendar {when(e)}, card {card}')
    return out


def main():
    check = '--check' in sys.argv
    fp = os.path.join(ROOT, 'tools', 'calendar_fixes.json')
    raw = json.load(open(fp, encoding='utf-8')) if os.path.exists(fp) else {}
    fixes = {k: v for k, v in raw.items() if not k.startswith('_')}
    W, bad, todo, kept = wheel(), False, [], {}
    for name, rxs in (('calendar.html', (PAGE_RE, UNDATED_RE)), ('calendar-data.js', (DATA_RE,))):
        if not os.path.exists(os.path.join(ROOT, name)):
            continue
        text = rd(name)
        found = [rx.search(text) for rx in rxs]
        if not all(found):
            raise SystemExit(f'{name}: no calendar events found')
        lists = [json.loads(m.group(2)) for m in found]
        events = [e for part in lists for e in part]
        new, missing = resolve(events, fixes, W)
        if name == 'calendar.html':
            kept = {key(e): e for e in new if key(e)}
        else:   # the second copy says what the page says
            new = [kept.get(key(e), e) if key(e) else e for e in new]
        for k, rows in missing:
            print(f'{name}: needs a decision in tools/calendar_fixes.json: {k[0]} {"+".join(k[1])}: '
                  + '; '.join(variant(e) for e in rows))
        off = against_wheel(new, W)
        for line in off:
            print(f'{name}: {line}')
        bad = bad or bool(missing) or bool(off)
        if new != events:
            print(f'{name}: {len(events)} rows -> {len(new)}' + (' (would change)' if check else ''))
            first = {key(e) for e in lists[0] if key(e)}   # a kept row stays in the list its first row was in
            plain = [dump(e) for e in lists[0]]
            parts = [[], []]
            for e in new:
                parts[0 if (key(e) in first if key(e) else dump(e) in plain) or len(lists) == 1 else 1].append(e)
            for m, part in reversed(list(zip(found, parts))):
                text = text[:m.start(2)] + dump(part) + text[m.end(2):]
            todo.append((name, text))
    w_todo, w_bad = wheels(check, raw.get('_life', {}))
    todo += w_todo
    bad = bad or w_bad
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

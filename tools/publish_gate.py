#!/usr/bin/env python3
"""Publish gate: the site may hold only what the sheet marks Public.

Reads a sheet export (People.csv, Events.csv, Images.csv in one folder,
columns found by header name, never by letter) and the site's own data, and
fails if the site publishes:

Which Publication values may appear depends on the site (sheet §17, merge 12): a family site
(site.json "audience": "family", the default) allows "Public" and "Family site"; the showcase or
anything public ("audience": "public") allows "Public" only.

  1. a person whose People "Publication" isn't allowed here (Wheel, Discoveries,
     Calendar, StoryMap people, Family stories). A Wheel placeholder marked
     private carries no data and is allowed.
  2. a Calendar card whose event row isn't allowed here, or whose
     "Includes a living person?" is Yes (held unless the founder says otherwise).
  3. a hosted picture whose Images row isn't allowed here.
  4. PRV04 (TR-EXP-05): a card participant with no Person ID, unless the
     event's "Mentioned (no ID)" lists that name.

People, events or pictures the gate can't match to a sheet row are listed as
warnings, not failures. The export is real family data: keep it outside the
repo and pass its folder:

  python3 tools/publish_gate.py --export /path/to/export [--hold E022,...]

Exit 0 = pass, 1 = something published that shouldn't be, 2 = no usable export.
"""
import argparse, csv, glob, json, os, re, sys

IMG_EXT = ('.jpg', '.jpeg', '.png', '.webp', '.gif')
NOT_RECORDS = re.compile(r'(^|/)(favicon|apple-touch-icon|preview|og-|icon|frog|grandstander|logo)', re.I)


def table(folder, name, need):
    path = os.path.join(folder, name + '.csv')
    if not os.path.exists(path):
        sys.exit(f'publish gate: no {name}.csv in {folder}')
    rows = list(csv.reader(open(path, encoding='utf-8-sig', newline='')))
    if not rows:
        return []
    head = [h.strip() for h in rows[0]]
    for col in need:
        if col not in head:
            print(f'publish gate: {name}.csv has no "{col}" column (found by header, not letter)')
            sys.exit(2)
    return [dict(zip(head, r + [''] * (len(head) - len(r)))) for r in rows[1:] if any(c.strip() for c in r)]


def block(text, name):
    """Return the JSON value assigned to NAME in a page or script, or None."""
    m = re.search(r'(?:const|var|let|window\.)\s*' + name + r'\s*=\s*', text)
    if not m:
        return None
    i = m.end()
    while True:  # skip spaces and /*MARKER*/ comments before the value
        while i < len(text) and text[i] in ' \t\n':
            i += 1
        if text.startswith('/*', i):
            i = text.index('*/', i) + 2
        else:
            break
    try:
        val, _ = json.JSONDecoder().raw_decode(text, i)
        return val
    except ValueError:
        return None


def read(path):
    try:
        return open(path, encoding='utf-8').read()
    except OSError:
        return ''


def split_ids(cell):
    return [p for p in re.split(r'[,;\s]+', cell or '') if re.fullmatch(r'P\d+', p)]


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--export', default=os.environ.get('FF_SHEET_EXPORT'), help='folder with People.csv, Events.csv, Images.csv (or set FF_SHEET_EXPORT)')
    ap.add_argument('--site', default='.', help='site folder (default: here)')
    ap.add_argument('--hold', default='', help='extra event IDs to hold, comma separated')
    ap.add_argument('-v', action='store_true', help='list every warning')
    a = ap.parse_args()
    if not a.export or not os.path.isdir(a.export):
        print('publish gate: no sheet export. Export People, Events and Images as CSV to a folder outside the repo '
              'and pass --export (or set FF_SHEET_EXPORT). Not passed.')
        return 2

    people = table(a.export, 'People', ['Person ID', 'Publication'])
    events = table(a.export, 'Events', ['Event ID', 'Person ID(s)', 'Event', 'Publication', 'Includes a living person?'])
    images = table(a.export, 'Images', ['File name', 'Publication'])
    pub_person = {r['Person ID'].strip(): r['Publication'].strip() for r in people if r['Person ID'].strip()}
    pub_image = {os.path.basename(r['File name'].strip()): r['Publication'].strip() for r in images if r['File name'].strip()}
    held = {h.strip() for h in a.hold.split(',') if h.strip()}
    try:
        cfg = json.load(open(os.path.join(a.site, 'site.json'), encoding='utf-8'))
    except (OSError, ValueError):
        cfg = {}
    audience = cfg.get('audience', 'family')
    if audience not in ('family', 'public'):
        print(f'publish gate: site.json "audience" must be "family" or "public", not {audience!r}'); return 2
    ALLOWED = {'Public', 'Family site'} if audience == 'family' else {'Public'}

    fails, warns = [], []
    site = a.site
    pages = {os.path.relpath(p, site): read(p) for p in glob.glob(os.path.join(site, '*.html')) + glob.glob(os.path.join(site, '*.js'))}

    # ---- people ----
    seen = {}  # pid -> where
    def person(pid, where):
        if pid:
            seen.setdefault(pid, set()).add(where)
    wheel = pages.get('wheel.html', '')
    anc = block(wheel, 'ANCESTORS') or {}
    for v in anc.values():
        if not v.get('private'):
            person(v.get('pid'), 'Wheel')
    for pid in (block(wheel, 'STORY_PEOPLE') or {}):
        person(pid, 'Family stories')
    for f, t in pages.items():
        dp = block(t, 'DISCOVERY_PEOPLE')
        for p in dp or []:
            person(p.get('id'), 'Discoveries')
    lp = block(pages.get('storymap.html', ''), 'LINE_PEOPLE') or {}
    for v in lp.values():
        person(v.get('pid'), 'StoryMap')

    # ---- calendar cards ----
    cards = []
    for f, t in pages.items():
        for name in ('EVENTS', 'UNDATED'):
            v = block(t, name)
            if isinstance(v, list) and v and isinstance(v[0], dict) and 'p' in v[0]:
                cards += v
    def norm(x):
        return re.sub(r'[^a-z0-9]+', ' ', (x or '').lower()).strip()
    def num(x):
        x = str(x or '').strip()
        return str(int(x)) if x.isdigit() and int(x) else ''
    by_key, by_loose = {}, {}
    for r in events:
        names = norm(r.get('Person(s)', ''))
        by_key.setdefault((norm(r['Event']), num(r.get('Year')), num(r.get('Month')), num(r.get('Day')), names), []).append(r)
        by_loose.setdefault((norm(r['Event']), num(r.get('Year')), names), []).append(r)
    unmatched = 0
    for c in cards:
        for _, pid in c.get('p', []):
            person(pid, 'Calendar')
        names = norm(' & '.join(n for n, _ in c.get('p', [])))
        rows = (by_key.get((norm(c.get('e')), num(c.get('y')), num(c.get('m')), num(c.get('d')), names))
                or by_loose.get((norm(c.get('e')), num(c.get('y')), names)) or [])
        label = f"{c.get('e')} {c.get('y') or ''} {' & '.join(n for n, _ in c.get('p', []))}".replace('  ', ' ').strip()
        if not rows:
            unmatched += 1
            warns.append(f'Calendar card with no matching event row: {label}')
            continue
        for row in rows:  # identical cards can come from more than one row: every one must pass
            eid = row['Event ID'].strip()
            if row['Publication'].strip() not in ALLOWED:
                fails.append(f'Calendar shows {eid} ({label}), Publication "{row["Publication"].strip()}"')
            elif row['Includes a living person?'].strip() == 'Yes':
                fails.append(f'Calendar shows {eid} ({label}), includes a living person')
            elif eid in held:
                fails.append(f'Calendar shows {eid} ({label}), held')
            # PRV04: every participant is linked by ID or listed in Mentioned (no ID)
            pnames = [n.strip() for n in re.split(r'\s*(?:&|;)\s*', row.get('Person(s)', '')) if n.strip()]
            ids = split_ids(row['Person ID(s)'])
            mentioned = {norm(m) for m in re.split(r'[;,]', row.get('Mentioned (no ID)', '')) if m.strip()}
            if len(pnames) > len(ids):
                extra = [n for n in pnames if norm(n) not in mentioned]
                if len(extra) > len(ids):
                    fails.append(f'PRV04: {eid} ({label}) names {len(pnames)} people, {len(ids)} with a Person ID, '
                                 f'and Mentioned (no ID) doesn\'t list the rest')

    for pid, where in sorted(seen.items()):
        p = pub_person.get(pid)
        if p is None:
            warns.append(f'{pid} ({", ".join(sorted(where))}) is not on the People tab')
        elif p not in ALLOWED:
            fails.append(f'{pid} ({", ".join(sorted(where))}) is published, People Publication "{p}"')

    # ---- hosted pictures ----
    files = []
    for ext in IMG_EXT:
        files += glob.glob(os.path.join(site, '*' + ext)) + glob.glob(os.path.join(site, 'images', '**', '*' + ext), recursive=True)
    no_row = 0
    for path in sorted(set(files)):
        rel = os.path.relpath(path, site)
        if NOT_RECORDS.search(rel):
            continue
        p = pub_image.get(os.path.basename(path))
        if p is None:
            no_row += 1
            warns.append(f'picture with no Images row: {rel}')
        elif p not in ALLOWED:
            fails.append(f'picture {rel} is hosted, Images Publication "{p}"')

    print(f'Publish gate ({audience} site: allows {" and ".join(sorted(ALLOWED))}): {len(seen)} people, {len(cards)} calendar cards, {len(files)} pictures checked. '
          f'{len(fails)} problems; {len(warns)} warnings ({unmatched} cards and {no_row} pictures with no sheet row).')
    for f in fails:
        print('  FAIL ' + f)
    for w in (warns if a.v else warns[:10]):
        print('  warn ' + w)
    if len(warns) > 10 and not a.v:
        print(f'  ... {len(warns) - 10} more warnings (-v lists them)')
    return 1 if fails else 0


if __name__ == '__main__':
    sys.exit(main())

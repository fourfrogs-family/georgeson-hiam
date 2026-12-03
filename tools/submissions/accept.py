"""Add accepted cousin submissions to the Wheel.

Run from the repo root (or point --site at a copy):

    python3 -I tools/submissions/accept.py decisions.json [--site DIR] [--dry-run]

decisions.json is a list, one entry per Accepted row of the review sheet, written
after Halley has approved the wording:

    {"row": 3,                       # row in the review sheet
     "source_file": "/path/to/original.heic",
     "drive_link": "https://drive.google.com/file/d/...",
     "pids": ["P138"],               # Wheel people it is attached to
     "kind": "photo",                # short word for the file name: photo, letter, certificate ...
     "year": "1955",                 # "" if unknown
     "title": "...", "caption": "...",
     "type": "Family photo",         # or Portrait, Obituary ... (the Wheel's Visual_Type list)
     "shows": "",                    # if the subject is not on the Wheel: "Shows a daughter, Anna Berg"
     "shared_by": "Jo Larson",       # "" unless the cousin ticked "Credit me by name"
     "ok_to_show": true,             # the cousin's "fine to show" tick
     "living": false,                # the cousin's "someone is still living" tick
     "living_cleared": false,        # true only when Halley has said this one may be shown
     "minor": false,                 # the cousin's "a child who is under 18 today is in it" tick
     "place_id": "LACROSSE",         # from "[Place: ID]" in the Where cell, when the cousin tapped a suggestion
     "where_typed": "",              # what the cousin typed, when it is not a place already on the site
     "event_id": "",                 # the Events tab row this image belongs to (a wedding photo -> that marriage), if any
     "storymap": false,              # true only if it shows somewhere the family lived or moved through (needs a place_id on the site)
     "lore": ""}                     # exact title of the Family Lore story it belongs with, if any

It refuses anything without ok_to_show, anything with living people that
Halley has not cleared, and anything showing a child who is under 18 today
(no override: nobody under 18 appears on a public page). It strips camera data (including GPS) from every image.
It writes accept_report.json: the Master Sheet Images rows and What's new lines.
Every photo should carry a Place ID. A known place_id fills the Place ID and
coordinates of the Images row; a typed place that is not on the site yet is
listed under "places_to_add" so a Places row can be proposed to Halley.

With "storymap": true and a known place, the item is also added to DOCS in
storymap.html, marked as shared ("sh"). The StoryMap and Timeline attach it
to the nearest stop of that person's branch (within 35 km), the same way they
place every other record. Without a known place it stays on the Wheel only.
The StoryMap is about migration: use "storymap" only for a place the family
lived in or moved through, not for where an occasion happened to be held.

With "lore": "Story title", the item joins that family story as an extra
picture (the story's "more" list) and is not pinned to a stop.
"""
import argparse
import datetime
import json
import os
import re
import subprocess
import sys
import tempfile

from PIL import Image, ImageOps

BASE = 'https://halleyarchives.github.io/familyimages/'   # full address: only for the sheet's report row
PAGE_BASE = ''   # pages name pictures by relative address, so the live copy serves its own (3 Dec 2026)
KEY = 'const ANCESTORS = '
MAX_SIDE = 3200


def fail(msg):
    sys.exit('STOPPED: ' + msg)


def load_image(path):
    ext = os.path.splitext(path)[1].lower()
    tmp = None
    if ext == '.pdf':
        tmp = tempfile.mkdtemp()
        subprocess.run(['pdftoppm', '-r', '200', '-jpeg', '-f', '1', '-l', '1', path, os.path.join(tmp, 'p')], check=True)
        path = os.path.join(tmp, sorted(os.listdir(tmp))[0])
    try:
        im = Image.open(path)
        im.load()
    except Exception:
        # iPhone HEIC and anything else Pillow cannot read: let ImageMagick convert it
        tmp = tmp or tempfile.mkdtemp()
        out = os.path.join(tmp, 'converted.png')
        subprocess.run(['convert', path + '[0]', '-auto-orient', out], check=True)
        im = Image.open(out)
        im.load()
    im = ImageOps.exif_transpose(im).convert('RGB')
    if max(im.size) > MAX_SIDE:
        im.thumbnail((MAX_SIDE, MAX_SIDE), Image.LANCZOS)
    return im


def slug(text):
    return re.sub(r'[^A-Za-z0-9]+', '-', text).strip('-') or 'item'


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('decisions')
    ap.add_argument('--site', default='.')
    ap.add_argument('--dry-run', action='store_true')
    args = ap.parse_args()

    wheel_path = os.path.join(args.site, 'wheel.html')
    page = open(wheel_path, encoding='utf-8').read()
    start = page.index(KEY) + len(KEY)
    ancestors, length = json.JSONDecoder().raw_decode(page[start:])
    if json.dumps(ancestors, ensure_ascii=False) != page[start:start + length]:
        fail('wheel.html data would not be rewritten exactly; do not edit it with this tool.')
    by_pid = {a['pid']: a for a in ancestors.values() if a.get('pid')}
    m = re.search(r'const PLACES\s*=\s*', page)
    places = json.JSONDecoder().raw_decode(page[m.end():])[0] if m else {}

    story_path = os.path.join(args.site, 'storymap.html')
    story = open(story_path, encoding='utf-8').read() if os.path.exists(story_path) else ''
    sm = re.search(r'const DOCS\s*=\s*', story)
    docs, docs_len = (json.JSONDecoder().raw_decode(story[sm.end():]) if sm else ([], 0))
    if sm and json.dumps(docs, ensure_ascii=False, separators=(',', ':')) != story[sm.end():sm.end() + docs_len]:
        fail('storymap.html record list would not be rewritten exactly; do not edit it with this tool.')
    docs_added = 0
    lm = re.search(r'(?:const|let|var) FAMILY_LORE\s*=\s*', story)
    lore, lore_len = (json.JSONDecoder().raw_decode(story[lm.end():]) if lm else ([], 0))
    if lm and json.dumps(lore, ensure_ascii=False) != story[lm.end():lm.end() + lore_len]:
        fail('storymap.html story list would not be rewritten exactly; do not edit it with this tool.')

    decisions = json.load(open(args.decisions, encoding='utf-8'))
    year_now = datetime.date.today().year
    report = {'images_rows': [], 'whats_new': [], 'files': [], 'review_rows_done': [], 'places_to_add': [], 'storymap': []}
    jobs = []

    # Check everything first, so a problem in one entry changes nothing.
    for d in decisions:
        tag = 'row %s' % d.get('row')
        if d.get('ok_to_show') is not True:
            fail(tag + ': the cousin did not tick "fine to show on the family site".')
        if d.get('minor'):
            fail(tag + ': a child who is under 18 today is in it. Nobody under 18 appears on a public page.')
        if d.get('living') and d.get('living_cleared') is not True:
            fail(tag + ': someone in it is still living and Halley has not cleared it.')
        for field in ('title', 'caption', 'source_file'):
            if not str(d.get(field) or '').strip():
                fail(tag + ': missing ' + field)
        if not os.path.exists(d['source_file']):
            fail(tag + ': file not found: ' + d['source_file'])
        if not d.get('pids'):
            fail(tag + ': no Wheel person to attach it to.')
        if str(d.get('lore') or '').strip() and not any(st['title'] == d['lore'].strip() for st in lore):
            fail(tag + ': no family story is titled "%s".' % d['lore'].strip())
        for pid in d['pids']:
            if pid not in by_pid:
                fail(tag + ': %s is not on the Wheel.' % pid)
            if by_pid[pid].get('private'):
                fail(tag + ': %s is a private person on the Wheel.' % pid)
        jobs.append(d)

    taken = set(os.listdir(args.site))
    for d in jobs:
        people = [by_pid[p] for p in d['pids']]
        year = str(d.get('year') or '').strip()
        surname = slug(people[0].get('surname') or people[0]['name'].split()[-1])
        stem = '%s_%s_%s_%s' % ('-'.join(d['pids']), surname, slug(d.get('kind') or 'photo').lower(), slug(year) if year else 'year-unknown')
        name, n = stem + '.jpg', 1
        while name in taken:
            n += 1
            name = '%s-%d.jpg' % (stem, n)
        taken.add(name)

        im = load_image(d['source_file'])
        by = str(d.get('shared_by') or '').strip()
        citation = 'Family collection; shared by %s, %d.' % (by or 'a family member', year_now)
        entry = {'url': PAGE_BASE + name, 'title': d['title'].strip(), 'year': year, 'caption': d['caption'].strip(),
                 'citation': citation, 'type': d.get('type') or 'Family photo', 'hero': False, 'shared': True}
        if str(d.get('shows') or '').strip():
            entry['shows'] = d['shows'].strip()
        for person in people:
            person.setdefault('images', []).append(dict(entry))

        if not args.dry_run:
            im.save(os.path.join(args.site, name), 'JPEG', quality=90, optimize=True)  # no camera data is written
        report['files'].append({'file': name, 'size': list(im.size)})
        place_id = str(d.get('place_id') or '').strip()
        place = places.get(place_id)
        lat = '%.6f' % place['lat'] if place else ''
        lon = '%.6f' % place['lon'] if place else ''
        if not place:
            typed = str(d.get('where_typed') or '').strip()
            report['places_to_add'].append({'row': d.get('row'), 'file': name, 'place_id': place_id, 'typed': typed,
                                            'note': 'No Place ID on the site for this photo. Propose a Places row, or confirm it has no place.'})
            place_id = place_id if place_id else ''
        story_title = str(d.get('lore') or '').strip()

        def doc_entry(lat, lon, words_for_place):
            names = [p['name'] for p in people]
            words = sorted({w for n in names for w in re.sub(r'[^\w\s-]', ' ', n.lower()).split()})
            e = {'u': PAGE_BASE + name, 'f': name, 't': entry['title'], 'y': int(year) if year.isdigit() else None,
                 'c': entry['caption'], 's': citation, 'k': entry['type'], 'h': False,
                 'b': sorted({(p.get('branch') or '').lower() for p in people} - {''}),
                 'n': names, 'l': ' '.join(words + [name.lower()]), 'w': words_for_place}
            if lat is not None:
                e['la'], e['lo'] = lat, lon
            e.update({'sx': 'Source: ' + citation, 'kd': year, 'pp': [[p['name'], p['pid']] for p in people], 'sh': True})
            return e

        if story_title:
            docs.append(doc_entry(None, None, []))       # no place: it belongs to the story, not to a stop
            st = next(x for x in lore if x['title'] == story_title)
            st.setdefault('more', []).append(name)
            docs_added += 1
            report['storymap'].append({'row': d.get('row'), 'file': name, 'added': True, 'story': story_title})
        elif d.get('storymap'):
            if not place or not sm:
                report['storymap'].append({'row': d.get('row'), 'file': name, 'added': False,
                                           'why': 'No place on the site to pin it to; it is on the Wheel only.'})
            else:
                docs.append(doc_entry(place['lat'], place['lon'],
                                      list(dict.fromkeys(w for w in re.sub(r'[^\w\s]', ' ', place['n'].lower()).split() if len(w) > 3))[:3]))
                docs_added += 1
                report['storymap'].append({'row': d.get('row'), 'file': name, 'added': True, 'place': place['n']})
        report['images_rows'].append([
            name, ', '.join(d['pids']), entry['title'], year, place_id, citation,
            'Yes (shared by family for the site)', people[0].get('branch') or '', d.get('drive_link') or '',
            entry['type'], 'No', 'Yes', 'Hold-Exclude', '', lat, lon, BASE + name,
            entry['title'], entry['caption'], 'Source: ' + citation, '', '', 'No', str(d.get('event_id') or '').strip()])
        kind_word = 'photo' if entry['type'] in ('Family photo', 'Portrait') else 'document'
        for person in people:
            report['whats_new'].append({'text': 'New %s for %s' % (kind_word, person['name']),
                                        'link': 'wheel.html?person=' + person['pid']})
        report['review_rows_done'].append(d.get('row'))

    new_page = page[:start] + json.dumps(ancestors, ensure_ascii=False) + page[start + length:]
    if not args.dry_run:
        if docs_added:
            # the story list sits after the record list in the page, so write it first
            out = story[:lm.end()] + json.dumps(lore, ensure_ascii=False) + story[lm.end() + lore_len:]
            out = out[:sm.end()] + json.dumps(docs, ensure_ascii=False, separators=(',', ':')) + out[sm.end() + docs_len:]
            open(story_path, 'w', encoding='utf-8').write(out)
        open(wheel_path, 'w', encoding='utf-8').write(new_page)
        json.dump(report, open('accept_report.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print(json.dumps(report, ensure_ascii=False, indent=1))
    print('%s%d item(s).' % ('DRY RUN, nothing written: ' if args.dry_run else 'Done: ', len(jobs)))


if __name__ == '__main__':
    main()

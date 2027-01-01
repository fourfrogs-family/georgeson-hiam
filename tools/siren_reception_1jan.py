#!/usr/bin/env python3
"""Thomas Duane Hiam on the map (Halley, 1 Jan 2027: public pages "should name him and include him in the wheels / maps etc!").

Siren, Wisconsin left the map on 25 December with the only picture there (tools/place_hold_25dec.py). This puts the place
back with one line, his name and the year, and the photo, now that Halley has said
everyone in it agreed. He is living, so nothing else about him is added: no day,
no birth details, no list of places in his life.

  python3 -I tools/siren_reception_1jan.py [--check]     idempotent
Run after tools/build_places.py or any StoryMap rebuild, then places_regions_31dec.js, site_search_26dec.js, version_tags.
"""
import json, os, re, sys
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CHECK, DEC = '--check' in sys.argv, json.JSONDecoder()
PID, NAME = 'SIREN_WI', 'Siren, Wisconsin'
PIC = 'img-cddeeazxrm.jpg'
WHO = ['Thomas Duane Hiam', 'P006']
PLACE = {'n': NAME, 'a': 'Burnett Co., Wisconsin', 'lat': '45.786', 'lng': '-92.381', 'br': ['hiam'], 'yr': [2023, 2023],
         'ev': [{'y': 2023, 'm': 0, 'd': 0, 'e': 'Reception', 'p': [WHO], 'b': 'hiam', 'k': '{w} was at a family wedding reception'}],
         'docs': [{'f': PIC, 't': 'Tom Hiam at a family wedding reception', 'y': '2023', 'k': 'photo', 'w': 'P006'}], 'eras': [], 'from': [], 'to': []}
PIN = {'id': PID, 'n': NAME, 'lat': 45.786, 'lng': -92.381, 'b': 'hiam', 'br': ['hiam'], 'yr': [2023, 2023], 't': '',
       'ev': 1, 'np': 1, 'ph': 1, 'dc': 0, 'ppl': [WHO], 's': 2}
js = lambda v: json.dumps(v, ensure_ascii=False, separators=(',', ':'))
changed = []


def save(f, old, new):
    if new != old:
        changed.append(f)
        if not CHECK: open(f, 'w', encoding='utf-8').write(new)


def one(s, a, b, what):
    if s.count(a) != 1: sys.exit(f'siren_reception: {what}: found {s.count(a)}')
    return s.replace(a, b)


s0 = s = open('places.html', encoding='utf-8').read()
m = re.search(r'const PLACES = ', s); obj, end = DEC.raw_decode(s, m.end())
if obj.get(PID) != PLACE:
    obj[PID] = PLACE
    s = s[:m.end()] + js(obj) + s[end:]
if f'"{PID}":"{NAME}"' not in s:   # the place-name lookup beside PLACES
    s = one(s, '"COON_RAPIDS":"Coon Rapids, Minnesota"', f'"COON_RAPIDS":"Coon Rapids, Minnesota","{PID}":"{NAME}"', 'place names')
save('places.html', s0, s)

s0 = s = open('storymap.html', encoding='utf-8').read()
if js(PIN) not in s:
    s = re.sub(r'\{"id":"%s",.*?"s":\d+\},' % PID, '', s)
    s = one(s, '{"id":"COON_RAPIDS",', js(PIN) + ',{"id":"COON_RAPIDS",', 'map pins')
s = s.replace(f'"{PID}":[""]', f'"{PID}":["hiam"]')
save('storymap.html', s0, s)
print('siren_reception:', ('out of date: ' if CHECK else 'changed ') + ', '.join(changed) if changed else 'up to date')
sys.exit(1 if CHECK and changed else 0)

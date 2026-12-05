#!/usr/bin/env python3
"""Site chat 6, 5 Dec 2026, Halley's go at 11:52 am:
- Irene Rosenow (P512) public in full: her death and burial cards carry her later married name
  as the sheet has it ("Irene (Rosenow) Polly"), and her birth card (5 February 1937, sheet row as
  built by tools/build_calendar.py) joins the Calendar. calendar.html and calendar-data.js.
- Wilhelmine Rajman (P020): the Wheel card's note no longer uses the petition's word for her
  daughters' parentage; it says the petition names no father (rules: sensitive parentage stays
  off public pages without the owner's call). wheel.html.
Run from the repo root after tools/newspapers_round_5dec.py. Asserts every target; runs once."""
import json, sys

dec = json.JSONDecoder()
ORD = {'Birth': 0, 'Baptism': 1, 'Engagement': 2, 'Marriage': 3}


def block(h, marker):
    i = h.index(marker) + len(marker)
    while h[i] in ' \t\n':
        i += 1
    obj, n = dec.raw_decode(h[i:])
    orig = h[i:i + n]
    for ea in (False, True):
        for sep in ((', ', ': '), (',', ':')):
            if json.dumps(obj, ensure_ascii=ea, separators=sep) == orig:
                return obj, i, i + n, (lambda o, ea=ea, sep=sep: json.dumps(o, ensure_ascii=ea, separators=sep))
    sys.exit(marker + ': cannot reproduce its JSON style')


POLLY = ['Irene Annie Rosenow (Polly)', '']
BIRTH = {"m": 2, "d": 5, "y": 1937, "e": "Birth", "p": [['Irene Annie Rosenow', '']],
         "pl": "Near Hayward, Sawyer County, Wisconsin", "b": "rosenow",
         "t": "Irene Annie Rosenow born at Hayward, Sawyer Co., Wisconsin, while Walter and Jenny were farming there"}
TEXT = {
    (1978, 2, 25): "Irene (Rosenow) Polly, 41, of Greenfield, died unexpectedly on a Saturday afternoon at West Allis Memorial Hospital, before her mother.",
    (1978, 3, 1): "Funeral for Irene (Rosenow) Polly at the Holly Funeral Home, Waupaca (Rev. Eugene Gaurker); burial in the Lind Center Cemetery.",
}


def fix(ev):
    hit = 0
    for e in ev:
        k = (e['y'], e['m'], e['d'])
        if k in TEXT and e['p'] == [['Irene Annie Rosenow', '']]:
            e['p'] = [POLLY]; e['t'] = TEXT[k]; hit += 1
    assert hit == 2, hit
    ev.append(BIRTH)
    ev.sort(key=lambda e: (e['m'], e['d'], e['y'] or 0, ORD.get(e['e'], 5)))
    return ev


for page, marker in (('calendar.html', 'const EVENTS ='), ('calendar-data.js', 'window.FAMILY_EVENTS=')):
    s = open(page, encoding='utf-8').read()
    ev, a, b, dump = block(s, marker)
    if BIRTH in ev:
        print(page, 'already done'); continue
    out = s[:a] + dump(fix(ev)) + s[b:]   # built in full before the file is opened for writing
    open(page, 'w', encoding='utf-8').write(out)

w = open('wheel.html', encoding='utf-8').read()
old = 'her 1932 petition calls both daughters illegitimate.'
if old not in w and 'names no father for either daughter' in w:
    print('wheel.html already done'); sys.exit(0)
new = 'her 1932 petition names no father for either daughter.'
assert w.count(old) == 1, w.count(old)
w = w.replace(old, new)
assert 'illegitim' not in w.lower()
open('wheel.html', 'w', encoding='utf-8').write(w)
print('done')

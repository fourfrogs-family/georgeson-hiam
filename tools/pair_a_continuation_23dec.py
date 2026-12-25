#!/usr/bin/env python3
"""PAIR-A-CONT-23DEC: what Pair A continuation batches 1-3 (Halley's sheet, written 22-23 Dec 2026 by the Research frog,
verified by the Research Desk; old -> new list in the project's private pair-a-22dec/continuation-02-26/writes-batch1-v1.md)
change on this site. Run from the archive root: python3 tools/pair_a_continuation_23dec.py [--check]. Idempotent.

1. Captions (Images S112, S118, S251, S252): the four "probably" sentences the Desk replaced.
2. People on pictures (Images col B adds): only people this site already shows (discoveries-data DISCOVERY_PEOPLE,
   which leaves out anyone living or not shared) are added, and on a page only if that page already knows them
   (branch-share Wheels keep their own people). Everyone else added on the sheet (P130-P137, P925-P933, P409-P418,
   P643/P644, P915/P916/P945, and every new Not public row P646-P689 and P949-P964) has no profile here and is not named.
Nothing else in the batches reaches the site: Events S101 and Places PIERCE_NE are not shown, and the new rows are
Not public. Held on purpose: P419-P421, the P223 family, P913 and the other
names on the Desk's held list (kept in the private Pair A notes, not here)."""
import glob, hashlib, json, os, re, sys

ROOT = os.getcwd()
CHECK = '--check' in sys.argv
changed = []

CAPTIONS = [
    ('Baptized at Mutterschied. He is the son who probably led his own family to the new Volga colony of Moor in 1766.',
     'Baptized at Mutterschied. He is the son who led his own family to the new Volga colony of Moor, where the 1767 list of first settlers names him.'),
    ('They married at Simmern. Seven years later they left the Hunsrück, probably among the founding families of Moor on the Volga.',
     'They married at Simmern. Seven years later they left the Hunsrück; the 1767 list of Moor\u2019s first settlers on the Volga names them with their children.'),
    ('The Dorferts had traded Chicago for a farm in the Town of Almond, Wisconsin, near their daughter Jenny and her children, who had moved to the area in 1942.',
     'The Dorferts had traded Chicago for a farm in the Town of Almond, Wisconsin. Their daughter Jenny and her children had moved to the area in 1942.'),
    ("Two years after their wedding, Walter and Johanna Rosenow were living at 3110 Sunnyside Avenue on Chicago's North Side; Walter was a machinist. Both had come from Berlin, and they probably met through the city's German-speaking community.",
     "Two years after their wedding, Walter and Johanna Rosenow were living at 3110 Sunnyside Avenue on Chicago's North Side; Walter was a machinist. Both had come from Berlin."),
]

# 06 F-pc-a (23 Dec): Jake Wunder's wife is on the held list (possibly living); her name leaves every page. The name
# itself is not written here (this repository is public): a match counts only if its sha256 is the held one.
HELD_SHA = '1948d31be55b893be219b6ea0a8f0904f580f4d8a000eaff0a1ecd6a694b6c16'
HELD_WIFE = [
    (r'Marriage return, Jacob \\"Jake\\" Wunder and (\w+ \w+)', 'Marriage return, Jacob \\"Jake\\" Wunder'),
    (r'Jacob \\"Jake\\" Wunder and (\w+ \w+)', 'Jacob \\"Jake\\" Wunder\u2019s marriage'),
    (r'Jake Wunder married (\w+ \w+) in ', 'Jake Wunder married in '),
    (r'Jake Wunder married (\w+ \w+)', 'Jake Wunder\u2019s marriage'),
    (r'Jake \(Jacob\) (?:&amp;|&) (\w+) \((\w+)\) Wunder', 'Jake (Jacob) Wunder and his wife'),
]
# Desk (23 Dec): the 1938 marriage return scan shows her details, so the picture is held off the site entirely
# (files removed from the tree, its StoryMap entry and web-copy listing dropped). The event stays on the Calendar.
HELD_IMG = 'img-5y3gp3icma.jpg'


def unheld(text):
    def sub(pat, rep):
        def f(m):
            who = ' '.join(m.groups())
            return rep if hashlib.sha256(who.encode('utf-8')).hexdigest() == HELD_SHA else m.group(0)
        return f
    for p, r in HELD_WIFE:
        text = re.sub(p, sub(p, r), text)
    return text


def drop_img(f, text):
    if HELD_IMG not in text: return text
    if f == 'pictures-web.js':
        return re.sub(r',\s*"' + re.escape(HELD_IMG) + '"|"' + re.escape(HELD_IMG) + r'",\s*', '', text, count=1)
    while True:
        i = text.find('"u": "' + HELD_IMG + '"'); i = i if i >= 0 else text.find('"u":"' + HELD_IMG + '"')
        if i < 0: return text
        a, b = enclosing(text, i)
        j = a
        while text[j - 1] in ' \n': j -= 1
        if text[j - 1] == ',': text = text[:j - 1] + text[b:]
        else:
            k = b
            while text[k] in ' \n': k += 1
            text = text[:a] + text[k + 1 if text[k] == ',' else b:]


# sheet row: (picture on this site, ids the batch added, in sheet order)
PICTURES = {
    123: ('img-rpgy4uzp3c.jpg', ['P023', 'P128', 'P129']),   # Marie Wunder death certificate 1936
    124: ('img-5y3gp3icma.jpg', ['P023', 'P127']),           # Jacob Wunder marriage return 1938
    126: ('img-2jgbpw65q6.jpg', ['P127', 'P131']),           # Henry Wunder death certificate 1960
    127: ('img-t3eefqkra9.jpg', ['P023', 'P127', 'P952']),   # Katherine Wunder marriage return 1962
    128: ('img-hurd5b9y5x.jpg', ['P137', 'P023', 'P127']),   # Jacob Wunder death certificate 1974
    270: ('img-7q4h6ntm9c.jpg', ['P028']),                   # 1905 state census, St. Lawrence
}


def rd(f):
    return open(os.path.join(ROOT, f), encoding='utf-8').read()


def write(f, old, new):
    if old != new:
        changed.append(f)
        if not CHECK:
            open(os.path.join(ROOT, f), 'w', encoding='utf-8').write(new)


s = rd('discoveries-data.js')
m = re.search(r'DISCOVERY_PEOPLE\s*=\s*', s)
DP = {p['id']: p for p in json.JSONDecoder().raw_decode(s, m.end())[0]}


def name_for(pid, text):
    m = re.search(r'\[\s*"((?:[^"\\]|\\.)*)"\s*,\s*"' + pid + '"', text)   # the name this page already uses
    return json.loads('"' + m.group(1) + '"') if m else DP[pid]['n']


def enclosing(s, i):
    d, a = 0, i
    while a > 0:
        a -= 1
        if s[a] == '}': d += 1
        elif s[a] == '{':
            if d == 0: break
            d -= 1
    d, b = 0, i
    while b < len(s):
        if s[b] == '{': d += 1
        elif s[b] == '}':
            if d == 0: break
            d -= 1
        b += 1
    return a, b + 1


def people(f, s):
    for row, (img, add) in PICTURES.items():
        pos = 0
        while True:
            i = s.find('"' + img + '"', pos)
            if i < 0: break
            a, b = enclosing(s, i)
            o = s[a:b]; pos = i + 1
            if not o.startswith('{') or len(o) > 5000 or ('"pp"' not in o and '"n"' not in o): continue   # an <img> tag, not a data entry
            sep = (', ', ': ') if '": ' in o else (',', ':')
            try:
                v = json.loads(o)
            except ValueError:
                sys.exit("%s: %s sits in an object that is not JSON: %r" % (f, img, o[:300]))
            if json.dumps(v, ensure_ascii=False, separators=sep) != o:
                sys.exit('%s: %s does not round-trip; edit by hand' % (f, img))
            share = f.startswith('wheel-')   # a branch-share Wheel names only the people it already holds
            ok = [p for p in add if p in DP and (not share or ('"' + p + '"') in s)]
            for p in ok:
                nm = name_for(p, s)
                if 'pp' in v and not any(len(q) > 1 and q[1] == p for q in v['pp']):
                    three = any(len(q) == 3 for q in v['pp'])
                    v['pp'].append([nm, p, DP[p]['br']] if three else [nm, p])
                if 'n' in v and nm not in v['n']:
                    v['n'].append(nm)
            n = json.dumps(v, ensure_ascii=False, separators=sep)
            s = s[:a] + n + s[b:]; pos = a + len(n)
    return s


for f in sorted(glob.glob(os.path.join(ROOT, '*.html')) + glob.glob(os.path.join(ROOT, '*.js'))):
    f = os.path.basename(f)
    s = rd(f); n = s
    for o, w in CAPTIONS:
        n = n.replace(o, w)
    n = unheld(n)
    n = drop_img(f, n)
    n = people(f, n)
    write(f, s, n)

for p in (HELD_IMG, 'web/' + HELD_IMG, 'thumbs/' + HELD_IMG, 'frames/' + HELD_IMG):
    if os.path.exists(os.path.join(ROOT, p)):
        changed.append(p + ' (removed)')
        if not CHECK: os.remove(os.path.join(ROOT, p))
f = 'tools/whats_new_snapshot.json'
if os.path.exists(os.path.join(ROOT, f)):
    s = rd(f); write(f, s, unheld(s))

# cache tags for the data files that changed
for f in [c for c in changed if c.endswith('.js') and '/' not in c]:
    body = rd(f) if not CHECK else None
    if body is None: continue
    tag = hashlib.sha256(body.encode('utf-8')).hexdigest()[:8]
    for h in glob.glob(os.path.join(ROOT, '*.html')):
        t = open(h, encoding='utf-8').read()
        u = re.sub(re.escape(f) + r'\?v=[0-9a-f]+', f + '?v=' + tag, t)
        if u != t:
            open(h, 'w', encoding='utf-8').write(u); changed.append(os.path.basename(h) + ' (tag)')

print(('would change: ' if CHECK else 'changed: ') + (', '.join(changed) or 'nothing (unchanged)'))

#!/usr/bin/env python3
"""No picture frame cuts off a head (Halley, 2 Jan 2027: "no bad cropping like this should happen"). Same file in every archive.

  python3 -I tools/picture_heads_2jan.py           # apply; safe to run again. Then tools/hide_and_seek.js,
                                                   # tools/discoveries_links_2jan.py and, last, tools/version_tags.py
  python3 -I tools/picture_heads_2jan.py --check   # exit 1 if a picture has not been looked at, or a file is out of date

What went wrong: the frames trusted an automatic face finder. It took a blacksmith's forearm for his face, so the card was cut
around the arm. Now a person looks at each picture once and writes down where the heads are, in tools/picture_heads.json:
  "heads": {"img-xxxx": [left, top, right, bottom]}   in % of the picture, with hair, hat and chin; several people share one box
  "none":  ["img-yyyy"]                               looked at, nobody in it
A picture in neither list is shown whole in Finds, the album and Home, and --check names it.

It writes picture-heads-data.js and ff-heads.js and loads both on every page whose frames fill themselves with a picture, and it
puts the same marks into picture-frames-data.js (tools/picture_frames_14dec.py does that too when it rebuilds that file).
The check that looks at the real pages is tools/rules/heads_check.js in the main site's repository.
"""
import glob, importlib.util, json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CHECK = '--check' in sys.argv
_s = importlib.util.spec_from_file_location('vt', os.path.join(ROOT, 'tools', 'version_tags.py'))
_m = importlib.util.module_from_spec(_s); _s.loader.exec_module(_m)
changed = []


def rd(f):
    with open(os.path.join(ROOT, f), encoding='utf-8') as h:
        return h.read()


def wr(f, t):
    if os.path.exists(os.path.join(ROOT, f)) and rd(f) == t:
        return
    changed.append(f)
    if not CHECK:
        with open(os.path.join(ROOT, f), 'w', encoding='utf-8') as h:
            h.write(t)


reg = json.loads(rd('tools/picture_heads.json'))
heads, none = reg['heads'], set(reg['none'])
bad = [s for s, b in heads.items() if not (len(b) == 4 and 0 <= b[0] < b[2] <= 100 and 0 <= b[1] < b[3] <= 100)] + sorted(none & set(heads))
if bad:
    sys.exit('picture_heads: not a box in %, or in both lists: ' + ', '.join(bad))


def shape(p):   # width / height of a JPEG or PNG, so the browser can place the picture before it has loaded
    b = open(p, 'rb').read()
    if b[:4] == b'\x89PNG':
        w, h = int.from_bytes(b[16:20], 'big'), int.from_bytes(b[20:24], 'big')
    elif b[:2] == b'\xff\xd8':
        i = 2
        while not (0xC0 <= b[i + 1] <= 0xCF and b[i + 1] not in (0xC4, 0xC8, 0xCC)):
            i += 1 if b[i + 1] == 0xFF else 2 + int.from_bytes(b[i + 2:i + 4], 'big')
        h, w = int.from_bytes(b[i + 5:i + 7], 'big'), int.from_bytes(b[i + 7:i + 9], 'big')
    else:
        sys.exit('picture_heads: cannot read the size of ' + p)
    return round(w / h, 4)


seen, at = set(), {}
for d, sub, files in os.walk(ROOT):
    sub[:] = [x for x in sub if x not in ('.git', 'tools', 'thumbs', 'frames', 'web', 'home', 'vendor', 'node_modules')]
    for f in files:
        if re.fullmatch(r'img-[a-z0-9]+\.(jpe?g|png|webp)', f, re.I):
            seen.add(os.path.splitext(f)[0])
            at[os.path.splitext(f)[0]] = os.path.join(d, f)
new = sorted(seen - set(heads) - none)

wr('picture-heads-data.js', '/* Where the heads are in each picture: [left, top, right, bottom] in %, then width / height. Built by tools/picture_heads_2jan.py from\n'
   '   tools/picture_heads.json; do not edit by hand. */\nwindow.FF_HEADS = ' + json.dumps({k: heads[k] + [shape(at[k])] for k in sorted(heads) if k in seen}, separators=(',', ':')) + ';\n')
wr('ff-heads.js', rd('tools/ff-heads.js'))

# the frames in Finds, the album and Home: only the marks are replaced, nothing else in that file
F = 'picture-frames-data.js'
t = rd(F)
i = t.index('window.FF_FRAMES = ') + len('window.FF_FRAMES = ')
rows, end = json.JSONDecoder().raw_decode(t[i:])
for s, v in rows.items():
    if not v[2]:
        b = heads.get(s)
        v[3] = [[round(v[0] * b[0] / 100), round(v[1] * b[1] / 100), round(v[0] * (b[2] - b[0]) / 100), round(v[1] * (b[3] - b[1]) / 100)]] if b else 0 if s in none else -1
t = t[:i] + json.dumps(rows, separators=(',', ':'), sort_keys=True) + t[i + end:]
wr(F, re.sub(r'faces \[x, y, w, h\] or 0,', 'heads [x, y, w, h], 0 = nobody in it, -1 = not looked at yet,', t))
wr('ff-pictures.js', rd('tools/ff-pictures.js'))

TAG = '<!-- PICTURE-HEADS-2JAN --><script src="picture-heads-data.js"></script><script src="ff-heads.js"></script><!-- /PICTURE-HEADS-2JAN -->\n'
for p in sorted(glob.glob(os.path.join(ROOT, '*.html'))):
    f = os.path.basename(p)
    s = rd(f)
    if 'trial' in f or not re.search(r'object-(fit: ?)?cover|mysteries-page\.css|bookshelf-spines\.css|timeline-decades\.css', s):
        continue
    s = re.sub(r'<!-- PICTURE-HEADS-2JAN -->.*?<!-- /PICTURE-HEADS-2JAN -->\n', lambda m: TAG, s, flags=re.S) if 'PICTURE-HEADS-2JAN' in s else s.replace('</title>\n', '</title>\n' + TAG, 1)
    wr(f, _m.stamp(s, ROOT))

if new:
    print('picture_heads: not looked at yet (add each to tools/picture_heads.json): ' + ', '.join(new))
if CHECK and changed:
    print('picture_heads --check: would change ' + ', '.join(changed))
if CHECK and (new or changed):
    sys.exit(1)
print(f'picture_heads: {len(heads)} pictures with people, {len(none)} without; ' + (f'{len(changed)} files written' if changed else 'up to date'))

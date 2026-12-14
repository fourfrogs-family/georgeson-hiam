#!/usr/bin/env python3
"""Showing photos and documents in small frames (Design Bible ch 04 §7a, 14 Dec 2026).

Same file in every archive (georgeson-hiam, harris-ledford-archive, mustermann-vandersample). Idempotent.
Run AFTER tools/album_records_13dec.py and tools/finds_room_14dec.py (and tools/home_album_14dec.py where it exists).

  python3 tools/picture_frames_14dec.py           # apply
  python3 tools/picture_frames_14dec.py --check   # exit 1 if anything would change

What it does:
  1. Finds every picture that Finds (the room, Photographs, Records, the surprise drawer) and the Home album show
     in a small frame: album-records-data.js, papers-data.js, discoveries-data.js and tools/home_album_site.json.
  2. For each one it records its size, whether it is a document (records and clippings always are; any other
     picture is a document when it is mostly pale paper), and where the faces are (OpenCV, cached in
     tools/picture-faces.json so the build never changes on its own; delete a row to look again).
  3. Previews, never larger than the original: a photo gets <dir>/frames/<stem>.jpg, 720 px on the long side
     (it may be cropped, so it needs the pixels); a document uses its 360 px thumb, or a 480 px frames/ copy when
     it has none. Originals are never changed.
  4. It writes picture-frames-data.js and ff-pictures.js (the shared frame code, same file in every archive)
     and loads both on discoveries.html, and on index.html when it holds the Home album.

People can overrule a frame in tools/picture_frames.json:
  {"frames": {"img-xxxx": "whole" | "nofeature" | "50% 20%" (crop here) | "doc" | "photo"}}
"""
import hashlib, json, os, re, sys

# Version tags: pages carry each local file's fingerprint (tools/version_tags.py), so this tool and that one agree.
import importlib.util as _ilu, os as _os
_vts = _ilu.spec_from_file_location('ff_version_tags', _os.path.join(_os.path.dirname(_os.path.abspath(__file__)), 'version_tags.py'))
_vtm = _ilu.module_from_spec(_vts); _vts.loader.exec_module(_vtm); stamp = _vtm.stamp

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CHECK = '--check' in sys.argv
FACES = os.path.join(ROOT, 'tools', 'picture-faces.json')
OVR = os.path.join(ROOT, 'tools', 'picture_frames.json')
LONG = 720
changed = []


def rd(p):
    with open(p, encoding='utf-8') as f:
        return f.read()


def wr(p, s):
    if p.endswith('.html'): s = stamp(s, ROOT)
    old = rd(p) if os.path.exists(p) else None
    if old == s:
        return
    changed.append(os.path.relpath(p, ROOT))
    if not CHECK:
        with open(p, 'w', encoding='utf-8') as f:
            f.write(s)


def load_js(path, names):
    out = {}
    if not os.path.exists(path):
        return out
    txt = rd(path)
    for n in names:
        m = re.search(r'window\.' + n + r'\s*=\s*', txt)
        if m:
            try:
                out[n] = json.JSONDecoder().raw_decode(txt[m.end():])[0]
            except ValueError:
                pass
    return out


def clean(f):
    f = str(f or '').split('?')[0]
    return f[2:] if f.startswith('./') else f.lstrip('/')


# ---------------- which pictures, and which are documents ----------------
pics = {}   # relpath -> 'doc' | 'photo' | None (decide by looking)
ar = load_js(os.path.join(ROOT, 'album-records-data.js'), ['FF_ALBUM', 'FF_RECORDS'])
for x in ar.get('FF_ALBUM', []):
    pics[clean(x.get('f'))] = 'photo'
for x in ar.get('FF_RECORDS', []):
    pics[clean(x.get('f'))] = 'doc'
for x in load_js(os.path.join(ROOT, 'papers-data.js'), ['DISCOVERY_PAPERS']).get('DISCOVERY_PAPERS', []):
    if x.get('img'):
        pics[clean(x['img'])] = 'doc'
for s in load_js(os.path.join(ROOT, 'discoveries-data.js'), ['DISCOVERY_STORIES']).get('DISCOVERY_STORIES', []):
    for f in s.get('f') or []:
        if f.get('f'):
            pics.setdefault(clean(f['f']), None)
HOME_JSON = os.path.join(ROOT, 'tools', 'home_album_site.json')
if os.path.exists(HOME_JSON):
    def walk(o):
        if isinstance(o, dict):
            if isinstance(o.get('img'), str):
                pics.setdefault(clean(o['img']), None)
            for v in o.values():
                walk(v)
        elif isinstance(o, list):
            for v in o:
                walk(v)
    walk(json.loads(rd(HOME_JSON)))
pics = {k: v for k, v in pics.items() if k and os.path.exists(os.path.join(ROOT, k))}

ovr = json.loads(rd(OVR)).get('frames', {}) if os.path.exists(OVR) else {}
faces = json.loads(rd(FACES)) if os.path.exists(FACES) else {}

from PIL import Image, ImageOps


def paperish(im):
    """Mostly pale, colourless paper: a document, letter or clipping."""
    sm = im.convert('RGB').resize((64, 64))
    b = sm.tobytes()
    px = [(b[i], b[i + 1], b[i + 2]) for i in range(0, len(b), 3)]
    pale = sum(1 for r, g, b in px if min(r, g, b) > 170 and max(r, g, b) - min(r, g, b) < 40)
    return pale / len(px) > 0.55


def find_faces(path):
    try:
        import cv2
    except ImportError:
        sys.exit('picture_frames_14dec: new pictures need face finding: pip install "opencv-python-headless<5"')
    D = cv2.data.haarcascades
    im = cv2.imread(path)
    if im is None:
        return []
    g = cv2.equalizeHist(cv2.cvtColor(im, cv2.COLOR_BGR2GRAY))
    h, w = g.shape
    s = 1000 / max(h, w) if max(h, w) > 1000 else 1.0
    if s != 1.0:
        g = cv2.resize(g, (int(w * s), int(h * s)))
    mn = max(16, int(min(g.shape) * 0.04))
    boxes = []
    for name, n in (('haarcascade_frontalface_alt2.xml', 5), ('haarcascade_frontalface_default.xml', 7), ('haarcascade_profileface.xml', 6)):
        for (x, y, bw, bh) in cv2.CascadeClassifier(D + name).detectMultiScale(g, 1.08, n, minSize=(mn, mn)):
            boxes.append([x / s, y / s, bw / s, bh / s])
    boxes.sort(key=lambda b: -b[2] * b[3])
    keep = []
    for b in boxes:
        if all(not (b[0] < k[0] + k[2] and k[0] < b[0] + b[2] and b[1] < k[1] + k[3] and k[1] < b[1] + b[3]) for k in keep):
            keep.append(b)
    return [[int(round(v)) for v in b] for b in keep]


frames = {}
stems = {}
for rel, kind in sorted(pics.items()):
    st = os.path.splitext(os.path.basename(rel))[0]
    if st in stems and stems[st] != rel:
        print(f'picture_frames_14dec: two pictures share the name {st} ({stems[st]}, {rel}); the second is left as it was')
        continue
    stems[st] = rel
    full = os.path.join(ROOT, rel)
    with Image.open(full) as im0:
        im = ImageOps.exif_transpose(im0)
        w, h = im.size
        o = ovr.get(st)
        if o in ('doc', 'photo'):
            kind = o
        if kind is None:
            kind = 'doc' if paperish(im) else 'photo'
        fc = 0
        if kind == 'photo':
            key = st + ':' + hashlib.md5(open(full, 'rb').read()).hexdigest()[:8]
            if key not in faces:
                if CHECK:
                    changed.append('tools/picture-faces.json')
                    faces[key] = []
                else:
                    faces[key] = find_faces(full)
            fc = faces[key] or 0
        # the preview, never bigger than the original. A document is shown whole and small, so its existing
        # 360 px thumb is sharp enough; a photo may be cropped, so it gets a 720 px preview.
        d, b = os.path.split(rel)
        pv = os.path.join(d, 'frames', st + '.jpg')
        if kind == 'doc':
            for th in (os.path.join(d, 'thumbs', b), os.path.join(d, 'thumbs', st + '.jpg')):
                if os.path.exists(os.path.join(ROOT, th)):
                    pv = th
                    break
            else:
                pv = os.path.join(d, 'frames', st + '.jpg')
        pv_p = os.path.join(ROOT, pv)
        if not os.path.exists(pv_p):
            changed.append(pv)
            if not CHECK:
                os.makedirs(os.path.dirname(pv_p), exist_ok=True)
                t = im.copy()
                t.thumbnail((LONG, LONG) if kind == 'photo' else (480, 480))
                if t.mode not in ('RGB', 'L'):
                    bg = Image.new('RGB', t.size, (255, 255, 255))
                    bg.paste(t.convert('RGBA'), mask=t.convert('RGBA').split()[-1])
                    t = bg
                t.convert('RGB').save(pv_p, 'JPEG', quality=78)
    frames[st] = [w, h, 1 if kind == 'doc' else 0, fc, {'m': pv, 'o': rel}, o if o in ('whole', 'nofeature') or (o and '%' in o) else 0]

# previews this tool made for pictures that have left the galleries are removed (06 L-cx-a): never serve an unused copy
used = {os.path.normpath(v[4]['m']) for v in frames.values()}
for dp, _, fs in os.walk(ROOT):
    if os.path.basename(dp) != 'frames' or '.git' in dp.split(os.sep):
        continue
    for fn in fs:
        rel = os.path.normpath(os.path.relpath(os.path.join(dp, fn), ROOT))
        if fn.endswith('.jpg') and rel not in used:
            changed.append(rel)
            if not CHECK:
                os.remove(os.path.join(ROOT, rel))

# drop face rows for pictures that are gone or changed
live = {k for k in faces if k.split(':')[0] in frames}
faces = {k: faces[k] for k in sorted(live)}
wr(FACES, json.dumps(faces, indent=0, sort_keys=True) + '\n')

DATA = ('/* Picture frames for Finds and the Home album, built by tools/picture_frames_14dec.py. Do not edit by hand.\n'
        '   stem: [width, height, isDocument, faces [x, y, w, h] or 0, previews {m: 720 px preview, o: original}, override or 0] */\n'
        'window.FF_FRAMES = ' + json.dumps(frames, separators=(',', ':'), sort_keys=True) + ';\n')
wr(os.path.join(ROOT, 'picture-frames-data.js'), DATA)

JS_SRC = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'ff-pictures.js')
if not os.path.exists(JS_SRC):
    sys.exit('picture_frames_14dec: tools/ff-pictures.js is missing (it is the same file in every archive)')
wr(os.path.join(ROOT, 'ff-pictures.js'), rd(JS_SRC))

TAG = ('<!-- PICTURE-FRAMES-14DEC --><script src="picture-frames-data.js"></script>'
       '<script src="ff-pictures.js"></script><!-- /PICTURE-FRAMES-14DEC -->\n')
for page, needs in (('discoveries.html', None), ('index.html', 'HOME-ALBUM')):
    p = os.path.join(ROOT, page)
    if not os.path.exists(p):
        continue
    s0 = rd(p)
    want = needs is None or needs in s0
    if re.search(r'<!-- PICTURE-FRAMES-14DEC -->', s0):   # already there: keep its place, so other tools' order holds
        s = re.sub(r'<!-- PICTURE-FRAMES-14DEC -->.*?<!-- /PICTURE-FRAMES-14DEC -->\n', (lambda m: TAG) if want else '', s0, flags=re.S)
    else:
        s = s0.replace('</head>', TAG + '</head>', 1) if want else s0
    wr(p, s)

if CHECK:
    if changed:
        print('picture_frames_14dec --check: would change', ', '.join(sorted(set(changed))[:12]), '...' if len(set(changed)) > 12 else '')
        sys.exit(1)
    print('picture_frames_14dec --check: up to date')
else:
    docs = sum(1 for v in frames.values() if v[2])
    print(f'picture_frames_14dec: {len(frames)} pictures ({docs} documents, {len(frames) - docs} photos); {len(set(changed))} files written')

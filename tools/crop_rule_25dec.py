#!/usr/bin/env python3
"""A crop of a larger picture appears only as someone's profile picture (Halley, 25 Dec 2026). Same file in
georgeson-hiam, harris-ledford-archive and mustermann-vandersample.

Halley's standing rule, 25 Dec 2026 22:02Z (all archives): "cropped images of larger images don't appear anywhere
else on the site except if used as someone's profile picture." The whole original is what galleries, the photo
album, StoryMap, the viewers and every carousel show; the crop is only the Wheel card's picture.

Run from an archive's root, after every other build tool (it is the last word on crops):
    python3 -I tools/crop_rule_25dec.py            remove every crop from the site's data, outside profile pictures
    python3 -I tools/crop_rule_25dec.py --check    exit 1 if any served file still shows a crop anywhere else
    python3 -I tools/crop_rule_25dec.py --scan     (needs OpenCV) look for crops nobody has listed yet: pictures
                                                   that are a part of another picture on the site, pixel for pixel

The crops: tools/photo-crops.json and tools/crop-rule.json "crops" (file -> why; crop-rule.json holds crops the
--scan found that are nobody's profile picture) plus every "crop" in tools/profile_photos.json picks.
A crop stays only inside a page's FF_PROFILE data (tools/profile_photos.py), which is how a Wheel card shows it.
Everywhere else (a page's or data file's JSON: Wheel pictures and sources, the photo album and records, StoryMap
stops, picture frames, What's new) the entry that shows the crop is taken out, and a person's list of source keys
loses the key of a removed entry. A file is only rewritten when its data can be written back byte for byte as it
was; otherwise the tool stops and says which file. Files under tools/ and files Jekyll excludes are not served.
"""
import glob, json, os, re, sys

ROOT = os.getcwd()
CHECK = '--check' in sys.argv
SCAN = '--scan' in sys.argv
ALLOWED_BLOBS = {'FF_PROFILE'}


def rd(path):
    return open(os.path.join(ROOT, path), encoding='utf-8').read()


def crops():
    c = set()
    for j in ('tools/photo-crops.json', 'tools/crop-rule.json'):
        if os.path.exists(os.path.join(ROOT, j)):
            c |= set(json.load(open(os.path.join(ROOT, j), encoding='utf-8')).get('crops', {}))
    pp = os.path.join(ROOT, 'tools/profile_photos.json')
    if os.path.exists(pp):
        for v in json.load(open(pp, encoding='utf-8')).get('picks', {}).values():
            if v.get('crop'):
                c.add(v['crop'])
    return c


def excluded():
    ex = ['tools/', '.git/', 'node_modules/']
    try:
        y = rd('_config.yml')
        m = re.search(r'^exclude:\s*\n((?:\s+-.*\n?)+)', y, re.M)
        if m:
            ex += [l.strip()[1:].strip().strip('"\'') for l in m.group(1).splitlines() if l.strip().startswith('-')]
    except OSError:
        pass
    return ex


def served():
    ex = excluded()
    out = []
    for f in glob.glob(os.path.join(ROOT, '**', '*'), recursive=True):
        r = os.path.relpath(f, ROOT)
        if not os.path.isfile(f) or not r.endswith(('.html', '.js', '.json')):
            continue
        if any(r == e.rstrip('/') or r.startswith(e.rstrip('/') + '/') for e in ex if e):
            continue
        out.append(r)
    return sorted(out)


def base(s):
    return os.path.basename(str(s).split('?')[0].split('#')[0])


def stem(n):
    return re.sub(r'\.(jpe?g|png|webp)$', '', n, flags=re.I)


ASSIGN = re.compile(r'(?:\b(?:const|let|var)\s+|\bwindow\.)([A-Za-z_$][\w$]*)\s*=\s*(?=[\[{])')


def blobs(src):
    """Every JSON value assigned in the file: (name, start, end, value)."""
    dec = json.JSONDecoder()
    pos = 0
    while True:
        m = ASSIGN.search(src, pos)
        if not m:
            return
        try:
            val, end = dec.raw_decode(src, m.end())
        except ValueError:
            pos = m.end()
            continue
        yield m.group(1), m.end(), end, val
        pos = end


def style(text):
    for sp in ((',', ':'), (', ', ': ')):
        for asc in (False, True):
            for esc in (False, True):
                yield sp, asc, esc


def dump(val, s, asc, esc):
    t = json.dumps(val, ensure_ascii=asc, separators=s)
    return t.replace('</', '<\\/') if esc else t


def writer(text, val):
    for s, asc, esc in style(text):
        if dump(val, s, asc, esc) == text:
            return lambda v: dump(v, s, asc, esc)
    return None


def hits(v, C, CS):
    if isinstance(v, str):
        return base(v) in C
    if isinstance(v, dict):
        return any(hits(x, C, CS) for x in v.values()) or any(base(k) in C or k in CS for k in v)
    if isinstance(v, list):
        return any(hits(x, C, CS) for x in v)
    return False


def shows(x, C):
    """An entry that itself shows a crop: one of its own text fields names the crop file (never a person)."""
    return isinstance(x, dict) and 'pid' not in x and any(isinstance(y, str) and base(y) in C for y in x.values())


def prune(v, C, CS, gone):
    """Take out every entry that shows a crop. Returns the new value."""
    if isinstance(v, list):
        return [prune(x, C, CS, gone) for x in v if not ((isinstance(x, str) and base(x) in C) or shows(x, C))]
    if isinstance(v, dict):
        out = {}
        for k, x in v.items():
            if base(k) in C or k in CS or shows(x, C):
                if re.fullmatch(r'[a-z]{0,4}[0-9a-f]{6,}|img-[0-9a-z]{6,}', k):   # an id other data may point at
                    gone.add(k)
                continue
            out[k] = prune(x, C, CS, gone)
        return out
    return v


def drop_keys(v, gone):
    if isinstance(v, list):
        return [drop_keys(x, gone) for x in v if not (isinstance(x, str) and x in gone)]
    if isinstance(v, dict):
        return {k: drop_keys(x, gone) for k, x in v.items()}
    return v


def scan():
    try:
        import cv2, numpy as np
    except ImportError:
        raise SystemExit('crop_rule --scan needs OpenCV (pip install opencv-python-headless)')
    C = crops()
    fs = [f for f in glob.glob(os.path.join(ROOT, '**', '*'), recursive=True)
          if f.lower().endswith(('.jpg', '.jpeg', '.png', '.webp')) and not re.search(r'/(\.git|web|thumbs|frames|assets|vendor|tools)/', f)
          and os.path.getsize(f) > 8000]
    orb, bf, F = cv2.ORB_create(700), cv2.BFMatcher(cv2.NORM_HAMMING), []
    for f in fs:
        im = cv2.imread(f, cv2.IMREAD_GRAYSCALE)
        if im is None or min(im.shape) < 80:
            continue
        s = 900 / max(im.shape)
        sm = cv2.resize(im, (int(im.shape[1] * s), int(im.shape[0] * s)), interpolation=cv2.INTER_AREA) if s < 1 else im
        k, d = orb.detectAndCompute(sm, None)
        if d is not None and len(k) >= 30:
            F.append((f, sm, np.float32([x.pt for x in k]), d))
    found = []
    for fa, ia, pa, da in F:
        for fb, ib, pb, db in F:
            if fa == fb:
                continue
            m = bf.knnMatch(da, db, k=2)
            g = [x[0] for x in m if len(x) == 2 and x[0].distance < 0.75 * x[1].distance]
            if len(g) < 60:
                continue
            M, inl = cv2.estimateAffinePartial2D(np.float32([pa[x.queryIdx] for x in g]), np.float32([pb[x.trainIdx] for x in g]), ransacReprojThreshold=4)
            if M is None or inl.sum() < 60:
                continue
            h, w = ia.shape
            t = np.float32([[0, 0], [w, 0], [w, h], [0, h]]) @ M[:, :2].T + M[:, 2]
            (x0, y0), (x1, y1), (H, W) = t.min(0), t.max(0), ib.shape
            if x0 < -0.05 * W or y0 < -0.05 * H or x1 > 1.05 * W or y1 > 1.05 * H or (x1 - x0) * (y1 - y0) > 0.9 * W * H:
                continue
            reg = ib[max(0, int(y0)):int(y1), max(0, int(x0)):int(x1)]
            if reg.size == 0:
                continue
            a2 = cv2.resize(ia, (256, 256)).astype(np.float32)[16:-16, 16:-16]
            r2 = cv2.resize(reg, (256, 256)).astype(np.float32)
            if cv2.matchTemplate(r2, a2, cv2.TM_CCOEFF_NORMED).max() >= 0.8:
                found.append((os.path.relpath(fa, ROOT), os.path.relpath(fb, ROOT)))
    new = [(a, b) for a, b in found if os.path.basename(a) not in C]
    for a, b in new:
        print('crop not listed: %s is part of %s' % (a, b))
    print('crop_rule --scan: %d pictures, %d crop pairs, %d not listed' % (len(F), len(found), len(new)))


DEC = json.JSONDecoder()


def cut(text, s, e):
    """Remove text[s:e], an element of a list or an entry of an object, with the comma that joins it."""
    i = s
    while i > 0 and text[i - 1] in ' \t\r\n':
        i -= 1
    if text[i - 1] == ',':
        return text[:i - 1] + text[e:]
    j = e
    while j < len(text) and text[j] in ' \t\r\n':
        j += 1
    if text[j] == ',':
        j += 1
        while j < len(text) and text[j] in ' \t\r\n':
            j += 1
    return text[:s] + text[j:]


def spans(text, s0, e0, C, CS, gone_ids):
    """Spans (start, end) inside text[s0:e0] to cut: object entries keyed by a crop or a removed id, and
    entries that show a crop themselves (one of their own text fields names a crop file)."""
    out = []
    for c in sorted(C | CS, key=len, reverse=True):
        for m in re.finditer(r'"[^"\\]*' + re.escape(c) + r'(?=["?#.])', text[s0:e0]):
            p = s0 + m.start()
            # 1. an object entry keyed by the crop:  "img-x.jpg": {...}
            km = re.match(r'"([^"\\]*)"\s*:\s*', text[p:])
            if km and (base(km.group(1)) in C or km.group(1) in CS):
                try:
                    _, ve = DEC.raw_decode(text, p + km.end())
                    out.append((p, ve)); continue
                except ValueError:
                    pass
            # 2. the innermost object around it that shows the crop
            q = p
            while True:
                q = text.rfind('{', s0, q)
                if q < 0:
                    break
                try:
                    v, ve = DEC.raw_decode(text, q)
                except ValueError:
                    continue
                if ve <= p:
                    continue
                if shows(v, C):
                    km2 = re.search(r'"([^"\\]*)"\s*:\s*$', text[max(s0, q - 200):q])
                    if km2:   # an object entry: "m0fd4181a": {...}
                        ks = q - len(km2.group(0))
                        out.append((ks, ve))
                        if re.fullmatch(r'[a-z]{0,4}[0-9a-f]{6,}|img-[0-9a-z]{6,}', km2.group(1)):
                            gone_ids.add(km2.group(1))
                    else:
                        out.append((q, ve))
                break
            else:
                pass
            if q < 0:   # 3. a bare string in a list: "img-x.jpg"
                try:
                    v, ve = DEC.raw_decode(text, p)
                    if isinstance(v, str) and base(v) in C and re.search(r'[\[,]\s*$', text[s0:p]) and re.match(r'\s*[,\]]', text[ve:]):
                        out.append((p, ve))
                except ValueError:
                    pass
    return out


def drop_ids(text, s0, e0, ids):
    out = []
    for k in ids:
        for m in re.finditer(re.escape('"' + k + '"'), text[s0:e0]):
            p = s0 + m.start()
            if re.search(r'[\[,]\s*$', text[s0:p]) and re.match(r'\s*[,\]]', text[p + len(k) + 2:]):
                out.append((p, p + len(k) + 2))
    return out


def apply_cuts(text, cuts):
    keep = []
    for s, e in sorted(set(cuts), key=lambda x: (x[0], -x[1])):
        if keep and s < keep[-1][1]:
            continue   # inside one already cut
        keep.append((s, e))
    for s, e in reversed(keep):
        text = cut(text, s, e)
    return text


def fix(src, C, CS):
    """The file with every crop taken out of its data (profile data untouched). Raises on a mismatch."""
    gone_ids, out = set(), src
    want = {}
    for name, s, e, val in blobs(src):
        if name not in ALLOWED_BLOBS and hits(val, C, CS):
            g = set()
            want[(name, s)] = prune(val, C, CS, g)
    if not want:
        return src
    cuts = []
    for name, s, e, val in blobs(src):
        if (name, s) in want:
            cuts += spans(src, s, e, C, CS, gone_ids)
    out = apply_cuts(src, cuts)
    if gone_ids:
        cuts = []
        for name, s, e, val in blobs(out):
            if name not in ALLOWED_BLOBS:
                cuts += drop_ids(out, s, e, gone_ids)
        out = apply_cuts(out, cuts)
    # the result must be exactly the pruned data, blob by blob, and nothing else may change
    nb = [(n, v) for n, s, e, v in blobs(out)]
    ob = [(n, v) for n, s, e, v in blobs(src)]
    if [n for n, _ in nb] != [n for n, _ in ob]:
        raise ValueError('data blocks changed')
    allg = set(gone_ids)
    for (n, v), (n2, v2) in zip(ob, nb):
        if n in ALLOWED_BLOBS:
            if v != v2:
                raise ValueError('profile data changed')
            continue
        g = set()
        exp = drop_keys(prune(v, C, CS, g), allg | {k for k in g if re.fullmatch(r'[a-z]{0,4}[0-9a-f]{6,}|img-[0-9a-z]{6,}', k)})
        if exp != v2:
            raise ValueError('%s did not come out as expected' % n)
    return out


def main():
    if SCAN:
        return scan()
    C = crops()
    CS = {stem(c) for c in C}
    changed, left, unsafe = [], [], []
    for r in served():
        src = rd(r)
        if not any(c in src or stem(c) in src for c in C):
            continue
        try:
            out = fix(src, C, CS)
        except ValueError as ex:
            unsafe.append('%s (%s)' % (r, ex)); out = src
        if out != src:
            changed.append(r)
            if not CHECK:
                open(os.path.join(ROOT, r), 'w', encoding='utf-8').write(out)
        rest = out
        for name, s, e, val in blobs(out):
            if name in ALLOWED_BLOBS:
                rest = rest.replace(out[s:e], '')
        for c in sorted(C):
            if c in rest:
                left.append('%s: %s' % (r, c))
    if unsafe:
        print('crop_rule: could not edit exactly, edit by hand:', ', '.join(unsafe))
    if CHECK:
        bad = changed + left
        print(('crop_rule: FAIL\n  ' + '\n  '.join(['shows a crop (run the tool): ' + x for x in changed] + ['crop outside a profile picture: ' + x for x in left])) if bad else 'crop_rule: up to date (%d crops, only as profile pictures)' % len(C))
        sys.exit(1 if bad or unsafe else 0)
    print('crop_rule: %d crops; changed: %s' % (len(C), ' '.join(changed) or 'nothing'))
    if left or unsafe:
        print('crop_rule: still showing a crop outside a profile picture (fix by hand):\n  ' + '\n  '.join(left))
        sys.exit(1)


if __name__ == '__main__':
    main()

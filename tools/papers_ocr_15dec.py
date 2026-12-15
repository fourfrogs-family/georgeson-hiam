#!/usr/bin/env python3
"""Name boxes for the Newspapers Highlight button (Halley, 15 Dec 2026).

Reads papers-data.js and tools/papers_text.json, finds the tagged people's names on each scan
with tesseract (word boxes), and writes them to papers_text.json "boxes" as fractions of the
picture: {img: [[x, y, w, h], ...]}. Only needs running when a clipping or its people change.
Needs the tesseract command and Pillow. Clippings marked in-copyright, or from 1964 on, are skipped.
Usage (from the archive root): python3 tools/papers_ocr_15dec.py [--check]
"""
import json, os, re, subprocess, sys, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TXT = os.path.join(ROOT, 'tools', 'papers_text.json')
SKIP = {'mrs', 'mr', 'miss', 'the', 'and', 'jr', 'sr', 'nee', 'of', 'von', 'van', 'der', 'den', 'de'}


def papers():
    p = os.path.join(ROOT, 'papers-data.js')
    if not os.path.exists(p):
        return []
    s = open(p, encoding='utf-8').read()
    try:
        return json.loads(s[s.index('['):s.rindex(']') + 1])
    except ValueError:
        return []   # the example archive's papers are typed articles, not scans


def story_pictures():
    """Pictures in the Bookshelf stories that carry writing (records, letters, clippings): Halley, 15 Dec 2026."""
    p = os.path.join(ROOT, 'discoveries-data.js')
    if not os.path.exists(p):
        return []
    s = open(p, encoding='utf-8').read()
    i = s.find('DISCOVERY_STORIES')
    if i < 0:
        return []
    try:
        stories = json.JSONDecoder().raw_decode(s, s.index('[', i))[0]
    except ValueError:
        return []
    out = []
    for st in stories:
        for pic in st.get('f') or []:
            if not isinstance(pic, dict) or not pic.get('f') or re.search(r'photo|portrait|picture of the place', str(pic.get('k', '')), re.I):
                continue
            for d in ('', 'images'):
                fp = os.path.join(ROOT, d, pic['f'])
                if os.path.exists(fp):
                    out.append({'img': os.path.relpath(fp, ROOT), 'who': pic.get('pp') or [], 'y': 0})
                    break
    return out


def tokens(who):
    out = set()
    for w in who or []:
        name = w[0] if isinstance(w, list) else ''
        for t in re.findall(r"[A-Za-zÀ-ÿ']+", name):
            t = t.strip("'").lower()
            if len(t) >= 3 and t not in SKIP:
                out.add(t)
    return out


def near(a, b):
    if a == b:
        return True
    if min(len(a), len(b)) < 6 or abs(len(a) - len(b)) > 1:
        return False
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        cur = [i]
        for j, cb in enumerate(b, 1):
            cur.append(min(prev[j] + 1, cur[j - 1] + 1, prev[j - 1] + (ca != cb)))
        prev = cur
    return prev[-1] <= 1


def overlap(a, b):
    x0, y0 = max(a[0], b[0]), max(a[1], b[1])
    x1, y1 = min(a[0] + a[2], b[0] + b[2]), min(a[1] + a[3], b[1] + b[3])
    return max(0, x1 - x0) * max(0, y1 - y0) > 0.3 * min(a[2] * a[3], b[2] * b[3])


def boxes(path, toks):
    from PIL import Image
    im = Image.open(path).convert('L')
    w, h = im.size
    k = 2 if w < 1400 else 1
    if k > 1:
        im = im.resize((w * k, h * k), Image.LANCZOS)
    W, H = w * k, h * k
    out = []
    with tempfile.NamedTemporaryFile(suffix='.png') as f:
        im.save(f.name)
        for psm in ('11',):   # sparse words give the truest boxes (block passes put boxes on the wrong words)
            tsv = subprocess.run(['tesseract', f.name, '-', '--psm', psm, 'tsv'], capture_output=True, text=True).stdout
            hs = sorted(int(c[9]) for c in (l.split('\t') for l in tsv.splitlines()[1:]) if len(c) >= 12 and c[11].strip() and float(c[10]) >= 50)
            tall = hs[len(hs) // 2] * 1.8 if hs else 1e9   # a box much taller than a line of type has run over the lines below
            for line in tsv.splitlines()[1:]:
                c = line.split('\t')
                if len(c) < 12 or not c[11].strip() or float(c[10]) < 50:
                    continue
                word = re.sub(r"[^a-zà-ÿ]", '', c[11].lower())
                if len(word) < 3 or not any(near(word, t) for t in toks):
                    continue
                x, y, bw, bh = (int(v) for v in c[6:10])
                if bh > tall:
                    continue
                b = [round(x / W, 4), round(y / H, 4), round(bw / W, 4), round(bh / H, 4)]
                if not any(overlap(b, o) for o in out):
                    out.append(b)
    return out


def main():
    check = '--check' in sys.argv
    if not os.path.exists(TXT):
        print('no tools/papers_text.json: nothing to do')
        return 0
    d = json.load(open(TXT, encoding='utf-8'))
    held = d.get('incopyright', {})
    new = {}
    for x in papers() + story_pictures():
        img = os.path.basename(x.get('img') or '')
        if not img or img in held or (x.get('y') or 0) >= 1964:
            continue
        toks = tokens(x.get('who'))
        if not toks:
            continue
        b = boxes(os.path.join(ROOT, x['img']), toks)
        if b:
            new[img] = new.get(img, []) + [q for q in b if q not in new.get(img, [])]
    if check:
        ok = new == d.get('boxes', {})
        print('papers_ocr_15dec: boxes up to date' if ok else 'papers_ocr_15dec: boxes out of date, run without --check')
        return 0 if ok else 1
    d['boxes'] = new
    with open(TXT, 'w', encoding='utf-8') as f:
        json.dump(d, f, ensure_ascii=False, indent=1)
        f.write('\n')
    print('papers_ocr_15dec: %d clippings with name boxes, %d boxes' % (len(new), sum(len(v) for v in new.values())))
    return 0


if __name__ == '__main__':
    sys.exit(main())

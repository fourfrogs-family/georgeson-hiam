"""Lighter copies of big pictures, so pages load fast on a phone (owner's choice A, 3 Dec 2026).
usage: python3 pictures_web.py SITE_FOLDER [--pictures-dir images] [--apply-pages]
- For every picture over 600 KB or longer than 2200 px, writes web/<name without extension>.jpg
  next to it: longest side 2000 px, JPEG quality 82, progressive, no camera data.
  Originals are never touched, so "Zoom in", the Master Sheet links and "Open original image" keep the sharp scan.
- Writes pictures-web.js at the site's top: the list of pictures that have a lighter copy.
- With --apply-pages, adds the two lines that load it to every page's <head>, before any other script:
  <script src="pictures-web.js"></script><script src="pictures.js"></script>
  (pictures.js swaps big pictures for their lighter copy, and back to the original on Zoom in.)
Safe to run again: existing copies newer than their original are kept."""
import os, sys, json, unicodedata, re
from PIL import Image, ImageOps
Image.MAX_IMAGE_PIXELS = None
site = os.path.abspath(sys.argv[1])
pdir = sys.argv[sys.argv.index('--pictures-dir') + 1] if '--pictures-dir' in sys.argv else ''
src = os.path.join(site, pdir)
web = os.path.join(src, 'web'); os.makedirs(web, exist_ok=True)
SKIP = {'site-preview.png', 'apple-touch-icon.png'}
names, made, kept, saved = [], 0, 0, 0
for f in sorted(os.listdir(src)):
    p = os.path.join(src, f)
    if not os.path.isfile(p) or f in SKIP or not f.lower().endswith(('.jpg', '.jpeg', '.png')): continue
    size = os.path.getsize(p)
    with Image.open(p) as im:
        big = size > 600_000 or max(im.size) > 2200
        if not big: continue
        out = os.path.join(web, os.path.splitext(f)[0] + '.jpg')
        if not (os.path.exists(out) and os.path.getmtime(out) >= os.path.getmtime(p)):
            im = ImageOps.exif_transpose(im)
            if im.mode in ('RGBA', 'LA', 'P'):
                im = im.convert('RGBA'); bg = Image.new('RGB', im.size, 'white'); bg.paste(im, mask=im.split()[-1]); im = bg
            else:
                im = im.convert('RGB')
            im.thumbnail((2000, 2000), Image.LANCZOS)
            im.save(out, 'JPEG', quality=82, optimize=True, progressive=True)
            made += 1
        else:
            kept += 1
        if os.path.getsize(out) > 0.8 * size:   # not worth it: keep the original only
            os.remove(out); continue
        saved += size - os.path.getsize(out)
    names.append(unicodedata.normalize('NFC', f))
js = '/* Pictures that have a lighter copy in ' + (pdir + '/' if pdir else '') + 'web/ (tools/pictures_web.py). */\nwindow.FF_WEB = ' + json.dumps({'dir': (pdir + '/' if pdir else ''), 'names': names}, ensure_ascii=False) + ';\n'
open(os.path.join(site, 'pictures-web.js'), 'w', encoding='utf-8').write(js)
print(f'{len(names)} pictures have a lighter copy ({made} made, {kept} kept); about {saved/1e6:.0f} MB less to download if each is seen once')
if '--apply-pages' in sys.argv:
    LINE = '<script src="pictures-web.js"></script><script src="pictures.js"></script>'
    for f in sorted(os.listdir(site)):
        if not f.endswith('.html') or f == '404.html': continue
        p = os.path.join(site, f); s = open(p, encoding='utf-8').read()
        if LINE in s: print(f, 'has it'); continue
        m = re.search(r'<script\b', s[:s.find('</head>')])
        if not m: s = s.replace('</head>', LINE + '\n</head>', 1)
        else: s = s[:m.start()] + LINE + '\n' + s[m.start():]
        open(p, 'w', encoding='utf-8').write(s); print(f, 'added')

#!/usr/bin/env python3
"""Put the corporate footer (MKT-FOOTER-001) on a site. Run from the repo root:
    python3 -I tools/ff_footer_install.py archive   # family and customer archives, the example family archive
    python3 -I tools/ff_footer_install.py brand     # fourfrogs.family brand pages
Safe to run again. ff-footer.js must already sit at the repo root (the same file on every site).

archive: every page that loads brand.js also loads ff-footer.js (data-variant="archive"), right after brand.js;
         brand.js stops drawing the old "Made by" band; ff-footer.js joins the version-tagged files where the site has
         tools/version_tags.py.
brand:   the brand pages listed in BRAND_PAGES load /ff-footer.js before </body>; their <footer class="band"> stays as the
         fallback for visitors without JavaScript, without its "A work in progress" line (founder, 6 Dec, 2:02 am).
"""
import sys
sys.exit("Retired 12 Dec 2026: ff-footer.js is served once from /assets/engine/<version>/ on fourfrogs.family "
         "(brand repo). Pin pages with the brand repo tools/engine/pin_engine.py <repo> <version>.")

import glob, os, re, sys

BRAND_PAGES = ['how-i-built-this/index.html', 'your-family/index.html', 'family-stories/index.html', 'about/index.html', 'silly-gilly/index.html']
assert os.path.exists('ff-footer.js'), 'copy ff-footer.js to the repo root first'
mode = sys.argv[1] if len(sys.argv) > 1 else ''
changed = []


def save(p, old, new):
    if new != old:
        open(p, 'w', encoding='utf-8').write(new); changed.append(p)


if mode == 'archive':
    for p in sorted(glob.glob('*.html')):
        s = open(p, encoding='utf-8').read()
        m = re.search(r'<script src="brand\.js(?:\?v=[0-9a-f]*)?"[^>]*></script>', s)
        if not m or 'ff-footer.js' in s:
            continue
        save(p, s, s[:m.end()] + '\n<script src="ff-footer.js" data-variant="archive" defer></script>' + s[m.end():])
    b = open('brand.js', encoding='utf-8').read()
    start = b.find('/* Four Frogs Family brand touches: adds the "Made by" band')
    if start == 0:
        end = b.index('})();', start) + len('})();')
        nb = ('/* The "Made by" band that used to be drawn here is replaced by the corporate footer, ff-footer.js\n'
              '   (MKT-FOOTER-001, founder 6 Dec 2026, 1:27 am). */' + b[end:])
        save('brand.js', b, nb)
    elif 'Made by Four Frogs Family' in b:
        sys.exit('brand.js: band code not where expected; stopping')
    vt = 'tools/version_tags.py'
    if os.path.exists(vt):
        v = open(vt, encoding='utf-8').read()
        if "'ff-footer.js'" not in v:
            nv = re.sub(r"^(FILES = \[[^\]]*)\]", lambda m: m.group(1) + ", 'ff-footer.js']", v, count=1, flags=re.M)
            assert "'ff-footer.js'" in nv, 'version_tags FILES line not found'
            save(vt, v, nv)
elif mode == 'brand':
    for p in BRAND_PAGES:
        if not os.path.exists(p):
            continue
        s = open(p, encoding='utf-8').read(); n = s
        n = re.sub(r'(<footer class="band">.*?)\s*<p>A work in progress</p>(\s*</footer>)', r'\1\2', n, count=1, flags=re.S)
        if 'ff-footer.js' not in n:
            assert n.count('</body>') == 1, p
            n = n.replace('</body>', '<script src="/ff-footer.js" defer></script>\n</body>')
        save(p, s, n)
else:
    sys.exit(__doc__)
# Version tag for sites without tools/version_tags.py (the example family archive, the brand site), so a phone
# fetches the new footer as soon as the shared file changes. Rerun this script after every change to ff-footer.js.
import hashlib
tag = hashlib.sha1(open('ff-footer.js', 'rb').read()).hexdigest()[:8]
if not os.path.exists('tools/version_tags.py'):
    pages = BRAND_PAGES if mode == 'brand' else sorted(glob.glob('*.html'))
    for p in pages:
        if not os.path.exists(p):
            continue
        s = open(p, encoding='utf-8').read()
        save(p, s, re.sub(r'(src="/?ff-footer\.js)(?:\?v=[0-9a-f]*)?(")', r'\g<1>?v=' + tag + r'\g<2>', s))
print('changed:', ', '.join(changed) if changed else 'nothing')

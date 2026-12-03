"""Make the pages load their pictures by relative address, so the live copy (fourfrogs.family/georgeson-hiam/)
serves its own pictures instead of staging's (halleyarchives.github.io/familyimages/).
usage: python3 relative_images.py [--apply] page.html ...   (without --apply it only reports)
It replaces 'https://halleyarchives.github.io/familyimages/' with '' in each page, checks that every
picture named that way exists in the repo, and refuses to write if any is missing. Link-preview lines
(fourfrogs.family) are not touched. Written 3 Dec 2026 (handoff-live-pictures-off-staging.md)."""
import os, re, sys, urllib.parse
BASE = 'https://halleyarchives.github.io/familyimages/'
apply = '--apply' in sys.argv
pages = [p for p in sys.argv[1:] if not p.startswith('--')]
root = os.path.dirname(os.path.abspath(pages[0])) if pages else '.'
bad = 0
for p in pages:
    s = open(p, encoding='utf-8').read()
    names = re.findall(re.escape(BASE) + r'([^"\'\s)\\]+)', s)
    missing = sorted({n for n in names if n and not os.path.exists(os.path.join(root, urllib.parse.unquote(n)))})
    print(f'{p}: {s.count(BASE)} staging addresses, {len(set(names))} different files, {len(missing)} missing')
    for m in missing[:20]: print('   missing:', m)
    bad += len(missing)
    if apply and not missing:
        open(p, 'w', encoding='utf-8').write(s.replace(BASE, ''))
if apply and bad: sys.exit('Nothing written for pages with missing files.')

"""Version tags on the shared files (Halley's "go tags", 4 Dec 2026), every family site.
Each page loads brand.css, brand.js, pictures.js and pictures-web.js with ?v=<first 8 characters of the file's own
fingerprint>, so a phone fetches the new copy as soon as the file changes, and keeps its saved copy while it doesn't.
Run it before every push, after anything that changes those files or rebuilds a page (the builders write the plain
names; this puts the tags back). Leaves the trading cards chat's cards-trial.html alone.
    python3 -I tools/version_tags.py          # from the repo root; safe to run again
    python3 -I tools/version_tags.py --check  # exit 1 if any page's tag is out of date (for the pre-push checks)
"""
import glob, hashlib, os, re, sys
FILES = ['brand.css', 'brand.js', 'pictures.js', 'pictures-web.js', 'ff-footer.js']
tag = {f: hashlib.sha1(open(f, 'rb').read()).hexdigest()[:8] for f in FILES if os.path.exists(f)}
check = '--check' in sys.argv
stale, changed = [], []
for page in sorted(glob.glob('*.html')):
    if page == 'cards-trial.html': continue
    t = open(page, encoding='utf-8').read(); new = t
    for f, h in tag.items():
        new = re.sub(r'((?:href|src)=")' + re.escape(f) + r'(?:\?v=[0-9a-f]*)?(")', r'\g<1>' + f + '?v=' + h + r'\g<2>', new)
    if new != t:
        (stale if check else changed).append(page)
        if not check: open(page, 'w', encoding='utf-8').write(new)
if check:
    print('version tags out of date:', ', '.join(stale) if stale else 'none'); sys.exit(1 if stale else 0)
print('tags:', ', '.join(f'{f}?v={h}' for f, h in tag.items())); print('pages updated:', len(changed))

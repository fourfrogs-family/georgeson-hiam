"""Version tags on every file a page loads from this archive (Halley's "go tags", 4 Dec 2026; widened 14 Dec 2026 after
C7 found new books and journeys hidden for up to 4 hours behind fixed ?v= stamps). Identical in every family archive.

Each page loads every local script and style sheet (brand.css, brand.js, pictures.js, discoveries-data.js,
family-lines-data.js, map-stories-data.js, mysteries-page.js ... any .js or .css file of this archive) with
?v=<first 8 characters of the file's own SHA-1>, so a browser fetches the new copy as soon as the file changes and
keeps its saved copy while it doesn't. Shared engine files (/assets/engine/vX/) are versioned by their folder instead.
Run it LAST before every push, after anything that changes those files or rebuilds a page (builders may write plain
names or their own stamps; this puts the fingerprints back). Leaves cards-trial.html alone.
    python3 -I tools/version_tags.py          # from the repo root; safe to run again
    python3 -I tools/version_tags.py --check  # exit 1 if any page's tag is out of date (for the pre-push checks)
"""
import glob, hashlib, os, re, sys
REF = re.compile(r'((?:href|src)=")((?![a-z]+:|/|#)[A-Za-z0-9_./-]+\.(?:js|css))(?:\?v=[^"]*)?(")')


def stamp(text, root='.'):
    """The page text with every local .js/.css reference carrying its file's fingerprint. Other tools that write pages
    call this too (loaded by path), so a tool's --check and this one agree."""
    def fix(m):
        f = os.path.join(root, os.path.normpath(m.group(2)))
        if not os.path.isfile(f):
            return m.group(0)
        return m.group(1) + m.group(2) + '?v=' + hashlib.sha1(open(f, 'rb').read()).hexdigest()[:8] + m.group(3)
    return REF.sub(fix, text)


def load():
    """For other tools: version_tags = __import__... is not possible under python3 -I, so they load this file by path."""
    return stamp


if __name__ == '__main__':
    check = '--check' in sys.argv
    stale, changed = [], []
    for page in sorted(glob.glob('*.html')):
        if page == 'cards-trial.html': continue
        t = open(page, encoding='utf-8').read()
        new = stamp(t)
        if new != t:
            (stale if check else changed).append(page)
            if not check: open(page, 'w', encoding='utf-8').write(new)
    if check:
        print('version tags out of date:', ', '.join(stale) if stale else 'none'); sys.exit(1 if stale else 0)
    print('pages updated:', len(changed))

"""The person whose card is open stands out on the Wheel (Halley, 30 Dec 2026: "i can barely tell i have walter selected").
Identical in every family archive. The work is in wheel-selected.js (also identical); this tool loads it on every Wheel
page (wheel.html and share Wheel pages; trial pages are left alone), just before </body>, so it paints after everything else.
    python3 -I tools/wheel_selected_30dec.py           # install (safe to run again)
    python3 -I tools/wheel_selected_30dec.py --check   # exit 1 if a Wheel page is missing it
    python3 -I tools/wheel_selected_30dec.py --remove  # take it out again
Then tools/version_tags.py, tools/secret_share.py pages (where the archive has one), tools/version_tags.py.
"""
import glob, re, sys

TAG = '<script id="wheel-selected-30dec" src="wheel-selected.js"></script>'
OLD = re.compile(r'\n?<script id="wheel-selected-30dec" src="wheel-selected\.js(?:\?v=[^"]*)?"></script>')


def pages():
    out = []
    for f in sorted(glob.glob('*.html')):
        if 'trial' in f:
            continue
        t = open(f, encoding='utf-8').read()
        if 'function renderDossier' in t:
            out.append(f)
    return out


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else ''
    bad = []
    for f in pages():
        t = open(f, encoding='utf-8').read()
        has = bool(OLD.search(t))
        if mode == '--check':
            if not has:
                bad.append(f)
            continue
        new = OLD.sub('', t)
        if mode != '--remove':
            i = new.rfind('</body>')
            new = new[:i] + TAG + '\n' + new[i:]
        if new != t:
            open(f, 'w', encoding='utf-8').write(new)
            print('updated', f)
    if mode == '--check':
        print('MISSING: ' + ', '.join(bad) if bad else 'ok: ' + ', '.join(pages()))
        sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main()

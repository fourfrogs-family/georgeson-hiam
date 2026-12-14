"""Wheel person card in two levels + the Wheel's controls in three groups (Council Wheel review, 14 Dec 2026, §1-5 and §7).
Identical in every family archive. The work is in wheel-card.js (also identical in every archive); this tool loads it on
every Wheel page (wheel.html and secret share Wheel pages; trial pages are left alone), just before </body>, so it runs
after every other card script and wraps them all.
    python3 -I tools/wheel_card_14dec.py           # install (safe to run again)
    python3 -I tools/wheel_card_14dec.py --check   # exit 1 if a Wheel page is missing it
    python3 -I tools/wheel_card_14dec.py --remove  # take it out again
Run python3 -I tools/version_tags.py afterwards (it stamps ?v= on the script tag).
"""
import glob, re, sys

TAG = '<script id="wheel-card-14dec" src="wheel-card.js"></script>'
OLD = re.compile(r'\n?<script id="wheel-card-14dec" src="wheel-card\.js(?:\?v=[^"]*)?"></script>')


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

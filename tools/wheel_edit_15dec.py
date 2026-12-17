"""Wheel Explore + Edit mode (founder directive 15 Dec 2026, "Separate exploring from editing").
Identical in every family archive. The work is in the shared /ff-wheel-edit.js on fourfrogs.family (brand repo);
this tool loads it on every page that loads wheel-card.js, right after it, so it wraps the card last.
Explore stays the default for everyone. Only a signed-in keeper sees "Edit Wheel", and only a signed-in member or
invited contributor sees "Suggest changes"; nobody else gets a control or makes a data request.
    python3 -I tools/wheel_edit_15dec.py           # install (safe to run again)
    python3 -I tools/wheel_edit_15dec.py --check   # exit 1 if a Wheel page is missing it
    python3 -I tools/wheel_edit_15dec.py --remove  # take it out again
VERSION changes when /ff-wheel-edit.js changes (cache stamp).
"""
import glob, re, sys

VERSION = '1c8f7a0e5b'
TAG = '<script id="wheel-edit-15dec" src="/ff-wheel-edit.js?v=' + VERSION + '"></script>'
OLD = re.compile(r'\n?<script id="wheel-edit-15dec" src="/ff-wheel-edit\.js(?:\?v=[^"]*)?"></script>')
CARD = re.compile(r'<script id="wheel-card-14dec" src="wheel-card\.js(?:\?v=[^"]*)?"></script>')


def pages():
    return [f for f in sorted(glob.glob('*.html')) if CARD.search(open(f, encoding='utf-8').read())]


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else ''
    bad = []
    for f in pages():
        t = open(f, encoding='utf-8').read()
        if mode == '--check':
            if TAG not in t:
                bad.append(f)
            continue
        new = OLD.sub('', t)
        if mode != '--remove':
            m = CARD.search(new)
            new = new[:m.end()] + '\n' + TAG + new[m.end():]
        if new != t:
            open(f, 'w', encoding='utf-8').write(new)
            print('updated', f)
    if mode == '--check':
        print('MISSING: ' + ', '.join(bad) if bad else 'ok: ' + ', '.join(pages()))
        sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main()

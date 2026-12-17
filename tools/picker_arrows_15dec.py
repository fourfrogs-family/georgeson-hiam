"""Picker arrows (Halley 15 Dec 2026): pickers whose choices run in an order get < > beside them, like the Wheel's Depth.
Identical in every family archive. The work is in picker-arrows.js (also identical); this tool loads it on every page
that has one of its pickers (today: Finds, discoveries.html), just before </body>.
    python3 -I tools/picker_arrows_15dec.py           # install (safe to run again)
    python3 -I tools/picker_arrows_15dec.py --check   # exit 1 if a page with a listed picker is missing it
    python3 -I tools/picker_arrows_15dec.py --remove  # take it out again
Run python3 -I tools/version_tags.py afterwards (it stamps ?v= on the script tag).
The Wheel's own arrows (Explore patterns, Depth) are drawn by wheel.html and wheel-card.js, not by this file.
"""
import glob, re, sys

TAG = '<script id="picker-arrows-15dec" src="picker-arrows.js"></script>'
OLD = re.compile(r'\n?<script id="picker-arrows-15dec" src="picker-arrows\.js(?:\?v=[^"]*)?"></script>')
IDS = re.findall(r"^\s*'([a-z0-9-]+)': \[", open('picker-arrows.js', encoding='utf-8').read(), re.M)


def pages():
    out = []
    for f in sorted(glob.glob('*.html')):
        if 'trial' in f:
            continue
        t = open(f, encoding='utf-8').read()
        if any(('id="%s"' % i) in t or ("id=\"%s\"" % i) in t or ("getElementById('%s')" % i) in t for i in IDS):
            out.append(f)
    return out


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else ''
    if not IDS:
        sys.exit('picker-arrows.js: no PICKERS found')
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
        print('picker arrows: %d page(s) checked, missing: %s' % (len(pages()), ', '.join(bad) or 'none'))
        sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main()

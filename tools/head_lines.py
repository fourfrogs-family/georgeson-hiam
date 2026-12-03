#!/usr/bin/env python3
"""Check, and add where missing, the lines every page of a family site carries in its <head>.

Three sets of lines, all placed straight under the page's <title>:

  1. noindex      <meta name="robots" content="noindex" />
                  Asks search engines not to list the page. Left off with --findable.
  2. tab icon     three <link> lines for favicon.ico, favicon.svg and apple-touch-icon.png
  3. link preview nine Open Graph lines, so a shared link shows site-preview.png

Usage
  python3 tools/head_lines.py --base https://example.org/family/ *.html          # report only
  python3 tools/head_lines.py --base https://example.org/family/ --apply *.html  # add what is missing
  python3 tools/head_lines.py --base ... --apply tools/build_calendar.py         # a builder's page template too

Options
  --base URL      the site's public address, ending in "/". Needed for the preview lines,
                  because a shared-link picture must be a full https address.
  --apply         write the missing lines. Without it nothing is changed.
  --findable      do not add noindex (for a site the owner wants search engines to list).
  --no-preview    do not add the preview lines (for a trial page, say).
  --alt TEXT      the words that describe the preview picture for people who cannot see it.

It only ever adds lines. It never removes or rewrites one, so a page that already has a
different description or picture is left as it is. Exit code 1 if anything is missing
and --apply was not given, so it can be run as a check before a push.

The icon files (favicon.svg, favicon.ico, apple-touch-icon.png) and site-preview.png
(1200 x 627) sit at the top of the site, beside index.html. To change a design, replace
those files under the same names; the pages do not change.
"""
import argparse, os, re, sys

ICON = [b'<link rel="icon" href="favicon.ico" sizes="48x48" />',
        b'<link rel="icon" href="favicon.svg" type="image/svg+xml" />',
        b'<link rel="apple-touch-icon" href="apple-touch-icon.png" />']
NOINDEX = b'<meta name="robots" content="noindex" />'
DEFAULT_ALT = 'A family fan chart on a sheet of paper'


def page_name(path):
    """A builder script stands for the page it writes (build_calendar.py -> calendar.html)."""
    name = os.path.basename(path)
    m = re.match(r'build_(\w+)\.py$', name)
    return (m.group(1) + '.html') if m else name


def process(path, base, home_desc, args):
    raw = open(path, 'rb').read()
    nl = b'\r\n' if b'\r\n' in raw else b'\n'
    lines = raw.split(nl)
    ti = [i for i, l in enumerate(lines) if re.match(rb'^\s*<title>.*</title>\s*$', l)]
    if len(ti) != 1:
        return None, 'no single <title> line found; left alone'
    t = ti[0]
    indent = re.match(rb'^\s*', lines[t]).group(0)
    title = re.search(rb'<title>(.*?)</title>', lines[t]).group(1)
    missing, block = [], []
    if not args.findable and not re.search(rb'<meta[^>]+name="robots"', raw):
        missing.append('noindex'); block.append(NOINDEX)
    if b'rel="apple-touch-icon"' not in raw:
        missing.append('tab icon'); block += ICON
    preview = []
    if not args.no_preview and b'property="og:image"' not in raw:
        d = re.search(rb'<meta name="description" content="(.*?)"\s*/?>', raw)
        desc = d.group(1) if d else home_desc
        page = page_name(path).encode()
        url = base if page == b'index.html' else base + page
        preview = [b'<meta property="og:type" content="website" />',
                   b'<meta property="og:title" content="' + title + b'" />',
                   b'<meta property="og:description" content="' + desc + b'" />',
                   b'<meta property="og:url" content="' + url + b'" />',
                   b'<meta property="og:image" content="' + base + b'site-preview.png" />',
                   b'<meta property="og:image:width" content="1200" />',
                   b'<meta property="og:image:height" content="627" />',
                   b'<meta property="og:image:alt" content="' + args.alt.encode() + b'" />',
                   b'<meta name="twitter:card" content="summary_large_image" />']
        missing.append('link preview')
    if not missing:
        return [], 'all present'
    if args.apply:
        if preview:
            # preview lines go after the icon lines when those are already there
            ai = [i for i, l in enumerate(lines) if b'rel="apple-touch-icon"' in l]
            if ai and 'tab icon' not in missing:
                lines[ai[0] + 1:ai[0] + 1] = [indent + p for p in preview]
            else:
                block += preview
        lines[t + 1:t + 1] = [indent + b for b in block]
        open(path, 'wb').write(nl.join(lines))
    return missing, ('added: ' if args.apply else 'MISSING: ') + ', '.join(missing)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('files', nargs='+')
    ap.add_argument('--base', required=True)
    ap.add_argument('--apply', action='store_true')
    ap.add_argument('--findable', action='store_true')
    ap.add_argument('--no-preview', action='store_true')
    ap.add_argument('--alt', default=DEFAULT_ALT)
    args = ap.parse_args()
    if not re.match(r'https://.+/$', args.base):
        sys.exit('--base must be a full https address ending in "/"')
    base = args.base.encode()
    home_desc = b''
    for f in args.files:
        if os.path.basename(f) == 'index.html':
            d = re.search(rb'<meta name="description" content="(.*?)"\s*/?>', open(f, 'rb').read())
            home_desc = d.group(1) if d else b''
    bad = 0
    for f in args.files:
        missing, note = process(f, base, home_desc, args)
        print('%-28s %s' % (os.path.relpath(f), note))
        if missing is None or (missing and not args.apply):
            bad += 1
    sys.exit(1 if bad else 0)


if __name__ == '__main__':
    main()

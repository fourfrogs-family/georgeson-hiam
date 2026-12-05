#!/usr/bin/env python3
"""Add the Rana Chura Žába Groda brand touches to family-site pages (and to builder scripts' page templates).

It adds two lines just before </head>, after the page's own styles so they take effect:

    <link rel="stylesheet" href="brand.css" />
    <script src="brand.js" defer></script>

brand.css holds the look (purple top line, purple selected buttons and dark boxes, purple number
cards, the proven/probable note style, the "Made by" band style). brand.js adds the "Made by" band
at the foot of scrolling pages. Both files, and the Grandstander font files they use, sit at the top
of the site beside index.html.

Usage
  python3 tools/brand_touches.py *.html                        # report which pages lack the lines
  python3 tools/brand_touches.py --apply index.html wheel.html  # add them
  python3 tools/brand_touches.py --apply tools/build_calendar.py tools/build_discoveries.py

It only adds; a page that already has the lines is left alone. Exit code 1 if any page lacks them
and --apply was not given. To undo on a page, delete the two lines.
Chosen by Halley on 3 Dec 2026 (see claude/rules-proposed-brand-touches.md).
"""
import re
import sys

LINES = '<link rel="stylesheet" href="brand.css" />\n<script src="brand.js" defer></script>\n'


def main(argv):
    apply = '--apply' in argv
    files = [a for a in argv if not a.startswith('--')]
    missing = 0
    for f in files:
        s = open(f, encoding='utf-8').read()
        if re.search(r'href="brand\.css(\?v=[0-9a-f]*)?"', s):   # a version tag is fine (tools/version_tags.py)
            print(f'{f}: has the brand lines')
            continue
        if s.count('</head>') != 1:
            print(f'{f}: not exactly one </head>; left alone')
            missing += 1
            continue
        if apply:
            s = s.replace('</head>', LINES + '</head>', 1)
            open(f, 'w', encoding='utf-8').write(s)
            print(f'{f}: added')
        else:
            print(f'{f}: missing')
            missing += 1
    return 1 if missing and not apply else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))

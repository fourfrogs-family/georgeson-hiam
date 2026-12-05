#!/usr/bin/env python3
"""Pre-push check: no page or page builder loads fonts from Google Fonts (site layout §24, merge 10, 5 Dec 2026).

Fonts are served from the site itself (Inter 400/600, Playfair Display 700, Grandstander 700; latin and
latin-ext; SIL licence at the site root). This lists every page (*.html at the repo root and one folder
down, e.g. how-i-built-this/index.html) and every builder or template under tools/ that still names
fonts.googleapis.com or fonts.gstatic.com, so a rebuild can't bring an outside font link back.
It changes nothing.

    python3 -I tools/font_host_check.py          # from the repo root; exit 1 if anything still links them
    python3 -I tools/font_host_check.py --quiet  # only the counts

Until the self-hosted fonts are in, every page fails this check; the owner knows (5 Dec 2026).
"""
import glob, os, re, sys

HOSTS = re.compile(r'fonts\.(googleapis|gstatic)\.com')


def files():
    pages = sorted(set(glob.glob('*.html') + glob.glob('*/index.html')))
    builders = sorted(f for f in glob.glob('tools/**/*', recursive=True)
                      if os.path.isfile(f) and f.endswith(('.py', '.html', '.js', '.css'))
                      and not f.endswith('font_host_check.py'))
    return pages, builders


def hits(path):
    try:
        text = open(path, encoding='utf-8', errors='replace').read()
    except OSError:
        return []
    return [i for i, line in enumerate(text.splitlines(), 1) if HOSTS.search(line)]


def main():
    quiet = '--quiet' in sys.argv
    pages, builders = files()
    bad_pages = [(p, hits(p)) for p in pages if hits(p)]
    bad_builders = [(b, hits(b)) for b in builders if hits(b)]
    if not quiet:
        for kind, rows in (('page', bad_pages), ('builder', bad_builders)):
            for f, lines in rows:
                print(f'{kind}: {f} (line {", ".join(map(str, lines[:5]))})')
    print(f'Google Fonts links: {len(bad_pages)} of {len(pages)} pages, {len(bad_builders)} builders or templates')
    return 1 if bad_pages or bad_builders else 0


if __name__ == '__main__':
    sys.exit(main())

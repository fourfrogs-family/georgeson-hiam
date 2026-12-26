#!/usr/bin/env python3
"""ADD-PAGE-26DEC: Add something opens inside this family archive's own look, and A date is one of its choices.

Halley, 26 Dec 2026:
  "can a date be added to this page? then we can just get rid of 'add a date' below 'add something' because it is
   confusing having just those two"
  "also when i click on 'add something' i go to admin view, i need to stay in this view, yes?"

Writes add.html: this archive's own header, menu and footer (taken from add-date.html, the archive's existing form
page) around the shared Add something form (the <main> of the company page /add/, with its scripts add-store.js and
add.js and the scoped look /add/add-in-archive.css). <body data-archive> tells add.js which family this is, so it never
asks or opens another family. <body data-add-date> is where the A date choice opens this archive's Add a date form
in place (add-date.html?embed=1: header, menu and footer hidden).

add-date.html itself: opened on its own (an old link or bookmark), a real family's page goes to add.html?what=date,
which opens Add something with A date already chosen. The example family (practice only) keeps its page as it is.

The menu's single "Add something" entry (explore v1.1.23 nav-shell.js) points at add.html.

  python3 tools/add_page_26dec.py           write add.html and patch add-date.html
  python3 tools/add_page_26dec.py --check   exit 1 if either is out of date
Run after any change to add-date.html's header or to the company page /add/index.html, then version_tags.py
(and secret_share.py pages where the archive has it). The company page is read from a sibling checkout of
fourfrogs-family.github.io, else from https://fourfrogs.family/add/.
"""
import hashlib, os, re, sys, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HOME = os.path.basename(ROOT)
DATE = os.path.join(ROOT, 'add-date.html')
OUT = os.path.join(ROOT, 'add.html')
PRACTICE = {'mustermann-vandersample'}
MARK = 'ADD-PAGE-26DEC'
SUPA = 'https://nxxbizvubhudwqahkgbg.supabase.co'


def brand_file(rel):
    for d in (os.environ.get('FF_BRAND', ''), os.path.join(os.path.dirname(ROOT), 'fourfrogs-family.github.io')):
        f = os.path.join(d, rel) if d else ''
        if f and os.path.exists(f):
            return open(f, 'rb').read()
    with urllib.request.urlopen('https://fourfrogs.family/' + rel, timeout=30) as r:
        return r.read()


def brand_add():
    for d in (os.environ.get('FF_BRAND', ''), os.path.join(os.path.dirname(ROOT), 'fourfrogs-family.github.io')):
        f = os.path.join(d, 'add', 'index.html') if d else ''
        if f and os.path.exists(f):
            return open(f, encoding='utf-8').read()
    with urllib.request.urlopen('https://fourfrogs.family/add/index.html', timeout=30) as r:
        return r.read().decode('utf-8')


DATE_HEAD = '''<script id="add-page-26dec">/* ADD-PAGE-26DEC (tools/add_page_26dec.py): Add a date now lives inside Add something.
   On its own this page opens add.html with A date chosen; inside Add something (?embed=1) it shows just the form. */
(function () { var q = new URLSearchParams(location.search);
  if (q.get('embed') === '1') { document.documentElement.classList.add('ff-embed'); return; }
  if (!document.documentElement.hasAttribute('data-practice')) { q.set('what', 'date'); location.replace('add.html?' + q.toString() + location.hash); } })();
</script>
<style id="add-page-26dec-css">
html.ff-embed body { background: transparent; }
html.ff-embed header.top, html.ff-embed .ffs-bar, html.ff-embed .ffs-tabs, html.ff-embed .ffx-bar, html.ff-embed #ffs, html.ff-embed .ffs,
html.ff-embed footer, html.ff-embed .ff-footer, html.ff-embed #ff-footer, html.ff-embed .ff-fb, html.ff-embed #ff-feedback, html.ff-embed .skip, html.ff-embed main#main > h1,
html.ff-embed .sh-back, html.ff-embed #done-back { display: none !important; }
html.ff-embed main#main { margin: 0 !important; padding: 12px 14px 18px !important; max-width: none !important; }
</style>
'''


def patch_date(src):
    s = re.sub(r'<script id="add-page-26dec">.*?</script>\n<style id="add-page-26dec-css">.*?</style>\n', '', src, flags=re.S)
    if HOME in PRACTICE:
        s = s.replace('<html lang="en">', '<html lang="en" data-practice>', 1) if 'data-practice' not in s else s
    m = re.search(r'<meta charset="[^"]*"\s*/?>\n?', s)
    at = m.end() if m else s.index('<head>') + len('<head>')
    return s[:at] + DATE_HEAD + s[at:]


def build_add(date_src, brand):
    head_end = date_src.index('<body')
    head = date_src[:head_end]
    hdr = re.search(r'<header class="top">.*?</header>\n', date_src, re.S).group(0)
    foot_scripts = ''
    # the archive's head, with this page's own title and Content-Security-Policy
    head = re.sub(r'<script id="add-page-26dec">.*?</script>\n<style id="add-page-26dec-css">.*?</style>\n', '', head, flags=re.S)
    head = re.sub(r'<title>[^<]*</title>', '<title>Add something</title>', head, count=1)
    head = re.sub(r'<meta http-equiv="Content-Security-Policy"[^>]*>',
                  '<meta http-equiv="Content-Security-Policy" content="connect-src \'self\' %s wss://%s; frame-src \'self\'; form-action \'none\'" />'
                  % (SUPA, SUPA.split('//')[1]), head, count=1)
    head = re.sub(r'<link rel="stylesheet" href="/assets/engine/v[0-9.]+/forms.css" />\n', '', head)
    css = '<link rel="stylesheet" href="/add/add-in-archive.css?v=%s" />\n' % hashlib.sha256(brand_file('add/add-in-archive.css')).hexdigest()[:12]
    head = head.replace('</head>', css + '</head>') if '</head>' in head else head + css
    main = re.search(r'<main id="main" tabindex="-1">.*?</main>', brand, re.S).group(0)
    nxt = '/sign-in/?next=' + ('%2F' + HOME + '%2Fadd.html')
    main = main.replace('/sign-in/?next=%2Fadd%2F', nxt)
    # the company page keeps these two in its top bar; here they sit in the form (add.js needs them)
    main = main.replace('<div class="head"><h1 id="h1">Add something</h1></div>',
                        '<div class="head"><h1 id="h1">Add something</h1></div>\n  <label class="sr" for="arc">Adding to</label><select id="arc" hidden></select><button type="button" id="big" hidden aria-pressed="false">Bigger text</button>', 1)
    scripts = '\n'.join(re.findall(r'<script src="/(?:keeper/vendor/supabase[^"]*|fff-auth\.js[^"]*|add/add-store\.js[^"]*|add/add\.js[^"]*)"></script>', brand))
    noscript = (re.search(r'<noscript>.*?</noscript>', brand, re.S) or re.search(r'', '')).group(0)
    body = ('<body data-archive="%s" data-add-date="add-date.html?embed=1">\n<!-- %s: built by tools/add_page_26dec.py; do not edit by hand -->\n' % (HOME, MARK)
            + hdr + '<div class="ff-add-in">\n' + main + '\n</div>\n' + noscript + '\n' + scripts + '\n</body>\n</html>\n')
    return head + body


# PIN-1123: the menu's one "Add something" entry (add.html) comes from explore v1.1.23 (brand 205). Every page pins it,
# so a merge that brings back main's v1.1.22 pins is put right on the next run (QA F-ad-a).
PIN_FROM, PIN_TO = '/assets/engine/explore/v1.1.22/', '/assets/engine/explore/v1.1.23/'


def pins(check):
    import glob
    stale = []
    for f in sorted(glob.glob(os.path.join(os.path.dirname(OUT), '*.html'))):
        t = open(f, encoding='utf-8').read()
        if PIN_FROM in t:
            stale.append(os.path.basename(f))
            if not check: open(f, 'w', encoding='utf-8').write(t.replace(PIN_FROM, PIN_TO))
    return stale


def main():
    if '--check' not in sys.argv: pins(False)
    date_src = open(DATE, encoding='utf-8').read()
    new_date = patch_date(date_src)
    new_add = build_add(new_date, brand_add())
    old_add = open(OUT, encoding='utf-8').read() if os.path.exists(OUT) else ''
    if '--check' in sys.argv and pins(True):
        print('add_page: pages still pin explore v1.1.22'); sys.exit(1)
    if '--check' in sys.argv:
        bad = [n for n, a, b in (('add-date.html', date_src, new_date), ('add.html', old_add, new_add)) if a != b]
        if bad:
            print('add_page: out of date: ' + ', '.join(bad)); sys.exit(1)
        print('add_page: up to date'); return
    if new_date != date_src: open(DATE, 'w', encoding='utf-8').write(new_date)
    if new_add != old_add: open(OUT, 'w', encoding='utf-8').write(new_add)
    print('add_page: add.html %s, add-date.html %s' % ('written' if new_add != old_add else 'unchanged', 'patched' if new_date != date_src else 'unchanged'))


if __name__ == '__main__':
    main()

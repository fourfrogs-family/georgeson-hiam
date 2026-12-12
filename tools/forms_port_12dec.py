#!/usr/bin/env python3
"""Port the example archive's Share and Add a date forms to this family archive (12 Dec 2026).

One page for every archive (Halley's one-look rule): the example archive's share.html and add-date.html
are copied here with this archive's own head, header colours, people, places and Google script address.
With the address set, the pages run as real forms (About you, email fallback, the payload this archive's
tools/submissions/Code.gs expects). Re-run after the example archive's forms change:

    python3 tools/forms_port_12dec.py --source ../mustermann-vandersample
"""
import argparse, os, re, shutil, sys

CSP = ("<meta http-equiv=\"Content-Security-Policy\" content=\"connect-src https://script.google.com "
       "https://script.googleusercontent.com; form-action 'none'\" />")

def grab(pattern, text, what):
    m = re.search(pattern, text, re.S)
    if not m: sys.exit('not found: ' + what)
    return m

def port(page, src_dir):
    src = open(os.path.join(src_dir, page), encoding='utf-8').read()
    fam = open(page, encoding='utf-8').read()
    # this archive's own title, description and preview tags
    fam_top = fam[:fam.index('<link rel="stylesheet" href="fonts/fonts.css" />')]
    fam_top = re.sub(r'\s*<meta http-equiv="Content-Security-Policy"[^>]*>', '', fam_top)
    fam_top = re.sub(r'\s*<!-- Practice form[^>]*-->', '', fam_top)
    # the form's own styles, with this archive's colours
    src_style = grab(r'<style>\n  :root \{.*?</style>\n', src, 'source page style').group(0)
    fam_root = grab(r':root \{[^}]*\}', fam, 'family :root').group(0)
    src_style = re.sub(r':root \{[^}]*\}', lambda m: fam_root, src_style, count=1)
    forms_link = grab(r'<link rel="stylesheet" href="forms\.css\?v=[^"]*" />', src, 'forms.css link').group(0)
    # this archive's shared head (brand tag, header rules)
    fam_shared = fam[fam.index('<style id="site-home-css">'):fam.index('</head>')]
    body = src[src.index('</head>'):]
    body = re.sub(r'<div class="demo-note ff-bar">.*?</div>\n', '', body, count=1)   # the example-only strip
    for key in ('PEOPLE', 'PLACES'):
        pat = r'/\*%s-START\*/.*?/\*%s-END\*/' % (key, key)
        data = grab(pat, fam, 'family ' + key).group(0)
        body = re.sub(pat, lambda m: data, body, count=1, flags=re.S)
    endpoint = grab(r"var ENDPOINT = '([^']+)'", fam, 'family ENDPOINT').group(1)
    body = body.replace("var ENDPOINT = '';", "var ENDPOINT = '%s';" % endpoint, 1)
    names = re.findall(r'--([a-z]+):#', fam_root)
    branches = [n for n in names if n not in ('ink', 'muted', 'hair', 'parch', 'parch2', 'bad')]
    bmap = ', '.join("%s: '%s branch'" % (b, b.capitalize()) for b in branches)
    body = re.sub(r"var BRANCH = \{[^}]*\};", lambda m: "var BRANCH = { %s, all: 'Home generation' };" % bmap, body, count=1)
    out = (fam_top + '<link rel="stylesheet" href="fonts/fonts.css" />\n' + forms_link + '\n' + CSP + '\n'
           + src_style + fam_shared + body)
    assert "var ENDPOINT = ''" not in out and 'demo-note ff-bar"' not in out
    open(page, 'w', encoding='utf-8').write(out)
    print('ported', page, '(', len(branches), 'branches )')

if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--source', required=True); a = ap.parse_args()
    for p in ('share.html', 'add-date.html'): port(p, a.source)
    shutil.copyfile(os.path.join(a.source, 'forms.css'), 'forms.css'); print('copied forms.css')

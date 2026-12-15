#!/usr/bin/env python3
"""Secret-link Wheel pages that also show invitee-only items (14 Dec 2026).

Halley's rule (14 Dec 2026, 11:30 am PT): private material, including copyrighted clippings, may be
shown on a Wheel to anyone with an invitation to that archive, unless the keeper labels an item
otherwise. Living-person rules still apply. 00's build plan: the invitee-only items live in a
separate data file at an unguessable path that only the secret-link page loads; it is not linked
from public pages, not in sitemap.xml, not named in robots.txt, and the page is noindex.

What this is NOT: access control. The files sit in a public repository and on a public host.
Anyone who finds the path can read them. Halley accepted this (14 Dec 2026). Never put a living
person's details, a child, or a held item (Windrush, G4 HOLD) in the data file.

Config: tools/secret_share.json (kept out of the served site by _config.yml):
  {"folder": "x-<hex>", "pages": [{"page": "wheel-<hex>.html", "from": "wheel.html",
                                    "data": "a-<hex>.js"}, ...],
   "myst": {"<question id>": ["x14", ...]}}   optional: pictures a Mysteries question shows to invitees


  python3 tools/secret_share.py data ITEMS.json   write each page's data file from a private item list
                                                  (only items whose people are on that page and not private)
  python3 tools/secret_share.py pages             rebuild the secret pages from their source pages
                                                  (re-run after wheel.html or the share page changes)
  python3 tools/secret_share.py myst              write only the "myst" key into the existing data files
                                                  (15 Dec, Halley's pick "pictures where cleared": the secret
                                                  page keeps these for the tab in sessionStorage, and the
                                                  public Mysteries page shows them on that question's card)
  python3 tools/secret_share.py --check [LIVING_NAMES.txt]
                                                  fail if a page is out of date with its source, any other
                                                  file names the folder or pages, a page
                                                  lacks noindex/no-referrer, a data file names a private or
                                                  absent person, or (with the private list) a living name.
ITEMS.json: [{"pids": [...], "title", "year", "caption", "citation", "type", "f", "pp", "hh", "hk"}, ...]
where f is an image already in the folder. Build it from the master sheet's Images rows with no
public file key, fail-closed (see the PR for the filter); the list itself never goes in the repo.
"""
import json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CFG = os.path.join(ROOT, 'tools', 'secret_share.json')


def _stamper():
    """tools/version_tags.py stamp() when this archive has it (06 C-vt-a), so pages written here and that tool agree.
    Loaded by path: tools run under python3 -I."""
    vt = os.path.join(ROOT, 'tools', 'version_tags.py')
    # only a version_tags.py that offers stamp() and guards its command line is loaded (older copies run on import)
    if os.path.isfile(vt) and 'def stamp(' in open(vt, encoding='utf-8').read() and "__name__ == '__main__'" in open(vt, encoding='utf-8').read():
        import importlib.util
        spec = importlib.util.spec_from_file_location('ff_version_tags', vt)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        if hasattr(mod, 'stamp'):
            return lambda t: mod.stamp(t, ROOT)
    return lambda t: t
MARK = '<!-- SECRET-SHARE built by tools/secret_share.py from {src}. Do not edit by hand. -->'
MERGE = (
    "    // SECRET-SHARE (tools/secret_share.py): invitee-only items for this page only\n"
    "    if (window.FF_EXTRA) { const X = window.FF_EXTRA; Object.assign(SRC, X.src);\n"
    "      Object.values(ANCESTORS).forEach((a) => { const add = !a.private && X.by[a.pid]; if (add) a.src = (a.src || []).concat(add);\n"
    "        const nt = !a.private && X.notes && X.notes[a.pid]; if (nt) a.notes = (a.notes ? a.notes + ' ' : '') + nt.join(' '); });\n"
    "      // Mysteries pictures for invitees: kept for this tab only (sessionStorage), so the public Mysteries page\n"
    "      // can show them to someone who came through this link. Nothing is stored for later visitors on the device.\n"
    "      if (X.myst) try { const o = {}; Object.keys(X.myst).forEach((q) => { const ev = X.myst[q].filter((k) => X.src[k]).map((k) => { const s = X.src[k];\n"
    "          return { f: X.dir + encodeURIComponent(s.f), t: s.hh || s.title || '', c: s.caption || '', k: s.type || '', kd: s.year || '', sx: s.citation || '', pp: s.pp || [] }; });\n"
    "          if (ev.length) o[q] = ev; });\n"
    "        sessionStorage.setItem('ff-invite-myst:' + location.pathname.replace(/[^/]*$/, ''), JSON.stringify(o)); } catch (e) {} }\n")
URLS = (
    "    if (window.FF_EXTRA) Object.keys(window.FF_EXTRA.src).forEach((k) => { const s = SRC[k];\n"
    "      s.url = window.FF_EXTRA.dir + encodeURIComponent(s.f); s.link = s.url; s.family = false; });\n")


def read(p):
    with open(os.path.join(ROOT, p), encoding='utf-8') as fh:
        return fh.read()


def write(p, s):
    with open(os.path.join(ROOT, p), 'w', encoding='utf-8') as fh:
        fh.write(s)


def once(s, old, new):
    if s.count(old) != 1:
        sys.exit(f'anchor not found exactly once: {old[:60]!r}')
    return s.replace(old, new)


def page_people(html):
    m = re.search(r'const ANCESTORS = (\{.*?\});\n', html)
    if not m:
        sys.exit('ANCESTORS not found')
    a = json.loads(m.group(1))
    return {p['pid']: p for p in a.values()}


def cfg():
    with open(CFG, encoding='utf-8') as fh:
        return json.load(fh)


def cmd_data(items_path):
    c = cfg()
    with open(items_path, encoding='utf-8') as fh:
        items = json.load(fh)
    for pg in c['pages']:
        people = page_people(read(pg['from']))
        src, by, notes = {}, {}, {}
        for i, it in enumerate(items):
            on = [p for p in it['pids'] if p in people and not people[p].get('private')]
            if not on or any(people.get(p, {}).get('private') for p in it['pids']):
                continue
            if 'note' in it:   # text only (Counsel 14 Dec: in-copyright clippings are retold with a citation, never scanned)
                if it.get('f'):
                    sys.exit(f"item {i} has both a note and an image")
                for p in on:
                    notes.setdefault(p, []).append(it['note'].strip())
                continue
            if not os.path.exists(os.path.join(ROOT, c['folder'], it['f'])):
                sys.exit(f"missing image {it['f']}")
            k = f'x{i}'
            src[k] = {f: it[f] for f in ('title', 'year', 'caption', 'citation', 'type', 'f', 'hh', 'hk') if it.get(f)}
            src[k]['id'] = k
            src[k]['pp'] = [pp for pp in it.get('pp', []) if pp[1] in people and not people[pp[1]].get('private')]
            for p in on:
                by.setdefault(p, []).append(k)
        myst = {q: [k for k in ks if k in src] for q, ks in c.get('myst', {}).items()}
        body = json.dumps({'dir': c['folder'] + '/', 'src': src, 'by': by, 'notes': notes, 'myst': {q: v for q, v in myst.items() if v}}, ensure_ascii=False, sort_keys=True)
        write(f"{c['folder']}/{pg['data']}",
              '/* Invitee-only items for one secret-link page (tools/secret_share.py). Not linked from public pages. */\n'
              f'window.FF_EXTRA = {body};\n')
        print(f"{pg['data']}: {len(src)} items for {len(by)} people, {sum(map(len, notes.values()))} text notes")


def cmd_myst():
    """Write only the "myst" key (secret_share.json: question id -> item keys) into the existing data files."""
    c = cfg()
    for pg in c['pages']:
        path = f"{c['folder']}/{pg['data']}"
        d = read(path)
        x = json.loads(d[d.index('{'):d.rindex('}') + 1])
        myst = {q: [k for k in ks if k in x['src']] for q, ks in c.get('myst', {}).items()}
        x['myst'] = {q: v for q, v in myst.items() if v}
        write(path, d[:d.index('{')] + json.dumps(x, ensure_ascii=False, sort_keys=True) + d[d.rindex('}') + 1:])
        print(f"{pg['data']}: pictures for {len(x['myst'])} mysteries")


def build(c, pg):
    """The secret page as `pages` would write it now, from its source page."""
    s = read(pg['from'])
    ref = '' if '<meta name="referrer" content="no-referrer"' in s else '\n  <meta name="referrer" content="no-referrer" />'
    s, n = re.subn(r'<meta name="robots" content="[^"]*" />',
                   '<meta name="robots" content="noindex, nofollow, noarchive, nosnippet, noimageindex" />' + ref, s, count=1)
    if n != 1:
        sys.exit('robots meta not found')
    # the data file goes in just before the script that declares ANCESTORS
    i = s.index('const ANCESTORS = ')
    j = s.rindex('<script>', 0, i)
    s = s[:j] + f'<script src="{c["folder"]}/{pg["data"]}"></script>\n  ' + s[j:]
    s = once(s, '    // Source images: the copy on the site', MERGE + '    // Source images: the copy on the site')
    s = once(s, '    // ff-profile-photos:start', URLS + '    // ff-profile-photos:start')
    return _stamper()(s.replace('<html', MARK.format(src=pg['from']) + '\n<html', 1))


def cmd_pages():
    c = cfg()
    for pg in c['pages']:
        write(pg['page'], build(c, pg))
        print(f"{pg['page']} <- {pg['from']}")


def cmd_check(living_path=None):
    c = cfg()
    bad = []
    # drift (06 C-sc-c): each page must equal a fresh build from its source page, so a change to
    # wheel.html (or the share page) that lands after this one is caught until `pages` is re-run
    for pg in c['pages']:
        if os.path.exists(os.path.join(ROOT, pg['page'])) and read(pg['page']) != build(c, pg):
            bad.append(f"{pg['page']} is out of date with {pg['from']}: run `python3 tools/secret_share.py pages`")
    keys = [c['folder']] + [p['page'][:-5] for p in c['pages']] + [p['data'][:-3] for p in c['pages']]
    allowed = {os.path.join(ROOT, p['page']) for p in c['pages']} | {CFG}
    for dp, dns, fns in os.walk(ROOT):
        dns[:] = [d for d in dns if d not in ('.git', c['folder'])]
        for fn in fns:
            path = os.path.join(dp, fn)
            if path in allowed or not fn.endswith(('.html', '.js', '.json', '.xml', '.txt', '.md', '.css', '.yml', '.py')):
                continue
            try:
                t = open(path, encoding='utf-8', errors='ignore').read()
            except OSError:
                continue
            for k in keys:
                if k in t:
                    bad.append(f'{os.path.relpath(path, ROOT)} names {k}')
    if not re.search(r'^\s*-\s*tools/(secret_share\.json)?\s*$', read('_config.yml'), re.M):
        bad.append('_config.yml does not exclude tools/secret_share.json (or all of tools/)')
    if os.path.exists(os.path.join(ROOT, 'sitemap.xml')) or os.path.exists(os.path.join(ROOT, 'robots.txt')):
        for f in ('sitemap.xml', 'robots.txt'):
            if os.path.exists(os.path.join(ROOT, f)) and any(k in read(f) for k in keys):
                bad.append(f'{f} names the secret files')
    living = []
    if living_path:
        with open(living_path, encoding='utf-8') as fh:
            living = [l.strip() for l in fh if len(l.strip()) > 3]
    for pg in c['pages']:
        h = read(pg['page'])
        for need in ('content="noindex, nofollow, noarchive, nosnippet, noimageindex"', 'name="referrer" content="no-referrer"', f'{c["folder"]}/{pg["data"]}'):
            if need not in h:
                bad.append(f"{pg['page']} lacks {need}")
        people = page_people(h)
        d = read(f"{c['folder']}/{pg['data']}")
        x = json.loads(d[d.index('{'):d.rindex('}') + 1])
        for pid in list(x['by']) + list(x.get('notes', {})):
            if pid not in people or people[pid].get('private'):
                bad.append(f"{pg['data']}: {pid} is private or not on the page")
        for k, s in x['src'].items():
            for pp in s.get('pp', []):
                if pp[1] not in people or people[pp[1]].get('private'):
                    bad.append(f"{pg['data']} {k}: names {pp[1]}")
            if not os.path.exists(os.path.join(ROOT, c['folder'], s['f'])):
                bad.append(f"{pg['data']} {k}: missing {s['f']}")
            # Counsel 14 Dec: a newspaper published after 1930 may be under copyright: never as a scan, only as a text note
            # publication year: the first full date in the citation (e.g. "26 August 1965", "Sep 02, 1971"), else the item year
            M = r'(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)[a-z]*\.?'
            dm = re.search(r'\b\d{1,2} ' + M + r',? (1[6-9]\d\d|20\d\d)\b|\b' + M + r' \d{1,2},? (1[6-9]\d\d|20\d\d)\b', str(s.get('citation', '')))
            yr = int(dm.group(1) or dm.group(2)) if dm else (int(s['year']) if re.fullmatch(r'\d{4}', str(s.get('year', ''))) else 0)
            if re.fullmatch(r'newspaper|obituary', str(s.get('type', '')), re.I) and yr > 1930:
                bad.append(f"{pg['data']} {k}: newspaper from {yr} shown as a scan (use a text note)")
        low = d.lower()
        for n in living:
            if re.search(r'\b' + re.escape(n.lower()) + r'\b', low):
                bad.append(f"{pg['data']}: a living person's name appears")
        if re.search(r'windrush|g4 hold', low):
            bad.append(f"{pg['data']}: held item")
    for b in bad:
        print('FAIL', b)
    print('secret_share check:', 'FAIL' if bad else 'PASS', f'({len(c["pages"])} pages)')
    return 1 if bad else 0


if __name__ == '__main__':
    a = sys.argv[1:]
    if a[:1] == ['data'] and len(a) == 2:
        cmd_data(a[1])
    elif a[:1] == ['pages']:
        cmd_pages()
    elif a[:1] == ['myst']:
        cmd_myst()
    elif a[:1] == ['--check']:
        sys.exit(cmd_check(a[1] if len(a) > 1 else None))
    else:
        sys.exit(__doc__)

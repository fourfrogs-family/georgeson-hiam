#!/usr/bin/env python3
"""One navigation + one "Who would you like to explore?" choice on every archive page (Halley picked A, 14 Dec 2026).
Same file in every archive. It:
  1. writes explore-people-data.js from wheel.html (people the Wheel names; private people left out: fail closed);
  2. wires every visitor page that has the archive header (nav.site-nav) and branch-share.js: the engine's
     family-lines.js tag is kept as a comment (explore.js keeps the FFLines API), and one marked block loads
     family-lines-data.js (if the page lacks it), the archive title, explore-people-data.js, explore.js and nav-shell.js.
Trial pages (*trial*) are left alone. Idempotent. --check exits 1 if anything would change. --remove takes it all out.
Re-run after adding a page or changing wheel.html."""
import html, json, re, sys, pathlib

# Version tags: pages carry each local file's fingerprint (tools/version_tags.py), so this tool and that one agree.
import importlib.util as _ilu, os as _os
_vts = _ilu.spec_from_file_location('ff_version_tags', _os.path.join(_os.path.dirname(_os.path.abspath(__file__)), 'version_tags.py'))
_vtm = _ilu.module_from_spec(_vts); _vts.loader.exec_module(_vtm); stamp = _vtm.stamp
root = pathlib.Path(__file__).resolve().parent.parent
ENGINE = '/assets/engine/explore/v1.1.15/'
A, B = '<!-- EXPLORE-NAV-14DEC -->', '<!-- /EXPLORE-NAV-14DEC -->'
FLC_A, FLC_B = '<!-- EXPLORE-NAV-FL ', ' EXPLORE-NAV-FL -->'
FL = re.compile(r'<script src="/assets/engine/v[0-9.]+/family-lines\.js"></script>')
check, remove = '--check' in sys.argv, '--remove' in sys.argv
changed = []

def people():
    s = (root / 'wheel.html').read_text(encoding='utf-8')
    i = s.index('const ANCESTORS = ') + len('const ANCESTORS = ')
    obj, _ = json.JSONDecoder().raw_decode(s[i:])
    rows = []
    for p in obj.values():
        if p.get('private') or not p.get('pid') or not p.get('name') or p.get('name') == 'Private':
            continue
        br = str(p.get('branch') or '').strip().lower()
        rows.append({'id': p['pid'], 'n': p['name'], 'a': int(p['ahn']), 'b': '' if br in ('', 'all') else br, 'y': p.get('lifespan') or ''})
    rows.sort(key=lambda r: r['a'])
    return ('/* Built by tools/explore_nav_14dec.py from wheel.html: the people the Wheel names (private people left out),\n'
            '   for "Who would you like to explore? A person". Re-run the tool after wheel.html changes. */\n'
            'window.FF_PEOPLE = ' + json.dumps(rows, ensure_ascii=False, separators=(',', ':')) + ';\n')

def title():
    s = (root / 'index.html').read_text(encoding='utf-8')
    m = re.search(r'<h1[^>]*>(.*?)</h1>', s, re.S)
    h = re.sub(r'<span class="fd-kicker">.*?</span>', '', m.group(1), flags=re.S) if m else ''  # Home's small kicker line is not the name
    t = html.unescape(re.sub(r'<[^>]+>', '', h)).strip() or 'Family Archive'
    return t

def put(path, new):
    if new is not None and path.suffix == '.html': new = stamp(new, str(path.parent))
    old = path.read_text(encoding='utf-8') if path.exists() else None
    if old != new:
        changed.append(path.name)
        if not check:
            if new is None: path.unlink()
            else: path.write_text(new, encoding='utf-8')

pf = root / 'explore-people-data.js'
put(pf, None if remove else people()) if (pf.exists() or not remove) else None
T = title()
for f in sorted(root.glob('*.html')):
    s = f.read_text(encoding='utf-8'); o = s
    s = re.sub(re.escape(A) + '.*?' + re.escape(B), '', s, flags=re.S)
    s = s.replace(FLC_A, '').replace(FLC_B, '')
    wire = (not remove and 'trial' not in f.name and 'class="site-nav"' in s and 'branch-share.js' in s)
    if wire:
        s = FL.sub(lambda m: FLC_A + m.group(0) + FLC_B, s, count=1)
        k = s.find(FLC_A)
        if k >= 0: at = s.find(FLC_B, k) + len(FLC_B)
        else:
            m = re.search(r'<script src="[^"]*branch-share\.js"[^>]*></script>', s); at = m.end()
        has_data = 0 <= s.find('family-lines-data.js') < at
        blk = (A + ('' if has_data else '<script src="family-lines-data.js"></script>')
               + '<script>window.FF_SHELL_SITE={title:' + json.dumps(T, ensure_ascii=False) + '};</script>'
               + ('<script>(function(){var o=new URLSearchParams(location.search).get("open");if(o&&location.hash.length<2){window.__ffOpenHash=1;history.replaceState(history.state,"","#"+encodeURIComponent(o));}})();</script>' if f.name.startswith('mysteries') else '')   # C7 14 Dec: ?open= is a direct link, so explore.js shows Everyone + "Back to X"
               + '<script src="explore-people-data.js"></script><script src="' + ENGINE + 'explore.js"></script>'
               + ('<script>if(window.__ffOpenHash)history.replaceState(history.state,"",location.pathname+location.search);</script>' if f.name.startswith('mysteries') else '')
               + '<script src="' + ENGINE + 'nav-shell.js"></script>' + B)   # v1.1.10: no defer, so the bar is built before the page paints (Halley 19 Dec: pages jumping)
        s = s[:at] + blk + s[at:]
    if 'trial' not in f.name: s = stamp(s, str(root))
    if s != o:
        changed.append(f.name)
        if not check: f.write_text(s, encoding='utf-8')
if check:
    if changed: print('would change:', ', '.join(changed)); sys.exit(1)
    print('ok'); sys.exit(0)
print(('removed from ' if remove else 'wired: ') + (', '.join(changed) or 'nothing to change'))

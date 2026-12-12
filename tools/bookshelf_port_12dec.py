#!/usr/bin/env python3
"""Port the example archive's Bookshelf look to a family archive's discoveries.html (12 Dec 2026).

Halley, 11 Dec: no design differences between the three archives; only data-driven bits differ.
This copies, from mustermann-vandersample/discoveries.html:
  - the bookshelf-round1-css block (purple case edge, brand marble),
  - the bookshelf-brand-css block (purple bookcase, deep branch cloth, gilt bands, lime bookends),
  - the bookshelf-openbook-css block (marbled endpaper turn, blurred skimmed pages),
  - the Bookshelf JS (measured spine widths, blurPages, followCover) and the two page-turn lines,
  - the main-style marble and the Discoveries sub-tab fit at 320 px.
Branch cloth colours are the family's own branch hues, deepened until cream lettering reads at
about 8:1 (gold year 5.4:1). A gold or mustard branch is lettered in frog ink instead, like Vandersample.

Run from the family repo root (idempotent):
    python3 -I tools/bookshelf_port_12dec.py --source ../mustermann-vandersample
"""
import argparse, re, sys

CLOTH = {
    # branch: (cloth, ink_lettering)
    'georgeson': ('#314C74', False), 'rosenow': ('#703954', False), 'hiam': ('#285345', False), 'berg': ('#684320', False),
    'harris': ('#79381C', False), 'lunsford': ('#1B5256', False), 'ledford': ('#563F7C', False), 'gibson': ('#DDB24A', True),
}


def block(html, sid):
    m = re.search(r'<style id="%s">.*?</style>' % re.escape(sid), html, re.S)
    return m.group(0) if m else None


def between(html, a, b):
    i = html.index(a); j = html.index(b, i)
    return html[i:j]


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--source', required=True); ap.add_argument('--file', default='discoveries.html')
    a = ap.parse_args()
    src = open(a.source.rstrip('/') + '/discoveries.html', encoding='utf8').read()
    dst = open(a.file, encoding='utf8').read()
    orig = dst
    branches = re.search(r"var BR = \[(.*?)\];", dst).group(1)
    keys = re.findall(r"\['(\w+)', '[^']*'\]", branches)
    if not all(k in CLOTH for k in keys): sys.exit('unknown branches: %s' % keys)

    # 1. round 1 block, verbatim (only the comment is the family's)
    r1 = block(src, 'bookshelf-round1-css').replace("round 1 of phone QC", "round 1 of Halley's phone QC")
    dst = dst.replace(block(dst, 'bookshelf-round1-css'), r1)

    # 2. brand block, with the family's branch cloth
    br = block(src, 'bookshelf-brand-css')
    vars_ = ' '.join('--%s:%s;' % (k, CLOTH[k][0]) for k in keys)
    br = re.sub(r'#view-stories, #bookstage \{[^}]*\}', '#view-stories, #bookstage { %s --gilt:#E0A33A; }' % vars_, br, count=1)
    ink = [k for k in keys if CLOTH[k][1]]
    # the example's mustard branch rules become the family's gold branch rules (or go, if the family has none)
    lines = br.split('\n'); out = []; cont = False
    for ln in lines:
        if 'data-b="vandersample"' in ln or cont:
            cont = ln.endswith('#B9801E);')   # the mustard rule runs on to a second line
            if not ink: continue
            ln = ln.replace('data-b="vandersample"', 'data-b="%s"' % ink[0])
        out.append(ln)
    br = '\n'.join(out)
    br = br.replace('Every spine is a deep cloth shade of its\n   branch, so each title reads at 7:1 or better (the old mustard spines were 3.0:1).',
                    'Every spine is a deep cloth shade of its\n   branch, so each title reads at 7:1 or better (ported from the example archive 12 Dec 2026; the old brown-wood shelf is gone).')
    br = br.replace('the mustard branch is lettered in frog ink', 'a gold branch is lettered in frog ink' if ink else 'no gold branch here, so every spine is lettered in cream')
    old = block(dst, 'bookshelf-brand-css')
    if old: dst = dst.replace(old, br)
    else: dst = dst.replace(r1, r1 + '\n' + br, 1)

    # 3. open-book block, before focus-room-css (same place as the example)
    ob = block(src, 'bookshelf-openbook-css').replace('Halley: "another sheet', 'Halley: "another sheet')
    old = block(dst, 'bookshelf-openbook-css')
    if old: dst = dst.replace(old, ob)
    else: dst = dst.replace('<style id="focus-room-css">', ob + '\n<style id="focus-room-css">', 1)

    # 4. main-style marble + Discoveries sub-tab fit (as in the example)
    marble = re.compile(r'background-image:url\("data:image/svg\+xml,[^"]*"\); \}   /\* the marbled endpaper, same paper as the phone\'s flyleaf \*/')
    m_src = marble.search(src).group(0); dst = marble.sub(lambda m: m_src, dst, count=1)
    dst = dst.replace("    #pills { flex-wrap:nowrap; gap:6px; width:100%; overflow-x:auto; scrollbar-width:none; }\n",
                      "    #pills { flex-wrap:nowrap; gap:6px; width:100%; overflow-x:auto; scrollbar-width:none; } header.top > #disc-sub { min-width:0; max-width:100%; } header.top > #disc-sub .dseg { min-width:0; }\n", 1)
    dsp = block(src, 'disc-sub-place-css').replace('(owner,', '(Halley,')
    dst = dst.replace(block(dst, 'disc-sub-place-css'), dsp)

    # 5. Bookshelf JS (shelves, open book) and the page-turn lines in the document viewer
    js = between(src, '  /* ---- Bookshelf: books packed into shelves', '  /* ---- Document viewer ---- */')
    js = js.replace('(1 = Sam)', '(1 = Halley)').replace('so the owner can judge it', 'so Halley can judge it')
    dst = dst.replace(between(dst, '  /* ---- Bookshelf: books packed into shelves', '  /* ---- Document viewer ---- */'), js)
    dst = dst.replace("    el.classList.add('turning');\n",
                      "    el.classList.add('turning'); blurPages(el, !phone);   // the spread shows blurred pages, not empty ones, until the next story fades in\n", 1)
    dst = dst.replace("    setTimeout(function () { el.classList.remove('turning'); }, (NT - 1) * GT + 720);",
                      "    setTimeout(function () { el.classList.remove('turning'); el.querySelectorAll('.blurpg').forEach(function (n) { n.remove(); }); }, (NT - 1) * GT + 720);", 1)

    if dst == orig: print('no change'); return
    open(a.file, 'w', encoding='utf8').write(dst); print('ported Bookshelf look to', a.file, 'branches', keys)


if __name__ == '__main__':
    main()

"""Design mistakes, archive side (Halley, 27 Dec 2026; Design Bible 04 §10). Identical in every family archive.

Edits the styles where they are written: the served pages, brand.css, the page scripts AND the builders in tools/ that
print the same styles, so a rebuild does not bring a mistake back. Four kinds of change, and one Wheel measurement:
  fades     every colour that faded into another colour becomes one flat colour, or hard-edged bands (book spines, the
            fold of an open book). Kept: masks and the "there is more to scroll" cues, which are not decoration.
  corners   a tab bar is a squarer box holding squarer tabs: inner radius = outer radius - padding (12 - 3 = 9). Sizes
            and positions do not move.
  boxes     lists of small cards become lists with a hairline and clear room between items.
  emphasis  the family list's tags are plain words; only a disagreement between sources keeps a colour.

    python3 -I tools/design_mistakes_27dec.py          # from the repo root; safe to run again
    python3 -I tools/design_mistakes_27dec.py --check  # exit 1 if an old style is still written anywhere
Run tools/version_tags.py after it. The page-by-page measure is tools/design_mistakes_check.js in the company-site repo.
"""
import glob, os, sys


def flat(c):
    return f'linear-gradient({c}, {c})'


PAGE = '#FFFCF4'
SPINE = 'linear-gradient(90deg, rgba(0,0,0,.24) 0 5px, transparent 5px)'
PAPER = flat('#e6e1d5')
FADES = {
    # bookshelf: top board, spines, dividers, cover, pages
    'linear-gradient(#7A5C3E, #6E5237 60%, #5E452D)': '#6E5237',
    'linear-gradient(90deg, rgba(0,0,0,.30), rgba(255,255,255,.10) 16%, rgba(255,255,255,0) 42%, rgba(0,0,0,0) 72%, rgba(0,0,0,.26))': SPINE,
    'linear-gradient(90deg, rgba(0,0,0,.28), rgba(255,255,255,.12) 18%, rgba(255,255,255,0) 45%, rgba(0,0,0,0) 74%, rgba(0,0,0,.24))': SPINE,
    'linear-gradient(90deg, rgba(90,50,0,.22), rgba(255,255,255,.22) 18%, rgba(255,255,255,0) 45%, rgba(0,0,0,0) 74%, rgba(90,50,0,.2))': 'linear-gradient(90deg, rgba(90,50,0,.22) 0 5px, transparent 5px)',
    'linear-gradient(90deg, #4E3A26, #7A5C3E 45%, #5A4129)': '#6E5237',
    'linear-gradient(90deg, rgba(0,0,0,.42) 0, rgba(0,0,0,.18) 22px, rgba(255,255,255,.10) 26px, rgba(0,0,0,.25) 30px, rgba(0,0,0,0) 44px, rgba(0,0,0,0) 85%, rgba(0,0,0,.22))': 'linear-gradient(90deg, rgba(0,0,0,.24) 0 26px, transparent 26px)',
    'linear-gradient(90deg, #F3EBDA, #FFFDF8 55%, #EDE3CE)': PAGE,
    'linear-gradient(90deg, #EFE6D2, #FBF6EA 55%, #EAE0CA)': '#FBF6EA',
    'linear-gradient(#E6DCC6, #CFC3AC, #E6DCC6)': '#D8CBAE',
    'linear-gradient(90deg, #F3EBD9 0, #FFFCF4 7%, #FFFCF4 41%, #F1E8D4 48.6%, #E2D5BA 50%, #F1E8D4 51.4%, #FFFCF4 59%, #FFFCF4 93%, #F3EBD9 100%)': 'linear-gradient(90deg, #FFFCF4 calc(50% - 1px), #D8CBAE calc(50% - 1px) calc(50% + 1px), #FFFCF4 calc(50% + 1px))',
    'linear-gradient(90deg, #F3EBD9 0, #FFFCF4 6%, #FFFCF4 94%, #F3EBD9 100%)': flat(PAGE),
    'linear-gradient(90deg, #E9DEC6 0, #FFFCF4 5%, #FFFCF4 95%, #F1E8D4 100%)': flat(PAGE),
    'linear-gradient(90deg, #F1E8D4 0, #FFFCF4 9%, #FFFCF4 92%, #F3EBD9 100%)': flat(PAGE),
    'linear-gradient(90deg, #F3EBD9 0, #FFFCF4 8%, #FFFCF4 91%, #F1E8D4 100%)': flat(PAGE),
    'linear-gradient(90deg, #EFE6D2 0, #FBF6EA 14%, #FFFCF4 60%, #F3EBD9 100%)': flat('#FBF6EA'),
    'linear-gradient(90deg, #EAE0CA 0, #F8F2E4 14%, #FCF8EE 60%, #EFE5CF 100%)': flat('#F8F2E4'),
    'linear-gradient(90deg, #8E6A1E 0, #D9B354 18%, #F6DD8E 42%, #E2BE62 64%, #A97E26 100%)': '#E2BE62',
    'linear-gradient(#ebdfc2, #f1e7cf 22px)': '#f1e7cf',
    'linear-gradient(transparent calc(100% - 26px), rgba(53,31,56,.07))': 'none',
    # newspapers
    'linear-gradient(170deg, #f1eee6, #e6e1d5 60%, #ddd6c6)': PAPER,
    'linear-gradient(170deg, #f4f1e9, #e9e4d8 60%, #e2dbcc)': flat('#efebe1'),
    # Discoveries blocks and the number board
    'radial-gradient(ellipse at 20% -40%,#613950,transparent 68%),#2e1b32': '#2e1b32',
    'linear-gradient(#403c40,#252326)': '#2f2c30',
    'linear-gradient(#19171a,#29272b)': '#252326',
    'linear-gradient(90deg, var(--ca), var(--cb))': 'linear-gradient(90deg, var(--ca) 50%, var(--cb) 50%)',
    # Home album
    'linear-gradient(160deg, #7a2a40, #5c1d2f)': flat('#6b2236'),
    'linear-gradient(90deg, #f1e5ca 0, var(--fa-cream) 30%, var(--fa-cream) 88%, #e3d2ad 100%)': 'var(--fa-cream)',
    'linear-gradient(90deg, #e3d2ad 0, var(--fa-cream) 10%, var(--fa-cream) 80%, #f1e5ca 100%)': 'var(--fa-cream)',
    'linear-gradient(90deg, #e3d2ad, #cdb98f 45%, #e3d2ad)': '#d9c69c',
    'linear-gradient(90deg, #e3d2ad, #c9b48a 50%, #e3d2ad)': flat('#d9c69c'),
    'radial-gradient(ellipse 11px 4px at 50% 50%, #f3d98f 0 35%, #b0863a 45%, #6e5221 62%, transparent 66%)': 'radial-gradient(ellipse 11px 4px at 50% 50%, #c99a45 0 64%, transparent 66%)',
}
CORNERS = {
    '.tc .win { position:relative; flex:1 1 auto; min-height:0; border-radius:4px;': '.tc .win { position:relative; flex:1 1 auto; min-height:0; border-radius:2px;',
    '.seg { display:inline-flex; padding:3px; border:1px solid var(--hair); border-radius:999px;': '.seg { display:inline-flex; padding:3px; border:1px solid var(--hair); border-radius:13px;',
    '.segb { border:0; background:none; padding:7px 14px; border-radius:999px;': '.segb { border:0; background:none; padding:7px 14px; border-radius:9px;',
    '.sortseg { display:inline-flex; gap:3px; padding:3px; border-radius:999px;': '.sortseg { display:inline-flex; gap:3px; padding:3px; border-radius:12px;',
    '.sortseg button { min-height:32px; padding:0 13px; border:0; border-radius:999px;': '.sortseg button { min-height:32px; padding:0 13px; border:0; border-radius:9px;',
    '.ar-seg { display:inline-flex; gap:2px; padding:3px; border:1px solid var(--hair); border-radius:999px;': '.ar-seg { display:inline-flex; gap:2px; padding:3px; border:1px solid var(--hair); border-radius:13px;',
    '.ar-seg button, .ar-kinds button { min-height:44px; padding:0 14px; border:0; border-radius:999px;': '.ar-seg button, .ar-kinds button { min-height:44px; padding:0 14px; border:0; border-radius:9px;',
    '.dseg { display:inline-flex; padding:3px; border:1px solid var(--hair); border-radius:999px;': '.dseg { display:inline-flex; padding:3px; border:1px solid var(--hair); border-radius:13px;',
    '.dseg .site-tab { display:inline-flex; align-items:center; padding:7px 14px; border-radius:999px;': '.dseg .site-tab { display:inline-flex; align-items:center; padding:7px 14px; border-radius:9px;',
}
BOXES = {
    # Discoveries blocks: the picture and its name sit on the block itself, no framed box inside a box
    "aspect-ratio:4.2;min-height:56px;max-height:84px;background:#171419;color:#ffda8a;box-shadow:0 0 0 2px #694831,0 4px 0 #91653d,0 9px 17px #16091680;border:4px solid #f2d095;border-radius:9px;overflow:hidden;padding:4px 10px}": "aspect-ratio:4.2;min-height:56px;max-height:84px;color:#ffda8a;overflow:hidden;padding:4px 10px}",
    '.ffc-cards { display:grid; grid-template-columns:repeat(auto-fill, minmax(min(250px,100%),1fr)); gap:10px; }': '.ffc-cards { display:grid; grid-template-columns:repeat(auto-fill, minmax(min(250px,100%),1fr)); gap:28px 32px; }',
    '.ffc-mo { border:1px solid var(--hair); border-left:6px solid var(--c); border-radius:12px; padding:12px 14px; background:#fff; }': '.ffc-mo { border-top:4px solid var(--c); padding:8px 0 0; }',
    '.ev { border:1px solid var(--hair); border-left:6px solid var(--c); border-radius:14px; background:#fff; padding:14px 16px; margin-bottom:12px; }': '.ev { border-top:4px solid var(--c); padding:10px 0 0; margin-bottom:28px; }',
    '.wf .ledger{border:1px solid #e4dccf;border-radius:12px;background:#fff;overflow:hidden}': '.wf .ledger{border:0;border-top:1px solid #8a6a8d;border-radius:0;background:transparent}',
    '.wf .ledger{border-top:1px solid #8a6a8d}': '.wf .ledger{border:0;border-top:1px solid #8a6a8d;border-radius:0;background:transparent}',
    'html body:not(#ff-r4):not(.ff-r4) .ev { padding: 12px 16px !important; border-radius: 14px !important; }': 'html body:not(#ff-r4):not(.ff-r4) .ev { padding: 8px 0 0 !important; }',
    '#calmain #day-list article.ev { padding: 10px 14px !important; margin-bottom: 8px !important; }': '#calmain #day-list article.ev { padding: 8px 0 0 !important; margin-bottom: 24px !important; }',
    '.fa .fa-new-list { list-style: none; margin: 0; padding: 0; display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 10px; }': '.fa .fa-new-list { list-style: none; margin: 0; padding: 0; display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 0 28px; }',
    'min-height: 56px; padding: 6px 10px 6px 6px; border: 1px solid #e2d3b2; border-radius: 10px; background: var(--fa-paper); color: inherit;': 'min-height: 56px; padding: 6px 10px 6px 0; border-top: 1px solid #c9b48a; color: inherit;',
    '.fa .fa-new-list > li > a { flex: 1 1 auto; align-items: flex-start; padding: 8px 10px 8px 8px; }': '.fa .fa-new-list > li > a { flex: 1 1 auto; align-items: flex-start; padding: 8px 0; }',
}
EMPHASIS = {
    # one filled button on Discoveries (Read the story); the other blocks' buttons are outlined, same place and size
    'border:0;border-radius:10px;background:#efcb72;color:#2a1a2c!important;font:700 16px/1.2 system-ui': 'border:1.5px solid #efcb72;border-radius:10px;background:transparent;color:#ffe0a4!important;font:600 16px/1.2 system-ui',
    '.dz-row>.dz-go:hover{background:#f6d98f}': '.dz-row>.dz-go:hover{background:#4a2f4e}',
    '.wf .tag{display:inline-flex;align-items:center;height:22px;padding:0 8px;border-radius:999px;font:600 15px/1 Inter,sans-serif;white-space:nowrap;border:1px solid #e4dccf;color:#4a4250;background:#fff}': '.wf .tag{font:400 15px/1.4 Inter,sans-serif;white-space:nowrap;color:#4a4250}\n.wf .tag + .tag::before{content:"\\00b7";margin-right:4px}',
    ".ffc-tag { display:inline-block; margin-left:6px; font:600 15px/1.3 Inter,sans-serif; color:#5A4A1E; background:#F6EFD9; border:1px solid #E6D9AE; border-radius:6px; padding:1px 6px; }": ".ffc-tag { display:inline-block; margin-left:6px; font:400 15px/1.3 Inter,sans-serif; color:var(--muted); }",
    '.wf .tag.tree{border:1.5px dashed #8E8496;color:#4a4250;background:transparent}\n': '',
    '.wf .tag.records{background:#EAF6EE;color:#1B5E3A;border-color:#B7DEC4}\n': '',
    '.wf .tag.probable{background:#FEF7E6;color:#8A5A00;border-color:#EED69B}\n': '',
    '.wf .tag.review{background:#FDF0EC;color:#9A3412;border-color:#F3C5B5}': '.wf .tag.review{color:#9A3412;font-weight:600}',
    '.wf .tag.line{background:#2a1a2c;color:#fff;border-color:#2a1a2c}\n': '',
}
# The Wheel's medium names now draw in the regular weight (two weights, not three). They are 2% narrower, so the fitting code
# is told their old width: every ring keeps the size and the form of the name it already had ("Kirsten "Kate" Rasmussen").
WHEEL = {
    'w = ffMeasure.getComputedTextLength(); if (w) ffWidths[key] = w;':
        "w = ffMeasure.getComputedTextLength(); if (+weight === 500) { ffMeasure.setAttribute('font-weight', 600); w = (w + ffMeasure.getComputedTextLength()) / 2; } if (w) ffWidths[key] = w;",
}
ALL = {**FADES, **CORNERS, **BOXES, **EMPHASIS, **WHEEL}


def files():
    me = os.path.abspath(__file__)
    out = [f for p in ('*.html', '*.css', '*.js', 'tools/**/*.py', 'tools/**/*.js', 'tools/**/*.html', 'tools/**/*.css') for f in glob.glob(p, recursive=True)]
    return [f for f in sorted(set(out)) if os.path.abspath(f) != me and 'trial' not in f and 'text_floor' not in f]


def fix(s):
    for old, new in ALL.items():
        if new in s and old in new:   # already done
            continue
        for o, n in dict.fromkeys(((old, new), (old.replace('\n', '\\n'), new.replace('\n', '\\n')))):   # each pair once
            s = s.replace(o, n)
    return s


def main():
    check, bad = '--check' in sys.argv, []
    for f in files():
        s = open(f, encoding='utf-8', newline='').read()
        t = fix(s)
        if t != s:
            bad.append(f)
            if not check:
                open(f, 'w', encoding='utf-8', newline='').write(t)
    print(('old styles in: ' if check else 'changed: ') + (', '.join(bad) or 'nothing'))
    sys.exit(1 if check and bad else 0)


if __name__ == '__main__':
    main()

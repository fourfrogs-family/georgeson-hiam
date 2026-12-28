#!/usr/bin/env python3
"""Halley's 25 Dec notes on Stories and finds and Solve a mystery (same tool in all three archives).

  1. The Surprising Find shows its number once, on the counter. The sentence no longer repeats it in gold.
     Screen readers still hear it first.
  2. One place for the one main button on a card ("Read the story", "Solve this mystery", "Open this chart",
     "Open this map", "Start the race"): Halley, "should be aligned since they are 1:1 CTAs ... sitewide". Every card
     puts it in the Surprising Find's right-hand slot, at the same size and look. Text length can't move it. Tablet: under
     the picture box. Phone: full width at the end. The "See every ..." links stay under the text. Links and labels are unchanged.
  3. Solve a mystery, one question at a time:
     - a question with no picture shows its details (What we need, What the records say, What that suggests,
       Records we're looking for) in the picture's fixed box, above the fold, in place of the two short record
       cards that repeated them. The same lines are then hidden in "More about this question", so nothing shows twice;
     - Previous and Next arrows with "n of N" above the question, as on the carousels. Skip stays under the answer box.
       The old Previous button under the answer box is gone, because the arrows replace it;
     - Harris family: "Company K or Company H" (Alfred Stenson) is the first Harris question (harris-ledford only).

Run: python3 tools/cta_mysteries_25dec.py [--check]
"""
import os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CHECK = '--check' in sys.argv
changed = []


def rd(p):
    with open(os.path.join(ROOT, p), encoding='utf-8') as f:
        return f.read()


def _stamper():
    vt = os.path.join(ROOT, 'tools', 'version_tags.py')
    if os.path.isfile(vt):
        src = open(vt, encoding='utf-8').read()
        if 'def stamp(' in src and "__name__ == '__main__'" in src:
            import importlib.util
            spec = importlib.util.spec_from_file_location('ff_version_tags', vt)
            mod = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(mod)
            return lambda t: mod.stamp(t, ROOT)
    return lambda t: t


def wr(p, t):
    if p.endswith('.html'):
        t = _stamper()(t)
    if rd(p) == t:
        return
    changed.append(p)
    if not CHECK:
        with open(os.path.join(ROOT, p), 'w', encoding='utf-8') as f:
            f.write(t)


def sub1(t, old, new, where):
    if new in t:
        return t
    if t.count(old) != 1:
        sys.exit('%s: expected 1 of %r, found %d' % (where, old[:90], t.count(old)))
    return t.replace(old, new)


# ------------------------------------------------------------------ mysteries-page.js / .css
js = rd('mysteries-page.js')
OLD_TOP = "    stage.innerHTML = backHtml(d) + '<div class=\"stg-card\""
NEW_TOP = ("    stage.innerHTML = '<div class=\"stg-top\">' + backHtml(d) + '<span class=\"stg-car\" role=\"group\" aria-label=\"Move between questions\">' +   // MYST-TOP-25DEC: arrows as on the carousels\n"
           "      '<button type=\"button\" class=\"stg-cb\" data-stg=\"prev\" aria-label=\"Previous question\"' + (dpos ? '' : ' disabled') + '>&#8249;</button>' +\n"
           "      '<span class=\"stg-pos\">' + (dpos + 1) + ' of ' + deck.length + '</span>' +\n"
           "      '<button type=\"button\" class=\"stg-cb\" data-stg=\"next\" aria-label=\"Next question\">&#8250;</button></span></div>' +\n"
           "      '<div class=\"stg-card\"")
js = sub1(js, OLD_TOP, NEW_TOP, 'stage top')
OLD_PREV = re.search(r"          '<button type=\"button\" class=\"btn stg-b\" data-stg=\"prev\"[^\n]*\n", js)
if OLD_PREV:
    js = js.replace(OLD_PREV.group(0), '', 1)   # the arrows above the question replace it
js = sub1(js, "    var a = $$('.links a', d).filter(function (x) { return /^Back to /.test(x.textContent); })[0];\n",
          "    var isB = function (x) { return /^Back to /.test(x.textContent); }, a = $$('.links a', d).filter(isB)[0] || $$('#my-list .links a').filter(isB)[0];   // 06 F-ct-c: the way back shows on every question of the visit, so the card never jumps\n", 'back on every question')
js = sub1(js, "var nb = $('[data-stg=\"next\"]', stage);", "var nb = $('.stg-nav [data-stg=\"next\"]', stage);", 'skip label')
OLD_FIG = "    // No pictures yet: what the records say, side by side, so the disagreement is plain at a glance.\n"
NEW_FIG = ("    // MYST-TOP-25DEC (Halley): no picture, so the question's details go in the picture's box, above the fold\n"
           "    var det = detHtml(d); if (det) return det;\n" + OLD_FIG)
js = sub1(js, OLD_FIG, NEW_FIG, 'figHtml')
OLD_FN = "  function figHtml(d, data) {\n"
NEW_FN = ("  function detHtml(d) {   // MYST-TOP-25DEC: What we need, What the records say, What that suggests, Records we're looking for\n"
          "    var need = $('.my-need', d), cols = $('.my-cols', d); if (!need && !cols) return '';\n"
          "    var c = cols ? cols.cloneNode(true) : null; if (c) $$('[id]', c).forEach(function (x) { x.removeAttribute('id'); });\n"
          "    return '<div class=\"my stg-det\">' + (need ? '<p class=\"my-need\">' + need.innerHTML + '</p>' : '') + (c ? c.outerHTML : '') + '</div>';\n"
          "  }\n" + OLD_FN)
js = sub1(js, OLD_FN, NEW_FN, 'detHtml')
OLD_BODY = "    $$('.stg-ph img', stage).forEach(function (im) {"
NEW_BODY = "    document.body.classList.toggle('stg-det-on', !!$('.stg-det', stage));   // MYST-TOP-25DEC: shown once\n" + OLD_BODY
js = sub1(js, OLD_BODY, NEW_BODY, 'det flag')
OLD_G = "    if (g) { if (g.getAttribute('data-stg') === 'next') deckGo(1, 'left', true); else deckGo(-1, 'right', true); return; }"
NEW_G = ("    if (g) { var gk = g.getAttribute('data-stg'), gt = g.classList.contains('stg-cb'); if (gk === 'next') deckGo(1, 'left', true); else deckGo(-1, 'right', true);\n"
         "      if (gt && !stage.hidden) { var ga = $('.stg-cb[data-stg=\"' + gk + '\"]', stage); if (!ga || ga.disabled) ga = $('.stg-cb:not([disabled])', stage); if (ga) ga.focus(); }   // 06 L-ct-a: the arrows keep focus (the live line says \"Question n of N\")\n"
         "      return; }")
assert js.count(OLD_G) == 1 or NEW_G in js, 'arrow handler'
js = js.replace(OLD_G, NEW_G)
wr('mysteries-page.js', js)

CSS = """
/* MYST-TOP-25DEC (Halley 25 Dec): arrows above the question as on the carousels; a question with no picture shows its
   details in the picture's fixed box, and they are not repeated under "More about this question". */
.stg-top { display: flex; align-items: center; gap: 8px; max-width: 46rem; margin: 0 auto 6px; }
.stg-top .stg-back { margin: 0; }
.stg-car { display: inline-flex; align-items: center; gap: 4px; margin-left: auto; font: 500 15px Inter, system-ui, sans-serif; font-variant-numeric: tabular-nums; }
.stg-cb { flex: none; width: 44px; min-height: 44px; padding: 0; border: 0; border-radius: 8px; background: none; color: var(--ink); font-size: 26px; line-height: 1; cursor: pointer; }
.stg-cb:disabled { opacity: .38; cursor: default; }
.stg-cb:focus-visible { outline: 3px solid var(--ink); outline-offset: 2px; }
.stg-pos { min-width: 5.5em; text-align: center; }
.stg-top .stg-back { flex: 1 1 auto; min-width: 0; }
.stg-top .stg-back a { display: block; max-width: 100%; line-height: 44px; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }   /* 06 F-ct-a: one line beside the arrows on a phone */
@media (max-width: 640px) { .stg-top { flex-wrap: wrap; } .stg-top .stg-back:not(.stg-back-none) { flex: 1 1 100%; } .stg-top .stg-back a { display: flex; align-items: center; min-height: 44px; line-height: 1.3; white-space: normal; }
  body:has(.my-person-back) .stg-top .stg-back:not(.stg-back-none) { display: none; } }   /* 06 F-ct-b/c: on a phone the Back link gets its own row, whole; after a Wheel card the person box already shows it */
.stg-card > .stg-det { box-sizing: border-box; height: var(--stg-media-h); margin: 0 0 12px; padding: 10px 14px; overflow: auto; overscroll-behavior: contain; border: 1px solid var(--hair); border-left: 5px solid var(--c, var(--ink)); border-radius: 12px; background: #fff; text-align: left; }
.stg-det .my-need { margin: 0 0 4px; }
.stg-det h3:first-child { margin-top: 6px; }
.stg-det-on #my-list > li.dk-on .my-band .my-need, .stg-det-on #my-list > li.dk-on .my-cols { display: none; }
"""
css = rd('mysteries-page.css')
old = re.search(r'\n/\* MYST-TOP-25DEC.*', css, flags=re.S)
if old:
    css = css[:old.start()]
css = css.rstrip('\n') + '\n' + CSS
wr('mysteries-page.css', css)

# ------------------------------------------------------------------ mysteries.html: the leading Harris question (harris-ledford-archive)
my = rd('mysteries.html')
LEAD, BEFORE = 'alfred-stenson-company', 'harris-fish-truck'
m = re.search(r'<li data-b="harris"><details class="my" id="%s".*?</details></li>\n\n?' % LEAD, my, flags=re.S)
b = my.find('<li data-b="harris"><details class="my" id="%s"' % BEFORE)
if m and b >= 0:
    firsth = my.find('<li data-b="harris">')
    if firsth != m.start():
        block = my[m.start():m.end()]
        my = my[:m.start()] + my[m.end():]
        at = my.find('<li data-b="harris">')
        my = my[:at] + block + my[at:]
wr('mysteries.html', my)

# ------------------------------------------------------------------ discoveries.html
d = rd('discoveries.html')
OLD_N = "lower=/^(<[^>]+>)*\\s*[a-z]/.test(body);   // Halley 19 Dec 1 pm: a sentence that carries on from the number starts with it"
NEW_N = "lower=false;   // Halley 25 Dec: the number shows once, on the counter (screen readers hear it first)"
OLD_N2 = "lower = /^(<[^>]+>)*\\s*[a-z]/.test(body);   // Halley 19 Dec 1 pm: a sentence that carries on from the number starts with it (\"58 calendar years\u2026\")"
NEW_N2 = "lower = false;   // Halley 25 Dec: the number shows once, on the counter (screen readers hear it first)"
if OLD_N2 in d or NEW_N2 in d:
    d = sub1(d, OLD_N2, NEW_N2, 'find number')
else:
    d = sub1(d, OLD_N, NEW_N, 'find number')
MARK = '/* CTA-SLOT-25DEC'
old_css = re.search(r'/\* CTA-SLOT-25DEC.*?\n@media\(max-width:680px\)\{\.dz-row>\.dz-go\{[^\n]*\n', d, flags=re.S)
if old_css:
    d = d.replace(old_css.group(0), '')
if '<a class="dz-go"' in d and re.search(r'<p class="dz-acts"><a class="dz-go"', d):
    # the button leaves the text column for a slot of its own at the end of the row
    out, pos = [], 0
    for mm in re.finditer(r'<a class="dz-go"[^>]*>[^<]*</a>', d):
        a = mm.group(0)
        close = d.find('</div>', mm.end())
        assert close > 0
        out.append(d[pos:mm.start()])
        out.append(d[mm.end():close + 6])
        out.append(a)
        pos = close + 6
    out.append(d[pos:])
    d = ''.join(out).replace('<p class="dz-acts"></p>', '')
if MARK not in d:
    CSSB = ('/* CTA-SLOT-25DEC (Halley 25 Dec: "1:1 CTAs ... should be aligned ... sitewide"): each card\'s one main button sits in the\n'
            '   Surprising Find\'s slot, right of the text, at the same size and look; tablet under the picture box; phone full width. */\n'
            '.dz-card{padding-left:20px;padding-right:20px}\n'
            '.dz-row{grid-template-columns:26% minmax(0,1fr) 13em;column-gap:clamp(20px,2.6vw,34px)}\n'
            '.dz-row>.dz-go{grid-column:3;grid-row:1;align-self:center;box-sizing:border-box;width:13em;min-height:48px;margin:0;padding:0 14px;display:flex;align-items:center;justify-content:center;gap:8px;border:1.5px solid #efcb72;border-radius:10px;background:transparent;color:#ffe0a4!important;font:600 16px/1.2 system-ui,sans-serif;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}\n'
            '.dz-row>.dz-go:hover{background:#4a2f4e}.dz-row>.dz-go:focus-visible{outline:3px solid #ffe0a4;outline-offset:3px}\n'
            '@media(max-width:980px){.dz-row{grid-template-columns:32% minmax(0,1fr);gap:14px 24px}.dz-row>.dz-board{grid-column:1;grid-row:1}.dz-row>.dz-copy{grid-column:2;grid-row:1/3}.dz-row>.dz-go{grid-column:1;grid-row:2;justify-self:center}}\n'
            '@media(max-width:680px){.dz-row>.dz-go{width:100%;margin-top:auto}}\n')
    anchor = '.dz-card :focus-visible{outline:3px solid #ffda8a;outline-offset:3px}\n'
    assert d.count(anchor) == 1, 'dz css anchor'
    i = d.index(anchor) + len(anchor)
    j = d.find('</style>', i)
    d = d[:j] + CSSB + d[j:]
assert d.count('class="dz-go"') == 4
wr('discoveries.html', d)

print(('OUT OF DATE: ' if CHECK else 'changed: ') + (', '.join(changed) or 'nothing') if changed else 'up to date')
sys.exit(1 if CHECK and changed else 0)

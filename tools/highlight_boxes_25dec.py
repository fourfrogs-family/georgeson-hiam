#!/usr/bin/env python3
"""Highlight on every picture viewer (Halley, 25 Dec 2026: "where is the option to highlight the related context in the
image? this should be sitewide on image carousels"). Same tool in all three archives.

A picture's highlight box is the master sheet's Images "Highlight_Box" (x, y, width, height as fractions of the picture:
the family's part of a census page, register or clipping), kept here by site file name in tools/highlight_boxes.json.
A box that covers most of the page (80% or more) marks nothing and is left out.

RECORD-PASSAGES-2JAN (Halley, 2 Jan 2027: "instead of the people for this story, it should be the part of the story that is
relevant to the carousel"): tools/record_passages.json holds, by site file name (or "head:" + headline for an article with
no picture), the passage each record is shown for: "b" boxes on the picture, "q" [start, end] words of the passage in the
typed text, "who" a person's part in the record. A passage wins over the sheet box; people's names are no longer marked.
A record whose scan is in the private store has boxes only: its words never go in this public repository.
--check also proves that every "q" is found once in the typed text the site shows.

  - ff-highlight-boxes.js: the boxes, added to the Newspapers boxes so Stories and finds (every tab) and Solve a mystery
    show their Highlight button on these pictures too;
  - Wheel and StoryMap: their own Highlight button (tools/viewer_highlight.py) also reads these boxes when a picture
    carries none of its own; a page without that button gets ff-highlight.js, the same button in the button row;
  - the viewer button reads "Highlight" (it was "Highlight names"; a box can mark a household, not only a name).

The JSON holds site file names and numbers only, never sheet file names (they can name living people).
Run: python3 tools/highlight_boxes_25dec.py [--check]; re-run after tools/highlight_boxes.json changes.
"""
import json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CHECK = '--check' in sys.argv
changed = []


def rd(p):
    q = os.path.join(ROOT, p)
    if not os.path.isfile(q):
        return None
    with open(q, encoding='utf-8') as f:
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


# 1. the boxes
src = json.load(open(os.path.join(ROOT, 'tools', 'highlight_boxes.json'), encoding='utf-8'))
boxes = {}
for k in sorted(src):
    b = [round(float(v), 4) for v in src[k]]
    if len(b) != 4 or not (0 <= b[0] < 1 and 0 <= b[1] < 1 and 0 < b[2] <= 1 and 0 < b[3] <= 1):
        sys.exit('not four fractions: %s %r' % (k, src[k]))
    if b[2] * b[3] >= 0.8:
        continue
    boxes[k] = b
passages = json.load(open(os.path.join(ROOT, 'tools', 'record_passages.json'), encoding='utf-8'))
for k, e in passages.items():
    for b in e.get('b', []):
        if len(b) != 4 or not (0 <= b[0] < 1 and 0 <= b[1] < 1 and 0 < b[2] <= 1 and 0 < b[3] <= 1):
            sys.exit('not four fractions: %s %r' % (k, b))


def shown_texts():   # every typed text the site shows, by picture file name or "head:" + headline
    out, dec = {}, json.JSONDecoder()
    def add(k, v):
        out.setdefault(k, []).append([str(x) for x in v])
    for p in sorted(os.listdir(ROOT)):
        if not (p in ('papers-text.js', 'papers-data.js', 'discoveries-data.js', 'album-records-data.js', 'wheel.html', 'storymap.html')):
            continue
        t = rd(p)
        for m in re.finditer(r'"tx"\s*:\s*(?=[{"])', t):
            names = re.findall(r'"(?:f|u|img)"\s*:\s*"(?:[^"]*/)?([^"/]+\.(?:jpg|png))"', t[max(0, m.start() - 1500):m.start()])
            v = dec.raw_decode(t, m.end())[0]
            if names:
                add(names[-1], re.split(r'\n\s*\n', v) if isinstance(v, str) else v.get('p') or [])
        if p == 'papers-text.js':
            for k in passages:
                for m in re.finditer(re.escape(json.dumps(k, ensure_ascii=False)) + r'\s*:\s*(?=\["|\[\s+")', t):
                    add(k, dec.raw_decode(t, m.end())[0])
        if p == 'papers-data.js':   # an article with no picture: every quoted string from its headline to the next article's
            for k in passages:
                i = t.find(k[5:]) if k.startswith('head:') else -1
                if i >= 0:
                    m = re.search(r'\bhead"?\s*:', t[i:])
                    add(k, [x or y for x, y in re.findall(r'"((?:[^"\\]|\\.)*)"|\'((?:[^\'\\]|\\.)*)\'', t[i + len(k) - 4:i + m.start() if m else len(t)])])
    return out


texts, lost = shown_texts(), []
for k, e in passages.items():
    for a, z in e.get('q', []):
        ok = k in texts and all(sum(1 for s in ps if a in s and z in s[s.index(a):]) == 1 for ps in texts[k])
        if not ok:
            lost.append('%s: %s ... %s' % (k, a, z))
if lost:
    sys.exit('passage not found once in the typed text:\n  ' + '\n  '.join(lost))

js = ('/* What Highlight marks in every picture viewer: the part of the record it is shown for (Halley, 2 Jan 2027), else the\n'
      '   master sheet\'s Highlight_Box. Built by tools/highlight_boxes_25dec.py. Do not edit by hand. */\n'
      'window.FF_HL_BOXES = ' + json.dumps(boxes, separators=(',', ':'), sort_keys=True) + ';\n'
      'window.FF_HL_PASS = ' + json.dumps(passages, separators=(',', ':'), sort_keys=True, ensure_ascii=False) + ';\n'
      + open(os.path.join(ROOT, 'tools', 'ff-passages.src.js'), encoding='utf-8').read())
wr('ff-highlight-boxes.js', js)
wr('ff-highlight.js', open(os.path.join(ROOT, 'tools', 'ff-highlight.src.js'), encoding='utf-8').read())

HL_OLD = "  function boxFor(img) { const it = item(img); return it && Array.isArray(it.hb) && it.hb.length === 4 ? it.hb : null; }"
HL_MID = ("  function boxFor(img) { const it = item(img); if (it && Array.isArray(it.hb) && it.hb.length === 4) return it.hb;\n"
          "    const B = window.FF_HL_BOXES || {}; let f = String(img.getAttribute('src') || '').split('?')[0]; f = f.slice(f.lastIndexOf('/') + 1);   // HIGHLIGHT-25DEC: else the shared boxes\n"
          "    const s = f.replace(/\\.[a-z0-9]+$/i, ''); for (const k of [f, s + '.jpg', s + '.png', s + '.jpeg']) if (B[k]) return B[k];\n"
          "    return null; }")
HL_NEW = ("  function boxesOf(img) { const P = window.FFPassages, it = item(img), f = img.getAttribute('src'), own = it && Array.isArray(it.hb) && it.hb.length === 4 ? [it.hb] : [];   // RECORD-PASSAGES-2JAN: the passage, else this picture's own box, else the shared box\n"
          "    const p = P ? P.passage(f) : null; return p && p.b ? p.b : own.length ? own : P ? P.boxes(f) : []; }\n"
          "  function text(img) { const P = window.FFPassages, t = document.getElementById(img.id === 'lb-img' ? 'lb-tx' : 'lightbox-tx'); return { el: t, q: P && t ? P.quotes(img.getAttribute('src')) : [] }; }")
BAND_OLD = ["    let band = zb.querySelector('.hl-band');\n    const hb = boxFor(img), btn",
            "if (!hb || !on || !img.naturalWidth || !img.offsetWidth) { if (band) band.style.display = 'none'; return; }\n    if (!band) { band = document.createElement('div'); band.className = 'hl-band'; zb.appendChild(band); }",
            "    const [x, y, bw, bh] = hb;\n    Object.assign(band.style, { display: 'block', left: (left + x * w) + 'px', top: (top + y * h) + 'px', width: (bw * w) + 'px', height: (bh * h) + 'px' });"]
BAND_NEW = ["    const bands = [...zb.querySelectorAll('.hl-band')], hbs = boxesOf(img), tx = text(img), hb = hbs.length || tx.q.length, btn",
            "if (tx.el && window.FFPassages) FFPassages.mark(tx.el, on ? tx.q : []);\n    bands.forEach((b, i) => { if (!on || i >= hbs.length) b.style.display = 'none'; });\n    if (!hbs.length || !on || !img.naturalWidth || !img.offsetWidth) return;\n    while (bands.length < hbs.length) { const b = document.createElement('div'); b.className = 'hl-band'; zb.appendChild(b); bands.push(b); }",
            "    hbs.forEach(([x, y, bw, bh], i) => Object.assign(bands[i].style, { display: 'block', left: (left + x * w) + 'px', top: (top + y * h) + 'px', width: (bw * w) + 'px', height: (bh * h) + 'px' }));"]
OBS_OLD = "    if (window.ResizeObserver) new ResizeObserver(() => place(img)).observe(img);\n    window.addEventListener('resize', () => place(img));"
OBS_NEW = "    const txEl = text(img).el; if (txEl) new MutationObserver(() => place(img)).observe(txEl, { childList: true });   // the typed text of the next record\n" + OBS_OLD
CSS_OLD = "background: rgba(255, 221, 0, .32); mix-blend-mode: multiply; outline: 2px solid rgba(214, 170, 0, .85); border-radius: 2px; }"
CSS_NEW = "background: rgba(250, 214, 46, .5); mix-blend-mode: multiply; }"
TITLE_OLD = "b.title = 'Highlight our family on this record';"
TITLE_NEW = "b.title = 'Highlight the part of this record that matters here';"
TAG_B = '<script src="ff-highlight-boxes.js"></script>'
TAG_H = '<script src="ff-highlight.js"></script>'


def has(t, name):
    return re.search(r'<script src="' + re.escape(name) + r'(\?v=[^"]*)?"></script>', t)


# 2a. Solve a mystery's own button label
mp = rd('mysteries-page.js')
if mp is not None:
    wr('mysteries-page.js', mp.replace('<span> Highlight names</span>', '<span> Highlight</span>'))

# 2. pages: after papers-text.js where it loads; else before </body>
for p in sorted(os.listdir(ROOT)):
    if not p.endswith('.html'):
        continue
    t = rd(p)
    viewer = ('id="v-hl-btn"' in t or 'mysteries-page.js' in t)
    light = ('id="lb-img"' in t or 'id="lightbox-img"' in t)
    if not (viewer or light):
        continue
    o = t
    if not has(t, 'ff-highlight-boxes.js'):
        m = re.search(r'<script src="papers-text\.js(\?v=[^"]*)?"></script>', t)
        if m:
            t = t[:m.end()] + TAG_B + t[m.end():]
        else:
            i = t.rfind('</body>')
            t = t[:i] + TAG_B + '\n' + t[i:]
    if light and 'id="hl-js"' in t:   # the page has its own Highlight button (Wheel, StoryMap): it reads the same passages and boxes
        t = t.replace(HL_OLD, HL_NEW).replace(HL_MID, HL_NEW).replace(CSS_OLD, CSS_NEW).replace(TITLE_OLD, TITLE_NEW)
        for a, b in zip(BAND_OLD, BAND_NEW):
            t = t.replace(a, b)
        if 'const txEl = text(img).el' not in t:
            t = t.replace(OBS_OLD, OBS_NEW)
        if HL_NEW not in t or not all(b in t for b in BAND_NEW) or OBS_NEW not in t:
            sys.exit(p + ': the Highlight script changed; update tools/highlight_boxes_25dec.py')
    if light and 'id="hl-js"' not in t and not has(t, 'ff-highlight.js'):
        i = t.rfind('</body>')
        t = t[:i] + TAG_H + '\n' + t[i:]
    t = t.replace('aria-pressed="false" hidden><svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 20h7M14.5 4.5l5 5L10 19H5v-5z"/></svg> Highlight names</button>',
                  'aria-pressed="false" hidden><svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 20h7M14.5 4.5l5 5L10 19H5v-5z"/></svg> Highlight</button>')
    if t != o or has(t, 'ff-highlight-boxes.js'):
        wr(p, t)

print('%d boxes; %s' % (len(boxes), ('would change: ' if CHECK else 'changed: ') + ', '.join(changed) if changed else 'already up to date'))
if CHECK and changed:
    sys.exit(1)

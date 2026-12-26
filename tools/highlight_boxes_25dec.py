#!/usr/bin/env python3
"""Highlight on every picture viewer (Halley, 25 Dec 2026: "where is the option to highlight the related context in the
image? this should be sitewide on image carousels"). Same tool in all three archives.

A picture's highlight box is the master sheet's Images "Highlight_Box" (x, y, width, height as fractions of the picture:
the family's part of a census page, register or clipping), kept here by site file name in tools/highlight_boxes.json.
A box that covers most of the page (80% or more) marks nothing and is left out. The Newspapers name boxes (papers-text.js)
still win where a clipping has them.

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
js = ('/* Highlight boxes for every picture viewer (Halley, 25 Dec 2026), from the master sheet\'s Highlight_Box by\n'
      '   tools/highlight_boxes_25dec.py. Do not edit by hand. Newspapers name boxes win where a clipping has them. */\n'
      'window.FF_HL_BOXES = ' + json.dumps(boxes, separators=(',', ':'), sort_keys=True) + ';\n'
      '(function () { var B = window.FF_HL_BOXES, T = window.FF_PAPER_TEXT = window.FF_PAPER_TEXT || { texts: {}, boxes: {} }; T.boxes = T.boxes || {};\n'
      '  for (var k in B) [\'\'].concat([\'.jpg\', \'.png\', \'.jpeg\']).forEach(function (e) { var j = e ? k.replace(/\\.[a-z0-9]+$/i, e) : k;   // web copies swap .png for .jpg\n'
      '    if (!(T.boxes[j] && T.boxes[j].length)) T.boxes[j] = [B[k]]; }); })();\n')
wr('ff-highlight-boxes.js', js)
wr('ff-highlight.js', open(os.path.join(ROOT, 'tools', 'ff-highlight.src.js'), encoding='utf-8').read())

HL_OLD = "  function boxFor(img) { const it = item(img); return it && Array.isArray(it.hb) && it.hb.length === 4 ? it.hb : null; }"
HL_NEW = ("  function boxFor(img) { const it = item(img); if (it && Array.isArray(it.hb) && it.hb.length === 4) return it.hb;\n"
          "    const B = window.FF_HL_BOXES || {}; let f = String(img.getAttribute('src') || '').split('?')[0]; f = f.slice(f.lastIndexOf('/') + 1);   // HIGHLIGHT-25DEC: else the shared boxes\n"
          "    const s = f.replace(/\\.[a-z0-9]+$/i, ''); for (const k of [f, s + '.jpg', s + '.png', s + '.jpeg']) if (B[k]) return B[k];\n"
          "    return null; }")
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
    if light and HL_OLD in t:   # the page has its own Highlight button (Wheel, StoryMap): it also reads these boxes
        t = t.replace(HL_OLD, HL_NEW)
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

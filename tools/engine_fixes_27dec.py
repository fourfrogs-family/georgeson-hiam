#!/usr/bin/env python3
"""ENGINE-FIXES-27DEC (Safari and Firefox engine test, 27 Dec 2026). Small fixes for what that test found.
storymap.html:
  1. Zoom always sits before Fit and Map style. Two scripts fill the same controls row; when the second one ran first,
     zoom landed after Fit, so the buttons swapped places from one visit to the next.
  2. Timeline document pictures keep their room before they load (width and height on the picture), so the page no longer
     jumps while scrolling. Sizes come from the picture files: DOC_ROOM lists the ones wider than tall as width / height;
     every other picture is as tall as the card allows, so it needs no entry.
  3. "Start on everyone" waits for the overview script instead of failing when a slow connection has not brought it yet.
Every Wheel page: 4. the Depth number is no longer cut off along the bottom in Safari's engine.
charts-14dec.js and any other chart file: 5. the age and year boxes drop the browser's own tiny arrows, which Safari and Firefox always show beside
     the page's minus and plus buttons.
discoveries.html: 6. on a computer the open book's Source button (44 px tall since the tap-area change) no longer covers the
     end of the branch line under the title. This one showed in every browser.
Run tools/version_tags.py afterwards. Run this again after document pictures are added. Idempotent; --check exits 1 if it would change anything.
Usage: python3 -I tools/engine_fixes_27dec.py [--check]"""
import glob, json, os, re, struct, sys

ZOOM_OLD = 'if (zoom.parentElement !== row) row.appendChild(zoom);'
ZOOM_NEW = 'if (zoom.parentElement !== row) row.insertBefore(zoom, row.firstChild);   // ENGINE-FIXES-27DEC: zoom is always first'
OV_OLD = "else setTimeout(() => { if (state.view === 'storymap' && !state.overview) ovEnter(); }, 900);"
OV_NEW = "else setTimeout(function go() { if (typeof ovEnter !== 'function') return setTimeout(go, 150); if (state.view === 'storymap' && !state.overview) ovEnter(); }, 900);   // ENGINE-FIXES-27DEC"
IMG_OLD = '<img src="${escAttr(it.doc.u)}" alt="${escAttr(it.doc.t)}" loading="lazy" class="w-full max-h-56 object-contain'
IMG_NEW = '<img src="${escAttr(it.doc.u)}" alt="${escAttr(it.doc.t)}" width="${Math.round((DOC_ROOM[it.doc.f] || 0.8) * 100)}" height="100" loading="lazy" class="w-full max-h-56 object-contain'
DEPTH_OLD = 'padding:21px 6px 7px 28px!important;border-radius:0}'
DEPTH_NEW = 'padding:19px 6px 1px 28px!important;line-height:20px!important;border-radius:0}'
STEP = "      '.ffc-step input { width:84px; text-align:center; }',\n"
STEP_NEW = (STEP + "      '.ffc-step input { -moz-appearance:textfield; appearance:textfield; }',\n"
            "      '.ffc-step input::-webkit-outer-spin-button, .ffc-step input::-webkit-inner-spin-button { -webkit-appearance:none; margin:0; }',\n")
SRC = '.openbook .where > .ss-btn { min-height: 44px; min-width: 44px; }'
SRC_NEW = SRC + ' @media (min-width:641px) { .openbook .where > .ss-btn { top: -8px; } }'
FN = '    function docHeroHtml(it) {'
ROOM = re.compile(r'    const DOC_ROOM = \{.*?\};[^\n]*\n')


def size(path):
    """Width and height as shown (a phone photo turned by its orientation tag counts as turned)."""
    b = open(path, 'rb').read()
    if b[:8] == b'\x89PNG\r\n\x1a\n':
        return struct.unpack('>II', b[16:24])
    if b[:2] != b'\xff\xd8':
        return None
    i, turned = 2, False
    while i + 9 < len(b):
        if b[i] != 0xFF:
            i += 1; continue
        m = b[i + 1]
        if m == 0xFF or m == 0x01 or 0xD0 <= m <= 0xD8:
            i += 1 if m == 0xFF else 2; continue
        n = struct.unpack('>H', b[i + 2:i + 4])[0]
        if m == 0xE1 and b[i + 4:i + 10] == b'Exif\0\0':
            t = b[i + 10:i + 2 + n]; e = '<' if t[:2] == b'II' else '>'
            o = struct.unpack(e + 'I', t[4:8])[0]
            for k in range(struct.unpack(e + 'H', t[o:o + 2])[0]):
                d = t[o + 2 + 12 * k:o + 14 + 12 * k]
                if len(d) == 12 and struct.unpack(e + 'H', d[:2])[0] == 0x112:
                    turned = struct.unpack(e + 'H', d[8:10])[0] >= 5
        if 0xC0 <= m <= 0xCF and m not in (0xC4, 0xC8, 0xCC):
            h, w = struct.unpack('>HH', b[i + 5:i + 9])
            return (h, w) if turned else (w, h)
        i += 2 + n
    return None


def docs(s):
    i = s.index('DOCS = [') + len('DOCS = ')
    return json.JSONDecoder().raw_decode(s[i:])[0]


def apply(s):
    room = {}
    for d in docs(s):
        if d['f'] in room or not os.path.isfile(d['u']):
            continue
        wh = size(d['u'])
        if wh and wh[0] / wh[1] > 1.0:
            room[d['f']] = round(wh[0] / wh[1], 2)
    line = '    const DOC_ROOM = ' + json.dumps(room, separators=(',', ':'), sort_keys=True) + ';   // ENGINE-FIXES-27DEC: width / height, built by tools/engine_fixes_27dec.py\n'
    s = ROOM.sub('', s)
    for old, new in ((ZOOM_OLD, ZOOM_NEW), (OV_OLD, OV_NEW), (IMG_OLD, IMG_NEW)):
        if new not in s:
            if s.count(old) != 1:
                sys.exit('engine_fixes_27dec: expected one place for: ' + old[:60])
            s = s.replace(old, new)
    if s.count(FN) != 1:
        sys.exit('engine_fixes_27dec: docHeroHtml not found')
    return s.replace(FN, line + FN)


def swap(s, old, new):
    return s if new in s else s.replace(old, new)


def main():
    jobs = [('storymap.html', apply)]
    jobs += [('discoveries.html', lambda s: swap(s, SRC, SRC_NEW))]
    jobs += [(f, lambda s: swap(s, STEP, STEP_NEW)) for f in sorted(glob.glob('*.js'))]
    jobs += [(f, lambda s: swap(s, DEPTH_OLD, DEPTH_NEW)) for f in sorted(glob.glob('wheel*.html'))]
    changed = []
    for f, fn in jobs:
        s = open(f, encoding='utf-8', newline='').read(); t = fn(s)
        if t != s:
            changed.append(f)
            if '--check' not in sys.argv:
                open(f, 'w', encoding='utf-8', newline='').write(t)
    if '--check' in sys.argv:
        sys.exit(1 if changed else 0)
    print('updated', len(changed), ' '.join(changed))


if __name__ == '__main__':
    main()

"""Rebuild the two viewer trial pages from today's real pages, with every viewer change still on trial.

Round 2 of the page-by-page QC fixes (3 Dec 2026), claude/page-qc-fix-list-4dec.md items 5 to 10.
    python3 -I tools/viewer_trials.py
It reads the current trial pages first (for the headings, top lines and guessed years that tools/doc_headings.py
worked out from the master sheet), then:
  1. copies wheel.html -> wheel-trial-order.html and storymap.html -> storymap-trial-order.html, so the trials carry
     every change made to the real pages since (Round 1 included);
  2. puts each picture's heading (hh), top line (hk) and guessed year (gy) back, matched by person and file name on the
     Wheel and by file name and position on the StoryMap (stops if the pictures don't line up);
  3. runs tools/doc_order.py and tools/viewer_taps.py, and the viewer half of tools/doc_headings.py;
  4. Round 2 changes (H10.1, H10.3, H10.7): on a phone the viewer's top is three rows (Back and the count; the
     type · year · place line; the heading, up to two lines); the People button shows its word ("People 3");
     "Open original image" is gone (Zoom in shows the full scan).
Going live later: the same steps run on the real pages (tools/doc_headings.py with the sheet in place of step 2).
"""
import json, subprocess, sys, shutil

def rd(p): return open(p, encoding='utf-8').read()
def wr(p, s): open(p, 'w', encoding='utf-8').write(s)

def wheel_items(s):
    out = {}
    i = s.find('const ANCESTORS = '); a = s.find('{', i); obj, _ = json.JSONDecoder().raw_decode(s, a)
    for k, p in obj.items():
        if isinstance(p, dict):
            for n, im in enumerate(p.get('images', []) or []):
                out[('A', k, n, im.get('f') or str(im.get('url', '')).split('/')[-1])] = im
    i = s.find('const SRC = '); a = s.find('{', i); obj, _ = json.JSONDecoder().raw_decode(s, a)
    for k, im in obj.items(): out[('S', k, 0, im.get('f', ''))] = im
    return out

def sm_items(s):
    i = s.find('const DOCS = '); a = s.find('[', i); arr, _ = json.JSONDecoder().raw_decode(s, a); return arr

KEEP = ('hh', 'hk', 'gy')
old_w = wheel_items(rd('wheel-trial-order.html'))
old_s = sm_items(rd('storymap-trial-order.html'))

# ---- Wheel ----
s = rd('wheel.html')
i = s.find('const ANCESTORS = '); a = s.find('{', i); obj, end = json.JSONDecoder().raw_decode(s, a)
moved = 0
for k, p in obj.items():
    if not isinstance(p, dict): continue
    for n, im in enumerate(p.get('images', []) or []):
        key = ('A', k, n, im.get('f') or str(im.get('url', '')).split('/')[-1])
        assert key in old_w, f'Wheel picture not in the old trial: {key}'
        for f in KEEP:
            if f in old_w[key]: im[f] = old_w[key][f]; moved += 1
s = s[:a] + json.dumps(obj, ensure_ascii=False) + s[end:]
i = s.find('const SRC = '); a = s.find('{', i); obj, end = json.JSONDecoder().raw_decode(s, a)
for k, im in obj.items():
    key = ('S', k, 0, im.get('f', ''))
    assert key in old_w, f'Wheel source not in the old trial: {key}'
    for f in KEEP:
        if f in old_w[key]: im[f] = old_w[key][f]; moved += 1
s = s[:a] + json.dumps(obj, ensure_ascii=False) + s[end:]
wr('wheel-trial-order.html', s)

# ---- StoryMap ----
s = rd('storymap.html')
i = s.find('const DOCS = '); a = s.find('[', i); arr, end = json.JSONDecoder().raw_decode(s, a)
assert len(arr) == len(old_s), 'StoryMap: picture count changed since the trial'
for d, o in zip(arr, old_s):
    assert d.get('f') == o.get('f'), f'StoryMap pictures out of line: {d.get("f")} / {o.get("f")}'
    for f in KEEP:
        if f in o: d[f] = o[f]; moved += 1
s = s[:a] + json.dumps(arr, ensure_ascii=False) + s[end:]
wr('storymap-trial-order.html', s)
print('headings, top lines and guessed years carried over:', moved)

# ---- the tools already on trial ----
for tool in ('tools/doc_order.py', 'tools/viewer_taps.py'):
    r = subprocess.run([sys.executable, '-I', tool, 'storymap-trial-order.html', 'wheel-trial-order.html'], capture_output=True, text=True)
    print(tool, r.stdout.strip().replace('\n', '; '), r.stderr.strip()); assert r.returncode == 0

HK = '((h) => h.split(\' · \').map((x) => \'<span style="display:inline-block">\' + x.replace(/[&<>]/g, (c) => ({ \'&\': \'&amp;\', \'<\': \'&lt;\', \'>\': \'&gt;\' }[c])) + \'</span>\').join(\' · \'))'
def one(s, a, b, label):
    if b in s: return s
    assert s.count(a) == 1, f'{label}: target found {s.count(a)} times'
    return s.replace(a, b)

# viewer half of tools/doc_headings.py (same replacements)
t = rd('storymap-trial-order.html')
t = one(t, "document.getElementById('lightbox-meta').textContent = `${d.k}",
        "document.getElementById('lightbox-meta')[d.hk ? 'innerHTML' : 'textContent'] = d.hk ? %s(d.hk) + (d.sh ? ' · Shared by family' : '') : `${d.k}" % HK, 'storymap meta line')
t = one(t, "document.getElementById('lightbox-title').textContent = d.t;", "document.getElementById('lightbox-title').textContent = d.hh || d.t;", 'storymap title')
t = t.replace("return Number.isFinite(y) ? y : 99999; };", "return Number.isFinite(y) ? y : (d && d.gy) || 99999; };")
wr('storymap-trial-order.html', t)
t = rd('wheel-trial-order.html')
t = one(t, "document.getElementById('lb-title').textContent = item.title;", "document.getElementById('lb-title').textContent = item.hh || item.title;", 'wheel title')
t = one(t, "document.getElementById('lb-type').textContent = (item.type || 'Archival Record')",
        "document.getElementById('lb-type')[item.hk ? 'innerHTML' : 'textContent'] = item.hk ? %s(item.hk) + (item.shared ? ' · Shared by family' : '') : (item.type || 'Archival Record')" % HK, 'wheel type line')
t = t.replace("const yr = (im) => { const y = parseInt(im.year, 10); return Number.isFinite(y) ? y : 99999; };",
              "const yr = (im) => { const y = parseInt(im.year, 10); return Number.isFinite(y) ? y : im.gy || 99999; };")
wr('wheel-trial-order.html', t)

# ---- Round 2 changes ----
W_CSS = '''<style id="viewer-round2-css">
  /* Page QC 3 Dec 2026 (H10.3): no "Open original image": it opened or downloaded the bare file and stranded the
     visitor; Zoom in shows the full scan. The link stays in the page for the code, hidden. */
  #lb-open-raw { display: none !important; }
  /* H10.1: on a phone the top is three rows: Back and the count; the type · year · place line; the heading
     (two lines, longer scrolls). Nothing runs under the count. */
  @media (max-width: 640px) {
    #lightbox-modal > div > div:first-child { flex-wrap: wrap !important; row-gap: 6px; align-items: center !important; }
    #lightbox-modal > div > div:first-child > div:first-child { display: contents; }
    #lb-close { order: 1 !important; margin-right: 0 !important; }
    #lb-counter { order: 2 !important; margin-left: auto !important; }
    #lb-type { order: 3; flex: 0 0 100%; max-width: 100%; white-space: normal; border: 0 !important; background: none !important; padding: 0 !important; line-height: 1.5; min-height: 3em; }   /* room for two lines, so the heading never moves */
    #lb-title { order: 4; flex: 0 0 100%; white-space: normal !important; text-overflow: clip !important; overflow-y: auto !important; height: 2.6em; line-height: 1.3; font-size: 15px !important; }
  }
</style>
'''
S_CSS = '''<style id="viewer-round2-css">
  /* Page QC 3 Dec 2026 (H10.1): on a phone the viewer's top is three rows: Back and the count; the type · year ·
     place line; the heading (two lines, longer scrolls). Nothing runs under the count. */
  @media (max-width: 640px) {
    #photo-lightbox > div > div:first-child { flex-wrap: wrap !important; row-gap: 6px; }
    #photo-lightbox > div > div:first-child > div:first-child { order: 3; flex: 0 0 100% !important; }
    #lightbox-close-btn { order: 1 !important; margin-right: 0 !important; }
    #lightbox-nav { order: 2 !important; margin-left: auto !important; }
    #lightbox-meta { min-height: 3em; line-height: 1.5; margin-bottom: 2px !important; }   /* room for two lines, so the heading never moves */
    #lightbox-title { -webkit-line-clamp: unset !important; display: block !important; overflow-y: auto !important; }
  }
</style>
'''
for p, css in (('wheel-trial-order.html', W_CSS), ('storymap-trial-order.html', S_CSS)):
    t = rd(p)
    if 'id="viewer-round2-css"' not in t:
        assert t.count('</head>') == 1; t = t.replace('</head>', css + '</head>')
    # H10.7: the People button shows its word
    n = t.count("ppl: ' ' + ppl.length")
    assert n == 1 or "ppl: ' People ' + ppl.length" in t, f'{p}: People label target found {n} times'
    t = t.replace("ppl: ' ' + ppl.length", "ppl: ' People ' + ppl.length")
    wr(p, t); print('round 2 changes:', p)
print('done')

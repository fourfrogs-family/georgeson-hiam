#!/usr/bin/env python3
"""Finds as a family discovery room (Council Finds review, 14 Dec 2026).

Same file in every archive (georgeson-hiam, harris-ledford-archive, mustermann-vandersample). Idempotent.
Run AFTER tools/finds_nav_13dec.py and tools/album_records_13dec.py (it needs album-records-data.js).

  python3 tools/finds_room_14dec.py           # apply
  python3 tools/finds_room_14dec.py --check   # exit 1 if discoveries.html or a preview picture would change

What it does to discoveries.html:
  1. The Finds row becomes one collection: All | Photographs | Records | Stories | Newspapers.
     "Graphs and charts" leaves the row and goes to Explore & Play (it still opens with ?view=numbers).
  2. The front of Finds (view "cards") is rebuilt between <!-- FINDS-ROOM-14DEC --> markers:
     a search over every photograph, record, story and clipping on this archive, one featured find,
     the collection as real items (the item itself is the link), a surprise drawer ("Another surprise",
     no counter, no countdown) and, last, a small Explore & Play row.
     Migration maps are not here: they live on the Map of moves.
  3. Photographs and records open in the one shared picture viewer (openViewer); a story opens its book;
     a clipping opens the Newspapers view on that clipping, which keeps its zoom, transcript and highlight tools.
     Nothing opens a new tab. Back returns to the same search, the same place and the same item.

Privacy: the room shows only what the page already publishes (album-records-data.js, discoveries-data.js,
papers-data.js, all privacy-filtered by their own builders) and follows the branch pills like every other
Finds view. A branch filter is a browsing choice, not a privacy boundary. Pictures named in
tools/finds_room_site.json "hold" never appear in the room (feature, collection or surprise).
No counts anywhere in the room.

Preview pictures for clippings and story pictures go next to the album's (<img_dir>/thumbs/, 360 px, made once).
"""
import json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CHECK = '--check' in sys.argv
PAGE = os.path.join(ROOT, 'discoveries.html')
SITE = os.path.join(ROOT, 'tools', 'finds_room_site.json')


def rd(p):
    with open(p, encoding='utf-8') as f:
        return f.read()


def load_js_data(path, names):
    """Read window.X = [...] arrays from a generated data file (plain JSON inside)."""
    out = {}
    if not os.path.exists(path):
        return out
    txt = rd(path)
    for n in names:
        m = re.search(r'window\.' + n + r'\s*=\s*', txt)
        if not m:
            continue
        dec = json.JSONDecoder()
        try:
            val, _ = dec.raw_decode(txt[m.end():])
            out[n] = val
        except ValueError:
            pass
    return out


site = json.loads(rd(SITE)) if os.path.exists(SITE) else {}
HOLD = set(site.get('hold', []))

# ---------------- preview pictures ----------------
ar = load_js_data(os.path.join(ROOT, 'album-records-data.js'), ['FF_ALBUM', 'FF_RECORDS'])
if 'FF_ALBUM' not in ar:
    sys.exit('finds_room_14dec: album-records-data.js is missing. Run tools/album_records_13dec.py first.')
pp = load_js_data(os.path.join(ROOT, 'papers-data.js'), ['DISCOVERY_PAPERS'])
ds = load_js_data(os.path.join(ROOT, 'discoveries-data.js'), ['DISCOVERY_STORIES'])
papers = pp.get('DISCOVERY_PAPERS', [])
stories = ds.get('DISCOVERY_STORIES', [])


def thumb_for(full):
    """<dir of full>/thumbs/<name>; an existing album thumb wins, otherwise <stem>.jpg."""
    full = full.lstrip('./') if full.startswith('./') else full
    d, b = os.path.split(full)
    same = os.path.join(d, 'thumbs', b)
    if os.path.exists(os.path.join(ROOT, same)):
        return same
    return os.path.join(d, 'thumbs', os.path.splitext(b)[0] + '.jpg')


need, changed = {}, []
for x in papers:
    if x.get('img'):
        need[x['img']] = thumb_for(x['img'])
for s in stories:
    for f in s.get('f') or []:
        if f.get('f'):
            need[f['f']] = thumb_for(f['f'])
for full, th in sorted(need.items()):
    src_p, th_p = os.path.join(ROOT, full.lstrip('./')), os.path.join(ROOT, th)
    if os.path.exists(th_p) or not os.path.exists(src_p):
        continue
    changed.append(th)
    if CHECK:
        continue
    from PIL import Image, ImageOps
    os.makedirs(os.path.dirname(th_p), exist_ok=True)
    with Image.open(src_p) as im:
        im = ImageOps.exif_transpose(im)
        im.thumbnail((360, 360))
        if im.mode not in ('RGB', 'L'):
            bg = Image.new('RGB', im.size, (255, 255, 255))
            bg.paste(im.convert('RGBA'), mask=im.convert('RGBA').split()[-1])
            im = bg
        im.convert('RGB').save(th_p, 'JPEG', quality=72)
THUMBS = {k: v for k, v in need.items() if os.path.exists(os.path.join(ROOT, v)) or v in changed}
HAS_CARDS = os.path.exists(os.path.join(ROOT, 'cards.html'))
HAS_ACROSS = os.path.exists(os.path.join(ROOT, 'across.html'))
HAS_MYST = os.path.exists(os.path.join(ROOT, 'mysteries.html'))
# Family Mysteries keeps a seat on the Finds front (Halley 14 Dec 6:22 pm PT: "family mysteries needs a place on the finds page").
# data-finds="mysteries" is what finds_nav_13dec.py section 4d looks for, so it does not add its old card.
MYST = ('  <a class="fr-myst" href="mysteries.html" data-finds="mysteries"><svg viewBox="0 0 40 40" aria-hidden="true"><circle cx="17" cy="17" r="10" fill="none" stroke="#6B4E9B" stroke-width="3.5"/>'
        '<path d="M25 25l9 9" stroke="#6B4E9B" stroke-width="4" stroke-linecap="round"/><text x="17" y="22" text-anchor="middle" font-family="Georgia,serif" font-size="14" font-weight="700" fill="#2A7F86">?</text></svg>'
        '<span><b>Family Mysteries</b><small>Questions the family is still working on. You might know the answer.</small></span><span class="go">Open the Mysteries &rarr;</span></a>\n') if HAS_MYST else ''

# ---------------- page ----------------
page0 = rd(PAGE)
page = page0

# 1. the Finds row: one collection
TABS = ('<span class="dseg" id="switch" role="group" aria-label="Discoveries collection">\n'
        '  <a href="discoveries.html" data-view="cards" class="site-tab">All<span class="ff-lg">&nbsp;finds</span></a>\n'
        '  <a href="discoveries.html?view=album" data-view="album" class="site-tab"><span class="ff-lg">Photographs</span><span class="ff-sm">Photos</span></a>\n'
        '  <a href="discoveries.html?view=records" data-view="records" class="site-tab">Records</a>\n'
        '  <a href="discoveries.html?view=stories" data-view="stories" class="site-tab">Stories</a>\n'
        '  <a href="discoveries.html?view=papers" data-view="papers" class="site-tab"><span class="ff-lg">Newspapers</span><span class="ff-sm">News</span></a>\n'
        '</span></div>')
page, n = re.subn(r'<span class="dseg" id="switch"[^>]*>.*?</span></div>', lambda m: TABS, page, count=1, flags=re.S)
if not n:
    sys.exit('finds_room_14dec: the Finds row (#switch) was not found')

# 2. the front of Finds
cards_main = ['  <section class="fr-play" aria-labelledby="fr-play-h"><h2 class="fr-h" id="fr-play-h">Explore &amp; Play</h2><ul class="fr-play-l">',
              '    <li><a href="discoveries.html?view=numbers" data-view="numbers"><svg viewBox="0 0 40 40" aria-hidden="true"><rect x="5" y="20" width="7" height="14" rx="2" fill="#3B5B8C"/><rect x="16" y="12" width="7" height="22" rx="2" fill="#7A3E5C"/><rect x="27" y="6" width="7" height="28" rx="2" fill="#2E5E4E"/></svg><b>Graphs and charts</b><small>Compare lives, first names, the family’s year</small></a></li>']
if HAS_CARDS:
    cards_main.append('    <li><a href="cards.html"><svg viewBox="0 0 40 40" aria-hidden="true"><rect x="6" y="8" width="18" height="25" rx="3" fill="#8C5A2B" transform="rotate(-8 15 20)"/><rect x="16" y="7" width="18" height="25" rx="3" fill="#3B5B8C" transform="rotate(7 25 20)"/></svg><b>Family trading cards</b><small>The branches as a binder of cards</small></a></li>')
if HAS_ACROSS:
    cards_main.append('    <li><a href="across.html"><svg viewBox="0 0 40 40" aria-hidden="true"><path d="M4 28c6 3 12 3 16 0s10-3 16 0" fill="none" stroke="#3B5B8C" stroke-width="2.4" stroke-linecap="round"/><path d="M12 24h16l-3 5H15z" fill="#4a4250"/><path d="M20 8v15M20 9l8 11h-8" fill="none" stroke="#4a4250" stroke-width="2"/></svg>' + ('<b>Across the ocean</b><small>Who sailed, and what came next</small>' if os.path.exists(os.path.join(ROOT, 'tools', 'across_accounts.json')) else '<b>Boat race</b><small>Every ocean crossing, setting sail</small>') + '</a></li>')
cards_main.append('    <li><a href="discoveries.html?view=subway" data-view="subway"><svg viewBox="0 0 40 40" aria-hidden="true"><path d="M4 12h14l6 8h12M4 28h14l6-8" fill="none" stroke="#2E5E4E" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/><circle cx="24" cy="20" r="3.5" fill="#fff" stroke="#2a1a2c" stroke-width="2"/></svg><b>Subway map</b><small>Every family line as a train line</small></a></li>')
cards_main.append('  </ul></section>')
ROOM = ('<main id="view-cards">\n<!-- FINDS-ROOM-14DEC: built by tools/finds_room_14dec.py (Council Finds review, 14 Dec 2026). Do not edit by hand. -->\n'
        '  <h1 class="sronly">Discoveries</h1>\n'
        '  <div class="fr-top">\n'
        '    <span class="fr-q" role="search"><label for="fr-q">Search the finds</label><span class="fr-wrap">'
        '<svg class="fr-mag" viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"><circle cx="11" cy="11" r="6.5"/><path d="m16 16 4.5 4.5"/></svg>'
        '<input type="search" id="fr-q" autocomplete="off" placeholder="Name, place or year" aria-describedby="fr-scope">'
        '<button type="button" id="fr-qx" aria-label="Clear the search" hidden>&times;</button></span></span>\n'
        '    <p class="fr-scope" id="fr-scope" aria-live="polite"></p>\n'
        '  </div>\n'
        '  <section class="fr-col" aria-labelledby="fr-col-h"><h2 class="fr-h" id="fr-col-h">From the family collection</h2>\n'
        '    <ul class="fr-grid" id="fr-grid"></ul>\n'
        '    <p class="fr-none" id="fr-none" hidden></p>\n'
        '    <button type="button" class="fr-more" id="fr-more" hidden>Show more finds</button>\n'
        '  </section>\n' + MYST +
        '  <section class="fr-sur" id="fr-sur" aria-labelledby="fr-sur-h"><h2 class="fr-h" id="fr-sur-h">A surprising find</h2>\n'
        '    <div class="fr-sur-box" id="fr-sur-box" aria-live="polite"></div>\n'
        '    <button type="button" class="fr-sur-next" id="fr-sur-next">Another surprise</button>\n'
        '  </section>\n' + '\n'.join(cards_main) + '\n'
        '<!-- /FINDS-ROOM-14DEC -->\n</main>')
page, n = re.subn(r'<main id="view-cards">.*?</main>', lambda m: ROOM, page, count=1, flags=re.S)
if not n:
    sys.exit('finds_room_14dec: <main id="view-cards"> was not found')

# 3. styles
CSS = r'''<style id="finds-room-14dec">
/* Finds as a family discovery room (Council Finds review, 14 Dec 2026). tools/finds_room_14dec.py */
#view-cards { max-width:1180px; margin:0 auto; padding:12px 24px 40px; }
#view-cards .fr-h { margin:0 0 8px; font:600 15px/1.2 Inter,sans-serif; letter-spacing:.1em; text-transform:uppercase; color:var(--muted); }
.fr-top { display:flex; flex-wrap:wrap; align-items:center; gap:6px 16px; margin:0 0 12px; }
.fr-q { display:flex; align-items:center; gap:10px; flex:0 1 460px; min-width:0; position:relative; }
.fr-q label { font:600 15px/1.2 Inter,sans-serif; white-space:nowrap; }
.fr-q input { flex:1 1 auto; min-width:0; min-height:44px; box-sizing:border-box; padding:8px 40px 8px 38px; border:1.5px solid #cfc4b4; border-radius:999px; background:#fff; font:16px/1.3 Inter,sans-serif; color:var(--ink); }
.fr-q input:focus-visible { outline:3px solid var(--ink); outline-offset:2px; }
.fr-q input::-webkit-search-cancel-button { display:none; }
.fr-q input:placeholder-shown { padding-right:12px; }
.fr-q .fr-wrap { position:relative; flex:1 1 auto; min-width:0; display:flex; }
.fr-q .fr-mag { position:absolute; left:12px; top:50%; transform:translateY(-50%); width:18px; height:18px; color:var(--muted); pointer-events:none; }
.fr-q #fr-qx { position:absolute; right:2px; top:50%; transform:translateY(-50%); width:44px; height:44px; border:0; background:none; font-size:22px; color:var(--muted); cursor:pointer; border-radius:999px; }
.fr-scope { margin:0; font:15px/1.4 Inter,sans-serif; color:var(--muted); }
.fr-scope button { min-height:44px; padding:0 4px; border:0; background:none; font:600 15px Inter,sans-serif; color:var(--ink); text-decoration:underline; cursor:pointer; }
.fr-grid { list-style:none; margin:0; padding:0; display:grid; grid-template-columns:repeat(auto-fill, minmax(168px, 1fr)); gap:14px; }
.fr-it { display:flex; flex-direction:column; width:100%; height:100%; padding:0; border:1px solid var(--hair); border-radius:12px; background:#fff; text-align:left; cursor:pointer; overflow:hidden; color:var(--ink); font:inherit; }
.fr-it:hover { border-color:#b9ab95; }
.fr-it:focus-visible { outline:3px solid var(--ink); outline-offset:2px; }
.fr-th { display:block; aspect-ratio:4/3; background:#efe8da; overflow:hidden; position:relative; }
.fr-th img { width:100%; height:100%; object-fit:cover; display:block; }
/* a story with no picture: its first words on a page (Design Bible 04 §7a F7). The words size to the frame, so they never get cut. */
.fr-th.page { display:flex; align-items:center; padding:10px 14px; box-sizing:border-box; background:#fbf7ee; border-top:5px solid var(--c, #4a4250); color:#3a2f3c; container-type:size; }
.fr-th.page q { quotes:'“' '”'; font:italic 400 clamp(15px, 13cqh, 17px)/1.3 'Playfair Display',Georgia,serif; display:-webkit-box; -webkit-line-clamp:5; -webkit-box-orient:vertical; overflow:hidden; }
.fr-feat .fr-th.page q { font-size:clamp(15px, 8cqh, 22px); -webkit-line-clamp:7; }
.fr-th.paper { display:flex; flex-direction:column; justify-content:center; padding:10px 12px; box-sizing:border-box; background:#efe6d2; color:#2a1a2c; font:700 15px/1.15 'Playfair Display',Georgia,serif; text-align:center; }
.fr-th.paper small { display:block; margin-bottom:6px; padding-bottom:4px; border-bottom:2px solid rgba(42,26,44,.6); font:600 15px/1.2 Inter,sans-serif; letter-spacing:.08em; text-transform:uppercase; }
.fr-tx { display:flex; flex-direction:column; gap:3px; padding:8px 10px 10px; }
.fr-k { display:flex; flex-wrap:wrap; align-items:center; gap:2px 6px; font:600 15px/1.2 Inter,sans-serif; letter-spacing:.04em; text-transform:uppercase; color:var(--muted); }
.fr-k i { width:8px; height:8px; border-radius:50%; background:var(--c, #4a4250); flex:none; }
.fr-t { font:600 15px/1.3 Inter,sans-serif; display:-webkit-box; -webkit-line-clamp:3; -webkit-box-orient:vertical; overflow:hidden; }
.fr-grid > li.fr-feat { grid-column:span 2; grid-row:span 2; }
.fr-feat .fr-it { flex-direction:column; }
.fr-feat .fr-th { aspect-ratio:auto; flex:1 1 auto; min-height:190px; }
.fr-feat .fr-th img { position:absolute; inset:0; object-position:center top; }
.fr-feat .fr-tx { padding:12px 14px 14px; gap:5px; }
.fr-feat .fr-t { font:700 22px/1.2 'Playfair Display',Georgia,serif; -webkit-line-clamp:2; }
.fr-feat .fr-d { font:15px/1.45 Inter,sans-serif; color:#3a2f3c; display:-webkit-box; -webkit-line-clamp:2; -webkit-box-orient:vertical; overflow:hidden; }
.fr-more { display:block; margin:14px auto 0; min-height:44px; padding:0 22px; border:1.5px solid var(--ink); border-radius:999px; background:#fff; font:600 15px Inter,sans-serif; color:var(--ink); cursor:pointer; }
.fr-none { margin:6px 0 0; font:15px/1.5 Inter,sans-serif; }
.fr-myst { display:flex; align-items:center; gap:12px; margin:22px 0 0; min-height:56px; padding:8px 16px; border:1px solid var(--hair); border-radius:12px; background:#fff; color:var(--ink); text-decoration:none; }
.fr-myst svg { width:40px; height:40px; flex:none; }
.fr-myst > span:not(.go) { display:flex; flex-direction:column; flex:1 1 auto; }
.fr-myst b { font:600 16px/1.25 Inter,sans-serif; } .fr-myst small { font:15px/1.35 Inter,sans-serif; color:var(--muted); }
.fr-myst .go { font:600 15px Inter,sans-serif; white-space:nowrap; }
.fr-myst:focus-visible { outline:3px solid var(--ink); outline-offset:2px; }
@media (max-width: 640px) { .fr-myst { flex-wrap:wrap; } .fr-myst .go { flex-basis:100%; padding-left:52px; white-space:normal; } }
.fr-sur { margin:16px 0 0; padding:14px 16px; border-radius:14px; background:#2a1a2c; color:#f8f5ee; display:grid; grid-template-columns:1fr auto; align-items:center; gap:4px 16px; }
.fr-sur .fr-h { grid-column:1 / -1; color:#d9cfe0; }
.fr-sur-box { min-height:48px; display:flex; align-items:center; gap:14px; font:17px/1.45 Inter,sans-serif; }
.fr-sur-box img { width:72px; height:54px; object-fit:cover; border-radius:6px; flex:none; }
.fr-sur-box b { font:700 20px/1 'Playfair Display',Georgia,serif; color:#E0A33A; margin-right:4px; }
.fr-sur-box a, .fr-sur-box button.fr-look { color:#fff; text-decoration:underline; text-underline-offset:3px; }
.fr-sur-box button.fr-look { min-height:44px; padding:0 2px; border:0; background:none; font:600 16px Inter,sans-serif; cursor:pointer; }
.fr-sur-next { min-height:44px; padding:0 18px; border:1.5px solid #f8f5ee; border-radius:999px; background:none; color:#fff; font:600 15px Inter,sans-serif; cursor:pointer; white-space:nowrap; }
.fr-sur a:focus-visible, .fr-sur button:focus-visible { outline:3px solid #E0A33A; outline-offset:2px; }
.fr-play { margin:26px 0 0; }
.fr-play-l { list-style:none; margin:0; padding:0; display:grid; grid-template-columns:repeat(auto-fill, minmax(min(230px, 100%), 1fr)); gap:10px; }
.fr-play-l a { display:grid; grid-template-columns:40px 1fr; grid-template-rows:auto auto; column-gap:10px; align-items:center; min-height:56px; padding:8px 12px; border:1px solid var(--hair); border-radius:12px; background:#fff; text-decoration:none; color:var(--ink); }
.fr-play-l a:focus-visible { outline:3px solid var(--ink); outline-offset:2px; }
.fr-play-l svg { grid-row:1 / 3; width:40px; height:40px; }
.fr-play-l b { font:600 15px/1.2 Inter,sans-serif; }
.fr-play-l small { font:15px/1.3 Inter,sans-serif; color:var(--muted); }
@media (max-width: 899px) { #view-cards { padding:10px 16px 32px; } }
@media (max-width: 640px) {
  .fr-q { flex:1 1 100%; } .fr-q label { position:absolute; width:1px; height:1px; overflow:hidden; clip:rect(0 0 0 0); }
  .fr-grid { grid-template-columns:repeat(2, minmax(0, 1fr)); gap:10px; }
  .fr-t { font-size:15px; } .fr-k { font-size:15px; letter-spacing:.02em; }
  .fr-feat .fr-t { font-size:19px; } .fr-feat .fr-th { flex:none; min-height:0; aspect-ratio:16/10; }
  .fr-sur { grid-template-columns:1fr; } .fr-sur-next { justify-self:start; }
  .fr-sur-box { font-size:16px; }
}
html.ff-big .fr-grid { grid-template-columns:repeat(auto-fill, minmax(200px, 1fr)); }
@media (max-width: 640px) { html.ff-big .fr-grid { grid-template-columns:repeat(2, minmax(0, 1fr)); } }
@media (prefers-reduced-motion: reduce) { .fr-it { transition:none; } }
</style>
'''
page = re.sub(r'<style id="finds-room-14dec">.*?</style>\n', '', page, flags=re.S)
page = page.replace('</head>', CSS + '</head>', 1)

# 4. script, inside the page's own script (it needs openViewer, go, state and the branch helpers)
CFG = {'thumbs': THUMBS, 'hold': sorted(HOLD)}
JS = r'''  /* <!-- FINDS-ROOM-14DEC --> */
  /* ---- Finds as a family discovery room (Council Finds review, 14 Dec 2026; tools/finds_room_14dec.py) ----
     discover an item -> examine it -> follow its connections. No counts, no countdown. */
  var FR_CFG = __CFG__;
  var fr = { q: '', shown: 0, list: [], feat: null, sur: [], si: -1, back: null };
  var FR_PAGE = 12;
  function frHeld(f) { return !!f && FR_CFG.hold.indexOf(String(f).replace(/^.*\//, '')) >= 0; }
  function frThumb(f) { return f ? FR_CFG.thumbs[f] || null : null; }
  function frNorm(t) { return String(t || '').toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g, ''); }
  function frItems() {
    var out = [], S = window.DISCOVERY_STORIES || [], PP = window.DISCOVERY_PAPERS || [];
    ALBUM.forEach(function (x, i) { if (arSeen(x) && !frHeld(x.f)) out.push({ kind: 'photo', i: i, x: x, b: x.bs.filter(has)[0] || x.bs[0], t: x.t, y: x.y, th: x.th, k: 'Photograph', s: [x.t, x.c, x.pl, x.yl].concat(arPeople(x).map(function (q) { return q[0]; })).join(' ') }); });
    RECORDS.forEach(function (x, i) { if (arSeen(x) && !frHeld(x.f)) out.push({ kind: 'record', i: i, x: x, b: x.bs.filter(has)[0] || x.bs[0], t: x.t, y: x.y, th: x.th, k: x.k || 'Record', s: [x.t, x.c, x.pl, x.yl, x.k].concat(arPeople(x).map(function (q) { return q[0]; })).join(' ') }); });
    S.forEach(function (x, i) { if (!storySeen(x)) return; var pic = (x.f || []).filter(function (f) { return !frHeld(f.f) && frThumb(f.f); })[0];
      var names = (x.who || []).map(function (id) { var p = PEOPLE.find(function (z) { return z.id === id; }); return p ? p.n : ''; });
      out.push({ kind: 'story', i: i, x: x, b: x.b, t: x.t, y: x.y, th: pic ? frThumb(pic.f) : null, k: 'Story', d: x.d, s: [x.t, x.d, x.pl, x.y].concat(names).join(' ') }); });
    PP.forEach(function (x, i) { var bs = x.bs || (x.b ? [x.b] : []); if (!bs.some(has) || !matchesPerson((x.who || []).map(function (q) { return Array.isArray(q) ? q[1] : q; })) || frHeld(x.img)) return;
      out.push({ kind: 'paper', i: i, x: x, b: bs.filter(has)[0] || bs[0], t: x.head, y: x.y, th: x.img ? frThumb(x.img) : null, k: 'Newspaper', d: x.cap || x.deck, mast: x.mast,
        s: [x.head, x.cap, x.deck, x.mast, x.cite, x.y].concat((x.who || []).map(function (w) { return Array.isArray(w) ? w[0] : ((PEOPLE.find(function (z) { return z.id === w; }) || {}).n || ''); }), x.body || []).join(' ') }); });
    out.forEach(function (o) { o.s = frNorm(o.s); o.key = o.kind + ':' + o.i; });
    return out;
  }
  /* one featured find a day: a story with a picture, else a clipping with a picture, else a photograph */
  function frFeature(all) {
    var day = Math.floor((Date.now() - new Date().getTimezoneOffset() * 60000) / 864e5);
    /* the featured seat only goes to a picture sharp enough to fill it (Design Bible 04 §7a F6; ff-pictures.js) */
    function big(o) { return !o.th || !window.FFPic || FFPic.big(o.th); }
    var tiers = [all.filter(function (o) { return o.kind === 'story' && o.th && big(o); }), all.filter(function (o) { return o.kind === 'paper' && o.th && big(o); }), all.filter(function (o) { return o.kind === 'photo' && big(o); })];
    for (var t = 0; t < tiers.length; t++) if (tiers[t].length) return tiers[t][day % tiers[t].length];
    return all[0] || null;
  }
  /* the collection, mixed: a photograph, a record, a story, a clipping, then round again (each kind oldest first) */
  function frMix(all, feat) {
    var by = { photo: [], record: [], story: [], paper: [] };
    all.forEach(function (o) { if (o !== feat) by[o.kind].push(o); });
    Object.keys(by).forEach(function (k) { by[k].sort(function (a, b) { return (a.th ? 0 : 1) - (b.th ? 0 : 1) || (a.y || 9999) - (b.y || 9999); }); });
    /* records take turns by kind (census, a certificate, a passenger list...), so the room never opens on a run of one kind */
    var rk = {}, rks = []; by.record.forEach(function (o) { var k = o.x.kind || 'other'; if (!rk[k]) { rk[k] = []; rks.push(k); } rk[k].push(o); });
    by.record = []; for (var r0 = 0; by.record.length < rks.reduce(function (n, k) { return n + rk[k].length; }, 0); r0++) rks.forEach(function (k) { if (rk[k][r0]) by.record.push(rk[k][r0]); });
    var out = [], ks = ['photo', 'record', 'story', 'paper'];
    for (var r = 0; out.length < all.length - (feat ? 1 : 0); r++) ks.forEach(function (k) { if (by[k][r]) out.push(by[k][r]); });
    return out;
  }
  /* a story with no picture shows its first words on a page, never an empty colour block (Design Bible 04 §7a F7) */
  /* the first sentence if it is short enough for the smallest tile; otherwise its opening up to a natural break (a comma, a dash),
     else up to a whole word, then "…". Never long enough for the page's line limit to cut it (06 F-pf-a). */
  var FR_OPEN_MAX = 72;
  function frOpening(o) {
    var d = String(o.d || '').replace(/\s+/g, ' ').trim(); if (!d) return o.t;
    var f = d.split(/(?<=[.!?])\s/)[0]; if (f.length <= FR_OPEN_MAX) return f;
    var head = f.slice(0, FR_OPEN_MAX + 1), cut = Math.max(head.lastIndexOf(', '), head.lastIndexOf('; '), head.lastIndexOf(' – '), head.lastIndexOf(' — '));
    if (cut < 30) cut = head.lastIndexOf(' ');
    return f.slice(0, cut).replace(/[\s,;:–—]+$/, '') + '…';
  }
  /* if a page's words still don't fit (the smallest tile with Bigger text), take words off the end until they do. Never a cut line. */
  function frFitPages() {
    var qs = document.querySelectorAll('#fr-grid .fr-th.page q');
    for (var i = 0; i < qs.length; i++) {
      var q = qs[i], full = q.getAttribute('data-full') || q.textContent;
      q.setAttribute('data-full', full); q.textContent = full;
      var words = full.replace(/…$/, '').split(' ');
      while (q.scrollHeight > q.clientHeight + 1 && words.length > 3) { words.pop(); q.textContent = words.join(' ').replace(/[\s,;:–—]+$/, '') + '…'; }
    }
  }
  /* refit when the tiles change size: a window resize, or Bigger text switched on or off */
  var frFitT = 0; function frRefit() { clearTimeout(frFitT); frFitT = setTimeout(frFitPages, 120); }
  window.addEventListener('resize', frRefit);
  if (window.ResizeObserver) document.addEventListener('DOMContentLoaded', function () { var g = document.getElementById('fr-grid'); if (g) new ResizeObserver(frRefit).observe(g); });
  if (window.MutationObserver) new MutationObserver(frRefit).observe(document.documentElement, { attributes: true, attributeFilter: ['class', 'style'] });
  function frTile(o, feat) {
    var th = o.th ? '<span class="fr-th"><img src="' + esc(o.th) + '" alt="" loading="lazy" decoding="async"></span>'
      : o.kind === 'paper' ? '<span class="fr-th paper" aria-hidden="true"><small>' + esc(o.mast || 'Newspaper') + '</small>' + esc(o.t) + '</span>'
      : '<span class="fr-th page" style="--c:' + col(o.b) + '" aria-hidden="true"><q>' + esc(frOpening(o)) + '</q></span>';
    var yk = o.y ? String(o.kind === 'photo' || o.kind === 'record' ? (o.x.yl || o.y) : o.y) : '';
    return '<li' + (feat ? ' class="fr-feat"' : '') + '><button type="button" class="fr-it" data-fr="' + esc(o.key) + '">' + th +
      '<span class="fr-tx"><span class="fr-k"><i style="--c:' + col(o.b) + '" aria-hidden="true"></i><span>' + esc(o.k) + '</span>' + (yk ? '<span>' + esc(yk) + '</span>' : '') + '</span><span class="fr-t">' + (o.x.maybe ? 'Possibly: ' : '') + esc(o.t) + '</span>' +
      (feat && o.d ? '<span class="fr-d">' + esc(String(o.d).replace(/\s+/g, ' ')) + '</span>' : '') + '</span></button></li>';
  }
  function frScope() {
    var lines = window.FFLines && FFLines.active ? FFLines.active().map(function (k) { return k.split('|')[1]; }) : [];
    var h = isAll() ? (window.FFShare && FFShare.on ? 'Showing ' + esc(FFShare.phrase) : 'Showing every branch') : 'Showing ' + esc(selWhere());
    if (lines.length) h += ' · family lines picked: ' + esc(lines.join(', ')) + ' (the surprises follow them)';
    if (!isAll() && !(window.FFShare && FFShare.on)) h += ' · <button type="button" id="fr-all">Show every branch</button>';
    document.getElementById('fr-scope').innerHTML = h + '.';
  }
  function renderRoom(keep) {
    var all = frItems(), q = frNorm(fr.q).trim(), grid = document.getElementById('fr-grid'), none = document.getElementById('fr-none'), more = document.getElementById('fr-more');
    if (shelf.open >= 0) closeBook(false);   // Back from an open book: the book goes back on the shelf, not over the room
    frScope();
    document.getElementById('fr-qx').hidden = !fr.q;
    if (q) {
      var words = q.split(/\s+/);
      fr.feat = null; fr.list = frMix(all.filter(function (o) { return words.every(function (w) { return o.s.indexOf(w) >= 0; }); }), null);
      document.getElementById('fr-col-h').textContent = fr.list.length ? 'Discoveries for “' + fr.q.trim() + '”' : 'From the family collection';
    } else {
      fr.feat = frFeature(all); fr.list = frMix(all, fr.feat);
      document.getElementById('fr-col-h').textContent = 'From the family collection';
    }
    if (!keep || fr.shown < FR_PAGE) fr.shown = FR_PAGE - (fr.feat ? 4 : 0);
    var vis = fr.list.slice(0, fr.shown);
    grid.innerHTML = (fr.feat ? frTile(fr.feat, true) : '') + vis.map(function (o) { return frTile(o, false); }).join('');
    none.hidden = !!(fr.feat || fr.list.length);
    none.textContent = q ? 'Nothing found for “' + fr.q.trim() + '”. Try a first name, a last name, a town or a year.' : 'No finds' + selIn() + ' yet.';
    more.hidden = fr.list.length <= fr.shown;
    frFitPages();
    if (!keep) { fr.sur = []; fr.si = -1; frSurprise(); }
  }
  function frFind(key) { var all = (fr.feat ? [fr.feat] : []).concat(fr.list); for (var j = 0; j < all.length; j++) if (all[j].key === key) return all[j]; var a = frItems(); for (j = 0; j < a.length; j++) if (a[j].key === key) return a[j]; return null; }
  /* Leaving the room for a story or a clipping: remember the search, how far down and which item, for Back */
  function frRemember(key) { try { history.replaceState({ fr: { q: fr.q, shown: fr.shown, y: window.scrollY, key: key } }, '', url()); } catch (e) {} }
  function frOpen(o, from) {
    if (!o) return;
    if (o.kind === 'photo' || o.kind === 'record') {
      var L = fr.list.filter(function (z) { return z.kind === 'photo' || z.kind === 'record'; });
      if (fr.feat && (fr.feat.kind === 'photo' || fr.feat.kind === 'record')) L.unshift(fr.feat);
      if (L.indexOf(o) < 0) L = [o];
      openViewer(L.map(function (z) { return arView(z.x); }), L.indexOf(o), col(o.b), from); return;
    }
    frRemember(o.key);
    if (o.kind === 'story') { state.book = o.i; go('stories', true); return; }
    state.paper = o.i; go('papers', true);
  }
  /* The surprise drawer: one thing at a time, a fact or an item, and "Another surprise". It never counts. */
  function frSurprise() {
    var box = document.getElementById('fr-sur-box'); if (!box) return;
    if (!fr.sur.length) {
      if (state.factFor !== state.branch || !factList.length) { factList = []; state.factFor = null; renderFact(); }
      var facts = factList.filter(function (f) { return !f.fin; }).map(function (f) { return { fact: f }; });
      var items = shuffled(frItems().filter(function (o) { return o.d && (o.kind === 'story' || o.kind === 'paper'); })).slice(0, facts.length || 20).map(function (o) { return { item: o }; });
      for (var z = 0; z < Math.max(facts.length, items.length); z++) { if (facts[z]) fr.sur.push(facts[z]); if (items[z]) fr.sur.push(items[z]); }
      fr.si = -1;
    }
    document.getElementById('fr-sur').hidden = !fr.sur.length;
    if (!fr.sur.length) return;
    fr.si = (fr.si + 1) % fr.sur.length;
    var s = fr.sur[fr.si];
    if (s.fact) { var f = s.fact; box.innerHTML = '<p><b>' + esc((f.pre ? String(f.pre).trim() + ' ' : '') + (f.year || f.n < 10000 ? f.n : fmt(f.n))) + '</b> ' + f.t + '</p>'; return; }
    var o = s.item, first = String(o.d).replace(/\s+/g, ' ').split(/(?<=[.!?])\s/)[0];
    box.innerHTML = (o.th ? '<img src="' + esc(o.th) + '" alt="">' : '') + '<p>' + esc(first) + ' <button type="button" class="fr-look" data-fr="' + esc(o.key) + '">' + (o.kind === 'story' ? 'Read the story' : 'See the clipping') + '</button></p>';
  }
  function frTabs() {
    var cur = document.querySelector('#switch .site-tab[data-view="' + state.view + '"]');
    if (cur) return;
    var a = document.querySelector('#switch .site-tab[data-view="cards"]');   // Graphs, Subway: they live under All, in Explore & Play
    if (a) { a.classList.add('is-current'); a.setAttribute('aria-current', 'page'); }
  }
  function frUrl(q) { if (state.view === 'cards' && fr.q.trim()) q.push('q=' + encodeURIComponent(fr.q.trim())); }
  function frRead(q) { fr.q = q.get('q') || ''; var inp = document.getElementById('fr-q'); if (inp) inp.value = fr.q; }
  /* Back to the room: the same search, the same number of finds, the same place, focus on the item that was opened */
  function frRestore() {
    var h = history.state && history.state.fr; if (!h || state.view !== 'cards') return;
    fr.q = h.q || ''; document.getElementById('fr-q').value = fr.q; fr.shown = h.shown || fr.shown; renderRoom(true);
    requestAnimationFrame(function () { window.scrollTo(0, h.y || 0); var b = h.key && document.querySelector('.fr-it[data-fr="' + h.key + '"]'); if (b) b.focus({ preventScroll: true }); });
  }
  window.addEventListener('popstate', function () { setTimeout(frRestore, 0); });
  (function () {
    var inp = document.getElementById('fr-q'), t = null; if (!inp) return;
    inp.addEventListener('input', function () { clearTimeout(t); t = setTimeout(function () { fr.q = inp.value; fr.shown = 0; history.replaceState(null, '', url()); renderRoom(true); }, 180); });
    inp.addEventListener('keydown', function (e) { if (e.key === 'Escape' && inp.value) { e.stopPropagation(); inp.value = ''; fr.q = ''; history.replaceState(null, '', url()); renderRoom(true); } });
  })();
  document.addEventListener('click', function (e) {
    var it = e.target.closest('[data-fr]');
    if (it) { e.preventDefault(); frOpen(frFind(it.getAttribute('data-fr')), it); return; }
    if (e.target.closest('#fr-more')) { var first = fr.shown; fr.shown += FR_PAGE; renderRoom(true); var nx = document.querySelectorAll('#fr-grid .fr-it')[first + (fr.feat ? 1 : 0)]; if (nx) nx.focus(); return; }
    if (e.target.closest('#fr-sur-next')) { frSurprise(); return; }
    if (e.target.closest('#fr-qx')) { var i2 = document.getElementById('fr-q'); i2.value = ''; fr.q = ''; history.replaceState(null, '', url()); renderRoom(true); i2.focus(); return; }
    if (e.target.closest('#fr-all')) { state.branch = 'all'; history.replaceState(null, '', url()); renderPills(); renderRoom(); document.getElementById('fr-q').focus(); }
  });
  /* <!-- /FINDS-ROOM-14DEC --> */
'''.replace('__CFG__', json.dumps(CFG, ensure_ascii=False, sort_keys=True))
page = re.sub(r'  /\* <!-- FINDS-ROOM-14DEC --> \*/.*?/\* <!-- /FINDS-ROOM-14DEC --> \*/\n', '', page, flags=re.S)
anchor = '  /* <!-- /ALBUM-RECORDS-13DEC --> */\n'
if anchor not in page:
    sys.exit('finds_room_14dec: the album/records block end marker was not found')
page = page.replace(anchor, anchor + JS, 1)


def patch(old, new):
    global page
    if new in page:
        return
    if old not in page:
        sys.exit('finds_room_14dec: expected text not found: ' + old[:80])
    page = page.replace(old, new, 1)


patch("    renderPills();\n    if (!VIEWS[state.view]) renderFact();\n",
      "    renderPills(); frTabs();\n    if (!VIEWS[state.view]) renderRoom();   // FINDS-ROOM-14DEC: the room (its surprise drawer replaces the fun-fact counter)\n")
patch("arUrl(q); return 'discoveries.html'", "arUrl(q); frUrl(q); return 'discoveries.html'")
patch("    arRead(q);\n", "    arRead(q); frRead(q);\n")
# pills and family lines on the front: refresh the room instead of the old fun-fact card
page = page.replace("if (VIEWS[state.view]) VIEWS[state.view][1](); else renderFact();", "if (VIEWS[state.view]) VIEWS[state.view][1](); else renderRoom();")
# Back from the Bookshelf/Newspapers keeps the room's place; the page's own popstate handler re-renders first
if page.count("history.replaceState({ fr:") != 1:
    sys.exit('finds_room_14dec: room state block not unique')

out = [os.path.relpath(PAGE, ROOT)] if page != page0 else []
out += changed
if CHECK:
    if out:
        print('finds_room_14dec --check: would change ' + ', '.join(out))
        sys.exit(1)
    print('finds_room_14dec --check: up to date')
    sys.exit(0)
if page != page0:
    with open(PAGE, 'w', encoding='utf-8') as f:
        f.write(page)
print('finds_room_14dec: ' + (', '.join(out) if out else 'nothing to change'))

#!/usr/bin/env python3
"""Home as a Living Family Album (Council follow-up + Halley's album direction, 14 Dec 2026).
Same file in all three archives; only tools/home_album_site.json differs.

The Home is one family album with several spreads, all on this one page:
  - each spread is a family moment with a purpose (a photo to help name, a journey, a find, another branch):
    pictures (or a typed record) on the left page, a short story and its own actions on the right page
    (Help name the faces, Look closely, Meet <person>, Follow the journey, Read the story);
  - the visitor turns the pages with Previous / Next (and the arrow keys), or picks a spread from the thumbnails;
    no automatic turning, the page-turn effect is off with reduced motion or the site's Less motion setting;
  - the spread is remembered for the tab (sessionStorage), so Back from the Wheel returns to it;
  - an album cover shows on the first visit only, or when "View album cover" is chosen;
  - on a phone one album page at a time (picture over words), with big Previous / Next;
  - quiet links to the people / journeys / years / collection, a one-line On this day (only when something happened
    today), "Recently found" (up to 3), one line to add something, and the quiet bottom row.
The site header and its menus stay available at all times; nothing on Home has to be paged through to reach them.
No four-card directory, no empty calendar, no full change log, no counts or progress.

Pictures are fail-closed: a picture shows only with a "cleared" {by, date} record in the json; a spread with no
cleared picture and no typed record is left out, and an archive with no spreads opens on the Family Wheel.
Every spread, thumbnail, question and recent item carries data-b (its branch), so branch-share.js hides those of
branches not shared, and the album pages through only what the visitor can see.

Usage: python3 tools/home_album_14dec.py [--check] [--out FILE] [--site JSON]
Idempotent: the block sits between <!-- HOME-ALBUM-14DEC --> markers (it also replaces an old FRONT-DOOR-14DEC
block). Writes share-branches.html from share.html. Re-run after discoveries-data.js changes (story links use the
Bookshelf book number), then tools/header_wheel_13dec.py.
"""
import html
import json
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ARGS = sys.argv[1:]
CHECK = '--check' in ARGS


def arg(name, default=None):
    return ARGS[ARGS.index(name) + 1] if name in ARGS and ARGS.index(name) + 1 < len(ARGS) else default


OUT = arg('--out')
E = lambda t: html.escape(str(t), quote=True)
START, END = '<!-- HOME-ALBUM-14DEC -->', '<!-- /HOME-ALBUM-14DEC -->'
OLD = ('<!-- FRONT-DOOR-14DEC -->', '<!-- /FRONT-DOOR-14DEC -->')


def rd(p):
    with open(os.path.join(ROOT, p), encoding='utf-8') as f:
        return f.read()


SITE = json.loads(rd(arg('--site', 'tools/home_album_site.json')))


def stories():
    js = "global.window={};eval(require('fs').readFileSync(process.argv[1],'utf8'));" \
         "process.stdout.write(JSON.stringify((window.DISCOVERY_STORIES||[]).map(s=>({t:s.t}))))"
    p = os.path.join(ROOT, 'discoveries-data.js')
    if not os.path.exists(p):
        return []
    return json.loads(subprocess.run(['node', '-e', js, p], capture_output=True, text=True, check=True).stdout)


STORIES = stories()


def book(title):
    for i, s in enumerate(STORIES):
        if s['t'] == title:
            return f'discoveries.html?view=stories&book={i}'
    raise SystemExit(f'story not on the Bookshelf any more: {title!r} (update tools/home_album_site.json)')


def exists(p):
    return os.path.exists(os.path.join(ROOT, p.lstrip('./')))


def cleared(item):
    img = item.get('img')
    if not img:
        return False
    if not exists(img):
        raise SystemExit(f'picture not in the archive: {img}')
    c = item.get('cleared') or {}
    return bool(c.get('by') and c.get('date'))


def thumb_of(img):
    name = os.path.basename(img)
    return 'thumbs/' + name if exists('thumbs/' + name) else img


def battr(x):
    return f' data-b="{E(x["b"])}"' if x.get('b') else ''


ICONS = {
    'photo': '<path d="M4 7h3l2-2.5h6L17 7h3v12H4z"/><circle cx="12" cy="13" r="3.5"/>',
    'story': '<path d="M5 3v18M10 3v18M5 3h5M5 21h5M14.5 5.5l4.5-1.2 3.5 14-4.5 1.2z"/><path d="M2 21h20"/>',
    'doc': '<path d="M6 3h8l4 4v14H6z"/><path d="M14 3v4h4M9 12h6M9 16h6"/>',
    'person': '<circle cx="12" cy="8" r="4"/><path d="M4 21c1-4.5 4.5-6.5 8-6.5s7 2 8 6.5"/>',
    'ship': '<path d="M3 16h18l-3 5H6z"/><path d="M12 3v11M12 4l6 8h-6"/>',
}


def icon(k, size=20):
    return (f'<svg viewBox="0 0 24 24" width="{size}" height="{size}" fill="none" stroke="currentColor" stroke-width="2" '
            f'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{ICONS.get(k, ICONS["doc"])}</svg>')


def actions(s, pics):
    """The spread's own actions: one main button, then small text links."""
    main = None
    small = []
    if s.get('ask'):
        main = (s['ask']['href'], s['ask']['label'])
    if pics and s.get('look'):
        small.append((s['look'], s.get('look_label', 'Look closely')))
    if s.get('wheel'):
        small.append((f'wheel.html?person={s["wheel"][1]}', f'Meet {s["wheel"][0]}'))
    if s.get('map'):
        small.append((s['map']['href'], s['map'].get('label', 'Follow the journey')))
    if s.get('story'):
        small.append((book(s['story']), 'Read the story'))
    if not main and small:   # no question: the first action becomes the button
        main = small.pop(0)
    out = f'<p class="fa-acts"><a class="fa-btn" href="{E(main[0])}">{E(main[1])}</a></p>' if main else ''
    if small:
        out += '<ul class="fa-small">' + ''.join(f'<li><a href="{E(h)}">{E(t)}</a></li>' for h, t in small) + '</ul>'
    return out


def pic_html(p, look, n):
    tilt = ('fa-tl', 'fa-tr', 'fa-t0')[n % 3]
    img = f'<img src="{E(p["img"])}" alt="{E(p.get("alt", ""))}" decoding="async"{" loading=\"lazy\"" if p.get("lazy") else ""}>'
    inner = f'<a href="{E(p.get("look") or look or p["img"])}" class="fa-ph">{img}</a>'
    hand = f'<figcaption class="fa-hand">{E(p["hand"])}</figcaption>' if p.get('hand') else ''
    return f'<figure class="fa-pf fa-{E(p.get("size", "big"))} {tilt}">{inner}{hand}</figure>'


def record_html(r):
    rows = ''.join(f'<div><dt>{E(k)}</dt><dd>{E(v)}</dd></div>' for k, v in r['fields'])
    return (f'<div class="fa-rec"><p class="fa-rec-t">{E(r["title"])}</p><dl>{rows}</dl>'
            + (f'<p class="fa-rec-s">{E(r["source"])}</p>' if r.get('source') else '') + '</div>')


def spread_parts(s):
    """(left page html, list of cleared pictures) or None when the spread has nothing it may show."""
    pics = [p for p in s.get('pics', []) if cleared(p)]
    rec = s.get('record')
    if not pics and not rec:
        return None
    left = ''.join(pic_html(p, s.get('look'), i) for i, p in enumerate(pics))
    if rec:
        left += record_html(rec)
    return left, pics


def spread_html(s, left, pics):
    sid = E(s['id'])
    eyebrow = ' · '.join(E(x) for x in (s['theme'], s.get('year', '')) if x)
    ask = f'<p class="fa-q">{E(s["question"])}</p>' if s.get('question') else ''
    kind = 'fa-has-pic' if pics else 'fa-only-rec'
    return (f'<article class="fa-spread {kind}" id="fa-{sid}" data-spread="{sid}"{battr(s)} aria-labelledby="fa-{sid}-h">'
            f'<div class="fa-left">{left}</div>'
            f'<div class="fa-right"><p class="fa-eyebrow">{eyebrow}</p><h2 id="fa-{sid}-h">{E(s["title"])}</h2>'
            f'<p class="fa-text">{E(s["text"])}</p>{ask}{actions(s, pics)}</div></article>')


def mini_html(s, pics):
    if pics:
        return f'<span class="fa-mini"><img src="{E(thumb_of(pics[0]["img"]))}" alt="" loading="lazy" decoding="async"></span>'
    return f'<span class="fa-mini fa-mini-rec">{icon(s.get("icon", "doc"), 22)}</span>'


def album_html():
    spreads, thumbs, cover_pic = [], [], None
    for s in SITE.get('spreads', []):
        parts = spread_parts(s)
        if not parts:
            continue
        left, pics = parts
        spreads.append(spread_html(s, left, pics))
        thumbs.append(f'<li{battr(s)}><button type="button" class="fa-th" data-to="{E(s["id"])}">{mini_html(s, pics)}'
                      f'<span class="fa-th-l">{E(s["theme"])}</span></button></li>')
        if cover_pic is None and pics:
            cover_pic = pics[0]
    if not spreads:   # an archive with nothing it may show yet opens on the Family Wheel
        return ('<section class="fa-album fa-none" aria-label="Family album"><div class="fa-book"><article class="fa-spread fa-only-rec" '
                'aria-labelledby="fa-w-h"><div class="fa-left"><div class="fa-rec fa-rec-w" aria-hidden="true">' + WHEEL_SVG + '</div></div>'
                '<div class="fa-right"><p class="fa-eyebrow">Start here</p><h2 id="fa-w-h">Meet the family</h2>'
                f'<p class="fa-text">{E(SITE.get("wheel_line", "Everyone we know of, on one fan chart. Tap a name to open their page."))}</p>'
                '<p class="fa-acts"><a class="fa-btn" href="wheel.html">Open the Family Wheel</a></p></div></article></div></section>')
    cover = ''
    if SITE.get('cover', True):
        cp = (f'<span class="fa-cover-pic"><img src="{E(thumb_of(cover_pic["img"]))}" alt="" decoding="async"></span>'
              if cover_pic else '')
        cover = (f'<div class="fa-cover" hidden><div class="fa-cover-in">{cp}<p class="fa-cover-k">Family album</p>'
                 f'<p class="fa-cover-t">{E(SITE["family"])}</p>'
                 '<button type="button" class="fa-open">Open the album</button></div></div>')
    bar = ('<div class="fa-bar" hidden><button type="button" class="fa-prev" aria-label="Previous page"><span aria-hidden="true">‹</span><span class="fa-w" aria-hidden="true"> Previous</span></button>'
           '<span class="fa-pos" aria-hidden="true"></span>'
           '<button type="button" class="fa-next" aria-label="Next page"><span class="fa-w" aria-hidden="true">Next </span><span aria-hidden="true">›</span></button></div>') if len(spreads) > 1 else ''
    nav = (f'<nav class="fa-thumbs" aria-label="Pages in this album" hidden><ul>{"".join(thumbs)}</ul></nav>'
           if len(spreads) > 1 else '')
    return (f'<section class="fa-album" aria-label="Family album" aria-roledescription="album">{cover}'
            f'<div class="fa-book">{"".join(spreads)}{bar}</div>{nav}'
            '<p class="fa-live" aria-live="polite"></p></section>' + ALBUM_JS)


WHEEL_SVG = ('<svg viewBox="0 0 300 150"><g transform="translate(150,146)">'
             '<path d="M-140,0 A140,140 0 0 1 -99,-99 L-71,-71 A100,100 0 0 0 -100,0 Z" fill="#3B5B8C" opacity=".55"/>'
             '<path d="M-99,-99 A140,140 0 0 1 0,-140 L0,-100 A100,100 0 0 0 -71,-71 Z" fill="#7A3E5C" opacity=".55"/>'
             '<path d="M0,-140 A140,140 0 0 1 99,-99 L71,-71 A100,100 0 0 0 0,-100 Z" fill="#2E5E4E" opacity=".55"/>'
             '<path d="M99,-99 A140,140 0 0 1 140,0 L100,0 A100,100 0 0 0 71,-71 Z" fill="#8C5A2B" opacity=".55"/>'
             '<path d="M-56,0 A56,56 0 0 1 56,0 Z" fill="#EAE4D8"/></g></svg>')

# One spread at a time. On a share link branch-share.js hides other branches' spreads and thumbnails; the album pages
# through only the ones the visitor can see. Without JS every spread shows, one under another.
ALBUM_JS = '''<script id="fa-album-js">(function () {
  var al = document.querySelector('.fa-album'); if (!al || al.classList.contains('fa-none')) return;
  var KEY = 'ff-album:' + location.pathname, SEEN = 'ff-album-cover:' + location.pathname;
  var all = [].slice.call(al.querySelectorAll('.fa-spread')), bar = al.querySelector('.fa-bar'), nav = al.querySelector('.fa-thumbs');
  var pos = al.querySelector('.fa-pos'), live = al.querySelector('.fa-live'), cover = al.querySelector('.fa-cover');
  var ok = all.filter(function (s) { return getComputedStyle(s).display !== 'none'; });
  if (!ok.length) return;
  al.classList.add('fa-js');
  var at = 0;
  function get(k, st) { try { return st.getItem(k); } catch (e) { return null; } }
  function put(k, v, st) { try { st.setItem(k, v); } catch (e) {} }
  function show(i, how) {
    i = Math.max(0, Math.min(ok.length - 1, i));
    var turn = how && i !== at ? (i > at ? 'fa-fwd' : 'fa-back') : '';
    at = i;
    all.forEach(function (s) { s.classList.toggle('fa-on', s === ok[at]); s.classList.remove('fa-fwd', 'fa-back'); });
    if (turn) { void ok[at].offsetWidth; ok[at].classList.add(turn); }
    if (pos) pos.textContent = (at + 1) + ' of ' + ok.length;
    if (bar) { bar.querySelector('.fa-prev').disabled = at === 0; bar.querySelector('.fa-next').disabled = at === ok.length - 1; }
    if (nav) [].forEach.call(nav.querySelectorAll('.fa-th'), function (b) {
      if (b.getAttribute('data-to') === ok[at].getAttribute('data-spread')) b.setAttribute('aria-current', 'true'); else b.removeAttribute('aria-current');
    });
    put(KEY, ok[at].getAttribute('data-spread'), sessionStorage);
    if (how) live.textContent = 'Page ' + (at + 1) + ' of ' + ok.length + ': ' + ok[at].querySelector('h2').textContent;
  }
  // Every page of the album is as tall as the tallest, so Previous and Next never move (the "fixed" rule).
  function even() {
    var wide = innerWidth >= 900, m = 0;
    ok.forEach(function (s) { s.style.minHeight = ''; });
    if (!wide) return;
    ok.forEach(function (s) { var on = s.classList.contains('fa-on'); s.classList.add('fa-on'); m = Math.max(m, s.offsetHeight); if (!on) s.classList.remove('fa-on'); });
    ok.forEach(function (s) { s.style.minHeight = m + 'px'; });
  }
  var saved = get(KEY, sessionStorage), start = 0;
  ok.forEach(function (s, i) { if (s.getAttribute('data-spread') === saved) start = i; });
  show(start); even();
  addEventListener('load', even); addEventListener('resize', even);
  [].forEach.call(al.querySelectorAll('.fa-spread img'), function (im) { if (!im.complete) im.addEventListener('load', even); });
  if (bar && ok.length > 1) {
    bar.hidden = false;
    bar.querySelector('.fa-next').addEventListener('click', function () { show(at + 1, 1); });
    bar.querySelector('.fa-prev').addEventListener('click', function () { show(at - 1, 1); });
  }
  if (nav && ok.length > 1) {
    nav.hidden = false;
    nav.addEventListener('click', function (e) {
      var b = e.target.closest('.fa-th'); if (!b) return;
      ok.forEach(function (s, i) { if (s.getAttribute('data-spread') === b.getAttribute('data-to')) show(i, 1); });
    });
  }
  al.querySelector('.fa-book').addEventListener('keydown', function (e) {
    if (e.altKey || e.ctrlKey || e.metaKey || /input|textarea|select/i.test(e.target.tagName)) return;
    if (e.key === 'ArrowRight' && at < ok.length - 1) { show(at + 1, 1); e.preventDefault(); }
    if (e.key === 'ArrowLeft' && at > 0) { show(at - 1, 1); e.preventDefault(); }
  });
  function openCover(on) {
    if (!cover) return;
    cover.hidden = !on; al.classList.toggle('fa-covered', on);
    if (on) cover.querySelector('.fa-open').focus();
  }
  if (cover) {
    cover.querySelector('.fa-open').addEventListener('click', function () {
      put(SEEN, '1', localStorage); openCover(false);
      var h = ok[at].querySelector('h2'); h.tabIndex = -1; h.focus();
    });
    if (!get(SEEN, localStorage) && !saved) openCover(true);
    var vc = document.querySelector('.fa-view-cover');
    if (vc) { vc.hidden = false; vc.addEventListener('click', function (e) { e.preventDefault(); openCover(true); al.scrollIntoView({ block: 'nearest' }); }); }
  }
})();</script>'''


def more_html():
    links = [('wheel.html', 'The people', 'Family Wheel'), ('storymap.html', 'Their journeys', 'Map of moves'),
             ('storymap.html?view=timeline', 'Through the years', 'Timeline'), ('discoveries.html', 'The collection', 'Finds')]
    return ('<nav class="fa-more" aria-label="More of the family"><ul>'
            + ''.join(f'<li><a href="{h}"><b>{a}</b> <span>{b}</span></a></li>' for h, a, b in links) + '</ul></nav>')


def recent_html():
    items = []
    for it in SITE.get('recent', [])[:3]:
        thumb = (f'<span class="fa-nthumb"><img src="{E(thumb_of(it["img"]))}" alt="" decoding="async" loading="lazy"></span>'
                 if cleared(it) else f'<span class="fa-nthumb fa-ico">{icon(it.get("icon", "doc"))}</span>')
        sub = ' · '.join(x for x in (E(it.get('date', '')), E(it.get('sub', ''))) if x)
        items.append(f'<li{battr(it)}><a href="{E(it["href"])}">{thumb}<span class="fa-nt"><b>{E(it["title"])}</b>'
                     f'<small>{sub}</small></span></a></li>')
    if not items:
        return ''
    return (f'<section id="whats-new" class="fa-new" aria-labelledby="wn-h"><h2 id="wn-h" class="fa-h">Recently found</h2>'
            f'<ul class="fa-new-list">{"".join(items)}</ul></section>')


def add_html(btns):
    return (f'<p id="add-row" class="fa-add"><span>Have something to add?</span> <span class="add-btns">{btns}</span> '
            f'<small>{E(SITE["review_line"])}</small></p>')


def foot_html():
    links = ['<a href="share-branches.html">Share just some branches</a>']
    if SITE.get('cover', True):
        links.append('<a href="#" class="fa-view-cover" hidden>View album cover</a>')
    if SITE.get('extras_link'):
        links.append(f'<a href="{E(SITE["extras_link"])}">Get extras for your Wheel</a>')
    return f'<p class="fa-foot">{" ".join(links)}</p>'


CSS = r'''<style id="home-album-14dec-css">
/* Home as a Living Family Album (Council + Halley, 14 Dec 2026). One design for every archive; only the data differs. */
@font-face { font-family: "Caveat"; font-style: normal; font-weight: 600; font-display: swap; src: url("fonts/caveat-latin-ext-600-normal.woff2") format("woff2"); unicode-range: U+0100-02BA, U+02BD-02C5, U+02C7-02CC, U+02CE-02D7, U+02DD-02FF, U+0304, U+0308, U+0329, U+1D00-1DBF, U+1E00-1E9F, U+1EF2-1EFF, U+2020, U+20A0-20AB, U+20AD-20C0, U+2113, U+2C60-2C7F, U+A720-A7FF; }
@font-face { font-family: "Caveat"; font-style: normal; font-weight: 600; font-display: swap; src: url("fonts/caveat-latin-600-normal.woff2") format("woff2"); unicode-range: U+0000-00FF, U+0131, U+0152-0153, U+02BB-02BC, U+02C6, U+02DA, U+02DC, U+0304, U+0308, U+0329, U+2000-206F, U+20AC, U+2122, U+2191, U+2193, U+2212, U+2215, U+FEFF, U+FFFD; }
.fa main { max-width: 1180px; margin: 0 auto; }
.fa .fa-top { display: flex; align-items: baseline; flex-wrap: wrap; gap: 2px 10px; padding: 10px 0 8px; }
.fa .fa-top h1 { font-family: "Playfair Display", Georgia, serif; font-size: clamp(1.15rem, 2.2vw, 1.4rem); line-height: 1.25; margin: 0; }
.fa .fa-kicker { font: 600 12px/1.4 Inter, system-ui, sans-serif; letter-spacing: .12em; text-transform: uppercase; color: var(--muted, #5b5463); }
.fa .fa-top .lede, .fa .fa-top .orient { flex-basis: 100%; margin: 2px 0 0; max-width: none; text-align: left; font-size: .9rem; line-height: 1.45; }
.fa .fa-h { font-family: "Playfair Display", Georgia, serif; font-size: 1.15rem; margin: 0 0 8px; }
.fa-album { position: relative; margin: 0 0 12px; }
/* The book: a cloth cover edge, two paper pages and a soft spine. */
.fa-book { position: relative; background: #4a2b38; border-radius: 12px; padding: 12px; box-shadow: 0 12px 30px rgba(42, 30, 36, .28), inset 0 0 0 1px rgba(255, 255, 255, .06); }
.fa-spread { display: grid; grid-template-columns: minmax(0, 6fr) minmax(0, 5fr); min-height: 400px; border-radius: 4px; overflow: hidden; background: #f6efe0; color: #2a2230; }
.fa-spread + .fa-spread { margin-top: 12px; }
.fa-js .fa-spread { display: none; margin-top: 0; }
.fa-js .fa-spread.fa-on { display: grid; }
.fa-left { display: flex; flex-wrap: wrap; align-content: center; justify-content: center; align-items: flex-start; gap: 14px 18px; padding: 20px 30px 20px 20px; min-width: 0;
  background: linear-gradient(90deg, #f3ead7 0, #f6efe0 86%, #ece2cb 96%, #d3c4a5 100%); }
.fa-right { display: flex; flex-direction: column; justify-content: center; padding: 24px 32px 24px 36px; min-width: 0;
  background: linear-gradient(90deg, #d3c4a5 0, #ece2cb 3%, #f6efe0 12%, #f3ead7 100%); }
/* Photographs with photo corners, a slight tilt and a handwritten caption. */
.fa-pf { margin: 0; max-width: 100%; display: flex; flex-direction: column; align-items: center; }
.fa-ph { position: relative; display: block; background: #fffdf8; padding: 7px; box-shadow: 0 2px 6px rgba(0, 0, 0, .22); }
.fa-ph img { display: block; max-width: 100%; height: auto; }
.fa-ph::before { content: ""; position: absolute; inset: -3px; pointer-events: none;
  background: linear-gradient(135deg, #3b2b2b 50%, transparent 50%) top left / 20px 20px no-repeat,
              linear-gradient(225deg, #3b2b2b 50%, transparent 50%) top right / 20px 20px no-repeat,
              linear-gradient(45deg, #3b2b2b 50%, transparent 50%) bottom left / 20px 20px no-repeat,
              linear-gradient(315deg, #3b2b2b 50%, transparent 50%) bottom right / 20px 20px no-repeat; opacity: .85; }
.fa-ph:focus-visible { outline: 3px solid #3a1f3d; outline-offset: 4px; }
.fa-big { flex: 1 1 100%; }
.fa-big .fa-ph img { max-height: min(330px, 40vh); }
.fa-mid { flex: 0 1 46%; }
.fa-mid .fa-ph img { max-height: 210px; }
.fa-pf.fa-small { flex: 0 1 38%; }
.fa-pf.fa-small .fa-ph img { max-height: 150px; }
.fa-tl .fa-ph { transform: rotate(-1.2deg); } .fa-tr .fa-ph { transform: rotate(1deg); }
.fa-hand { font-family: "Caveat", "Segoe Print", "Bradley Hand", cursive; font-weight: 600; font-size: 1.4rem; line-height: 1.15; color: #3b2f45; margin: 8px 4px 0; text-align: center; }
/* A typed record card, for spreads with no picture and alongside a document. */
.fa-rec { flex: 1 1 100%; max-width: 440px; background: #fffdf8; border: 1px solid #dccfb3; box-shadow: 0 1px 3px rgba(0, 0, 0, .12); padding: 14px 18px 12px; transform: rotate(.4deg); }
.fa-only-rec .fa-rec { transform: rotate(-.6deg); padding: 20px 24px 16px; }
.fa-rec-t { font: 700 1.05rem/1.3 "Playfair Display", Georgia, serif; margin: 0 0 6px; }
.fa-rec dl { margin: 0; }
.fa-rec dl div { display: grid; grid-template-columns: minmax(6.5em, 38%) minmax(0, 1fr); gap: 10px; padding: 5px 0; border-bottom: 1px dashed #d9cdb4; }
.fa-rec dt { color: #5b5463; font-size: .9rem; }
.fa-rec dd { margin: 0; font-family: "Playfair Display", Georgia, serif; font-size: 1.05rem; overflow-wrap: anywhere; }
.fa-rec-s { margin: 8px 0 0; font-size: .85rem; color: #5b5463; }
.fa-rec-w { text-align: center; } .fa-rec-w svg { width: 100%; max-width: 340px; height: auto; }
.fa-eyebrow { font: 600 12px/1.4 Inter, system-ui, sans-serif; letter-spacing: .1em; text-transform: uppercase; color: #5b5463; margin: 0 0 6px; }
.fa-right h2 { font-family: "Playfair Display", Georgia, serif; font-size: clamp(1.6rem, 3vw, 2.3rem); line-height: 1.1; margin: 0 0 10px; outline: none; }
.fa-text { margin: 0 0 10px; font-size: 1.05rem; line-height: 1.55; }
.fa-q { margin: 0 0 10px; font-weight: 600; }
.fa-acts { margin: 4px 0 4px; }
.fa .fa-btn { display: inline-flex; align-items: center; min-height: 46px; padding: 0 20px; border-radius: 999px; background: #3a1f3d; color: #fff; font-weight: 600; text-decoration: none; }
.fa .fa-btn:hover { background: #52304f; }
.fa ul.fa-small { list-style: none; margin: 0; padding: 0; display: flex; flex-wrap: wrap; column-gap: 18px; }
.fa ul.fa-small a { display: inline-flex; align-items: center; min-height: 44px; font-weight: 600; color: #2a2230; text-underline-offset: 4px; }
.fa :is(.fa-btn, ul.fa-small a, .fa-more a, .fa-bar button, .fa-th, .fa-open, .fa-foot a, .fa-new-list a):focus-visible { outline: 3px solid #3a1f3d; outline-offset: 2px; }
/* Page controls inside the book, under the pages. */
.fa-bar { display: flex; align-items: center; justify-content: space-between; gap: 8px; padding: 10px 2px 0; }
.fa-bar[hidden] { display: none; }
.fa-bar button { min-height: 46px; min-width: 120px; padding: 0 18px; border-radius: 999px; border: 1.5px solid #f6efe0; background: transparent; color: #fff; font: 600 15px/1 Inter, system-ui, sans-serif; cursor: pointer; }
.fa-bar .fa-next { background: #f6efe0; color: #3a1f3d; }
.fa-bar button:disabled { opacity: .45; cursor: default; }
.fa-bar :focus-visible { outline-color: #fff !important; }
.fa-bar button, .fa-pos { white-space: nowrap; }
.fa-pos { color: #f6efe0; font: italic 500 1.05rem/1 "Playfair Display", Georgia, serif; }
/* Thumbnails of the spreads. */
.fa-thumbs { margin: 10px 0 0; }
.fa-thumbs[hidden] { display: none; }
.fa-thumbs ul { list-style: none; margin: 0; padding: 0; display: flex; gap: 10px; justify-content: center; flex-wrap: wrap; }
.fa-th { display: flex; flex-direction: column; align-items: center; gap: 4px; min-width: 96px; padding: 6px 8px 4px; border: 2px solid transparent; border-radius: 10px; background: none; cursor: pointer; color: #2a2230; font: 600 13px/1.2 Inter, system-ui, sans-serif; }
.fa-th[aria-current="true"] { border-color: #3a1f3d; background: #f3ead7; }
.fa-mini { width: 84px; height: 54px; border-radius: 4px; overflow: hidden; background: #f3ead7; border: 1px solid #d9cdb4; display: flex; align-items: center; justify-content: center; color: #3a1f3d; }
.fa-mini img { width: 100%; height: 100%; object-fit: cover; }
.fa-live { position: absolute; width: 1px; height: 1px; overflow: hidden; clip: rect(0 0 0 0); white-space: nowrap; margin: 0; }
/* The cover: first visit, or View album cover. */
.fa-cover { background: #4a2b38; border-radius: 12px; min-height: 430px; padding: 28px; display: flex; align-items: center; justify-content: center; box-shadow: 0 12px 30px rgba(42, 30, 36, .28);
  background-image: repeating-linear-gradient(45deg, rgba(255, 255, 255, .025) 0 2px, transparent 2px 5px); }
.fa-cover[hidden] { display: none; }
.fa-covered .fa-book, .fa-covered .fa-thumbs { display: none; }
.fa-cover-in { text-align: center; border: 2px solid rgba(232, 210, 160, .55); border-radius: 8px; padding: 26px 34px; max-width: 560px; }
.fa-cover-pic { display: inline-block; background: #fffdf8; padding: 6px; transform: rotate(-1.5deg); margin-bottom: 14px; }
.fa-cover-pic img { display: block; width: 180px; height: 120px; object-fit: cover; }
.fa-cover-k { margin: 0; font: 600 12px/1.4 Inter, system-ui, sans-serif; letter-spacing: .16em; text-transform: uppercase; color: #e8d2a0; }
.fa-cover-t { margin: 6px 0 18px; font: 700 clamp(1.5rem, 3.4vw, 2.3rem)/1.15 "Playfair Display", Georgia, serif; color: #f3dfb0; text-shadow: 0 1px 0 rgba(0, 0, 0, .45), 0 -1px 0 rgba(255, 255, 255, .12); }
.fa-open { min-height: 48px; padding: 0 24px; border-radius: 999px; border: 0; background: #f6efe0; color: #3a1f3d; font: 700 16px/1 Inter, system-ui, sans-serif; cursor: pointer; }
/* Page-turn effect: only for those who have not asked for less motion. */
@media (prefers-reduced-motion: no-preference) {
  html:not(.ff-calm) .fa-spread.fa-fwd { animation: fa-fwd .32s ease-out; transform-origin: left center; }
  html:not(.ff-calm) .fa-spread.fa-back { animation: fa-back .32s ease-out; transform-origin: right center; }
}
@keyframes fa-fwd { from { opacity: .35; transform: perspective(1400px) rotateY(-7deg); } to { opacity: 1; transform: none; } }
@keyframes fa-back { from { opacity: .35; transform: perspective(1400px) rotateY(7deg); } to { opacity: 1; transform: none; } }
html.ff-calm .fa-ph, html.ff-calm .fa-rec { transform: none; }
/* Below the album: quiet ways on, recently found, add, the bottom row. */
.fa-more { margin: 4px 0 14px; }
.fa-more ul { list-style: none; margin: 0; padding: 0; display: flex; flex-wrap: wrap; justify-content: center; gap: 0 22px; }
.fa-more a { display: inline-flex; align-items: baseline; gap: 6px; min-height: 44px; align-items: center; color: inherit; text-decoration: none; }
.fa-more b { font-family: "Playfair Display", Georgia, serif; font-size: 1.05rem; text-decoration: underline; text-underline-offset: 4px; text-decoration-thickness: 1px; }
.fa-more span { font-size: .85rem; color: var(--muted, #5b5463); }
.fa #otd { margin: 0 0 12px; max-width: none; padding: 6px 12px; }
.fa #otd .lines .ln:not(:first-child) { display: none !important; }
.fa-new { margin: 0 0 12px; }
.fa .fa-new-list { list-style: none; margin: 0; padding: 0; display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 10px; }
.fa .fa-new-list a { display: flex; gap: 10px; align-items: center; min-height: 56px; padding: 6px 10px 6px 6px; border: 1px solid var(--hair, #e5dfd3); border-radius: 10px; background: var(--paper, #fff); color: inherit; text-decoration: none; }
.fa .fa-nthumb { flex: none; width: 48px; height: 48px; border-radius: 6px; overflow: hidden; background: #efe9de; display: flex; align-items: center; justify-content: center; color: #3a1f3d; }
.fa .fa-nthumb img { width: 100%; height: 100%; object-fit: cover; }
.fa .fa-nt { display: flex; flex-direction: column; min-width: 0; }
.fa .fa-nt b { font-weight: 600; text-decoration: underline; text-underline-offset: 3px; text-decoration-thickness: 1px; }
.fa .fa-nt small { color: var(--muted, #5b5463); font-size: .85rem; }
.fa #add-row.fa-add { display: flex; flex-wrap: wrap; align-items: center; justify-content: center; gap: 6px 10px; margin: 0 0 6px; padding: 0; border: 0; background: none; font-size: .95rem; }
.fa #add-row.fa-add > span:first-child { font-weight: 600; }
.fa #add-row .add-btns { display: inline-flex; flex-wrap: wrap; gap: 8px; }
.fa #add-row.fa-add small { flex-basis: 100%; text-align: center; color: var(--muted, #5b5463); font-size: .85rem; }
.fa #add-row .add-btn { min-height: 44px; padding: 0 12px; white-space: nowrap; }
.fa .fa-foot { display: flex; flex-wrap: wrap; justify-content: center; column-gap: 20px; margin: 4px 0 20px; font-size: .9rem; color: var(--muted, #5b5463); }
.fa .fa-foot a { color: inherit; display: inline-flex; min-height: 44px; align-items: center; }
.fa .fa-foot a[hidden] { display: none; }
html body:has(.fa-album) .fam-phone { display: none !important; } /* the header's Exploring bar already chooses the family */
@media (max-width: 899px) {
  .fa .fa-top { padding: 8px 0 6px; text-align: left; justify-content: flex-start; }
  .fa .fa-top h1 { font-size: 1.05rem; }
  .fa-book { display: flex; flex-direction: column; padding: 8px; border-radius: 10px; }
  .fa-bar { order: -1; padding: 0 0 8px; }
  .fa-spread { grid-template-columns: minmax(0, 1fr); min-height: 0; }
  .fa-left, .fa-right { background: #f6efe0; }
  .fa-only-rec .fa-left { order: 2; padding: 0 14px 16px; } /* a typed record: the story and its buttons first */
  .fa-left { padding: 16px 14px 6px; gap: 10px 12px; }
  .fa-right { padding: 8px 18px 16px; }
  .fa-big .fa-ph img { max-height: 34vh; }
  .fa-mid .fa-ph img { max-height: 22vh; } .fa-pf.fa-small .fa-ph img { max-height: 18vh; }
  .fa-hand { font-size: 1.25rem; }
  .fa-right h2 { font-size: 1.6rem; }
  .fa-text { font-size: 1rem; }
  .fa-bar button { min-width: 0; flex: 0 1 auto; padding: 0 16px; }
  .fa-thumbs { display: none; }
  .fa .fa-new-list { grid-template-columns: minmax(0, 1fr); }
  .fa-cover { min-height: 340px; padding: 18px; }
  .fa-cover-in { padding: 20px 16px; }
}
@media (max-width: 480px) {
  .fa-left { padding: 12px 10px 4px; }
  .fa-right { padding: 6px 14px 14px; }
  .fa-rec, .fa-only-rec .fa-rec { padding: 12px 14px 10px; }
  .fa-rec dl div { grid-template-columns: minmax(5.5em, 34%) minmax(0, 1fr); gap: 8px; }
  .fa-pf.fa-mid, .fa-pf.fa-small { flex-basis: 100%; }
  .fa-bar button { padding: 0 12px; }
}
@media (max-width: 420px) {
  .fa-bar .fa-w { display: none; }
  .fa-bar button { min-width: 56px; font-size: 24px; padding: 0 14px; }
  .fa-more ul { gap: 0 14px; }
}
@media (prefers-reduced-motion: reduce) { .fa-ph, .fa-rec { transform: none !important; } }
</style>'''

SHARE_PAGE_MAIN = '''<main class="fd-share" id="main">
  <style id="share-branches-css">
  .fd-share { max-width: 760px; margin: 0 auto; padding: 18px 16px 40px; }
  .fd-share h1 { font-family: "Playfair Display", Georgia, serif; font-size: clamp(1.5rem, 3vw, 2rem); margin: 0 0 8px; }
  .fd-share .lead { margin: 0 0 14px; }
  .fd-share .ffs-pick > summary { display: none; }
  </style>
  <h1>Share just some branches</h1>
  <p class="lead">Make a link that opens this archive on the branches you pick. It changes what the visitor sees first. It does not lock anything: the whole archive is still at its usual address.</p>
  <div data-ffs-picker></div>
  <p><a href="index.html">Back to the home page</a></p>
  <script>document.addEventListener('DOMContentLoaded', function () { var d = document.querySelector('.ffs-pick'); if (d) d.open = true; });</script>
</main>
'''


def build_index(page):
    for s, e in ((START, END), OLD):
        if s in page:
            a, b = page.index(s), page.index(e) + len(e)
            b += page[b] == '\n'
            keep = page[a:b]
            break
    else:
        raise SystemExit('no FRONT-DOOR-14DEC or HOME-ALBUM-14DEC block in index.html: run on the front-door Home')
    otd = re.search(r'<section id="otd".*?</section>', keep, re.S).group(0)
    btns = re.search(r'<div class="add-btns">(.*?)</div>', keep, re.S) or re.search(r'<span class="add-btns">(.*?)</span> <small>', keep, re.S)
    btns = re.sub(r'(>)\s*Share (?:a photo(?: or memory)?|something)</a>', r'\1Share a photo</a>', btns.group(1).strip())
    intro = ''.join(re.findall(r'<p class="(?:lede|orient)">.*?</p>', keep, re.S)) if SITE.get('keep_intro') else ''
    foot_note = re.search(r'<footer>.*?</footer>', keep, re.S)
    body = (f'{START}\n<div class="wrap fa">\n  <main>\n'
            f'<header class="top fa-top"><span class="fa-kicker">{E(SITE.get("kicker", "Our family album"))}</span>'
            f'<h1>{E(SITE["family"])}</h1>{intro}</header>\n'
            f'{album_html()}\n{more_html()}\n{otd}\n{recent_html()}\n{add_html(btns)}\n{foot_html()}\n  </main>\n'
            + (foot_note.group(0) + '\n' if foot_note else '') + f'</div>\n{CSS}\n{END}\n')
    # the album script needs the foot row, so it runs once the page is parsed
    body = body.replace(ALBUM_JS, '')
    body = body.replace(f'{CSS}\n{END}', f'{CSS}\n{ALBUM_JS}\n{END}')
    out = page[:a] + body + page[b:]
    out = re.sub(r'<script src="discoveries-home\.js"></script>\s*<script>\s*/\* Fun fact of the day:.*?</script>\n', '', out, flags=re.S)
    out = out.replace("  document.getElementById('otd').hidden = false;\n})();",
                      "  if (ev.length) document.getElementById('otd').hidden = false;\n})();")
    return out


def build_share(share_src):
    head = share_src[:share_src.index('<main')]
    head = re.sub(r'<meta http-equiv="Content-Security-Policy"[^>]*>\n?', '', head)
    head = re.sub(r'<title>[^<]*</title>', '<title>Share just some branches: ' + E(SITE['family']) + '</title>', head, count=1)
    return head + SHARE_PAGE_MAIN + '</body>\n</html>\n'


FONTS = ('caveat-latin-600-normal.woff2', 'caveat-latin-ext-600-normal.woff2', 'CAVEAT-LICENSE.txt')


def main():
    missing = [f for f in FONTS if not exists('fonts/' + f)]
    if missing:
        raise SystemExit('missing self-hosted font files in fonts/: ' + ', '.join(missing))
    page = rd('index.html')
    new = build_index(page)
    share = build_share(rd('share.html'))
    old_share = rd('share-branches.html') if exists('share-branches.html') else ''
    if CHECK:
        print('would change:', ', '.join(n for n, x, y in (('index.html', page, new), ('share-branches.html', old_share, share)) if x != y) or '-')
        sys.exit(1 if (page != new or old_share != share) else 0)
    with open(OUT or os.path.join(ROOT, 'index.html'), 'w', encoding='utf-8') as f:
        f.write(new)
    if not OUT:
        with open(os.path.join(ROOT, 'share-branches.html'), 'w', encoding='utf-8') as f:
            f.write(share)
    print('wrote', OUT or 'index.html + share-branches.html')


if __name__ == '__main__':
    main()

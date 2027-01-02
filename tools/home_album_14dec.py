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
         "var P=new Set((window.DISCOVERY_PEOPLE||[]).map(p=>p.id));" \
         "process.stdout.write(JSON.stringify((window.DISCOVERY_STORIES||[]).map(s=>({t:s.t,n:(s.d||'').length,who:(s.who||[]).filter(w=>P.has(w)).length}))))"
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


def says_more(title, card):
    """A story link only when the Bookshelf page gives more than the album card already does (Halley, 14 Dec 2026:
    no link that takes you to a poorer copy or a story with a dead end): longer than the card's own words, and
    naming at least one person you can open on the Wheel."""
    for s in STORIES:
        if s['t'] == title:
            return s['n'] > len(card or '') and s['who'] > 0
    return False


def exists(p):
    return os.path.exists(os.path.join(ROOT, p.lstrip('./')))


# Pictures kept in the archive's private store and open to anyone with the archive link (family-media-list.js, "open"):
# not files in the repo, but ff-family-media.js shows them on the page from a short-lived link. Member-only files stay off Home.
def _open_family():
    p = os.path.join(ROOT, 'family-media-list.js')
    if not os.path.exists(p):
        return set()
    t = open(p, encoding='utf-8').read()
    def ks(k):
        m = re.search(r'\b' + k + r"\s*:\s*'([^']*)'", t)
        return set(m.group(1).split()) if m else set()
    return {'img-' + k + '.jpg' for k in ks('open') & ks('keys')}


OPEN_FAMILY = _open_family()


def in_archive(img):
    return exists(img) or os.path.basename(img) in OPEN_FAMILY


# Galleries show whole photographs only (Design Bible 04 §7a F10): a crop never shows on Home, cleared or not.
_CJ = os.path.join(ROOT, 'tools', 'photo-crops.json')
CROPS = set((json.load(open(_CJ, encoding='utf-8')).get('crops') or {}) if os.path.exists(_CJ) else ())
CROP_WORDS = re.compile(r'\bcropped\b|\bcrop (?:of|from)\b|\bdetail (?:of|from)\b|\bcut (?:out )?from\b|\benlarged from\b', re.I)


def cleared(item):
    img = item.get('img')
    if not img:
        return False
    if not in_archive(img):
        raise SystemExit(f'picture not in the archive: {img}')
    if os.path.basename(img) in CROPS or CROP_WORDS.search(' '.join(str(item.get(k) or '') for k in ('alt', 'hand', 'note'))):
        return False
    c = item.get('cleared') or {}
    return bool(c.get('by') and c.get('date'))


def thumb_of(img):
    name = os.path.basename(img)
    th = os.path.join(os.path.dirname(img), 'thumbs', name)   # PAGE-SPEED-27DEC: Harris-Ledford keeps its thumbs in images/thumbs
    return th if exists(th) else img


def small_of(img):
    """PAGE-SPEED-27DEC: the picture an album page shows, about 640 px tall (sharp on a phone's screen at the album's
    300 px), beside the originals in home/. The original is never changed and one tap still opens it. A picture that is
    already light, or kept in the family-only store, is used as it is."""
    src = os.path.join(ROOT, img)
    if not os.path.isfile(src) or os.path.getsize(src) < 90000:
        return img
    out = os.path.join(os.path.dirname(img), 'home', os.path.splitext(os.path.basename(img))[0] + '.jpg')
    dst = os.path.join(ROOT, out)
    if not os.path.isfile(dst) and not CHECK:
        from PIL import Image, ImageOps
        im = Image.open(src)
        icc = im.info.get('icc_profile')
        im = ImageOps.exif_transpose(im).convert('RGB')
        im.thumbnail((1000, 640), Image.LANCZOS)
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        im.save(dst, 'JPEG', quality=80, progressive=True, icc_profile=icc)
    return out if os.path.isfile(dst) else img


def shape_of(img):
    """Width over height of a picture in the repo; a usual photo shape for one kept in the family store."""
    src = os.path.join(ROOT, img)
    if not os.path.isfile(src):
        return 1.4
    from PIL import Image
    w, h = Image.open(src).size
    return round(w / h, 4)


def battr(x):
    return f' data-b="{E(x["b"])}"' if x.get('b') else ''


ICONS = {
    'photo': '<path d="M4 7h3l2-2.5h6L17 7h3v12H4z"/><circle cx="12" cy="13" r="3.5"/>',
    'story': '<path d="M5 3v18M10 3v18M5 3h5M5 21h5M14.5 5.5l4.5-1.2 3.5 14-4.5 1.2z"/><path d="M2 21h20"/>',
    'doc': '<path d="M6 3h8l4 4v14H6z"/><path d="M14 3v4h4M9 12h6M9 16h6"/>',
    'person': '<circle cx="12" cy="8" r="4"/><path d="M4 21c1-4.5 4.5-6.5 8-6.5s7 2 8 6.5"/>',
    'ship': '<path d="M3 16h18l-3 5H6z"/><path d="M12 3v11M12 4l6 8h-6"/>',
    'heart': '<path d="M12 20s-7-4.4-7-10a4 4 0 0 1 7-2.6A4 4 0 0 1 19 10c0 5.6-7 10-7 10z"/>',
    'road': '<path d="M12 21s-6-5.5-6-11a6 6 0 0 1 12 0c0 5.5-6 11-6 11z"/><circle cx="12" cy="10" r="2.5"/>',
    'glass': '<circle cx="10" cy="10" r="6"/><path d="M14.5 14.5L21 21"/>',
    'branch': '<path d="M5 20C9 15 12 13 19 4"/><path d="M9 15c-2-1-3-3-3-5M12 12c2 0 4-1 5-3M15 8c-1-2-1-3 0-5"/>',
    'album': '<rect x="3" y="5" width="14" height="14" rx="1"/><path d="M7 21h14V9"/><path d="M5 15l3.5-3.5L12 15l2-2 3 3"/>',
    'book': '<path d="M3 5c3-1 6-1 9 1 3-2 6-2 9-1v14c-3-1-6-1-9 1-3-2-6-2-9-1z"/><path d="M12 6v14"/>',
    'calendar': '<rect x="3" y="5" width="18" height="16" rx="2"/><path d="M3 10h18M8 3v4M16 3v4"/><path d="M8 14h2M12 14h2M16 14h0M8 17h2M12 17h2"/>',
    'people': '<circle cx="8" cy="8" r="3"/><circle cx="16" cy="8" r="3"/><path d="M2 20c.5-4 3-6 6-6s5.5 2 6 6M14 14c3 0 5.5 2 6 6"/>',
}
THEME_ICON = {'A family moment': 'heart', 'A journey': 'road', 'Something discovered': 'glass', 'A family question': 'glass'}


def icon(k, size=20):
    return (f'<svg viewBox="0 0 24 24" width="{size}" height="{size}" fill="none" stroke="currentColor" stroke-width="2" '
            f'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{ICONS.get(k, ICONS["doc"])}</svg>')


PAPERS = None


def paper(fname):
    """The Newspapers view's number for a clipping, from papers-data.js."""
    global PAPERS
    if PAPERS is None:
        js = ("global.window={};eval(require('fs').readFileSync(process.argv[1],'utf8'));"
              "process.stdout.write(JSON.stringify((window.DISCOVERY_PAPERS||[]).map(x=>[x.img||'',(x.bs||(x.b?[x.b]:[]))[0]||''])))")
        p = os.path.join(ROOT, 'papers-data.js')
        PAPERS = json.loads(subprocess.run(['node', '-e', js, p], capture_output=True, text=True, check=True).stdout) if os.path.exists(p) else []
    for i, (img, b) in enumerate(PAPERS):
        if os.path.basename(img) == fname:
            # the clipping's own family goes in the link, so it opens on that clipping whoever was being explored
            return f'discoveries.html?view=papers&paper={i}' + (f'&branch={b}' if b else '')
    raise SystemExit(f'clipping not in the Newspapers any more: {fname}')


def href(h):
    """Plain links, or "story:<title>" (its Bookshelf page) or "paper:<file>" (its Newspapers page)."""
    if h.startswith('story:'):
        return book(h[6:])
    if h.startswith('paper:'):
        return paper(h[6:])
    return h


def actions(s, pics):
    """The spread's own actions: the question button inside the card, then small text links under it."""
    small = []
    if pics and s.get('look'):
        small.append((href(s['look']), s.get('look_label', 'Look closely'), 'fa-look'))
    if s.get('wheel'):
        small.append((f'wheel.html?person={s["wheel"][1]}', f'Meet {s["wheel"][0]}'))
    if s.get('map'):
        small.append((s['map']['href'], s['map'].get('label', 'Follow the journey')))
    if s.get('story'):
        st = book(s['story'])   # stops the build if the story has left the Bookshelf
    if s.get('story') and says_more(s['story'], s.get('text')):
        if st not in [x[0] for x in small]:
            small.append((st, 'Read the story'))
    main = (s['ask']['href'], s['ask']['label']) if s.get('ask') else (small.pop(0)[:2] if small else None)
    btn = (f'<p class="fa-acts"><a class="fa-btn" href="{E(main[0])}">{E(main[1])} <span aria-hidden="true">→</span></a></p>'
           if main else '')
    links = ('<ul class="fa-links">' + ''.join(f'<li><a href="{E(x[0])}"' + (f' class="{x[2]}"' if len(x) > 2 else '') + f'>{E(x[1])}</a></li>'
                                             for x in small) + '</ul>') if small else ''
    return btn, links


def pic_html(p, look, n):
    tilt = ('fa-tl', 'fa-tr', 'fa-t0')[n % 3]
    img = f'<img src="{E(small_of(p["img"]))}" alt="{E(p.get("alt", ""))}" decoding="async">'
    to = p.get('look') or look or p['img']
    if not p.get('look') and to.startswith('discoveries.html?photo='):
        to = 'discoveries.html?photo=' + os.path.basename(p['img'])   # each picture opens its own record (06 F-hm-a)
    inner = f'<a href="{E(href(to))}" class="fa-ph">{img}</a>'
    hand = f'<figcaption class="fa-hand">{E(p["hand"])}</figcaption>' if p.get('hand') else ''
    return f'<figure class="fa-pf fa-{E(p.get("size", "big"))} {tilt}">{inner}{hand}</figure>'


def record_html(r):
    rows = ''.join(f'<div><dt>{E(k)}</dt><dd>{E(v)}</dd></div>' for k, v in r['fields'])
    return (f'<div class="fa-rec"><p class="fa-rec-t">{E(r["title"])}</p><dl>{rows}</dl>'
            + (f'<p class="fa-rec-s">{E(r["source"])}</p>' if r.get('source') else '') + '</div>')


# FQC-012 (G1 QC, 15 Dec 2026): a spread showing no picture must not read as if one were on the page. Its words
# without a picture are text_nopic / record_nopic when given, else its own text / record; the build stops if those
# words still talk about a photo. A spread with pictures carries them as a hidden fallback that the album script
# shows if every picture on it fails to load, so a broken picture never leaves an empty frame and a caption.
SEEN_PIC = re.compile(r"\b(?:photo|photograph|picture|snapshot|portrait)(?:'s|s)?\b", re.I)


def nopic_words(s):
    return s.get('text_nopic', s['text']), s.get('record_nopic', s.get('record'))


def check_nopic(s):
    text, rec = nopic_words(s)
    words = ' '.join([text, (rec or {}).get('title', '')] + [str(v) for _, v in (rec or {}).get('fields', [])])
    m = SEEN_PIC.search(words)
    if m:
        raise SystemExit(f'spread {s["id"]}: without its picture the words still talk about one ("{m.group(0)}"); '
                         'give it text_nopic / record_nopic')


def fallback_html(s, pics):
    if 'record_nopic' in s:
        inner = record_html(s['record_nopic'])
    elif s.get('record'):
        return ''   # the spread's own record is already on the page
    else:
        rows = ''.join(f'<p class="fa-rec-p">{E(p.get("alt") or p.get("hand") or "")}</p>' for p in pics)
        inner = f'<div class="fa-rec"><p class="fa-rec-t">This picture didn\u2019t load</p>{rows}</div>'
    return f'<div class="fa-alt" hidden>{inner}</div>'


def spread_parts(s):
    """(left page html, list of cleared pictures) or None when the spread has nothing it may show."""
    pics = [p for p in s.get('pics', []) if cleared(p)]
    check_nopic(s)
    if not pics:
        rec = nopic_words(s)[1]
        return (record_html(rec), pics) if rec else None
    left = ''.join(pic_html(p, s.get('look'), i) for i, p in enumerate(pics))
    if s.get('record'):
        left += record_html(s['record'])
    return left + fallback_html(s, pics), pics


def spread_html(s, left, pics):
    sid = E(s['id'])
    eyebrow = ' · '.join(E(x) for x in (s['theme'], s.get('year', '')) if x)
    ask = f'<p class="fa-q">{E(s["question"])}</p>' if s.get('question') else ''
    tag = f'<p class="fa-tag" aria-hidden="true">{E(s["tag"])}</p>' if s.get('tag') else ''
    btn, links = actions(s, pics)
    kind = 'fa-has-pic' if pics else 'fa-only-rec'
    np_text = nopic_words(s)[0]
    text = s['text'] if pics else np_text
    swap = f' data-nopic="{E(np_text)}"' if pics and np_text != s['text'] else ''
    return (f'<article class="fa-spread {kind}" id="fa-{sid}" data-spread="{sid}"{battr(s)} aria-labelledby="fa-{sid}-h">'
            f'<div class="fa-left">{left}</div><div class="fa-spine" aria-hidden="true"></div>'
            f'<div class="fa-right"><div class="fa-card"><p class="fa-eyebrow">{eyebrow}</p><h2 id="fa-{sid}-h">{E(s["title"])}</h2>'
            f'<p class="fa-text"{swap}>{E(text)}</p>{ask}{btn}</div>{tag}{links}</div></article>')


def calendar_spread():
    """The family calendar as the album's last page (Halley, 14 Dec 2026: "calendar should be a tab in the album"; it
    replaces the "On this day" box under the album). Today's leaf, what happened on this day and the rest of this
    month are filled in by the page's own On-this-day script and CAL_JS from calendar-data.js; without script the
    page still opens the Calendar."""
    return ('<article class="fa-spread fa-cal" id="fa-calendar" data-spread="calendar" aria-labelledby="fa-calendar-h">'
            '<div class="fa-left"><a class="fa-leaf" id="otd-leaf" href="calendar.html" aria-label="Open the family calendar">'
            '<span class="fa-leaf-mo" id="otd-mo"></span><span class="fa-leaf-dd" id="otd-dd"></span><span class="fa-leaf-wd" id="fa-cal-wd"></span></a>'
            '<div class="fa-month" id="fa-cal-month" hidden><p class="fa-month-h" id="fa-cal-month-h">Later this month</p><ul id="fa-cal-list"></ul></div></div>'
            '<div class="fa-spine" aria-hidden="true"><span class="fa-gdate" id="fa-gdate"></span></div>'
            '<div class="fa-right"><div class="fa-card"><p class="fa-eyebrow">The family calendar</p><h2 id="fa-calendar-h">On this day</h2>'
            '<div id="otd" class="fa-otd"><div class="lines" id="otd-list"></div></div>'
            '<p class="fa-acts"><a class="fa-btn" id="fa-cal-go" href="calendar.html">Open the family calendar <span aria-hidden="true">→</span></a></p></div>'
            '<ul class="fa-links"><li><a href="calendar.html">Birthdays and anniversaries, month by month</a></li></ul></div></article>')


CAL_JS = '''<script id="fa-cal-js">addEventListener('DOMContentLoaded', function () {
  /* The rest of this month on the album's calendar page (the On-this-day script fills today's leaf and lines). */
  var E = window.FAMILY_EVENTS || [], MN = ['January','February','March','April','May','June','July','August','September','October','November','December'];
  var WD = ['Sunday','Monday','Tuesday','Wednesday','Thursday','Friday','Saturday'];
  var now = new Date(), m = now.getMonth() + 1, d = now.getDate(), q = m + '-' + d;
  var esc = function (t) { return String(t == null ? '' : t).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/"/g, '&quot;'); };
  var wd = document.getElementById('fa-cal-wd'); if (wd) wd.textContent = WD[now.getDay()];
  var gd = document.getElementById('fa-gdate'); if (gd) gd.innerHTML = '<b>' + d + '</b>' + MN[m - 1].slice(0, 3);
  var go = document.getElementById('fa-cal-go'); if (go) go.href = 'calendar.html?d=' + q;
  var h = document.getElementById('fa-calendar-h'); if (h) h.textContent = 'On this day, ' + d + ' ' + MN[m - 1];
  var later = E.filter(function (e) { return e.m === m && e.d > d; }).sort(function (a, b) { return a.d - b.d || (a.y || 0) - (b.y || 0); });
  var seen = {}, rows = [];
  later.forEach(function (e) { if (seen[e.d] || rows.length >= 5) return; seen[e.d] = 1;
    var who = (e.p || []).map(function (p) { return p[0]; }).join(' & ');
    var v = { Birth: 'born', Death: 'died', Marriage: 'married', Baptism: 'baptized', Burial: 'buried' }[e.e];
    rows.push('<li><a href="calendar.html?d=' + m + '-' + e.d + '"><b>' + e.d + ' ' + MN[m - 1].slice(0, 3) + '</b> ' + esc(who) + '</a>'
      + (v || e.y ? '<span class="fa-month-s">' + (v ? v : '') + (v && e.y ? ', ' : '') + (e.y || '') + '</span>' : '') + '</li>'); });
  if (rows.length) { document.getElementById('fa-cal-list').innerHTML = rows.join(''); document.getElementById('fa-cal-month').hidden = false; }
});</script>'''


def album_html():
    spreads, tabs, dots, cover_pic = [], [], [], None
    for s in SITE.get('spreads', []):
        parts = spread_parts(s)
        if not parts:
            continue
        left, pics = parts
        n = len(spreads)
        spreads.append(spread_html(s, left, pics))
        ic = s.get('tab_icon') or THEME_ICON.get(s['theme'], 'branch')
        tabs.append(f'<li{battr(s)}><button type="button" class="fa-th fa-c{n % 5}" data-to="{E(s["id"])}">{icon(ic, 26)}'
                    f'<span>{E(s["theme"])}</span></button></li>')
        dots.append(f'<button type="button" class="fa-dot" data-to="{E(s["id"])}"{battr(s)} aria-label="{E(s["theme"])}: {E(s["title"])}"></button>')
        if cover_pic is None and pics:
            cover_pic, cover_b = pics[0], battr(s)   # a shared link to other branches leaves this picture out
    if spreads and exists('calendar.html') and exists('calendar-data.js'):
        spreads.append(calendar_spread())
        tabs.append(f'<li><button type="button" class="fa-th fa-ccal" data-to="calendar">{icon("calendar", 26)}<span>Calendar</span></button></li>')
        dots.append('<button type="button" class="fa-dot" data-to="calendar" aria-label="Calendar: on this day"></button>')
    if not spreads:   # an archive with nothing it may show yet opens on the Family Wheel
        return ('<section class="fa-album fa-none" aria-label="Family album"><div class="fa-book"><div class="fa-pages"><article class="fa-spread fa-only-rec" '
                'aria-labelledby="fa-w-h"><div class="fa-left"><div class="fa-rec fa-rec-w" aria-hidden="true">' + WHEEL_SVG + '</div></div><div class="fa-spine" aria-hidden="true"></div>'
                '<div class="fa-right"><div class="fa-card"><p class="fa-eyebrow">Start here</p><h2 id="fa-w-h">Meet the family</h2>'
                f'<p class="fa-text">{E(SITE.get("wheel_line", "Everyone we know of, on one fan chart. Tap a name to open their page."))}</p>'
                '<p class="fa-acts"><a class="fa-btn" href="wheel.html">Open the Family Wheel</a></p></div></div></article></div></div></section>')
    cover = ''
    if SITE.get('cover', True):
        cp = ''
        if cover_pic:   # the album-page size of the picture, with its shape set ahead so nothing moves when it loads
            big = small_of(cover_pic['img'])
            cp = (f'<span class="fa-cover-photo"{cover_b} style="--ar:{shape_of(big)}"><img src="{E(big)}" alt="" decoding="async"></span>')
        cover = (f'<div class="fa-cover" hidden><div class="fa-cover-in">{cp}<div class="fa-cover-w"><p class="fa-cover-k">The living family album</p>'
                 f'<p class="fa-cover-t">{E(SITE["family"])}</p>'
                 '<button type="button" class="fa-open">Open the album</button></div></div></div>')
    many = len(spreads) > 1
    nav = (f'<nav class="fa-tabs" aria-label="Turn to" hidden><ul>{"".join(tabs)}</ul></nav>' if many else '')
    bar = ('<div class="fa-bar" hidden><button type="button" class="fa-prev" aria-label="Previous page"><span aria-hidden="true">‹</span></button>'
           f'<span class="fa-dots">{"".join(dots)}</span>'
           '<button type="button" class="fa-next"><span class="fa-nx">Next page</span><span class="fa-nx-a" aria-hidden="true">›</span></button>'
           '</div>') if many else ''
    return (f'<section class="fa-album" aria-label="Family album" aria-roledescription="album">{cover}'
            f'<div class="fa-book"><div class="fa-pages">{"".join(spreads)}</div>{nav}</div>{bar}'
            '<p class="fa-live" aria-live="polite"></p></section>')


WHEEL_SVG = ('<svg viewBox="0 0 300 150"><g transform="translate(150,146)">'
             '<path d="M-140,0 A140,140 0 0 1 -99,-99 L-71,-71 A100,100 0 0 0 -100,0 Z" fill="#3B5B8C" opacity=".55"/>'
             '<path d="M-99,-99 A140,140 0 0 1 0,-140 L0,-100 A100,100 0 0 0 -71,-71 Z" fill="#7A3E5C" opacity=".55"/>'
             '<path d="M0,-140 A140,140 0 0 1 99,-99 L71,-71 A100,100 0 0 0 0,-100 Z" fill="#2E5E4E" opacity=".55"/>'
             '<path d="M99,-99 A140,140 0 0 1 140,0 L100,0 A100,100 0 0 0 71,-71 Z" fill="#8C5A2B" opacity=".55"/>'
             '<path d="M-56,0 A56,56 0 0 1 56,0 Z" fill="#EAE4D8"/></g></svg>')

# One spread at a time. On a share link branch-share.js hides other branches' spreads, tabs and dots; the album pages
# through only the ones the visitor can see. Without JS every spread shows, one under another.
ALBUM_JS = '''<script id="fa-album-js">(function () {
  var al = document.querySelector('.fa-album'); if (!al || al.classList.contains('fa-none')) return;
  var ALBUM_PATH = location.pathname.replace(/index\\.html$/, ''), KEY = 'ff-album:' + ALBUM_PATH, SEEN = 'ff-album-cover:' + ALBUM_PATH;   // / and /index.html are the same Home (C7 FQC-058 smoke)
  var all = [].slice.call(al.querySelectorAll('.fa-spread')), bar = al.querySelector('.fa-bar'), nav = al.querySelector('.fa-tabs');
  var live = al.querySelector('.fa-live'), cover = al.querySelector('.fa-cover');
  var ok = all.filter(function (s) { return getComputedStyle(s).display !== 'none'; });
  if (!ok.length) return;
  al.classList.add('fa-js');
  var at = 0;
  // FQC-013: the forward control names the page it turns to (the tab / dot name of that spread)
  function theme(s) { var d = bar && bar.querySelector('.fa-dot[data-to="' + s.getAttribute('data-spread') + '"]'); return d ? d.getAttribute('aria-label').split(':')[0] : s.querySelector('h2').textContent; }
  function wideNext() {   // the same width on every page, so Previous, the dots and Next never move (the "fixed" rule)
    var nb = bar && bar.querySelector('.fa-next'), nx = nb && nb.querySelector('.fa-nx'); if (!nx || al.classList.contains('fa-covered')) return;   // measured once the cover is opened (06 F-al-a)
    var tall = innerWidth < 600, keep = nx.textContent, w = 0;   // phones: the button fills its row, so keep its height instead
    nb.style.minWidth = ''; nb.style.minHeight = '';
    ok.slice(1).map(theme).concat(['']).forEach(function (t) { nx.textContent = t ? 'Next: ' + t : 'Last page'; w = Math.max(w, tall ? nb.offsetHeight : nb.offsetWidth); });
    nx.textContent = keep; nb.style[tall ? 'minHeight' : 'minWidth'] = w + 'px';
  }
  // FQC-012: a picture that does not load leaves no empty frame. Its spread falls back to typed words.
  function broken(im) {
    var cp = im.closest('.fa-cover-photo'); if (cp) { cp.remove(); return; }
    var sp = im.closest('.fa-spread'), fig = im.closest('.fa-pf'); if (fig) fig.remove();
    if (!sp || sp.querySelector('.fa-pf')) return;
    sp.classList.remove('fa-has-pic'); sp.classList.add('fa-only-rec', 'fa-nopic');
    var a = sp.querySelector('.fa-alt'), t = sp.querySelector('.fa-text[data-nopic]');
    if (a) { [].forEach.call(sp.querySelectorAll('.fa-left > .fa-rec'), function (r) { r.hidden = true; }); a.hidden = false; }
    if (t) t.textContent = t.getAttribute('data-nopic');
    [].forEach.call(sp.querySelectorAll('.fa-look'), function (l) { l.parentNode.remove(); });
    even();
  }
  [].forEach.call(al.querySelectorAll('img'), function (im) {
    if (im.complete && !im.naturalWidth) broken(im); else im.addEventListener('error', function () { broken(im); });
  });
  function get(k, st) { try { return st.getItem(k); } catch (e) { return null; } }
  function put(k, v, st) { try { st.setItem(k, v); } catch (e) {} }
  function show(i, how) {
    i = Math.max(0, Math.min(ok.length - 1, i));
    var turn = how && i !== at ? (i > at ? 'fa-fwd' : 'fa-back') : '';
    at = i;
    all.forEach(function (s) { s.classList.toggle('fa-on', s === ok[at]); s.classList.remove('fa-fwd', 'fa-back'); });
    if (turn) { void ok[at].offsetWidth; ok[at].classList.add(turn); }
    if (bar) { bar.querySelector('.fa-prev').disabled = at === 0; bar.querySelector('.fa-next').disabled = at === ok.length - 1;
      bar.querySelector('.fa-nx').textContent = at < ok.length - 1 ? 'Next: ' + theme(ok[at + 1]) : 'Last page'; }
    [].forEach.call(al.querySelectorAll('.fa-th, .fa-dot'), function (b) {
      if (b.getAttribute('data-to') === ok[at].getAttribute('data-spread')) b.setAttribute('aria-current', 'true'); else b.removeAttribute('aria-current');
    });
    put(KEY, ok[at].getAttribute('data-spread'), sessionStorage);
    if (how) live.textContent = 'Page ' + (at + 1) + ' of ' + ok.length + ': ' + ok[at].querySelector('h2').textContent;
    // focus left on the page just turned away (it is hidden now): carry it to the new page's title
    var f = document.activeElement;
    if (how && (!f || f === document.body || (f.closest && f.closest('.fa-spread') && !f.closest('.fa-on')))) { var h = ok[at].querySelector('h2'); h.tabIndex = -1; h.focus(); }
  }
  // Every page of the album is as tall as the tallest, so the tabs and Previous / Next never move (the "fixed" rule).
  function even() {
    var wide = innerWidth >= 900, m = 0;
    if (al.classList.contains('fa-covered')) return;   // measured once the cover is opened
    ok.forEach(function (s) { s.style.minHeight = ''; });
    if (!wide) return;
    ok.forEach(function (s) { var on = s.classList.contains('fa-on'); s.classList.add('fa-on'); m = Math.max(m, s.offsetHeight); if (!on) s.classList.remove('fa-on'); });
    ok.forEach(function (s) { s.style.minHeight = m + 'px'; });
  }
  var saved = get(KEY, sessionStorage), start = 0;
  ok.forEach(function (s, i) { if (s.getAttribute('data-spread') === saved) start = i; });
  show(start); even();
  addEventListener('load', function () { even(); wideNext(); }); addEventListener('resize', function () { even(); wideNext(); });
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(function () { even(); wideNext(); });
  [].forEach.call(al.querySelectorAll('.fa-spread img'), function (im) { if (!im.complete) im.addEventListener('load', even); });
  if (bar && ok.length > 1) {
    bar.hidden = false; wideNext();
    bar.querySelector('.fa-next').addEventListener('click', function () { show(at + 1, 1); });
    bar.querySelector('.fa-prev').addEventListener('click', function () { show(at - 1, 1); });
  }
  if (nav && ok.length > 1) nav.hidden = false;
  al.addEventListener('click', function (e) {
    var b = e.target.closest('.fa-th, .fa-dot'); if (!b) return;
    ok.forEach(function (s, i) { if (s.getAttribute('data-spread') === b.getAttribute('data-to')) show(i, 1); });
  });
  al.addEventListener('keydown', function (e) {
    if (e.altKey || e.ctrlKey || e.metaKey || /input|textarea|select/i.test(e.target.tagName)) return;
    if (e.key === 'ArrowRight' && at < ok.length - 1) { show(at + 1, 1); e.preventDefault(); }
    if (e.key === 'ArrowLeft' && at > 0) { show(at - 1, 1); e.preventDefault(); }
  });
  function openCover(on, asked) {
    if (!cover) return;
    cover.hidden = !on; al.classList.toggle('fa-covered', on);
    // focus moves to "Open the album" only when the visitor asked for the cover; a new arrival keeps the page's own
    // focus order, so the header, the Wheel and the Map stay the first stops (G1 QC 15 Dec: no forced focus)
    if (on && asked) cover.querySelector('.fa-open').focus({ preventScroll: true });   /* TAB-BAR-FIXED-15DEC */
  }
  if (cover) {
    cover.querySelector('.fa-open').addEventListener('click', function () {
      put(SEEN, '1', localStorage); openCover(false); even(); wideNext();
      var h = ok[at].querySelector('h2'); h.tabIndex = -1; h.focus();
    });
    // FQC-058: a new arrival at Home starts at the cover. Keep the saved spread for opening the album.
    var navigation = performance.getEntriesByType('navigation')[0];
    if (!navigation || navigation.type === 'navigate' || (!get(SEEN, localStorage) && !saved)) openCover(true);
    var vc = document.querySelector('.fa-view-cover');
    if (vc) { vc.hidden = false; vc.addEventListener('click', function (e) { e.preventDefault(); openCover(true, true); al.scrollIntoView({ block: 'nearest' }); }); }
  }
})();</script>'''


def three_html():
    """The quiet three-item row under the album."""
    items = [('wheel.html', 'people', 'Explore the family', 'People, places and generations', ''),
             ('share.html', 'book', 'Share a memory', 'Add your photos and stories',
              ' <a class="fa-3x" href="add-date.html">or add an event</a>'),
             ('mysteries.html', 'glass', 'Help solve a mystery', 'Name faces and fill in the gaps', '')]
    lis = ''.join(f'<li><span class="fa-3i">{icon(ic, 34)}</span><span><a href="{h}">{t} <span aria-hidden="true">→</span></a>'
                  f'<small>{d}{x}</small></span></li>' for h, ic, t, d, x in items)
    return (f'<nav class="fa-three" aria-label="More ways in"><ul>{lis}</ul>'
            f'<p class="fa-review">{E(SITE["review_line"])}</p></nav>')


def recent_html():
    items = []
    for it in SITE.get('recent', [])[:3]:
        thumb = (f'<span class="fa-nthumb"><img src="{E(thumb_of(it["img"]))}" alt="" decoding="async" loading="lazy"></span>'
                 if cleared(it) else f'<span class="fa-nthumb fa-ico">{icon(it.get("icon", "doc"))}</span>')
        sub = ' · '.join(x for x in (E(it.get('date', '')), E(it.get('sub', ''))) if x)
        items.append(f'<li{battr(it)}><a href="{E(href(it["href"]))}">{thumb}<span class="fa-nt"><b>{E(it["title"])}</b>'
                     f'<small>{sub}</small></span></a></li>')
    if not items:
        return ''
    return (f'<section id="whats-new" class="fa-new" aria-labelledby="wn-h"><h2 id="wn-h" class="fa-h">Recently found</h2>'
            f'<ul class="fa-new-list">{"".join(items)}</ul></section>')


def foot_html():
    links = ['<a href="share-branches.html" class="ffs-whole">Share part of this Wheel</a>']
    if SITE.get('cover', True):
        links.append('<a href="#" class="fa-view-cover" hidden>View album cover</a>')
    if SITE.get('extras_link'):   # off since 14 Dec (Halley: pricing lives in the footer and the account page)
        links.append(f'<a href="{E(SITE["extras_link"])}">Get extras for your Wheel</a>')
    return f'<p class="fa-foot">{" ".join(links)}</p>'


FONT_FACES = ''.join(
    f'@font-face {{ font-family: "{fam}"; font-style: normal; font-weight: {w}; font-display: swap; src: url("fonts/{f}-{sub}-{w}-normal.woff2") format("woff2"); unicode-range: {rng}; }}\n'
    for fam, f, w in (('Caveat', 'caveat', 600), ('Courier Prime', 'courier-prime', 400))
    for sub, rng in (('latin-ext', 'U+0100-02BA, U+02BD-02C5, U+02C7-02CC, U+02CE-02D7, U+02DD-02FF, U+0304, U+0308, U+0329, U+1D00-1DBF, U+1E00-1E9F, U+1EF2-1EFF, U+2020, U+20A0-20AB, U+20AD-20C0, U+2113, U+2C60-2C7F, U+A720-A7FF'),
                     ('latin', 'U+0000-00FF, U+0131, U+0152-0153, U+02BB-02BC, U+02C6, U+02DA, U+02DC, U+0304, U+0308, U+0329, U+2000-206F, U+20AC, U+2122, U+2191, U+2193, U+2212, U+2215, U+FEFF, U+FFFD')))

CSS = '<style id="home-album-14dec-css">\n/* Home as the Living Family Album (Council + Halley, 14 Dec 2026). One design for every archive; only the data differs.\n   Palette: warm cream, burgundy, ochre, olive and orange (matches the 70s-warm Four Frogs brand direction). */\n' + FONT_FACES + r'''
.fa { --fa-cream: #f1e7cf; --fa-paper: #fbf4e4; --fa-burg: #6e2438; --fa-burg2: #8a3148; --fa-ochre: #e3a73a; --fa-olive: #a9b96a; --fa-red: #a8412b; --fa-orange: #d8772f; --fa-ink: #2f2228; --fa-mut: #5e4f55; }
.wrap.fa { max-width: 1180px; }
.fa main { max-width: 1180px; margin: 0 auto; }
.fa .fa-sr { position: absolute; width: 1px; height: 1px; margin: -1px; padding: 0; overflow: hidden; clip: rect(0 0 0 0); white-space: nowrap; border: 0; }
.fa .fa-top.fa-top-none { display: block; height: 0; padding: 0 !important; margin: 0 0 12px !important; border: 0; min-height: 0 !important; overflow: hidden; }   /* no empty band above the album (G1 QC: leftover space) */
.fa .fa-top { display: flex; flex-wrap: wrap; justify-content: center; align-items: baseline; gap: 2px 12px; text-align: center; padding: 8px 0 8px; }
.fa .fa-top h1 { font-family: "Playfair Display", Georgia, serif; font-size: clamp(1.25rem, 2.4vw, 1.6rem); line-height: 1.2; margin: 0; color: var(--fa-burg); }
.fa .fa-kicker { display: inline; font: 600 15px/1.4 Inter, system-ui, sans-serif; letter-spacing: .18em; text-transform: uppercase; color: var(--fa-mut); margin-bottom: 2px; }
.fa .fa-top .lede, .fa .fa-top .orient { flex-basis: 100%; margin: 4px auto 0; max-width: 72ch; font-size: .9375rem; line-height: 1.45; }
.fa .fa-h { font-family: "Playfair Display", Georgia, serif; font-size: 1.15rem; margin: 0 0 8px; color: var(--fa-burg); }
.fa-album { position: relative; margin: 0 0 10px; }
/* The book: a burgundy leather cover, cream pages, a ring spine, coloured tabs on the right edge. */
.fa-book { position: relative; display: grid; grid-template-columns: minmax(0, 1fr) auto; background: linear-gradient(#6b2236, #6b2236); border-radius: 14px; padding: 12px 0 12px 12px;
  box-shadow: 0 14px 32px rgba(60, 24, 34, .32), inset 0 0 0 2px rgba(255, 255, 255, .05); }
.fa-pages { min-width: 0; }
.fa-spread { display: grid; grid-template-columns: minmax(0, 1fr) 30px minmax(0, 1fr); min-height: 400px; border-radius: 6px; overflow: hidden; background: var(--fa-cream); color: var(--fa-ink);
  box-shadow: 3px 0 0 #efe2c4, 6px 0 0 #e6d6b3; }
.fa-spread + .fa-spread { margin-top: 12px; }
.fa-js .fa-spread { display: none; margin-top: 0; }
.fa-js .fa-spread.fa-on { display: grid; }
.fa-left { display: flex; flex-wrap: wrap; align-content: center; justify-content: center; align-items: flex-start; gap: 12px 16px; padding: 18px 20px; min-width: 0;
  background: var(--fa-cream); }
.fa-spine { background: #d9c69c;
  background-image: radial-gradient(ellipse 11px 4px at 50% 50%, #c99a45 0 64%, transparent 66%), linear-gradient(#d9c69c, #d9c69c);
  background-size: 30px 20px, 100% 100%; background-repeat: repeat-y, no-repeat; }
.fa-right { display: flex; flex-direction: column; justify-content: center; align-items: flex-start; padding: 18px 26px 16px 20px; min-width: 0;
  background: var(--fa-cream); }
/* Photographs with black photo corners, a slight tilt and a handwritten caption. */
.fa-pf { margin: 0; max-width: 100%; display: flex; flex-direction: column; align-items: center; }
.fa-ph { position: relative; display: block; background: #fffdf6; padding: 8px; box-shadow: 0 3px 8px rgba(40, 20, 20, .25); }
.fa-ph img { display: block; max-width: 100%; height: auto; }
.fa-ph::before { content: ""; position: absolute; inset: -3px; pointer-events: none;
  background: linear-gradient(135deg, #2c2424 50%, transparent 50%) top left / 22px 22px no-repeat,
              linear-gradient(225deg, #2c2424 50%, transparent 50%) top right / 22px 22px no-repeat,
              linear-gradient(45deg, #2c2424 50%, transparent 50%) bottom left / 22px 22px no-repeat,
              linear-gradient(315deg, #2c2424 50%, transparent 50%) bottom right / 22px 22px no-repeat; opacity: .88; }
.fa-ph:focus-visible { outline: 3px solid var(--fa-burg); outline-offset: 4px; }
.fa-big { flex: 1 1 100%; }
.fa-big .fa-ph img { max-height: min(300px, 36vh); }
.fa-mid { flex: 0 1 46%; }
.fa-mid .fa-ph img { max-height: 210px; }
.fa-pf.fa-small { flex: 0 1 38%; }
.fa-pf.fa-small .fa-ph img { max-height: 150px; }
.fa-tl .fa-ph { transform: rotate(-1.2deg); } .fa-tr .fa-ph { transform: rotate(1deg); }
.fa-hand { font-family: "Caveat", "Segoe Print", "Bradley Hand", cursive; font-weight: 600; font-size: 1.45rem; line-height: 1.15; color: #3b2a30; margin: 8px 4px 0; text-align: center; }
/* A typed record card: for spreads with no picture, and beside a document. */
.fa-rec { flex: 1 1 100%; max-width: 440px; background: var(--fa-paper); border: 1px solid #dccba6; box-shadow: 0 2px 5px rgba(40, 20, 20, .14); padding: 14px 18px 12px; transform: rotate(.4deg); }
.fa-only-rec .fa-rec { transform: rotate(-.6deg); padding: 20px 24px 16px; }
.fa-rec-t { font: 700 1.05rem/1.3 "Playfair Display", Georgia, serif; margin: 0 0 6px; color: var(--fa-burg); }
.fa-rec dl { margin: 0; }
.fa-rec dl div { display: grid; grid-template-columns: minmax(6.5em, 36%) minmax(0, 1fr); gap: 10px; padding: 5px 0; border-bottom: 1px dashed #d6c39c; }
.fa-rec dt { color: var(--fa-mut); font-size: .9375rem; }
.fa-rec dd { margin: 0; font-family: "Courier Prime", "Courier New", monospace; font-size: 1.02rem; overflow-wrap: anywhere; }
.fa-rec-s { margin: 8px 0 0; font-size: .9375rem; color: var(--fa-mut); }
.fa-rec-w { text-align: center; } .fa-rec-w svg { width: 100%; max-width: 340px; height: auto; }
/* The story: a typed card taped to the page. */
.fa-card { position: relative; background: var(--fa-paper); border: 1px solid #e0cfab; box-shadow: 0 3px 10px rgba(40, 20, 20, .14); padding: 22px 24px 20px; max-width: 34rem; width: 100%; }
.fa-card::before { content: ""; position: absolute; top: -11px; left: 22px; width: 74px; height: 22px; background: rgba(226, 210, 170, .78); transform: rotate(-4deg); box-shadow: 0 1px 2px rgba(0, 0, 0, .08); }
.fa-eyebrow { font: 600 15px/1.4 Inter, system-ui, sans-serif; letter-spacing: .12em; text-transform: uppercase; color: var(--fa-mut); margin: 0 0 4px; }
.fa-card h2 { font-family: "Caveat", "Segoe Print", cursive; font-weight: 600; font-size: clamp(2rem, 3vw, 2.5rem); line-height: 1.02; color: var(--fa-burg); margin: 0 0 8px; padding-bottom: 8px; border-bottom: 1.5px solid #c9b48a; outline: none; }
.fa-text { margin: 0 0 12px; font-family: "Courier Prime", "Courier New", monospace; font-size: 1.02rem; line-height: 1.5; }
.fa-q { margin: 0 0 10px; font-weight: 600; }
.fa-acts { margin: 4px 0 0; }
.fa .fa-btn { display: inline-flex; align-items: center; gap: 8px; min-height: 48px; padding: 0 20px; border-radius: 10px; background: var(--fa-red); color: #fff; font: 600 1.05rem/1.2 "Playfair Display", Georgia, serif; text-decoration: none; box-shadow: 0 2px 0 #7d3021; }
.fa .fa-btn:hover { background: #8e3826; }
.fa-tag { margin: -14px 8px 0 auto; position: relative; font-family: "Caveat", cursive; font-weight: 600; font-size: 1.35rem; color: #3b2a30; background: var(--fa-paper); padding: 4px 14px; border: 1px solid #e0cfab; box-shadow: 0 2px 4px rgba(40, 20, 20, .12); transform: rotate(-5deg); }
.fa ul.fa-links { list-style: none; margin: 10px 0 0; padding: 0; display: flex; flex-wrap: wrap; column-gap: 18px; }
.fa ul.fa-links a { display: inline-flex; align-items: center; min-height: 44px; font-weight: 600; color: var(--fa-ink); text-underline-offset: 4px; }
.fa :is(.fa-btn, ul.fa-links a, .fa-bar button, .fa-th, .fa-open, .fa-foot a, .fa-new-list a, .fa-three a):focus-visible { outline: 3px solid var(--fa-burg); outline-offset: 2px; }
/* Coloured tabs on the right edge: each turns to its spread. */
.fa-th.fa-ccal { background: var(--fa-burg); color: #fff; }
.fa-cal .fa-left { display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 18px; }
.fa-leaf { display: flex; flex-direction: column; align-items: center; width: 170px; border-radius: 10px; overflow: hidden; background: #fffdf6; color: #2a1a12;
  text-decoration: none; box-shadow: 0 3px 0 #d9c9a6, 0 8px 18px rgba(60, 30, 10, .18); transform: rotate(-2deg); }
.fa-leaf-mo { align-self: stretch; text-align: center; background: var(--fa-burg); color: #fff; font: 600 15px/1 Inter, system-ui, sans-serif; letter-spacing: .2em; text-transform: uppercase; padding: 9px 0 8px; }
.fa-leaf-dd { font: 700 72px/1 "Playfair Display", Georgia, serif; padding: 14px 0 2px; font-variant-numeric: lining-nums; }
.fa-leaf-dd span { display: block; }
.fa-leaf-wd { font: 600 1.15rem/1.2 Caveat, "Segoe Print", cursive; color: #6b5444; padding: 0 0 12px; }
.fa-leaf:hover, .fa-leaf:focus-visible { box-shadow: 0 3px 0 #d9c9a6, 0 10px 22px rgba(60, 30, 10, .26); }
.fa-leaf:focus-visible { outline: 3px solid var(--fa-burg); outline-offset: 3px; }
.fa-month { width: min(100%, 300px); }
.fa-month[hidden] { display: none; }
.fa-month-h { font: 600 15px/1.3 Inter, system-ui, sans-serif; letter-spacing: .14em; text-transform: uppercase; color: #6b5444; margin: 0 0 6px; }
.fa-month ul { list-style: none; margin: 0; padding: 0; }
.fa-month li + li { margin-top: 2px; }
.fa-month li a { display: inline-block; min-height: 24px; padding: 2px 0; }
.fa-month a { color: #2a1a12; font: 400 .95rem/1.4 Inter, system-ui, sans-serif; text-decoration: underline; text-decoration-color: #b9a88c; text-underline-offset: .25em; }
.fa-month b { font-weight: 600; margin-right: 4px; }
.fa-month-s { color: #6b5444; font: 400 .9375rem/1.4 Inter, system-ui, sans-serif; margin-left: 6px; }
.fa #otd.fa-otd { display: block; max-width: none; margin: 4px 0 14px; padding: 0; border: 0; background: none; }
.fa #otd.fa-otd .ln { display: block !important; margin: 0 0 8px !important; padding-left: 15px; font: 400 15px/1.45 Inter, system-ui, sans-serif; }
.fa #otd.fa-otd .ln i { margin-left: -15px; }
/* FQC-015: notebook rules under the calendar lines, and a small date block in the gutter (no extra frame) */
.fa-cal #otd.fa-otd { background: repeating-linear-gradient(to bottom, transparent 0 27px, rgba(90, 120, 160, .2) 27px 28px); }
.fa-cal #otd.fa-otd .ln { margin: 0 !important; line-height: 28px; }
.fa-cal .fa-spine { display: flex; align-items: center; justify-content: center; }
.fa-gdate { display: block; width: 26px; padding: 4px 0 3px; background: #fffdf6; border: 1px solid #d9c9a6; border-radius: 4px; text-align: center; color: #6b5444;
  font: 600 15px/1.1 Inter, system-ui, sans-serif; letter-spacing: .04em; text-transform: uppercase; box-shadow: 0 1px 2px rgba(60, 30, 10, .15); }
.fa-gdate:empty { display: none; }
.fa-gdate b { display: block; font: 700 15px/1.1 "Playfair Display", Georgia, serif; color: var(--fa-burg); letter-spacing: 0; }
.fa-alt[hidden], .fa-left > .fa-rec[hidden] { display: none; }
.fa-rec-p { margin: 0 0 6px; font-size: .95rem; line-height: 1.4; }
.fa-tabs { padding: 6px 0; }
.fa-tabs[hidden] { display: none; }
.fa-tabs ul { list-style: none; margin: 0; padding: 0; display: flex; flex-direction: column; gap: 5px; height: 100%; }
.fa-tabs li { flex: 1 1 0; display: flex; }
.fa-th { flex: 1; display: flex; flex-direction: column; align-items: center; justify-content: center; gap: 4px; width: 112px; min-height: 58px; padding: 6px 10px 6px 14px; margin-left: -4px;
  border: 0; border-radius: 0 14px 14px 0; cursor: pointer; font: 700 .95rem/1.15 "Playfair Display", Georgia, serif; text-align: center; box-shadow: 2px 2px 4px rgba(0, 0, 0, .2); transition: transform .15s; }
.fa-th.fa-c0 { background: var(--fa-ochre); color: #3a2410; } .fa-th.fa-c1 { background: var(--fa-olive); color: #23260b; }
.fa-th.fa-c2 { background: var(--fa-red); color: #fff; } .fa-th.fa-c3 { background: var(--fa-orange); color: #2e1608; } .fa-th.fa-c4 { background: #c9a27a; color: #2e1a0c; }
.fa-th[aria-current="true"] { transform: translateX(10px); box-shadow: 4px 3px 6px rgba(0, 0, 0, .3), inset 0 0 0 3px rgba(255, 253, 246, .9); }
/* FQC-013: the open page's tab is marked by more than colour: it stands out, has a cream edge and an underlined name */
.fa-th[aria-current="true"] span { text-decoration: underline; text-decoration-thickness: 2px; text-underline-offset: 4px; }
/* Under the book: round Previous / Next, a dot for each spread, and a handwritten nudge. */
.fa-bar { display: flex; align-items: center; justify-content: center; gap: 12px; padding: 12px 0 2px; }
.fa-bar[hidden] { display: none; }
.fa-bar button.fa-prev, .fa-bar button.fa-next { width: 48px; height: 48px; border-radius: 50%; border: 1.5px solid #b79c6a; background: #f1e4c4; color: var(--fa-burg); font: 700 26px/1 Georgia, serif; cursor: pointer; box-shadow: 0 2px 3px rgba(0, 0, 0, .12); }
/* FQC-013: Next names the page it turns to */
.fa-bar button.fa-next { width: auto; min-height: 48px; height: auto; border-radius: 24px; padding: 4px 12px 4px 18px; display: inline-flex; align-items: center; justify-content: space-between; gap: 10px; text-align: left; }
.fa-nx { font: 600 1rem/1.25 Inter, system-ui, sans-serif; }
.fa-nx-a { font: 700 26px/1 Georgia, serif; }
.fa-bar button:disabled { opacity: .4; cursor: default; }
.fa-dots { display: inline-flex; gap: 0; }
.fa-dot { width: 28px; height: 44px; border: 0; background: none; cursor: pointer; position: relative; }
.fa-dot::after { content: ""; position: absolute; left: 50%; top: 50%; width: 13px; height: 13px; margin: -6.5px 0 0 -6.5px; border-radius: 50%; background: #d6c49c; }
.fa-dot[aria-current="true"]::after { background: var(--fa-burg); width: 17px; height: 17px; margin: -8.5px 0 0 -8.5px; }
.fa-dot:focus-visible { outline: 3px solid var(--fa-burg); outline-offset: -6px; border-radius: 8px; }
.fa-live { position: absolute; width: 1px; height: 1px; overflow: hidden; clip: rect(0 0 0 0); white-space: nowrap; margin: 0; }
/* The cover: first visit, or View album cover. */
.fa-cover { background: linear-gradient(#6b2236, #6b2236); border-radius: 14px; min-height: 424px; padding: 28px; display: flex; align-items: center; justify-content: center; box-shadow: 0 14px 32px rgba(60, 24, 34, .32);
  background-image: repeating-linear-gradient(45deg, rgba(255, 255, 255, .025) 0 2px, transparent 2px 5px), linear-gradient(#6b2236, #6b2236); }
.fa-cover[hidden] { display: none; }
.fa-covered .fa-book, .fa-covered .fa-bar { display: none; }
/* Not .fa-cover-pic: ff-pictures.js fits that class into a small fixed frame.
   Halley's card, 2 Jan 2027, "Big picture beside the family name": --ch is the picture's height, --ar its shape.
   The whole photo always shows (Halley 19 Dec "bad cropping"). Side by side on a computer, picture on top on a phone. */
.fa-cover { --ch: 320px; }
.fa-cover-in { box-sizing: border-box; width: 100%; display: flex; align-items: center; justify-content: center; gap: 36px; text-align: center; border: 2px solid rgba(217, 164, 65, .6); border-radius: 8px; padding: 22px 28px; }
.fa-cover-photo { flex: 0 1 auto; display: block; position: relative; box-sizing: border-box; width: min(calc(var(--ch) * var(--ar, 1.4) + 20px), 520px); background: #fffdf6; padding: 10px; transform: rotate(-1deg); }
.fa-cover-photo img { display: block; width: 100%; height: auto; aspect-ratio: var(--ar, 1.4); object-fit: contain; }
.fa-cover-w { flex: 1 1 0; min-width: 15rem; max-width: 30rem; }
.fa-cover-w .fa-cover-t { text-wrap: balance; }
@media (max-width: 1124px) { html.ff-big .fa-cover-photo { max-width: 300px; } }
.fa-cover-k { margin: 0; font: 600 15px/1.4 Inter, system-ui, sans-serif; letter-spacing: .18em; text-transform: uppercase; color: #ecc97a; }
.fa-cover-t { margin: 6px 0 18px; font: 700 clamp(1.5rem, 3.4vw, 2.3rem)/1.15 "Playfair Display", Georgia, serif; color: #f2d58f; text-shadow: 0 1px 0 rgba(0, 0, 0, .45), 0 -1px 0 rgba(255, 255, 255, .12); }
.fa-open { min-height: 48px; padding: 0 24px; border-radius: 10px; border: 0; background: var(--fa-ochre); color: #2e1a0c; font: 700 16px/1 Inter, system-ui, sans-serif; cursor: pointer; }
/* Page-turn effect: only for those who have not asked for less motion. */
@media (prefers-reduced-motion: no-preference) {
  html:not(.ff-calm) .fa-spread.fa-fwd { animation: fa-fwd .32s ease-out; transform-origin: left center; }
  html:not(.ff-calm) .fa-spread.fa-back { animation: fa-back .32s ease-out; transform-origin: right center; }
  html:not(.ff-calm) .fa-th { transition: transform .15s; }
}
@keyframes fa-fwd { from { opacity: .35; transform: perspective(1400px) rotateY(-7deg); } to { opacity: 1; transform: none; } }
@keyframes fa-back { from { opacity: .35; transform: perspective(1400px) rotateY(7deg); } to { opacity: 1; transform: none; } }
html.ff-calm .fa-ph, html.ff-calm .fa-rec, html.ff-calm .fa-th { transform: none; transition: none; }
/* Below the album: the quiet three-item row, On this day, Recently found, the bottom row. */
.fa-three { margin: 14px 0 12px; border-top: 1px solid #e2d3b2; border-bottom: 1px solid #e2d3b2; padding: 10px 0 6px; }
.fa-three ul { list-style: none; margin: 0; padding: 0; display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); }
.fa-three li { display: flex; gap: 12px; align-items: center; padding: 6px 16px; }
.fa-three li + li { border-left: 1px solid #e2d3b2; }
.fa-3i { flex: none; color: var(--fa-burg); }
.fa-three a { display: inline-flex; align-items: center; min-height: 36px; font: 700 1.1rem/1.2 "Playfair Display", Georgia, serif; color: var(--fa-burg); text-decoration: none; }
.fa-three a:hover { text-decoration: underline; }
.fa-three small { display: block; font-size: .9375rem; color: var(--fa-mut); }
.fa-three small a.fa-3x { font: 600 .9375rem/1.2 Inter, system-ui, sans-serif; color: inherit; text-decoration: underline; text-underline-offset: 3px; min-height: 24px; }
.fa-review { margin: 4px 0 0; text-align: center; font-size: .9375rem; color: var(--fa-mut); }
.fa #otd { margin: 0 0 12px; max-width: none; padding: 6px 12px; }
.fa #otd .lines .ln:not(:first-child) { display: none !important; }
.fa-new { margin: 0 0 12px; }
.fa .fa-new-list { list-style: none; margin: 0; padding: 0; display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 0 28px; }
.fa .fa-new-list a { display: flex; gap: 10px; align-items: center; min-height: 56px; padding: 6px 10px 6px 0; border-top: 1px solid #c9b48a; color: inherit; text-decoration: none; }
.fa .fa-nthumb { flex: none; width: 48px; height: 48px; border-radius: 6px; overflow: hidden; background: #efe3c6; display: flex; align-items: center; justify-content: center; color: var(--fa-burg); }
.fa .fa-nthumb img { width: 100%; height: 100%; object-fit: cover; }
.fa .fa-nt { display: flex; flex-direction: column; min-width: 0; }
.fa .fa-nt b { font-weight: 600; text-decoration: underline; text-underline-offset: 3px; text-decoration-thickness: 1px; }
.fa .fa-nt small { color: var(--fa-mut); font-size: .9375rem; }
.fa .fa-foot { display: flex; flex-wrap: wrap; justify-content: center; column-gap: 20px; margin: 4px 0 20px; font-size: .9375rem; color: var(--fa-mut); }
.fa .fa-foot a { color: inherit; display: inline-flex; min-height: 44px; align-items: center; }
.fa .fa-foot a[hidden] { display: none; }
html body:has(.fa-album) .fam-phone { display: none !important; } /* the header's Exploring bar already chooses the family */
@media (max-width: 899px) {
  .fa-cal .fa-right { order: -1; }
  .fa-cal .fa-left { flex-direction: row; flex-wrap: wrap; align-items: flex-start; gap: 14px; }
  .fa-leaf { width: 104px; } .fa-leaf-dd { font-size: 46px; padding-top: 8px; } .fa-leaf-mo { font-size: 15px; padding: 6px 0 5px; } .fa-leaf-wd { font-size: 1rem; padding-bottom: 8px; }
  .fa-month { flex: 1 1 160px; }
  .fa .fa-top { display: block; padding: 8px 0 6px; text-align: left; }
  .fa .fa-kicker { display: block; }
  .fa .fa-top h1 { font-size: 1.05rem; }
  .fa .fa-top .lede, .fa .fa-top .orient { margin-left: 0; }
  .fa-book { display: block; padding: 8px; border-radius: 10px; }
  .fa-tabs { display: none !important; }
  .fa-album { display: flex; flex-direction: column; }
  .fa-bar { order: -1; padding: 0 0 8px; }
  .fa-spread { grid-template-columns: minmax(0, 1fr); min-height: 0; box-shadow: none; }
  .fa-spine { display: none; }
  .fa-left, .fa-right { background: var(--fa-cream); }
  .fa-left { padding: 16px 14px 6px; gap: 10px 12px; }
  .fa-right { padding: 10px 12px 14px; }
  .fa-only-rec .fa-left { order: 2; padding: 0 14px 16px; } /* a typed record: the story and its button first */
  .fa-card { padding: 18px 16px 16px; }
  .fa-big .fa-ph img { max-height: 34vh; }
  .fa-mid .fa-ph img { max-height: 22vh; } .fa-pf.fa-small .fa-ph img { max-height: 18vh; }
  .fa-hand { font-size: 1.3rem; }
  .fa-text { font-size: 1rem; }
  .fa-three ul, .fa .fa-new-list { grid-template-columns: minmax(0, 1fr); }
  .fa-three li + li { border-left: 0; border-top: 1px solid #e2d3b2; }
  .fa-cover { min-height: 340px; padding: 18px; --ch: 200px; }
  .fa-cover-in { flex-direction: column; gap: 14px; padding: 20px 16px; }
  .fa-cover-photo { max-width: 100%; padding: 6px; width: min(calc(var(--ch) * var(--ar, 1.4) + 12px), 100%); }
  .fa-cover-w { flex: none; min-width: 0; width: 100%; }
}
/* G1 QC 15 Dec: the cover gets shorter when space is tight, so "Open the album" stays in view above the phone tabs
   and the Tell us button (805 x 596, 320 x 568, Bigger text, a phone on its side). */
@media (max-height: 760px), (max-width: 480px) {
  .fa-cover { min-height: 0; padding: 12px; --ch: 200px; }
  .fa-cover-in { padding: 14px 16px; }
  .fa-cover-k { font-size: 15px; }
  .fa-cover-t { margin: 4px 0 12px; font-size: clamp(1.2rem, 3vw, 1.7rem); }
}
@media (min-height: 640px) and (max-height: 760px) and (min-width: 761px) { .fa-cover { --ch: 260px; } }
@media (max-height: 760px) and (max-width: 720px) { .fa-cover { --ch: 130px; } }
@media (max-width: 480px) { html.ff-big .fa-cover { --ch: 120px; } }   /* Open stays clear of the phone tabs */
@media (max-height: 520px), (max-width: 480px) and (max-height: 639px) {
  .fa-cover-photo { display: none; }
}
@media (max-height: 700px) { html.ff-big .fa-cover-photo { display: none; } }
@media (max-height: 600px) and (max-width: 480px) { html.ff-big .fa-cover-k { display: none; } }
@media (max-height: 420px) {   /* a phone on its side: the family name is in the header already, so the cover is just the way in */
  .fa-cover { padding: 8px; }
  .fa-cover-k { display: none; }
  .fa-cover-t { font-size: 1.1rem; margin: 0 0 8px; }
  .fa-cover-in { padding: 8px 14px; }
  html.ff-big .fa-cover-t { display: none; }
  html.ff-big .fa-cover { padding: 0; }   /* 06 F-hm-a: with Bigger text under a two-line example banner, Open stays clear of the phone tabs */
  html.ff-big .fa-cover-in { padding: 0 14px; }
  html.ff-big .fa .fa-top.fa-top-none { margin-bottom: 0 !important; }
  html.ff-big .fa-open { min-height: 36px; height: 36px; }   /* 36 px at the Bigger-text zoom is a 45 px target */
}
@media (max-width: 599px) {   /* FQC-013 on phones: Previous left, the named Next right, the dots under them */
  .fa-bar { flex-wrap: wrap; justify-content: space-between; row-gap: 0; }
  .fa-dots { order: 3; flex-basis: 100%; justify-content: center; }
  .fa-bar button.fa-next { flex: 1 1 0; min-width: 0; }   /* fills the row, so it keeps one place and size on every page */
}
@media (max-width: 480px) {
  .fa-left { padding: 12px 10px 4px; }
  .fa-rec, .fa-only-rec .fa-rec { padding: 12px 14px 10px; }
  .fa-rec dl div { grid-template-columns: minmax(5.5em, 34%) minmax(0, 1fr); gap: 8px; }
  .fa-pf.fa-mid, .fa-pf.fa-small { flex-basis: 100%; }
  .fa .fa-btn { padding: 0 14px; }
  .fa-bar { gap: 6px; }
}
@media (prefers-reduced-motion: reduce) { .fa-ph, .fa-rec, .fa-tag { transform: none !important; } }
</style>'''


SHARE_PAGE_MAIN = '''<main class="fd-share" id="main">
  <style id="share-branches-css">
  .fd-share { max-width: 760px; margin: 0 auto; padding: 14px 16px 40px; }
  .fd-share h1 { font: 600 20px/1.3 Inter, system-ui, sans-serif; margin: 0 0 12px; }
  .fd-share > p a { display: inline-flex; align-items: center; min-height: 44px; }
  </style>
  <h1>Share part of this Wheel</h1>
  <div data-ffs-picker></div>
  <p><a href="index.html">Back to the home page</a></p>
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
    # "On this day" now lives on the album's Calendar page; the old box under the album is gone (Halley, 14 Dec 2026)
    intro = ''.join(re.findall(r'<p class="(?:lede|orient)">.*?</p>', keep, re.S)) if SITE.get('keep_intro') else ''
    foot_note = re.search(r'<footer>.*?</footer>', keep, re.S)
    body = (f'{START}\n<div class="wrap fa">\n  <main>\n'
            # Halley, 14 Dec 2026: no title band above the album ("remove this header"). The h1 stays for screen
            # readers, for branch-share.js to retitle on share links and for the site header's name; it is not shown.
            f'<header class="top fa-top{"" if intro else " fa-top-none"}"><h1 class="fa-sr">{E(SITE["family"])}</h1>{intro}</header>\n'
            f'{album_html()}\n{three_html()}\n{recent_html()}\n{foot_html()}\n  </main>\n'
            + (foot_note.group(0) + '\n' if foot_note else '') + f'</div>\n{CSS}\n{ALBUM_JS}\n{CAL_JS}\n{END}\n')
    out = page[:a] + body + page[b:]
    out = re.sub(r'<script src="discoveries-home\.js"></script>\s*<script>\s*/\* Fun fact of the day:.*?</script>\n', '', out, flags=re.S)
    out = out.replace("  document.getElementById('otd').hidden = false;\n})();",
                      "  if (ev.length) document.getElementById('otd').hidden = false;\n})();")
    return out


def build_share(share_src):
    head = share_src[:share_src.index('<main')]
    head = re.sub(r'<meta http-equiv="Content-Security-Policy"[^>]*>\n?', '', head)
    head = re.sub(r'<script id="share-to-add-31dec">.*?</script>\n?', '', head, flags=re.S)   # share.html forwards to Add something; this page must not
    head = re.sub(r'<title>[^<]*</title>', '<title>Share part of this Wheel: ' + E(SITE['family']) + '</title>', head, count=1)
    return head + SHARE_PAGE_MAIN + '</body>\n</html>\n'


FONTS = ('caveat-latin-600-normal.woff2', 'caveat-latin-ext-600-normal.woff2', 'CAVEAT-LICENSE.txt',
         'courier-prime-latin-400-normal.woff2', 'courier-prime-latin-ext-400-normal.woff2', 'COURIER-PRIME-LICENSE.txt')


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

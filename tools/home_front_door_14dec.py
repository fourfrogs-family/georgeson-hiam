#!/usr/bin/env python3
"""Home as a family front door (Council homepage review, 14 Dec 2026). Same file in all three archives.

Rebuilds the body of index.html (everything inside <div class="wrap">) as:
  family name title -> one featured item (photo, story or the Family Wheel) -> four ways in
  (Family Wheel, Map of moves, Timeline, Finds) -> Recently added (each with a real destination;
  the full dated log folds away below) -> one "Have something to add?" invitation with one open question
  -> a quiet row (Share just some branches, Get extras for your Wheel).
It also writes share-branches.html, the new home of the branch-share link maker (taken off Home),
and keeps the On this day strip hidden on days with nothing recorded.

Per-archive words and items live in tools/home_front_door_site.json. Pictures are fail-closed: a photo
feature or a thumbnail is used only when its entry carries a "cleared" record (who checked permission and
caption, and when). Otherwise the next feature in the list is used, or the Family Wheel, and recent items
show an icon. --preview lets uncleared pictures through with a visible "Not cleared yet" tag, for review
copies only (never commit a --preview build).

Usage: python3 tools/home_front_door_14dec.py [--check] [--preview] [--layout equal|lead] [--out FILE] [--site JSON]
Idempotent: the rebuilt block sits between <!-- FRONT-DOOR-14DEC --> markers and is regenerated each run.
Re-run after changing discoveries-data.js (story links use the Bookshelf's book number) or the site json.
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
PREVIEW = '--preview' in ARGS


def arg(name, default=None):
    return ARGS[ARGS.index(name) + 1] if name in ARGS and ARGS.index(name) + 1 < len(ARGS) else default


LAYOUT = arg('--layout')
OUT = arg('--out')
E = lambda t: html.escape(str(t), quote=True)
START, END = '<!-- FRONT-DOOR-14DEC -->', '<!-- /FRONT-DOOR-14DEC -->'


def rd(p):
    with open(os.path.join(ROOT, p), encoding='utf-8') as f:
        return f.read()


SITE = json.loads(rd(arg('--site', 'tools/home_front_door_site.json')))
LAYOUT = LAYOUT or SITE.get('layout', 'equal')
assert LAYOUT in ('equal', 'lead'), LAYOUT


def stories():
    """The Bookshelf list in its own order (book=N is its index)."""
    js = "global.window={};eval(require('fs').readFileSync(process.argv[1],'utf8'));" \
         "process.stdout.write(JSON.stringify((window.DISCOVERY_STORIES||[]).map(s=>({t:s.t,y:s.y,d:s.d}))))"
    p = os.path.join(ROOT, 'discoveries-data.js')
    if not os.path.exists(p):
        return []
    return json.loads(subprocess.run(['node', '-e', js, p], capture_output=True, text=True, check=True).stdout)


STORIES = stories()


def book(title):
    for i, s in enumerate(STORIES):
        if s['t'] == title:
            return i, s
    raise SystemExit(f'story not on the Bookshelf any more: {title!r} (update tools/home_front_door_site.json)')


def picture_ok(item):
    """A picture may show only with a clearance record, and only if the file is in the archive."""
    img = item.get('img')
    if not img:
        return False
    if not os.path.exists(os.path.join(ROOT, img.lstrip('./'))):
        raise SystemExit(f'picture not in the archive: {img}')
    c = item.get('cleared') or {}
    return bool(c.get('by') and c.get('date')) or PREVIEW


def not_cleared_tag(item):
    c = item.get('cleared') or {}
    return '' if (c.get('by') and c.get('date')) else '<span class="fd-flag">Not cleared yet: review copy only</span>'


def people(pp):
    return ', '.join(f'<a href="wheel.html?person={E(pid)}">{E(n)}</a>' for n, pid in pp)


ICONS = {
    'photo': '<path d="M4 7h3l2-2.5h6L17 7h3v12H4z"/><circle cx="12" cy="13" r="3.5"/>',
    'story': '<path d="M5 3v18M10 3v18M5 3h5M5 21h5M14.5 5.5l4.5-1.2 3.5 14-4.5 1.2z"/><path d="M2 21h20"/>',
    'doc': '<path d="M6 3h8l4 4v14H6z"/><path d="M14 3v4h4M9 12h6M9 16h6"/>',
    'person': '<circle cx="12" cy="8" r="4"/><path d="M4 21c1-4.5 4.5-6.5 8-6.5s7 2 8 6.5"/>',
    'ship': '<path d="M3 16h18l-3 5H6z"/><path d="M12 3v11M12 4l6 8h-6"/>',
}


def icon(k, size=22):
    return (f'<svg viewBox="0 0 24 24" width="{size}" height="{size}" fill="none" stroke="currentColor" stroke-width="2" '
            f'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{ICONS.get(k, ICONS["doc"])}</svg>')


def first_sentences(text, limit=230):
    text = re.sub(r'\s+', ' ', text or '').strip()
    if len(text) <= limit:
        return text
    cut = text[:limit]
    i = max(cut.rfind('. '), cut.rfind('? '), cut.rfind('! '))
    return cut[:i + 1] if i > 60 else cut.rsplit(' ', 1)[0] + '…'


def card_svgs(page):
    """Reuse the Home cards' own drawings (Wheel, map, timeline) so the pictures stay one design."""
    out = {}
    for href, key in (('wheel.html', 'wheel'), ('storymap.html', 'map'), ('storymap.html?view=timeline', 'timeline')):
        m = re.search(r'<a class="card[^"]*" href="' + re.escape(href) + r'"[^>]*>\s*(<svg.*?</svg>)', page, re.S)
        if m:
            out[key] = m.group(1)
    return out


FINDS_SVG = ('<svg viewBox="0 0 300 150" aria-hidden="true"><g transform="translate(150 78)">'
             '<rect x="-112" y="-52" width="86" height="104" rx="6" fill="#fff" stroke="#D9D2C4" stroke-width="3" transform="rotate(-8)"/>'
             '<rect x="-104" y="-44" width="70" height="62" rx="3" fill="#7A3E5C" opacity=".35" transform="rotate(-8)"/>'
             '<rect x="-36" y="-60" width="72" height="118" rx="4" fill="#3B5B8C" opacity=".55"/>'
             '<rect x="-26" y="-44" width="52" height="6" rx="3" fill="#fff" opacity=".8"/>'
             '<rect x="30" y="-50" width="84" height="100" rx="4" fill="#fff" stroke="#D9D2C4" stroke-width="3" transform="rotate(7)"/>'
             '<g stroke="#8C5A2B" stroke-width="5" stroke-linecap="round" opacity=".55" transform="rotate(7)">'
             '<path d="M44 -30h56M44 -14h56M44 2h40M44 18h50"/></g></g></svg>')

WHEEL_FALLBACK = {'kind': 'wheel'}


def feature_html(cards):
    out = []
    for f in SITE.get('feature', []) + [WHEEL_FALLBACK]:
        h = one_feature(f, cards)
        if h:
            if f.get('b'):
                h = h.replace('<section class="fd-feat', f'<section data-b="{E(f["b"])}" class="fd-feat', 1)
            if out:
                h = h.replace('class="fd-feat ', 'class="fd-feat fd-off ', 1)
            out.append(h.replace(' id="fd-feat-h"', f' id="fd-feat-h{len(out) or ""}"').replace('aria-labelledby="fd-feat-h"', f'aria-labelledby="fd-feat-h{len(out) or ""}"'))
    return ''.join(out) + FEATURE_PICK


# On a share link (branch-share.js hides other branches' [data-b]) the first feature may be hidden: show the next one
FEATURE_PICK = '''<script id="fd-feature-pick">(function () {
  var fs = document.querySelectorAll('.fd-feat'), shown = false;
  for (var i = 0; i < fs.length; i++) {
    fs[i].classList.remove('fd-off');
    if (shown || getComputedStyle(fs[i]).display === 'none') fs[i].classList.add('fd-off'); else shown = true;
  }
})();</script>'''


def one_feature(f, cards):
    k = f['kind']
    if k == 'photo':
        if not picture_ok(f):
            return ''
        i, s = book(f['story']) if f.get('story') else (None, None)
        read = f'discoveries.html?view=stories&amp;book={i}' if i is not None else f.get('href', 'discoveries.html')
        acts = f'<a class="fd-btn fd-primary" href="{read}">{E(f.get("action", "Read the story"))}</a>'
        if f.get('wheel'):
            acts += f'<a class="fd-btn" href="wheel.html?person={E(f["wheel"][1])}">{E(f["wheel"][0])} on the Wheel</a>'
        return (f'<section class="fd-feat fd-photo" aria-labelledby="fd-feat-h">'
                f'<a class="fd-pic" href="{read}" tabindex="-1" aria-hidden="true"><img src="{E(f["img"])}" alt="" decoding="async"></a>'
                f'<div class="fd-say"><p class="fd-eyebrow">{E(f.get("eyebrow", "From the family album"))}{(" · " + E(f["year"])) if f.get("year") else ""}</p>'
                f'<h2 id="fd-feat-h">{E(f["title"])}</h2>{not_cleared_tag(f)}'
                f'<p class="fd-cap"><span class="ff-sr-only">The photograph: </span>{E(f["caption"])}</p>'
                + (f'<p class="fd-who">{people(f["people"])}</p>' if f.get('people') else '')
                + f'<div class="fd-acts">{acts}</div></div></section>')
    if k == 'story':
        i, s = book(f['story'])
        text = f.get('text') or first_sentences(s.get('d'))
        acts = f'<a class="fd-btn fd-primary" href="discoveries.html?view=stories&amp;book={i}">Read the story</a>'
        if f.get('wheel'):
            acts += f'<a class="fd-btn" href="wheel.html?person={E(f["wheel"][1])}">{E(f["wheel"][0])} on the Wheel</a>'
        return (f'<section class="fd-feat fd-story" aria-labelledby="fd-feat-h"><div class="fd-say">'
                f'<p class="fd-eyebrow">A family story · {E(s.get("y", ""))}</p>'
                f'<h2 id="fd-feat-h">{E(s["t"])}</h2><p class="fd-cap">{E(text)}</p>'
                f'<div class="fd-acts">{acts}</div></div></section>')
    if k == 'wheel':
        return (f'<section class="fd-feat fd-wheel" aria-labelledby="fd-feat-h">'
                f'<a class="fd-pic" href="wheel.html" tabindex="-1" aria-hidden="true">{cards.get("wheel", "")}</a>'
                f'<div class="fd-say"><p class="fd-eyebrow">Start here</p><h2 id="fd-feat-h">Meet the family</h2>'
                f'<p class="fd-cap">{E(SITE.get("wheel_line", "Everyone we know of, on one fan chart. Tap a name to open their page."))}</p>'
                f'<div class="fd-acts"><a class="fd-btn fd-primary" href="wheel.html">Open the Family Wheel</a></div></div></section>')
    raise SystemExit('unknown feature kind: ' + k)


def go_html(cards):
    tiles = [('wheel.html', 'wheel', 'Meet the family', 'Family Wheel'),
             ('storymap.html', 'map', 'Follow their journeys', 'Map of moves'),
             ('storymap.html?view=timeline', 'timeline', 'Everything in date order', 'Timeline'),
             ('discoveries.html', 'finds', 'Stories, photos and records', 'Finds')]
    out = []
    for href, key, eyebrow, name in tiles:
        svg = FINDS_SVG if key == 'finds' else cards.get(key, '')
        out.append(f'<a class="card fd-card fd-{key}" href="{href}">{svg}<h3>{name}</h3><span class="fd-desc">{eyebrow}</span></a>')
    return (f'<section class="fd-go" aria-labelledby="fd-go-h"><h2 id="fd-go-h" class="fd-h">Where would you like to go?</h2>'
            f'<div class="cards fd-cards" data-layout="{LAYOUT}">{"".join(out)}</div>{extras_html()}</section>')


def extras_html():
    # Pricing on Home (Halley, 13-14 Dec): one quiet link, tied to the Wheel; never pushed, never in the menu
    return (f'<p class="fd-extras"><a href="{E(SITE["extras_link"])}">Get extras for your Wheel</a></p>'
            if SITE.get('extras_link') else '')


def recent_html(log):
    items = []
    for it in SITE.get('recent', [])[:2]:
        thumb = (f'<span class="fd-thumb"><img src="{E(it["img"])}" alt="" decoding="async"></span>'
                 if picture_ok(it) else f'<span class="fd-thumb fd-ico">{icon(it.get("icon", "doc"))}</span>')
        sub = ' · '.join(x for x in (E(it.get('date', '')), E(it.get('sub', ''))) if x)
        items.append(f'<li{(" data-b=" + chr(34) + E(it["b"]) + chr(34)) if it.get("b") else ""}><a href="{E(it["href"])}">{thumb}<span class="fd-nt"><b>{E(it["title"])}</b>'
                     f'{not_cleared_tag(it) if it.get("img") and picture_ok(it) else ""}<small>{sub}</small></span></a></li>')
    if not items and not log:
        return ''
    body = f'<ul class="fd-new-list">{"".join(items)}</ul>' if items else ''
    if log:
        body += f'<details class="fd-log"><summary>Everything added, by date</summary>{log}</details>'
    return f'<section id="whats-new" class="fd-new" aria-labelledby="wn-h"><h2 id="wn-h" class="fd-h">Recently added</h2>{body}</section>'


def help_html(btns):
    q = SITE.get('question')
    ql = (f'<p class="fd-q"{(" data-b=" + chr(34) + E(q["b"]) + chr(34)) if q and q.get("b") else ""}><span>Know something?</span> <a href="{E(q.get("href", "mysteries.html"))}">{E(q["text"])}</a></p>'
          if q else '')
    return (f'<section id="add-row" class="fd-help" aria-labelledby="fd-help-h"><div class="fd-help-t">'
            f'<h2 id="fd-help-h" class="fd-h">Have something to add?</h2>'
            f'<p>A photograph, a date, or a memory someone else may not know. <span>{E(SITE["review_line"])}</span></p></div>'
            f'<div class="add-btns">{btns}</div>{ql}</section>')


def foot_html():
    links = ['<a href="share-branches.html">Share just some branches</a>']
    return f'<p class="fd-foot">{" <span aria-hidden=\"true\">·</span> ".join(links)}</p>'


CSS = r'''<style id="front-door-14dec-css">
/* Home as a family front door (Council, 14 Dec 2026). One design for every archive; only the data differs. */
.fd main { max-width: 1040px; margin: 0 auto; }
.fd .fd-top { padding: 14px 0 12px; }
.fd .fd-top .stripe { margin-bottom: 8px; }
.fd .fd-top h1 { font-size: clamp(1.55rem, 3.4vw, 2.35rem); line-height: 1.15; margin: 0; }
.fd .fd-kicker { display: block; font: 600 12px/1.4 Inter, system-ui, sans-serif; letter-spacing: .14em; text-transform: uppercase; color: var(--muted, #5b5463); margin-bottom: 4px; }
.fd .fd-h { font-family: "Playfair Display", Georgia, serif; font-size: 1.3rem; margin: 0 0 10px; }
.fd #otd { margin: 0 auto 18px; max-width: none; padding: 8px 12px; }
.fd #whats-new.fd-new { border-top: 0; padding-top: 0; margin-top: 0; }
.fd #otd .leaf .dd { font-size: 20px; padding: 4px 0 5px; }
.fd-feat { display: grid; grid-template-columns: minmax(0, 46%) minmax(0, 1fr); gap: 0; border: 1px solid var(--hair, #e5dfd3); border-radius: 16px; background: var(--paper, #fff); overflow: hidden; margin: 0 0 18px; }
.fd-feat.fd-off { display: none !important; }
.fd-feat.fd-story { grid-template-columns: 1fr; border-left: 6px solid var(--ff-purple, #3a1f3d); }
.fd-pic { display: flex; align-items: center; justify-content: center; background: #efe9de; min-height: 220px; }
.fd-pic img { display: block; max-width: 100%; max-height: 340px; width: auto; height: auto; object-fit: contain; }
.fd-wheel .fd-pic { background: transparent; padding: 18px; }
.fd-wheel .fd-pic svg { width: 100%; max-width: 300px; height: auto; }
.fd-say { padding: 20px 24px; display: flex; flex-direction: column; justify-content: center; }
.fd-eyebrow { font: 600 12px/1.4 Inter, system-ui, sans-serif; letter-spacing: .12em; text-transform: uppercase; color: var(--muted, #5b5463); margin: 0 0 6px; }
.fd-say h2 { font-family: "Playfair Display", Georgia, serif; font-size: clamp(1.35rem, 2.6vw, 1.8rem); line-height: 1.2; margin: 0 0 8px; }
.fd-cap { margin: 0 0 8px; font-size: 1rem; line-height: 1.5; }
.fd-who { margin: 0 0 12px; font-size: .95rem; }
.fd .fd-acts { display: flex; flex-direction: row; flex-wrap: wrap; gap: 8px; margin-top: 6px; }
.fd .fd-acts .fd-btn { width: auto; flex: none; }
.fd-btn { display: inline-flex; align-items: center; min-height: 44px; padding: 0 14px; border-radius: 999px; border: 1.5px solid var(--ink, #2a2230); color: var(--ink, #2a2230); font-weight: 600; text-decoration: none; }
.fd-btn.fd-primary { background: var(--ff-purple, #3a1f3d); border-color: var(--ff-purple, #3a1f3d); color: #fff; }
.fd-btn:focus-visible, .fd-new-list a:focus-visible, .fd-card:focus-visible { outline: 3px solid var(--ff-purple, #3a1f3d); outline-offset: 2px; }
.fd-flag { display: inline-block; align-self: flex-start; font: 600 12px/1 Inter, system-ui, sans-serif; background: #fff3c4; color: #5a4300; border: 1px solid #c9a227; border-radius: 6px; padding: 4px 6px; margin: 0 0 8px; }
.fd-go { margin: 0 0 18px; }
.fd .fd-cards { display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 12px; padding: 0; }
.fd .fd-card { padding: 12px 14px; border-radius: 14px; min-width: 0; }
.fd .fd-card h3, .fd .fd-card .fd-desc { overflow-wrap: break-word; }
.fd .fd-card svg { height: 62px; margin-bottom: 8px; }
.fd .fd-card h3 { font-family: "Playfair Display", Georgia, serif; font-size: 1.25rem; margin: 2px 0 0; }
.fd .fd-desc { display: block; font-size: .875rem; color: var(--muted, #5b5463); margin-top: 2px; }
.fd .fd-cards[data-layout="lead"] { grid-template-columns: repeat(3, minmax(0, 1fr)); }
.fd .fd-cards[data-layout="lead"] .fd-wheel { grid-column: 1 / -1; display: grid; grid-template-columns: 220px 1fr; align-items: center; column-gap: 18px; }
.fd .fd-cards[data-layout="lead"] .fd-wheel svg { grid-row: 1 / span 2; height: 110px; margin: 0; }
.fd .fd-cards[data-layout="lead"] .fd-wheel { grid-template-rows: 1fr 1fr; }
.fd .fd-cards[data-layout="lead"] .fd-wheel h3 { font-size: 1.6rem; align-self: end; }
.fd .fd-cards[data-layout="lead"] .fd-wheel .fd-desc { align-self: start; }
.fd-extras { margin: 6px 2px 0; font-size: .9rem; }
.fd-extras a { color: var(--muted, #5b5463); display: inline-flex; min-height: 44px; align-items: center; }
.fd-extras a:hover, .fd-extras a:focus-visible { color: var(--ink, #2a2230); }
.fd-new { margin: 0 0 18px; padding: 0; border: 0; }
.fd-new-list { list-style: none; margin: 0; padding: 0; display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 12px; }
.fd-new-list a { display: flex; gap: 12px; align-items: center; min-height: 64px; padding: 8px 12px 8px 8px; border: 1px solid var(--hair, #e5dfd3); border-radius: 12px; background: var(--paper, #fff); color: inherit; text-decoration: none; }
.fd-thumb { flex: none; width: 64px; height: 64px; border-radius: 8px; overflow: hidden; background: #efe9de; display: flex; align-items: center; justify-content: center; color: var(--ff-purple, #3a1f3d); }
.fd-thumb img { width: 100%; height: 100%; object-fit: cover; }
.fd-nt { display: flex; flex-direction: column; gap: 2px; min-width: 0; }
.fd-nt b { font-weight: 600; text-decoration: underline; text-underline-offset: 3px; text-decoration-thickness: 1px; }
.fd-nt small { color: var(--muted, #5b5463); font-size: .875rem; }
.fd-log { margin-top: 10px; }
.fd-log summary { cursor: pointer; display: list-item; padding: 11px 0; font-weight: 600; }
.fd-log .wn-log { margin-top: 6px; }
.fd #add-row.fd-help { display: grid; grid-template-columns: 1fr auto; gap: 8px 16px; align-items: center; border: 1px solid var(--hair, #e5dfd3); border-radius: 14px; background: var(--paper, #fff); padding: 14px 16px; margin: 0 0 12px; }
.fd #add-row.fd-help .fd-h { margin: 0 0 2px; font-size: 1.15rem; }
.fd #add-row.fd-help p { margin: 0; }
.fd #add-row.fd-help p span { display: block; color: var(--muted, #5b5463); font-size: .875rem; }
.fd #add-row.fd-help .add-btns { display: flex; flex-wrap: wrap; gap: 8px; }
.fd #add-row.fd-help .add-btn { white-space: nowrap; padding: 0 12px; }
.fd #add-row .fd-q { grid-column: 1 / -1; border-top: 1px solid var(--hair, #e5dfd3); padding-top: 10px !important; }
.fd #add-row .fd-q span { display: inline !important; font-size: 1rem !important; color: inherit !important; font-weight: 600; }
.fd-foot { display: flex; flex-wrap: wrap; justify-content: center; column-gap: 10px; margin: 6px 0 20px; font-size: .9rem; color: var(--muted, #5b5463); }
.fd-foot > span { display: inline-flex; align-items: center; }
.fd-foot a { color: inherit; display: inline-flex; min-height: 44px; align-items: center; }
@media (max-width: 760px) {
  .fd-feat { grid-template-columns: 1fr; }
  .fd-pic { min-height: 0; }
  .fd-pic img { max-height: 170px; }
  /* phone: the first action sits right under the title, so the photo never pushes it out of reach */
  .fd-say > * { order: 1; }
  .fd-say > .fd-acts { order: 2; margin: 2px 0 10px; }
  .fd-say > .fd-cap, .fd-say > .fd-who { order: 3; }
  .fd .fd-top { padding: 8px 0 8px; }
  .fd .fd-top h1 { font-size: 1.45rem; }
  .fd-say h2 { font-size: 1.3rem; margin-bottom: 4px; }
  .fd-cap { font-size: .95rem; margin-bottom: 4px; }
  .fd-who { margin-bottom: 6px; }
  .fd #otd { align-items: center; }
  .fd #otd .lines .ln:not(:first-child) { display: none !important; }
  .fd-foot > span { display: none; }
  .fd-wheel .fd-pic { padding: 12px 12px 0; }
  .fd-wheel .fd-pic svg { max-width: 200px; }
  .fd-say { padding: 14px 16px 16px; }
  .fd .fd-cards { grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 10px; }
  .fd .fd-card svg { height: 44px; }
  .fd .fd-card h3 { font-size: 1.1rem; }
  .fd .fd-cards[data-layout="lead"] { grid-template-columns: repeat(3, minmax(0, 1fr)); }
  .fd .fd-cards[data-layout="lead"] .fd-wheel { grid-template-columns: 110px 1fr; }
  .fd .fd-cards[data-layout="lead"] .fd-wheel svg { height: 60px; }
  .fd .fd-cards[data-layout="lead"] .fd-card:not(.fd-wheel) { padding: 10px; }
  .fd .fd-cards[data-layout="lead"] .fd-card:not(.fd-wheel) h3 { font-size: 1rem; }
  .fd .fd-cards[data-layout="lead"] .fd-card:not(.fd-wheel) .fd-desc { font-size: .8125rem; line-height: 1.35; }
  .fd-new-list { grid-template-columns: 1fr; }
}
@media (max-width: 480px) {
  .fd .fd-cards[data-layout="lead"] { grid-template-columns: minmax(0, 1fr); gap: 8px; }
  .fd .fd-cards[data-layout="lead"] .fd-wheel { grid-template-columns: 76px minmax(0, 1fr); padding: 8px 12px; text-align: left; }
  .fd .fd-cards[data-layout="lead"] .fd-wheel svg { height: 48px; }
  .fd .fd-cards[data-layout="lead"] .fd-wheel h3 { font-size: 1.3rem; }
  .fd .fd-cards[data-layout="lead"] .fd-card:not(.fd-wheel) { display: grid; grid-template-columns: 76px minmax(0, 1fr); column-gap: 12px; align-items: center; padding: 8px 12px; text-align: left; }
  .fd .fd-cards[data-layout="lead"] .fd-card:not(.fd-wheel) svg { grid-row: 1 / span 2; height: 44px; margin: 0; }
  .fd .fd-cards[data-layout="lead"] .fd-card:not(.fd-wheel) h3 { font-size: 1.1rem; align-self: end; }
  .fd .fd-cards[data-layout="lead"] .fd-card:not(.fd-wheel) .fd-desc { font-size: .875rem; align-self: start; }
  .fd .fd-cards[data-layout="equal"] .fd-card .fd-desc { font-size: .8125rem; overflow-wrap: anywhere; }
  .fd #add-row.fd-help { grid-template-columns: 1fr; }
}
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


def family_html():
    # one plain text run ("Georgeson, Rosenow, Hiam & Berg") so branch-share.js can name only the shared branches
    return E(SITE['family'])


def build_index(page):
    cards = card_svgs(page)
    if START in page:   # rebuild: take the pieces we keep from our own block
        a, b = page.index(START), page.index(END) + len(END)
        b += page[b] == '\n'
        block = page[a:b]
        cards = cards or {}
        for key, cls in (('wheel', 'fd-wheel'), ('map', 'fd-map'), ('timeline', 'fd-timeline')):
            m = re.search(r'<a class="card fd-card ' + cls + r'"[^>]*>(<svg.*?</svg>)', block, re.S)
            if m:
                cards[key] = m.group(1)
        head_end, tail_start = a, b
        keep = block
    else:
        a = page.index('<div class="wrap">')
        ends = [i for i in (page.find('<script src="discoveries-home.js"></script>'), page.find('<script src="calendar-data.js"></script>')) if i > a]
        b = min(ends)
        keep = page[a:b]
        head_end, tail_start = a, b
    stripe = re.search(r'<div class="stripe".*?</div>', keep, re.S).group(0)
    otd = re.search(r'<section id="otd".*?</section>', keep, re.S).group(0)
    log = re.search(r'<div class="wn-log[^"]*">.*?</div>', keep, re.S)
    log = log.group(0) if log else ''
    btns = re.search(r'<div class="add-btns">(.*?)</div>', keep, re.S).group(1)
    btns = btns.replace('>Share a photo</a>', '>Share something</a>').replace('>Share a photo or memory</a>', '>Share something</a>')
    extra_top = ''.join(re.findall(r'<p class="(?:lede|orient)">.*?</p>', keep, re.S)) if SITE.get('keep_intro') else ''
    foot_note = re.search(r'<footer>.*?</footer>', keep, re.S)
    body = (f'{START}\n<div class="wrap fd">\n  <header class="top fd-top">{stripe}'
            f'<h1><span class="fd-kicker">{E(SITE["kicker"])}</span>{family_html()}</h1>{extra_top}</header>\n'
            f'  <main>\n{feature_html(cards)}\n{otd}\n{go_html(cards)}\n{recent_html(log)}\n{help_html(btns)}\n{foot_html()}\n  </main>\n'
            + (foot_note.group(0) + '\n' if foot_note else '') + f'</div>\n{CSS}\n{END}\n')
    out = page[:head_end] + body + page[tail_start:]
    # the fun fact of the day leaves Home (it stays on Finds); its loader goes with it
    out = re.sub(r'<script src="discoveries-home\.js"></script>\s*<script>\s*/\* Fun fact of the day:.*?</script>\n', '', out, flags=re.S)
    # On this day shows only when something happened on this day
    out = out.replace("  document.getElementById('otd').hidden = false;\n})();",
                      "  if (ev.length) document.getElementById('otd').hidden = false;\n})();")
    return out


def build_share(share_src):
    head = share_src[:share_src.index('<main')]
    head = re.sub(r'<meta http-equiv="Content-Security-Policy"[^>]*>\n?', '', head)
    head = re.sub(r'<title>[^<]*</title>', '<title>Share just some branches: ' + E(SITE['family']) + '</title>', head, count=1)
    return head + SHARE_PAGE_MAIN + '</body>\n</html>\n'


def main():
    page = rd('index.html')
    new = build_index(page)
    share = build_share(rd('share.html'))
    old_share = rd('share-branches.html') if os.path.exists(os.path.join(ROOT, 'share-branches.html')) else ''
    if CHECK:
        print('would change:', ', '.join(n for n, a, b in (('index.html', page, new), ('share-branches.html', old_share, share)) if a != b) or '-')
        sys.exit(1 if (page != new or old_share != share) else 0)
    if PREVIEW and not OUT:
        raise SystemExit('--preview needs --out (a review copy is never written over index.html)')
    with open(OUT or os.path.join(ROOT, 'index.html'), 'w', encoding='utf-8') as f:
        f.write(new)
    if not OUT:
        with open(os.path.join(ROOT, 'share-branches.html'), 'w', encoding='utf-8') as f:
            f.write(share)
    print('wrote', OUT or 'index.html + share-branches.html', '| layout', LAYOUT, '| preview' if PREVIEW else '')


if __name__ == '__main__':
    main()

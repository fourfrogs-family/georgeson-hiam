"""Profile pictures on Wheel cards: one rule for every archive (13 Dec 2026).

    python3 -I tools/profile_photos.py <archive-dir> --apply
    python3 -I tools/profile_photos.py <archive-dir> --check

Halley's standing rules, 13 Dec 2026 (all archives and customers):
- The card's picture shows only the person the card is for. A group or couple photo is never used whole.
- Prefer the person's best picture, ideally as an adult. A childhood photo is used only when there is nothing else.
- Never crop or edit the original. When only part of a photo is wanted, a separate crop file is made and the
  card links back to the full original (the lightbox opens the original, with its source).
- The whole original is linked from a crop only when everyone known to be in it may be shown to the same audience
  (Council 13 Dec): every person tagged in the photo (its "pp") and every person cropped from it is on the Wheel and
  not private, and its caption does not say someone in it is unnamed, unidentified or "possibly" someone. Otherwise
  the card shows the crop alone and the original is left out of the card's pictures ("whole": false in the page).
  A pick can also say "whole": false by hand. Today's picks are all fine; this keeps future picks safe.
- No portrait: the card shows a plain placeholder, never a document or someone else's photo. Further down the
  card, a context picture of a place in the person's life may appear, labelled as a picture of the place.

Data: tools/profile_photos.json in the archive.
  picks:   { PID: {"src": original file, "box": [x0, y0, x1, y1] as shares of the original, or null,
                   "crop": generated file name (kept once made), "alt": picture text, "note": internal} }
           A pick of {"none": true} keeps the placeholder for that person.
           "held": true (25 Dec 2026, crop rule): the original is not on the site, only the crop is; "src" names
           the original for the record. The card shows the crop alone and nothing links to the original.
  groups:  files that show more than one person and must never be used whole as a profile picture.
  context: [ {"f": file, "t": caption, "credit": credit line, "source": url, "places": [PLACE ids],
              "from": year, "to": year} ]  (from/to: the years the picture fits; omit for a building that stood
              all along)
  pages:   wheel pages to install into (default ["wheel.html"]).
--apply makes missing crop files (from the untouched original), writes the data block and the card code into
each page. --check exits 1 if anything is missing or out of date. Identical in every archive: change all three.
"""
import sys, os, re, json, random, string

from PIL import Image

START = '    // ff-profile-photos:start (tools/profile_photos.py; do not edit by hand)\n'
END = '    // ff-profile-photos:end\n'

JS = r'''    const FF_PROFILE = __PICKS__;
    const FF_GROUP = __GROUPS__;
    const FF_CONTEXT = __CONTEXT__;
    const ffFile = (u) => { let s = String(u || '').split('?')[0].split('/').pop(); try { s = decodeURIComponent(s); } catch (e) {} return s; };
    // Originals that show someone who may not be shown here: the crop is used, the whole photo never is.
    const FF_NO_WHOLE = Object.keys(FF_PROFILE).filter((k) => FF_PROFILE[k].whole === false).map((k) => FF_PROFILE[k].src);
    // The card's picture: only this person, their best picture (ideally adult), never a group photo whole.
    function ffProfile(p, imgs) {
      if (!p || p.private) return null;
      const pick = FF_PROFILE[p.pid];
      if (pick && pick.none) return null;
      if (pick && pick.crop && FF_NO_WHOLE.includes(pick.src)) return { idx: -1, url: IMG_DIR + encodeURIComponent(pick.crop), alt: pick.alt || '', crop: true, solo: true, img: { title: pick.alt || '' } };
      if (pick) {
        const idx = imgs.findIndex((im) => ffFile(im.url) === pick.src);
        if (idx >= 0) return { idx, url: pick.crop ? IMG_DIR + encodeURIComponent(pick.crop) : imgs[idx].url, alt: pick.alt || imgs[idx].title, crop: !!pick.crop, img: imgs[idx] };
      }
      const by = parseInt(String(p.birthDate || p.lifespan || '').match(/\d{4}/) || '', 10);
      const isGroup = (im) => FF_GROUP.includes(ffFile(im.url)) || (im.pp && im.pp.length > 1) || /\b(and|with)\b|group|families|gathering|portraits of/i.test(im.title || '');
      const isChild = (im) => {
        if (/\b(as a (child|boy|girl|baby)|years? old|young (girl|boy)|baby)\b/i.test(im.title || '')) return true;
        const y = parseInt(String(im.year || '').match(/\d{4}/) || '', 10);
        return !!(y && by && y - by < 16);
      };
      const order = [(im) => !im.family && !isChild(im), (im) => !isChild(im), (im) => !im.family, () => true];
      for (const ok of order) {
        const idx = imgs.findIndex((im) => im.type === 'Portrait' && !isGroup(im) && ok(im));
        if (idx >= 0) return { idx, url: imgs[idx].url, alt: imgs[idx].title, crop: false, img: imgs[idx] };
      }
      return null;
    }
    // No portrait: a context picture of a place in the person's life, clearly labelled as the place.
    function ffContext(p) {
      if (!p || p.private || !FF_CONTEXT.length) return null;
      const yrs = String(p.lifespan || '').match(/\d{4}/g) || [];
      const b = yrs[0] ? +yrs[0] : null, d = yrs[1] ? +yrs[1] : (b ? b + 80 : null);
      for (const [label, date, pid] of (p.life || [])) {
        const hit = FF_CONTEXT.find((c) => (c.places || []).includes(pid) && (!c.from || !b || (c.from <= d + 10 && (c.to || c.from) >= b - 10)));
        if (hit) return hit;
      }
      return null;
    }
    function ffContextHtml(p) {
      const c = ffContext(p); if (!c) return '';
      const who = escapeHtml((p.given || p.name || '').split(' ')[0]);
      return `<figure class="ff-context pt-3 border-t border-hairline">
              <h3 class="text-[10px] uppercase tracking-widest font-semibold text-muted mb-2">The place</h3>
              <img src="${escapeHtml(IMG_DIR + encodeURIComponent(c.f))}" alt="${escapeHtml(c.t)}" loading="lazy" class="w-full rounded-md border border-hairline" onerror="this.closest('figure').remove()" />
              <figcaption class="mt-1.5 text-xs text-ink leading-relaxed">${escapeHtml(c.t)} <span class="text-muted">A picture of the place, not of ${who}.</span>
                <span class="block text-[11px] text-muted mt-0.5">${c.source ? `<a href="${escapeHtml(c.source)}" target="_blank" rel="noopener" class="underline">${escapeHtml(c.credit)}<span style="position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0);white-space:nowrap"> (opens in a new tab)</span></a>` : escapeHtml(c.credit)}</span></figcaption>
            </figure>`;
    }
'''

OLD_IDX = ("      let portraitIdx = imgs.findIndex(im => im.type === 'Portrait' && !im.family);\n"
           "      if (portraitIdx < 0) portraitIdx = imgs.findIndex(im => im.type === 'Portrait');\n")
NEW_IDX = ("      const prof = ffProfile(p, imgs);  // profile_photos.py\n"
           "      const portraitIdx = prof ? prof.idx : -1;\n")

OLD_BTN = re.compile(r"          \$\{portraitIdx >= 0 \? `\n            <button onclick=\"openLightbox\(\$\{ahn\}, \$\{portraitIdx\}\)\".*?</button>` : ''\}\n", re.S)
NEW_BTN_V1_HEAD = '''          ${prof ? `
            <button onclick'''
NEW_BTN = r'''          ${prof && prof.solo ? `
            <div class="shrink-0 w-[84px] h-[104px] rounded-md overflow-hidden border border-hairline bg-[#ECE7DC]"><img src="${escapeHtml(prof.url)}" alt="${escapeHtml(prof.alt)}" onerror="this.parentNode.remove()" class="w-full h-full object-cover" style="object-position: 50% 20%;" /></div>` : prof ? `
            <button onclick="openLightbox(${ahn}, ${prof.idx})" title="${escapeHtml(prof.crop ? 'See the whole photo: ' + prof.img.title : prof.img.title)}" class="shrink-0 w-[84px] h-[104px] rounded-md overflow-hidden border border-hairline bg-[#ECE7DC] hover:border-ink transition-colors focus:outline-none">
              <img src="${escapeHtml(prof.url)}" alt="${escapeHtml(prof.alt)}" onerror="this.closest('button').remove()" class="w-full h-full object-cover" style="${prof.crop ? 'object-position: 50% 20%;' : `object-position: ${imgFocus(prof.url) === '50% 50%' ? '50% 12%' : imgFocus(prof.url)}; ${cropStyle(prof.img)}`}" ${!prof.crop && turnOf(prof.img) ? `data-turn="${turnOf(prof.img)}"` : ''} />
            </button>` : `
            <div class="ff-noportrait shrink-0 w-[84px] h-[104px] rounded-md border border-hairline bg-[#ECE7DC] flex items-center justify-center font-serif text-2xl text-muted" aria-hidden="true">${escapeHtml(((p.given || p.name || '').trim()[0] || '') + ((p.surname || '').trim()[0] || ''))}</div>`}
'''
ALL_OLD = "      const all = (p.images || []).concat((p.src || []).map(k => SRC[k]).filter(Boolean));\n"
ALL_NEW = ("      const all = (p.images || []).concat((p.src || []).map(k => SRC[k]).filter(Boolean))\n"
           "        .filter((im) => typeof FF_NO_WHOLE === 'undefined' || !FF_NO_WHOLE.includes(ffFile(im.url)));  // profile_photos.py\n")
CTX_ANCHOR = "          ${familyHtml(ahn)}\n\n          <!-- Life Map -->\n"
CTX_NEW = "          ${familyHtml(ahn)}\n          ${prof ? '' : ffContextHtml(p)}\n\n          <!-- Life Map -->\n"


UNNAMED = re.compile(r"\b(not (yet )?(named|identified)|unnamed|unidentified|isn't named|aren't named|possibly)\b", re.I)


def img_dir(page_src):
    m = re.search(r"const IMG_DIR = '([^']*)'", page_src)
    return m.group(1) if m else ''


def opaque(repo, d):
    while True:
        n = 'img-' + ''.join(random.choice(string.ascii_lowercase + string.digits) for _ in range(10)) + '.jpg'
        if not os.path.exists(os.path.join(repo, d, n)):
            return n


def install(src, data):
    block = JS.replace('__PICKS__', json.dumps({k: {x: v[x] for x in ('src', 'crop', 'alt', 'none', 'whole') if x in v} for k, v in data['picks'].items()}, ensure_ascii=False, sort_keys=True))
    block = block.replace('__GROUPS__', json.dumps(sorted(data.get('groups', [])), ensure_ascii=False))
    block = block.replace('__CONTEXT__', json.dumps([{x: c[x] for x in ('f', 't', 'credit', 'source', 'places', 'from', 'to') if x in c} for c in data.get('context', [])], ensure_ascii=False))
    block = START + block + END
    if START in src:
        src = src[:src.index(START)] + block + src[src.index(END) + len(END):]
    else:
        anchor = '    function getImages(p) {\n'
        if anchor not in src:
            raise SystemExit('getImages not found')
        src = src.replace(anchor, block + anchor, 1)
    if OLD_IDX in src:
        src = src.replace(OLD_IDX, NEW_IDX, 1)
    elif NEW_IDX not in src:
        raise SystemExit('portrait choice not found')
    if ALL_OLD in src:
        src = src.replace(ALL_OLD, ALL_NEW, 1)
    elif ALL_NEW not in src:
        raise SystemExit('getImages list not found')
    if NEW_BTN_V1_HEAD in src:   # first version linked every crop to its whole original
        a = src.index(NEW_BTN_V1_HEAD); b = src.index("aria-hidden=\"true\">${escapeHtml(((p.given", a)
        b = src.index('\n', b) + 1
        src = src[:a] + NEW_BTN + src[b:]
    if 'ff-noportrait' not in src:
        src, n = OLD_BTN.subn(lambda m: NEW_BTN, src, count=1)
        if n != 1:
            raise SystemExit('portrait button not found')
    if CTX_NEW not in src:
        if CTX_ANCHOR not in src:
            raise SystemExit('context anchor not found')
        src = src.replace(CTX_ANCHOR, CTX_NEW, 1)
    return src


def main():
    repo = [a for a in sys.argv[1:] if not a.startswith('--')][0]
    apply = '--apply' in sys.argv
    jpath = os.path.join(repo, 'tools', 'profile_photos.json')
    data = json.load(open(jpath, encoding='utf-8'))
    pages = data.get('pages', ['wheel.html'])
    first = open(os.path.join(repo, pages[0]), encoding='utf-8').read()
    d = img_dir(first).strip('./').strip('/')
    bad = []
    changed_json = False
    people = {}
    for nm in ('ANCESTORS', 'SRC'):
        m = re.search(r'const ' + nm + r' = ', first)
        people[nm] = json.JSONDecoder().raw_decode(first[m.end():])[0] if m else {}
    by_pid = {v.get('pid'): v for v in people['ANCESTORS'].values()}
    shown = lambda q: q in by_pid and not by_pid[q].get('private')
    cut_from = {}
    for pid, pk in data['picks'].items():
        if pk.get('crop') or pk.get('box'): cut_from.setdefault(pk.get('src'), set()).add(pid)
    for pid, pk in data['picks'].items():
        if pk.get('none') or not (pk.get('crop') or pk.get('box')): continue
        if pk.get('held'):   # the original is not on the site (someone in it is not shown): the crop alone, always
            if pk.get('whole') is not False:
                pk['whole'] = False; changed_json = True
                if not apply: bad.append('%s: whole-photo audience changed (run --apply)' % pid)
            continue
        recs = [im for p in by_pid.values() for im in (p.get('images') or []) + [people['SRC'][k] for k in (p.get('src') or []) if k in people['SRC']]
                if os.path.basename(str(im.get('url') or im.get('f') or '').split('?')[0]) == pk['src']]
        known = set(cut_from.get(pk['src'], ())) | {q[1] for im in recs for q in (im.get('pp') or []) if len(q) > 1}
        text = ' '.join(str(im.get(k) or '') for im in recs for k in ('title', 'caption'))
        ok = not any(data['picks'][q].get('whole') is False for q in cut_from.get(pk['src'], ()) if q in data['picks']) and all(shown(q) for q in known) and not UNNAMED.search(text)
        want = None if ok else False
        if pk.get('whole') is not want and not (want is None and 'whole' not in pk):
            if want is None: pk.pop('whole', None)
            else: pk['whole'] = False
            changed_json = True
            if not apply: bad.append('%s: whole-photo audience changed (run --apply)' % pid)
        if not ok: print('%s: crop only, the whole photo is not linked (someone in it may not be shown)' % pid)
    for pid, pk in data['picks'].items():
        if pk.get('none'):
            continue
        if pk.get('held'):   # 25 Dec (crop rule): the crop file is the only copy on the site
            if not pk.get('crop') or not os.path.exists(os.path.join(repo, d, pk['crop'])):
                bad.append('%s: held original needs its crop file' % pid)
            continue
        orig = os.path.join(repo, d, pk['src'])
        if not os.path.exists(orig):
            bad.append('%s: original %s missing' % (pid, pk['src']))
            continue
        if pk.get('box'):
            if not pk.get('crop'):
                if not apply:
                    bad.append('%s: crop not made yet' % pid)
                    continue
                pk['crop'] = opaque(repo, d)
                changed_json = True
            cpath = os.path.join(repo, d, pk['crop'])
            if not os.path.exists(cpath):
                if not apply:
                    bad.append('%s: crop file %s missing' % (pid, pk['crop']))
                    continue
                im = Image.open(orig)  # read only: the original is never written
                w, h = im.size
                x0, y0, x1, y1 = pk['box']
                im.crop((round(x0 * w), round(y0 * h), round(x1 * w), round(y1 * h))).convert('RGB').save(cpath, quality=90)
                print('made', pk['crop'], 'from', pk['src'])
    for c in data.get('context', []):
        if not os.path.exists(os.path.join(repo, d, c['f'])):
            bad.append('context %s missing' % c['f'])
    if changed_json:
        json.dump(data, open(jpath, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        open(jpath, 'a').write('\n')
    for page in pages:
        path = os.path.join(repo, page)
        src = open(path, encoding='utf-8').read()
        out = install(src, data)
        if out != src:
            if apply:
                open(path, 'w', encoding='utf-8').write(out)
                print('wrote', page)
            else:
                bad.append(page + ' out of date')
    if bad:
        print('\n'.join(bad))
        sys.exit(1)
    print('profile photos OK:', len(data['picks']), 'picks,', len(data.get('context', [])), 'context pictures,', len(pages), 'page(s)')


if __name__ == '__main__':
    main()

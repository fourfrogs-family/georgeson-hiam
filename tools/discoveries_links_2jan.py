#!/usr/bin/env python3
"""Pictures on the three Discoveries links (Halley, 2 Jan 2027, on the card "How should the Discoveries front page look?":
"A. Pictures on the three links"). Identical in every family archive. Safe to run again.
    python3 -I tools/discoveries_links_2jan.py [--check]      then tools/version_tags.py
Run after tools/council_31dec.py, and again whenever tools/hide_and_seek.js or the card decks in cards.html change.

discoveries.html (front page only, never the Collection): the links to Compare lives and names, Family trading cards and Family hide and
seek each show a picture. The surprising find above them is not touched. An archive that still showed the older promotional boxes gets the
three links in their place. The people come from hide-and-seek-data.js (shown on the public Wheel, and died), the decks from cards.html.
Per archive: tools/discoveries_links_site.json {"lives": [two ids], "faces": [ids, the first six allowed are shown]}; anyone else with a
portrait follows after them, so a branch share still finds its own people."""
import glob, json, os, re, struct, sys
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
D = 'discoveries.html'; CHECK = '--check' in sys.argv
site = json.load(open('tools/discoveries_links_site.json', encoding='utf-8'))
data = open('hide-and-seek-data.js', encoding='utf-8').read()
pics = json.loads(re.search(r'window\.FF_PROFILE = (\{.*?\});\n', data).group(1))
people = {p['id']: p for p in json.loads(re.search(r'window\.FF_HIDE = (\{.*\});', data).group(1))['people']}
cards = open('cards.html', encoding='utf-8').read()


def size(f):
    """width and height of a JPEG, without any image library"""
    b = open(f, 'rb').read(); i = 2
    while b[i] == 0xFF:
        if b[i + 1] in (0xC0, 0xC1, 0xC2): h, w = struct.unpack('>HH', b[i + 5:i + 9]); return w, h
        i += 2 + struct.unpack('>H', b[i + 2:i + 4])[0]
    raise SystemExit('cannot read ' + f)


def small(p):
    """the smallest saved copy that is still sharp in an 86 px frame and has the same shape as the original"""
    w0, h0 = size(p.get('s') or p['src']); d, f = os.path.split(p['src'])
    t = os.path.join(d, 'thumbs', f)
    if os.path.exists(t):
        w, h = size(t)
        if w * 100 / p['at'][0] >= 130 and abs(w / h - w0 / h0) < .01: return t
    return p.get('s') or p['src']


ids = site['lives'] + site['faces']
gone = [i for i in ids if i not in pics or i not in people]
if gone: raise SystemExit('no public portrait for %s: choose others in tools/discoveries_links_site.json' % gone)
order = list(dict.fromkeys(site['faces'] + site['lives']))
for b in dict.fromkeys(p['b'] for p in people.values()):   # up to six from every family, for a branch share
    have = [i for i in order if people[i]['b'] == b]
    order += [i for i in pics if i in people and people[i]['b'] == b and i not in order][:max(0, 6 - len(have))]
out = []
for i in order:
    p = people[i]; o = {'b': p['b'], 'src': small(pics[i]), 'at': pics[i]['at']}
    for k in 'yd':
        if p.get(k): o[k] = p[k]
    if i in site['lives']: o['two'] = 1
    out.append(o)


def light(c):
    v = [int(c[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    v = [x / 12.92 if x <= 0.03928 else ((x + 0.055) / 1.055) ** 2.4 for x in v]
    return 0.2126 * v[0] + 0.7152 * v[1] + 0.0722 * v[2]


def emblem(label, c):   # the deck card's own drawing, as cards.html makes it
    t = '#1E2421' if 1.05 / (light(c) + .05) < 4.5 else '#fff'; n = len(label)
    return ('<svg viewBox="0 0 200 200"><circle cx="100" cy="100" r="70" fill="none" stroke="%s" stroke-width="4" opacity=".8"/><circle cx="100" cy="100" r="60" fill="none" stroke="%s" stroke-width="1.5" opacity=".6"/>'
            '<text x="100" y="94" text-anchor="middle" font-family="Inter,sans-serif" font-weight="800" font-size="13" letter-spacing="2" fill="%s">THE</text>'
            '<text x="100" y="120" text-anchor="middle" font-family="Playfair Display,Georgia,serif" font-weight="700" font-size="%d" fill="%s">%s</text>'
            '<text x="100" y="140" text-anchor="middle" font-family="Inter,sans-serif" font-weight="800" font-size="13" letter-spacing="2" fill="%s">DECK</text></svg>'
            % (t, t, t, 17 if n > 10 else 20 if n > 9 else 24 if n > 6 else 30, t, label.replace('&', '&amp;').replace('<', '&lt;'), t))


decks = [{'k': d['k'], 'c': d['c'], 'art': emblem(d['label'], d['c'])} for d in json.loads(re.search(r'var CARD_DECKS = (\[.*?\]);?\n', cards).group(1))]
surprise = re.search(r"var SURPRISE = '(<svg.*?</svg>)'", cards).group(1)
t = t0 = open(D, encoding='utf-8').read()
frog = re.search(r'id="dz-seek-h">(<svg.*?</svg>)', t).group(1).replace('<svg ', '<svg class="fl-art" ', 1).replace('#ffda8a', '#6b4a70').replace('#2e1b32', '#fffdf6')
links = {'people': out, 'decks': decks, 'surprise': surprise, 'frog': frog}

CSS = '''<style id="disc-links-2jan">/* DISC-LINKS-2JAN: tools/discoveries_links_2jan.py */
#view-cards .dz{display:none!important}
#view-cards[data-part="coll"] .fm-more{display:none}
#fm-more{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:20px;margin:0 0 18px}
#fm-more a{display:flex;flex-direction:column;align-items:stretch;justify-content:flex-start;width:auto;min-width:0;min-height:48px;box-sizing:border-box;padding:0;overflow:hidden;border:1.5px solid #6b4a70;border-radius:12px;background:#fff;color:#2e1b32;font:600 16px/1.3 Inter,system-ui,sans-serif;text-decoration:none}
#fm-more a:hover{background:#f3e9dc}#fm-more a:focus-visible{outline:3px solid #6b4a70;outline-offset:3px}
#fm-more .fl-pic{flex:none;height:210px;display:flex;align-items:center;justify-content:center;overflow:hidden;background:#f1e7cf}
#fm-more .fl-name{flex:1;display:flex;align-items:center;justify-content:center;padding:13px 12px;text-align:center}
.fl-two{display:block;width:86%}.fl-row{display:flex;align-items:center;gap:12px;margin:9px 0}
.fl-face,.fl-sq{flex:none;position:relative;display:block;overflow:hidden;width:72px;height:72px;border-radius:50%;background:#e4d6b4}.fl-sq{width:86px;height:86px;border-radius:6px}
.fl-face img,.fl-sq img{position:absolute;max-width:none;height:auto;display:block}
.fl-line{position:relative;flex:1;height:20px}.fl-line i{position:absolute;top:0;bottom:0;border-radius:5px}
.fl-faces{display:grid;grid-template-columns:repeat(3,auto);gap:8px}
.fl-cards{display:flex;gap:12px}.fl-card{display:flex;align-items:center;justify-content:center;width:136px;height:182px;box-sizing:border-box;border:2px solid var(--c);border-radius:8px;box-shadow:inset 0 0 0 4px #fffdf6;overflow:hidden}.fl-card svg{width:100%;height:auto;display:block}
.fl-art{width:110px;height:auto}
@media (max-width:900px){.fl-card{width:96px;height:130px}.fl-sq{width:58px;height:58px}.fl-face{width:60px;height:60px}#fm-more{gap:12px}#fm-more .fl-pic{height:160px}}
@media (max-width:640px){#fm-more{grid-template-columns:minmax(0,1fr);gap:10px}#fm-more a{flex-direction:row}#fm-more .fl-pic{width:140px;height:80px}#fm-more .fl-name{justify-content:flex-start;text-align:left;padding:8px 14px}
.fl-row{gap:6px;margin:4px 0}.fl-face,.fl-sq{width:34px;height:34px}.fl-sq{border-radius:4px}.fl-line{height:10px}.fl-faces{gap:4px}.fl-cards{gap:8px}.fl-card{width:50px;height:68px;border-width:1.5px;border-radius:5px;box-shadow:inset 0 0 0 2px #fffdf6}.fl-art{width:60px}}
@media (max-width:360px){html.ff-big #fm-more a{flex-direction:column}html.ff-big #fm-more .fl-pic{width:100%}html.ff-big #fm-more .fl-name{justify-content:center;text-align:center}}
</style>
'''
L = [('lives', 'discoveries.html?view=numbers', 'Compare lives and names'), ('cards', 'cards.html', 'Family trading cards'), ('seek', 'hide-and-seek.html', 'Family hide and seek')]
NAV = ('<nav class="fm-more" id="fm-more" aria-label="More to explore">' + ''.join('<a href="%s"><span class="fl-pic" data-pic="%s" aria-hidden="true"></span><span class="fl-name">%s</span></a>' % (h, k, n) for k, h, n in L) + '</nav>\n'
       '<!-- DISC-LINKS-2JAN --><script>window.FF_LINKS = ' + json.dumps(links, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/') + ';</script><script src="discoveries-links.js"></script><!-- /DISC-LINKS-2JAN -->\n')
t = re.sub(r'<style id="disc-links-2jan">.*?</style>\n', '', t, flags=re.S)
t = re.sub(r'<!-- DISC-LINKS-2JAN -->[^\n]*\n', '', re.sub(r'<nav class="fm-more"[^\n]*</nav>\n', '', t))
i = t.index('<style id="council-31dec">'); t = t[:i] + CSS + t[i:]
end = '<!-- /DISC-BLOCKS-19DEC -->\n'; i = t.index(end) + len(end); t = t[:i] + NAV + t[i:]

# The links sit under the surprising find, so its box must not change height as the facts turn over ("I HATE MOVING BUTTONS"). Two archives
# have that from tools/discoveries_steady_31dec.py; an archive without it gets the same lines here.
if 'FACT-STEADY-31DEC' not in t:
    def rep(old, new):
        global t
        if t.count(old) != 1: raise SystemExit('surprising find changed: ' + old[:60])
        t = t.replace(old, new)
    rep(" function deal(){\n   deck=round(pool,seed);", """ /* FACT-STEADY-31DEC */
 function steady(){
   const p=caption, stack=p.parentNode;
   if(!root.isConnected||!stack.offsetParent||!deck.length)return;
   stack.style.minHeight='';
   const ghost=p.cloneNode(false); ghost.removeAttribute('id'); ghost.removeAttribute('role'); ghost.className='reserve'; ghost.setAttribute('aria-hidden','true');
   stack.append(ghost);
   let h=parseFloat(getComputedStyle(stack).minHeight)||0;
   for(const f of deck){ghost.innerHTML=f.html||opts.esc(f.text||f.t);h=Math.max(h,Math.ceil(ghost.offsetHeight)+1)}
   ghost.remove(); stack.style.minHeight=h+'px';
 }
 let wait=0; const later=()=>{clearTimeout(wait);wait=setTimeout(steady,120)};
 if(window.FFRevealWatch)window.FFRevealWatch.disconnect();
 window.FFRevealWatch=new ResizeObserver(later); window.FFRevealWatch.observe(root.querySelector('.ff-copy'));
 if(document.fonts&&document.fonts.ready)document.fonts.ready.then(later);
 function deal(){
   deck=round(pool,seed);""")
    rep("   counter.deal(deck.length, show);\n", "   counter.deal(deck.length, show); steady();\n")
stamp = re.compile(r'\?v=[0-9a-f]{8}(?=")')
same = stamp.sub('', t) == stamp.sub('', t0)
if CHECK: print('discoveries_links_2jan:', 'OK' if same else 'NOT APPLIED'); sys.exit(0 if same else 1)
if not same: open(D, 'w', encoding='utf-8').write(t)
print('discoveries_links_2jan: %s, %d portraits' % ('no change' if same else 'changed', len(out)))

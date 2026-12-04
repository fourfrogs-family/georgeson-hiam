"""Focus-ring check: Tab through every control on each page and report any focus ring that is cut off.
usage: python3 -I tools/focus_ring_check.py --npm ~/npm-tools [--pages index,wheel] [--widths 393,1024,1440] [--strict]
Read-only. Loads each page from the repo on disk in headless Chrome, with the same local stand-ins for the CDN
scripts as tools/a11y_audit.py (run that once for the --npm setup). For every control reached with Tab it works out
the ring's box (outline width + offset, or a box-shadow spread) and checks it against every ancestor that clips
(overflow hidden, clip, auto or scroll) and against the window edges. A ring sliced by any of them is reported
with the page, width, control name, the clipping container and how many px are cut on each side.
Why: rule "Focus rings are never cut off" (§23) and QC item 8 (branch pill rings sliced top and bottom), 4 Dec 2026.
--strict exits 1 if any ring is cut (for a pre-push check). Written 4 Dec 2026 by the site chat."""
import argparse, json, os, subprocess, sys, tempfile
from playwright.sync_api import sync_playwright

ap = argparse.ArgumentParser()
ap.add_argument('--npm', required=True)
ap.add_argument('--chrome', default='/usr/bin/google-chrome')
ap.add_argument('--pages', default='index,wheel,storymap,calendar,discoveries,share,add-date,404')
ap.add_argument('--widths', default='393,1024,1440')
ap.add_argument('--max-tabs', type=int, default=250)
ap.add_argument('--strict', action='store_true')
a = ap.parse_args()
REPO = os.getcwd()
NM = os.path.join(os.path.expanduser(a.npm), 'node_modules')
rd = lambda p: open(p, encoding='utf-8').read()
D3, LJ, LC = rd(f'{NM}/d3/dist/d3.min.js'), rd(f'{NM}/leaflet/dist/leaflet.js'), rd(f'{NM}/leaflet/dist/leaflet.css')
sys.path.insert(0, os.path.join(REPO, 'tools'))
TW = open(os.path.join(REPO, 'tools', 'a11y_audit.py'), encoding='utf-8').read().split("TW = r'''", 1)[1].split("'''", 1)[0]

PROBE = r"""()=>{const e=document.activeElement;if(!e||e===document.body||e===document.documentElement)return null;
const s=getComputedStyle(e);let grow=0;
if(s.outlineStyle!=='none'&&parseFloat(s.outlineWidth)>0)grow=Math.max(grow,parseFloat(s.outlineWidth)+(parseFloat(s.outlineOffset)||0));
if(s.boxShadow&&s.boxShadow!=='none'){for(const m of s.boxShadow.matchAll(/(-?[\d.]+)px\s+(-?[\d.]+)px\s+([\d.]+)px(?:\s+(-?[\d.]+)px)?/g)){if(!/inset/.test(s.boxShadow))grow=Math.max(grow,(+m[4]||0)+(+m[3]||0)/2)}}
const r=e.getBoundingClientRect();if(r.width===0||r.height===0)return null;const ringOn=(s.outlineStyle!=='none'&&parseFloat(s.outlineWidth)>0)||(s.boxShadow&&s.boxShadow!=='none');
const ring={l:r.left-grow,t:r.top-grow,r:r.right+grow,b:r.bottom+grow};
const name=((e.getAttribute('aria-label')||e.textContent||e.value||e.tagName)+'').replace(/\s+/g,' ').trim().slice(0,40);
const cuts=[];const lab=n=>(n.id?'#'+n.id:n.tagName.toLowerCase()+(n.classList[0]?'.'+n.classList[0]:''));
for(let n=e.parentElement;n&&n!==document.documentElement;n=n.parentElement){const cs=getComputedStyle(n);
 const ox=cs.overflowX,oy=cs.overflowY;const clipX=ox!=='visible',clipY=oy!=='visible';if(!clipX&&!clipY)continue;
 const b=n.getBoundingClientRect();const bl=b.left+n.clientLeft,bt=b.top+n.clientTop,br=bl+n.clientWidth,bb=bt+n.clientHeight;
 const c={};if(grow<=0)continue;if(clipX){if(ring.l<bl-0.5)c.left=Math.round(bl-ring.l);if(ring.r>br+0.5)c.right=Math.round(ring.r-br)}
 if(clipY){if(ring.t<bt-0.5)c.top=Math.round(bt-ring.t);if(ring.b>bb+0.5)c.bottom=Math.round(ring.b-bb)}
 // a control scrolled wholly out of its row is the row scrolling, not a cut ring
 if(Object.keys(c).length&&!(r.right<bl||r.left>br||r.bottom<bt||r.top>bb))cuts.push({by:lab(n),px:c})}
const v={};if(grow>0){if(ring.l<-0.5)v.left=Math.round(-ring.l);if(ring.t<-0.5)v.top=Math.round(-ring.t);
if(ring.r>innerWidth+0.5)v.right=Math.round(ring.r-innerWidth);}if(Object.keys(v).length)cuts.push({by:'window edge',px:v});
return {name,tag:e.tagName.toLowerCase(),id:e.id||'',ring:ringOn,grow:Math.round(grow*10)/10,cuts}}"""

def route(r):
    u = r.request.url
    if 'tailwindcss.com' in u: return r.fulfill(body='window.tailwind={config:{}};', content_type='application/javascript')
    if 'd3' in u and 'jsdelivr' in u: return r.fulfill(body=D3, content_type='application/javascript')
    if 'leaflet' in u and u.endswith('.js'): return r.fulfill(body=LJ, content_type='application/javascript')
    if 'leaflet' in u and u.endswith('.css'): return r.fulfill(body=LC, content_type='text/css')
    if u.startswith('file://'): return r.continue_()
    return r.fulfill(status=404, body='')

tmp = tempfile.mkdtemp(); twjs = os.path.join(tmp, 'tw.js'); open(twjs, 'w').write(TW)
found, total = [], 0
with sync_playwright() as p:
    b = p.chromium.launch(executable_path=a.chrome, args=['--no-sandbox', '--allow-file-access-from-files'])
    for pg in a.pages.split(','):
        f = os.path.join(REPO, pg + '.html')
        if not os.path.exists(f): continue
        css = os.path.join(tmp, pg + '.css'); subprocess.run(['node', twjs, f, css, f'{NM}/tailwindcss'], check=True)
        for w in [int(x) for x in a.widths.split(',')]:
            mob = w < 768
            ctx = b.new_context(viewport={'width': w, 'height': 852 if mob else 900}, is_mobile=mob, has_touch=mob)
            page = ctx.new_page(); page.route('**/*', route)
            page.goto('file://' + f); page.add_style_tag(path=css); page.wait_for_timeout(2000)
            seen, cut = set(), {}
            for i in range(a.max_tabs):
                page.keyboard.press('Tab'); q = page.evaluate(PROBE)
                if not q: continue
                key = (q['name'], q['id'], q['tag'])
                if key in seen and i > 5:
                    if len(seen) > 3 and key == next(iter(seen)): break
                    continue
                seen.add(key)
                if q['cuts']: cut[key] = q
            total += len(seen)
            for q in cut.values(): found.append({'page': pg, 'width': w, **q})
            print(f'{pg} @ {w}px: {len(seen)} controls tabbed, {len(cut)} with a cut ring')
            for q in cut.values():
                print('   ', q['name'] or q['tag'], '|', '; '.join(f"{c['by']} cuts " + ', '.join(f'{k} {v}px' for k, v in c['px'].items()) for c in q['cuts']))
            ctx.close()
    b.close()
out = os.path.join(tmp, 'focus_ring_results.json'); json.dump(found, open(out, 'w'), indent=1)
print(f'\n{len(found)} cut rings across {total} control visits. Full results: {out}')
sys.exit(1 if (a.strict and found) else 0)

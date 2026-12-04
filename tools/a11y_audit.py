"""Accessibility audit of a family site's pages: what a keyboard user, a screen-reader user and an older reader meet.

Read-only. Loads each page from the repo on disk in headless Chrome at computer (1440 px) and phone (393 px) width,
swaps the CDN scripts for local copies (no internet needed), runs axe-core (WCAG 2.2 AA + best practice) and adds
the checks axe leaves out:
  - focus ring: Tab through the first 30 controls and flag any with no visible ring ("no ring")
  - text under 12, 13 and 14 px, and any label under 13 px outside the header (the §23 floor)
  - controls under 44 px (the site's tap-target rule, section 4)
  - things that react to a click but can't be reached with the keyboard
  - whether the page honours "reduce motion"
Prints one block per page and writes the full results to a11y_results.json in a temporary folder (never the repo).

Setup (once): npm install axe-core tailwindcss@4 d3@7 leaflet@1.9.4 in a folder, then pass it as --npm.
    python3 -I tools/a11y_audit.py --npm ~/npm-tools [--chrome /usr/bin/google-chrome] [--pages index,wheel]
    --strict exits 1 if any serious or critical axe finding or any "no ring" control is found (for a pre-push check).
Built for the a11y review of 3 Dec 2026 (claude/a11y-round7-fix-list.md). What it can't show: a real screen
reader's speech, a real phone, map tiles, or states reached only by tapping through (open book, playing boats).
"""
import argparse, json, os, subprocess, sys, tempfile
from playwright.sync_api import sync_playwright

ap = argparse.ArgumentParser()
ap.add_argument('--npm', required=True, help='folder holding node_modules with axe-core, tailwindcss, d3, leaflet')
ap.add_argument('--chrome', default='/usr/bin/google-chrome')
ap.add_argument('--pages', default='index,wheel,storymap,calendar,discoveries,share,add-date,404')
ap.add_argument('--strict', action='store_true')
a = ap.parse_args()
REPO = os.getcwd()
NM = os.path.join(os.path.expanduser(a.npm), 'node_modules')
rd = lambda p: open(p, encoding='utf-8').read()
AXE, D3 = rd(f'{NM}/axe-core/axe.min.js'), rd(f'{NM}/d3/dist/d3.min.js')
LJ, LC = rd(f'{NM}/leaflet/dist/leaflet.js'), rd(f'{NM}/leaflet/dist/leaflet.css')

TW = r'''const fs=require('fs'),path=require('path');const root=process.argv[4];const tw=require(path.join(root,'dist/lib.js'));
const html=fs.readFileSync(process.argv[2],'utf8');
const css=`@import "tailwindcss";
@theme { --color-parchment:#FAF8F4; --color-parchmentDark:#F2EEE6; --color-ink:#1E2421; --color-inkMuted:#545E58; --color-hairline:#E2DDD3; --color-hiam:#2E5E4E; --color-berg:#8C5A2B; --color-georgeson:#3B5B8C; --color-rosenow:#7A3E5C; --color-gold:#C59B43; --font-serif:"Playfair Display",Georgia,serif; --font-sans:Inter,system-ui,sans-serif; }`;
(async()=>{const c=await tw.compile(css,{base:root,loadStylesheet:async(id,base)=>{const p=id==='tailwindcss'?path.join(root,'index.css'):path.resolve(base,id);return {path:p,base:path.dirname(p),content:fs.readFileSync(p,'utf8')};}});
fs.writeFileSync(process.argv[3],c.build([...new Set(html.split(/[\s"'`<>={}()$,;]+/).filter(x=>x&&x.length<60))]));})();'''

EXTRA = r'''()=>{const o={};
const ctr=[...document.querySelectorAll('a,button,input,select,[role=button],[tabindex]:not([tabindex="-1"])')].filter(e=>{const r=e.getBoundingClientRect();return r.width>0&&r.height>0&&getComputedStyle(e).visibility!=='hidden'});
o.controls=ctr.length; o.under44=ctr.filter(e=>{const r=e.getBoundingClientRect();return r.height<44||r.width<44}).length;
o.under24=ctr.filter(e=>{const r=e.getBoundingClientRect();return r.width<24||r.height<24}).map(e=>(e.getAttribute('aria-label')||e.textContent||e.value||e.tagName).trim().slice(0,24)+' '+Math.round(e.getBoundingClientRect().width)+'x'+Math.round(e.getBoundingClientRect().height)).slice(0,8);
const tx=[...document.querySelectorAll('body *')].filter(e=>[...e.childNodes].some(n=>n.nodeType==3&&n.textContent.trim())&&e.getBoundingClientRect().width>0);
const fs=tx.map(e=>parseFloat(getComputedStyle(e).fontSize)); o.text=fs.length; o.under12=fs.filter(x=>x<12).length; o.under13=fs.filter(x=>x<13).length; o.under14=fs.filter(x=>x<14).length;
const hdr=tx.filter(e=>!e.closest('header,.sitebar,nav.site-nav,.fam,.fam-phone,svg')); o.under13outsideHeader=hdr.filter(e=>{const z=parseFloat(getComputedStyle(e).fontSize);return z>=3&&z<13}).map(e=>Math.round(parseFloat(getComputedStyle(e).fontSize)*10)/10+'px '+e.textContent.trim().slice(0,22)).slice(0,6);
o.smallest=[...new Set(tx.filter(e=>parseFloat(getComputedStyle(e).fontSize)<12).map(e=>Math.round(parseFloat(getComputedStyle(e).fontSize)*10)/10+'px '+e.textContent.trim().slice(0,22)))].slice(0,6);
const nc=[...document.querySelectorAll('[onclick],div,span,g,circle,path,li,img,text')].filter(e=>!e.matches('a,button,input,select,textarea,summary,label,[tabindex],[role=button],[role=link]')&&!e.closest('a,button,label,summary,[role=button],[role=link],[tabindex]')&&(e.hasAttribute('onclick')||getComputedStyle(e).cursor==='pointer'));
o.clickNoKeyboard=nc.length; o.clickNoKeyboardKinds=[...new Set(nc.slice(0,300).map(e=>(e.tagName+'.'+((e.getAttribute('class')||'').split(' ')[0])).slice(0,30)))].slice(0,8);
o.reducedMotion=document.documentElement.outerHTML.includes('reduced-motion')||[...document.styleSheets].some(ss=>{try{return [...ss.cssRules].some(r=>r.conditionText&&r.conditionText.includes('reduced-motion'))}catch(e){return false}});
o.sideways=document.documentElement.scrollWidth>innerWidth+1; return o}'''
AXE_RUN = """async()=>{const r=await axe.run(document,{runOnly:{type:'tag',values:['wcag2a','wcag2aa','wcag21a','wcag21aa','wcag22aa','best-practice']}});
return r.violations.map(v=>({id:v.id,impact:v.impact,n:v.nodes.length,help:v.help,where:v.nodes.slice(0,3).map(n=>n.target.join(' ').slice(0,60))}))}"""
FOCUS = """()=>{const e=document.activeElement;if(!e||e===document.body)return null;const s=getComputedStyle(e);
const ring=(s.outlineStyle!=='none'&&parseFloat(s.outlineWidth)>0)||s.boxShadow!=='none';return {name:(e.getAttribute('aria-label')||e.textContent||e.tagName).trim().slice(0,24),ring}}"""

def route(r):
    u = r.request.url
    if 'tailwindcss.com' in u: return r.fulfill(body='window.tailwind={config:{}};', content_type='application/javascript')
    if 'd3' in u and 'jsdelivr' in u: return r.fulfill(body=D3, content_type='application/javascript')
    if 'leaflet' in u and u.endswith('.js'): return r.fulfill(body=LJ, content_type='application/javascript')
    if 'leaflet' in u and u.endswith('.css'): return r.fulfill(body=LC, content_type='text/css')
    if u.startswith('file://'): return r.continue_()
    return r.fulfill(status=404, body='')

tmp = tempfile.mkdtemp(); twjs = os.path.join(tmp, 'tw.js'); open(twjs, 'w').write(TW)
res, fail = {}, False
with sync_playwright() as p:
    b = p.chromium.launch(executable_path=a.chrome, args=['--no-sandbox', '--allow-file-access-from-files'])
    for pg in a.pages.split(','):
        f = os.path.join(REPO, pg + '.html')
        if not os.path.exists(f): print(pg, '- not on this site'); continue
        css = os.path.join(tmp, pg + '.css')
        subprocess.run(['node', twjs, f, css, f'{NM}/tailwindcss'], check=True)
        for label, w, mob in [('computer', 1440, False), ('phone', 393, True)]:
            ctx = b.new_context(viewport={'width': w, 'height': 852 if mob else 900}, is_mobile=mob, has_touch=mob)
            page = ctx.new_page(); page.route('**/*', route)
            errs = []; page.on('pageerror', lambda e: errs.append(str(e)[:120]))
            page.goto('file://' + f); page.add_style_tag(path=css); page.wait_for_timeout(2500)
            page.add_script_tag(content=AXE)
            v = page.evaluate(AXE_RUN); x = page.evaluate(EXTRA); noring = []
            if not mob:
                for i in range(30):
                    page.keyboard.press('Tab'); q = page.evaluate(FOCUS)
                    if q and not q['ring']: noring.append(q['name'])
            res[f'{pg}/{label}'] = {'axe': v, 'checks': x, 'no_ring': sorted(set(noring)), 'script_errors': errs}
            ctx.close()
            bad = [z for z in v if z['impact'] in ('serious', 'critical')]
            fail = fail or bool(bad) or bool(noring)
            print(f'\n{pg} ({label})')
            for z in v: print(f"  [{z['impact']}] {z['id']} x{z['n']}: {z['help']}  e.g. {z['where'][0] if z['where'] else ''}")
            if not mob: print('  no focus ring:', ', '.join(sorted(set(noring))) or 'none')
            print(f"  text under 12px: {x['under12']}/{x['text']}  under 13px: {x['under13']}  under 14px: {x['under14']}  e.g. {'; '.join(x['smallest'][:4])}")
            print(f"  labels under 13px outside the header (rule §23): {', '.join(x['under13outsideHeader']) or 'none'}")
            print(f"  controls under 44px: {x['under44']}/{x['controls']}  under 24px: {', '.join(x['under24']) or 'none'}")
            print(f"  click-only (no keyboard): {x['clickNoKeyboard']} {x['clickNoKeyboardKinds']}")
            print(f"  reduce motion honoured: {x['reducedMotion']}  sideways scroll: {x['sideways']}  script errors: {errs or 'none'}")
    b.close()
out = os.path.join(tmp, 'a11y_results.json'); json.dump(res, open(out, 'w'), indent=1)
print('\nFull results:', out)
sys.exit(1 if (a.strict and fail) else 0)

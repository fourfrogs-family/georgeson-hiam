"""Measure where the header controls sit on every page, at computer and phone width.

Rule it checks: the header is the same on every page, and no button moves from page to page.
It prints, for each page, the box (left, top, width, height) of the section switch, the Home button
and each branch pill, and saves a screenshot of the top of each page. Compare the numbers by eye:
they should match from page to page. It changes nothing.

Run from the repo root:
    python3 tools/phone_test/header_positions.py LIBS OUTDIR page1.html[,page2.html...]

LIBS is a folder where this was run once:  npm install tailwindcss@3 d3@7 leaflet@1.9.4
(the Wheel and StoryMap load those from the internet; this serves local copies so the test works offline).
Needs Python Playwright and Google Chrome at /usr/bin/google-chrome.
"""
import sys, re, subprocess, asyncio, os, json
from playwright.async_api import async_playwright
REPO=os.getcwd(); RIG=os.path.abspath(sys.argv[1])
out=sys.argv[2]; pages=sys.argv[3].split(','); H=int(sys.argv[4]) if len(sys.argv)>4 else 0
os.makedirs(out,exist_ok=True)
def tw_css(name):
    src=open(f'{REPO}/{name}').read()
    if 'cdn.tailwindcss.com' not in src: return ''
    m=re.search(r'tailwind\.config\s*=\s*(\{.*?\n\s*\});',src,re.S)
    open(f'{RIG}/tw.config.js','w').write('module.exports=Object.assign('+m.group(1)+',{content:["'+REPO+'/'+name+'"]});')
    open(f'{RIG}/in.css','w').write('@tailwind base;@tailwind components;@tailwind utilities;')
    subprocess.run([f'{RIG}/node_modules/.bin/tailwindcss','-c',f'{RIG}/tw.config.js','-i',f'{RIG}/in.css','-o',f'{RIG}/out.css'],check=True,capture_output=True)
    return open(f'{RIG}/out.css').read()
async def route(r):
    u=r.request.url
    if u.startswith('file:'): return await r.continue_()
    if 'tailwindcss' in u: return await r.fulfill(body='window.tailwind={};',content_type='text/javascript')
    if 'd3@7' in u: return await r.fulfill(path=f'{RIG}/node_modules/d3/dist/d3.min.js')
    if 'leaflet.js' in u: return await r.fulfill(path=f'{RIG}/node_modules/leaflet/dist/leaflet.js')
    if 'leaflet.css' in u: return await r.fulfill(path=f'{RIG}/node_modules/leaflet/dist/leaflet.css')
    await r.abort()
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
        res={}
        sizes=[(1440,900,'d'),(393,760,'p')]
        if os.environ.get('MID'): sizes.insert(1,(1024,768,'m'))   # MID=1 adds a narrow computer window
        for w,h,tag in sizes:
            pg=await b.new_page(viewport={'width':w,'height':h}); await pg.route('**/*',route)
            errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)[:120]))
            for name in pages:
                css=tw_css(name.split('?')[0])
                await pg.goto(f'file://{REPO}/{name}'); 
                if css: await pg.add_style_tag(content=css)
                await pg.wait_for_timeout(1500)
                fn=re.sub(r'[^a-z0-9]+','-',name.replace('.html',''))
                hh=H or (150 if tag=='d' else 210)
                await pg.screenshot(path=f'{out}/{fn}-{tag}.png',clip={'x':0,'y':0,'width':w,'height':hh})
                pos=await pg.evaluate('''()=>{const r=s=>{const e=document.querySelector(s);if(!e)return null;const b=e.getBoundingClientRect();return b.width?[Math.round(b.left),Math.round(b.top),Math.round(b.width),Math.round(b.height)]:null};
                  return {nav:r('nav.site-nav'),home:r('.site-home'),hdr:r('header.top, .sitebar, body > header'),pills:[...document.querySelectorAll('#pills .pill, .sitebar .fam a, .fam-phone a, #all-branches-tab, .branch-tab, #branch-pills > button')].map(e=>{const b=e.getBoundingClientRect();return b.width?Math.round(b.left)+','+Math.round(b.top)+' '+Math.round(b.width)+'x'+Math.round(b.height):''}).filter(Boolean).join(' | ')}}''')
                res[f'{fn}-{tag}']=pos
            if errs: print(tag,'errors',set(errs))
            await pg.close()
        for k,v in res.items(): print(k,v)
        await b.close()
asyncio.run(main())

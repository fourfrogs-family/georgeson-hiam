"""Look book and page check for a family site (model or customer).

    python3 -I site_lookbook.py SITE_DIR LIBS_DIR OUT_DIR

SITE_DIR  a built copy of the site (index.html, wheel.html, storymap.html, calendar.html, share.html, add-date.html)
LIBS_DIR  local copies of leaflet.js, leaflet.css, d3.js and (optional) tw.js, so the pages run with the network off
OUT_DIR   where the screenshots go: d_<view>.jpg (1400 px wide) and m_<view>.jpg (393 px phone)

It takes every view at computer and phone width, then prints, for each view at 1400, 393 and 360 px,
any script error, any picture that failed to load, and any page wider than the screen (sideways scroll).
Map backgrounds are blank because the network is off; lines, pins and cards are as built.
Edit STATES for the family (the person in ?person=, the branch keys). Needs Playwright and Chrome.
Make a look book before every restyle and record the commit it was taken from.
"""
import asyncio, json, sys, threading, http.server, functools, os
from playwright.async_api import async_playwright
SITE=sys.argv[1]; LIBS=sys.argv[2]; OUT=sys.argv[3]; os.makedirs(OUT,exist_ok=True)
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a): pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',8765),functools.partial(Q,directory=SITE)); threading.Thread(target=srv.serve_forever,daemon=True).start()
async def route(r):
    u=r.request.url
    if u.startswith('http://127.0.0.1'):
        if 'storymap.html' in u:
            resp=await r.fetch(); body=await resp.text()
            import re as _re
            return await r.fulfill(body=_re.sub(r' integrity="[^"]*" crossorigin=""','',body),content_type='text/html; charset=utf-8')
        return await r.continue_()
    if 'leaflet' in u and u.endswith('.js'): return await r.fulfill(path=LIBS+'/leaflet.js',content_type='application/javascript')
    if 'leaflet' in u and u.endswith('.css'): return await r.fulfill(path=LIBS+'/leaflet.css',content_type='text/css')
    if 'd3' in u: return await r.fulfill(path=LIBS+'/d3.js',content_type='application/javascript')
    if 'tailwind' in u:
        tw=LIBS+'/tw.js'
        return await r.fulfill(path=tw,content_type='application/javascript') if os.path.exists(tw) else await r.fulfill(body='window.tailwind={config:{}};',content_type='application/javascript')
    return await r.abort()
STATES=[('home','index.html',None),('wheel','wheel.html',None),
 ('search','wheel.html',"(()=>{const i=document.querySelector('input[type=search],input[placeholder*=Search]'); if(i){i.value='harris'; i.dispatchEvent(new Event('input',{bubbles:true}));}})()"),
 ('profile','wheel.html?person=P008',None),
 ('viewer','wheel.html?person=P008',"(()=>{const b=Array.from(document.querySelectorAll('button')).find(b=>(b.getAttribute('onclick')||'').startsWith('openLightbox(')); b&&b.click();})()"),
 ('storymap','storymap.html?branch=harris&line=all',None),
 ('storymap-card','storymap.html?branch=lunsford&line=all',"(()=>{const c=document.querySelectorAll('#story-scroll article, .era-card, [data-era]'); if(c[2]) c[2].scrollIntoView();})()"),
 ('timeline','storymap.html?view=timeline&branch=harris',None),
 ('timeline-all','storymap.html?view=timeline&branch=all',None),
 ('calendar','calendar.html?d=12-4',None),
 ('calendar-years','calendar.html',"document.getElementById('v-yrs').click()"),
 ('share-form','share.html',None),('add-date-form','add-date.html',None)]
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
        from PIL import Image
        for tag,vp,mob in (('d',{'width':1400,'height':900},False),('m',{'width':393,'height':852},True),('x',{'width':360,'height':740},True)):
            for name,url,js in STATES:
                ctx=await b.new_context(viewport=vp,device_scale_factor=2 if tag=='m' else 1,is_mobile=mob,has_touch=mob); pg=await ctx.new_page(); errs=[]
                pg.on('pageerror',lambda e,errs=errs: errs.append(str(e)[:160])); await pg.route('**/*',route)
                await pg.goto('http://127.0.0.1:8765/'+url); await pg.wait_for_timeout(2500)
                if js: await pg.evaluate(js); await pg.wait_for_timeout(1300)
                m=await pg.evaluate("({sw:document.documentElement.scrollWidth,vw:innerWidth,broken:[...document.images].filter(i=>i.complete&&!i.naturalWidth&&i.getAttribute('src')&&i.src.startsWith(location.origin)).length})")
                if errs or m['sw']>m['vw']+1 or m['broken']: print('CHECK',vp['width'],name,m,errs[:2])
                if tag!='x':
                    await pg.screenshot(path=OUT+'/_s.png'); Image.open(OUT+'/_s.png').convert('RGB').save(f'{OUT}/{tag}_{name}.jpg',quality=86)
                await ctx.close()
        await b.close(); os.remove(OUT+'/_s.png'); print('done:',len(STATES),'views')
asyncio.run(main())

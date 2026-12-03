import sys,json
from playwright.sync_api import sync_playwright
# usage: shot.py url out.png [js-before-shot] [fullpage]
url,out=sys.argv[1],sys.argv[2]; js=sys.argv[3] if len(sys.argv)>3 else ''; full=len(sys.argv)>4
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox'])
    cx=b.new_context(viewport={'width':393,'height':700},device_scale_factor=2,is_mobile=True,has_touch=True,user_agent='Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Mobile/15E148 Safari/604.1')
    pg=cx.new_page(); errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)))
    pg.goto(url); pg.wait_for_timeout(2500)
    if js: print(json.dumps(pg.evaluate(js))[:1500]); pg.wait_for_timeout(900)
    pg.screenshot(path=out,full_page=full); print('errors',errs[:3]); b.close()

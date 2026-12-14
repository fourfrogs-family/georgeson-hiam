#!/usr/bin/env python3
"""Timeline "Key" button (Halley, 13 Dec 2026, 2:02 pm PT).

The dashed-edge note used to sit at the top of the Timeline list and follow you down the page (sticky), where it
floated over the cards. Halley meant it to sit in the controls row beside Compact / Waterfall, or to be a "Key"
button there that explains the dashes and anything else that might raise questions. This tool:
  1. takes the note out of the list (both layouts),
  2. adds a "Key" button right after Compact / Waterfall (on a phone it sits beside "View options", so it is never
     folded away) that opens a short key: dashed edge, Historical context, Family lore, Photos & documents,
     Locate on Map,
  3. replaces the sticky style with the button's style.

Same file in harris-ledford-archive, georgeson-hiam and mustermann-vandersample; change all three together.
Idempotent. Usage: python3 tools/timeline_key_13dec.py [--check]
"""
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAGE = os.path.join(ROOT, 'storymap.html')
MARK = 'TLKEY-13DEC'

NOTE_RE = re.compile(r"\$\{filtered\.some\(\(i\) => i\.dashed\) \? `<p class=\"tl-key[^`]*</p>` : ''\}")
OLD_CSS_RE = re.compile(r'<style id="tl-key-css">.*?</style>', re.S)

NEW_CSS = """<style id="tl-key-css">/* TLKEY-13DEC: the Key button in the Timeline controls row (Halley, 13 Dec 2026) */
#tl-key-w{position:relative;display:inline-flex;flex:none}
#tl-key-btn{display:inline-flex;align-items:center;gap:6px;min-height:44px;border:1px solid #e4dccf;background:#fff;border-radius:999px;padding:4px 16px;font:600 14px Inter,system-ui,sans-serif;color:#2a1a2c;cursor:pointer;touch-action:manipulation}
#tl-key-btn[aria-expanded="true"]{background:#351f38;border-color:#351f38;color:#fff}
#tl-key-btn:focus-visible,#tl-key-close:focus-visible{outline:3px solid #B47B2B;outline-offset:2px}
#tl-key-pop{position:absolute;right:0;top:calc(100% + 6px);z-index:40;width:340px;max-width:calc(100vw - 16px);background:#fff;border:1px solid #e4dccf;border-radius:12px;box-shadow:0 12px 32px rgba(42,26,44,.18);padding:12px 14px;overflow-y:auto;overscroll-behavior:contain;font:400 14px/1.4 Inter,system-ui,sans-serif;color:#2a1a2c;text-align:left}
#tl-key-pop[hidden]{display:none}
#tl-key-pop h2{margin:0 0 8px;font:600 14px/1.2 Inter,system-ui,sans-serif;display:flex;justify-content:space-between;align-items:center}
#tl-key-close{border:0;background:none;font:600 13px Inter,system-ui,sans-serif;color:#4a4250;min-height:44px;padding:0 6px;cursor:pointer;border-radius:6px}
#tl-key-pop ul{list-style:none;margin:0;padding:0;display:grid;gap:8px}
#tl-key-pop li{display:flex;gap:10px;align-items:flex-start}
#tl-key-pop .sw{flex:none;width:26px;height:16px;border-radius:4px;margin-top:2px;box-sizing:border-box}
#tl-key-pop .sw-dash{border:2px dashed #4a4250}
#tl-key-pop .sw-hist{background:#FDF6E9;border:1px solid rgba(180,123,43,.4)}
#tl-key-pop .sw-lore{background:#EEF5F3;border:1px solid #9CC1BA}
#tl-key-pop .sw-doc{background:#fff;border:1px solid rgba(42,26,44,.5);border-left-width:4px}
#tl-key-pop .sw-loc{width:auto;height:auto;font:600 12px Inter,system-ui,sans-serif;color:#2a1a2c;margin-top:1px}
@media (max-width:700px){#tl-key-w{margin-left:8px}#tl-key-pop{position:fixed;left:8px;right:8px;top:auto;bottom:64px;width:auto;max-width:none;max-height:65vh}}   /* a phone: a sheet above the site bar, never under it (06 L-tk-a); the script moves it to <body> there */
</style>"""

BUTTON = """
        <span id="tl-key-w"><!-- TLKEY-13DEC -->
          <button type="button" id="tl-key-btn" aria-expanded="false" aria-controls="tl-key-pop">Key</button>
          <div id="tl-key-pop" role="dialog" aria-labelledby="tl-key-h" hidden>
            <h2><span id="tl-key-h">What the Timeline shows</span><button type="button" id="tl-key-close">Close</button></h2>
            <ul>
              <li><span class="sw sw-dash" aria-hidden="true"></span><span><b>Dashed edge:</b> from a family tree.</span></li>
              <li><span class="sw sw-hist" aria-hidden="true"></span><span><b>Historical context:</b> what was happening in the world at the time.</span></li>
              <li><span class="sw sw-lore" aria-hidden="true"></span><span><b>Family lore:</b> a story handed down in the family.</span></li>
              <li><span class="sw sw-doc" aria-hidden="true"></span><span><b>Photos &amp; documents:</b> a photo or record you can open.</span></li>
              <li><span class="sw sw-loc" aria-hidden="true">Map &rarr;</span><span><b>Locate on Map:</b> shows the place on the map.</span></li>
            </ul>
            <p style="margin:8px 0 0;font-size:13px;color:#4a4250">The switches above turn each kind on or off.</p>
          </div>
        </span>"""

# the Key goes right after the Compact / Waterfall pair: the end of .tlb-right, still inside row 2
ANCHOR = """          <button type="button" data-layout="waterfall" class="tl-layout-btn px-2.5 py-1 rounded-md text-xs font-medium text-inkMuted hover:text-ink transition">Waterfall</button>
        </div>
        </div>"""

SCRIPT = """<script id="tl-key-js">/* TLKEY-13DEC: open/close the Timeline key (Esc, Close, or a click outside) */
(function(){var b=document.getElementById('tl-key-btn'),p=document.getElementById('tl-key-pop'),c=document.getElementById('tl-key-close');if(!b||!p)return;
function fit(){p.style.left='';p.style.right='';p.style.width='';p.style.maxHeight='';if(matchMedia('(max-width:700px)').matches)return;var r=p.getBoundingClientRect(),z=r.width/p.offsetWidth||1;
p.style.width=Math.min(340,(innerWidth-16)/z)+'px';r=p.getBoundingClientRect();
p.style.maxHeight=Math.max(160,(innerHeight-r.top-64)/z)+'px';if(r.left<8){var w=document.getElementById('tl-key-w').getBoundingClientRect();p.style.right='auto';p.style.left=((Math.max(8,Math.min(w.left,innerWidth-8-r.width))-w.left)/z)+'px'}}
function home(){var w=document.getElementById('tl-key-w'),narrow=matchMedia('(max-width:700px)').matches;if(narrow&&p.parentElement!==document.body)document.body.appendChild(p);else if(!narrow&&p.parentElement!==w)w.appendChild(p)}
function set(o,f){if(o)home();p.hidden=!o;b.setAttribute('aria-expanded',String(o));if(o){fit();c.focus()}else if(f){b.focus()}}
b.addEventListener('click',function(e){e.stopPropagation();set(p.hidden)});c.addEventListener('click',function(){set(false,true)});
document.addEventListener('keydown',function(e){if(e.key==='Escape'&&!p.hidden)set(false,true)});
document.addEventListener('click',function(e){if(!p.hidden&&!document.getElementById('tl-key-w').contains(e.target)&&!p.contains(e.target))set(false)});})();
</script>"""


def main():
    check = '--check' in sys.argv
    s = open(PAGE, encoding='utf-8').read()
    t = NOTE_RE.sub('', s)
    if '<style id="tl-key-css">' in t:
        t = OLD_CSS_RE.sub(lambda m: NEW_CSS, t, count=1)
    elif '<style id="tl-key-css">' not in t:
        t = t.replace('</head>', NEW_CSS + '\n</head>', 1)
    if 'id="tl-key-w"' not in t:
        if t.count(ANCHOR) != 1:
            sys.exit('timeline_key_13dec: Compact / Waterfall row not found once in storymap.html')
        t = t.replace(ANCHOR, ANCHOR + BUTTON, 1)
    t = re.sub(r'<script id="tl-key-js">.*?</script>', lambda m: SCRIPT, t, count=1, flags=re.S)
    if 'id="tl-key-js"' not in t:
        t = t.replace('</body>', SCRIPT + '\n</body>', 1)
    if t == s:
        print('timeline_key_13dec: all applied')
        return 0
    if check:
        print('timeline_key_13dec: NOT applied (run without --check)')
        return 1
    open(PAGE, 'w', encoding='utf-8').write(t)
    print('timeline_key_13dec: applied')
    return 0


if __name__ == '__main__':
    sys.exit(main())

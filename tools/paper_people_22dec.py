#!/usr/bin/env python3
"""People on a newspaper article (Founder QC 21 Dec 2026, items 8 and 13). Installs PAPER-PEOPLE-22DEC in discoveries.html.

An article with nobody matched yet never shows a dimmed "People 0":
- papers-data "which": "Taylor Ledford" -> the People button reads "Which Taylor Ledford?" and goes to a short note in the
  caption. It never links a profile: the name is printed, not matched.
- nothing to ask -> the People button is left out.
- "see": [article id, ...] -> "See also" links to related articles (put the link on both).
- "myst": [[mystery id, question], ...] -> a link to that Family Mystery.
- A scan with no typed text: Read the text says so (and why, papers-data "txWhy") instead of being dimmed.
- pdBase drops a ?r= cache tag, so a transcript or name boxes keyed by file name are found.
Identical block in all three archives. Usage (from the archive root): python3 tools/paper_people_22dec.py [--check]
"""
import os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
F = os.path.join(ROOT, 'discoveries.html')
CSS_AT = '#v-caption .pc-who.vf-flash {'
CSS = ('#v-caption .pc-see { display: block; margin: 10px 0 0; padding-top: 8px; border-top: 1px solid var(--hair, rgba(42,26,44,.14)); }  /* PAPER-PEOPLE-22DEC */\n'
       '#v-caption .pc-see > a { display: block; padding: 4px 0; font-size: 13.5px; line-height: 1.45; font-weight: 600; }\n'
       '#v-caption .pc-which > span:not(.pc-h) { font-weight: 400; }\n')
JS_AT = '  /* /VIEWER-FIX-19DEC */\n'
BASE_OLD = "function pdBase(f) { f = String(f || ''); return f.slice(f.lastIndexOf('/') + 1); }"
NOTE_OLD = "n: 'Typed from the clipping by computer and tidied by hand. [?] marks a word we could not read for sure.' };"
NOTE_NEW = "n: 'Typed from the clipping by computer and tidied by hand. [?] marks a word we could not read for sure.' + (t.join(' ').indexOf('[...]') >= 0 ? ' [...] marks letters cut off at the edge of the clipping.' : '') };   // PAPER-PEOPLE-22DEC"
NONE_OLD = "    if (x.tx) return { k: 'Transcript', p: String(x.tx).split(/\\n\\s*\\n/) };\n    return null;\n"
NONE_NEW = ("    if (x.tx) return { k: 'Transcript', p: String(x.tx).split(/\\n\\s*\\n/) };\n"
            "    return { k: 'Transcript', p: [], none: true, n: (x.txWhy || ((x.y || 0) >= 1964 ? 'Clippings from 1964 on are not typed out here.' : 'There is no typed text of this clipping yet.')) + ' The caption tells what it says.' };   // PAPER-PEOPLE-22DEC: say why, never a dimmed button\n")
BASE_NEW = "function pdBase(f) { f = String(f || '').split('?')[0]; return f.slice(f.lastIndexOf('/') + 1); }   // PAPER-PEOPLE-22DEC: a file's ?r= cache tag is not part of its name"

JS = r'''
  /* PAPER-PEOPLE-22DEC (Founder QC 21 Dec 2026, items 8 and 13; tools/paper_people_22dec.py): an article with nobody matched
     yet. A printed name that could be more than one person reads "Which Taylor Ledford?" (papers-data "which") and never
     links a profile; with nothing to ask, the People button is left out instead of a dimmed "People 0".
     "see" links related articles, "myst" the Family Mystery about the article. */
  function ppqIdx(id) { var L = window.DISCOVERY_PAPERS || []; for (var i = 0; i < L.length; i++) if (L[i].id === id) return i; return -1; }
  function ppqExtra(d) {
    var x = d.x || {}, out = '', my = x.myst || [];
    if (!d.pp.length && x.which) out += '<span class="pc-who pc-which" tabindex="-1"><span class="pc-h">Which ' + esc(x.which) + '?</span><span>The paper prints the name ' + esc(x.which) + '. More than one person had that name, so this one is not matched to anyone in the family yet.' + (my.length ? ' The Family Mystery below asks which one it is.' : '') + '</span></span>';
    var see = (x.see || []).map(ppqIdx).filter(function (i) { return i >= 0; });
    if (see.length) out += '<span class="pc-see"><span class="pc-h">See also</span>' + see.map(function (i) { var y = window.DISCOVERY_PAPERS[i]; return '<a href="discoveries.html?view=papers&amp;paper=' + i + '" data-ppq-open="' + i + '">' + esc(y.head) + (y.y ? ' (' + y.y + ')' : '') + '</a>'; }).join('') + '</span>';
    if (my.length) out += '<span class="pc-see"><span class="pc-h">Family Mystery</span>' + my.map(function (m) { return '<a href="mysteries.html?open=' + encodeURIComponent(m[0]) + '&amp;from=finds">' + esc(m[1]) + '</a>'; }).join('') + '</span>';
    return out;
  }
  var ppqShowBase = showInViewer;
  showInViewer = function () {
    ppqShowBase();
    var d = viewer.list[viewer.pos], b = document.getElementById('v-ppl-btn'); b.style.visibility = '';
    b.setAttribute('aria-label', d && d.np ? 'People in this article' : 'People in this record');
    if (!d || !d.np) return;
    var extra = ppqExtra(d); if (extra) document.getElementById('v-caption').insertAdjacentHTML('beforeend', extra);
    if (d.tx && d.tx.none && !d.bx.length && !d.art) { VHL.disabled = true; VHL.setAttribute('aria-pressed', 'false'); }   // nothing on this scan to mark
    if (d.pp.length) return;
    var w = d.x && d.x.which;
    b.hidden = false; b.disabled = !w; b.style.visibility = w ? '' : 'hidden';   // left out, but its slot is kept (the "fixed" rule)
    if (w) { b.lastChild.textContent = ' Which?'; b.setAttribute('aria-label', 'Which? ' + w); }
  };
  var ppqPanelBase = showPanel;
  showPanel = function (k) {
    var d = viewer.list[viewer.pos], cap = document.getElementById('v-caption'), w = cap && cap.querySelector('.pc-which');
    if (k === 'ppl' && w && d && d.np && !d.pp.length) {
      if (viewer.open) ppqPanelBase(viewer.open);   // close Source or Transcript, so the note is in view
      cap.scrollTop += w.getBoundingClientRect().top - cap.getBoundingClientRect().top - 4;
      w.focus({ preventScroll: true });
      w.classList.add('vf-flash'); setTimeout(function () { w.classList.remove('vf-flash'); }, 1200);
      return;
    }
    ppqPanelBase(k);
  };
  /* 06 F-pt-a: a private-store scan first shows a placeholder tile and the signed picture later, so the name boxes are
     placed again whenever the picture loads or changes size, and never drawn over the tile */
  var ppqPlace = pdPlace;
  pdPlace = function () { ppqPlace(); if (/^data:/.test(VIMG.currentSrc || VIMG.src || '')) VMK.hidden = true; };
  VIMG.addEventListener('load', function () { if (!V.hidden) { VMK.removeAttribute('data-for'); pdPlace(); } });
  if (window.ResizeObserver) new ResizeObserver(function () { if (!V.hidden) pdPlace(); }).observe(VIMG);
  document.getElementById('v-caption').addEventListener('click', function (e) {   // a related article opens in the same viewer
    var a = e.target.closest('[data-ppq-open]'); if (!a) return;
    var i = +a.getAttribute('data-ppq-open'), was = pd.at; pd.at = null;
    pdOpen(i); if (pd.at === i) e.preventDefault(); else pd.at = was;
  });
  /* /PAPER-PEOPLE-22DEC */
'''


def main():
    s = open(F, encoding='utf-8').read()
    t = s
    a = t.find('\n  /* PAPER-PEOPLE-22DEC (')
    if a >= 0:   # already there: put in the current block
        b = t.index('  /* /PAPER-PEOPLE-22DEC */\n', a) + len('  /* /PAPER-PEOPLE-22DEC */\n')
        t = t[:a] + JS + t[b:]
        a = t.index('#v-caption .pc-see { ')
        b = t.index(CSS_AT, a)
        t = t[:a] + CSS + t[b:]
    else:
        assert t.count(CSS_AT) == 1 and t.count(JS_AT) == 1, 'anchors not found'
        t = t.replace(CSS_AT, CSS + CSS_AT, 1)
        t = t.replace(JS_AT, JS_AT + JS, 1)
    if NONE_OLD in t:
        t = t.replace(NONE_OLD, NONE_NEW, 1)
    import re
    t = re.sub(r"    return \{ k: 'Transcript', p: \[\], none: true, n: .*?// PAPER-PEOPLE-22DEC: say why, never a dimmed button\n", lambda m: NONE_NEW.split('\n', 1)[1], t, count=1)
    if NOTE_OLD in t:
        t = t.replace(NOTE_OLD, NOTE_NEW, 1)
    if BASE_OLD in t:
        t = t.replace(BASE_OLD, BASE_NEW, 1)
    if '--check' in sys.argv:
        print('paper_people_22dec: ' + ('ok' if t == s else 'not installed'))
        return 0 if t == s else 1
    if t != s:
        open(F, 'w', encoding='utf-8').write(t)
    print('paper_people_22dec: ' + ('installed' if t != s else 'already there'))
    return 0


if __name__ == '__main__':
    sys.exit(main())

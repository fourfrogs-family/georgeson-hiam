#!/usr/bin/env python3
"""Founder QC item 11 follow-up (24 Dec 2026), same file in all three archives. Edits discoveries.html only.
1. "Search" is the empty placeholder, not a label that stays beside the typed words. The box keeps the accessible
   name "Search the Gazette", the magnifier, its place, the clear button and keyboard focus.
2. Under the Gazette result line, "Elsewhere in this family" names up to three people on the public Wheel whose
   names match, each linking to them with how many of their photos and records the archive shows. Gazette counts
   stay truthful (that line is separate from them). People the page never links (its hold list) are skipped.
Idempotent; --check exits 1 if anything would change.
"""
import re, sys, pathlib

MARK = '/* GAZETTE-ELSEWHERE-24DEC */'
OLD_LABEL = '<label for="pd-q" class="pd-ql">Search<span class="sr-pd"> the Gazette</span></label><input type="search" id="pd-q" autocomplete="off"'
NEW_LABEL = '<label for="pd-q" class="sr-pd">Search the Gazette</label><input type="search" id="pd-q" placeholder="Search" autocomplete="off"'
CSS_AT = '#pd-page mark.pd-qm {'
CSS = MARK + '''
#pd-page .pd-qw input::placeholder { color: #4a4250; opacity: 1; font-weight: 600; }
#pd-page .pd-qs .pd-else { display: block; margin-top: 4px; font-size: 13px; color: #1d1b19; }
#pd-page .pd-qs .pd-else a { color: #351f38; font-weight: 600; text-decoration: underline; text-underline-offset: 2px; }
#pd-page .pd-qs .pd-else .nt { display: inline; }
'''
OLD_STAT = "        (all.length && allTyped < all.length ? '<span class=\"nt\">' + allTyped + ' of ' + all.length + ' clippings have a typed transcript so far. Words that appear only in a scan can\\u2019t be found yet.</span>' : '');"
NEW_STAT = "        (all.length && allTyped < all.length ? '<span class=\"nt\">' + allTyped + ' of ' + all.length + ' clippings have a typed transcript so far. Words that appear only in a scan can\\u2019t be found yet.</span>' : '') + pdElsewhere();"
FN_AT = "    function status() {\n      if (!pd.q) { stat.hidden = true; stat.innerHTML = ''; return; }"
FN = '''    function pdElsewhere() {   // GAZETTE-ELSEWHERE-24DEC: matching people on the Wheel, separate from the article count
      var P = window.FF_PEOPLE || [], H = %s, cnt = {};
      [window.FF_ALBUM || [], window.FF_RECORDS || []].forEach(function (L) { L.forEach(function (it) { var seen = {}; (it.pp || []).forEach(function (q) { if (q && q[1] && !seen[q[1]]) { seen[q[1]] = 1; cnt[q[1]] = (cnt[q[1]] || 0) + 1; } }); }); });
      var S = window.FFShare;   // 06 F-ge-a: a branch share link narrows these people the same way as the articles
      var hit = P.filter(function (p) { if (!p.id || H.indexOf(p.id) >= 0) return false; if (S && S.on && !(S.has && S.has(p.b))) return false; /* fail closed: only people in a shared branch */ var h = ' ' + pdFold(p.n) + ' '; return pd.qTerms.every(function (t) { return h.indexOf(t) >= 0; }); });
      if (!hit.length) return '';
      return '<span class="pd-else">Elsewhere in this family: ' + hit.slice(0, 3).map(function (p) { var c = cnt[p.id] || 0;
        return '<a href="wheel.html?person=' + encodeURIComponent(p.id) + '">' + esc(p.n) + '</a>' + (p.y ? ' ' + esc(String(p.y).replace(/\\s*\\u2013\\s*/, '\\u2013')) : '') + (c ? ', ' + c + (c === 1 ? ' photo or record' : ' photos and records') : '');
      }).join('; ') + (hit.length > 3 ? '<span class="nt">; ' + (hit.length - 3) + ' more on the Wheel</span>' : '') + '</span>';
    }
'''


def patch(root):
    p = root / 'discoveries.html'; s = p.read_text(encoding='utf-8'); o = s
    if MARK not in s:
        holds = re.findall(r'!(\[[^\]]*\])\.includes\(q\[1\]\)', s)
        hold = holds[0] if holds else '[]'
        for a, b in ((OLD_LABEL, NEW_LABEL), (OLD_STAT, NEW_STAT)):
            assert s.count(a) == 1, 'discoveries.html changed: ' + a[:50]
            s = s.replace(a, b)
        assert s.count(CSS_AT) == 1 and s.count(FN_AT) == 1
        s = s.replace(CSS_AT, CSS + CSS_AT).replace(FN_AT, (FN % hold) + FN_AT)
    if s != o:
        if '--check' in sys.argv: print('would change discoveries.html'); sys.exit(1)
        p.write_text(s, encoding='utf-8'); print('patched discoveries.html')
    else:
        print('discoveries.html already up to date')


if __name__ == '__main__':
    patch(pathlib.Path(__file__).resolve().parent.parent)

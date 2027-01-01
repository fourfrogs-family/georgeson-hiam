#!/usr/bin/env python3
"""SHARE-TO-ADD-31DEC: the older Share a photo page (share.html) opens Add something (add.html).

Halley, 31 Dec 2026, on what a relative in a country she hasn't approved sees: "Tell them before they send".
Add something asks the country first; share.html sent to the family's Google script and never asked. So every old link
and bookmark to share.html now lands on add.html, the way add-date.html already does. The person it was about
(share.html?person=P010, or a name that fits exactly one person) comes along, and so does the page to go back to.

The form underneath can no longer reach the Google script either (its Content-Security-Policy connects to nothing),
so if the redirect ever fails nothing is sent without the question.

The example family (practice only, sends nothing) keeps its page: add.html there points back to it.

  python3 tools/share_to_add_31dec.py           patch share.html
  python3 tools/share_to_add_31dec.py --check   exit 1 if it is out of date
Run after anything that rewrites share.html's head (forms_port_12dec.py).
"""
import os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CODE = {'georgeson-hiam': 'GH', 'harris-ledford-archive': 'HLA'}[os.path.basename(ROOT)]
PAGE = os.path.join(ROOT, 'share.html')
BLOCK = '''<script id="share-to-add-31dec">/* SHARE-TO-ADD-31DEC (tools/share_to_add_31dec.py): this page now opens Add something. */
(function () {
  var q = new URLSearchParams(location.search), who = (q.get('person') || '').trim(), id = /^P[0-9]{3,6}$/i.test(who) ? who.toUpperCase() : '';
  var plain = function (t) { return String(t || '').toLowerCase().normalize('NFC').replace(/[^\\p{L}\\p{M}\\p{N}]+/gu, ' ').trim(); };
  if (who && !id) { var hit = {}; (window.FF_PEOPLE || []).forEach(function (p) { if (p && p.id && plain(p.n) === plain(who)) hit[p.id] = 1; }); hit = Object.keys(hit); if (hit.length === 1) id = hit[0]; }
  q.delete('person');
  if (id) { q.set('archive', '%s'); q.set('person', id); q.set('kind', q.get('kind') === 'fix' ? 'fix' : 'memory'); } else q.delete('kind');
  try { var r = new URL(document.referrer), home = location.pathname.replace(/[^/]*$/, '');
    if (r.origin === location.origin && r.pathname.indexOf(home) === 0) sessionStorage.setItem('ff-add-from', r.pathname + r.search); else sessionStorage.removeItem('ff-add-from'); } catch (e) { try { sessionStorage.removeItem('ff-add-from'); } catch (e2) {} }
  var s = q.toString(); location.replace('add.html' + (s ? '?' + s : ''));
})();
</script>
''' % CODE


def patch(s):
    s = re.sub(r'<script id="share-to-add-31dec">.*?</script>\n', '', s, flags=re.S)
    s, n = re.subn(r'(<meta http-equiv="Content-Security-Policy" content=")connect-src [^;"]*', r"\1connect-src 'none'", s, count=1)
    assert n == 1, 'share.html: no Content-Security-Policy found'
    at = s.index('</head>')
    return s[:at] + BLOCK + s[at:]


if __name__ == '__main__':
    old = open(PAGE, encoding='utf-8').read(); new = patch(old)
    if '--check' in sys.argv:
        print('share.html is up to date' if old == new else 'share.html is out of date: run tools/share_to_add_31dec.py'); sys.exit(old != new)
    open(PAGE, 'w', encoding='utf-8').write(new); print('share.html patched')

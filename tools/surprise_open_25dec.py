#!/usr/bin/env python3
"""SURPRISE-OPEN-25DEC (Founder QC FQC-045): Surprise me opens ONE find inside the chosen family.

Explore v1.1.22 sends Surprise me in the family picker to discoveries.html?surprise=1 (keeping ?share= and ?branch=).
Discoveries then picks one find (a story, a clipping, a photo or a record) from the finds the visitor may see in the
family, line or person already chosen, and replaces the address with that find, so Back returns to the page Surprise
me was pressed on. The chosen family is not changed and no Done is needed. This tool adds that block to
discoveries.html and pins explore v1.1.22 on every page. Same in all three archives.

  python3 tools/surprise_open_25dec.py          apply
  python3 tools/surprise_open_25dec.py --check  exit 1 if anything would change
Run version_tags.py after (and secret_share.py pages where present).
"""
import os, re, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CHECK = '--check' in sys.argv
ANCHOR = '  /* <!-- /FINDS-ROOM-14DEC --> */'
A, Z = '  /* SURPRISE-OPEN-25DEC */', '  /* /SURPRISE-OPEN-25DEC */\n'
BLOCK = A + r'''
  /* discoveries.html?surprise=1 (Surprise me in the family picker): ONE find inside the family, line or person already
     chosen. The address is replaced, so Back goes to the page Surprise me was pressed on. */
  (function () {
    var q0 = new URLSearchParams(location.search); if (q0.get('surprise') !== '1') return;
    var hide = document.createElement('style'); hide.textContent = 'main{visibility:hidden}'; document.head.appendChild(hide);
    function pickOne() {
      var L = []; try { L = frItems(); } catch (e) {}
      var o = L.length ? L[Math.floor(Math.random() * L.length)] : null, q = new URLSearchParams();
      ['share', 'branch'].forEach(function (k) { if (q0.get(k)) q.set(k, q0.get(k)); });
      if (o && o.kind === 'story') { q.set('view', 'stories'); q.set('book', o.i); }
      else if (o && o.kind === 'paper') { q.set('view', 'papers'); q.set('paper', o.i); }
      else if (o) q.set('photo', String(o.x.f).replace(/^\.\//, ''));
      location.replace(location.pathname + (String(q) ? '?' + q : '') + location.hash);
    }
    if (document.readyState === 'complete') setTimeout(pickOne, 0); else window.addEventListener('load', function () { setTimeout(pickOne, 0); });
  })();
''' + Z
PIN_OLD, PIN_NEW = '/assets/engine/explore/v1.1.21/', '/assets/engine/explore/v1.1.22/'

out = subprocess.run(['git', 'ls-files', '*.html'], cwd=ROOT, capture_output=True, text=True).stdout.split()
changed = []
for f in out:
    p = os.path.join(ROOT, f)
    s0 = s = open(p, encoding='utf-8').read()
    s = s.replace(PIN_OLD, PIN_NEW)
    if f == 'discoveries.html':
        s = re.sub(re.escape(A) + r'.*?' + re.escape(Z), '', s, flags=re.S)
        assert s.count(ANCHOR) == 1, 'anchor'
        s = s.replace(ANCHOR, BLOCK + ANCHOR)
    if s != s0:
        changed.append(f)
        if not CHECK: open(p, 'w', encoding='utf-8').write(s)
print('surprise_open_25dec:', ('would change ' if CHECK else 'changed ') + ', '.join(changed) if changed else 'up to date')
sys.exit(1 if CHECK and changed else 0)

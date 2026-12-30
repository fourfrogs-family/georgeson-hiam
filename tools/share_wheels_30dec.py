#!/usr/bin/env python3
"""The separate Hiam and Berg share Wheels draw names the way the main Wheel does (30 Dec 2026), so a couple's two names face
the same way there too.   python3 -I tools/share_wheels_30dec.py [--check]
The Wheel tools below edit wheel.html only, so each share page is run through them, in order, as wheel.html in a scratch
folder. Idempotent. Another page is built from this one: run secret_share.py pages after this, then version_tags."""
import os, shutil, subprocess, sys, tempfile
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CHECK = '--check' in sys.argv
PAGES = ['wheel-hiam-berg-r7kq4m2x.html']
TOOLS = ['wheel_ring_direction_25dec.py', 'wheel_deep_rings_25dec.py', 'unknown_surname_29dec.py', 'wheel_no_years_29dec.py', 'wheel_couples_30dec.py']
changed = []
for page in PAGES:
    with tempfile.TemporaryDirectory() as tmp:
        os.mkdir(os.path.join(tmp, 'tools'))
        for t in TOOLS:
            shutil.copy(os.path.join('tools', t), os.path.join(tmp, 'tools', t))
        work = os.path.join(tmp, 'wheel.html'); shutil.copy(page, work)
        for t in TOOLS:
            r = subprocess.run([sys.executable, '-I', os.path.join(tmp, 'tools', t)], capture_output=True, text=True)
            if r.returncode:
                sys.exit(f'{page}: {t}: {r.stdout}{r.stderr}')
        new = open(work, encoding='utf-8').read()
    if new != open(page, encoding='utf-8').read():
        changed.append(page)
        if not CHECK:
            open(page, 'w', encoding='utf-8').write(new)
print(('would change: ' if CHECK else 'changed: ') + (', '.join(changed) or 'nothing'))
sys.exit(1 if CHECK and changed else 0)

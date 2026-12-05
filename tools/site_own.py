"""Keep each family site's own settings safe from level-ups, and check every picture the pages ask for exists.
usage: python3 tools/site_own.py [--fix]      (run from the repo root)

Why: on 3 Dec 2026 a level-up copied Halley's Wheel code onto Clint's site and wiped Clint's picture
folder ('./images/'), so the Wheel's person panel showed no pictures (claude/bug-harris-wheel-photos-4dec.md).
Level-ups are hand copies of code blocks plus the shared tools/ scripts, so this guard runs after every
level-up and before every push, on every family site.

The site's own values live in site.json at the repo root, which is never copied between sites:
  img_dir     the picture folder the Wheel puts in front of each file name ('' or './images/')
  branches    branch name -> the surnames line under it (grandparent names included)
  site_name   text every page title must carry (null = not checked)
  git_branches  the site's GitHub branches (for the release chat's notes; not read by the pages)
Each Wheel page carries one line   const IMG_DIR = '...'; // SITE-OWN
and builds picture addresses from it.

Checks (exit 1 if any fails):
  1. Every page with a Wheel picture list has the IMG_DIR line, equal to site.json, and builds
     addresses from IMG_DIR (no hard-coded prefix).  --fix puts the line and the address back.
  2. Branch names (BRANCH_ROOT, BRANCHES) and each branch's surnames line match site.json.
  3. Page titles carry site_name.
  4. Every picture a page asks for exists in the repo (Wheel: IMG_DIR + file name; other pages:
     each relative picture address). Trial pages are checked too.
--fix only ever repairs check 1; anything else is reported for a person to look at.
Written 4 Dec 2026 by the site chat."""
import json, os, re, sys, urllib.parse

FIX = '--fix' in sys.argv
ROOT = os.getcwd()
try:
    CFG = json.load(open(os.path.join(ROOT, 'site.json'), encoding='utf-8'))
except FileNotFoundError:
    sys.exit('site_own.py: no site.json here; run it from the site repo root.')
IMG_DIR = CFG['img_dir']
IMG_LINE = f"    const IMG_DIR = {json.dumps(IMG_DIR).replace(chr(34), chr(39))}; // SITE-OWN: picture folder, from site.json; never copy from another site"
PIC = r'(?:jpe?g|png|webp|gif)'
problems, fixed = [], []

def exists(rel):
    rel = urllib.parse.unquote(rel.split('?')[0].split('#')[0])
    return os.path.isfile(os.path.normpath(os.path.join(ROOT, rel)))

pages = sorted(p for p in os.listdir(ROOT) if p.endswith('.html'))
for p in pages:
    path = os.path.join(ROOT, p)
    s = orig = open(path, encoding='utf-8').read()
    wheel = 'Object.values(SRC).forEach' in s and 'encodeURIComponent(s.f)' in s

    # 1. picture folder
    if wheel:
        m = re.search(r"^.*const IMG_DIR = '([^']*)';.*$", s, re.M)
        if not m or m.group(1) != IMG_DIR:
            if FIX:
                if m: s = s.replace(m.group(0), IMG_LINE, 1)
                else:
                    src = re.search(r'^\s*const SRC = .*$', s, re.M)
                    s = s[:src.end()] + '\n' + IMG_LINE + s[src.end():]
                fixed.append(f'{p}: IMG_DIR set to {IMG_DIR!r}')
            else:
                problems.append(f'{p}: IMG_DIR is ' + (repr(m.group(1)) if m else 'missing') + f', site.json says {IMG_DIR!r}')
        bad = re.findall(r"s\.url = ('[^']*') \+ encodeURIComponent\(s\.f\)", s)
        if bad:
            if FIX:
                s = re.sub(r"s\.url = '[^']*' \+ encodeURIComponent\(s\.f\)", 's.url = IMG_DIR + encodeURIComponent(s.f)', s)
                fixed.append(f'{p}: picture address reads IMG_DIR (was {bad[0]})')
            else:
                problems.append(f'{p}: picture address has a hard-coded folder {bad[0]}; it should read IMG_DIR')
        if s != orig:
            open(path, 'w', encoding='utf-8').write(s)

    # 2. branch names and surnames lines
    m = re.search(r'const BRANCH_ROOT = \{([^}]*)\}', s)
    if m:
        names = re.findall(r'(\w+)\s*:', m.group(1))
        if names != list(CFG['branches']):
            problems.append(f'{p}: BRANCH_ROOT branches {names}, site.json says {list(CFG["branches"])}')
    for name, line in CFG['branches'].items():
        bm = re.search(r'\b' + re.escape(name) + r":\s*\{\s*name:\s*['\"]([^'\"]*)['\"],\s*color:[^,]*,\s*surnames:\s*['\"]([^'\"]*)['\"]", s)
        if 'const BRANCHES = {' in s and bm and (bm.group(1) != name or bm.group(2) != line):
            problems.append(f'{p}: branch {name} reads {bm.group(1)!r} / {bm.group(2)!r}, site.json says {name!r} / {line!r}')
    if 'const BRANCHES = {' in s:
        other = re.findall(r"^\s{6}(\w+): \{\s*$", s[s.index('const BRANCHES = {'):][:4000], re.M)
        extra = [o for o in other if o not in CFG['branches']]
        if extra:
            problems.append(f'{p}: BRANCHES has branches not in site.json: {extra}')

    # 3. title
    if CFG.get('site_name') and p != '404.html':
        t = re.search(r'<title>([^<]*)</title>', s)
        if t and CFG['site_name'] not in t.group(1):
            problems.append(f'{p}: title {t.group(1)!r} lacks {CFG["site_name"]!r}')

    # 4. every picture asked for exists
    missing = set()
    fvals = set(re.findall(r'"f":\s*"([^"]+)"', s))
    if wheel:
        dm = re.search(r"const IMG_DIR = '([^']*)'", s)
        d = dm.group(1) if dm else ''
        missing |= {d + f for f in fvals if not exists(d + f)}
    for ref in set(re.findall(r'["\'(]([^"\'()\s<>]+?\.' + PIC + r')["\')]', s, re.I)):
        if ref.startswith(('http', 'data:', '//', '$')) or '${' in ref: continue
        if ref in fvals: continue                       # a bare file name: the Wheel check above covers it
        if not exists(ref): missing.add(ref)
    for mref in sorted(missing):
        problems.append(f'{p}: picture not in the repo: {urllib.parse.unquote(mref)}')

# Private Wheel entries carry no data (LP-000 N10): tools/wheel/minimize_ancestors.py --check
import subprocess
_g = subprocess.run([sys.executable, '-I', 'tools/wheel/minimize_ancestors.py', '--check'], capture_output=True, text=True)
if _g.returncode: problems += [x for x in _g.stdout.splitlines() if x.startswith(tuple(pages)) or 'carries' in x]
# Publish gate (02 Data Engineering, 5 Dec 2026): the site holds only what the sheet marks Public,
# and no event participant goes unlinked (PRV04). Needs a sheet export kept outside the repo:
# FF_SHEET_EXPORT=/path/to/export. On when site.json says "publish_gate": true.
if CFG.get('publish_gate'):
    _p = subprocess.run([sys.executable, '-I', 'tools/publish_gate.py'], capture_output=True, text=True)
    if _p.returncode:
        problems += [('publish gate: ' + x.strip()[5:].strip()) if x.startswith('  FAIL') else x.strip()
                     for x in _p.stdout.splitlines() if x.startswith('  FAIL') or x.startswith('publish gate:')] or ['publish gate failed']
for f in fixed: print('fixed:', f)
if problems:
    print(f'site_own.py: {len(problems)} problem(s) on {CFG.get("site")}:')
    for x in problems[:60]: print('  ', x)
    if len(problems) > 60: print(f'   ... and {len(problems) - 60} more')
    sys.exit(1)
print(f'site_own.py: {CFG.get("site")} OK ({len(pages)} pages; picture folder {IMG_DIR!r}; branches {", ".join(CFG["branches"])})')

#!/usr/bin/env python3
"""Build the mom's-side share page (Hiam + Berg only) from wheel.html.

Halley, 12 Dec 2026: "a tree for me to share just with my mom's side - Margaret Berg and Thomas Hiam -
for Christmas. Anyone with the link can access." Family celebration 19 Dec 2026.

Same engine and look as wheel.html (one-look rule, 11 Dec): this script only filters the data and
pins the centre. It never edits wheel.html. Re-run after wheel.html changes:

    python3 -I tools/mom_side_tree.py

What it does
- People: keeps only the centre (Mom, ahnentafel 3, shown as "Tom and Margaret's family", no name)
  and everyone behind Grandpa Tom (6) and Grandma Margaret (7). Dad's side is not in the file at all.
- Living people: nobody living gets a name, date, place or picture except Grandpa Tom, who is already
  public on the archive by Halley's 29 Nov 2026 rule. The script stops if any other living person
  would be named.
- Pictures: only pictures already on the public archive pages for these people (held ones are already
  removed there and excluded in _config.yml).
- Privacy of the link: noindex/nofollow/noarchive, no referrer, no social preview tags, not linked from
  any page or sitemap. The file name is not a password: the repository is public, so anyone who looks
  at the repository can find it. It only stops guessing and search engines.
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / 'wheel.html'
OUT = ROOT / 'wheel-hiam-berg-r7kq4m2x.html'   # must start with wheel: ff-footer.js treats wheel* pages as full screen
KEEP_BRANCHES = ('Hiam', 'Berg')

# Additions for the share page, each from the master sheet or from Halley herself (13 Dec 2026).
# They go on the archive Wheel too once its next build reads the master sheet.
PERSON_ADD = {
    'P007': {
        'otherNames': 'Peggy; Margaret A. Hiam (married name)',   # People!C6 (Halley 13 Dec; 1996 death notice)
        'deathDate': 'November 1996',                # People!Z6/AB6, Star Tribune death notice 18 Nov 1996 (Images row 713)
        'notes': 'Born 14 August 1941 in Waterloo-Rural, Black Hawk Co., Iowa, while her father Elmo worked there as a machinist. '
                 'In April 1950 the family lived in Fargo, North Dakota, where Elmo worked as a body-and-fender man in car sales and repair. '
                 'She was living in Coon Rapids, Minnesota, when she died in November 1996, aged 55. Her funeral was held on '
                 '20 November at Thurston-Lindberg Funeral Home in Anoka, and she was buried at Morningside Memorial Gardens.',
        'burial': 'Morningside Memorial Gardens, Coon Rapids, Minnesota',   # People!AE6 (Find a Grave 51511808)
        'images': [{
            'url': 'img-f2aarb5j88.jpg',
            'title': 'Margaret (Peggy) at home, early 1970s',
            'year': 'c. 1970',
            'caption': 'Grandma Peggy at home, cropped from a family snapshot taken with Tom and their children. '
                       'The date is estimated from the children\'s ages; the place is not recorded.',
            'citation': 'Family collection: print scan 1191234-18P-018 (Halley\'s family-history Drive). '
                        'Crop of the uncropped original, pixels unchanged, made 13 Dec 2026. '
                        'The full photo shows living relatives and is not on this page.',
            'type': 'Portrait', 'hero': True, 'shared': True,
            'hh': 'Margaret (Peggy) at home, early 1970s', 'hk': 'Photo · about 1970',
        }],
    },
}
LIVING_NAMED_OK = {'P006'}


def sub_json(s, name, fn):
    m = re.search(r'(const ' + name + r' = )(\{.*?\})(;\n)', s, re.S)
    if not m:
        sys.exit(f'{name} not found in wheel.html')
    data = json.loads(m.group(2))
    data = fn(data)
    return s[:m.start(2)] + json.dumps(data, ensure_ascii=False) + s[m.end(2):]


def under(a, root):
    while a > root:
        a //= 2
    return a == root


def replace_once(s, old, new):
    if s.count(old) != 1:
        sys.exit(f'expected exactly one match for: {old[:80]!r} (found {s.count(old)})')
    return s.replace(old, new)


def main():
    s = SRC.read_text(encoding='utf-8')

    def people(A):
        keep = {}
        for k, p in A.items():
            a = int(k)
            if a in (1, 3) or under(a, 6) or under(a, 7):
                keep[k] = p
        # Halley (1) stays only as a hidden stub some code reads; nothing of hers is shown.
        keep['1'] = {**keep['1'], 'name': 'Private', 'given': 'Private', 'rel': ''}
        c = dict(keep['3'])
        c.update({'private': True, 'name': 'Private', 'given': 'Private', 'surname': '',
                  'rel': "Tom and Margaret's family", 'branch': 'All', 'images': [], 'life': [], 'src': [],
                  'notes': '', 'source': ''})
        c.pop('sex', None)
        keep['3'] = c
        for p in keep.values():
            add = PERSON_ADD.get(p.get('pid'))
            if add:
                for k, v in add.items():
                    if isinstance(v, list):   # wheel.html may already carry it (added there 13 Dec 2026)
                        have = {x.get('url') for x in p.get(k, [])}
                        p[k] = [x for x in v if x.get('url') not in have] + p.get(k, [])
                    else:
                        p[k] = v
        return keep

    s = sub_json(s, 'ANCESTORS', people)
    A = json.loads(re.search(r'const ANCESTORS = (\{.*?\});\n', s, re.S).group(1))

    # Fail closed on living people: anyone living must be private, unless listed above.
    living_named = [p['pid'] for p in A.values() if not p.get('private') and p.get('pid') not in LIVING_NAMED_OK
                    and not p.get('deathDate') and not (p.get('lifespan') or '').strip()]
    born_recent = []
    for p in A.values():
        m = re.match(r'(\d{4})', p.get('lifespan') or '')
        if m and int(m.group(1)) > 1925 and not p.get('deathDate') and not p.get('private') and p['pid'] not in LIVING_NAMED_OK:
            born_recent.append(p['pid'])
    if born_recent:
        sys.exit(f'possible living people shown with details: {born_recent}')
    if living_named:
        print('note: shown with no dates at all (check each is deceased):', living_named)

    # Sources: only those these people use AND that have a picture file on the site. Drive-only items
    # (s.f empty) are private family photos that need a Google sign-in; they never go on a shared link.
    S_all = json.loads(re.search(r'const SRC = (\{.*?\});\n', s, re.S).group(1))
    on_site = {k for k, v in S_all.items() if v.get('f')}
    used = {k for p in A.values() for k in (p.get('src') or [])} & on_site

    def trim_src(A):
        for p in A.values():
            p['src'] = [k for k in (p.get('src') or []) if k in used]
        return A
    s = sub_json(s, 'ANCESTORS', trim_src)
    A = json.loads(re.search(r'const ANCESTORS = (\{.*?\});\n', s, re.S).group(1))
    s = sub_json(s, 'SRC', lambda S: {k: v for k, v in S.items() if k in used})

    # Thumbnail focus hints only for pictures on this page.
    m = re.search(r'(const IMG_FOCUS = \[)(.*?)(\n    \];)', s, re.S)
    if not m:
        sys.exit('IMG_FOCUS not found')
    pics = set(re.findall(r'"(?:url|f)": "([^"]+)"', s))
    kept_focus = [ln for ln in re.findall(r"\n\s*\['[^']*', '[^']*'\],?", m.group(2))
                  if any(re.search(r"\['([^']*)'", ln).group(1) in u for u in pics)]
    s = s[:m.start(2)] + ''.join(ln.rstrip(',') + ',' for ln in kept_focus).rstrip(',') + s[m.end(2):]

    # No picture that the site holds back (_config.yml exclude) may be referenced.
    held = set(re.findall(r'^\s*-\s*(?:web/)?(img-[\w.-]+)', (ROOT / '_config.yml').read_text(), re.M))
    refs = set(re.findall(r'img-[a-z0-9]{10}\.(?:jpg|png)', s))
    if refs & held:
        sys.exit(f'held pictures referenced: {sorted(refs & held)}')
    for r in refs:
        if not (ROOT / r).exists():
            print('note: picture file missing on site:', r)
    pids = {p['pid'] for p in A.values() if not p.get('private')}

    def marked(s, tag, fn):
        m = re.search(r'/\*' + tag + r'-START\*/(\{.*?\})/\*' + tag + r'-END\*/', s, re.S)
        if not m:
            sys.exit(tag + ' not found')
        return s[:m.start(1)] + json.dumps(fn(json.loads(m.group(1))), ensure_ascii=False) + s[m.end(1):]

    s = marked(s, 'STORY-PEOPLE', lambda D: {k: v for k, v in D.items() if k in pids})
    titles = {x for k, v in json.loads(re.search(r'STORY-PEOPLE-START\*/(\{.*?\})/\*', s, re.S).group(1)).items() for x in v}
    s = marked(s, 'STORY-TEXT', lambda D: {k: v for k, v in D.items() if k in titles})
    s = marked(s, 'STAR-SUN', lambda D: {k: v for k, v in D.items() if k in pids})
    places = set()
    for p in A.values():
        for ev in p.get('life') or []:
            if len(ev) > 2 and ev[2]:
                places.add(ev[2])
    s = sub_json(s, 'PLACES', lambda P: {k: v for k, v in P.items() if k in places})
    s = sub_json(s, 'FAMILY', lambda F: {k: v for k, v in F.items() if k in A and k not in ('1', '2', '3')})

    # Only the two mom's-side branches.
    # BRANCH_ROOT keeps all four (tools/site_own.py checks it against site.json); slots 4 and 5 have
    # nobody in this file and centreWheelOn sends them back to the centre.
    m = re.search(r'const BRANCHES = \{\n(.*?)\n    \};', s, re.S)
    body = m.group(1)
    blocks = re.findall(r'      (\w+): \{.*?\n      \}', body, re.S)
    kept = [b for b in re.findall(r'(      \w+: \{.*?\n      \})', body, re.S)
            if re.match(r'\s*(\w+):', b).group(1) in KEEP_BRANCHES]
    if len(kept) != 2:
        sys.exit(f'BRANCHES parse failed: {blocks}')
    s = s[:m.start(1)] + ',\n'.join(kept) + s[m.end(1):]

    # The centre is Tom and Margaret's family (3), never Halley (1).
    s = replace_once(s, "rootAhn: 1,            // the person at the centre of the wheel (1 = the whole family)",
                     "rootAhn: 3,            // share page: the centre is Tom and Margaret's family (mom's side only)")
    # wheel.html has had a movable home since the branch-share work (13 Dec, PR 45): WHEEL_HOME and underHome().
    # Pinning the home to 3 keeps every re-centre (centreWheelOn, a person not on the wheel, Home) on mom's side.
    s, n = re.subn(r'    let WHEEL_HOME = 1;[^\n]*', "    let WHEEL_HOME = 3;   // share page: the wheel's home is Tom and Margaret's family", s, count=1)
    if n != 1:
        sys.exit('WHEEL_HOME not found')

    # The archive's "Who would you like to explore?" shell (tools/explore_nav_14dec.py, 14 Dec): its people list,
    # family picker and Surprise me cover the whole archive (Dad's side too), and the shell links into the rest
    # of the site. This page has no site navigation by design, so the shell stays off and family-lines.js is
    # put back the way the shell found it.
    s = re.sub(r'<!-- EXPLORE-NAV-14DEC -->.*?<!-- /EXPLORE-NAV-14DEC -->', '', s, flags=re.S)
    s = s.replace('<!-- EXPLORE-NAV-FL ', '').replace(' EXPLORE-NAV-FL -->', '')
    for bad in ('explore-people-data.js', 'nav-shell.js', 'explore.js', 'FF_SHELL_SITE', 'FF_PEOPLE'):
        if bad in s:
            sys.exit(f'share page still carries {bad}: check tools/explore_nav_14dec.py markers')

    # This page is already one branch pair and takes no suggestions: no branch-share link maker or hook,
    # no "+ Add a child / + Add a relative" (the page stays read-only, as it was built for 19 Dec).
    for pat, what in ((r'<script src="/assets/engine/v[0-9.]+/branch-share\.js"[^>]*></script>\n?', 'branch-share tag'),
                      (r'<script id="branch-share-wheel">.*?</script>\n?', 'branch-share hook'),
                      (r'<script src="/assets/engine/v[0-9.]+/add-relative\.js"[^>]*></script>\n?', 'add-relative tag')):
        s, n = re.subn(pat, '', s, count=1, flags=re.S)
        if n > 1:
            sys.exit(f'{what}: more than one')

    # Family lines row: only the Hiam and Berg lines.
    s = replace_once(s, '<script src="family-lines-data.js?v=671c07ca"></script>',
                     '<script src="family-lines-data.js?v=671c07ca"></script>'
                     '<script>(function(){var D=window.FF_LINES_DATA;if(D&&D.branches)'
                     'D.branches=D.branches.filter(function(b){return b.key==="hiam"||b.key==="berg";})'
                     '.sort(function(x,y){return (x.key==="hiam"?0:1)-(y.key==="hiam"?0:1);});})();</script>')   # Hiam before Berg, as in the share link

    # Hub card, family links, root banner and wedge label: wheel.html already names the home "Their family" /
    # "Family" and hides anything above it (WHEEL_HOME, underHome), so only the wording below changes here.
    s = replace_once(s, 'Living Individual Masked', 'Living family')
    # wheel.html no longer explains privacy on this card (Halley 13 Dec 3:15 pm rule); the share page keeps its own line
    H2 = '<h2 class="font-serif text-2xl font-semibold text-ink mt-1.5">Private</h2>'
    s = replace_once(s, H2, H2 + '\n              <p class="text-xs text-muted leading-relaxed mt-2">\n                '
                     "Tom and Margaret's children and grandchildren are living, so their names and details are kept off this shared page.\n              </p>")
    # List view (shared tree-list.js starts at 1): start it at the centre instead.
    m = re.findall(r'<script src="/assets/engine/v[0-9.]+/tree-list\.js"></script>', s)
    if len(m) != 1:
        sys.exit(f'expected one tree-list.js tag (found {len(m)})')
    s = replace_once(s, m[0], m[0] + '\n'
                     '<script id="share-list-root">document.addEventListener("DOMContentLoaded",function(){'
                     'var sec=document.getElementById("tree-list");if(!sec)return;var top=sec.querySelector(":scope > ul > li");'
                     'var mid=top&&top.querySelector(":scope > ul > li");if(mid){top.replaceWith(mid);'
                     'var n=mid.querySelector(".tl-n"),m=mid.querySelector(".tl-m");if(n)n.textContent="Their family";'
                     'if(m)m.textContent="Tom and Margaret\'s children and grandchildren (living, kept private)";}'
                     'var sub=sec.querySelector(".tl-sub");if(sub)sub.textContent=sub.textContent.replace("starting from the home generation","starting from Tom and Margaret\'s family");});</script>')

    # Head: not indexed, no previews, no referrer, plain title.
    s = re.sub(r'\s*<meta property="og:[^>]*>|\s*<meta name="twitter:[^>]*>', '', s)
    s = replace_once(s, '<meta name="robots" content="noindex" />',
                     '<meta name="robots" content="noindex, nofollow, noarchive, nosnippet, noimageindex" />\n'
                     '  <meta name="referrer" content="no-referrer" />')
    s = re.sub(r'<title>.*?</title>', '<title>Hiam and Berg family tree</title>', s, count=1)

    # Header: no links into the rest of the archive.
    s, n = re.subn(r'\s*<div class="site-nav-spacer".*?<a class="site-home".*?</a>\n', '\n', s, count=1, flags=re.S)
    if n != 1:
        sys.exit('site nav not found')
    s = replace_once(s, '<div id="branch-pills"',
                     '<h1 class="share-title" style="margin:0;font:700 18px/1.2 \'Playfair Display\',Georgia,serif;color:#2a1a2c">'
                     'The Hiam and Berg family</h1>\n      <div id="branch-pills"')

    # Sharer credits: a person named as having shared an item ("shared by First (Maiden) Last, 2026")
    # becomes "a family member" by rule, so no living relative's name is needed here or in the page
    # (sheet "Share publicly?"; Halley's 12 Dec 2026 share-form rule: credit is opt-in).
    # Ancestry user names and "the ... families" are left as they are.
    s = re.sub(r'shared by (?!a family member|the )([A-Z][\w.\'-]*(?: \([\w.\'-]+\))?(?: [A-Z][\w.\'-]*)+)',
               'shared by a family member', s)
    # Usernames on Ancestry and similar sites (lower-case or with digits, e.g. "shared on Ancestry by abc12"):
    # same rule, whatever the case (06 F-mt-a, 13 Dec 2026).
    s = re.sub(r'shared (on [A-Z][\w.]* )?by (?!a family member\b|the )([a-z][\w.-]*\d[\w.-]*|[a-z][a-z0-9_.-]*[0-9_][\w.-]*|[a-z0-9_.-]+(?=[)\s,.;"]))',
               lambda m: 'shared ' + (m.group(1) or '') + 'by a family member', s)

    # Profile pictures (tools/profile_photos.py, georgeson PR 70): the block comes over from wheel.html.
    # Keep only picks for people on this page, and context pictures for places this page still uses,
    # so no one from Dad's side is named in the page source.
    m = re.search(r'(    const FF_PROFILE = )(\{.*?\})(;\n)', s)
    if m:
        on_page = set(re.findall(r'"pid": "(P\d+)"', s[:m.start()] + s[m.end():]))
        picks = {k: v for k, v in json.loads(m.group(2)).items() if k in on_page}
        s = s[:m.start(2)] + json.dumps(picks, ensure_ascii=False, sort_keys=True) + s[m.end(2):]
    m = re.search(r'(    const FF_CONTEXT = )(\[.*?\])(;\n)', s)
    if m:
        rest = s[:m.start()] + s[m.end():]
        ctx = [c for c in json.loads(m.group(2)) if any(f'"{pl}"' in rest for pl in c.get('places', []))]
        s = s[:m.start(2)] + json.dumps(ctx, ensure_ascii=False) + s[m.end(2):]

    s = s.replace('<!-- TOP EDITORIAL HEADER & CONTROLS -->',
                  '<!-- SHARE PAGE built by tools/mom_side_tree.py from wheel.html. Do not edit by hand. -->\n'
                  '  <!-- TOP EDITORIAL HEADER & CONTROLS -->', 1)
    OUT.write_text(s, encoding='utf-8')
    print('wrote', OUT.name, len(A), 'people')


if __name__ == '__main__':
    main()

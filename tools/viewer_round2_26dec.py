"""Picture viewers, round 2 (Halley, 26 Dec 2026, every archive; identical in every family archive).

  "there is a space of a few sentences between the image and the start of the text ... on every slide"
  "sitewide, when i zoom on an image i want to control the level of zoom. right now it is all or nothing"
  "we can say 'share some information about this photo' when we don't have a lot of information on a photo.
   however, we should never have zero information on a photo."
  Red flag: "a little red flag so if anything was suspect ... they could just tell us what they felt." (no remove button)
  "Tag is there so we don't need 'the others are not named'" (no caption says who is or isn't named)
  Two copies of one picture (a small and a large scan) are one item.

What it does, on every page with a picture viewer (Collection/Discoveries #v-img, Wheel #lb-img, StoryMap #lightbox-img):
  - writes ff-viewer2.js (from tools/viewer2/ff-viewer2.js) and loads it last, with this archive's settings:
    family code for Add something links, and tools/viewer2-same.json (small copy -> large copy);
  - Collection/Discoveries keep their own zoom group: its steps become 125/150/200/300 % and Fit shows the level
    (tools/zoom_predictable_24dec.py is changed the same way, so a rerun keeps it);
  - stamps the brand feedback script (the red flag opens its card about one picture) with its file's fingerprint.
Run after the builders and viewer tools, before linker / version_tags / secret_share pages.
    python3 -I tools/viewer_round2_26dec.py [--check]
"""
import glob, hashlib, json, os, re, sys, urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REPO = os.path.basename(ROOT)
CODE = {'georgeson-hiam': 'GH', 'harris-ledford-archive': 'HLA'}.get(REPO, '')
SRC = os.path.join(ROOT, 'tools', 'viewer2', 'ff-viewer2.js')
SAME = os.path.join(ROOT, 'tools', 'viewer2-same.json')
MARK2 = re.compile(r'\n?<!-- FF-VIEWER2-26DEC -->.*?<!-- /FF-VIEWER2-26DEC -->', re.S)
VIEWER = re.compile(r'id="(?:v-img|lb-img|lightbox-img)"|src="mysteries-page\.js')   # Family Mysteries draws #v-img from its script
FEED = re.compile(r'(/assets/feedback/ff-feedback\.js)(?:\?v=[0-9a-f]*)?')
OLD_STEPS, NEW_STEPS = 'var ZSTEP = [0, 160, 240, 360];', 'var ZSTEP = [0, 125, 150, 200, 300];   /* VIEWER2-26DEC: smaller steps */'
OLD_FIT = "document.getElementById('v-zfit').disabled = off || z <= 0;"
NEW_FIT = OLD_FIT + " var zf = document.getElementById('v-zfit'); zf.firstChild.nodeValue = z ? ZSTEP[z] + '%' : 'Fit'; zf.setAttribute('aria-label', z ? 'Zoomed to ' + ZSTEP[z] + '%. Back to fit' : 'Fit to window');   /* VIEWER2-26DEC */"


def feedback_stamp():
    sib = os.path.join(os.path.dirname(ROOT), 'fourfrogs-family.github.io', 'assets', 'feedback', 'ff-feedback.js')
    try:
        b = open(sib, 'rb').read() if os.path.isfile(sib) else urllib.request.urlopen('https://fourfrogs.family/assets/feedback/ff-feedback.js', timeout=30).read()
        return hashlib.sha1(b).hexdigest()[:8]
    except Exception:
        return ''


def page_text(t, cfg, fv):
    block = ('<!-- FF-VIEWER2-26DEC --><script>window.FF_VIEWER2 = ' + json.dumps(cfg, separators=(',', ':')) + ';</script>'
             '<script src="ff-viewer2.js" defer></script><!-- /FF-VIEWER2-26DEC -->')
    body = t.find('</head>')
    t = MARK2.sub(lambda m: '' if m.start() < body else m.group(0), t)   # never in the head (an earlier build put one in a comment there)
    t, k = re.subn(r'<!-- FF-VIEWER2-26DEC -->.*?<!-- /FF-VIEWER2-26DEC -->', lambda m: block, t, flags=re.S)   # in place, so other tools' end-of-page blocks keep their order
    if not k:
        i = t.rfind('</body>')
        t = t[:i] + block + '\n' + t[i:] if i >= 0 else t + '\n' + block
    if fv:
        t = FEED.sub(lambda m: m.group(1) + '?v=' + fv, t)
    if OLD_STEPS in t:
        t = t.replace(OLD_STEPS, NEW_STEPS)
    if OLD_FIT in t and NEW_FIT not in t:
        t = t.replace(OLD_FIT, NEW_FIT)
    return t


def stamper():
    ns = {}
    f = os.path.join(ROOT, 'tools', 'version_tags.py')
    if os.path.isfile(f):
        exec(compile(open(f).read().split("\nif __name__ == '__main__':")[0], f, 'exec'), ns)
    return ns.get('stamp', lambda t, root='.': t)


def main():
    check = '--check' in sys.argv
    os.chdir(ROOT)
    stamp = stamper()
    same = json.load(open(SAME)) if os.path.isfile(SAME) else {}
    same = {k: v for k, v in same.items() if not k.startswith('_')}
    cfg = {'code': CODE, 'same': same}
    js = open(SRC, encoding='utf-8').read()
    fv = feedback_stamp()
    bad = []
    want = {'ff-viewer2.js': js}
    for page in sorted(glob.glob('*.html')):
        t = open(page, encoding='utf-8').read()
        if not VIEWER.search(t):
            continue
        want[page] = page_text(t, cfg, fv)
    pages = [k for k in want if k.endswith('.html')]
    tool = os.path.join('tools', 'zoom_predictable_24dec.py')
    if os.path.isfile(tool):
        t = open(tool, encoding='utf-8').read()
        want[tool] = t.replace(OLD_STEPS, NEW_STEPS).replace(OLD_FIT, NEW_FIT) if NEW_FIT not in t else t.replace(OLD_STEPS, NEW_STEPS)
    if not check: open('ff-viewer2.js', 'w', encoding='utf-8').write(js)
    for k in pages:
        want[k] = stamp(want[k])
    for f, new in want.items():
        old = open(f, encoding='utf-8').read() if os.path.isfile(f) else None
        if old == new:
            continue
        bad.append(f)
        if not check:
            open(f, 'w', encoding='utf-8').write(new)
    if check:
        if bad:
            print('viewer_round2: out of date:', ', '.join(bad)); sys.exit(1)
        print('viewer_round2: up to date'); return
    print('viewer_round2: %s (%d files) feedback v=%s same=%d' % ('written' if bad else 'no change', len(bad), fv or '?', len(same)))


if __name__ == '__main__':
    main()

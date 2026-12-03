# Pre-publish privacy scan of a site folder (rules doc §26): photo GPS and camera data,
# email addresses, keys and tokens, form endpoints, sheet/Drive IDs, SSN-like and phone-like
# numbers, password-like strings and street addresses. It changes nothing.
# usage: python3 -I site_audit.py SITE_DIR
import sys, os, re
from PIL import Image
root = sys.argv[1]
gps, cam, ser = [], 0, []
texts = []
for dp, dn, fn in os.walk(root):
    if '.git' in dp.split(os.sep): continue
    for f in fn:
        p = os.path.join(dp, f); rel = os.path.relpath(p, root)
        if f.lower().endswith(('.jpg', '.jpeg', '.png', '.webp')):
            try:
                ex = Image.open(p).getexif()
                g = ex.get_ifd(0x8825)
                if g and (2 in g or 4 in g): gps.append(rel)
                if ex.get(0x010F) or ex.get(0x0110): cam += 1
                sub = ex.get_ifd(0x8769)
                if sub.get(0xA431): ser.append(rel)
            except Exception as e:
                pass
        elif f.lower().endswith(('.html', '.js', '.py', '.gs', '.json', '.md', '.txt', '.csv')):
            texts.append((rel, open(p, 'r', errors='replace').read()))
print('images with GPS location:', len(gps))
for g in gps[:40]: print('   ', g)
print('images with camera make/model:', cam, '| with camera serial number:', len(ser))
pats = {
 'email address': r'[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}',
 'api key / token': r'(AIza[0-9A-Za-z_-]{30,}|ghp_[0-9A-Za-z]{30,}|github_pat_[0-9A-Za-z_]{30,}|sk-[A-Za-z0-9]{20,}|xox[bp]-[0-9A-Za-z-]{20,})',
 'apps script endpoint': r'https://script\.google\.com/macros/s/[A-Za-z0-9_-]+/exec',
 'google sheet/drive id': r'(docs\.google\.com/spreadsheets/d/[A-Za-z0-9_-]{20,}|drive\.google\.com/(?:file/d/|drive/folders/|open\?id=)[A-Za-z0-9_-]{15,})',
 'ssn-like number': r'(?<![\d-])\d{3}-\d{2}-\d{4}(?![\d-])',
 'password/secret word': r'(?i)(password|passwd|secret|api[_-]?key|token)\s*[:=]\s*["\'][^"\']{4,}["\']',
 'phone-like number': r'(?<![\d.])\(?\d{3}\)?[ -]\d{3}-\d{4}(?!\d)',
 'street address-like': r'\b\d{2,5} [A-Z][a-z]+ (Street|St\.|Avenue|Ave\.?|Road|Rd\.?|Drive|Dr\.|Lane|Boulevard|Blvd\.?)\b',
}
for name, pat in pats.items():
    hits = {}
    for rel, t in texts:
        m = set(x if isinstance(x, str) else x[0] for x in re.findall(pat, t))
        if m: hits[rel] = m
    tot = sum(len(v) for v in hits.values())
    print(f'{name}: {tot} distinct in {len(hits)} files')
    for rel, m in list(hits.items())[:6]:
        sample = sorted(m)[:4]
        if name in ('ssn-like number',): sample = [s[:3] + '-XX-XXXX' for s in sample]
        if name == 'password/secret word': sample = [s[:25] + '…' for s in sample]
        print('    ', rel, '→', len(m), sample)

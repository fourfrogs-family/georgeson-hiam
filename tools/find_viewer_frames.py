"""List site images that still carry another website's image viewer around them.

Rule (rules doc, section 1): a crop never includes the image viewer's own overlays (a title bar, a page counter,
zoom buttons, the viewer's dark background). This finds the common case: a picture saved as a screenshot of a
viewer, with a white title bar across the top and a flat dark-grey frame down both sides. It changes nothing;
re-cut each file it lists by hand and save it under the same file name.

Run from the repo root:  python3 -I tools/find_viewer_frames.py
It is a rough check: a viewer with a different colour scheme will not be caught, so look at new images by eye too.
"""
import glob
import numpy as np
from PIL import Image

hits = []
for f in sorted(glob.glob('*.jpg') + glob.glob('*.jpeg') + glob.glob('*.png')):
    try:
        im = Image.open(f).convert('RGB')
    except Exception:
        continue
    im.thumbnail((300, 300))
    a = np.asarray(im).astype(int)
    h, w, _ = a.shape
    side = max(2, w // 12)
    band = np.concatenate([a[:, :side].reshape(-1, 3), a[:, -side:].reshape(-1, 3)])
    dark = (np.abs(band - 36).sum(axis=1) < 18).mean()          # flat dark grey, as in most viewers
    white_top = (a[:max(2, h // 14)].mean(axis=2) > 245).mean()  # a white title bar across the top
    if dark > 0.6 and white_top > 0.6:
        hits.append(f)
print('%d image(s) look like viewer screenshots' % len(hits))
for f in hits:
    print('  ' + f)

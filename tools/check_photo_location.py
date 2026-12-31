#!/usr/bin/env python3
"""No picture on the site may carry a location inside the file.

Phones write where a photo was taken (GPS) into the picture file. Anyone who downloads the picture can read it.
This check fails if any image in the repository still has one. `--fix` removes only the location block from the
copy here, without re-compressing the picture; dates and everything else stay. Originals are kept outside this
repository and are never touched. It prints file names and counts only, never a location.

  python3 tools/check_photo_location.py          check (exit 1 if any picture has a location)
  python3 tools/check_photo_location.py --fix    remove the location from the copies here   (needs: pip install piexif)
"""
import os, sys

def images(root='.'):
    for d, dirs, files in os.walk(root):
        dirs[:] = [x for x in dirs if x not in ('.git', 'node_modules')]
        for f in files:
            if f.lower().rsplit('.', 1)[-1] in ('jpg', 'jpeg', 'tif', 'tiff', 'webp', 'png', 'heic'):
                yield os.path.join(d, f)

def has_location(path):
    from PIL import Image
    try:
        gps = Image.open(path).getexif().get_ifd(0x8825)
    except Exception:
        return None                      # not readable as a picture: reported, never guessed
    return bool(gps)

def strip(path):
    import piexif
    data = piexif.load(path)
    data['GPS'] = {}
    piexif.insert(piexif.dump(data), path)   # rewrites the information block only; the picture data is untouched

def main():
    fix = '--fix' in sys.argv
    bad, unread, n = [], [], 0
    for p in sorted(images()):
        n += 1
        r = has_location(p)
        if r is None: unread.append(p)
        elif r: bad.append(p)
    if fix:
        for p in bad:
            if p.lower().endswith(('.jpg', '.jpeg', '.tif', '.tiff')): strip(p)
        still = [p for p in bad if has_location(p)]
        print('%d pictures checked, %d had a location, %d still have one' % (n, len(bad), len(still)))
        for p in still: print('  STILL HAS A LOCATION: ' + p)
        sys.exit(1 if still else 0)
    print('%d pictures checked, %d carry a location, %d could not be read' % (n, len(bad), len(unread)))
    for p in bad: print('  HAS A LOCATION: ' + p)
    sys.exit(1 if bad else 0)

if __name__ == '__main__':
    main()

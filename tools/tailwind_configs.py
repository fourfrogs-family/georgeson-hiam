#!/usr/bin/env python3
"""Write tools/tailwind-<page>.config.js for storymap and wheel from each page's own tailwind.config (taken from the page
itself, or from a git revision when the page is already self-hosted), with the brand neutrals swapped in, so the
compiled vendor/tailwind-<page>.css carries the same colours as the page. Rebuild line is in each config file.
Run from the repo root:  python3 tools/tailwind_configs.py [--rev <git rev holding the CDN version>]"""
import argparse, pathlib, re, subprocess

ap = argparse.ArgumentParser(); ap.add_argument('--rev'); a = ap.parse_args()
NEUTRALS = {"1e2421": "2a1a2c", "3c4540": "4a4250", "3d4541": "4a4250", "545e58": "4a4250", "57605b": "4a4250",
            "6b736e": "6a5f6d", "f9f7f2": "f8f5ee", "faf8f4": "f8f5ee", "e5dfd3": "e4dccf", "e2ddd3": "e4dccf", "ddd6c8": "e4dccf"}
for page in ('storymap', 'wheel'):
    src = subprocess.run(['git', 'show', f'{a.rev}:{page}.html'], capture_output=True, text=True, check=True).stdout if a.rev \
        else pathlib.Path(f'{page}.html').read_text()
    m = re.search(r'tailwind\.config = (\{.*?\n\s*\});\s*</script>', src, re.S)
    body = m.group(1)
    for x, y in NEUTRALS.items():
        body = re.sub('#' + x + r'\b', '#' + y, body, flags=re.I)
    content = [f'{page}.html'] + [p for p in ('pictures.js', 'pictures-web.js', 'brand.js') if pathlib.Path(p).exists()]
    out = (f'// Rebuild (from the repo root): npx tailwindcss@3.4.17 -c tools/tailwind-{page}.config.js -i tools/tailwind-in.css -o vendor/tailwind-{page}.css --minify\n'
           f'module.exports = Object.assign({body}, {{content: {content!r}}});\n')
    pathlib.Path(f'tools/tailwind-{page}.config.js').write_text(out)
    print('wrote', f'tools/tailwind-{page}.config.js', content)
pathlib.Path('tools/tailwind-in.css').write_text('@tailwind base;\n@tailwind components;\n@tailwind utilities;\n')

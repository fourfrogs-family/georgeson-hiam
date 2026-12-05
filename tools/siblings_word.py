"""QC N21 (Halley, 4 Dec 2026, all sites): the site says "Siblings", never "Brothers and sisters".
    python3 -I tools/siblings_word.py      # from the repo root; safe to run again; never touches tools/cards/
"""
import glob, os
SWAPS = [("block('Brothers and sisters'", "block('Siblings'"),
         ("block('Half-brothers and half-sisters'", "block('Half-siblings'"),
         ("and his brothers and sisters", "and his siblings"),
         ("and her brothers and sisters", "and her siblings"),
         ("(brothers and sisters)", "(siblings)")]
files = [f for f in glob.glob('*.html') + glob.glob('*.js') + glob.glob('tools/**/*.py', recursive=True) + glob.glob('tools/**/*.html', recursive=True)
         if not f.startswith('tools/cards') and f != 'cards-trial.html' and not f.endswith('siblings_word.py')]
for f in sorted(files):
    t = open(f, encoding='utf-8').read(); n = 0
    for a, b in SWAPS:
        n += t.count(a); t = t.replace(a, b)
    if n: open(f, 'w', encoding='utf-8').write(t); print(f, n)
left = [f for f in files if 'brothers and sisters' in open(f, encoding='utf-8').read().lower()]
print('still saying it:', left or 'none')

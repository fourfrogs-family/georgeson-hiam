#!/usr/bin/env python3
"""Write dates the way people say them (date rules, D1 = A, Halley 5 Dec 2026):
full month names ("16 Jul 1850" -> "16 July 1850", "Dec 1823" -> "December 1823") and
spans in full years ("1950-51" -> "1950–1951").

Only dates with a four-digit year are touched, so code (month lists, CSS) is left alone.
Transcripts (the "tx" text a visitor opens with "Read the text") keep the record's own
words and are never changed. File names (anything ending .jpg/.png/.pdf in quotes) and
code comments (/* */, <!-- -->) are left alone too.
Usage, from a repo root:  python3 tools/full_month_names.py [--dry] page ...
Idempotent.
"""
import re, sys

FULL = {'Jan': 'January', 'Feb': 'February', 'Mar': 'March', 'Apr': 'April', 'Jun': 'June',
        'Jul': 'July', 'Aug': 'August', 'Sep': 'September', 'Sept': 'September',
        'Oct': 'October', 'Nov': 'November', 'Dec': 'December'}
DATE = re.compile(r'(?<![\w.\-/])((?:\d{1,2} )?)(Jan|Feb|Mar|Apr|Jun|Jul|Aug|Sept|Sep|Oct|Nov|Dec)\.? (\d{4})(?![\w/])')
SPAN = re.compile(r'(?<![\d\w.\-/])(1[5-9]|20)(\d{2})–(\d{2})(?![\d\w/])')
KEEP = re.compile(r'/\*.*?\*/|<!--.*?-->|"tx"\s*:\s*"(?:[^"\\]|\\.)*"|"[^"\n]*\.(?:jpe?g|png|gif|pdf|tif|webp)"', re.I | re.S)


def fix(text):
    keep = []
    def hold(m):
        keep.append(m.group(0)); return f'\x00{len(keep) - 1}\x00'
    t = KEEP.sub(hold, text)
    n_date = n_span = 0
    def d(m):
        nonlocal n_date; n_date += 1
        return f'{m.group(1)}{FULL[m.group(2)]} {m.group(3)}'
    def s(m):
        nonlocal n_span
        a, b, c = m.group(1), m.group(2), m.group(3)
        if int(c) <= int(b):  # not a span within one century (e.g. 1899–00): leave it
            return m.group(0)
        n_span += 1
        return f'{a}{b}–{a}{c}'
    t = DATE.sub(d, t)
    t = SPAN.sub(s, t)
    t = re.sub('\x00(\\d+)\x00', lambda m: keep[int(m.group(1))], t)
    return t, n_date, n_span


if __name__ == '__main__':
    dry = '--dry' in sys.argv
    tot = [0, 0]
    for p in [a for a in sys.argv[1:] if a != '--dry']:
        src = open(p, encoding='utf-8').read()
        out, nd, ns = fix(src)
        tot[0] += nd; tot[1] += ns
        if nd or ns:
            print(f'{p}: {nd} dates, {ns} spans')
            if not dry:
                open(p, 'w', encoding='utf-8').write(out)
    print('total', tot[0], 'dates,', tot[1], 'spans', '(dry run)' if dry else '')

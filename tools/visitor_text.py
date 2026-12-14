#!/usr/bin/env python3
"""Visitor text: what a viewer reads on a person card is short and plain (Halley's standing rule, 12 Dec 2026).

The rule, for every archive (Halley's, Clint's, the example archive and every customer):
  1. Never show internal bookkeeping to viewers: record IDs ("P084", "(Tree Errors T76)"), our process notes
     ("Moved out of the name on 2 December 2026", "A records check in December 2026", "not yet added",
     "Record to get: ..."). Those are for the keeper / account holder, or stay internal.
  2. Don't spell out what the design already shows. The dashed lines and the "Working Theory" styling already say
     "unproven, no record seen", just as the example archive's banner already says "fictional".
  3. Plain openers. Not "Heritage note from John Harris's family tree on Ancestry: his name is entered on Ancestry as
     ...", but "John Carl Harris's family tree on Ancestry lists him as ...".
The full internal wording stays in the private data (the master sheet's notes columns, research notes, fix lists):
state things plainly there, and decide separately what to surface (Halley, 12 Dec 2026).

    python3 -I tools/visitor_text.py --check [FILES]    # list visitor text that breaks the rule; exit 1 if any
    python3 -I tools/visitor_text.py --apply [FILES]    # rewrite it in place (safe to run again)

FILES default to the site's pages (*.html, *-data.js, *-home.js at the top of the repo). Run --apply as the last step of
any build that writes person text into a page (tools/wheel_tree_only.py calls visitor() itself), and --check before
asking for QA. Rules shared by every archive are below; wording that belongs to one archive (a tree owner's full name,
hand-written short versions of long research notes) is in tools/visitor_text_site.json. This file is the same in every
archive repo: change it in all of them together.
"""
import glob, json, os, re, sys

SC = r'(?:[^"\\\n<>]|\\.)'          # one character inside a JSON string, as it sits in the page (escaped quotes allowed)

def _cap(m):
    return m.group(1)[:1].upper() + m.group(1)[1:]

# (pattern, replacement). Order matters. Every rule is safe to run twice.
RULES = [
    # 1. Internal IDs
    (r'\s*\((?:Harris QC|Tree Errors?|TE|QC)\s+[A-Z]{0,3}\d+[a-z]?\)', ''),
    (r'\s*\(proven link to P\d{3,4}\)', ''),
    (r';\s*see P\d{3,4}\)', ')'),
    (r',\s*P\d{3,4}\)', ')'),
    (r'\(P\d{3,4},\s*', '('),
    (r'\s*\((?:P\d{3,4}(?:,\s*|\s+and\s+)?)+\)', ''),
    # 2. Our process notes
    (r'\s*Moved out of the name on \d{1,2} [A-Z][a-z]+ \d{4}\.', ''),
    (r'\bA records check in (?:[A-Z][a-z]+ )?\d{4} suggests\b', 'Records suggest'),
    (r'\s*Records? to get:' + SC + r'*', ''),
    (r'\s*No unit, rank or dates are entered\.', ''),
    (r';\s*not yet added\)', ')'),
    (r'\s*\(not yet added\)', ''),
    (r';\s*(?:her|his|their) parents not yet added', ''),
    (r';\s*left unconnected(?: until a record links them)?', ''),
    # 3. Plain openers
    (r'\b(?:Heritage|Health|Family) note from (' + SC + r'+?): his name is entered on Ancestry as', r'\1 lists him as'),
    (r'\b(?:Heritage|Health|Family) note from (' + SC + r'+?): her name is entered on Ancestry as', r'\1 lists her as'),
    (r'\b(?:Heritage|Health|Family) note from (' + SC + r'+?family tree on Ancestry): ', r'\1 says '),
    # 4. What the design already shows (dashed lines, Working Theory styling)
    (r'None in the file \(index citations in (' + SC + r'+?); the records themselves have not been seen yet\)', r'No source in \1'),
    (r'\s*\(index citations in (' + SC + r'+?); the records themselves have not been seen yet\)', r' (as cited in \1; records not yet seen)'),
    (r'\bUnproven: (the link to parents|this stop|this link|the link) comes from (' + SC + r'+?) and no record has been seen yet\.',
     lambda m: m.group(1)[:1].upper() + m.group(1)[1:] + ' comes from ' + m.group(2) + '.'),
    (r'\s*No record has been seen (?:yet )?for the ' + SC + r'+? (?:connection|link|claim)\.', ''),
    (r'^Unproven: (.)', lambda m: m.group(1).upper()),   # the Working Theory / Hypothesis label already says so
]

# Words that must never reach a viewer. --check reports them (after the site's own allow-list).
BANNED = [
    r'Tree Errors?\s*T?\d', r'\(\s*(?:TE|QC)\s+\w*\d+\)', r'\(P\d{3,4}\b', r'\bsee P\d{3,4}\b', r'Moved out of the name',
    r'records check in (?:[A-Z][a-z]+ )?\d{4}', r'Records? to get:', r'\bnot yet added\b', r'left unconnected',
    r'(?:Heritage|Health|Family) note from', r'no record has been seen yet', r'^Unproven: ', r'\bin the file\b',
    r'the records themselves have not been seen',
    # Every card must read on its own (Halley, 12 Dec 2026, 10:10 pm PT): no pointing back to another card's source
    r'(?:^|[.!?:]\s+)The same (?:account|source|story|record|letter|note|memoir|report|writer|book|interview|obituary)\b',
    r'\b(?:as|see|mentioned) above\b', r'\bthe (?:previous|last) (?:card|story|stop|trip)\b', r'\bas (?:told|said) (?:before|earlier)\b',
    # Plain words (Halley, 13 Dec 2026, 3:15 pm PT): no privacy explanations or "this is a guess" sentences on display pages
    # (tools/plain_words_13dec.py); the dashed / dotted styles and the keys already say it
    r'Living people are left out', r'\b[Oo]ur best guess\b', r'only a guess until', r'unproven until records are checked',
    r'not yet proven by a record', r'not yet proven by records', r'drawn but not yet proven',
    # never what one grandchild called someone ("Grandpa Bud"); a name the whole family used, like Grandma Trumbull, stays
    r"\b(?:Grandpa|Grandma|Granny|Papa) (?!Trumbull\b)[A-Z][a-z]+\b",
]

HERE = os.path.dirname(os.path.abspath(__file__))
SITE_FILE = os.path.join(HERE, 'visitor_text_site.json')

def site_rules():
    if not os.path.exists(SITE_FILE):
        return [], [], []
    S = json.load(open(SITE_FILE, encoding='utf-8'))
    cap1 = lambda m: m.group(1)[:1].upper() + m.group(1)[1:]          # "{CAP1}": group 1, first letter capitalised
    # A rule may name the one data field it applies to as a third item, e.g. "proofNote" (so a bare "Probable" research
    # note can go without touching the "Probable" rating in "uncertainty").
    rep = [(r[0].replace('{SC}', SC), cap1 if r[1] == '{CAP1}' else r[1]) + ((r[2],) if len(r) > 2 else ()) for r in S.get('rules', [])]
    return rep, [b.replace('{SC}', SC) for b in S.get('banned', [])], S.get('skip_files', [])

def visitor(text, extra=None, field=None):
    """Visitor version of one piece of person text (a note, research note, source line). Plain string in, plain out."""
    out = text
    for r in RULES + (extra if extra is not None else site_rules()[0]):
        if len(r) > 2 and r[2] != field:
            continue
        out = re.sub(r[0], r[1], out)
    return re.sub(r'  +', ' ', out).strip() if out != text else out

STR = re.compile(r'"((?:[^"\\\n]|\\.)*)"')

def apply_text(t, extra):
    """Apply the rules to every double-quoted string in a page (data blocks), and to plain text between tags."""
    def one(m):
        s = m.group(1)
        new = s
        k = re.search(r'"(\w+)"\s*:\s*$', t[max(0, m.start() - 40):m.start()])
        key = k.group(1) if k else None
        for r in RULES + extra:
            if len(r) > 2 and r[2] != key:
                continue
            new = re.sub(r[0], r[1], new)
        if new != s:
            new = re.sub(r'(?<=\S)  +(?=\S)', ' ', new).replace(' ,', ',').replace('( ', '(')
        return '"' + new + '"'
    t = STR.sub(one, t)
    def tagtext(m):  # text between tags (no quotes involved), e.g. a <p> intro on the Wheel
        s = m.group(1); new = s
        for r in RULES + extra:
            if len(r) > 2:
                continue
            new = re.sub(r[0], r[1], new)
        return '>' + new + '<'
    parts = re.split(r'(<(?:script|style)\b.*?</(?:script|style)>)', t, flags=re.S)   # page text only, not code
    return ''.join(x if i % 2 else re.sub(r'>([^<>"]{20,})<', tagtext, x) for i, x in enumerate(parts))

def default_files(skip):
    fs = sorted(glob.glob('*.html') + glob.glob('*-data.js') + glob.glob('*-home.js'))
    return [f for f in fs if f not in skip]

def check_text(t, banned):
    hits = []
    for m in STR.finditer(t):
        s = m.group(1)
        if len(s) < 12 or ' ' not in s:
            continue
        for b in banned:
            if re.search(b, s, re.M):
                hits.append((b, s)); break
    for m in re.finditer(r'>([^<>"]{20,})<', re.sub(r'<(script|style)\b.*?</\1>', '', t, flags=re.S)):
        for b in banned:
            if re.search(b, m.group(1)):
                hits.append((b, m.group(1).strip())); break
    return hits

def main():
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    extra, site_banned, skip = site_rules()
    files = args or default_files(skip)
    if '--apply' in sys.argv:
        for f in files:
            t = open(f, encoding='utf-8').read()
            n = apply_text(t, extra)
            if n != t:
                open(f, 'w', encoding='utf-8').write(n)
                print('rewrote', f)
    if '--check' in sys.argv or '--apply' not in sys.argv:
        bad = 0
        for f in files:
            for b, s in check_text(open(f, encoding='utf-8').read(), BANNED + site_banned):
                bad += 1
                i = re.search(b, s, re.M).start()
                print('%s: [%s] ...%s...' % (f, b, s[max(0, i - 70):i + 90]))
        print('visitor text check: %d problem(s) in %d file(s)' % (bad, len(files)))
        sys.exit(1 if bad else 0)

if __name__ == '__main__':
    main()

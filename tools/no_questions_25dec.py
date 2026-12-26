#!/usr/bin/env python3
"""NO-QUESTIONS-25DEC: the site poses no questions outside Family Mysteries.

Standing rule (Halley, 25 Dec): mysteries only appear in the Mysteries area, nowhere else on the
site, and the site does not pose questions. Captions, stories, Newspapers cards, Surprising Finds,
map notes, calls to action and form labels are written as plain statements.

  python3 tools/no_questions_25dec.py          apply tools/no-questions.json to the served files
  python3 tools/no_questions_25dec.py --check  fail on any leftover rewrite, or on any question in
                                               visitor text outside Mysteries

tools/no-questions.json:
  "text":  [[old, new], ...]   exact text, replaced everywhere it is served (also in its JSON,
                               JS-quoted and HTML-escaped spellings) and in the source tools listed
                               in "sources", so a rebuild keeps the statement
  "re":    [[pattern, new], ...] the same, as a regular expression
  "allow": [sentence, ...]     a question that is not posed by the site (a quoted record, for example)
Re-run after any builder that writes captions, stories, papers, finds or home cards
(album_records_13dec, copy_pass_25dec, paper_people_22dec, discoveries builders), then version_tags.
"""
import html, json, os, re, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CONF = os.path.join(ROOT, 'tools', 'no-questions.json')
SKIP = re.compile(r'^(tools/|vendor/|node_modules/|x-[^/]+/|solve[^/]*|[^/]*mysteries[^/]*|papers-text\.js$|hide-and-seek[^/]*|_site/)')   # the kids' guessing game asks yes/no questions by design (Halley 25 Dec)
SERVED = re.compile(r'\.(html|js|json)$')


def served():
    out = subprocess.run(['git', 'ls-files'], cwd=ROOT, capture_output=True, text=True).stdout.split('\n')
    return [f for f in out if f and SERVED.search(f) and not SKIP.match(f) and not f.endswith('.min.js')]


def variants(old, new):
    """Each spelling a text can have in a served file, with the same spelling of its rewrite."""
    seen, out = set(), []
    def add(a, b):
        if a and a not in seen:
            seen.add(a); out.append((a, b))
    add(old, new)
    add(json.dumps(old, ensure_ascii=False)[1:-1], json.dumps(new, ensure_ascii=False)[1:-1])
    add(json.dumps(old)[1:-1], json.dumps(new)[1:-1])
    add(old.replace("'", "\\'"), new.replace("'", "\\'"))
    add(html.escape(old, quote=True), html.escape(new, quote=True))
    add(html.escape(old, quote=False), html.escape(new, quote=False))
    return out


def load():
    with open(CONF, encoding='utf-8') as fh:
        return json.load(fh)


def files_for(conf):
    return served() + [s for s in conf.get('sources', []) if os.path.exists(os.path.join(ROOT, s))]


def apply(conf):
    changed = {}
    for f in files_for(conf):
        p = os.path.join(ROOT, f)
        src = open(p, encoding='utf-8').read()
        new = src
        for old, rep in conf.get('text', []):
            for a, b in variants(old, rep):
                if a in b and b in new:   # a rewrite that keeps the old text inside it is already in place
                    continue
                if a in new:
                    new = new.replace(a, b)
        for pat, rep in conf.get('re', []):
            new = re.sub(pat, rep, new)
        if new != src:
            open(p, 'w', encoding='utf-8').write(new)
            changed[f] = 1
    return sorted(changed)


QUOTES = '“"'


def questions(text):
    """Sentences in one piece of visitor text that end in a question mark."""
    t = re.sub(r'<[^>]+>', ' ', text)
    t = html.unescape(t)
    t = re.sub(r'\[\?\]|\(\?\)|\?\)|\b\d{3,4}\s*[–-]\s*\?|\?B\b', ' ', t)   # unread letters, unknown years, sheet ?B
    out = []
    for m in re.finditer(r'[^.!?\n]*[A-Za-z0-9’\'”)]\?(?=\s|$|["”’<])', t):
        s = re.sub(r'^[\s"”’)]+', '', m.group(0)).strip()   # a closing quote from the sentence before
        if not re.match(r'^[“"‘(]?[A-Z0-9]', s) or ' ' not in s or len(re.findall(r'[A-Za-z]{2,}', s)) < 2:
            continue
        if re.search(r'[=;{}$<>|&\\]|\(\s*\)|=>', s):   # code, not words
            continue
        if s.count('"') % 2 == 1 or s.count('“') > s.count('”'):
            continue
        before = t[:m.end()]
        # quoted speech: an open quotation in the same piece of text
        if (before.count('“') > before.count('”')) or (before.count('"') % 2 == 1):
            continue
        out.append(s)
    return out


# each quote style on its own, so an apostrophe inside a "..." string can't hide the strings after it
LITS = [re.compile(r'"((?:[^"\\\n]|\\.){8,})"'), re.compile(r"'((?:[^'\\\n]|\\.){8,})'"), re.compile(r'`((?:[^`\\]|\\.){8,})`')]


def pieces(f, src):
    if f.endswith('.html'):
        body = re.sub(r'<script\b.*?</script>|<style\b.*?</style>', ' ', src, flags=re.S)
        for m in re.finditer(r'>([^<]+)<', body):
            yield m.group(1)
        for m in re.finditer(r'\b(?:aria-label|title|placeholder|alt|content)="([^"]*)"', body):
            yield m.group(1)
        code = ' '.join(re.findall(r'<script\b[^>]*>(.*?)</script>', src, flags=re.S))
    else:
        code = src
    for m in (m for lit in LITS for m in lit.finditer(code)):
        s = m.group(1)
        if ' ' not in s or re.search(r'https?:|\?[\w-]+=|\$\{', s) and not re.search(r'[a-z]{3,} [a-z]{2,}[^?]*\?\s', s):
            continue
        s = re.sub(r'\\(["\'`])', r'\1', s).replace('\\n', ' ')
        yield s


def check(conf):
    bad = []
    allow = set(conf.get('allow', []))
    for f in files_for(conf):
        src = open(os.path.join(ROOT, f), encoding='utf-8').read()
        for old, rep in conf.get('text', []):
            if old != rep and any(a in src for a, _ in variants(old, rep)) and not (rep and old in rep):
                bad.append((f, 'not rewritten: ' + old[:90]))
        for pat, rep in conf.get('re', []):
            if re.search(pat, src):
                bad.append((f, 'not rewritten: /' + pat[:60] + '/'))
        if f.startswith('tools/'):
            continue
        seen = set()
        for piece in pieces(f, src):
            for q in questions(piece):
                if q in allow or q in seen:
                    continue
                seen.add(q)
                bad.append((f, 'question: ' + q[:140]))
    return bad


def main():
    conf = load()
    if '--check' in sys.argv or '--list' in sys.argv:
        bad = check(conf)
        for f, why in bad:
            print(f'{f}: {why}')
        print(f'no_questions: {len(bad)} problem(s)')
        sys.exit(1 if bad and '--check' in sys.argv else 0)
    for f in apply(conf):
        print('rewrote', f)


if __name__ == '__main__':
    main()

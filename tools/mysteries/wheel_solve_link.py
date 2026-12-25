"""Wheel cards: "Solve a mystery" (Halley, 14 Dec 2026: "a little 'solve a mystery' option on the slice cards").

    python3 -I tools/mysteries/wheel_solve_link.py <archive-dir> [--check]

Every person a Family Mysteries question links to (the person it is about, and the parents or people it names) gets a
small link on their Wheel card: "Solve a mystery" (or "Solve 2 mysteries"). It opens mysteries.html?person=P123, which
shows only the questions that link to that person, with "Back to the Family Wheel". The link sits on its own line under
the research note, so it shows whether or not the card has a note. It replaces the older "Investigate in Family
Mysteries" link (13 Dec), which only showed on cards with a research note. Identical in all three archives; safe to
run again. home_wheel_links.py calls this for its Wheel part.

25 Dec 2026: the numbers are counted from mysteries.html itself, the way the page's own ?person= filter counts them,
because questions are also added to the page by hand and are not in solve-data.json. Run this after any change to the
questions. It also updates the wheel-*.html share pages that carry the link.
"""
import glob, sys, os, re, json
from html.parser import HTMLParser

MARK = '<!-- FF-MYST-SOLVE -->'


class Questions(HTMLParser):
    """People linked from each question: the direct <li> children of <ul id="my-list">, as mysteries-page.js reads them."""
    def __init__(self):
        super().__init__()
        self.depth = 0      # list depth inside #my-list; 1 = the questions themselves
        self.people = []    # one set of person ids for each question

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == 'ul' and (self.depth or a.get('id') == 'my-list'):
            self.depth += 1
        elif self.depth == 1 and tag == 'li':
            self.people.append(set())
        elif self.depth and tag == 'a' and self.people:
            m = re.search(r'person=(P\d+)', a.get('href') or '', re.I)
            if m:
                self.people[-1].add(m.group(1).upper())

    def handle_endtag(self, tag):
        if tag == 'ul' and self.depth:
            self.depth -= 1


def counted(repo):
    """{person id: number of questions}, for the people the page can search for (FF_MYST.P)."""
    page = open(os.path.join(repo, 'mysteries.html'), encoding='utf-8').read()
    q = Questions()
    q.feed(page)
    assert q.people, 'no questions found in mysteries.html'
    at = page.index('"P": ', page.index('window.FF_MYST = ')) + len('"P": ')
    known = {row[0] for row in json.JSONDecoder().raw_decode(page, at)[0]}
    m = {}
    for people in q.people:
        for pid in people & known:
            m[pid] = m.get(pid, 0) + 1
    return m


def build(repo, page='wheel.html'):
    m = counted(repo)
    counts = '({%s})' % ','.join('%s:%d' % (k, v) for k, v in sorted(m.items()))
    block = ('          ' + MARK + '${%s[p.pid] ? `<a class="ff-myst-link" href="mysteries.html?person=${p.pid}&amp;from=${p.pid}" '
             'style="display:inline-flex;align-items:center;gap:6px;min-height:44px;font:600 15px Inter,system-ui,sans-serif;color:#2a1a2c;'
             'text-decoration:underline;text-underline-offset:.3em"><svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true" fill="none" '
             'stroke="currentColor" stroke-width="2" stroke-linecap="round"><circle cx="11" cy="11" r="6"/><path d="M20 20l-4.5-4.5"/></svg>'
             '${%s[p.pid] > 1 ? `Solve ${%s[p.pid]} mysteries` : `Solve a mystery`}</a>` : \'\'}\n') % (counts, counts, counts)
    p = os.path.join(repo, page)
    s = open(p, encoding='utf-8').read()
    # the 13 Dec link inside the research note, and an earlier copy of this block
    s = re.sub(r'\n[ \t]*\$\{\(\{[^}]*\}\)\[p\.pid\] \? `<a class="ff-myst-link".*?: \'\'\}', '', s)
    s = re.sub(r'[ \t]*' + re.escape(MARK) + r'.*\n', '', s)
    am = list(re.finditer(r'<span class="font-semibold text-ink">Research Note \(\$\{escapeHtml\(p\.uncertainty\)\}\):</span>[^\n]*\n', s))
    assert len(am) == 1, 'research note anchor not found once'
    end = s.find("          ` : ''}\n", am[0].end())
    assert end > 0, 'end of the research note block not found'
    end += len("          ` : ''}\n")
    s = s[:end] + block + s[end:]
    return p, s, m


if __name__ == '__main__':
    repo = [a for a in sys.argv[1:] if not a.startswith('--')][0]
    pages = ['wheel.html'] + sorted(
        os.path.basename(f) for f in glob.glob(os.path.join(repo, 'wheel-*.html')) if MARK in open(f, encoding='utf-8').read())
    stale = []
    for page in pages:
        p, s, m = build(repo, page)
        if open(p, encoding='utf-8').read() != s:
            stale.append(page)
            if '--check' not in sys.argv:
                open(p, 'w', encoding='utf-8').write(s)
    if '--check' in sys.argv:
        print('would change: ' + ', '.join(stale) if stale else 'up to date')
        sys.exit(1 if stale else 0)
    print('Solve a mystery links:', len(m), 'people;', 'updated ' + ', '.join(stale) if stale else 'nothing to change')

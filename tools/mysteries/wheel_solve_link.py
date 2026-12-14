"""Wheel cards: "Solve a mystery" (Halley, 14 Dec 2026: "a little 'solve a mystery' option on the slice cards").

    python3 -I tools/mysteries/wheel_solve_link.py <archive-dir> [--check]

Every person a Family Mysteries question links to (the person it is about, and the parents or people it names) gets a
small link on their Wheel card: "Solve a mystery" (or "Solve 2 mysteries"). It opens mysteries.html?person=P123, which
shows only the questions that link to that person, with "Back to the Family Wheel". The link sits on its own line under
the research note, so it shows whether or not the card has a note. It replaces the older "Investigate in Family
Mysteries" link (13 Dec), which only showed on cards with a research note. Identical in all three archives; safe to
run again. home_wheel_links.py calls this for its Wheel part.
"""
import sys, os, re, json

MARK = '<!-- FF-MYST-SOLVE -->'


def build(repo):
    data = json.load(open(os.path.join(repo, 'tools', 'mysteries', 'solve-data.json'), encoding='utf-8'))
    m = {}
    for q in data['questions']:
        for l in q.get('links', []):
            mm = re.match(r'wheel\.html\?person=(P\d+)$', l.get('href', ''))
            if mm and q['id'] not in m.setdefault(mm.group(1), []):
                m[mm.group(1)].append(q['id'])
    counts = '({%s})' % ','.join('%s:%d' % (k, len(v)) for k, v in sorted(m.items()))
    block = ('          ' + MARK + '${%s[p.pid] ? `<a class="ff-myst-link" href="mysteries.html?person=${p.pid}&amp;from=${p.pid}" '
             'style="display:inline-flex;align-items:center;gap:6px;min-height:44px;font:600 15px Inter,system-ui,sans-serif;color:#2a1a2c;'
             'text-decoration:underline;text-underline-offset:.3em"><svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true" fill="none" '
             'stroke="currentColor" stroke-width="2" stroke-linecap="round"><circle cx="11" cy="11" r="6"/><path d="M20 20l-4.5-4.5"/></svg>'
             '${%s[p.pid] > 1 ? `Solve ${%s[p.pid]} mysteries` : `Solve a mystery`}</a>` : \'\'}\n') % (counts, counts, counts)
    p = os.path.join(repo, 'wheel.html')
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
    p, s, m = build(repo)
    old = open(p, encoding='utf-8').read()
    if '--check' in sys.argv:
        print('up to date' if old == s else 'wheel.html would change')
        sys.exit(0 if old == s else 1)
    if old != s:
        open(p, 'w', encoding='utf-8').write(s)
    print('Solve a mystery links:', len(m), 'people')

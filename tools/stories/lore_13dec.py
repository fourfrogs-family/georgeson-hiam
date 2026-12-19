#!/usr/bin/env python3
"""Halley's site: 9 new Family Lore story cards (13 Dec 2026, thread "Harvest new lore and fun facts").

Source: the Ferguson / Hoisington research of 5-7 Dec (knowledge/claude/research-mysteries-solved-ferguson-6dec.md),
whose clippings and records are already on the Images tab and the Wheel. The master sheet's Family Lore tab got the
same rows first (rows 79-87; it is the source of truth). This appends them to FAMILY_LORE in storymap.html (never
inserted, so story numbers don't move), adds them to wheel.html's STORY-PEOPLE / STORY-TEXT blocks, and adds the cards
to the Bookshelf tables in tools/build_discoveries.py. Safe to run again (matched on title). Then run
    python3 -I tools/build_discoveries.py
The branch-share Wheel (wheel-hiam-berg-*.html) is left alone: these are Georgeson-side stories.
Visitor text follows the 12 Dec plain-text rule; "very likely" / "most likely" carry Probable findings.
"""
import json, re

HERMOSA = [43.839, -103.192]
H = dict(b='georgeson', lk='NewEngland')
NEW = [
 dict(H, year=1884, title='The sawmill on Battle Creek', place='Battle Creek, near Hermosa, South Dakota', ll=HERMOSA, pid='HERMOSA', who=['P052'],
  desc='Isaac Earl Hoisington ran a sawmill on Battle Creek through the 1880s, and the county bought his lumber for its bridges. An 1887 road petition ran "up Battle valley, past the saw mill of I. E. Hoisington."'),
 dict(H, year=1884, title='Kept so quiet', place='Battle River, near Hermosa, South Dakota', ll=HERMOSA, pid='HERMOSA', who=['P052', 'P053'],
  desc='At about fifteen, Isaac and Margaret\'s daughter Ella married Joseph Bobier before a justice of the peace on 16 July 1884. The local correspondent apologised for the late news: the wedding had "been kept so quiet that we only hear of it at this time."'),
 dict(H, year=1888, title='First prize for cut flowers', place='Hermosa, South Dakota', ll=HERMOSA, pid='HERMOSA', who=['P053', 'P052'],
  desc='Isaac died on 1 February 1888. Seven months later, at the county fair at Hermosa, Margaret took first prize for her cut flowers.'),
 dict(H, year=1889, title='Hoisington Bros.', place='Battle Creek, near Hermosa, South Dakota', ll=HERMOSA, pid='HERMOSA', who=['P052'],
  desc='After Isaac died, the sawmill carried on as "Hoisington Bros.", most likely run by his sons. In 1889 the firm sold the county its bridge material, and the county board cut its tax assessment from $1,215 to $965.'),
 dict(H, year=1896, title='A wife and an office', place='Hermosa, South Dakota', ll=HERMOSA, pid='HERMOSA', who=['P053'],
  desc='On Christmas Eve 1896 the widowed Margaret Hoisington married Nelson S. Neal at Hermosa. The paper gave her age as 62 and his as 75. He had been elected county commissioner the month before, and the paper joked that he had "captured a wife and an office."'),
 dict(H, year=1900, title='Eleven children, nine living', place='Custer County, South Dakota', ll=[43.767, -103.599], pid='', who=['P053'],
  desc='In June 1900 Margaret told the census taker she was born in August 1835 in English Canada, to a father born in Maine and a mother born in Canada. She had borne eleven children, and nine were living.'),
 dict(H, year=1901, title='The liveliest corpse', place='Custer, South Dakota', ll=[43.767, -103.599], pid='', who=['P053'],
  desc='In December 1900 the papers reported Nelson Neal dead. A month later he walked into Custer on business, and the editor called him "the liveliest corpse we ever saw." When his death was reported again, in June 1901, the Rapid City paper headed it "No Mistake this Time."'),
 dict(H, year=1905, title='A third wedding at Eureka', place='Eureka, California', ll=[40.802, -124.164], pid='', who=['P053'],
  desc='In February 1905 a Canadian-born widow, Margaret C. Neal, married William P. Cowie at Eureka, California. The licence says her late husband was Nelson Neal, so she was very likely our Margaret, then about 70, though the clerk wrote sixty. How she came back to Wisconsin is not known.'),
 dict(year=1964, title='Two sisters, two brothers', place='Ogdensburg, Wisconsin', b='georgeson', lk='DaileyGroup', ll=[44.452, -89.032], pid='ST_LAWRENCE_WI', who=['P008', 'P009', 'P016', 'P017'],
  desc='Two Dailey sisters very likely married two Georgeson brothers. Lucy Dailey\'s 1964 obituary lists her daughters Mrs. Clitus Georgeson of Waupaca and Mrs. Harry Georgeson of Ogdensburg, and Clitus\'s own obituary in 1978 names his brother, Harry of Ogdensburg. Their children would be double first cousins, sharing all four grandparents.'),
]
# Two stories the live Bookshelf already shows that had dropped out of FAMILY_LORE when their card pictures were held
# (5 Dec). Put back as text only (no "f"), as discoveries-data.js had them (06 F-54a).
RESTORE = [
 dict(H, year=1688, title='The house Deacon John built', place='Windsor, Connecticut', ll=[41.853, -72.644], pid='WINDSOR_CT', who=['P092', 'P093', 'P609'],
  desc="Fifty years after Joseph and Mary came ashore, Deacon John Loomis built a house in 1688 on the site of Joseph's 1640 home. The Loomis Homestead is one of the oldest houses in New England."),
 dict(H, year=1777, title="Colonel Joab's Rangers", place='Woodstock, Vermont', ll=[43.624, -72.518], pid='WOODSTOCK_VT', who=['P080'],
  desc='On the Vermont frontier Col. Joab Hoisington led a battalion of Rangers in 1776. He died of smallpox in camp the next year, and his son Isaac served too.'),
]
TOPICS = {'Weddings': ['Kept so quiet', 'A wife and an office', 'A third wedding at Eureka', 'Two sisters, two brothers'],
          'Home and land': ['The sawmill on Battle Creek', 'Hoisington Bros.'],
          'In the records': ['First prize for cut flowers', 'The liveliest corpse'],
          'Children': ['Eleven children, nine living']}
STARS = ['The liveliest corpse', 'A wife and an office']
FACTS = {
 'Two sisters, two brothers': (4, 'grandparents in common: the children of two Dailey sisters who very likely married two Georgeson brothers would be double first cousins.', '', False),
 'A wife and an office': (75, 'years old, by the paper\'s count, when Nelson Neal married the widowed Margaret Hoisington on Christmas Eve 1896.', '', False),
 'Eleven children, nine living': (9, 'of Margaret Hoisington\'s eleven children were living in 1900.', '', False),
 'Kept so quiet': (15, 'years old when Ella Hoisington married Joseph Bobier in 1884, in a wedding "kept so quiet" the paper heard of it late.', 'about', False),
 'First prize for cut flowers': (7, 'months after Isaac Hoisington died, his widow Margaret Hoisington took first prize for her cut flowers at the 1888 county fair.', '', False),
 'The liveliest corpse': (1, 'month after the papers reported him dead, Nelson Neal walked into Custer on business: "the liveliest corpse we ever saw."', '', False),
}
KEY = 'const FAMILY_LORE = '
SITE_KEYS = ('year', 'title', 'place', 'b', 'lk', 'f', 'desc', 'll', 'pid', 'who')


def update_builder():
    """Insert the new lines into the existing tables, leaving every existing line as it is."""
    path = 'tools/build_discoveries.py'
    s = open(path, encoding='utf-8').read()
    n = 0
    for k, v in TOPICS.items():
        start = s.index('STORY_TOPICS = {')
        i = s.index('    %r: [\n' % k, start)
        j = s.index('\n    ],', i)
        add = ''.join('\n        %s,' % json.dumps(t, ensure_ascii=False) for t in v if json.dumps(t, ensure_ascii=False) not in s[i:j])
        s = s[:j] + add + s[j:]
    i = s.index('STORY_STARS = ['); j = s.index('\n]', i)
    add = ''.join('\n    %r,' % t for t in STARS if repr(t) not in s[i:j])
    s = s[:j] + add + s[j:]
    i = s.index('STORY_FACTS = {'); j = s.index('\n}', i)
    add = ''.join('\n    %r: %r,' % (k, v) for k, v in FACTS.items() if repr(k) + ':' not in s[i:j])
    s = s[:j] + add + s[j:]
    open(path, 'w', encoding='utf-8').write(s)
    print('%s: updated' % path)


def main():
    t = open('storymap.html', encoding='utf-8').read()
    i = t.index(KEY) + len(KEY)
    L, n = json.JSONDecoder().raw_decode(t[i:])
    have = {x['title']: x for x in L}
    added = 0
    for c in RESTORE + NEW:
        if c['title'] in have:
            if c in NEW:   # keep this tool's own cards in step with their text here
                have[c['title']].update({k: c[k] for k in SITE_KEYS if c.get(k)})
            continue
        x = {k: c[k] for k in SITE_KEYS if c.get(k)}
        L.append(x)
        added += 1
    t = t[:i] + json.dumps(L, ensure_ascii=False) + t[i + n:]
    open('storymap.html', 'w', encoding='utf-8').write(t)
    print('storymap.html: %d stories (%d added)' % (len(L), added))
    # Add only the new cards to the Wheel's existing blocks: the blocks were built with their own picks
    # (some stories are left off some people on purpose), so they are not rebuilt from FAMILY_LORE.
    w = open('wheel.html', encoding='utf-8').read()
    def blk(tag):
        s0, e0 = '/*%s-START*/' % tag, '/*%s-END*/' % tag
        return w.index(s0) + len(s0), w.index(e0)
    a, b = blk('STORY-PEOPLE'); sp = json.loads(w[a:b])
    for c in RESTORE + NEW:
        for p in c['who']:
            sp.setdefault(p, [])
            if c['title'] not in sp[p]:
                sp[p].append(c['title'])
    w = w[:a] + json.dumps(sp, ensure_ascii=False) + w[b:]
    a, b = blk('STORY-TEXT'); st = json.loads(w[a:b])
    for c in RESTORE + NEW:
        st[c['title']] = {'y': c['year'], 'p': c['place'], 'd': c['desc']}
    w = w[:a] + json.dumps(st, ensure_ascii=False) + w[b:]
    open('wheel.html', 'w', encoding='utf-8').write(w)
    print('wheel.html: stories for %d people' % len(sp))
    update_builder()


if __name__ == '__main__':
    main()

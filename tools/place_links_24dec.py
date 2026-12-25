#!/usr/bin/env python3
"""Founder QC item 20 (24 Dec 2026): place names open this archive's own family map at that place.
Same file in all three archives. Edits discoveries.html, tools/stories/story_people.py (the template that writes the
story-name links) and tools/stories/name_links.json. Idempotent; re-run it after the StoryMap places or the name links
change (it refreshes the place table). --check exits 1 if anything would change.

- A place named in a story, caption or record ("Cumberland County") links to storymap.html?place=<ID>&branch=<its family> when
  the StoryMap has a place whose full name is exactly the link's search words ("Cumberland County, New Jersey").
  Exact full names only, so two places with one short name ("Hopewell" in Mercer and in Cumberland County) never mix.
- A place with no matching StoryMap place stays plain text, for reconciliation; there is no automatic OpenStreetMap search
  any more, in captions or in Surprising finds. Map attribution and explicit source links are untouched.
"""
import sys, json, re, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
# keeper-checked additions: (text in captions, the StoryMap place's full name). Added only where that place exists.
EXTRA = [('Hopewell Township', 'Hopewell, Cumberland County, New Jersey')]

OLD_SP = "      add(at[0], at[1], l[1] === 'place' ? 'https://www.openstreetmap.org/search?query=' + encodeURIComponent(l[2] || l[0]) : 'storymap.html?view=timeline&tlq=' + encodeURIComponent(l[2] || l[0]), l[1]);"
NEW_SP = ("      if (l[1] === 'place') {   // PLACE-LINKS-24DEC: the family map's own place, or plain text (no outside search)\n"
          "        var pp = SP_PLACE_IDS[l[2] || l[0]]; if (pp) add(at[0], at[1], 'storymap.html?place=' + encodeURIComponent(pp[0]) + '&branch=' + encodeURIComponent(pp[1]), 'place'); return;\n"
          "      }\n"
          "      add(at[0], at[1], 'storymap.html?view=timeline&tlq=' + encodeURIComponent(l[2] || l[0]), l[1]);")
OLD_DECL = "SP_PLAIN = /*NAME-PLAIN*/"
NEW_DECL = "SP_PLACE_IDS = /*PLACE-IDS*/{}/*PLACE-IDS-END*/, SP_PLAIN = /*NAME-PLAIN*/"
OLD_FR = ":'https://www.openstreetmap.org/search?query='+encodeURIComponent(query);\n     if(!year&&!id)link.referrerPolicy='no-referrer';"
NEW_FR = ":'';\n     if(!year&&!id){frag.append(t.slice(pos,m.index),s);pos=m.index+s.length;continue}   // PLACE-LINKS-24DEC: no outside map search; plain text"


def place_table(links):
    s = (ROOT / 'storymap.html').read_text(encoding='utf-8')
    ph = json.loads(re.search(r'const PH = (\[.*?\]);\n', s).group(1))
    by_name = {p['n']: [p['id'], p['b']] for p in ph if p.get('b')}   # 06 F-pl-a: open with the place's own family (a place with none stays plain text)
    out = {}
    for l in links:
        if l[1] == 'place':
            q = l[2] if len(l) > 2 and l[2] else l[0]
            if q in by_name: out[q] = by_name[q]
    return out, by_name


def main():
    check = '--check' in sys.argv; changed = []
    # 1. name_links.json: the keeper-checked additions
    nj = ROOT / 'tools/stories/name_links.json'; d = json.loads(nj.read_text(encoding='utf-8'))
    s_story = (ROOT / 'storymap.html').read_text(encoding='utf-8')
    names = {p['n'] for p in json.loads(re.search(r'const PH = (\[.*?\]);\n', s_story).group(1))}
    have = {x['text'] for x in d['links']}
    add = [(t, q) for t, q in EXTRA if q in names and t not in have]
    if add:
        for t, q in add: d['links'].append({'text': t, 'kind': 'place', 'search': q})
        changed.append('tools/stories/name_links.json')
        if not check: nj.write_text(json.dumps(d, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
    # 2. the template in story_people.py
    sp = ROOT / 'tools/stories/story_people.py'; t = sp.read_text(encoding='utf-8'); o = t
    if 'PLACE-LINKS-24DEC' not in t:
        assert t.count(OLD_SP) == 1 and t.count(OLD_DECL) == 1, 'story_people.py changed'
        t = t.replace(OLD_SP, NEW_SP).replace(OLD_DECL, NEW_DECL)
    if t != o:
        changed.append('tools/stories/story_people.py')
        if not check: sp.write_text(t, encoding='utf-8')
    # 3. discoveries.html: same JS + the place table + Surprising finds
    p = ROOT / 'discoveries.html'; s = p.read_text(encoding='utf-8'); o = s
    if 'PLACE-LINKS-24DEC' not in s:
        for a, b in ((OLD_SP, NEW_SP), (OLD_DECL, NEW_DECL), (OLD_FR, NEW_FR)):
            assert s.count(a) == 1, 'discoveries.html changed near: ' + a.strip()[:60]
            s = s.replace(a, b)
    links = json.loads(re.search(r'/\*NAME-LINKS\*/(\[.*?\])/\*NAME-LINKS-END\*/', s).group(1))
    for t2, q in EXTRA:
        if q in names and not any(l[0] == t2 for l in links): links.append([t2, 'place', q])
    links.sort(key=lambda l: -len(l[0]))   # longest first, as story_people.py writes them
    s = re.sub(r'/\*NAME-LINKS\*/\[.*?\]/\*NAME-LINKS-END\*/', lambda m: '/*NAME-LINKS*/' + json.dumps(links, ensure_ascii=False, separators=(',', ':')) + '/*NAME-LINKS-END*/', s, count=1)
    table, _ = place_table(links)
    s = re.sub(r'/\*PLACE-IDS\*/\{.*?\}/\*PLACE-IDS-END\*/', lambda m: '/*PLACE-IDS*/' + json.dumps(table, ensure_ascii=False, separators=(',', ':'), sort_keys=True) + '/*PLACE-IDS-END*/', s, count=1)
    if s != o:
        changed.append('discoveries.html')
        if not check: p.write_text(s, encoding='utf-8')
    if check and changed: print('would change', ', '.join(changed)); sys.exit(1)
    print('changed: ' + ', '.join(changed) if changed else 'already up to date')
    if not check:
        unresolved = sorted({(l[2] if len(l) > 2 and l[2] else l[0]) for l in links if l[1] == 'place'} - set(table))
        print('places linked to the family map:', len(table), '| left as plain text (no StoryMap place):', len(unresolved))


if __name__ == '__main__': main()

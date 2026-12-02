"""Write the home page's "What's new" as genealogy news, one line per person.

Compares the site's data with the snapshot taken the last time this ran
(tools/whats_new_snapshot.json) and adds a dated entry to index.html for each
new record, photo, family story and person. Also refreshes the four totals
and the "Last updated" line. Run from the repo root after publishing changes:

    python3 -I tools/build_whats_new.py --dry-run     # show what it would add
    python3 -I tools/build_whats_new.py               # add it and save the snapshot

    --date "3 December 2026"   use this date heading instead of today
    --init                     save the snapshot only (first use, nothing announced)

Lines read "New death certificate for X", "A new picture of X", "3 new records for X: ...",
"New family story for X: Title", "New person: X". Names link to the Wheel.
Re-cut or re-captioned images are not news; only new files are.
"""
import argparse
import datetime
import html
import json
import os
import re
import sys

SNAP = os.path.join('tools', 'whats_new_snapshot.json')
MONTHS = 'January February March April May June July August September October November December'.split()

# First match wins. Checked against the record's title, then its type.
WORDS = [
    (r'death certificate', 'death certificate'), (r'birth certificate', 'birth certificate'),
    (r'marriage (certificate|licen)', 'marriage certificate'), (r'obituar', 'obituary'),
    (r'baptism|baptis|christen', 'baptism record'), (r'confirmation', 'confirmation record'),
    (r'engagement|banns', 'engagement record'), (r'marriage|wedding|married', 'marriage record'),
    (r'burial|buried|funeral', 'burial record'), (r'gravestone|headstone|grave|tombstone', 'gravestone photo'),
    (r'census', 'census record'), (r'draft card|military|enlist|muster|regiment|pension', 'military record'),
    (r'passenger|manifest|ship list|emigra|immigra', 'passenger record'),
    (r'naturali[sz]|declaration of intention|citizenship', 'naturalization paper'),
    (r'\bwill\b|probate|estate', 'will or probate record'), (r'homestead|land patent|deed|plat\b', 'land record'),
    (r'newspaper|clipping', 'newspaper clipping'), (r'letter', 'letter'),
    (r'death|died', 'death record'), (r'birth|born', 'birth record'),
    (r'portrait|photo', 'photo'), (r'\bmap\b', 'map'),
]
BY_TYPE = {'Census': 'census record', 'Gravestone': 'gravestone photo', 'Portrait': 'photo', 'Family photo': 'photo',
           'Obituary': 'obituary', 'Military': 'military record', 'Homestead/Place': 'place photo',
           'Plat/Historic Map': 'map', 'Emblem/Arms': 'coat of arms'}


def word_for(title, kind):
    if kind in ('Family photo', 'Portrait'):          # a photo of a wedding is a photo, not a marriage record
        return 'photo'
    t = (title or '').lower()
    for pattern, word in WORDS:
        if re.search(pattern, t):
            return word
    return BY_TYPE.get(kind, 'record')


def js_value(text, name):
    m = re.search(r'(?:const|let|var) ' + name + r'\s*=\s*', text)
    if not m:
        sys.exit('Could not find %s' % name)
    return json.JSONDecoder().raw_decode(text[m.end():])[0]


def read_site():
    wheel = open('wheel.html', encoding='utf-8').read()
    story = open('storymap.html', encoding='utf-8').read()
    cal = open('calendar.html', encoding='utf-8').read()
    ancestors = js_value(wheel, 'ANCESTORS')
    people = {a['pid']: a['name'] for a in ancestors.values() if a.get('pid') and not a.get('private')}
    items = {}
    for d in js_value(story, 'DOCS'):
        items[d['f']] = {'t': d.get('t', ''), 'k': d.get('k', ''), 'p': [p[1] for p in d.get('pp', []) if len(p) > 1 and p[1]],
                         'n': [p[0] for p in d.get('pp', []) if p], 'shared': False}
    for a in ancestors.values():                      # photos and papers relatives sent (accept.py)
        if a.get('private'):
            continue
        for im in a.get('images', []):
            if im.get('shared'):
                f = im['url'].rsplit('/', 1)[-1]
                it = items.setdefault(f, {'t': im.get('title', ''), 'k': im.get('type', ''), 'p': [], 'n': [], 'shared': True})
                it['shared'] = True
                if a['pid'] not in it['p']:
                    it['p'].append(a['pid'])
    lore = {}
    for story_item in js_value(story, 'FAMILY_LORE'):
        lore[story_item['title']] = re.findall(r'P\d{3,}', (story_item.get('f') or '').split('_')[0])
    # "Ancestors on the Wheel" counts places on the Wheel: someone who is an ancestor twice over is counted twice.
    totals = {'people': sum(1 for a in ancestors.values() if not a.get('private')), 'records': len({d['u'] for d in js_value(story, 'DOCS')}) + sum(1 for it in items.values() if it['shared'] and not it['n']),
              'stories': len(lore), 'events': len(js_value(cal, 'EVENTS')) + len(js_value(cal, 'UNDATED'))}
    return {'people': people, 'items': items, 'lore': lore, 'totals': totals}


def join(words):
    words = list(words)
    return words[0] if len(words) == 1 else ', '.join(words[:-1]) + ' and ' + words[-1]


def build_lines(old, new):
    people = new['people']

    def link(pid):
        return '<a href="wheel.html?person=%s">%s</a>' % (pid, html.escape(people[pid]))

    lines = []
    for pid in sorted(set(people) - set(old['people']), key=lambda p: people[p]):
        lines.append('New person: %s' % link(pid))
    groups, shared, loose = {}, {}, []
    for f in sorted(set(new['items']) - set(old['items'])):
        it = new['items'][f]
        on_wheel = [p for p in it['p'] if p in people]
        word = word_for(it['t'], it['k'])
        if on_wheel and it['shared']:
            shared.setdefault(tuple(on_wheel[:2]), []).append(word)
        elif on_wheel:
            groups.setdefault(tuple(on_wheel[:2]), []).append(word)
        else:
            loose.append((word, it['n'][0] if it['n'] else it['t']))
    for pids, words in sorted(groups.items(), key=lambda g: people[g[0][0]]):
        who = join(link(p) for p in pids)
        if len(words) == 1:
            lines.append('New %s for %s' % (words[0], who))
        else:
            counted = []
            for w in dict.fromkeys(words):
                n = words.count(w)
                counted.append(w if n == 1 else '%d %ss' % (n, w) if not w.endswith('y') or ',' in w else '%d %s' % (n, w[:-1] + 'ies'))
            lines.append('%d new records for %s: %s' % (len(words), who, join(counted)))
    for pids, words in sorted(shared.items(), key=lambda g: people[g[0][0]]):
        who = join(link(p) for p in pids)
        # Photos and papers relatives sent: plain wording, no "shared by family" on the home page.
        photos = sum(1 for w in words if w == 'photo')
        papers = [w for w in words if w != 'photo']
        if photos == 1:
            lines.append('A new picture of %s' % who)
        elif photos:
            lines.append('%d new pictures of %s' % (photos, who))
        for w in papers:
            lines.append('New %s for %s' % (w, who))
    for word, name in loose:
        lines.append('New %s for %s' % (word, html.escape(name)))
    for title in sorted(set(new['lore']) - set(old['lore'])):
        pids = [p for p in new['lore'][title] if p in people]
        lines.append(('New family story for %s: %s' % (link(pids[0]), html.escape(title))) if pids
                     else 'New family story: %s' % html.escape(title))
    return lines


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--dry-run', action='store_true')
    ap.add_argument('--init', action='store_true')
    ap.add_argument('--date')
    args = ap.parse_args()

    new = read_site()
    if args.init or not os.path.exists(SNAP):
        if not args.init:
            sys.exit('No snapshot yet. Run once with --init to start from the site as it is now.')
        json.dump(new, open(SNAP, 'w', encoding='utf-8'), ensure_ascii=False, sort_keys=True, separators=(',', ':'))
        print('Snapshot saved: %(people)d people, %(records)d records and photos, %(stories)d stories, %(events)d events.' % new['totals'])
        return
    old = json.load(open(SNAP, encoding='utf-8'))
    lines = build_lines(old, new)
    today = datetime.date.today()
    date = args.date or '%d %s %d' % (today.day, MONTHS[today.month - 1], today.year)

    page = open('index.html', encoding='utf-8').read()
    t = new['totals']
    for label, n in (('ancestors on the Wheel', t['people']), ('records and photos', t['records']),
                     ('family stories', t['stories']), ('dated events', t['events'])):
        page, k = re.subn(r'<b>[\d,]+</b><span>%s</span>' % re.escape(label), '<b>%d</b><span>%s</span>' % (n, label), page)
        if k != 1:
            sys.exit('index.html: could not find the total for "%s"' % label)
    if lines:
        items = ''.join('        <li>%s</li>\n' % l for l in lines)
        head = '<div class="wn-log">\n      <h3>%s</h3>\n      <ul>\n' % date
        if head in page:                               # same day: new lines go on top of that day's list
            page = page.replace(head, head + items, 1)
        elif '<div class="wn-log">\n' in page:
            page = page.replace('<div class="wn-log">\n', head + items + '      </ul>\n', 1)
        else:
            sys.exit('index.html: could not find the What\'s new list')
        page, k = re.subn(r'<p class="wn-upd">Last updated [^<]*</p>', '<p class="wn-upd">Last updated %s</p>' % date, page)
        if k != 1:
            sys.exit('index.html: could not find the "Last updated" line')
    for l in lines:
        print(' - ' + re.sub(r'<[^>]+>', '', l))
    print('%d new line(s) for %s. Totals: %s' % (len(lines), date, t))
    if args.dry_run:
        print('DRY RUN: nothing written.')
        return
    open('index.html', 'w', encoding='utf-8').write(page)
    json.dump(new, open(SNAP, 'w', encoding='utf-8'), ensure_ascii=False, sort_keys=True, separators=(',', ':'))


if __name__ == '__main__':
    main()

"""Children on the Wheel person card (Halley, 15 Dec 2026: "I would want to see his children ... on the card, not on the wheel").
Identical in every family archive. The list itself is drawn by wheel-card.js from FAMILY[ahn].k (children who are not hidden).
This tool adds one thing to wheel.html: the living children the keeper already chose to name on share links
(tools/branch_share_names.json, Halley's call 13 Dec 2026), as a small JSON tag the card reads. Names only: never dates,
places, photos or notes. No names file = no tag, and nobody living is named.
    python3 -I tools/card_children_15dec.py           # install or refresh (safe to run again)
    python3 -I tools/card_children_15dec.py --check   # exit 1 if wheel.html is out of step with the names file
    python3 -I tools/card_children_15dec.py --remove  # take the tag out again
"""
import json, pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
PAGE = ROOT / 'wheel.html'
NAMES = ROOT / 'tools' / 'branch_share_names.json'
OLD = re.compile(r'\n?<script type="application/json" id="card-children-data">[^<]*</script>')
ANCHOR = '<script id="wheel-card-14dec"'


def tag():
    if not NAMES.exists():
        return ''
    d = json.loads(NAMES.read_text(encoding='utf-8'))
    people = {k: {'name': v['name']} for k, v in d.get('people', {}).items() if v.get('name')}
    fams = [{'parents': g['parents'], 'children': [{'pid': c['pid']} if 'pid' in c else {'n': c['n']} for c in g['children']]}
            for g in d.get('families', [])]
    if not fams:
        return ''
    data = json.dumps({'people': people, 'families': fams}, ensure_ascii=False, sort_keys=True).replace('<', '\\u003c')
    return '<script type="application/json" id="card-children-data">' + data + '</script>'


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else ''
    t = PAGE.read_text(encoding='utf-8')
    want = '' if mode == '--remove' else tag()
    new = OLD.sub('', t)
    if want:
        i = new.find(ANCHOR)
        if i < 0:
            sys.exit('wheel.html: wheel-card script tag not found (run tools/wheel_card_14dec.py first)')
        new = new[:i] + want + '\n' + new[i:]
    if mode == '--check':
        if new != t:
            sys.exit('wheel.html: card children data is out of step; run python3 -I tools/card_children_15dec.py')
        print('ok')
        return
    if new != t:
        PAGE.write_text(new, encoding='utf-8')
    print('wheel.html:', 'children data ' + ('added' if want else 'none'))


if __name__ == '__main__':
    main()

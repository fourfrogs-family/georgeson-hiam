#!/usr/bin/env python3
"""Find blank cells on the People tab that the sheet's own data could fill
with a labelled educated guess (rules-sheet section 17). Changes nothing.

Usage: python3 tools/gap_candidates.py People.csv [--out report.csv]

Reads the People tab exported as CSV (headers as on the owner's sheet).
For each person not marked Living = Yes it lists, with the evidence:
  - a blank Birth place ID, and the places where siblings were born
    (or, for a man, where his first child was born);
  - a blank Death place ID, and the Burial cell and the spouse's death place;
  - a blank Birth year, and the spouse's and siblings' birth years;
  - a blank Flag code, and the parents', siblings' and children's flags.
Wives get no birthplace suggestion from their children's births (section 17).
The owner still approves every fill, group by group; this only finds candidates.
"""
import csv, sys, collections

def yr(s):
    try:
        return int(str(s).strip()[:4])
    except ValueError:
        return None

def main(path, out=None):
    with open(path, newline='', encoding='utf-8') as f:
        rows = [r for r in csv.DictReader(f) if r.get('Person ID', '').strip()]
    P = {r['Person ID']: r for r in rows}
    kids = collections.defaultdict(list)
    for r in rows:
        for k in ('Father ID', 'Mother ID'):
            if r.get(k) in P:
                kids[r[k]].append(r)

    def sibs(r):
        d = {}
        for k in ('Father ID', 'Mother ID'):
            if r.get(k) in P:
                for c in kids[r[k]]:
                    if c['Person ID'] != r['Person ID']:
                        d[c['Person ID']] = c
        return list(d.values())

    def spouses(r):
        ids = [x.strip() for x in r.get('Spouse ID', '').replace(',', ';').split(';') if x.strip() in P]
        ids += [x['Person ID'] for x in rows if r['Person ID'] in x.get('Spouse ID', '')]
        return [P[i] for i in dict.fromkeys(ids)]

    found = []
    for r in rows:
        if r.get('Living?', '').strip() == 'Yes':
            continue
        pid, name = r['Person ID'], r.get('Name', '')
        ks = sorted([k for k in kids[pid] if yr(k.get('Birth year'))], key=lambda k: yr(k['Birth year']))
        if not r.get('Birth place ID', '').strip():
            sb = collections.Counter(s['Birth place ID'] for s in sibs(r) if s.get('Birth place ID'))
            ev = []
            if sb:
                ev.append('siblings born at ' + ', '.join(f'{p} x{n}' for p, n in sb.most_common()))
            elif r.get('Sex') == 'M':
                kp = [k['Birth place ID'] for k in ks if k.get('Birth place ID')]
                if kp:
                    ev.append('first child born at ' + kp[0])
            if ev:
                found.append((pid, name, 'Birth place ID', '; '.join(ev)))
        if not r.get('Death place ID', '').strip():
            ev = []
            if r.get('Burial', '').strip():
                ev.append('burial: ' + r['Burial'].strip()[:80] + ' (use only if the family lived near the cemetery)')
            for s in spouses(r):
                if s.get('Death place ID'):
                    ev.append(f"spouse died at {s['Death place ID']} {s.get('Death year', '')}".strip())
            if ev:
                found.append((pid, name, 'Death place ID', '; '.join(ev)))
        if not yr(r.get('Birth year')):
            ev = []
            sp = [yr(s.get('Birth year')) for s in spouses(r) if yr(s.get('Birth year'))]
            if sp:
                ev.append(f'spouse born {sp[0]}')
            sb = [yr(s.get('Birth year')) for s in sibs(r) if yr(s.get('Birth year'))]
            if sb:
                ev.append(f'siblings born {min(sb)}-{max(sb)}')
            if ks:
                ev.append(f"eldest child in sheet born {yr(ks[0]['Birth year'])} (may not be the eldest)")
            if ev:
                found.append((pid, name, 'Birth year', '; '.join(ev)))
        if not r.get('Flag code', '').strip():
            ev = []
            for lab, grp in (('parents', [P[r[k]] for k in ('Father ID', 'Mother ID') if r.get(k) in P]),
                             ('siblings', sibs(r)), ('children', kids[pid])):
                c = collections.Counter(x['Flag code'] for x in grp if x.get('Flag code'))
                if c:
                    ev.append(lab + ' ' + ', '.join(f'{k} x{n}' for k, n in c.most_common()))
            found.append((pid, name, 'Flag code', '; '.join(ev) or 'no relative to copy from'))

    w = csv.writer(open(out, 'w', newline='', encoding='utf-8') if out else sys.stdout)
    w.writerow(['Person ID', 'Name', 'Blank column', 'Evidence in the sheet'])
    w.writerows(found)
    counts = collections.Counter(f[2] for f in found)
    print('Candidates by column: ' + ', '.join(f'{k} {v}' for k, v in counts.items()), file=sys.stderr)

if __name__ == '__main__':
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    out = sys.argv[sys.argv.index('--out') + 1] if '--out' in sys.argv else None
    main(sys.argv[1], out)

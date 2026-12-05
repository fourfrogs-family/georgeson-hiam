#!/usr/bin/env python3
"""Check that every birth and death on the Events tab carries the same place
as its person's row on the People tab (rules-sheet section 17: "A People row
and its Events row for the same fact carry the same place"). Changes nothing.

Usage: python3 tools/check_people_events.py People.csv Events.csv

Only Events rows with exactly one Person ID and an Event starting "Birth" or
"Death" are compared. Prints each mismatch (Event ID, Person ID, People place,
Events place) and ends with the count. The target is zero; exit code 1 if not.
"""
import csv, sys

def load(path):
    with open(path, newline='', encoding='utf-8') as f:
        return list(csv.DictReader(f))

def main(people_csv, events_csv):
    P = {r['Person ID'].strip(): r for r in load(people_csv) if r.get('Person ID', '').strip()}
    bad = 0
    for e in load(events_csv):
        ids = [x.strip() for x in e.get('Person ID(s)', '').replace(',', ';').split(';') if x.strip()]
        if len(ids) != 1 or ids[0] not in P:
            continue
        kind = e.get('Event', '').strip().lower()
        col = 'Birth place ID' if kind.startswith('birth') else 'Death place ID' if kind.startswith('death') else None
        if not col:
            continue
        a, b = P[ids[0]].get(col, '').strip(), e.get('Place ID', '').strip()
        if a != b:
            bad += 1
            print(f"{e.get('Event ID', '')}\t{ids[0]}\t{P[ids[0]].get('Name', '')}\tPeople: {a or '-'}\tEvents: {b or '-'}")
    print(f'People/Events place mismatches: {bad}')
    return 1 if bad else 0

if __name__ == '__main__':
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    sys.exit(main(sys.argv[1], sys.argv[2]))

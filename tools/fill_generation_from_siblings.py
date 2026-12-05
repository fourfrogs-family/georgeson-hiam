#!/usr/bin/env python3
"""Plan Generation fills on the People tab from a sibling's generation.

Input: the People tab exported as CSV. Finds columns by header text
("Person ID", "Generation", "Father ID", "Mother ID"; the Generation header
only needs to start with "Generation"). For each person with a blank
Generation, copies the generation of a sibling who shares the Father ID or
Mother ID. If siblings disagree, or the person has no parent or sibling link,
the row is listed for the owner instead of guessed. Changes nothing: writes a
plan CSV (Person ID, Name, Generation to write, Based on) and prints counts.

Usage: python3 tools/fill_generation_from_siblings.py people.csv [plan.csv]
"""
import csv, sys

def col(h, name, starts=False):
    for i, x in enumerate(h):
        if (x.strip().startswith(name) if starts else x.strip() == name):
            return i
    sys.exit(f"Column not found: {name}")

def main(src, out="generation_plan.csv"):
    rows = list(csv.reader(open(src, newline="", encoding="utf-8")))
    h, data = rows[0], [r + [""] * (len(rows[0]) - len(r)) for r in rows[1:] if any(rows[1:])]
    iid, igen, ifa, imo = col(h, "Person ID"), col(h, "Generation", True), col(h, "Father ID"), col(h, "Mother ID")
    iname = h.index("Name") if "Name" in h else iid
    plan, listed = [], []
    for r in data:
        if not r[iid].strip() or r[igen].strip():
            continue
        sibs = [s for s in data if s[iid] != r[iid] and s[igen].strip() and
                ((r[ifa].strip() and s[ifa] == r[ifa]) or (r[imo].strip() and s[imo] == r[imo]))]
        gens = sorted({s[igen].strip() for s in sibs})
        if len(gens) == 1:
            plan.append([r[iid], r[iname], gens[0], "sibling " + ", ".join(s[iid] for s in sibs[:3])])
        else:
            listed.append([r[iid], r[iname], "", "siblings disagree: " + "/".join(gens) if gens else "no parent or sibling link"])
    with open(out, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f); w.writerow(["Person ID", "Name", "Generation to write", "Based on"])
        w.writerows(plan + listed)
    print(f"{len(plan)} to fill, {len(listed)} listed for the owner. Plan: {out}")

if __name__ == "__main__":
    if len(sys.argv) < 2: sys.exit(__doc__)
    main(*sys.argv[1:3])

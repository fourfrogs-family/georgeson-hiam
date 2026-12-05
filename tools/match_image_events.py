#!/usr/bin/env python3
"""Plan Event IDs for the Images tab by matching each image to one event.

Inputs: the Images and Events tabs exported as CSV. Columns are found by
header text (Images: "File name", "Person IDs", "Record", "Year", "Event ID";
Events: "Event ID", "Person ID(s)", "Event", "Year").

An image gets an Event ID only when all of these hold:
- its record type comes from the file name (then the Record cell): baptism,
  birth, marriage, marriage contract, death, obituary, burial, gravestone,
  funeral, passport, naturalization, declaration, song;
- the first person in the file name (both, for a marriage) is in the event;
- the image year equals the event year;
- exactly one event fits.
Everything else is left blank and listed: near misses (right person and type,
other year, such as a gravestone photographed decades later or a relative's
record that would attach to the wrong person), several matches, no match.
Stand-in pictures and photos with no event type stay blank. Rows that already
have an Event ID are left alone. Changes nothing: writes a plan CSV.

Usage: python3 tools/match_image_events.py images.csv events.csv [plan.csv]
"""
import csv, re, sys

RULES = [("marriage-contract", ["Marriage contract", "Marriage"]), ("marriage", ["Marriage"]),
         ("wedding", ["Marriage"]), ("baptism", ["Baptism", "Birth"]), ("christening", ["Baptism", "Birth"]),
         ("birth", ["Birth"]), ("death", ["Death"]), ("obituary", ["Death"]), ("funeral", ["Burial", "Death"]),
         ("burial", ["Burial", "Death"]), ("gravestone", ["Burial", "Death"]), ("headstone", ["Burial", "Death"]),
         ("grave", ["Burial", "Death"]), ("crypt", ["Burial", "Death"]), ("passport", ["Passport"]),
         ("naturalization", ["Naturalization"]), ("oath", ["Naturalization"]), ("citizenship", ["Naturalization"]),
         ("declaration", ["Declaration of intention"]), ("song", ["Song written"])]

def read(p):
    rows = list(csv.reader(open(p, newline="", encoding="utf-8")))
    h = rows[0]
    return h, [r + [""] * (len(h) - len(r)) for r in rows[1:] if r and r[0].strip()]

def col(h, name):
    if name not in h: sys.exit(f"Column not found: {name}")
    return h.index(name)

def rtype(fn, rec):
    for s in (fn.split("_", 1)[-1].lower(), rec.lower()):
        for k, t in RULES:
            if k in s: return k, t
    return None, None

def main(img, ev, out="event_id_plan.csv"):
    ih, I = read(img); eh, E = read(ev)
    f, p, rc, y, x = (col(ih, c) for c in ("File name", "Person IDs", "Record", "Year", "Event ID"))
    eid, ep, et, ey = (col(eh, c) for c in ("Event ID", "Person ID(s)", "Event", "Year"))
    pids = lambda s: re.findall(r"P\d{3}", s)
    plan, counts = [], {"write": 0, "near miss": 0, "several": 0, "no match": 0}
    for r in I:
        if r[x].strip() or r[f].startswith("STANDIN"): continue
        k, types = rtype(r[f], r[rc])
        if not types: continue
        first = pids(r[f].split("_")[0]) or pids(r[p])
        subj = first[:2] if k in ("marriage", "marriage-contract", "wedding") else first[:1]
        if not subj: continue
        exact, near = [], []
        for t in types:
            c = [e for e in E if e[et] == t and all(s in pids(e[ep]) for s in subj)]
            exact = [e for e in c if e[ey].strip() == r[y].strip()]
            if exact: break
            near = near or c
        if len(exact) == 1:
            plan.append(["WRITE", r[f], r[y], exact[0][eid], exact[0][et], exact[0][ey]]); counts["write"] += 1
        elif len(exact) > 1:
            plan.append(["LEAVE BLANK: several", r[f], r[y], "", "; ".join(e[eid] for e in exact), ""]); counts["several"] += 1
        elif near:
            plan.append(["LEAVE BLANK: near miss", r[f], r[y], "", "; ".join(e[eid] for e in near), "; ".join(e[ey] for e in near)]); counts["near miss"] += 1
        else:
            plan.append(["LEAVE BLANK: no match", r[f], r[y], "", "", ""]); counts["no match"] += 1
    with open(out, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh); w.writerow(["Group", "File name", "Image year", "Event ID to write", "Event (or candidates)", "Event year"])
        w.writerows(plan)
    print(counts, "Plan:", out)

if __name__ == "__main__":
    if len(sys.argv) < 3: sys.exit(__doc__)
    main(*sys.argv[1:4])

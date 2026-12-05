#!/usr/bin/env python3
"""Plan missing Birth and Death events on the Events tab from People rows.

Inputs: the People and Events tabs exported as CSV (columns found by header
text). A person gets a new Birth event when People has a birth year and no
Birth, Baptism or "Birth and death" event names them; a new Death event when
People has a death year and no Death or "Birth and death" event names them.

Skipped on purpose (listed in the summary):
- living people (Living? not "No"), so no full birth dates of living people
  are written into generated rows;
- a death whose People precision is "burial" when a Burial event already
  exists (the People date is the burial date, already on the calendar).
People with a Baptism event but no Birth event get no Birth row, because
their People birth date is the baptism date.

Each new row copies Year, Month, Day, precision, the birth or death Place ID,
branch, family lines, main source and Share publicly from People. Proof is
"Not yet checked (copied from the People row)". When People's Notes carry an
"Educated guess:" sentence for that place, only the clause about that event's
place (birthplace or death place) is carried into the Description, as the
rules require. Event IDs take the next free number in the person's line
prefix (ID blocks in BLOCKS below; set them for each customer); a person
outside every block takes the prefix of their first family line (LINEMAP).
Formula columns are left for the writer to copy down. Changes nothing:
writes a plan CSV in the Events tab's column order.

Usage: python3 tools/backfill_birth_death_events.py people.csv events.csv [plan.csv]
"""
import csv, re, sys
from collections import defaultdict

# Owner's sheet; replace for each customer.
BLOCKS = [(138, 199, "GEO"), (200, 249, "HIAM"), (250, 299, "LEE"), (350, 399, "SCHIF"), (400, 449, "BERG"),
          (500, 549, "ROS"), (550, 599, "RAI"), (600, 649, "DAIL"), (700, 749, "WZS"), (900, 949, "ZBYT")]
LINEMAP = {"Hiam": "HIAM", "Lee": "LEE", "Moldrem": "LEE", "Wunder": "WZS", "Zimmermann": "WZS", "Erdmann": "WZS",
           "Helwig": "WZS", "Schiffner": "SCHIF", "Berg": "BERG", "Aronson": "BERG", "Rosenow": "ROS", "Müller": "ROS",
           "Raimann": "RAI", "Georgeson": "GEO", "Zbytovsky": "ZBYT", "Jung": "ZBYT", "Putzke": "ZBYT", "Mareš": "ZBYT"}
DEFAULT = "DAIL"

def read(p):
    rows = list(csv.reader(open(p, newline="", encoding="utf-8")))
    h = rows[0]
    return h, [r + [""] * (len(h) - len(r)) for r in rows[1:] if r and r[0].strip()]

def C(h, *names):
    for n in names:
        for i, x in enumerate(h):
            if x.strip() == n: return i
    for n in names:
        for i, x in enumerate(h):
            if x.strip().startswith(n): return i
    sys.exit(f"Column not found: {names}")

def guess_clause(note, word):
    m = re.search(r"Educated guess:\s*(.*?)(?:(?<!Twp)(?<!St)(?<!no)(?<!Co)(?<!Mt)(?<!Ft)\.(?=\s+[A-Z][a-z]|\s*$))", note, re.S)
    if not m or word not in m.group(1): return ""
    parts, buf, depth = [], "", 0
    for ch in m.group(1).strip():
        depth += (ch == "(") - (ch == ")")
        if ch == ";" and depth == 0: parts.append(buf.strip()); buf = ""
        else: buf += ch
    parts.append(buf.strip())
    other = "death place" if word == "birthplace" else "birthplace"
    keep = [p for p in parts if other not in p]
    return ("; ".join(keep).rstrip(".") + ".") if keep else ""

def main(ppl, evs, out="birth_death_plan.csv"):
    ph, P = read(ppl); eh, E = read(evs)
    g = lambda *n: C(ph, *n)
    pid, name, living, share, branch, lines, src, notes = (g("Person ID"), g("Name"), g("Living?"), g("Share publicly?"),
        g("Grandparent branch"), g("Family lines"), g("Main source"), g("Notes"))
    fields = {"Birth": [g("Birth year"), g("Birth month"), g("Birth day"), g("Birth date precision"), g("Birth place ID")],
              "Death": [g("Death year"), g("Death month"), g("Death day"), g("Death date precision"), g("Death place ID")]}
    eid, eps, ety = C(eh, "Event ID"), C(eh, "Person ID(s)"), C(eh, "Event")
    has = defaultdict(set)
    for e in E:
        for p in re.findall(r"P\d{3}", e[eps]): has[p].add(e[ety])
    nxt, width = {}, {}
    for e in E:
        m = re.fullmatch(r"(?:([A-Z]+)-)?E(\d+)", e[eid].strip())
        if m:
            k = m.group(1) or ""; n = int(m.group(2))
            if n > nxt.get(k, 0): nxt[k], width[k] = n, len(m.group(2))
    def prefix(p):
        n = int(p[1:])
        for a, b, k in BLOCKS:
            if a <= n <= b: return k
        for x in (s.strip() for s in r[lines].split(";")):
            if x in LINEMAP: return LINEMAP[x]
        return DEFAULT
    plan, skipped = [], defaultdict(list)
    for kind in ("Birth", "Death"):
        for r in P:
            y, mo, d, prec, place = (r[i] for i in fields[kind])
            p = r[pid]
            if not y.strip(): continue
            if kind == "Birth" and has[p] & {"Birth", "Baptism", "Birth and death"}: continue
            if kind == "Death" and has[p] & {"Death", "Birth and death"}: continue
            if r[living].strip() != "No": skipped["living"].append(p); continue
            if kind == "Death" and prec.strip() == "burial" and "Burial" in has[p]: skipped["death date is the burial"].append(p); continue
            k = prefix(p); nxt[k] = nxt.get(k, 0) + 1
            new_id = f"{k}-E{nxt[k]:0{width.get(k, 2)}d}"
            desc = f"{kind} of {r[name]}, made from the People row."
            word = "birthplace" if kind == "Birth" else "death place"
            gc = guess_clause(r[notes], word) if place.strip() else ""
            if gc: desc += " Educated guess for the place: " + gc
            row = [""] * len(eh)
            for col_name, val in (("Event ID", new_id), ("Person ID(s)", p), ("Person(s)", r[name]), ("Event", kind),
                                  ("Year", y), ("Month", mo), ("Day", d), ("Date precision", prec), ("Place ID", place),
                                  ("Grandparent branch", r[branch]), ("Family lines", r[lines]), ("Description", desc),
                                  ("Proof", "Not yet checked (copied from the People row)"), ("Source", r[src]),
                                  ("Includes a living person?", "No"), ("Share publicly?", r[share])):
                if col_name in eh: row[eh.index(col_name)] = val
            plan.append(row)
    with open(out, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f); w.writerow(eh); w.writerows(plan)
    print(f"{len(plan)} new events planned. Skipped: " + "; ".join(f"{k} {len(v)}" for k, v in skipped.items()) + f". Plan: {out}")

if __name__ == "__main__":
    if len(sys.argv) < 3: sys.exit(__doc__)
    main(*sys.argv[1:4])

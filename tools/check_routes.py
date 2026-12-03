#!/usr/bin/env python3
"""Check that the Master Sheet's route data agrees with itself. Changes nothing.

Export three tabs as CSV (File > Download > CSV, one tab at a time):
Migrations, Routes and Places. Columns are found by header text, never by letter.

    python3 -I tools/check_routes.py migrations.csv routes.csv [--places places.csv]

It reports:
- moves with no Route ID, or a Route ID that isn't on the Routes tab
- routes whose stop numbers aren't 1, 2, 3... with no gaps or repeats
- stops that run backwards in time (a later stop that left before an earlier one)
- Routes rows whose "Number of moves", "Move IDs" or "Years" don't match the
  Migrations rows that carry that Route ID
- routes on the Routes tab that no move uses
- with --places: places used by a move whose "Branch" or "Family lines" cell
  is missing that move's branch or family lines (the rule: every line with
  people at a place is listed there)

Run it before a check-in that adds, renumbers or removes moves, and again after
writing. List what it finds for the owner; don't fix rows without the owner's go.
"""
import csv
import sys
from collections import defaultdict


def load(path):
    with open(path, newline="", encoding="utf-8-sig") as f:
        rows = list(csv.reader(f))
    head = [h.strip() for h in rows[0]]
    out = []
    for r in rows[1:]:
        r = r + [""] * (len(head) - len(r))
        d = {h: r[i].strip() for i, h in enumerate(head)}
        if any(d.values()):
            out.append(d)
    return head, out


def col(head, *names):
    for n in names:
        if n in head:
            return n
    sys.exit(f"Missing column, looked for: {', '.join(names)}")


def year(s):
    try:
        return int(str(s)[:4])
    except ValueError:
        return None


def split(s, sep):
    return [x.strip() for x in s.split(sep) if x.strip()]


def main(argv):
    if len(argv) < 3:
        sys.exit(__doc__)
    mh, moves = load(argv[1])
    rh, routes = load(argv[2])
    places = None
    if "--places" in argv:
        places = load(argv[argv.index("--places") + 1])

    M_ID = col(mh, "Move ID")
    M_RT = col(mh, "Route ID")
    M_STOP = col(mh, "Stop number")
    M_LEFT = col(mh, "Year left")
    M_ARR = col(mh, "Year arrived")
    M_FROM = col(mh, "From (place ID)")
    M_TO = col(mh, "To (place ID)")
    M_BR = col(mh, "Grandparent branch")
    M_FL = col(mh, "Family lines")
    R_ID = col(rh, "Route ID")
    R_N = col(rh, "Number of moves")
    R_MV = col(rh, "Move IDs")
    R_YR = col(rh, "Years")

    problems = []
    route_ids = {r[R_ID] for r in routes if r[R_ID]}
    by_route = defaultdict(list)
    for m in moves:
        if not m[M_ID]:
            continue
        rt = m[M_RT]
        if not rt:
            problems.append(f"{m[M_ID]}: no Route ID")
            continue
        if rt not in route_ids:
            problems.append(f"{m[M_ID]}: Route ID {rt} is not on the Routes tab")
        by_route[rt].append(m)

    for rt, ms in sorted(by_route.items()):
        try:
            ms.sort(key=lambda m: int(m[M_STOP]))
        except ValueError:
            problems.append(f"{rt}: a stop number is blank or not a number")
            continue
        stops = [int(m[M_STOP]) for m in ms]
        if stops != list(range(1, len(ms) + 1)):
            problems.append(f"{rt}: stop numbers are {stops}, expected 1..{len(ms)}")
        prev = None
        for m in ms:
            y = year(m[M_LEFT]) or year(m[M_ARR])
            if prev is not None and y is not None and y < prev:
                problems.append(f"{rt}: stop {m[M_STOP]} ({m[M_ID]}) starts {y}, before the stop above it ({prev})")
            if y is not None:
                prev = y
        row = next((r for r in routes if r[R_ID] == rt), None)
        if row is None:
            continue
        ids = [m[M_ID] for m in ms]
        if row[R_N] and row[R_N] != str(len(ms)):
            problems.append(f"{rt}: Number of moves says {row[R_N]}, Migrations has {len(ms)}")
        if split(row[R_MV], ",") != ids:
            problems.append(f"{rt}: Move IDs say {row[R_MV]!r}, Migrations order is {', '.join(ids)}")
        ys = [year(m[M_LEFT]) for m in ms] + [year(m[M_ARR]) for m in ms]
        ys = [y for y in ys if y is not None]
        if ys:
            first = year(ms[0][M_LEFT]) or year(ms[0][M_ARR])
            last = max(year(m[M_ARR]) or year(m[M_LEFT]) or 0 for m in ms)
            want = f"{first}–{last}"
            if row[R_YR] and row[R_YR] != want:
                problems.append(f"{rt}: Years says {row[R_YR]}, moves give {want}")

    for rt in sorted(route_ids - set(by_route)):
        problems.append(f"{rt}: on the Routes tab but no move uses it")

    if places:
        ph, prow = places
        P_ID = col(ph, "Place ID")
        P_BR = col(ph, "Branch")
        P_FL = col(ph, "Family lines")
        pmap = {p[P_ID]: p for p in prow}
        for m in moves:
            for pid in (m[M_FROM], m[M_TO]):
                p = pmap.get(pid)
                if not pid or p is None:
                    continue
                have_br = set(split(p[P_BR], ";"))
                have_fl = set(split(p[P_FL], ";"))
                for b in split(m[M_BR], ";"):
                    if b not in have_br:
                        problems.append(f"Places {pid}: Branch lacks {b!r} (used by {m[M_ID]})")
                for fl in split(m[M_FL], ";"):
                    if fl not in have_fl:
                        problems.append(f"Places {pid}: Family lines lacks {fl!r} (used by {m[M_ID]})")

    print(f"{len(moves)} moves, {len(route_ids)} routes checked.")
    if problems:
        print(f"{len(problems)} to look at:")
        for p in dict.fromkeys(problems):
            print("  - " + p)
    else:
        print("Everything agrees.")


if __name__ == "__main__":
    main(sys.argv)

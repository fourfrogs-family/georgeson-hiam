#!/usr/bin/env python3
"""Check that the Master Sheet's Where & When dates agree with each other. Changes nothing.

Export the Where & When tab as CSV (File > Download > CSV). Columns are found by
header text, never by letter: "Era / Years", "Start year", "End year",
"Start_Date_ISO", "End_Date_ISO", "Place ID" and "Map_Popup_Hook".

    python3 -I tools/check_where_when.py where_when.csv

It reports rows where:
- Start_Date_ISO isn't exactly YYYY-01-01, or End_Date_ISO isn't exactly YYYY-12-31
  (a date the sheet turned into a number or a date value shows up here too)
- the ISO year doesn't match "Start year" / "End year"
- "Era / Years" doesn't begin with the start year and end with the end year
- the start year comes after the end year
- the Place ID or the map pop-up hook is blank
- the same Place ID + Start year appears twice (the row key must be unique)

The rule it backs: changing a start or end year changes Era / Years, the year
column and the ISO date together, and the ISO dates stay plain text. List what it
finds for the owner; don't fix rows without the owner's go.
"""
import csv
import re
import sys


def load(path):
    with open(path, newline="", encoding="utf-8-sig") as f:
        rows = list(csv.reader(f))
    head = [h.strip() for h in rows[0]]
    return head, rows[1:]


def col(head, name):
    try:
        return head.index(name)
    except ValueError:
        sys.exit(f'Column "{name}" not found. Headers are: {head}')


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    head, rows = load(sys.argv[1])
    c = {n: col(head, n) for n in ("Era / Years", "Start year", "End year",
                                   "Start_Date_ISO", "End_Date_ISO", "Place ID",
                                   "Map_Popup_Hook")}
    problems, seen = [], {}
    for i, r in enumerate(rows, start=2):
        r = r + [""] * (len(head) - len(r))
        if not any(x.strip() for x in r):
            continue
        g = lambda n: r[c[n]].strip()
        pid, sy, ey = g("Place ID"), g("Start year"), g("End year")
        key = f"{pid} {sy}"
        out = []
        s_iso, e_iso = g("Start_Date_ISO"), g("End_Date_ISO")
        ms = re.fullmatch(r"(\d{4})-01-01", s_iso)
        me = re.fullmatch(r"(\d{4})-12-31", e_iso)
        if not ms:
            out.append(f'Start_Date_ISO "{s_iso}" is not YYYY-01-01')
        elif ms.group(1) != sy:
            out.append(f"Start_Date_ISO year {ms.group(1)} != Start year {sy}")
        if not me:
            out.append(f'End_Date_ISO "{e_iso}" is not YYYY-12-31')
        elif me.group(1) != ey:
            out.append(f"End_Date_ISO year {me.group(1)} != End year {ey}")
        era = re.findall(r"\d{4}", g("Era / Years"))
        if era and (era[0] != sy or era[-1] != ey):
            out.append(f'Era / Years "{g("Era / Years")}" != {sy}–{ey}')
        if sy.isdigit() and ey.isdigit() and int(sy) > int(ey):
            out.append(f"Start year {sy} is after End year {ey}")
        if not pid:
            out.append("Place ID is blank")
        if not g("Map_Popup_Hook"):
            out.append("Map pop-up hook is blank")
        if key in seen:
            out.append(f"same Place ID + Start year as row {seen[key]}")
        seen.setdefault(key, i)
        for o in out:
            problems.append(f"row {i} ({key}): {o}")
    print("\n".join(problems) if problems else "No problems found.")


if __name__ == "__main__":
    main()

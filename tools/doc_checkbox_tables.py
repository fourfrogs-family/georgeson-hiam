#!/usr/bin/env python3
"""Append checkbox to-do tables to the end of a Google Doc, one section per round.

Used for the StoryMap to-do doc ("[Line] line: before going public", six numbered
groups, each a five-column table with a Done box). Builds the Google Docs
batchUpdate requests; it never reads or writes the doc itself. Send its output
with the Google Docs connector's update_doc, one round at a time.

Spec file (JSON, UTF-8):

    {
      "heading": "Wunder, Zimmermann & Schiffner line: before going public",
      "intro":   "Reviewed 30 Nov 2026 ... Keyed by File name, Move ID or Place ID + Start year.",
      "sections": [
        {"title": "1. Visual gaps: public-domain stand-ins",
         "header": ["Done", "Picture", "Story stop / Place ID", "Where to look", "Save to subfolder"],
         "rows": [["☐", "...", "...", "...", "..."], ...]},
        ...
      ]
    }

Round 0 adds the heading (HEADING_2), the intro (NORMAL_TEXT) and section 0
(HEADING_3 title + table). Each later round adds one section's title and table.

    python3 -I tools/doc_checkbox_tables.py SPEC.json --section K --end BODY_END --revision REV [--tab t.0] > reqK.json

BODY_END is the doc body's end index: from a fresh read of the doc for round 0,
then the estimate this script prints for the next round. The estimate can be off
by one. If Docs answers "Index N must be less than the end index of the referenced
segment, M", nothing was applied: run the round again with --end M.

REV is the revision ID from the read (round 0) or from the previous round's reply.
Read the doc right before round 0, and check the new section with a fresh read
(or Drive read_file_content) after the last round. Leave the doc's other sections alone.
"""
import argparse
import json
import sys


def u16(s):
    """Length in UTF-16 code units, the unit Docs indexes count in."""
    return len(s.encode("utf-16-le")) // 2


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("spec")
    ap.add_argument("--section", type=int, required=True)
    ap.add_argument("--end", type=int, required=True, help="the doc body's end index right now")
    ap.add_argument("--revision", required=True)
    ap.add_argument("--tab", default="t.0")
    a = ap.parse_args()

    spec = json.load(open(a.spec, encoding="utf-8"))
    sec = spec["sections"][a.section]
    table = [sec["header"]] + sec["rows"]
    n_rows, n_cols = len(table), len(sec["header"])
    if any(len(r) != n_cols for r in table):
        sys.exit("every row must have as many cells as the header")

    def loc(i):
        return {"index": i, "tabId": a.tab}

    def rng(s, e):
        return {"startIndex": s, "endIndex": e, "tabId": a.tab}

    # Paragraphs to add before the table.
    parts = [(sec["title"], "HEADING_3")]
    if a.section == 0:
        parts = [(spec["heading"], "HEADING_2"), (spec["intro"], "NORMAL_TEXT")] + parts
    base = a.end - 1                      # inside the doc's last (empty) paragraph
    text = "\n".join(p for p, _ in parts)
    reqs = [{"insertText": {"location": loc(base), "text": text}}]
    pos = base
    for p, style in parts:
        n = u16(p) + 1
        reqs.append({"updateParagraphStyle": {"range": rng(pos, pos + n),
                     "paragraphStyle": {"namedStyleType": style}, "fields": "namedStyleType"}})
        pos += n
    at = base + u16(text)                 # end of the title paragraph: the table goes here

    # Google lays out a new empty table predictably: inserted at i, it starts at
    # S = i + 1, cell (r, c)'s paragraph starts at S + 3 + r*(2C+1) + 2c, and the
    # table ends at S + 2 + R*(2C+1), followed by an empty paragraph.
    start, stride = at + 1, 2 * n_cols + 1
    cell = lambda r, c: start + 3 + r * stride + 2 * c
    table_end = start + 2 + n_rows * stride
    reqs += [{"insertTable": {"rows": n_rows, "columns": n_cols, "location": loc(at)}},
             {"updateParagraphStyle": {"range": rng(table_end, table_end + 1),
              "paragraphStyle": {"namedStyleType": "NORMAL_TEXT"}, "fields": "namedStyleType"}}]
    for r in range(n_rows - 1, -1, -1):  # last cell first, so inserts don't shift unfilled cells
        for c in range(n_cols - 1, -1, -1):
            if str(table[r][c]):
                reqs.append({"insertText": {"location": loc(cell(r, c)), "text": str(table[r][c])}})
    shift = 0                             # bold header row
    for c, h in enumerate(sec["header"]):
        n = u16(str(h))
        if n:
            s = cell(0, c) + shift
            reqs.append({"updateTextStyle": {"range": rng(s, s + n), "textStyle": {"bold": True}, "fields": "bold"}})
        shift += n

    json.dump({"requests": reqs, "writeControl": {"requiredRevisionId": a.revision}}, sys.stdout, ensure_ascii=False)
    print()
    next_end = at + 4 + n_rows * stride + sum(u16(str(x)) for row in table for x in row)
    left = len(spec["sections"]) - a.section - 1
    print(f"section {a.section}: {len(reqs)} requests. Estimated body end for the next round: {next_end} "
          f"({left} section(s) left; if Docs rejects the index, use the end index it names).", file=sys.stderr)


if __name__ == "__main__":
    main()

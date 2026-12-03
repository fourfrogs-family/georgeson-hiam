#!/usr/bin/env python3
"""Split a Google Doc that has grown too big to edit into one doc per section.

Use it when the Docs connector can no longer read a shared doc (for example the
StoryMap to-do doc with one long section per family line).

Steps:
  1. Read the doc as text with the Drive connector's read_file_content and save
     the result (the JSON or Python-dict text it returns) to a file.
  2. Run this script on that file. It writes one Markdown file per "## " section
     (plus head.md with the title and intro and everything before the first
     section you split off), cleaned of the export's escaping, with each table's
     bold first row turned back into a real header row.
  3. Upload each section file with the Drive connector's create_file
     (contentMimeType "text/markdown"), into a new folder next to the original;
     Drive converts it to a Google Doc with the tables and bold headers intact.
  4. Read one new doc back to check it, then delete the moved sections from the
     original (in the browser, from the first moved heading to the end) and add
     a short section at the end of the original linking every new doc.
  5. Update the project brief so other chats know where the sections went.

Only sections whose heading matches --split (a regex) are split off; the rest
stays in head.md as a record of what the original keeps.

    python3 -I split_doc_by_heading.py export.txt OUTDIR --split 'line: before going public' \
        --title 'ArcGIS StoryMap To-Do: {name}' \
        --note 'Split out of "ArcGIS StoryMap: My To-Do List" on 30 Nov 2026.'

{name} in --title is the section heading with ": before going public" and
" line" removed, then " line" added back.
"""
import argparse, ast, json, os, re, sys


def load(path):
    raw = open(path, encoding='utf-8').read()
    for parse in (json.loads, ast.literal_eval):
        try:
            d = parse(raw)
            if isinstance(d, dict):
                return d.get('fileContent') or d.get('content') or ''
            return str(d)
        except Exception:
            pass
    return raw


def clean(s):
    s = s.replace('\\\\\\_', '_').replace('\\_', '_')
    s = s.replace('\\\\\\*', '*').replace('\\*', '*')
    # The export writes each table as an empty header row, a separator, then the
    # real header as the first data row. Put the real header back on top.
    s = re.sub(r'(?m)^\|(?:\s+\|)+\n(\|(?:\s*:?-+:?\s*\|)+)\n(\|.*\|)$',
               lambda m: m.group(2) + '\n' + m.group(1), s)
    return s


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('export')
    ap.add_argument('outdir')
    ap.add_argument('--split', required=True, help='regex for headings to split off')
    ap.add_argument('--title', default='{name}')
    ap.add_argument('--note', default='')
    a = ap.parse_args()
    t = load(a.export)
    heads = [(m.start(), re.sub(r'\*', '', m.group(1)).strip())
             for m in re.finditer(r'(?m)^## (.*)$', t)]
    if not heads:
        sys.exit('No "## " headings found.')
    bounds = [h[0] for h in heads] + [len(t)]
    os.makedirs(a.outdir, exist_ok=True)
    keep = [t[:heads[0][0]]]
    n = 0
    for i, (start, name) in enumerate(heads):
        body = t[start:bounds[i + 1]]
        if not re.search(a.split, name):
            keep.append(body)
            continue
        n += 1
        short = re.sub(r'(: before going public| line)', '', name) + ' line'
        title = a.title.format(name=short)
        md = f'# **{title}**\n\n' + (a.note + '\n\n' if a.note else '') + clean(body).strip() + '\n'
        fn = os.path.join(a.outdir, f'{n:02d}.md')
        open(fn, 'w', encoding='utf-8').write(md)
        print(fn, '\t', title)
    open(os.path.join(a.outdir, 'head.md'), 'w', encoding='utf-8').write(clean(''.join(keep)))
    print(f'{n} sections written; what the original keeps is in head.md')


if __name__ == '__main__':
    main()

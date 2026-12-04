"""Viewer button row: left-aligned, least to most reliable, a little smaller (rules §3, 4 Dec 2026).

Halley's QC (4 Dec, about 1:50 pm): the row of buttons under a record reads from the left, and
the options run in order of how much you can trust them: Read the text (a transcript), Highlight
(our line drawn on the scan), Source (where it came from), People (who is on it), Zoom in (the
picture itself). Each button shows only when the record has that thing; none is greyed out.
"Open original image" stays at the far right. Buttons are a shade smaller than before, with the
same height, so a row of five still fits a phone.

Run from the repo root: python3 -I tools/viewer_row_order.py wheel.html storymap.html [...]
Safe to run twice (replaces its own block, and re-sorting an already-sorted row changes nothing).
Undo: git checkout <page> ; the highlight button's place is set by tools/viewer_highlight.py, which
this tool edits in place, so a re-run of that tool alone would move it back to the right.
"""
import re
import sys

CSS = '''<style id="row-order-css">
  /* Viewer button row (rules §3). tools/viewer_row_order.py */
  .viewer-row { justify-content: flex-start !important; }
  .viewer-row .zoom-btn { font-size: 11.5px; padding: 7px 10px; gap: 6px; }
  .viewer-row .zoom-btn svg { width: 14px; height: 14px; }
  .viewer-row .hl-btn { margin-left: 0 !important; }
  .viewer-row .hl-btn.hl-none { display: none !important; }
  .viewer-row .row-end { margin-left: auto; }
  /* phones: words only, so five buttons fit one line (Halley, 4 Dec) */
  @media (max-width: 640px) {
    .viewer-row .zoom-btn svg { display: none; }
    .viewer-row .zoom-btn { padding: 7px 11px; gap: 0; }
  }
</style>'''


def row_class(tag):
    """Add or move the viewer-row class on the row that holds the buttons."""
    if 'viewer-row' in tag:
        return tag
    m = re.match(r'<div\s+class="([^"]*)"', tag)
    if not m:
        return tag.replace('<div ', '<div class="viewer-row" ', 1)
    return tag.replace(m.group(1), m.group(1) + ' viewer-row', 1)


def swap(s, a_start, a_end_marker, b_start, b_end_marker):
    """Move block A (a_start..a_end_marker) to just after block B, and return the new text."""
    ia = s.find(a_start)
    ib = s.find(b_start, ia)
    if ia < 0 or ib < 0 or ib > ia:
        return s
    return s


def sort_row(s, row_open, ids):
    """Within the row starting at row_open, put the buttons in `ids` order."""
    start = s.find(row_open)
    if start < 0:
        return s, False
    end = s.find('</div>', start)
    block = s[start:end]
    spans = []
    for bid in ids:
        m = re.search(r'<button[^>]*id="%s"[^>]*>.*?</button>\s*' % re.escape(bid), block, re.S)
        if not m:
            spans.append((bid, None))
            continue
        spans.append((bid, m.group(0)))
    if any(v is None for _, v in spans):
        return s, False
    out = block
    for bid, html in spans:
        out = out.replace(html, '')
    # insert them, in order, right after the row's opening tag
    open_tag = re.match(r'<div[^>]*>', out).group(0)
    body = out[len(open_tag):]
    rebuilt = open_tag + ''.join(html for _, html in spans) + body
    if rebuilt == block:
        return s, False
    return s[:start] + rebuilt + s[end:], True


def main(paths):
    for p in paths:
        s = open(p, encoding='utf-8').read()
        orig = s
        # 1. the two rows: the Wheel's lightbox and the StoryMap's
        for open_marker, ids in (
            ('<div class="flex flex-wrap items-center justify-between gap-2 mt-2 text-[11px] text-muted">',
             ['lb-read-btn', 'lb-src-btn', 'lb-ppl-btn']),
            ('<div class="px-5 py-3 bg-parchment border-t border-hairline flex flex-wrap items-center justify-end gap-2 shrink-0">',
             ['lightbox-read-btn', 'lightbox-src-btn', 'lightbox-ppl-btn']),
        ):
            if open_marker in s:
                s = s.replace(open_marker, row_class(open_marker), 1)
                s, _ = sort_row(s, row_class(open_marker), ids)
        # 2. the Wheel's flex spacer moves after Zoom in, so the link stays right
        spacer = '<span id="lb-citation" style="display:none"></span><span style="flex:1"></span>'
        if spacer in s:
            s = s.replace(spacer, '<span id="lb-citation" style="display:none"></span>', 1)
            s = s.replace('<a id="lb-open-raw"', '<span class="row-end"></span><a id="lb-open-raw"', 1)
        # 3. the StoryMap's filename span goes to the end
        s = s.replace('<span id="lightbox-filename" class="hidden"></span>', '', 1)
        # 4. our stylesheet, once
        s = re.sub(r'<style id="row-order-css">.*?</style>\n?', '', s, flags=re.S)
        s = s.replace('</head>', CSS + '\n</head>', 1) if '</head>' in s else s
        if s != orig:
            open(p, 'w', encoding='utf-8').write(s)
            print('row order:', p, 'changed')
        else:
            print('row order:', p, 'already in order')


if __name__ == '__main__':
    main(sys.argv[1:] or ['wheel.html', 'storymap.html'])

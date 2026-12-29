#!/usr/bin/env python3
"""A draft registration is not military service (Halley, 29 Dec 2026: "why is Walter marked as military?").

The Wheel's "Served in the military" pattern coloured anyone with a military entry, although most of
those entries are only a draft registration, a lead still to check, or a lineage-society application.
Now every page uses one rule, the one tools/build_discoveries.py already followed for Discoveries:

  service  a record, or the family tree, says the person served: coloured and counted
  draft    registered for the draft: on the card, headed "Draft registration", never coloured
  lead     a possible photo, a story title, or a society application: on the card, never coloured
  todo     nobody has found the registration yet ("to check"): kept in the data, not shown

Patches wheel*.html (not trials), wheel-card.js, places.html, and the Records filter label.
Identical in georgeson-hiam, harris-ledford-archive and mustermann-vandersample.

  python3 tools/military_29dec.py           patch (safe to run again)
  python3 tools/military_29dec.py --check   exit 1 if any page still needs it
Then: tools/secret_share.py pages (gh/hl) and tools/version_tags.py, last.
"""
import glob, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

FN = r"""    // MILITARY-29DEC: a draft registration is not service (tools/military_29dec.py)
    function ffMilKind(m) {
      const unit = String(m.unit || ''), all = unit + ' ' + String(m.conflict || '');
      if (/draft registration/i.test(all)) return /to check/i.test(unit) ? 'todo' : 'draft';
      if (/to check|^possible/i.test(unit) || /cited in an? [^)]*application|from a story title/i.test(all)) return 'lead';
      return 'service';
    }
    function ffMilBand(p) {
      const m = (p.military || []).find((x) => ffMilKind(x) === 'service'); if (!m) return 7;
      const c = String(m.conflict || '').replace('First World War', 'World War I').replace('Second World War', 'World War II');
      if (c.includes('World War II')) return 5;
      const i = ['French and Indian', 'American Revolution', '1812', 'Civil War', 'World War I'].findIndex((w) => c.includes(w));
      return i < 0 ? 6 : i;
    }
    function ffMilView(m) {
      const kind = ffMilKind(m); if (kind === 'todo') return null;
      const v = { head: 'Military Service', war: String(m.conflict || ''), line: String(m.unit || '') };
      if (kind === 'service') { if (v.line && m.dates) v.line += ` (${m.dates})`; return v; }
      const cited = /cited in an? [^)]*application/i.test(v.war);
      v.head = kind === 'draft' ? 'Draft registration' : cited ? 'Named in an application' : 'Possible military service';
      v.line = v.line.replace(/^Not stated\b.*$/i, '');
      if (cited) v.war = v.war.replace(/\s*\(cited in an? [^)]*application\)/i, '');
      if (kind === 'draft') {
        v.war = v.war.replace(/\s*\(draft registration\)/i, '');
        v.line = v.line.replace(/^Draft registration(?: only)?(?: \(not service\))?,?\s*/i, '').replace(/^\((.*)\)$/, '$1');
      }
      if (m.dates && !v.line.includes(m.dates)) v.line += v.line ? ` (${m.dates})` : m.dates;
      return v;
    }
"""
ANCHOR = '    const WHEEL_LENSES = ['
BAND_RE = re.compile(r"(\{ key: 'military',.*?\n.*?\n\s*)band: \(p\) => \{ const m = \(p\.military \|\| \[\]\)\[0\];[^\n]*\} \},")
CARD_RE = re.compile(
    r"\$\{\(p\.military \|\| \[\]\)\.map\(m => `\n"
    r"(\s*)<div class=\"p-3\.5 rounded-lg border border-hairline bg-\[#F6F3EC\]\">\n"
    r"(\s*<div class=\"[^\"]*\">)Military Service &bull; \$\{escapeHtml\(m\.conflict\)\}</div>\n"
    r"(\s*)\$\{m\.unit \? `(<div class=\"[^\"]*\">)[^\n]*\n"
    r"([^\n]*\n\s*</div>\n\s*)`\)\.join\(''\)\}")


def card(m):
    ind, head, ind2, line, rest = m.groups()
    return ("${(p.military || []).map((m) => { const v = ffMilView(m); return !v ? '' : `\n"
            f"{ind}<div data-mil class=\"p-3.5 rounded-lg border border-hairline bg-[#F6F3EC]\">\n"
            f"{head}${{v.head}} &bull; ${{escapeHtml(v.war)}}</div>\n"
            f"{ind2}${{v.line ? `{line}${{escapeHtml(v.line)}}</div>` : ''}}\n"
            f"{rest}`; }}).join('')}}")


def patch_wheel(t):
    if 'MILITARY-29DEC' in t:
        return t, []
    bad = []
    if t.count(ANCHOR) != 1: bad.append('lens list')
    t = t.replace(ANCHOR, FN + ANCHOR, 1)
    t, n = BAND_RE.subn(lambda m: m.group(1) + 'band: ffMilBand },', t)
    if n != 1: bad.append('military band')
    t, n = CARD_RE.subn(card, t)
    if n != 1: bad.append('card')
    return t, bad


CARD_JS = ("if (/Military Service/.test(el.textContent)) return 'military';",
           "if (el.hasAttribute('data-mil')) return 'military';")
KINDS = ('["mil", "Military"]', '["mil", "Military and draft cards"]')
# places.html carries its events ready-made; which ones are registrations comes from calendar.html, whose
# lines keep the sheet's own words (same person, same year).
EV = re.compile(r'("y":(\d+),"m":\d+,"d":\d+,"e":"Military","p":\[\["([^"]*)"[^}]*?"k":")\{w\} served in the military"')


def drafts():
    f = os.path.join(ROOT, 'calendar.html')
    t = open(f, encoding='utf-8').read() if os.path.isfile(f) else ''
    return {(m.group(1), m.group(2)) for m in re.finditer(
        r'"y":(\d+),"e":"Military","p":\[\["([^"]*)"[^}]*?"t":"[^"]*\bdraft\b', t)}


def main():
    check = '--check' in sys.argv; fail = 0
    def save(f, old, new):
        nonlocal fail
        if new == old: return
        if check: print('needs patch:', os.path.basename(f)); fail = 1
        else: open(f, 'w', encoding='utf-8').write(new); print('patched', os.path.basename(f))
    for f in sorted(glob.glob(os.path.join(ROOT, 'wheel*.html'))):
        t = open(f, encoding='utf-8').read()
        if 'trial' in os.path.basename(f) or "key: 'military'" not in t: continue
        n, bad = patch_wheel(t)
        if bad: print(os.path.basename(f), 'not found:', bad); fail = 1; continue
        save(f, t, n)
    d = drafts()
    for name, fix in (('wheel-card.js', lambda t: t.replace(*CARD_JS)), ('album-records-data.js', lambda t: t.replace(*KINDS)),
                      ('places.html', lambda t: EV.sub(lambda m: m.group(1) + ('{w} registered for the draft"' if (m.group(2), m.group(3)) in d
                                                                               else '{w} served in the military"'), t))):
        f = os.path.join(ROOT, name)
        if os.path.isfile(f):
            t = open(f, encoding='utf-8').read(); save(f, t, fix(t))
    sys.exit(fail)


if __name__ == '__main__':
    main()

"""Every Wheel card links to the person's whole family on family.html ("Everyone in the family tree"), 13 Dec 2026.
Shown only on archives that have whole-family-data.js: the link is switched on by WHOLE_FAMILY_PAGE in wheel.html.
    python3 -I tools/wheel_whole_family_link.py     # from the repo root; safe to run again
"""
import os
OLD = """    function familyHtml(ahn) {
      const f = FAMILY[ahn]; if (!f) return '';"""
NEW = """    const WHOLE_FAMILY_PAGE = 'family.html';   // Everyone in the family tree (whole-family-data.js)
    function familyHtml(ahn) {
      const wf = typeof WHOLE_FAMILY_PAGE === 'string' && ahn > 1 && (ahn > 15 || (ANCESTORS[ahn] || {}).lifespan)
        ? `<div class="pt-3 border-t border-hairline"><a href="${WHOLE_FAMILY_PAGE}#a${ahn}" class="text-xs font-semibold text-ink underline decoration-hairline underline-offset-2 hover:decoration-ink" style="display:inline-flex;align-items:center;min-height:44px">Their whole family in the family tree</a></div>` : '';
      const f = FAMILY[ahn]; if (!f) return wf;"""
OLD_RET = """      return block('Siblings', f.s, f.sx) + block('Half-siblings', f.h, 0) + block('Children', f.k, f.kx);
    }"""
OLD_RET_MV = OLD_RET.replace("'Siblings'", "'Brothers and sisters'").replace("'Half-siblings'", "'Half-brothers and half-sisters'")   # Mustermann's wording
if not os.path.exists('whole-family-data.js'): raise SystemExit('no whole-family-data.js here: build it first')
# wheel.html only: the secret copies of it follow with tools/secret_share.py pages, and a page that shows only some
# families does not link to the whole list.
f = 'wheel.html'
t = open(f, encoding='utf-8').read()
ret = OLD_RET if OLD_RET in t else OLD_RET_MV
if 'WHOLE_FAMILY_PAGE' in t: print(f, 'already done')
elif t.count(OLD) != 1 or t.count(ret) != 1: raise SystemExit(f + ': family block not found')
else:
    open(f, 'w', encoding='utf-8').write(t.replace(OLD, NEW).replace(ret, ret.replace(";\n    }", " + wf;\n    }"))); print(f, 'patched')

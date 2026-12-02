"""One-time change to wheel.html: a "Shared by family" section on a person's page.

Images that carry "shared": true (added by accept.py) are listed in their own
section under the sources, and say so in the viewer. Run once from the repo root,
then delete this file:

    python3 -I tools/submissions/apply_wheel_shared.py [path/to/wheel.html]
"""
import sys

path = sys.argv[1] if len(sys.argv) > 1 else 'wheel.html'
s = open(path, encoding='utf-8').read()
if 'Shared by family' in s:
    sys.exit('Already applied.')


def swap(old, new):
    global s
    if s.count(old) != 1:
        sys.exit('wheel.html has changed; could not find exactly one of: ' + old[:70])
    s = s.replace(old, new)


# Shared items sort after the records, so the viewer's order matches the page.
swap("return (p.images || []).concat((p.src || []).map(k => SRC[k]).filter(Boolean));",
     "const all = (p.images || []).concat((p.src || []).map(k => SRC[k]).filter(Boolean));\n"
     "      return all.filter(im => !im.shared).concat(all.filter(im => im.shared));")
swap("const thumbs = imgs.map((img, idx) => `", "const thumbOf = (img, idx) => `")
swap('<div class="text-[10px] text-muted mt-0.5 truncate">${escapeHtml(img.type)}</div>',
     '<div class="text-[10px] text-muted mt-0.5 truncate">${escapeHtml(img.shared && img.shows ? img.shows : img.type)}</div>')
swap("""          </button>
        `).join('');

        imagesHtml = `
          <div class="pt-4 border-t border-hairline">""",
     """          </button>
        `;
        const thumbs = imgs.map((img, idx) => img.shared ? '' : thumbOf(img, idx)).join('');
        const sharedThumbs = imgs.map((img, idx) => img.shared ? thumbOf(img, idx) : '').join('');
        const nShared = imgs.filter(im => im.shared).length;
        const sharedHtml = nShared ? `
          <div class="pt-4 border-t border-hairline">
            <div class="flex items-center justify-between mb-1">
              <h3 class="text-[10px] uppercase tracking-widest font-semibold text-muted">Shared by family (${nShared})</h3>
              <span class="text-[10px] text-muted">Click to inspect</span>
            </div>
            <p class="text-[11px] text-muted mb-2.5">Photos and papers sent in by relatives. Names and dates are as the family remembers them.</p>
            <div class="grid grid-cols-2 gap-2.5">
              ${sharedThumbs}
            </div>
          </div>
        ` : '';

        imagesHtml = (imgs.length > nShared ? `
          <div class="pt-4 border-t border-hairline">""")
swap("Primary Sources &amp; Photos (${imgs.length})", "Primary Sources &amp; Photos (${imgs.length - nShared})")
swap("""              ${thumbs}
            </div>
          </div>
        `;""", """              ${thumbs}
            </div>
          </div>
        ` : '') + sharedHtml;""")
swap("(item.type || 'Archival Record') + ((item.kd !== undefined ? item.kd : item.year) ? ' • ' + (item.kd !== undefined ? item.kd : item.year) : '');",
     "(item.type || 'Archival Record') + ((item.kd !== undefined ? item.kd : item.year) ? ' • ' + (item.kd !== undefined ? item.kd : item.year) : '') + (item.shared ? ' • Shared by family' : '');")
open(path, 'w', encoding='utf-8').write(s)
print('Applied to ' + path)

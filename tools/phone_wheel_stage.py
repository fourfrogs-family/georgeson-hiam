"""Phone: the wheel gets the screen (rules §3, §4; 4 Dec 2026).

Halley's QC with her phone: on a phone the Wheel header stacked to about half the screen (Home,
AA, the tabs, the branch pills, the search, Colour by, Depth), so the fan was pushed to the bottom,
half of it below the fold, and the Zoom and 210/360/Reset controls floated on top of it.

On a phone (max-width 640px) this tool folds the search and filter bar (#wh-bar: search, Colour by,
Depth, the legend) behind one button in a slim row under the pills, and keeps the bottom of the
stage clear of the floating zoom controls. Nothing changes on a computer, and every control is
still there, one tap away.

Run from the repo root: python3 -I tools/phone_wheel_stage.py wheel.html [...]
On the second run it replaces its own blocks, so it is safe to run again.
"""
import re
import sys

CSS = '''<style id="phone-stage-css">
  /* Phone: the wheel gets the screen (rules §3, §4). tools/phone_wheel_stage.py */
  #wh-toggle-row { display: none; }
  @media (max-width: 640px) {
    #wh-bar { display: none !important; }
    #wh-bar.wh-open { display: block !important; }
    #wh-toggle-row { display: flex; flex-wrap: wrap; align-items: center; gap: 8px; padding: 6px 12px 0; background: #FAF8F4; } #wh-toggle-row > button { white-space: nowrap; }
    #wh-toggle { font: 600 15px/1 Inter, system-ui, sans-serif; color: #1E2421; background: #fff;
                 border: 1px solid #DDD6C8; border-radius: 999px; padding: 6px 12px; }
    #wh-toggle[aria-expanded="true"] { background: #351F38; border-color: #351F38; color: #fff; }
    /* the floating zoom controls sit at the bottom left of the stage: keep the fan above them */
    #chart-container { padding-bottom: 112px; }
  }
</style>'''

JS = '''<script id="phone-stage-js">
/* Phone: the wheel gets the screen (rules §3, §4). tools/phone_wheel_stage.py */
(function () {
  const bar = document.getElementById('wh-bar');
  const stage = document.getElementById('chart-container');
  if (!bar || !stage) return;
  const row = document.createElement('div'); row.id = 'wh-toggle-row';
  const btn = document.createElement('button'); btn.id = 'wh-toggle'; btn.type = 'button';
  btn.setAttribute('aria-expanded', bar.classList.contains('wh-open') ? 'true' : 'false');
  btn.textContent = bar.classList.contains('wh-open') ? 'Hide search and filters' : 'Search and filters';
  row.appendChild(btn);
  stage.parentNode.insertBefore(row, stage);
  function sync() {
    const open = bar.classList.contains('wh-open');
    btn.setAttribute('aria-expanded', open ? 'true' : 'false');
    btn.textContent = open ? 'Hide search and filters' : 'Search and filters';
    try { sessionStorage.setItem('ff-wh-bar', open ? '1' : '0'); } catch (e) {}
    // the stage changed height: let the page fit the fan again
    window.dispatchEvent(new Event('resize'));
  }
  try { if (sessionStorage.getItem('ff-wh-bar') === '1') bar.classList.add('wh-open'); } catch (e) {}
  btn.addEventListener('click', () => { bar.classList.toggle('wh-open'); sync(); });
  sync();
})();
</script>'''


def main(paths):
    for p in paths:
        s = open(p, encoding='utf-8').read()
        if 'id="wh-bar"' not in s or 'id="chart-container"' not in s:
            print('phone stage:', p, 'no wheel bar, skipped')
            continue
        orig = s
        s = re.sub(r'<style id="phone-stage-css">.*?</style>\n?', '', s, flags=re.S)
        s = re.sub(r'<script id="phone-stage-js">.*?</script>\n?', '', s, flags=re.S)
        s = s.replace('</head>', CSS + '\n</head>', 1)
        s = s.replace('</body>', JS + '\n</body>', 1)
        if s != orig:
            open(p, 'w', encoding='utf-8').write(s)
            print('phone stage:', p, 'changed')
        else:
            print('phone stage:', p, 'no change')


if __name__ == '__main__':
    main(sys.argv[1:] or ['wheel.html'])

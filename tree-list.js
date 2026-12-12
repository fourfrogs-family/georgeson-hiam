/* Family tree as a list: a text route through the same data the wheel draws (ANCESTORS).
   Approved by Halley, 7 Dec 2026, 3:53 pm PT, after persona testing (a screen-reader user found the wheel a dead end).
   Plan: project files operations/sample-archive-review-7dec/plan-wheel-text-route-and-light-map.md
   Reads only globals from wheel.html: ANCESTORS, selectAncestor, centreWheelOn, isOnWheel, getGenerationLabel. */
(function () {
  'use strict';
  if (typeof ANCESTORS === 'undefined') return;
  var css = '' +
    '.tl-skip{position:fixed;left:8px;top:8px;z-index:60;padding:8px 12px;border-radius:8px;background:#351f38;color:#f1e7cf;font:600 15px/1.2 Inter,system-ui,sans-serif;transform:translateY(-200%)}' +
    '.tl-skip:focus{transform:none;outline:3px solid #cad942;outline-offset:2px}' +
    '.tl-toggle{position:absolute;top:12px;left:12px;z-index:15;display:inline-flex;align-items:center;gap:6px;min-height:40px;padding:0 14px;border:1px solid #2a1a2c;border-radius:999px;background:#fff;color:#2a1a2c;font:600 14px/1 Inter,system-ui,sans-serif;cursor:pointer}' +
    '.tl-toggle:hover,.tl-toggle:focus-visible{background:#2a1a2c;color:#fff;outline:none}' +
    '#tree-list{position:absolute;inset:0;z-index:14;overflow:auto;background:#f8f5ee;padding:64px 20px 32px}' +
    '#tree-list[hidden]{display:none}' +
    '#tree-list h2{font:700 22px/1.2 "Playfair Display",Georgia,serif;color:#2a1a2c;margin:0 0 4px}' +
    '#tree-list .tl-sub{font:400 15px/1.5 Inter,system-ui,sans-serif;color:#4a4250;margin:0 0 14px;max-width:44rem}' +
    '#tree-list ul{list-style:none;margin:0;padding:0}' +
    '#tree-list ul ul{margin-left:10px;padding-left:12px;border-left:2px solid #e4dccf}' +
    '#tree-list li{margin:0}' +
    '#tree-list .tl-p{display:block;width:100%;text-align:left;padding:7px 8px;margin:2px 0;border:0;border-radius:8px;background:transparent;color:#2a1a2c;font:400 15px/1.4 Inter,system-ui,sans-serif;cursor:pointer}' +
    '#tree-list button.tl-p:hover,#tree-list button.tl-p:focus-visible{background:#fff;outline:2px solid #351f38;outline-offset:0}' +
    '#tree-list .tl-n{font-weight:600}' +
    '#tree-list .tl-m{display:block;font-size:15px;color:#4a4250}' +
    '#tree-list .tl-d{display:inline-block;width:9px;height:9px;border-radius:50%;margin-right:6px;vertical-align:1px}' +
    '#tree-list .tl-r{font-weight:600}' +
    '@media (max-width:600px){#tree-list ul ul{margin-left:3px;padding-left:8px}#tree-list{padding:60px 12px 28px}}#tree-list .tl-r.probable{color:#8A5A00}#tree-list .tl-r.theory{color:#5B21B6}';
  var st = document.createElement('style'); st.textContent = css; document.head.appendChild(st);

  // Branch dots use each archive's own wheel colours (BRANCHES in wheel.html), so the same file serves every archive.
  var COL = {};
  try { Object.keys(BRANCHES).forEach(function (k) { COL[k] = BRANCHES[k].color; }); } catch (e) {}
  function esc(s) { return String(s == null ? '' : s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  function rel(p) {
    var g = (typeof getGenerationLabel === 'function') ? getGenerationLabel(p.gen, p.sex) : '';
    g = g.split('•').pop().trim();
    return g.replace('Home generation', 'the home generation');
  }
  function rating(u) {
    if (!u) return '';
    if (u === 'Probable') return '<span class="tl-r probable">Probable</span>';
    if (u === 'Working Theory') return '<span class="tl-r theory">Working theory</span>';
    if (u === 'Educated Guess') return '<span class="tl-r theory">Educated guess</span>';
    return '<span class="tl-r">Proven</span>';
  }
  function item(ahn) {
    var p = ANCESTORS[String(ahn)]; if (!p) return '';
    var kids = [2 * ahn, 2 * ahn + 1].filter(function (a) { return ANCESTORS[String(a)]; });
    var inner;
    if (p.private) {
      inner = '<span class="tl-p"><span class="tl-n">Private (living person)</span><span class="tl-m">' + esc(rel(p)) + '</span></span>';
    } else {
      var meta = [rel(p), p.lifespan, p.branch && p.branch !== 'All' ? p.branch + ' branch' : '', p.birthPlace ? 'born ' + p.birthPlace : ''].filter(Boolean);
      inner = '<button type="button" class="tl-p" data-ahn="' + ahn + '">' +
        (COL[p.branch] ? '<span class="tl-d" style="background:' + COL[p.branch] + '" aria-hidden="true"></span>' : '') +
        '<span class="tl-n">' + esc(p.name) + '</span>' +
        '<span class="tl-m">' + esc(meta.join(' · ')) + (p.uncertainty ? ' · ' + rating(p.uncertainty) : '') + '</span></button>';
    }
    return '<li>' + inner + (kids.length ? '<ul aria-label="Parents of ' + esc(p.private ? 'this person' : p.name) + '">' + kids.map(item).join('') + '</ul>' : '') + '</li>';
  }

  function build() {
    var host = document.getElementById('chart-container'); if (!host) return;
    var main = host.closest('main');
    var n = Object.keys(ANCESTORS).filter(function (k) { return !ANCESTORS[k].private; }).length;
    var sec = document.createElement('section');
    sec.id = 'tree-list'; sec.hidden = true; sec.tabIndex = -1; sec.setAttribute('aria-labelledby', 'tl-h');
    sec.innerHTML = '<h2 id="tl-h">Family tree as a list</h2>' +
      '<p class="tl-sub">' + n + ' people, starting from the home generation. Under each person are their parents. Choose a name to open their page.</p>' +
      '<ul>' + item(1) + '</ul>';
    host.appendChild(sec);

    var tog = document.createElement('button');
    tog.type = 'button'; tog.className = 'tl-toggle'; tog.setAttribute('aria-controls', 'tree-list'); tog.setAttribute('aria-expanded', 'false');
    host.appendChild(tog);

    var skip = document.createElement('a');
    skip.className = 'tl-skip'; skip.href = '#tree-list'; skip.textContent = 'Family tree as a list';
    document.body.insertBefore(skip, document.body.firstChild);

    var svg = document.getElementById('fan-svg');
    if (svg) svg.setAttribute('aria-describedby', 'tl-h');

    function setUrl(on) {
      var u = new URL(location.href);
      if (on) u.searchParams.set('view', 'list'); else u.searchParams.delete('view');
      history.replaceState(history.state, '', u.pathname + u.search + u.hash);
    }
    function show(on, focus) {
      sec.hidden = !on;
      tog.setAttribute('aria-expanded', String(on));
      tog.textContent = on ? 'Show the drawing' : 'Show as a list';
      setUrl(on);
      if (on && focus) sec.focus();
    }
    tog.addEventListener('click', function () { show(sec.hidden, true); });
    skip.addEventListener('click', function (e) { e.preventDefault(); show(true, true); });
    sec.addEventListener('click', function (e) {
      var b = e.target.closest('button.tl-p'); if (!b) return;
      var a = +b.getAttribute('data-ahn');
      if (typeof isOnWheel === 'function' && isOnWheel(a)) selectAncestor(a, true); else centreWheelOn(a);
    });
    show(new URLSearchParams(location.search).get('view') === 'list', false);
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', build); else build();
})();

/* One family moment (Council, 30 Dec 2026, item 10; Halley's Discoveries page). Identical in georgeson-hiam and
   harris-ledford-archive. The moments are in moments-data.js: {id, b: branches, who: people, t: the line, go: button words,
   u: address or book: story number, img, alt}. One line, one way further, Previous and Next always in the same place.
   Nothing moves by itself. The address keeps the moment (?find=id), so Back, a reload or a shared link shows it again. */
(function () {
  'use strict';
  var KEY = 'ff-moment:' + location.pathname, list = [], i = 0, box = null, line, btn, pic, prev, next, back = false;
  function esc(t) { return String(t == null ? '' : t).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;'); }
  function param() { return new URLSearchParams(location.search).get('find'); }
  function href(m) { return m.u || 'discoveries.html?view=stories&book=' + m.book; }
  function css() {
    var s = document.createElement('style'); s.id = 'fm-css';
    s.textContent = '#fr-sur.fm{display:block;padding:14px 20px 18px;border-radius:20px;background:#2e1b32;color:#fffbef;overflow:visible}#fr-sur.fm[hidden]{display:none!important}#fr-sur.fm:after{display:none}' +
      '#fr-sur.fm .fm-head{display:flex;align-items:center;gap:8px 12px;min-height:44px}#fr-sur.fm h2{flex:1 1 auto;margin:0;font:700 15px/1.3 system-ui,sans-serif;letter-spacing:.09em;text-transform:uppercase;color:#ffda8a}#fr-sur.fm h2:after{display:none}' +
      '#fr-sur.fm .fm-nav{display:flex;flex:none;gap:8px}#fr-sur.fm .fm-nav button{min-width:44px;min-height:44px;padding:0 14px;border:1.5px solid #efcb72;border-radius:10px;background:transparent;color:#ffe0a4;font:600 16px/1.2 system-ui,sans-serif;cursor:pointer}' +
      '#fr-sur.fm .fm-nav button:hover,#fr-sur.fm .fm-go:hover{background:#4a2f4e}#fr-sur.fm .fm-nav button:disabled{opacity:.45;cursor:default}' +
      '#fr-sur.fm .fm-row{display:grid;grid-template-columns:minmax(0,1fr);gap:14px clamp(16px,2.4vw,30px);align-items:stretch;margin-top:8px}#fr-sur.fm .fm-row.pic{grid-template-columns:clamp(150px,24%,250px) minmax(0,1fr)}' +
      '#fr-sur.fm .fm-pic{margin:0;height:190px;border-radius:10px;background:#1f1222;overflow:hidden}#fr-sur.fm .fm-pic[hidden]{display:none}#fr-sur.fm .fm-pic img{display:block;width:100%;height:100%;object-fit:contain}' +
      '#fr-sur.fm .fm-copy{display:flex;flex-direction:column;align-items:flex-start;justify-content:space-between;gap:14px;min-width:0}#fr-sur.fm .fm-t{margin:0;max-width:44em;font:400 clamp(20px,1.7vw,25px)/1.38 Georgia,serif;color:inherit;overflow-wrap:anywhere}' +
      '#fr-sur.fm .fm-go{display:inline-flex;align-items:center;justify-content:center;min-height:48px;padding:6px 18px;border:1.5px solid #efcb72;border-radius:10px;color:#ffe0a4;font:600 16px/1.25 system-ui,sans-serif;text-decoration:none}' +
      '#fr-sur.fm :focus-visible{outline:3px solid #ffe0a4;outline-offset:3px}' +
      '@media(max-width:680px){#fr-sur.fm{padding:12px 14px 16px}#fr-sur.fm .fm-row.pic{grid-template-columns:96px minmax(0,1fr)}#fr-sur.fm .fm-copy{display:contents}#fr-sur.fm .fm-row{grid-template-rows:1fr auto}#fr-sur.fm .fm-pic{height:124px}#fr-sur.fm .fm-go{grid-column:1/-1;width:100%;box-sizing:border-box}}' +
      '@media(max-width:359px){#fr-sur.fm .fm-row.pic{grid-template-columns:minmax(0,1fr)}#fr-sur.fm .fm-pic{display:none}}' +
      '@media(max-width:480px){#fr-sur.fm .fm-head{flex-wrap:wrap}#fr-sur.fm h2{flex-basis:100%}#fr-sur.fm .fm-nav{width:100%}#fr-sur.fm .fm-nav button{flex:1}}';
    document.head.appendChild(s);
  }
  function build() {
    box = document.getElementById('fr-sur'); if (!box) return false;
    css(); box.className = 'fm'; box.setAttribute('aria-labelledby', 'fm-h');
    box.innerHTML = '<div class="fm-head"><h2 id="fm-h">Meet someone in the family</h2><div class="fm-nav" role="group" aria-label="Family finds"><button type="button" id="fm-prev" aria-label="Previous find">Previous</button><button type="button" id="fm-next" aria-label="Next find">Next</button></div></div>' +
      '<div class="fm-row" id="fm-row"><figure class="fm-pic" id="fm-pic"><img alt="" decoding="async"></figure><div class="fm-copy"><p class="fm-t" id="fm-t" aria-live="polite"></p><a class="fm-go" id="fm-go"></a></div></div>';
    line = document.getElementById('fm-t'); btn = document.getElementById('fm-go'); pic = document.getElementById('fm-pic');
    prev = document.getElementById('fm-prev'); next = document.getElementById('fm-next');
    var main = box.closest('main'), top = main && main.querySelector('.fr-top'); if (top) top.before(box);
    prev.onclick = function () { step(-1); }; next.onclick = function () { step(1); };
    btn.addEventListener('click', function () { keep(true); });
    var t = 0; window.addEventListener('resize', function () { clearTimeout(t); t = setTimeout(reserve, 150); });
    if (window.MutationObserver) new MutationObserver(function () { clearTimeout(t); t = setTimeout(reserve, 150); }).observe(document.documentElement, { attributes: true, attributeFilter: ['class', 'style'] });
    try { back = sessionStorage.getItem(KEY + ':open') === '1'; sessionStorage.removeItem(KEY + ':open'); } catch (e) {}
    window.addEventListener('pageshow', function (e) { if (e.persisted) { try { sessionStorage.removeItem(KEY + ':open'); } catch (x) {} btn.focus({ preventScroll: true }); } });
    return true;
  }
  function draw(m) {
    line.textContent = m.t; btn.textContent = m.go; btn.setAttribute('href', href(m));
    var im = pic.querySelector('img'); pic.hidden = !m.img; document.getElementById('fm-row').classList.toggle('pic', !!m.img);
    if (m.img) { if (im.getAttribute('src') !== m.img) im.src = m.img; im.alt = m.alt || ''; } else { im.removeAttribute('src'); im.alt = ''; }
  }
  /* the card keeps the height of its longest line, so nothing below moves and the buttons stay put */
  function reserve() {
    if (!box || box.hidden || !box.offsetParent || !list.length) return;
    var row = document.getElementById('fm-row'), copy = box.querySelector('.fm-copy'), h = 0, cur = list[i], live = line.getAttribute('aria-live');
    line.setAttribute('aria-live', 'off'); row.style.minHeight = '';
    list.forEach(function (m) { line.textContent = m.t; btn.textContent = m.go; pic.hidden = !m.img; row.classList.toggle('pic', !!m.img); h = Math.max(h, Math.ceil(row.offsetHeight)); });
    row.style.minHeight = h + 'px'; draw(cur); line.setAttribute('aria-live', live);
  }
  function keep(open) {
    var m = list[i]; if (!m) return;
    try { localStorage.setItem(KEY, m.id); if (open) sessionStorage.setItem(KEY + ':open', '1'); } catch (e) {}
    var q = new URLSearchParams(location.search); q.set('find', m.id);
    try { history.replaceState(history.state, '', location.pathname + '?' + q + location.hash); } catch (e) {}
  }
  function step(d) { i = (i + d + list.length) % list.length; draw(list[i]); keep(false); }
  window.FFMoments = {
    /* o: the page's own rules for who may be shown: seen(story), has(branch), matches(people, branch), lines, people */
    show: function (o) {
      if (!box && !build()) return;
      var S = window.DISCOVERY_STORIES || [], had = list[i] && list[i].id, ids = {};
      (o.people || []).forEach(function (p) { ids[p.id] = 1; });
      list = (window.FF_MOMENTS || []).filter(function (m) {
        if (m.book != null && (!S[m.book] || !o.seen(S[m.book]))) return false;
        if (!m.b.every(o.has)) return false;
        if (m.who.length && !o.matches(m.who, m.b[0])) return false;
        return !(o.lines && o.lines.length) || m.who.some(function (id) { return ids[id]; });
      });
      box.hidden = !list.length; if (!list.length) return;
      var at = function (id) { for (var k = 0; k < list.length; k++) if (list[k].id === id) return k; return -1; }, k = at(had || param());
      if (k < 0 && !had) { var last = null; try { last = localStorage.getItem(KEY); } catch (e) {} k = at(last); if (k >= 0) k = (k + 1) % list.length; }   // a new visit starts at the next one
      i = Math.max(0, k); prev.disabled = next.disabled = list.length < 2;
      draw(list[i]); reserve();
      if (back) { back = false; btn.focus({ preventScroll: true }); }
    }
  };
})();

/* Tag people in a photo, inside the Finds picture viewer (Halley, 14 Dec 2026).
   The same file is in georgeson-hiam, harris-ledford-archive and mustermann-vandersample (source: tools/photo_tags/photo-tags.js;
   installed by tools/photo_tags_14dec.py, which also writes photo-tags-data.js). Change all three together.

   "Tag" sits beside Zoom on every family photograph. Tap a person, a box opens beside them, and as you type, people from
   the family tree are suggested. Names go to the keepers as suggestions (the same review list and FF references as
   Family Mysteries). Nothing shows on the site until a keeper approves a name; then tools/photo_tags_14dec.py adds the
   photo to that person's pictures. Being in a photo adds a picture only, never an event in their life.

   Privacy: suggestions come only from the people this archive already shows (DISCOVERY_PEOPLE, which leaves out anyone
   who may be living), narrowed to the shared branches on a ?share= link. Typed names are sent to the keepers and shown
   only to the person who typed them, on this device, until sent. */
(function () {
  var T = window.FF_TAGS, V = document.getElementById('viewer'), IMG = document.getElementById('v-img');
  if (!T || !V || !IMG || !window.FF_ALBUM) return;
  var ENDPOINT = T.ep, EMAIL = 'ribbit@fourfrogs.family';
  function $(s, r) { return (r || document).querySelector(s); }
  function $$(s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); }
  function esc(s) { return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]; }); }
  function norm(t) { return String(t).toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g, '').replace(/["“”]/g, ''); }
  function fileOf(src) { try { src = decodeURIComponent(src); } catch (e) {} return src.split('?')[0].split('#')[0]; }
  function bare(f) { return String(f || '').replace(/^\.\//, ''); }
  var share = (new URLSearchParams(location.search).get('share') || '').split(',').filter(Boolean);
  // People a visitor may pick: the archive's public list, only the shared branches on a share link.
  var PEOPLE = (T.P || []).filter(function (p) { return !share.length || share.indexOf(p[3]) >= 0; });
  var BYID = {}; PEOPLE.forEach(function (p) { BYID[p[0]] = p; });

  /* ---------- styles (one block, so the three archives stay identical) ---------- */
  var st = document.createElement('style');
  st.textContent = [
    '#viewer .vbox{position:relative}',
    '#viewer.pt-has #v-name-btn{display:none!important}',
    '#viewer .vbar .zoom-btn{min-height:44px}',
    '#v-tag-btn[aria-pressed="true"]{background:#2a1a2c;color:#fff}',
    '.pt-layer{position:absolute;z-index:3;cursor:crosshair;touch-action:manipulation}',
    '.pt-layer .pt-face,.pt-layer .pt-dot{position:absolute;transform:translate(-50%,-50%);min-width:30px;height:30px;padding:0 6px;border-radius:999px;font:700 14px/26px Inter,system-ui,sans-serif;text-align:center;box-shadow:0 1px 4px rgba(0,0,0,.5)}',
    '.pt-layer .pt-face{width:34px;height:34px;padding:0;border:2px solid #fff;background:transparent;color:transparent;cursor:pointer;box-shadow:0 0 0 1px rgba(0,0,0,.55),inset 0 0 0 1px rgba(0,0,0,.4)}',
    '.pt-layer .pt-face i{position:absolute;left:50%;bottom:-13px;transform:translateX(-50%);min-width:20px;height:20px;padding:0 4px;border-radius:999px;background:#2a1a2c;color:#fff;font:700 12px/20px Inter,system-ui,sans-serif;font-style:normal;box-sizing:border-box}',
    '.pt-layer .pt-face::before{content:"";position:absolute;inset:-8px;border-radius:999px}',   /* a 46 px target around a 30 px mark */
    '.pt-layer .pt-face:focus-visible{outline:3px solid #F2C14E;outline-offset:2px}',
    '.pt-layer .pt-face.taken{border-color:#F2C14E}.pt-layer .pt-face.taken i{background:#F2C14E;color:#2a1a2c}',
    '.pt-layer .pt-dot{border:2px solid #2a1a2c;background:#F2C14E;color:#2a1a2c;pointer-events:none}',
    '.pt-layer .pt-dot.new{background:#fff;border-style:dashed}',
    '.pt-layer .pt-ok{position:absolute;transform:translate(-50%,8px);max-width:40%;padding:3px 8px;border-radius:6px;background:rgba(255,255,255,.94);color:#2a1a2c;font:600 12px/1.3 Inter,system-ui,sans-serif;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;pointer-events:none;box-shadow:0 1px 4px rgba(0,0,0,.4)}',
    '.pt-layer .pt-ok::before{content:"";position:absolute;left:50%;top:-14px;width:10px;height:10px;margin-left:-5px;border-radius:999px;background:#fff;border:2px solid #2a1a2c}',
    '#viewer.pt-on .vbox{height:92vh}#viewer.pt-on .zoom-box{flex:1 1 0;min-height:200px}#viewer.pt-on #v-img:not(.is-zoomed){max-height:100%}',
    '#pt-panel{flex:none;max-height:32vh;overflow:auto;padding:12px 20px 14px;background:#fff;border-top:1px solid #e4dccf;font:400 14px/1.5 Inter,system-ui,sans-serif;color:#2a1a2c}',
    '#pt-panel h4{margin:0 0 6px;font:600 11px Inter,system-ui,sans-serif;letter-spacing:.1em;text-transform:uppercase;color:#4a4250}',
    '#pt-panel p{margin:0 0 8px}',
    '#pt-panel .pt-row{display:flex;flex-wrap:wrap;align-items:center;gap:6px 8px;margin:0 0 8px}',
    '#pt-panel .pt-row .pt-lbl{font-weight:600;margin-right:2px}',
    '#pt-panel .pt-b,#pt-pop .pt-b{min-height:44px;min-width:44px;padding:0 14px;border-radius:999px;border:1px solid #2a1a2c;background:#fff;color:#2a1a2c;font:600 14px/1 Inter,system-ui,sans-serif;cursor:pointer}',
    '#pt-panel .pt-b[aria-pressed="true"]{background:#2a1a2c;color:#fff}',
    '#pt-panel .pt-b.go,#pt-pop .pt-b.go{background:#2a1a2c;color:#fff}',
    '#pt-panel .pt-b:disabled{opacity:.6;cursor:default}',
    '#pt-panel :is(.pt-b,a,input,select):focus-visible,#pt-pop :is(.pt-b,input,select):focus-visible{outline:3px solid #8C2F39;outline-offset:2px}',
    '#pt-panel ol.pt-names{margin:0 0 10px;padding:0;list-style:none;display:grid;gap:6px}',
    '#pt-panel ol.pt-names li{display:flex;align-items:center;gap:10px;padding:4px 4px 4px 10px;border-left:3px solid #F2C14E;background:#FBF8F2;border-radius:4px}',
    '#pt-panel .pt-n{flex:none;width:26px;height:26px;border-radius:999px;background:#F2C14E;font:700 13px/26px Inter,sans-serif;text-align:center}',
    '#pt-panel .pt-t{flex:1;min-width:0}',
    '#pt-panel .pt-g{display:block;font-size:12px;color:#5b5360}',
    '#pt-panel .pt-row a{display:inline-flex;align-items:center;min-height:44px;padding:0 4px;color:#2a1a2c;font-weight:600;text-decoration:underline;text-underline-offset:.3em}',
    '#pt-panel .pt-ok-list a{font-weight:600;text-decoration:underline;text-underline-offset:.3em}',
    '#pt-panel label.pt-f{display:block;margin:0 0 8px;font-weight:600}',
    '#pt-panel label.pt-f input,#pt-panel label.pt-f select{display:block;width:100%;max-width:420px;min-height:44px;margin-top:3px;padding:0 10px;border:1px solid #8a8090;border-radius:8px;font:400 15px Inter,system-ui,sans-serif;color:#2a1a2c;background:#fff}',
    '#pt-panel .pt-opt{font-weight:400;color:#5b5360}',
    '#pt-panel label.pt-chk{display:flex;align-items:center;gap:10px;min-height:44px;margin:0 0 6px;font-weight:600;cursor:pointer}',
    '#pt-panel label.pt-chk input{width:28px;height:28px;margin:0}',
    '#pt-panel .pt-err{color:#8C2F39;font-weight:600}',
    '#pt-panel .pt-hp{position:absolute;left:-9999px;width:1px;height:1px;overflow:hidden}',
    '#pt-panel .pt-done{padding:8px 12px;border-left:3px solid #2E5E4E;background:#F3F7F4;border-radius:4px}',
    '#pt-pop{position:absolute;z-index:20;width:300px;max-width:calc(100% - 16px);padding:12px;border-radius:12px;background:#fff;border:1px solid #2a1a2c;box-shadow:0 10px 28px rgba(0,0,0,.45);font:400 14px/1.4 Inter,system-ui,sans-serif;color:#2a1a2c}',
    '#pt-pop label{display:block;margin:0 0 4px;font-weight:700}',
    '#pt-pop input[type=text],#pt-pop select{display:block;width:100%;min-height:44px;padding:0 10px;border:1px solid #8a8090;border-radius:8px;font:400 16px Inter,system-ui,sans-serif;color:#2a1a2c;background:#fff;box-sizing:border-box}',
    '#pt-pop ul{margin:4px 0 0;padding:0;list-style:none;max-height:220px;overflow:auto;border:1px solid #e4dccf;border-radius:8px}',
    '#pt-pop li{display:flex;align-items:center;gap:6px;min-height:44px;padding:4px 10px;cursor:pointer;border-bottom:1px solid #f0ebe2}',
    '#pt-pop li:last-child{border-bottom:0}',
    '#pt-pop li[aria-selected="true"],#pt-pop li:hover{background:#2a1a2c;color:#fff}',
    '#pt-pop li .pt-y{font-size:12px;opacity:.8}',
    '#pt-pop li.typed{font-style:italic}',
    '#pt-pop li[aria-disabled="true"]{opacity:.55;cursor:default;background:none;color:inherit}',
    '#pt-pop .pt-where{margin-top:8px}',
    '#pt-pop label.pt-chk{display:flex;align-items:center;gap:10px;min-height:44px;margin:4px 0 0;font-weight:600;cursor:pointer}',
    '#pt-pop label.pt-chk input{width:28px;height:28px;margin:0}',
    '#pt-pop .pt-acts{display:flex;gap:8px;justify-content:flex-end;margin-top:8px}',
    '.pt-sr{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0);white-space:nowrap}',
    'html.ff-big #pt-panel,html.ff-big #pt-pop{font-size:17px}',
    'html.ff-big #pt-pop{width:340px}',
    'html.ff-big #pt-panel .pt-b,html.ff-big #pt-pop .pt-b{font-size:16px;min-height:48px}',
    'html.ff-big .pt-layer .pt-ok{font-size:14px}',
    '@media (max-width:640px){#viewer.pt-has .vbar .zoom-btn{padding-left:10px;padding-right:10px}#viewer.pt-on #v-caption{display:none}#viewer.pt-on .vbox{height:100dvh}#pt-panel{padding:10px 14px 12px;max-height:36dvh}.pt-layer .pt-face{min-width:0;width:26px;height:26px}#pt-pop{position:fixed;left:8px!important;right:8px;top:auto!important;bottom:8px;width:auto;max-width:none}html.ff-big #pt-pop{width:auto}}',
    '@media (prefers-reduced-motion:no-preference){#pt-pop{animation:ptIn .12s ease-out}@keyframes ptIn{from{opacity:0;transform:translateY(4px)}to{opacity:1;transform:none}}}'
  ].join('');
  document.head.appendChild(st);

  /* ---------- the current photo ---------- */
  var ALBUM = {}; window.FF_ALBUM.forEach(function (x) { ALBUM[bare(x.f)] = x; });
  function current() {
    if (V.hidden) return null;
    var f = fileOf(IMG.getAttribute('src') || ''), hit = ALBUM[bare(f)];
    if (!hit) { var b = f.split('/').pop(), by = Object.keys(ALBUM).filter(function (k) { return k.split('/').pop() === b; }); if (by.length === 1) hit = ALBUM[by[0]]; }
    if (!hit) return null;
    if (share.length && !hit.bs.some(function (b) { return share.indexOf(b) >= 0; })) return null;
    return hit;
  }
  var cur = null, on = false, spot = null, drafts = {};   // drafts: { file: [ {id,name,yrs,x,y,n,where,unsure} ] }
  var DKEY = 'ff-tag-drafts:' + location.pathname;
  try { drafts = JSON.parse(sessionStorage.getItem(DKEY) || '{}') || {}; } catch (e) { drafts = {}; }
  function saveDrafts() { try { sessionStorage.setItem(DKEY, JSON.stringify(drafts)); } catch (e) {} }
  function mine() { return cur ? (drafts[bare(cur.f)] = drafts[bare(cur.f)] || []) : []; }
  function faces() { return cur ? (T.faces || {})[bare(cur.f)] || [] : []; }
  function approved() { return cur ? ((T.ok || {})[bare(cur.f)] || []).filter(function (a) { return BYID[a[0]]; }) : []; }
  function stem(f) { return bare(f).split('/').pop().replace(/\.[a-z]+$/i, '').replace(/^img-/, ''); }

  /* ---------- the Tag button, just before Zoom ---------- */
  var btn = document.createElement('button');
  btn.type = 'button'; btn.id = 'v-tag-btn'; btn.className = 'zoom-btn'; btn.setAttribute('aria-pressed', 'false'); btn.hidden = true;
  btn.innerHTML = '<svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M20.6 13.4 13.4 20.6a2 2 0 0 1-2.8 0L3 13V3h10l7.6 7.6a2 2 0 0 1 0 2.8z"/><circle cx="7.5" cy="7.5" r="1.5"/></svg><span> Tag</span>';
  btn.setAttribute('aria-label', 'Tag people in this photo');
  var zoomBtn = document.getElementById('v-zoom-btn');
  function placeBtn() { if (btn.nextSibling !== zoomBtn) zoomBtn.parentNode.insertBefore(btn, zoomBtn); }
  placeBtn();
  btn.addEventListener('click', function () { setOn(!on); });

  var layer = document.createElement('div'); layer.className = 'pt-layer'; layer.hidden = true;
  IMG.parentNode.appendChild(layer);
  var panel = document.createElement('div'); panel.id = 'pt-panel'; panel.hidden = true; panel.setAttribute('role', 'region'); panel.setAttribute('aria-label', 'Tag people in this photo');
  var tx = document.getElementById('v-tx'); tx.parentNode.insertBefore(panel, tx.nextSibling);
  var live = document.createElement('p'); live.className = 'pt-sr'; live.setAttribute('aria-live', 'polite'); V.querySelector('.vbox').appendChild(live);
  function say(t) { live.textContent = ''; setTimeout(function () { live.textContent = t; }, 30); }

  function sync() {
    placeBtn();
    var was = cur && bare(cur.f); cur = current();
    btn.hidden = !cur; V.classList.toggle('pt-has', !!cur);
    if (!cur || (was && was !== bare(cur.f))) setOn(false, true);
    if (on) { fitLayer(); draw(); }
  }
  function setOn(v, quiet) {
    on = !!v && !!cur; btn.setAttribute('aria-pressed', String(on)); V.classList.toggle('pt-on', on);
    closePop(true);
    layer.hidden = !on; panel.hidden = !on;
    if (on) {
      $$('#v-read-btn,#v-src-btn,#v-ppl-btn,#v-hh-btn').forEach(function (b) { if (b.getAttribute('aria-expanded') === 'true') b.click(); });
      fitLayer(); draw(); drawPanel();
      if (!quiet) say('Tagging is on. Tap a person in the photo, or choose a face by number below.');
    } else { panel.innerHTML = ''; layer.innerHTML = ''; }
  }
  // Opening Read, Source or People while tagging closes tagging (one panel at a time).
  ['v-read-btn', 'v-src-btn', 'v-ppl-btn'].forEach(function (id) { var b = document.getElementById(id); if (b) b.addEventListener('click', function () { if (on) setOn(false, true); }, true); });
  document.addEventListener('click', function (e) { if (on && e.target.closest && e.target.closest('#v-hh-btn')) setOn(false, true); }, true);

  function fitLayer() {
    if (!on) return;
    layer.style.left = IMG.offsetLeft + 'px'; layer.style.top = IMG.offsetTop + 'px';
    layer.style.width = IMG.offsetWidth + 'px'; layer.style.height = IMG.offsetHeight + 'px';
  }
  IMG.addEventListener('load', function () { fitLayer(); });
  if (window.ResizeObserver) { var ro = new ResizeObserver(fitLayer); ro.observe(IMG); ro.observe(IMG.parentNode); }
  window.addEventListener('resize', fitLayer);
  new MutationObserver(sync).observe(IMG, { attributes: true, attributeFilter: ['src', 'class'] });
  new MutationObserver(function () { if (V.hidden) { setOn(false, true); cur = null; } else sync(); }).observe(V, { attributes: true, attributeFilter: ['hidden'] });

  /* ---------- marks on the photo ---------- */
  function taken(n) { return mine().some(function (t) { return t.n === n; }); }
  function draw() {
    if (!on || !cur) return;
    var F = faces(), h = '';
    approved().forEach(function (a) { if (a[1] != null) h += '<span class="pt-ok" style="left:' + a[1] + '%;top:' + a[2] + '%" aria-hidden="true">' + esc(BYID[a[0]][1]) + '</span>'; });
    F.forEach(function (fc, i) {
      h += '<button type="button" class="pt-face' + (taken(i + 1) ? ' taken' : '') + '" data-n="' + (i + 1) + '" style="left:' + fc.x + '%;top:' + fc.y + '%" aria-label="Person ' + (i + 1) + (fc.w ? ', ' + esc(fc.w) : '') + '"><i aria-hidden="true">' + (i + 1) + '</i></button>';
    });
    mine().forEach(function (t, i) { if (t.x != null && !t.n) h += '<span class="pt-dot" style="left:' + t.x + '%;top:' + t.y + '%" aria-hidden="true">' + (i + 1) + '</span>'; });
    if (spot && !spot.n && spot.x != null) h += '<span class="pt-dot new" style="left:' + spot.x + '%;top:' + spot.y + '%" aria-hidden="true">' + (mine().length + 1) + '</span>';
    layer.innerHTML = h; fitLayer(); requestAnimationFrame(fitLayer);
  }
  layer.addEventListener('click', function (e) {
    e.stopPropagation();
    var fb = e.target.closest('.pt-face');
    if (fb) { var n = +fb.getAttribute('data-n'), fc = faces()[n - 1]; openPop({ x: fc.x, y: fc.y, n: n }, fb); return; }
    var r = layer.getBoundingClientRect();
    openPop({ x: Math.round(Math.max(0, Math.min(100, (e.clientX - r.left) / r.width * 100)) * 10) / 10, y: Math.round(Math.max(0, Math.min(100, (e.clientY - r.top) / r.height * 100)) * 10) / 10 }, null);
  });

  /* ---------- the box that pops up beside a person ---------- */
  var pop = null, back = null, hit = [], act = -1;
  function closePop(quiet) {
    if (!pop) return; pop.remove(); pop = null; spot = null; draw();
    if (!quiet && back && back.isConnected) back.focus();
  }
  function openPop(s, from) {
    closePop(true); spot = s; back = from || $('.pt-add', panel) || btn; draw();
    var id = 'pt-who', noSpot = s.x == null;
    pop = document.createElement('div'); pop.id = 'pt-pop'; pop.setAttribute('role', 'dialog'); pop.setAttribute('aria-label', 'Who is this?');
    pop.innerHTML = '<label for="' + id + '">' + (s.n ? 'Who is person ' + s.n + '?' : 'Who is this?') + '</label>' +
      '<input id="' + id + '" type="text" role="combobox" aria-autocomplete="list" aria-expanded="false" aria-controls="pt-list" autocomplete="off" spellcheck="false" placeholder="Start typing a name" />' +
      '<ul id="pt-list" role="listbox" aria-label="People on the family tree" hidden></ul>' +
      (noSpot ? '<label class="pt-where">Where are they in the photo? <select id="pt-where"><option value="">Not saying</option>' +
        ['Front, left', 'Front, middle', 'Front, right', 'Back, left', 'Back, middle', 'Back, right', 'On their own'].map(function (w) { return '<option>' + w + '</option>'; }).join('') + '</select></label>' : '') +
      '<label class="pt-chk"><input type="checkbox" id="pt-unsure" /> I\'m not sure</label>' +
      '<div class="pt-acts"><button type="button" class="pt-b pt-cancel">Cancel</button><button type="button" class="pt-b go pt-ok-b">Add name</button></div>';
    var vb = V.querySelector('.vbox'); vb.appendChild(pop);
    // beside the person: to the right of the spot if there is room, else to the left; never off the photo box
    var box = IMG.parentNode.getBoundingClientRect(), vr = vb.getBoundingClientRect();
    if (!noSpot) {
      var lr = layer.getBoundingClientRect(), px = lr.left + lr.width * s.x / 100, py = lr.top + lr.height * s.y / 100, w = pop.offsetWidth, h = pop.offsetHeight;
      var left = px + 22 + w <= box.right ? px + 22 : px - 22 - w; left = Math.max(box.left + 8, Math.min(left, box.right - w - 8));
      var top = Math.max(box.top + 8, Math.min(py - 40, box.bottom - h - 8)); if (top < vr.top + 8) top = vr.top + 8;
      pop.style.left = (left - vr.left) + 'px'; pop.style.top = (top - vr.top) + 'px';
    } else { pop.style.left = Math.max(8, (box.left - vr.left) + (box.width - pop.offsetWidth) / 2) + 'px'; pop.style.top = Math.max(8, box.bottom - vr.top - pop.offsetHeight - 8) + 'px'; }
    var inp = $('#' + id, pop), list = $('#pt-list', pop);
    function show() {
      var q = norm(inp.value.trim()); act = -1;
      var here = {}; approved().forEach(function (a) { here[a[0]] = 1; }); mine().forEach(function (t) { if (t.id) here[t.id] = 1; });
      var inPhoto = {}; (cur.pp || []).forEach(function (p) { inPhoto[p[1]] = 1; });
      hit = q.length < 2 ? [] : PEOPLE.filter(function (p) { var n = norm(p[1]); return n.split(/\s+/).some(function (w) { return w.indexOf(q) === 0; }) || n.indexOf(q) >= 0; })
        .sort(function (a, b) { var A = (cur.bs.indexOf(a[3]) >= 0 ? 0 : 1), B = (cur.bs.indexOf(b[3]) >= 0 ? 0 : 1); return A - B; }).slice(0, 7);
      var typed = inp.value.trim();
      list.innerHTML = hit.map(function (p, i) {
        var dis = here[p[0]] ? ' aria-disabled="true"' : '';
        return '<li role="option" id="pt-o' + i + '" aria-selected="false" data-i="' + i + '"' + dis + '><span>' + esc(p[1]) + '</span>' + (p[2] ? ' <span class="pt-y">' + esc(p[2]) + '</span>' : '') +
          (here[p[0]] ? ' <span class="pt-y">(already named here)</span>' : inPhoto[p[0]] ? ' <span class="pt-y">(linked to this photo)</span>' : '') + '</li>'; }).join('') +
        (q.length >= 2 ? '<li role="option" id="pt-o' + hit.length + '" aria-selected="false" data-i="-1" class="typed">Use “' + esc(typed) + '” (not on the tree)</li>' : '');
      list.hidden = q.length < 2; inp.setAttribute('aria-expanded', String(!list.hidden)); inp.removeAttribute('aria-activedescendant');
      say(q.length < 2 ? '' : hit.length ? hit.length + (hit.length === 1 ? ' person matches' : ' people match') + '. Use the arrow keys to choose.' : 'No one on the tree matches. Press Enter to use what you typed.');
    }
    function mark(i) { var o = $$('li', list); o.forEach(function (x, j) { x.setAttribute('aria-selected', String(j === i)); }); act = i; if (o[i]) { inp.setAttribute('aria-activedescendant', o[i].id); o[i].scrollIntoView({ block: 'nearest' }); } }
    function add(p) {
      if (p && p === 'skip') return;
      var t = p ? { id: p[0], name: p[1], yrs: p[2] } : { id: '', name: inp.value.trim(), yrs: '' };
      if (!t.name) { inp.focus(); return; }
      if ($('#pt-unsure', pop).checked) t.unsure = true;
      var ws = $('#pt-where', pop); if (ws && ws.value) t.where = ws.value;
      t.x = spot.x == null ? null : spot.x; t.y = spot.y == null ? null : spot.y; if (spot.n) t.n = spot.n;
      mine().push(t); saveDrafts(); spot = null;
      var k = mine().length; closePop(true); draw(); drawPanel();
      say(t.name + ' added as name ' + k + '. A keeper checks it before it shows.');
      var nx = $('.pt-add', panel); if (nx) nx.focus();
    }
    function choose() {
      if (act >= 0 && act < hit.length) { if (list.children[act].getAttribute('aria-disabled') === 'true') return; add(hit[act]); return; }
      var typed = norm(inp.value.trim()), same = hit.filter(function (p) { return norm(p[1]) === typed; });
      add(same.length === 1 ? same[0] : null);
    }
    inp.addEventListener('input', show);
    pop.addEventListener('keydown', function (e) {
      // keep the viewer's keys (arrows step pictures, Escape closes it) out of this box
      if (e.key === 'ArrowLeft' || e.key === 'ArrowRight') e.stopPropagation();
      if (e.key === 'Escape') { e.stopPropagation(); e.preventDefault(); if (!list.hidden) { list.hidden = true; inp.setAttribute('aria-expanded', 'false'); } else closePop(); return; }
      if (e.target !== inp) { if (e.key === 'Tab') trap(e); return; }
      var n = $$('li', list).length;
      if (e.key === 'ArrowDown' && n) { e.preventDefault(); mark((act + 1) % n); }
      else if (e.key === 'ArrowUp' && n) { e.preventDefault(); mark((act - 1 + n) % n); }
      else if (e.key === 'Enter') { e.preventDefault(); choose(); }
      else if (e.key === 'Tab') trap(e);
    });
    function trap(e) {   // Tab stays inside the box while it is open
      var f = $$('input,select,button', pop).filter(function (x) { return !x.disabled && x.offsetParent !== null; }); if (!f.length) return;
      if (e.shiftKey && document.activeElement === f[0]) { e.preventDefault(); f[f.length - 1].focus(); }
      else if (!e.shiftKey && document.activeElement === f[f.length - 1]) { e.preventDefault(); f[0].focus(); }
    }
    list.addEventListener('mousedown', function (e) { e.preventDefault(); });
    list.addEventListener('click', function (e) { var li = e.target.closest('li'); if (!li || li.getAttribute('aria-disabled') === 'true') return; var i = +li.getAttribute('data-i'); add(i >= 0 ? hit[i] : null); });
    $('.pt-cancel', pop).addEventListener('click', function () { closePop(); });
    $('.pt-ok-b', pop).addEventListener('click', function () { if (!inp.value.trim()) { inp.focus(); return; } choose(); });
    pop.addEventListener('click', function (e) { e.stopPropagation(); });
    inp.focus();
    say(s.n ? 'Person ' + s.n + ' chosen. Type their name.' : noSpot ? 'Type a name.' : 'Spot marked. Type their name.');
  }
  // a tap anywhere else in the viewer closes the box (not the viewer)
  V.addEventListener('click', function (e) { if (pop && !pop.contains(e.target) && !layer.contains(e.target)) closePop(true); }, true);

  /* ---------- the panel under the photo ---------- */
  var ready = null, form = { name: '', contact: '', how: '', helper: false, forWho: '' };
  function probe() {
    if (ready !== null) return; ready = false;
    try { fetch(ENDPOINT, { method: 'GET' }).then(function (r) { return r.json(); }).then(function (j) { ready = !!(j && j.ok && +j.version >= 6); if (on) syncGo(); })
      .catch(function () { ready = false; if (on) syncGo(); }); } catch (e) { ready = false; }
  }
  function syncGo() { var g = $('.pt-send', panel); if (g && !g.disabled) g.textContent = (ready ? 'Send ' : 'Email ') + (mine().length === 1 ? 'this name' : 'these ' + mine().length + ' names') + ' to the keepers'; }
  var HOW = ['I\'m in this photo', 'I knew them', 'Family told me', 'Written on the photo', 'My best guess'];
  function drawPanel() {
    if (!on || !cur) return;
    probe();
    var F = faces(), M = mine(), A = approved(), qid = (T.q || {})[bare(cur.f)], rc = receiptFor();
    var h = '<h4>Tag people</h4><p>' + (F.length ? 'Tap a face or a person in the photo, then type their name.' : 'Tap a person in the photo, then type their name.') + '</p>';
    if (F.length) h += '<div class="pt-row" role="group" aria-label="Faces by number"><span class="pt-lbl" aria-hidden="true">Faces:</span>' + F.map(function (fc, i) {
      return '<button type="button" class="pt-b pt-fn" data-n="' + (i + 1) + '" aria-pressed="' + taken(i + 1) + '"><span class="pt-sr">Person </span>' + (i + 1) + (fc.w ? '<span class="pt-sr">, ' + esc(fc.w) + '</span>' : '') + '</button>'; }).join('') + '</div>';
    h += '<div class="pt-row"><button type="button" class="pt-b pt-add">Add a name without tapping</button>' +
      (qid ? '<a href="mysteries.html?open=' + encodeURIComponent(qid) + '&amp;from=finds">See this photo\'s Family Mystery</a>' : '') + '</div>';
    if (A.length) h += '<p class="pt-ok-list"><b>Already named:</b> ' + A.map(function (a) { return '<a href="wheel.html?person=' + encodeURIComponent(a[0]) + '">' + esc(BYID[a[0]][1]) + '</a>'; }).join(', ') + '</p>';
    if (M.length) {
      h += '<ol class="pt-names" aria-label="Names you have added">' + M.map(function (t, i) {
        return '<li><span class="pt-n" aria-hidden="true">' + (i + 1) + '</span><span class="pt-t">' + esc(t.name) + (t.yrs ? ' <span class="pt-g" style="display:inline">' + esc(t.yrs) + '</span>' : '') +
          '<span class="pt-g">' + (t.unsure ? 'Not sure' : t.id ? 'From the family tree' : 'Typed in') + (t.n ? ' · person ' + t.n : t.x != null ? ' · marked on the photo' : t.where ? ' · ' + esc(t.where) : '') + '</span></span>' +
          '<button type="button" class="pt-b pt-x" data-i="' + i + '">Remove<span class="pt-sr"> ' + esc(t.name) + '</span></button></li>'; }).join('') + '</ol>';
      h += '<form class="pt-form" novalidate>' +
        '<div class="pt-row" role="group" aria-label="How do you know?"><span class="pt-lbl">How do you know?</span>' + HOW.map(function (w) { return '<button type="button" class="pt-b pt-how" aria-pressed="' + (form.how === w) + '">' + esc(w) + '</button>'; }).join('') + '</div>' +
        '<label class="pt-f">Your name <span class="pt-opt">(optional)</span><input name="name" autocomplete="name" value="' + esc(form.name) + '" /></label>' +
        '<label class="pt-f">How can a keeper reach you? <span class="pt-opt">(optional)</span><input name="contact" autocomplete="email" value="' + esc(form.contact) + '" /></label>' +
        '<label class="pt-chk"><input type="checkbox" name="helper"' + (form.helper ? ' checked' : '') + ' /> I\'m sending this for someone else</label>' +
        '<label class="pt-f pt-for"' + (form.helper ? '' : ' hidden') + '>Their name <span class="pt-opt">(optional)</span><input name="forwho" value="' + esc(form.forWho) + '" /></label>' +
        '<div class="pt-hp" aria-hidden="true"><label>Website<input name="website" tabindex="-1" autocomplete="off" /></label></div>' +
        '<p class="pt-err" role="alert" hidden></p>' +
        '<div class="pt-row"><button type="submit" class="pt-b go pt-send"></button></div>' +
        '<p class="pt-g">A keeper checks every name before it shows. A name only adds this picture to that person\'s page, never an event in their life.</p></form>';
    }
    if (rc) h += '<p class="pt-g pt-rc">You sent names for this photo on ' + esc(dayText(rc.at)) + ' · reference <b>' + esc(rc.r) + '</b> <button type="button" class="pt-b pt-chkr">Check for a reply</button></p><p class="pt-st" role="status"></p>';
    panel.innerHTML = h; syncGo();
  }
  panel.addEventListener('keydown', function (e) { if (e.key === 'ArrowLeft' || e.key === 'ArrowRight') { if (/^(INPUT|SELECT|TEXTAREA)$/.test(e.target.tagName)) e.stopPropagation(); } });
  panel.addEventListener('click', function (e) {
    var b = e.target.closest('button'); if (!b) return;
    if (b.classList.contains('pt-fn')) { var n = +b.getAttribute('data-n'), fc = faces()[n - 1]; openPop({ x: fc.x, y: fc.y, n: n }, b); return; }
    if (b.classList.contains('pt-add')) { openPop({ x: null, y: null }, b); return; }
    if (b.classList.contains('pt-x')) { var t = mine().splice(+b.getAttribute('data-i'), 1)[0]; saveDrafts(); draw(); drawPanel(); say(t.name + ' removed.'); var a = $('.pt-add', panel); if (a) a.focus(); return; }
    if (b.classList.contains('pt-how')) { form.how = form.how === b.textContent ? '' : b.textContent; $$('.pt-how', panel).forEach(function (x) { x.setAttribute('aria-pressed', String(form.how === x.textContent)); }); return; }
    if (b.classList.contains('pt-chkr')) { checkReply(b); return; }
  });
  panel.addEventListener('input', function (e) {
    var el = e.target; if (el.name === 'name') form.name = el.value; else if (el.name === 'contact') form.contact = el.value; else if (el.name === 'forwho') form.forWho = el.value;
  });
  panel.addEventListener('change', function (e) { if (e.target.name === 'helper') { form.helper = e.target.checked; $('.pt-for', panel).hidden = !form.helper; if (form.helper) $('.pt-for input', panel).focus(); } });
  panel.addEventListener('submit', function (e) { e.preventDefault(); send(e.target); });

  function compose() {
    var M = mine(), L = [];
    L.push('Photo tags' + (T.demo ? ' (example archive)' : '') + ': names for people in a photo. Each one stays a suggestion until a keeper approves it.');
    L.push('Photo: ' + cur.t + ' (' + bare(cur.f) + ')');
    M.forEach(function (t, i) {
      L.push('  ' + (i + 1) + '. ' + t.name + (t.id ? ' (on the tree, ' + t.id + ')' : ' (typed in, not picked from the tree)') + (t.unsure ? ', NOT SURE' : '') +
        (t.n ? ', person ' + t.n + ' in the numbered photo' : t.x != null ? ', marked ' + Math.round(t.x) + '% across and ' + Math.round(t.y) + '% down' : t.where ? ', ' + t.where : ', no spot marked'));
    });
    if (form.how) L.push('How they know: ' + form.how);
    if (form.helper) L.push('Sent for someone else' + (form.forWho.trim() ? ': ' + form.forWho.trim() : '') + ' (assisted).');
    L.push('Approving a name adds this photo to that person\'s pictures only. It adds no event to their life.');
    L.push('TAGS ' + JSON.stringify(M.map(function (t) { var o = { file: bare(cur.f), name: t.name }; if (t.id) o.pid = t.id; if (t.x != null) { o.x = t.x; o.y = t.y; } if (t.n) o.face = t.n; if (t.where) o.where = t.where; if (t.unsure) o.unsure = true; return o; })));
    return L.join('\n');
  }
  function send(f) {
    var err = $('.pt-err', f); err.hidden = true;
    if (!mine().length) return;
    var note = compose(), name = form.name.trim(), contact = form.contact.trim(), page = location.href.split('#')[0];
    if (!ready) {
      location.href = 'mailto:' + EMAIL + '?subject=' + encodeURIComponent('Names for a photo: ' + cur.t) + '&body=' +
        encodeURIComponent(note + '\n\n' + (name ? 'From: ' + name + '\n' : '') + (contact ? 'Reach me at: ' + contact + '\n' : '') + 'Page: ' + page);
      return;
    }
    var go = $('.pt-send', f); go.disabled = true; go.textContent = 'Sending…';
    var body = { kind: 'feedback', note: note, name: name, contact: contact, website: f.elements['website'].value, page: page, title: document.title,
      screen: window.innerWidth + 'x' + window.innerHeight, settings: document.documentElement.classList.contains('ff-big') ? 'bigger text' : '',
      browser: (navigator.userAgent.match(/(Firefox|Edg|Chrome|Safari)\/[\d]+/) || [''])[0] };
    var file = bare(cur.f), n = mine().length;
    fetch(ENDPOINT, { method: 'POST', headers: { 'Content-Type': 'text/plain;charset=utf-8' }, body: JSON.stringify(body) })
      .then(function (r) { return r.json(); })
      .then(function (j) {
        if (!j || !j.ok) throw new Error('server');
        var rc = j.receipt && /^FF-[A-Z0-9]{4}-[A-Z0-9]{4}$/.test(j.receipt) ? j.receipt : '';
        if (rc) keepReceipt(rc, qidFor(file));
        drafts[file] = []; saveDrafts(); draw(); drawPanel();
        var done = document.createElement('div'); done.className = 'pt-done'; done.setAttribute('role', 'status'); done.tabIndex = -1;
        done.innerHTML = '<p><b>Thank you' + (name ? ', ' + esc(name) : '') + '. ' + (n === 1 ? 'Your name is' : 'Your ' + n + ' names are') + ' on the way to the keepers.</b></p>' +
          '<p>' + (n === 1 ? 'It shows' : 'They show') + ' on the photo once a keeper approves ' + (n === 1 ? 'it' : 'them') + '.' + (contact ? ' They can let you know what happens.' : '') + '</p>' +
          (rc ? '<p>Your reference: <b>' + rc + '</b>. This device keeps only the reference and the day.</p>' : '');
        panel.insertBefore(done, panel.firstChild.nextSibling); done.focus();
      })
      .catch(function () {
        go.disabled = false; go.textContent = 'Try again';
        err.innerHTML = 'That didn\'t send. Try again, or <a href="mailto:' + EMAIL + '?subject=' + encodeURIComponent('Names for a photo') + '&body=' + encodeURIComponent(note) + '">send it by email</a>.';
        err.hidden = false;
      });
  }

  /* ---------- references (same list as Family Mysteries: reference, question id and day only) ---------- */
  var RKEY = 'ff-receipts:' + location.pathname.slice(0, location.pathname.lastIndexOf('/') + 1);
  function receipts() { try { var a = JSON.parse(localStorage.getItem(RKEY) || '[]'); return Array.isArray(a) ? a : []; } catch (e) { return []; } }
  function qidFor(f) { return (T.q || {})[f] || 'tag-' + stem(f); }
  function keepReceipt(r, q) { var a = receipts().filter(function (x) { return x.r !== r; }); a.push({ r: r, q: q, at: new Date().toISOString().slice(0, 10) }); try { localStorage.setItem(RKEY, JSON.stringify(a.slice(-20))); } catch (e) {} }
  function receiptFor() { if (!cur) return null; var q = qidFor(bare(cur.f)), a = receipts().filter(function (x) { return x.q === q; }); return a.length ? a[a.length - 1] : null; }
  function dayText(iso) { var p = String(iso).split('-'); return p.length === 3 ? +p[2] + ' ' + ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December'][+p[1] - 1] : ''; }
  var STATE = { waiting: 'Waiting for a keeper to look at it.', looking: 'A keeper is looking at it.', added: 'A keeper added it to the archive.', done: 'A keeper has dealt with it.', closed: 'A keeper looked at it and left the archive as it is.' };
  function checkReply(b) {
    var rc = receiptFor(), stt = $('.pt-st', panel); if (!rc || !stt) return;
    stt.textContent = 'Checking…'; b.disabled = true;
    fetch(ENDPOINT + '?receipt=' + encodeURIComponent(rc.r), { method: 'GET' }).then(function (x) { return x.json(); }).then(function (j) {
      if (!j || !j.ok || j.found === undefined) throw new Error('server');
      if (!j.found) { stt.textContent = 'We can\'t find that reference yet. Please try again later.'; return; }
      stt.innerHTML = esc(STATE[j.state] || STATE.waiting) + (j.reply ? '<br><b>The keeper wrote:</b> ' + esc(j.reply) : '');
    }).catch(function () { stt.textContent = 'We couldn\'t check just now. Please try again later.'; }).then(function () { b.disabled = false; });
  }

  sync();
})();

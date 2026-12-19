/* Family Mysteries: shared page behaviour for every archive (13 Dec 2026).
   The same file ships in each archive; tools/mysteries/solve_page.py writes the page around it.
   Branch pills, family lines, Solve a clue, example answers that arrive one at a time (example archive only),
   and "Ask for the record": step-by-step help to write to a record office.
   14 Dec 2026 (Halley): one question open at a time, clearly marked; the address bar keeps the open question and
   branch, so Back (from the share form or anywhere) returns to it. Records and photos open in the site's picture
   viewer, with only this question's evidence. Share what you know / This doesn't look right open small forms right
   there; they send to the archive's review list (the site's submissions script, kind "feedback"). Nothing a visitor
   sends changes the tree: a keeper checks it first. Names in a photo are guesses, sent with who suggested them. */
(function () {
  var CFG = window.FF_MYST || {};
  var BR = CFG.BR || {};
  var sel = new Set();
  function $(q, el) { return (el || document).querySelector(q); }
  function $$(q, el) { return Array.prototype.slice.call((el || document).querySelectorAll(q)); }

  /* ---- Branch pills and family lines (same rules as before) ---- */
  function onLines(li) {
    if (!window.FFLines) return true;
    var d = $('details', li); if (d && location.hash && d.id === decodeURIComponent(location.hash.slice(1))) return true;
    var ids = $$('a[href*="person="]', li).map(function (a) { return (/person=(P\d+)/i.exec(a.getAttribute('href')) || [])[1]; }).filter(Boolean);
    return FFLines.keep(ids, li.dataset.b);
  }
  if (window.FFLines) FFLines.branches().forEach(function (k) { if (BR[k]) sel.add(k); });
  /* Search (14 Dec): every word typed must appear in the question, its records, captions, places or the names of the
     people linked from it. Accents and capitals don't matter. ?q= keeps the search, ?person=P123 shows only the questions
     that link to that person (the Wheel card's "Solve a mystery"). All on this page; nothing is sent. */
  function norm(t) { return String(t || '').normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase(); }
  var PEOPLE = {}; (CFG.P || []).forEach(function (x) { PEOPLE[x[0]] = x[1]; });
  function liText(li) {
    if (li._txt == null) {
      var out = [], w = document.createTreeWalker(li, NodeFilter.SHOW_TEXT, { acceptNode: function (n) { var p = n.parentNode; return p && /^(SCRIPT|TEMPLATE|STYLE)$/.test(p.nodeName) ? NodeFilter.FILTER_REJECT : NodeFilter.FILTER_ACCEPT; } });
      while (w.nextNode()) out.push(w.currentNode.nodeValue);
      var d = $('details', li); try { (JSON.parse($('.my-data', d).textContent).ev || []).forEach(function (x) { out.push(x.t || '', x.c || '', x.kd || '', (x.pp || []).map(function (q) { return q[0]; }).join(' ')); }); } catch (e) {}
      liPids(li).forEach(function (pid) { if (PEOPLE[pid]) out.push(PEOPLE[pid]); });
      li._txt = norm(out.join(' ').replace(/\s+/g, ' '));
    }
    return li._txt;
  }
  function liPids(li) { return $$('a[href*="person="]', li).map(function (a) { return ((/person=(P\d+)/i.exec(a.getAttribute('href')) || [])[1] || '').toUpperCase(); }).filter(Boolean); }
  var findQ = '', findP = '', askAll = false;
  function found(li) {
    if (findP && liPids(li).indexOf(findP) < 0) return false;
    if (!findQ) return true;
    var t = liText(li); return norm(findQ).split(/\s+/).filter(Boolean).every(function (w) { return t.indexOf(w) >= 0; });
  }
  document.addEventListener('click', function (ev) { var b = ev.target.closest && ev.target.closest('.ask-more'); if (!b) return; askAll = true; filter(); var l = $$('.ask-list > li[data-rec]:not([hidden])'); var n = l[8]; if (n) $('summary', n).focus(); });
  function filter() {
    var shown = 0, finding = !!(findQ || findP);
    $$('#my-list > li').forEach(function (li) { var on = finding ? found(li) : (!sel.size || sel.has(li.dataset.b)) && onLines(li); li.hidden = !on; if (on) shown++; });
    /* Who to ask for records follows the same filter: an office shows only while a question it serves is shown,
       and its "For:" names only those questions. */
    var open = {}; $$('#my-list > li').forEach(function (li) { var d = $('details', li); if (d && !li.hidden) open[d.id] = 1; });
    var asksShown = 0;
    $$('.ask-list > li[data-q]').forEach(function (li) {
      var f = []; try { f = JSON.parse(li.getAttribute('data-for') || '[]'); } catch (err) {}
      var vis = f.filter(function (x) { return open[x[0]]; });
      li.hidden = !vis.length; if (vis.length) asksShown++;
      var s3 = $('.s3', li); if (s3 && vis.length) s3.textContent = 'For: ' + vis.map(function (x) { return x[1]; }).join(', ');
    });
    /* Every record the archive doesn't have (19 Dec, Halley): one row each, shown for the branches picked, or for the
       person searched for. */
    var recN = 0, recCut = 8;
    $$('.ask-list > li[data-rec]').forEach(function (li) {
      var on = finding ? found(li) : (!sel.size || sel.has(li.dataset.b)) && (!window.FFLines || FFLines.keep(li.dataset.p.split(' '), li.dataset.b));
      if (on) recN++;
      /* The first few show; "Show all" brings the rest (06 F-wa-a: a long list on phones). An open row always stays. */
      var d = $('details', li);
      li.hidden = !on || (!askAll && recN > recCut && !(d && d.open)); if (on) asksShown++;
    });
    var more = $('.ask-more'); if (more) { more.hidden = askAll || recN <= recCut; more.textContent = 'Show all ' + recN + ' records'; }
    var an = $('.ask-none'); if (an) an.hidden = asksShown > 0 || !$$('.ask-list > li[data-q], .ask-list > li[data-rec]').length;
    if (typeof deckSync === 'function') setTimeout(deckSync, 0);
    var none = $('#my-none'); if (!none) return; none.hidden = shown > 0;
    if (!none.dataset.t) none.dataset.t = none.textContent;
    none.textContent = findP ? 'No open questions about ' + (PEOPLE[findP] || 'this person') + '.' : findQ ? 'No questions match \u201c' + findQ + '\u201d. Try a first name, a surname or a town.'
      : window.FFLines && FFLines.active().length ? 'No open questions about the family lines picked.' : none.dataset.t;
    /* An empty branch or line choice (often one saved from an earlier visit) offers the way back to everything. */
    if (!shown && !finding && (sel.size || (window.FFLines && FFLines.active().length))) { var ba = document.createElement('button'); ba.type = 'button'; ba.className = 'btn my-none-all'; ba.textContent = 'Show all branches'; none.appendChild(document.createTextNode(' ')); none.appendChild(ba); }
    document.body.classList.toggle('my-finding', finding);
    var qn = $('#my-q-n'); if (qn) qn.textContent = finding ? (shown === 1 ? '1 question found.' : shown + ' questions found.') : '';
  }
  document.addEventListener('click', function (e) {
    if (!e.target.closest || !e.target.closest('.my-none-all')) return;
    sel = new Set(); allLines(); pills(); filter();
    if (typeof deckOn !== 'undefined' && deckOn) { dpos = 0; deckShow(false); }
    var f = $('#my-list > li:not([hidden]) summary'); if (f) f.focus();
  });
  /* Back to every family: the site-wide Explore choice when the page has it, else the older family-lines row. */
  function allLines() { if (window.FFExplore && FFExplore.everyone) FFExplore.everyone(); else if (window.FFLines) FFLines.sync([]); }
  function pills() {
    var box = $('#pills'); if (!box) return;
    var all = !sel.size;
    var h = '<button class="pill all ' + (all ? 'on' : '') + '" aria-pressed="' + all + '" data-b=""><span>All<span class="pl-long">&nbsp;branches</span></span></button> ';
    Object.keys(BR).forEach(function (k) { var on = sel.has(k); h += '<button class="pill ' + (on ? 'on' : '') + '" aria-pressed="' + on + '" style="--c:' + BR[k][1] + '" data-b="' + k + '"><span class="dot"></span>' + BR[k][0] + '</button> '; });
    box.innerHTML = h;
    if (window.FFLines) FFLines.sync(Array.from(sel));
    $$('.pill', box).forEach(function (b) { b.addEventListener('click', function () {
      var k = b.dataset.b;
      if (!k) sel = new Set();
      else if (!sel.size) sel = new Set([k]);
      else { if (sel.has(k)) sel.delete(k); else sel.add(k); if (sel.size === Object.keys(BR).length) sel = new Set(); }
      pills(); filter();
      var again = box.querySelector('[data-b="' + k + '"]'); if (again) again.focus();
    }); });
  }
  var qb = new URLSearchParams(location.search).get('branch');
  if (qb && BR[qb.toLowerCase()]) sel = new Set([qb.toLowerCase()]);
  if (window.FFLines && $('#my-bar')) { FFLines.mount({ into: $('#my-bar'), branches: function () { return sel.size ? Array.from(sel) : Object.keys(BR); }, onChange: filter }); }
  pills(); filter();

  /* ---- Solve a clue: the choice shows what the records say. Nothing is saved or scored. ---- */
  $$('.my .clue').forEach(function (c) {
    var say = $('.said', c);
    $$('.opts button', c).forEach(function (b) { b.addEventListener('click', function () {
      $$('.opts button', c).forEach(function (x) { x.setAttribute('aria-pressed', String(x === b)); });
      say.textContent = say.getAttribute('data-say-' + b.dataset.k) || '';
    }); });
  });

  /* ---- Example answers (example archive only): one at a time, with a wait between, like the real thing.
     The visitor can show the rest at once; nothing moves on screen beyond a new card appearing. ---- */
  $$('.ans').forEach(function (box) {
    var go = $('.ans-go', box), now = $('.ans-now', box), list = $('.ans-list', box), st = $('.ans-status', box);
    var items = $$('template', box).map(function (t) { return t; });
    var i = 0, timer = null, total = items.length;
    function wait() { return 2600 + Math.round(Math.random() * 2400); }
    function showNext() {
      if (i >= total) return done();
      var node = items[i].content.cloneNode(true); i++;
      var card = node.firstElementChild; card.querySelector('.n').textContent = 'Answer ' + i + ' of ' + total;
      list.appendChild(node);
      if (i < total) { st.textContent = 'Answer ' + i + ' came in. Waiting for the next one…'; timer = setTimeout(showNext, wait()); }
      else done();
    }
    function done() { clearTimeout(timer); timer = null; now.hidden = true; go.hidden = true; st.textContent = 'All ' + total + ' answers are in. ' + (box.dataset.end || ''); }
    go.addEventListener('click', function () {
      go.hidden = true; now.hidden = false; list.hidden = false;
      st.textContent = 'Looking for answers. The first one is on its way…';
      timer = setTimeout(showNext, wait());
      now.focus();
    });
    now.addEventListener('click', function () { clearTimeout(timer); while (i < total) { var node = items[i].content.cloneNode(true); i++; node.firstElementChild.querySelector('.n').textContent = 'Answer ' + i + ' of ' + total; list.appendChild(node); } done(); st.focus(); });
  });

  /* ---- Ask for the record ---- */
  // Your details: typed once, put into every letter on this page. Kept only while the page is open.
  var me = { name: '', addr: '', email: '' };
  function fill(t) {
    return t.replace(/\[Your name\]/g, me.name || '[Your name]')
            .replace(/\[Your address\]/g, me.addr || '[Your address]')
            .replace(/\[Your email\]/g, me.email || '[Your email]');
  }
  function refresh() {
    $$('[data-tpl]').forEach(function (el) { var v = fill(el.getAttribute('data-tpl')); if ('value' in el && el.tagName === 'TEXTAREA') el.value = v; else el.textContent = v; });
    $$('a.mailto').forEach(function (a) {
      var to = a.getAttribute('data-to'), sub = a.getAttribute('data-subject'), body = fill(a.getAttribute('data-body'));
      a.href = 'mailto:' + to + '?subject=' + encodeURIComponent(sub) + '&body=' + encodeURIComponent(body);
    });
  }
  $$('#me-name, #me-addr, #me-email').forEach(function (inp) { inp.addEventListener('input', function () { me[inp.id.slice(3)] = inp.value.trim(); refresh(); }); });
  refresh();

  // Copy buttons: copy the text of the box they belong to, then say "Copied".
  function copyText(t, btn) {
    function ok() { var o = btn.getAttribute('data-label') || btn.textContent; btn.setAttribute('data-label', o); btn.textContent = 'Copied'; btn.classList.add('ok');
      var live = $('#ask-live'); if (live) live.textContent = 'Copied.'; setTimeout(function () { btn.textContent = o; btn.classList.remove('ok'); }, 2200); }
    if (navigator.clipboard && window.isSecureContext) { navigator.clipboard.writeText(t).then(ok, function () { fallback(t); ok(); }); }
    else { fallback(t); ok(); }
  }
  function fallback(t) { var ta = document.createElement('textarea'); ta.value = t; ta.setAttribute('readonly', ''); ta.style.position = 'fixed'; ta.style.opacity = '0'; document.body.appendChild(ta); ta.select(); try { document.execCommand('copy'); } catch (e) {} ta.remove(); }
  document.addEventListener('click', function (e) {
    var b = e.target.closest && e.target.closest('button.cp'); if (!b) return;
    var src = document.getElementById(b.getAttribute('aria-controls')); if (!src) return;
    copyText('value' in src && src.tagName === 'TEXTAREA' ? src.value : src.textContent, b);
  });

  // Practice form (example archive): opens in place. Its Send button never sends.
  $$('.pf-open').forEach(function (b) { b.addEventListener('click', function () {
    var f = document.getElementById(b.getAttribute('aria-controls')); var open = f.hidden; f.hidden = !open; b.setAttribute('aria-expanded', String(open));
    if (open) { var first = $('input, textarea', f); if (first) first.focus(); }
  }); });
  $$('form.pf').forEach(function (f) { f.addEventListener('submit', function (e) { e.preventDefault(); var s = $('.pf-said', f); s.textContent = 'Practice only: nothing was sent. On the real form, this is where you would pay and send it.'; }); });

  // Each question's "Ask for this record" link opens that office's steps.
  function openAsk(id) { var d = document.getElementById(id); if (!d || d.tagName !== 'DETAILS') return false; d.open = true; d.scrollIntoView({ block: 'start' }); var sm = $('summary', d); requestAnimationFrame(function () { sm.focus({ preventScroll: true }); }); return true; }

  /* ---- Where the visitor is: the open question and the branch live in the address bar ---- */
  var params = new URLSearchParams(location.search);
  function saveState(openId) {
    try {
      var u = new URL(location.href), sp = u.searchParams;
      if (openId) sp.set('open', openId); else sp.delete('open');
      if (findQ) sp.set('q', findQ); else sp.delete('q');
      if (findP) sp.set('person', findP); else sp.delete('person');
      if (sel.size) sp.set('branch', Array.from(sel).join(',')); else sp.delete('branch');
      u.hash = '';
      history.replaceState(history.state, '', u.pathname + (sp.toString() ? '?' + sp.toString() : ''));
    } catch (e) {}
  }
  // ?branch= can hold several branches (it is how Back brings them back).
  if (params.get('branch')) { var bs = params.get('branch').toLowerCase().split(',').filter(function (k) { return BR[k]; }); if (bs.length) { sel = new Set(bs); pills(); filter(); } }
  $('#pills') && $('#pills').addEventListener('click', function () { setTimeout(function () { var o = $('details.my[open]'); saveState(o ? o.id : ''); }, 0); });

  // The site header sticks, and on phones only its lower part stays (it sticks at a negative top).
  function headH() {
    var h = $('header.top'); if (!h) return 0; var cs = getComputedStyle(h);
    if (cs.position !== 'sticky' && cs.position !== 'fixed') return 0;
    return Math.max(0, h.offsetHeight + (parseFloat(cs.top) || 0));
  }
  function reduce() { return window.matchMedia('(prefers-reduced-motion: reduce)').matches; }
  function bringIntoView(el, now) {
    var top = el.getBoundingClientRect().top + window.pageYOffset - headH() - 8;
    window.scrollTo({ top: Math.max(0, top), behavior: now || reduce() ? 'auto' : 'smooth' });
  }
  // One question open at a time, so the eye has one place to go.
  var quiet = false;
  $$('details.my').forEach(function (d) {
    d.addEventListener('toggle', function () {
      if (d.open) {
        $$('details.my[open]').forEach(function (o) { if (o !== d) o.open = false; });
        if (!quiet) { saveState(d.id); bringIntoView(d); }
      } else {
        closeSlot(d);
        if (!quiet && !$('details.my[open]')) saveState('');
      }
    });
  });
  function openQuestion(id, focus) {
    var d = document.getElementById(id); if (!d || !d.classList.contains('my')) return false;
    var li = d.parentElement; if (li.hidden) { sel = new Set(); allLines(); pills(); filter(); }
    // One at a time: a link to a question shows that question, with its details tucked away until asked for.
    if (deckOn) { deck = deckIds(); var di = deck.indexOf(li); if (di >= 0) { dpos = di; more = false; deckShow(!!focus); var st0 = function () { bringIntoView(stage, true); }; requestAnimationFrame(st0); return true; } }
    quiet = true; d.open = true; quiet = false;
    $$('details.my[open]').forEach(function (o) { if (o !== d) o.open = false; });
    saveState(id);
    var go = function () { bringIntoView(d, true); if (focus) $('summary', d).focus({ preventScroll: true }); };
    requestAnimationFrame(go); if (document.readyState !== 'complete') window.addEventListener('load', function () { requestAnimationFrame(go); }, { once: true });
    return true;
  }

  /* ---- The picture viewer: the same one as the Bookshelf and Photo album (count, arrows, zoom, Source, People,
     Esc, arrow keys, Back on phones). It shows only this question's evidence. ---- */
  var V = { list: [], pos: 0, back: null, open: null };
  var vEl = document.createElement('div');
  vEl.id = 'viewer'; vEl.hidden = true; vEl.setAttribute('role', 'dialog'); vEl.setAttribute('aria-modal', 'true'); vEl.setAttribute('aria-labelledby', 'v-title');
  vEl.innerHTML = '<div class="vbox"><div class="vtop"><div class="vhead"><div id="v-meta"></div><h3 id="v-title"></h3></div><span id="v-count"></span>' +
    '<button type="button" id="v-close" aria-label="Close"><span class="x" aria-hidden="true">&times;</span><span class="bk"><span aria-hidden="true">&larr;</span>&nbsp;Back</span></button></div>' +
    '<div class="zoom-box"><img id="v-img" alt=""><button type="button" class="varrow" id="v-prev" aria-label="Previous picture">&lsaquo;</button><button type="button" class="varrow" id="v-next" aria-label="Next picture">&rsaquo;</button></div>' +
    '<div class="vbar"><p id="v-caption"></p>' +
    '<button type="button" class="zoom-btn" id="v-src-btn" aria-expanded="false"><svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="9"/><path d="M12 11v6M12 7.500v.5"/></svg><span> Source</span></button>' +
    '<button type="button" class="zoom-btn" id="v-ppl-btn" aria-expanded="false"><svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="8" r="4"/><path d="M4 21c0-4.400 3.600-7 8-7s8 2.600 8 7"/></svg><span> People</span></button>' +
    '<button type="button" class="zoom-btn" id="v-wrong-btn"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 21V4"/><path d="M5 4h12l-2.500 4L17 12H5"/></svg><span> Something wrong here?</span></button>' +
    '<button type="button" class="zoom-btn" id="v-zoom-btn"><svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="M21 21l-4.300-4.300M11 8v6M8 11h6"/></svg><span> Zoom in</span></button></div>' +
    '<div id="v-tx" class="tx-panel" hidden></div></div>';
  document.body.appendChild(vEl);
  function esc(t) { return String(t == null ? '' : t).replace(/[&<>"']/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]; }); }
  function setZoom(on) {
    var img = $('#v-img'), box = img.parentNode;
    img.classList.toggle('is-zoomed', on);
    box.style.alignItems = on ? 'flex-start' : ''; box.style.justifyContent = on ? 'flex-start' : '';
    if (!on) { box.scrollTop = 0; box.scrollLeft = 0; }
    $('#v-zoom-btn').lastChild.textContent = on ? ' Fit to window' : ' Zoom in';
  }
  function toggleZoom(ev) {
    var img = $('#v-img'), on = !img.classList.contains('is-zoomed'), fx = .5, fy = .5;
    if (on && ev && ev.target === img) { var r = img.getBoundingClientRect(); fx = (ev.clientX - r.left) / r.width; fy = (ev.clientY - r.top) / r.height; }
    setZoom(on);
    if (on) requestAnimationFrame(function () { var box = img.parentNode; box.scrollLeft = img.offsetWidth * fx - box.clientWidth / 2; box.scrollTop = img.offsetHeight * fy - box.clientHeight / 2; });
  }
  function showPanel(k) {
    var d = V.list[V.pos], panel = $('#v-tx'), h = '';
    V.open = V.open === k ? null : k;
    if (V.open === 'src') h = '<h4>Where this comes from</h4><p class="plain">' + esc(d.sx) + '</p>';
    if (V.open === 'ppl') h = '<h4>People in this record</h4><p class="people">' + (d.pp || []).map(function (q) { return q[1] ? '<a href="wheel.html?person=' + esc(q[1]) + '">' + esc(q[0]) + '</a>' : '<span>' + esc(q[0]) + '</span>'; }).join('') + '</p>';
    panel.hidden = !V.open; panel.innerHTML = h; panel.scrollTop = 0;
    ['src', 'ppl'].forEach(function (j) { $('#v-' + j + '-btn').setAttribute('aria-expanded', String(V.open === j)); });
  }
  function showInViewer() {
    var d = V.list[V.pos], n = V.list.length;
    $('#v-meta').textContent = (d.k || '') + (d.kd ? ' • ' + d.kd : '');
    $('#v-title').textContent = d.t;
    setZoom(false);
    $('#v-img').src = d.f; $('#v-img').alt = d.t;
    $('#v-caption').textContent = d.c || '';
    $('#v-count').textContent = n > 1 ? (V.pos + 1) + ' / ' + n : '';
    $('#v-prev').hidden = $('#v-next').hidden = n < 2;
    $('#v-src-btn').hidden = !d.sx;
    $('#v-ppl-btn').hidden = !(d.pp && d.pp.length);
    $('#v-ppl-btn').lastChild.textContent = ' People ' + ((d.pp && d.pp.length) || '');
    V.open = null; $('#v-tx').hidden = true;
    ['src', 'ppl'].forEach(function (j) { $('#v-' + j + '-btn').setAttribute('aria-expanded', 'false'); });
  }
  function openViewer(list, pos, colour, from) {
    V.list = list; V.pos = pos || 0; V.back = from || null;
    vEl.style.setProperty('--c', colour || '');
    showInViewer(); vEl.hidden = false; document.body.style.overflow = 'hidden'; document.body.classList.add('my-viewing'); $('#v-close').focus();
  }
  function closeViewer() { vEl.hidden = true; document.body.style.overflow = ''; document.body.classList.remove('my-viewing'); if (V.back && V.back.isConnected) V.back.focus(); }
  function stepViewer(by) { var n = V.list.length; if (n < 2) return; V.pos = (V.pos + by + n) % n; showInViewer(); }
  $('#v-close').addEventListener('click', closeViewer);
  $('#v-prev').addEventListener('click', function () { stepViewer(-1); });
  $('#v-next').addEventListener('click', function () { stepViewer(1); });
  $('#v-img').addEventListener('click', toggleZoom);
  $('#v-zoom-btn').addEventListener('click', function () { toggleZoom(); });
  $('#v-src-btn').addEventListener('click', function () { showPanel('src'); });
  $('#v-ppl-btn').addEventListener('click', function () { showPanel('ppl'); });
  vEl.addEventListener('click', function (e) { if (e.target === vEl) closeViewer(); });
  // Council TR-02: report the exact record or photo being looked at. The form opens on its question with the item named.
  $('#v-wrong-btn').addEventListener('click', function () {
    var item = V.list[V.pos], d = V.back && V.back.closest('details.my');
    if (!d && V.back && V.back.closest('#my-stage')) { d = curD(); more = true; closeViewer(); deckShow(false); } else closeViewer();
    if (!d) return;
    var b = $('.act[data-act="wrong"]', d); if (b.getAttribute('aria-expanded') === 'true') closeSlot(d);
    openSlot(d, b, item);
  });
  document.addEventListener('keydown', function (e) {
    if (vEl.hidden) return;
    if (e.key === 'Escape') { e.preventDefault(); closeViewer(); return; }
    if (e.key === 'Tab') {   // keep focus inside the viewer
      var f = $$('button:not([hidden]), a[href]', vEl).filter(function (x) { return x.offsetParent !== null; });
      if (!f.length) return; var i = f.indexOf(document.activeElement);
      if (e.shiftKey && i <= 0) { e.preventDefault(); f[f.length - 1].focus(); } else if (!e.shiftKey && i === f.length - 1) { e.preventDefault(); f[0].focus(); }
    }
    if (e.altKey || e.ctrlKey || e.metaKey) return;
    if (e.key === 'ArrowRight') stepViewer(1); else if (e.key === 'ArrowLeft') stepViewer(-1);
  });
  // 15 Dec (Halley: "pictures where cleared"): someone who came through this archive's secret link brings that
  // page's invitee-only pictures for some questions, kept for this tab only. They go after the question's own
  // records (so the list's numbered record buttons still point at the right one). Nothing public names them, and nothing is kept once the tab is closed.
  var INV = null; try { INV = JSON.parse(sessionStorage.getItem('ff-invite-myst:' + location.pathname.replace(/[^/]*$/, '')) || 'null'); } catch (e) {}
  function qdata(d) { if (!d._data) { try { d._data = JSON.parse($('.my-data', d).textContent); } catch (e) { d._data = { ev: [], form: {} }; }
      var add = INV && d.id && INV[d.id]; if (add && add.length) d._data.ev = (d._data.ev || []).concat(add.filter(function (x) { return x && typeof x.f === 'string' && /^x-[0-9a-f]+\/[^/]+$/.test(x.f); })); } return d._data; }
  document.addEventListener('click', function (e) {
    var b = e.target.closest && e.target.closest('[data-ev]'); if (!b) return;
    var d = b.closest('details.my'); if (!d) return;
    var data = qdata(d); if (!data.ev.length) return;
    openViewer(data.ev, +b.getAttribute('data-ev'), d.style.getPropertyValue('--c'), b);
  });

  /* ---- The helpers under "Still missing": one thing opens at a time, right there ---- */
  var ENDPOINT = 'https://script.google.com/macros/s/AKfycbzDlXqThzezWuamqEwSOAYbhrREH3vVXHhKZVXS94koBXA9gXI2IUbfJ9EDW2KPUxn5/exec';
  var EMAIL = 'ribbit@fourfrogs.family';
  var ready = null, canVoice = false;
  function probe() {
    if (ready !== null) return; ready = false;
    try { fetch(ENDPOINT, { method: 'GET' }).then(function (r) { return r.json(); }).then(function (j) {
      ready = !!(j && j.ok && +j.version >= 6); canVoice = !!(j && j.ok && +j.version >= 7);
      if (j && j.ok && +j.version >= 9 && !CFG.demo && !rqReady) { rqReady = true; rqLoad(); }
      $$('.mf').forEach(syncMode);
    }).catch(function () { ready = false; $$('.mf').forEach(syncMode); }); } catch (e) { ready = false; }
  }
  function syncMode(f) {
    var go = $('.mf-go', f), how = $('.mf-how', f), rec = $('.mf-voice', f);
    if (go && !go.disabled) go.textContent = ready ? 'Send to the keepers' : 'Send by email';
    if (how) how.textContent = ready ? '' : 'This opens your own email with your note filled in. Or write to ' + EMAIL + '.';
    if (rec) rec.hidden = !(canVoice && window.MediaRecorder && navigator.mediaDevices);
  }
  function closeSlot(d) {
    var slot = $('.my-slot', d); if (!slot) return;
    var ask = $('details.ask', slot);
    if (ask && ask._once) { ask.removeEventListener('toggle', ask._once); ask._once = null; }
    if (ask) { var home = document.getElementById(ask.id + '-home'); if (home) { home.appendChild(ask); var me = $('.me', slot); var mh = document.getElementById('me-home'); if (me && mh) mh.appendChild(me); } ask.open = false; }
    stopVoice(slot);
    slot.innerHTML = ''; slot.removeAttribute('data-on');
    $$('.act', d).forEach(function (b) { b.setAttribute('aria-expanded', 'false'); });
  }
  // Each office keeps a place in the "Who to ask" list to go back to; "Your details" too.
  $$('.ask-list > li').forEach(function (li) { var a = $('details.ask', li); if (a) li.id = a.id + '-home'; });
  var meBox = $('.me'); if (meBox) { var mh = document.createElement('div'); mh.id = 'me-home'; meBox.parentNode.insertBefore(mh, meBox); mh.appendChild(meBox); }

  var WHO = ['Family', 'A family friend', 'Someone who knew them', 'A researcher', 'A record office or library', 'Just visiting'];
  var HOW = ['I remember it', 'A family story', 'I have a record or photo', 'I read it somewhere'];
  var WRONG = ['Wrong person', 'Wrong date or place', 'Wrong photo or record', 'I remember it differently', 'Something else'];
  function chips(name, list, multi, legend) {
    return '<fieldset class="mf-chips"><legend>' + legend + '</legend><div>' + list.map(function (t) {
      return '<button type="button" class="chip" aria-pressed="false" data-g="' + name + '"' + (multi ? ' data-multi="1"' : '') + '>' + esc(t) + '</button>'; }).join('') + '</div></fieldset>';
  }
  var nForm = 0;
  function formHtml(kind, d, item) {
    var data = qdata(d), F = data.form || {}, id = 'mf' + (++nForm), h = '';
    if (kind === 'share') {
      h += '<h3 class="mf-h" tabindex="-1">Your answer</h3>';
      if (F.photo) h += tagHtml(id, data.ev[0]);
      (F.fields || []).forEach(function (fl, i) { h += '<label class="mf-l">' + esc(fl.label) + '<input type="text" name="x' + i + '" data-label="' + esc(fl.label) + '" autocomplete="off" /></label>'; });
      h += '<label class="mf-l">' + (F.photo ? 'Anything else you know about it, like when or where it was taken' : 'What you know') +
        '<textarea name="note" rows="3"></textarea></label>';
      h += chips('how', HOW, false, 'How do you know? <span class="opt">(optional)</span>');
    } else {
      h += '<h3 class="mf-h" tabindex="-1">What doesn\'t look right?</h3>';
      if (item) h += '<p class="mf-about">About: <b>' + esc(item.t) + '</b></p>';
      h += chips('what', WRONG, true, 'Tap any that fit <span class="opt">(optional)</span>');
      h += '<label class="mf-l">Tell the keepers what you\'d change, and how you know, if you can<textarea name="note" rows="3"></textarea></label>';
    }
    h += '<div class="mf-voice" hidden><button type="button" class="btn mf-rec">Record your voice instead</button><span class="mf-rec-st" role="status"></span><audio controls hidden></audio><button type="button" class="btn mf-rec-x" hidden>Remove the recording</button></div>';
    h += chips('who', WHO, false, 'I am… <span class="opt">(optional)</span>');
    h += '<div class="mf-me"><label class="mf-l">Your name <span class="opt">(optional)</span><input type="text" name="name" autocomplete="name" /></label>' +
      '<label class="mf-l">Email or phone, if you\'d like to hear back <span class="opt">(optional)</span><input type="text" name="contact" autocomplete="email" /></label></div>';
    h += '<input type="text" name="website" tabindex="-1" autocomplete="off" class="my-sr" aria-hidden="true" />';
    h += '<p class="mf-err" role="alert" hidden></p>';
    h += '<div class="mf-row"><button type="submit" class="btn main mf-go">Send to the keepers</button><button type="button" class="btn mf-cancel">Close</button></div><p class="mf-how"></p>';
    h += '<p class="mf-note">Only the people who look after this archive see what you send. Nothing on the tree changes until one of them checks it.' +
      (kind === 'share' ? ' Have a photo, a document or a bigger change? <a href="share.html?kind=' + (F.photo ? 'photo' : 'memory') + (F.person ? '&amp;person=' + esc(F.person) : '') + '">Use the full sharing form</a>.' : '') + '</p>';
    return '<form class="mf" data-kind="' + kind + '" id="' + id + '" novalidate>' + h + '</form>';
  }
  function openSlot(d, btn, item) {
    var slot = $('.my-slot', d), act = btn.getAttribute('data-act'), key = act + (btn.getAttribute('data-ask') || '');
    if (slot.getAttribute('data-on') === key) { closeSlot(d); btn.focus(); return; }
    closeSlot(d);
    slot.setAttribute('data-on', key); btn.setAttribute('aria-expanded', 'true');
    if (act === 'ask') {
      var ask = document.getElementById(btn.getAttribute('data-ask')); if (!ask) return;
      if (meBox && ask.querySelector('[data-tpl]')) slot.appendChild(meBox);
      slot.appendChild(ask); ask.open = true; $('summary', ask).focus();
      ask._once = function () { if (!ask.open && slot.contains(ask)) { closeSlot(d); btn.focus(); } };
      ask.addEventListener('toggle', ask._once);
      return;
    }
    slot.innerHTML = formHtml(act, d, item);
    var f = $('form', slot); f._item = item || null; wireForm(f, d); probe(); syncMode(f); restoreDraft(f, d);
    $('.mf-h', f).focus();
  }
  document.addEventListener('click', function (e) {
    var b = e.target.closest && e.target.closest('.my-acts .act'); if (!b) return;
    openSlot(b.closest('details.my'), b);
  });

  /* Unsent words are kept for this visit (this browser tab only), so leaving for the full form or a record and coming
     Back doesn't lose them. They are removed once sent. */
  function draftKey(f, d) { return 'ff-myst-draft:' + location.pathname + ':' + d.id + ':' + f.getAttribute('data-kind'); }
  function saveDraft(f) {
    var d = f.closest('details.my'); if (!d) return;
    var v = { fields: {}, chips: $$('.chip[aria-pressed="true"]', f).map(function (c) { return c.getAttribute('data-g') + '|' + c.textContent; }), tags: f._tags || [] };
    $$('input[name], textarea[name]', f).forEach(function (i) { if (i.name !== 'website' && i.value) v.fields[i.name] = i.value; });
    try { sessionStorage.setItem(draftKey(f, d), JSON.stringify(v)); } catch (e) {}
  }
  function clearDraft(f, d) { try { sessionStorage.removeItem(draftKey(f, d)); } catch (e) {} }
  function restoreDraft(f, d) {
    var v; try { v = JSON.parse(sessionStorage.getItem(draftKey(f, d)) || 'null'); } catch (e) {} if (!v) return;
    Object.keys(v.fields || {}).forEach(function (k) { var i = f.elements[k]; if (i && 'value' in i) i.value = v.fields[k]; });
    (v.chips || []).forEach(function (k) { $$('.chip', f).forEach(function (c) { if (c.getAttribute('data-g') + '|' + c.textContent === k) c.setAttribute('aria-pressed', 'true'); }); });
    if (f._tags && v.tags && v.tags.length) { Array.prototype.push.apply(f._tags, v.tags); if (f._drawTags) f._drawTags(); }
  }
  function wireForm(f, d) {
    $$('.chip', f).forEach(function (c) { c.addEventListener('click', function () {
      if (!c.hasAttribute('data-multi')) $$('.chip[data-g="' + c.getAttribute('data-g') + '"]', f).forEach(function (x) { if (x !== c) x.setAttribute('aria-pressed', 'false'); });
      c.setAttribute('aria-pressed', String(c.getAttribute('aria-pressed') !== 'true'));
    }); });
    $('.mf-cancel', f).addEventListener('click', function () { var b = $('.act[aria-expanded="true"]', d); closeSlot(d); if (b) b.focus(); });
    if ($('.tg', f)) wireTags(f);
    f.addEventListener('input', function () { saveDraft(f); });
    f.addEventListener('change', function () { saveDraft(f); });
    f.addEventListener('click', function (e) { if (e.target.closest && e.target.closest('.chip')) setTimeout(function () { saveDraft(f); }, 0); });
    wireVoice(f);
    f.addEventListener('submit', function (e) { e.preventDefault(); send(f, d); });
  }
  function picked(f, g) { return $$('.chip[data-g="' + g + '"][aria-pressed="true"]', f).map(function (c) { return c.textContent; }); }
  function compose(f, d) {
    var data = qdata(d), kind = f.getAttribute('data-kind'), lines = [];
    lines.push('Family Mysteries: ' + (kind === 'share' ? 'Share what you know' : 'This doesn\'t look right') + (CFG.demo ? ' (example archive)' : ''));
    lines.push('Question: ' + $('.q', d).textContent);
    if (f._item) lines.push('About this record or photo: ' + f._item.t + ' (' + f._item.f + ')');
    var what = picked(f, 'what'); if (what.length) lines.push('What looks wrong: ' + what.join(', '));
    $$('input[data-label]', f).forEach(function (i) { if (i.value.trim()) lines.push(i.getAttribute('data-label') + ': ' + i.value.trim()); });
    var tags = f._tags || [];
    if (tags.length) {
      lines.push('Names for people in the photo (guesses until a keeper checks them):');
      tags.forEach(function (t, i) { lines.push('  ' + (i + 1) + '. ' + t.name + (t.id ? ' (on the tree, ' + t.id + ')' : ' (typed in, not picked from the tree)') + (t.unsure ? ', NOT SURE' : '') +
        (t.n ? ', person ' + t.n + ' in the numbered photo' : t.x != null ? ', marked ' + Math.round(t.x) + '% across and ' + Math.round(t.y) + '% down' : (t.where ? ', ' + t.where : ', no spot marked'))); });
    }
    var note = f.elements['note'].value.trim(); if (note) lines.push((kind === 'share' ? 'What they know: ' : 'What they\'d change: ') + note);
    var how = picked(f, 'how'); if (how.length) lines.push('How they know: ' + how[0]);
    var who = picked(f, 'who'); if (who.length) lines.push('They are: ' + who[0]);
    if (f._voice) lines.push('A voice recording is attached.');
    return lines.join('\n');
  }
  function hasContent(f) { return !!(f.elements['note'].value.trim() || (f._tags && f._tags.length) || f._voice || picked(f, 'what').length || $$('input[data-label]', f).some(function (i) { return i.value.trim(); })); }
  function send(f, d) {
    var err = $('.mf-err', f); err.hidden = true;
    if (!hasContent(f)) { err.textContent = $('.tg', f) ? 'Name someone in the photo, or write a few words first.' : 'Write a few words first, or tap what looks wrong.'; err.hidden = false; f.elements['note'].focus(); return; }
    var note = compose(f, d), name = f.elements['name'].value.trim(), contact = f.elements['contact'].value.trim();
    var page = location.href.split('#')[0];
    // Signed in and allowed to add to this archive: the answer goes to the keepers' private review list (Frog Pond)
    if (window.FFSuggest && !f._voice && f._sg !== 'off') { sendSigned(f, d, note, name, contact, page); return; }
    if (!ready) {
      location.href = 'mailto:' + EMAIL + '?subject=' + encodeURIComponent('Family Mysteries: ' + $('.q', d).textContent) + '&body=' +
        encodeURIComponent(note + '\n\n' + (name ? 'From: ' + name + '\n' : '') + (contact ? 'Reach me at: ' + contact + '\n' : '') + 'Page: ' + page);
      return;
    }
    var go = $('.mf-go', f); go.disabled = true; go.textContent = 'Sending…';
    var body = { kind: 'feedback', note: note, name: name, contact: contact, website: f.elements['website'].value, page: page, title: document.title,
      screen: window.innerWidth + 'x' + window.innerHeight, settings: '', browser: (navigator.userAgent.match(/(Firefox|Edg|Chrome|Safari)\/[\d]+/) || [''])[0] };
    if (f._voice) body.audio = f._voice;
    fetch(ENDPOINT, { method: 'POST', headers: { 'Content-Type': 'text/plain;charset=utf-8' }, body: JSON.stringify(body) })
      .then(function (r) { return r.json(); })
      .then(function (j) {
        if (!j || !j.ok) throw new Error('server');
        clearDraft(f, d);
        var rc = j.receipt && /^FF-[A-Z0-9]{4}-[A-Z0-9]{4}$/.test(j.receipt) ? j.receipt : '';
        if (rc) keepReceipt(rc, d.id);
        var slot = f.parentNode;
        slot.innerHTML = '<div class="mf-done" role="status" tabindex="-1"><p><b>Thank you' + (name ? ', ' + esc(name) : '') + '. It\'s on its way to the keepers.</b></p>' +
          '<p>' + ((f._tags || []).length ? 'Your names stay guesses until a keeper checks them. ' : '') + 'Nothing on the tree changes until one of them has looked at it.' +
          (contact ? ' They can let you know what happens.' : '') + '</p>' +
          (rc ? '<p class="mf-rc">Your reference: <b>' + rc + '</b>. This device keeps only the reference, the question and the day, so you can come back here and check for a reply.</p>' : '') +
          '<p><button type="button" class="btn mf-cancel">Close</button></p></div>';
        mine(d);
        $('.mf-cancel', slot).addEventListener('click', function () { var b = $('.act[aria-expanded="true"]', d); closeSlot(d); if (b) b.focus(); });
        $('.mf-done', slot).focus();
      })
      .catch(function () {
        go.disabled = false; go.textContent = 'Try again';
        err.innerHTML = 'That didn\'t send. Try again, or <a href="mailto:' + EMAIL + '?subject=' + encodeURIComponent('Family Mysteries') + '&body=' + encodeURIComponent(note) + '">send it by email</a>.';
        err.hidden = false;
      });
  }

  function sendSigned(f, d, note, name, contact, page) {
    var err = $('.mf-err', f), go = $('.mf-go', f), was = go.textContent; go.disabled = true; go.textContent = 'Sending…';
    FFSuggest.target().then(function (t) {
      if (!t) { f._sg = 'off'; go.disabled = false; go.textContent = was; send(f, d); return; }
      f._cid = f._cid || FFSuggest.newId();   // the same id on a retry: never a second copy
      var fields = {}; $$('input[data-label]', f).forEach(function (i) { if (i.value.trim()) fields[i.getAttribute('data-label')] = i.value.trim(); });
      var q = $('.q', d).textContent;
      return FFSuggest.send('mystery_answer', { mystery_id: d.id, title: 'Answer: ' + q.slice(0, 280), question: q, form: f.getAttribute('data-kind'),
        about: f._item ? { t: f._item.t, f: f._item.f } : null, fields: fields, tags: f._tags || [], what: picked(f, 'what'), how: picked(f, 'how')[0] || '',
        who: picked(f, 'who')[0] || '', note: f.elements['note'].value.trim(), name: name, contact: contact, page: page, text: note }, f._cid).then(function (r) {
        if (!r.ok && (r.error === 'not_allowed' || r.error === 'not_signed_in')) { f._sg = 'off'; go.disabled = false; go.textContent = was; send(f, d); return; }
        if (!r.ok) throw new Error(r.error);
        clearDraft(f, d); keepReceipt(r.receipt, d.id, r.batch_id);
        var slot = f.parentNode;
        slot.innerHTML = '<div class="mf-done" role="status" tabindex="-1"><p><b>Thank you' + (name ? ', ' + esc(name) : '') + '. It\'s in the keepers\' list now.</b></p>' +
          '<p>' + ((f._tags || []).length ? 'Your names stay guesses until a keeper checks them. ' : '') + 'Nothing on the tree changes until one of them has looked at it.</p>' +
          '<p class="mf-rc">Your reference: <b>' + esc(r.receipt) + '</b>.</p><p><button type="button" class="btn mf-cancel">Close</button></p></div>';
        mine(d);
        $('.mf-cancel', slot).addEventListener('click', function () { var b = $('.act[aria-expanded="true"]', d); closeSlot(d); if (b) b.focus(); });
        $('.mf-done', slot).focus();
      });
    }).catch(function () {
      go.disabled = false; go.textContent = 'Try again';
      err.textContent = 'That didn\'t send. Please try again in a moment.'; err.hidden = false;
    });
  }

  /* ---- Naming people in a photo: tap a face, start typing, pick from the family tree (or keep what you typed).
     Like tagging a friend, except every name stays a guess until a keeper checks it. ---- */
  function tagHtml(id, ph) {
    return '<div class="tg"><p class="tg-how">' + ((ph.faces || []).length ? 'Each face has a number. Tap a face or its number, then type a name.' : 'Tap a face, then type a name. You can also add a name without tapping.') + '</p>' +
      '<div class="tg-pic"><img src="' + esc(ph.f) + '" alt="' + esc(ph.t) + '" /><div class="tg-faces" aria-hidden="true">' +
      (ph.faces || []).map(function (fc, i) { return '<span class="tg-face" data-n="' + (i + 1) + '" style="left:' + fc.x + '%;top:' + fc.y + '%">' + (i + 1) + '</span>'; }).join('') +
      '</div><div class="tg-dots"></div></div>' +
      ((ph.faces || []).length ? '<fieldset class="tg-pick"><legend>Or choose a person by number</legend><div>' + ph.faces.map(function (fc, i) {
        return '<button type="button" class="btn tg-fn" data-n="' + (i + 1) + '" aria-pressed="false"><span class="my-sr">Person </span>' + (i + 1) + (fc.w ? '<span class="my-sr">, ' + esc(fc.w) + '</span>' : '') + '</button>'; }).join('') + '</div></fieldset>' : '') +
      '<div class="tg-add"><label class="mf-l" for="' + id + '-who">Who is it?</label><div class="tg-row"><div class="tg-combo">' +
      '<input id="' + id + '-who" type="text" role="combobox" aria-autocomplete="list" aria-expanded="false" aria-controls="' + id + '-list" autocomplete="off" />' +
      '<ul class="tg-list" id="' + id + '-list" role="listbox" hidden></ul></div><button type="button" class="btn tg-ok">Add name</button></div>' +
      '<label class="mf-l tg-wl">If you didn\'t tap: where are they? <span class="opt">(optional)</span><select class="tg-where"><option value="">Not saying</option>' +
      ['Front, left', 'Front, middle', 'Front, right', 'Back, left', 'Back, middle', 'Back, right', 'On their own'].map(function (w) { return '<option>' + w + '</option>'; }).join('') + '</select></label>' +
      '<p class="tg-spot" aria-live="polite"></p></div><ol class="tg-names" aria-label="Names you\'ve added"></ol><p class="my-sr tg-live" aria-live="polite"></p></div>';
  }
  function norm(t) { return String(t).toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g, '').replace(/["“”]/g, ''); }
  function wireTags(f) {
    var tg = $('.tg', f), pic = $('.tg-pic', tg), dots = $('.tg-dots', tg), inp = $('input[role=combobox]', tg), list = $('.tg-list', tg), okb = $('.tg-ok', tg), spot = $('.tg-spot', tg), names = $('.tg-names', tg), live = $('.tg-live', tg);
    var P = CFG.P || [], cur = null, hit = [], act = -1;
    f._tags = [];
    function drawDots() {
      dots.innerHTML = f._tags.map(function (t, i) { return t.x == null ? '' : '<span class="tg-dot" style="left:' + t.x + '%;top:' + t.y + '%">' + (i + 1) + '</span>'; }).join('') +
        (cur ? '<span class="tg-dot new" style="left:' + cur.x + '%;top:' + cur.y + '%">' + (f._tags.length + 1) + '</span>' : '');
      names.innerHTML = f._tags.map(function (t, i) { return '<li><span class="tg-n">' + (i + 1) + '</span><span class="tg-t">' + esc(t.name) + (t.yrs ? ' <span class="tg-y">' + esc(t.yrs) + '</span>' : '') +
        '<span class="tg-g">' + (t.unsure ? 'Your guess, not sure' : t.id ? 'Your guess' : 'Your guess, typed in') + (t.n ? ' \u00b7 person ' + t.n : t.x == null && t.where ? ' \u00b7 ' + esc(t.where) : '') + '</span></span><button type="button" class="btn tg-x" data-i="' + i + '">Remove<span class="my-sr"> ' + esc(t.name) + '</span></button></li>'; }).join('');
    }
    f._drawTags = drawDots;
    var FACES = (qdata(f.closest('details')).ev[0] || {}).faces || [];
    function pickFace(n) {
      var fc = FACES[n - 1]; if (!fc) return;
      cur = { x: fc.x, y: fc.y, n: n };
      $$('.tg-fn', tg).forEach(function (b) { b.setAttribute('aria-pressed', String(+b.getAttribute('data-n') === n)); });
      spot.textContent = 'Person ' + n + ' chosen. Now type their name.'; drawDots(); inp.focus();
    }
    $$('.tg-fn', tg).forEach(function (b) { b.addEventListener('click', function () { pickFace(+b.getAttribute('data-n')); }); });
    pic.addEventListener('click', function (e) {
      var fe = e.target.closest('.tg-face'); if (fe) { pickFace(+fe.getAttribute('data-n')); return; }
      var r = pic.getBoundingClientRect();
      cur = { x: Math.max(0, Math.min(100, (e.clientX - r.left) / r.width * 100)), y: Math.max(0, Math.min(100, (e.clientY - r.top) / r.height * 100)) };
      spot.textContent = 'Spot ' + (f._tags.length + 1) + ' marked. Now type their name.'; drawDots(); inp.focus();
    });
    function show() {
      var q = norm(inp.value.trim()); act = -1;
      hit = q.length < 2 ? [] : P.filter(function (p) { return norm(p[1]).split(/\s+/).some(function (w) { return w.indexOf(q) === 0; }) || norm(p[1]).indexOf(q) >= 0; }).slice(0, 6);
      list.innerHTML = hit.map(function (p, i) { return '<li role="option" id="' + inp.id + '-o' + i + '" aria-selected="false" data-i="' + i + '">' + esc(p[1]) + (p[2] ? ' <span class="tg-y">' + esc(p[2]) + '</span>' : '') + '</li>'; }).join('') +
        (q.length >= 2 ? '<li role="option" id="' + inp.id + '-o' + hit.length + '" aria-selected="false" data-i="-1" class="tg-typed">Use “' + esc(inp.value.trim()) + '” (not on the tree)</li>' +
          '<li role="option" id="' + inp.id + '-o' + (hit.length + 1) + '" aria-selected="false" data-i="-2" class="tg-typed">“' + esc(inp.value.trim()) + '”, but I\'m not sure</li>' : '');
      list.hidden = q.length < 2; inp.setAttribute('aria-expanded', String(!list.hidden)); inp.removeAttribute('aria-activedescendant');
      live.textContent = q.length < 2 ? '' : (hit.length ? hit.length + (hit.length === 1 ? ' person' : ' people') + ' on the tree match. Use the arrow keys to choose.' : 'No one on the tree matches. Press Enter to use what you typed.');
    }
    function mark(i) { var o = $$('li', list); o.forEach(function (x, j) { x.setAttribute('aria-selected', String(j === i)); }); act = i; if (o[i]) { inp.setAttribute('aria-activedescendant', o[i].id); o[i].scrollIntoView({ block: 'nearest' }); } }
    var wsel = $('.tg-where', tg);
    function add(p, unsure) {
      var t = p ? { id: p[0], name: p[1], yrs: p[2] } : { id: '', name: inp.value.trim(), yrs: '' };
      if (unsure) t.unsure = true;
      if (!cur && wsel.value) t.where = wsel.value; wsel.value = '';
      if (!t.name) { inp.focus(); return; }
      t.x = cur ? cur.x : null; t.y = cur ? cur.y : null; if (cur && cur.n) t.n = cur.n; f._tags.push(t); cur = null;
      $$('.tg-fn', tg).forEach(function (b) { b.setAttribute('aria-pressed', 'false'); }); hit = []; act = -1;
      inp.value = ''; list.hidden = true; inp.setAttribute('aria-expanded', 'false'); spot.textContent = '';
      drawDots(); saveDraft(f); live.textContent = t.name + ' added as name ' + f._tags.length + '. It stays a guess until a keeper checks it.'; inp.focus();
    }
    inp.addEventListener('input', show);
    inp.addEventListener('keydown', function (e) {
      var n = $$('li', list).length;
      if (e.key === 'ArrowDown' && n) { e.preventDefault(); mark((act + 1) % n); }
      else if (e.key === 'ArrowUp' && n) { e.preventDefault(); mark((act - 1 + n) % n); }
      else if (e.key === 'Enter') { e.preventDefault(); if (act >= 0 && act < hit.length) add(hit[act]); else add(null, act === hit.length + 1); }
      else if (e.key === 'Escape') { list.hidden = true; inp.setAttribute('aria-expanded', 'false'); }
    });
    list.addEventListener('mousedown', function (e) { e.preventDefault(); });
    list.addEventListener('click', function (e) { var li = e.target.closest('li'); if (!li) return; var i = +li.getAttribute('data-i'); add(i >= 0 ? hit[i] : null, i === -2); });
    okb.addEventListener('click', function () { if (!inp.value.trim()) { inp.focus(); return; } if (act >= 0 && act < hit.length) add(hit[act]); else if (hit.length === 1 && norm(hit[0][1]) === norm(inp.value.trim())) add(hit[0]); else add(null); });
    names.addEventListener('click', function (e) { var b = e.target.closest('.tg-x'); if (!b) return; var t = f._tags.splice(+b.getAttribute('data-i'), 1)[0]; drawDots(); saveDraft(f); live.textContent = t.name + ' removed.'; inp.focus(); });
  }

  /* ---- A voice note instead of typing. Shown only once the submissions script can keep recordings. ---- */
  function stopVoice(scope) { $$('.mf', scope).forEach(function (f) { if (f._rec && f._rec.state === 'recording') { f._rec.stop(); } }); }
  function wireVoice(f) {
    var box = $('.mf-voice', f); if (!box) return;
    var b = $('.mf-rec', box), st = $('.mf-rec-st', box), au = $('audio', box), x = $('.mf-rec-x', box), timer = null;
    b.addEventListener('click', function () {
      if (f._rec && f._rec.state === 'recording') { f._rec.stop(); return; }
      navigator.mediaDevices.getUserMedia({ audio: true }).then(function (stream) {
        var chunks = [], rec = new MediaRecorder(stream); f._rec = rec;
        rec.ondataavailable = function (e) { if (e.data.size) chunks.push(e.data); };
        rec.onstop = function () {
          clearTimeout(timer); stream.getTracks().forEach(function (t) { t.stop(); });
          var blob = new Blob(chunks, { type: rec.mimeType || 'audio/webm' });
          au.src = URL.createObjectURL(blob); au.hidden = false; x.hidden = false; b.textContent = 'Record again'; st.textContent = 'Recorded. Play it to check it.';
          var rd = new FileReader(); rd.onload = function () { var s = String(rd.result); f._voice = { type: (blob.type || 'audio/webm').split(';')[0], data: s.slice(s.indexOf(',') + 1) }; }; rd.readAsDataURL(blob);
        };
        rec.start(); b.textContent = 'Stop recording'; st.textContent = 'Recording… up to 3 minutes.';
        timer = setTimeout(function () { if (rec.state === 'recording') rec.stop(); }, 180000);
      }).catch(function () { st.textContent = 'Your browser didn\'t let us use the microphone. You can type instead.'; });
    });
    x.addEventListener('click', function () { f._voice = null; au.hidden = true; au.removeAttribute('src'); x.hidden = true; b.textContent = 'Record your voice instead'; st.textContent = 'Recording removed.'; b.focus(); });
  }

  /* ---- Your answers: the reference the submissions script gives back (Council 13 Dec, "a truthful receipt").
     Stored on this device (localStorage, one list per archive, apart from the drafts in sessionStorage): only the
     reference, the question id and the day, never what was written. "Check for a reply" asks the script for that
     reference's state and the keeper's reply, nothing else. "Forget on this device" takes it off this device. ---- */
  var RKEY = 'ff-receipts:' + location.pathname.slice(0, location.pathname.lastIndexOf('/') + 1);
  function receipts() { try { var a = JSON.parse(localStorage.getItem(RKEY) || '[]'); return Array.isArray(a) ? a : []; } catch (e) { return []; } }
  function setReceipts(a) { try { if (a.length) localStorage.setItem(RKEY, JSON.stringify(a.slice(-20))); else localStorage.removeItem(RKEY); } catch (e) {} }
  function keepReceipt(r, q, b) { var a = receipts().filter(function (x) { return x.r !== r; }); var o = { r: r, q: q, at: new Date().toISOString().slice(0, 10) }; if (b) o.b = b; a.push(o); setReceipts(a); }
  var STATE = { waiting: 'Waiting for a keeper to look at it.', looking: 'A keeper is looking at it.', added: 'A keeper added it to the archive.',
    done: 'A keeper has dealt with it.', closed: 'A keeper looked at it and left the archive as it is.' };
  function dayText(iso) { var p = String(iso).split('-'); return p.length === 3 ? +p[2] + ' ' + ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December'][+p[1] - 1] : ''; }
  function mine(d) {
    if (!d) return;
    var box = $('.mf-mine', d), list = receipts().filter(function (x) { return x.q === d.id; });
    if (!list.length) { if (box) box.parentNode.removeChild(box); return; }
    if (!box) { var at = $('.links', d); if (!at) return; box = document.createElement('div'); box.className = 'mf-mine'; at.parentNode.insertBefore(box, at); }
    box.innerHTML = '<h3>Your answers</h3><ul>' + list.map(function (x) {
      return '<li data-r="' + esc(x.r) + '"><span>Sent ' + esc(dayText(x.at)) + ' \u00b7 reference <b>' + esc(x.r) + '</b></span>' +
        '<span class="mf-mine-b"><button type="button" class="btn mf-chk">Check for a reply</button><button type="button" class="btn mf-forget">Forget on this device</button></span>' +
        '<p class="mf-st" role="status"></p></li>'; }).join('') + '</ul>';
  }
  document.addEventListener('click', function (e) {
    var c = e.target.closest('.mf-chk'), g = e.target.closest('.mf-forget'); if (!c && !g) return;
    var li = e.target.closest('li[data-r]'), r = li.getAttribute('data-r'), d = li.closest('details');
    if (g) { setReceipts(receipts().filter(function (x) { return x.r !== r; })); mine(d); var s0 = $('summary', d); if (s0) s0.focus(); return; }
    var st = $('.mf-st', li); st.textContent = 'Checking…'; c.disabled = true;
    var mineB = (receipts().filter(function (x) { return x.r === r; })[0] || {}).b;
    if (mineB) {   // sent while signed in: the server's own receipt
      (window.FFSuggest ? FFSuggest.receipt(mineB) : Promise.resolve(null)).then(function (j) {
        if (!j || j.receipt_code !== r) { st.textContent = 'Sign in on this device to check this one.'; return; }
        var it = (j.items || [])[0] || {}, SS = { needs_clarification: 'A keeper has a question for you.', accepted: 'A keeper accepted it. Nothing on the tree has changed yet.',
          deferred: 'A keeper will come back to it later.', declined: 'A keeper looked at it and didn\'t add it.' };
        st.innerHTML = esc(it.applied_at ? 'It was added to the archive.' : SS[it.status] || 'It arrived safely in the keepers\' list. Nothing on the tree changes until one of them has looked at it.') +
          (it.status === 'needs_clarification' && it.status_note ? '<br><b>The keeper asks:</b> ' + esc(it.status_note) : '');
      }).catch(function () { st.textContent = 'We couldn\'t check just now. Please try again later.'; }).then(function () { c.disabled = false; });
      return;
    }
    fetch(ENDPOINT + '?receipt=' + encodeURIComponent(r), { method: 'GET' }).then(function (x) { return x.json(); }).then(function (j) {
      if (!j || !j.ok || j.found === undefined) throw new Error('server');
      if (!j.found) { st.textContent = 'We can\'t find that reference yet. Please try again later.'; return; }
      st.innerHTML = esc(STATE[j.state] || STATE.waiting) + (j.reply ? '<br><b>The keeper wrote:</b> ' + esc(j.reply) : '');
    }).catch(function () { st.textContent = 'We couldn\'t check just now. Please try again later.'; }).then(function () { c.disabled = false; });
  });
  $$('details[id]').forEach(mine);

  /* ---- Links straight to a question or an office (old #links still work) ---- */
  function openHash() {
    var id = decodeURIComponent(location.hash.slice(1)); if (!id) return;
    if (id.indexOf('ask-') === 0) { openAsk(id); return; }
    openQuestion(id, true);
  }
  var from = params.get('from');
  var startId = params.get('open') || decodeURIComponent(location.hash.slice(1));
  if (from === 'home' || from === 'finds') {   // the photo journey: one link back to where the visitor came from
    var d1 = startId && document.getElementById(startId), l1 = d1 && $('.links', d1), ph1 = d1 && (qdata(d1).ev[0] || {}).f;
    if (l1) {
      var a1 = document.createElement('a'); a1.className = 'mf-back';
      a1.href = from === 'home' ? 'index.html' : 'discoveries.html' + (ph1 && /^(\.\/)?([\w\-]+\/)?[\w.\-]+\.(jpe?g|png|webp)$/i.test(ph1) ? '?photo=' + encodeURIComponent(ph1.replace(/^\.\//, '')) : '');
      a1.textContent = from === 'home' ? 'Back to Home' : 'Back to the photo in Discoveries'; l1.insertBefore(a1, l1.firstChild);
    }
  } else if (from && /^P\d{3}$/i.test(from)) {
    var d0 = startId && document.getElementById(startId);
    var links = d0 && $('.links', d0);
    if (links) { var a = document.createElement('a'); a.href = 'wheel.html?person=' + from.toUpperCase(); a.textContent = 'Back to the Family Wheel'; links.insertBefore(a, links.firstChild); }
  }

  /* ---- One at a time (14 Dec; slimmed 15 Dec, Halley: "family content first, reveal the rest when it's wanted").
     Each question is a big picture (or the records side by side), one question, one answer box, Submit, and
     Previous / Skip. Everything else (records, notes, the full sharing form, who to ask) sits behind
     "More about this question". Swipe left for the next question, right for the one before; the arrow keys and the
     buttons do the same. A swipe only moves between questions: it never sends an answer, and a half-typed answer
     is kept on this device (7 days at most; a shared family computer shouldn't show it for long) until it is sent or cleared. The page remembers the last question
     looked at, so a visitor who comes back carries on there. No scores, no counts on screen. ---- */
  var deckOn = false, deck = [], dpos = 0, more = false, listEl = $('#my-list'), dkEnd = $('#dk-end');
  $$('#dk-acts, #dk-count').forEach(function (x) { x.hidden = true; });
  var stage = document.createElement('div'); stage.id = 'my-stage'; stage.className = 'stg'; stage.hidden = true;
  listEl.parentNode.insertBefore(stage, listEl);
  var stLive = document.createElement('p'); stLive.className = 'my-sr'; stLive.setAttribute('aria-live', 'polite'); listEl.parentNode.insertBefore(stLive, stage);
  var PATH = location.pathname, K_AT = 'ff-myst-at:' + PATH, K_ANS = 'ff-myst-ans:' + PATH + ':', K_DONE = 'ff-myst-sent:' + PATH, KEEP = 7 * 864e5;
  function ls() { try { var s = window.localStorage; s.getItem('x'); return s; } catch (e) { return null; } }
  function getAns(id) {
    var s = ls(); if (!s) return '';
    try { var v = JSON.parse(s.getItem(K_ANS + id) || 'null'); if (!v) return ''; if (Date.now() - v.at > KEEP) { s.removeItem(K_ANS + id); return ''; } return String(v.t || ''); } catch (e) { return ''; }
  }
  function putAns(id, t) { var s = ls(); if (!s) return; try { if (String(t).trim()) s.setItem(K_ANS + id, JSON.stringify({ t: String(t).slice(0, 4000), at: Date.now() })); else s.removeItem(K_ANS + id); } catch (e) {} }
  function sentIds() { try { return JSON.parse(sessionStorage.getItem(K_DONE) || '{}') || {}; } catch (e) { return {}; } }
  function markSent(id) { var m = sentIds(); m[id] = 1; try { sessionStorage.setItem(K_DONE, JSON.stringify(m)); } catch (e) {} }
  // A share link (?share=hiam,berg) hides the other branches with a style rule, not the hidden attribute: they are
  // never put on the card either.
  function shareOff(li) { var S = window.FFShare, k = li.getAttribute('data-b'); return !!(S && S.on && k && S.known.indexOf(k) >= 0 && S.keys.indexOf(k) < 0); }
  function deckIds() { return $$('#my-list > li').filter(function (li) { return !li.hidden && !shareOff(li); }); }
  function cardFirst() {
    try {
      var base = PATH.replace(/[^/]*$/, ''), e = sessionStorage.getItem('ff-entry:' + base), k = 'ff-myst-entry:' + base;
      if (!e || sessionStorage.getItem(k) === e) return false;
      sessionStorage.setItem(k, e); return true;
    } catch (x) { return false; }
  }
  function curD() { var li = deck[dpos]; return li ? $('details', li) : null; }
  function recText(li) {
    var tx = $('.rec-tx', li); if (!tx) return null; var c = tx.cloneNode(true), b = $('b', c), t = b ? b.textContent : '';
    $$('b, .rec-none, .rec-see', c).forEach(function (x) { x.remove(); });
    return { b: t, t: c.textContent.replace(/\s+/g, ' ').trim() };
  }
  function figHtml(d, data) {
    var ev = data.ev || [], imgs = [];
    ev.forEach(function (e, i) { if (e && e.f) imgs.push(i); });
    var photo = !!(data.form && data.form.photo);
    function ph(i, extra) { var e = ev[i]; return '<button type="button" class="stg-ph" data-stg-ev="' + i + '"><img src="' + esc(e.f) + '" alt="' + esc(e.t) + '" /><span class="my-sr">Make it bigger</span>' + (extra || '') + '</button>'; }
    // One big picture. Records with several pages or copies say how many more there are; the viewer shows them all.
    if (imgs.length) return '<div class="stg-fig one">' + ph(imgs[0], !photo && imgs.length > 1 ? '<span class="stg-n">' + imgs.length + ' records</span>' : '') + '</div>';
    // No pictures yet: what the records say, side by side, so the disagreement is plain at a glance.
    var recs = $$('.src > li', d).map(recText).filter(function (r) { return r && (r.b || r.t); }).slice(0, 3);
    if (!recs.length) return '';
    return '<ul class="stg-recs">' + recs.map(function (r) { return '<li><b>' + esc(r.b) + '</b>' + esc(r.t) + '</li>'; }).join('') + '</ul>';
  }
  function backHtml(d) {
    var a = $$('.links a', d).filter(function (x) { return /^Back to /.test(x.textContent); })[0];
    return a ? '<p class="stg-back"><a href="' + esc(a.getAttribute('href')) + '"><span aria-hidden="true">&lsaquo;</span> ' + esc(a.textContent) + '</a></p>' : '';
  }
  function deckShow(focus) {
    if (!deckOn) return;
    deck = deckIds();
    if (dpos > deck.length) dpos = deck.length;
    var end = dpos >= deck.length;
    $$('#my-list > li').forEach(function (li) { li.classList.toggle('dk-off', end || deck[dpos] !== li); li.classList.toggle('dk-on', !end && deck[dpos] === li); });
    dkEnd.hidden = !end || !deck.length;
    stage.hidden = end || !deck.length;
    if (end) { more = false; document.body.classList.remove('stg-more'); stage.innerHTML = ''; if (focus && deck.length) dkEnd.focus(); return; }
    var d = curD(), data = qdata(d), id = d.id;
    if (more !== d.open) { quiet = true; d.open = more; quiet = false; }
    document.body.classList.toggle('stg-more', more);
    var s = ls(); if (s) try { s.setItem(K_AT, id); } catch (e) {}
    var sent = sentIds()[id];
    stage.style.setProperty('--c', d.style.getPropertyValue('--c'));
    stage.innerHTML = backHtml(d) + '<div class="stg-card" role="group" aria-roledescription="question" aria-labelledby="stg-q">' + figHtml(d, data) +
      '<h2 class="stg-q" id="stg-q" tabindex="-1">' + esc($('.q', d).textContent) + '</h2>' +
      '<div class="stg-slot"><form class="stg-ans" data-kind="share" novalidate>' +
        '<label class="my-sr" for="stg-a">Your answer</label><textarea id="stg-a" name="note" rows="2" maxlength="4000" placeholder="Your answer"></textarea>' +
        '<input type="hidden" name="name" value="" /><input type="hidden" name="contact" value="" />' +
        '<input type="text" name="website" tabindex="-1" autocomplete="off" class="my-sr" aria-hidden="true" />' +
        '<p class="mf-err" role="alert" hidden></p>' +
        '<div class="stg-row"><button type="submit" class="btn main mf-go">Submit</button>' +
        '<span class="stg-nav" role="group" aria-label="Move between questions">' +
          '<button type="button" class="btn stg-b" data-stg="prev"' + (dpos ? '' : ' disabled') + '><span aria-hidden="true">&lsaquo;</span><span class="stg-w"> Previous</span><span class="my-sr"> question</span></button>' +
          '<button type="button" class="btn stg-b" data-stg="next">' + (sent ? 'Next' : 'Skip') + '<span class="my-sr"> to the next question</span> <span aria-hidden="true">&rsaquo;</span></button>' +
        '</span></div></form></div>' +
      '<button type="button" class="stg-more-b" aria-expanded="' + more + '" aria-controls="' + esc(id) + '">' + (more ? 'Hide the details' : 'More about this question') + ' <span aria-hidden="true">' + (more ? '&#9652;' : '&#9662;') + '</span></button>' +
      '</div>';
    $$('.stg-ph img', stage).forEach(function (im) { function wide() { if (im.naturalWidth > im.naturalHeight * 2.2) im.parentNode.classList.add('wide'); } if (im.complete) wide(); else im.addEventListener('load', wide); });
    var ta = $('#stg-a', stage); ta.value = getAns(id);
    ta.addEventListener('input', function () { putAns(id, ta.value); });
    var f = $('.stg-ans', stage); probe();   // learn early whether answers can go straight to the keepers
    f.addEventListener('submit', function (e) {
      e.preventDefault();
      var err = $('.mf-err', f); err.hidden = true;
      if (!ta.value.trim()) { err.textContent = 'Type your answer first.'; err.hidden = false; ta.focus(); return; }
      putAns(id, ta.value); probe();
      var slot = f.parentNode, mo = new MutationObserver(function () {
        if (!$('.mf-done', slot)) return; mo.disconnect(); putAns(id, ''); markSent(id);
        var nb = $('[data-stg="next"]', stage); if (nb) nb.firstChild.nodeValue = 'Next';
        var dn = $('.mf-done', slot); var row = document.createElement('p'); row.className = 'stg-row';
        row.innerHTML = '<button type="button" class="btn main" data-stg="next">Next question <span aria-hidden="true">&rsaquo;</span></button>';
        var x = $('.mf-cancel', dn); if (x) x.parentNode.replaceWith(row); else dn.appendChild(row);
      });
      mo.observe(slot, { childList: true, subtree: true });
      send(f, d);
    });
    stLive.textContent = 'Question ' + (dpos + 1) + ' of ' + deck.length + '.';
    saveState(id);
    if (focus) { var h = $('#stg-q', stage); if (h) h.focus({ preventScroll: true }); }
  }
  function deckSync() {
    if (!deckOn) return;
    var cur = deck[dpos], ids = deckIds(), i = cur ? ids.indexOf(cur) : -1;
    deck = ids; dpos = i >= 0 ? i : Math.min(dpos, ids.length); deckShow(false);
  }
  function deckGo(by, how) {
    if (!deck.length) return;
    var to = Math.max(0, Math.min(deck.length, dpos + by)); if (to === dpos) return;
    var od = curD(); if (od && od.open) { quiet = true; od.open = false; quiet = false; }
    dpos = to; more = false;
    if (how && !reduce()) { stage.classList.remove('stg-in-l', 'stg-in-r'); void stage.offsetWidth; stage.classList.add(how === 'left' ? 'stg-in-r' : 'stg-in-l'); }
    deckShow(true);
    var top = stage.hidden ? dkEnd : stage; if (top.getBoundingClientRect().top < headH()) bringIntoView(top, true);
  }
  function setView(v, keep) {
    var was = deckOn, cur = deck[dpos];
    deckOn = v === 'cards';
    document.body.classList.toggle('my-cards', deckOn);
    // Only the other view is offered, as one quiet button.
    $$('.my-view button').forEach(function (b) { var on = b.getAttribute('data-view') === v; b.hidden = on; b.removeAttribute('aria-pressed'); });
    if (!deckOn) {
      stage.hidden = true; dkEnd.hidden = true; document.body.classList.remove('stg-more');
      $$('#my-list > li').forEach(function (li) { li.classList.remove('dk-off', 'dk-on'); });
      // Keep the visitor's place: the question they were on is where the list opens.
      if (was && cur && !cur.hidden) { var sm = $('summary', cur); requestAnimationFrame(function () { bringIntoView(cur, true); if (sm) sm.focus({ preventScroll: true }); }); }
    } else {
      var o = $('details.my[open]'); deck = deckIds();
      if (o && deck.indexOf(o.parentElement) >= 0) { dpos = deck.indexOf(o.parentElement); more = true; }
      else if (keep) { dpos = cur && deck.indexOf(cur) >= 0 ? deck.indexOf(cur) : 0; more = false; }
      else {
        var s = ls(), at = s && s.getItem(K_AT), el = at && document.getElementById(at), i = el ? deck.indexOf(el.parentElement) : -1;
        // A first visit opens on the archive's chosen opening mystery (FF_MYST.first), if it is on the page.
        var f0 = CFG.first && document.getElementById(CFG.first), j = f0 ? deck.indexOf(f0.parentElement) : -1;
        // 16 Dec (Council QC §1): a new card scan or family word (ff-entry, this tab only) opens on the opening mystery,
        // or the first one in the visitor's branches, once per scan; a question saved from an earlier visit doesn't win.
        // Later in the visit, and on any visit without a scan, the saved place is kept as before.
        dpos = cardFirst() ? (j >= 0 ? j : 0) : i >= 0 ? i : j >= 0 ? j : 0; more = false;
      }
      deckShow(false);
    }
    try { var u = new URL(location.href); if (deckOn) u.searchParams.delete('view'); else u.searchParams.set('view', 'list'); history.replaceState(history.state, '', u.pathname + (u.searchParams.toString() ? '?' + u.searchParams.toString() : '') + u.hash); } catch (e) {}
  }
  document.addEventListener('click', function (e) {
    var v = e.target.closest && e.target.closest('.my-view button'); if (v) { setView(v.getAttribute('data-view'), true); if (deckOn) { var h = $('#stg-q', stage); if (h) h.focus(); } return; }
    if (eatClick && e.target.closest && e.target.closest('#my-stage')) return;
    var g = e.target.closest && e.target.closest('[data-stg]');
    if (g) { if (g.getAttribute('data-stg') === 'next') deckGo(1, 'left'); else deckGo(-1, 'right'); return; }
    var m = e.target.closest && e.target.closest('.stg-more-b');
    if (m) { more = !more; deckShow(false); var mb = $('.stg-more-b', stage); if (mb) mb.focus(); return; }
    var p = e.target.closest && e.target.closest('[data-stg-ev]');
    if (p) { var d = curD(); if (d) openViewer(qdata(d).ev, +p.getAttribute('data-stg-ev'), d.style.getPropertyValue('--c'), p); return; }
    var b = e.target.closest && e.target.closest('[data-dk]'); if (!b) return;
    var k = b.getAttribute('data-dk');
    if (k === 'again') { dpos = 0; more = false; deckShow(true); } else if (k === 'list') { setView('list'); var f = $('#my-list > li:not([hidden]) summary'); if (f) f.focus(); }
  });
  // Arrow keys move between questions, except while typing or while the picture viewer is open.
  document.addEventListener('keydown', function (e) {
    if (!deckOn || !vEl.hidden || e.altKey || e.ctrlKey || e.metaKey || e.shiftKey) return;
    if (e.key !== 'ArrowLeft' && e.key !== 'ArrowRight') return;
    var t = e.target; if (t && (t.isContentEditable || /^(INPUT|TEXTAREA|SELECT)$/.test(t.tagName))) return;
    if (t && t !== document.body && !(t.closest && t.closest('#my-stage, #dk-end'))) return;
    e.preventDefault(); if (e.key === 'ArrowRight') deckGo(1, 'left'); else deckGo(-1, 'right');
  });
  // The swipe: only a clearly sideways move on the question card, never one that starts in the answer box.
  var sw = null, eatClick = false;
  stage.addEventListener('pointerdown', function (e) {
    eatClick = false;
    if (!deckOn || e.button || (e.target.closest && e.target.closest('textarea, input, select, .stg-slot'))) return;
    sw = { x: e.clientX, y: e.clientY, id: e.pointerId, drag: false, dx: 0 };
  });
  stage.addEventListener('pointermove', function (e) {
    if (!sw || e.pointerId !== sw.id) return;
    var dx = e.clientX - sw.x, dy = e.clientY - sw.y;
    if (!sw.drag) { if (Math.abs(dy) > 14 && Math.abs(dy) > Math.abs(dx)) { sw = null; return; } if (Math.abs(dx) < 12) return; sw.drag = true; try { stage.setPointerCapture(e.pointerId); } catch (er) {} }
    sw.dx = dx; var c = $('.stg-card', stage); if (c && !reduce()) c.style.transform = 'translateX(' + dx + 'px)';
  });
  function swEnd(e, cancel) {
    if (!sw || (e && e.pointerId !== sw.id)) return; var s = sw; sw = null;
    var c = $('.stg-card', stage); if (c) c.style.transform = '';
    if (!s.drag) return;
    eatClick = true; setTimeout(function () { eatClick = false; }, 350);
    if (cancel) return;
    var w = Math.min(90, stage.offsetWidth * 0.25);
    if (s.dx < -w) deckGo(1, 'left'); else if (s.dx > w) deckGo(-1, 'right');
  }
  stage.addEventListener('pointerup', function (e) { swEnd(e); });
  stage.addEventListener('pointercancel', function (e) { swEnd(e, true); });
  stage.addEventListener('click', function (e) { if (eatClick) { e.preventDefault(); e.stopPropagation(); eatClick = false; } }, true);
  // A question opened some other way (a link, the list) becomes the current one, with its details showing.
  $$('details.my').forEach(function (d) { d.addEventListener('toggle', function () {
    if (!deckOn || quiet) return;
    if (d.open) { deck = deckIds(); var i = deck.indexOf(d.parentElement); if (i >= 0) { dpos = i; more = true; deckShow(false); } }
    else if (d === curD() && more) { more = false; deckShow(false); }
  }); });


  /* ---- Record requests (14 Dec, Halley: "if someone in the family already asked for records, it should be noted").
     Needs submissions script version 9. The page learns only WHICH offices have an open request on this archive, never
     who asked or when. A visitor who has written to an office can say so ("I've sent my request"); the office then shows
     "Someone recently requested this! Stay tuned!" for everyone until there is news, or for 60 days without any. The
     example archive's offices are made up, so it never logs anything. ---- */
  var ARCH = location.pathname.slice(0, location.pathname.lastIndexOf('/') + 1);
  var rqOpen = {}, rqReady = false;
  function rqMark() {
    $$('details.ask[id]').forEach(function (a) {
      var on = !!rqOpen[a.id], sm = $('summary', a), body = $('.ask-body', a), b = $('.rq-badge', sm);
      if (on && !b) { b = document.createElement('span'); b.className = 'rq-badge'; b.textContent = 'Someone recently requested this! Stay tuned!'; $('.meta', sm).appendChild(b); }
      if (!on && b) b.parentNode.removeChild(b);
      if (!body) return;
      var held = $('.rq-held', body);
      if (on && !held && !body.classList.contains('rq-anyway')) {
        held = document.createElement('div'); held.className = 'rq-held';
        held.innerHTML = '<p>Someone in the family has already asked for this record. When it comes, the keepers will add it here. You can still ask too, but you may not need to.</p><button type="button" class="btn rq-anyway-b">Show the steps anyway</button>';
        body.insertBefore(held, body.firstChild); body.classList.add('rq-on');
      }
      if (!on && held) { held.parentNode.removeChild(held); body.classList.remove('rq-on'); }
      var sent = $('.rq-sent', body);
      if (rqReady && !sent) {
        sent = document.createElement('div'); sent.className = 'rq-sent';
        sent.innerHTML = '<button type="button" class="btn rq-open" aria-expanded="false">I’ve sent my request</button>' +
          '<form class="rq-form" hidden novalidate><p>Thank you. We’ll let the family know this record has been asked for, so nobody pays for it twice. We won’t show your name.</p>' +
          '<label class="mf-l">Your name <span class="opt">(optional, only the keepers see it)</span><input type="text" name="name" autocomplete="name" /></label>' +
          '<label class="mf-l">Your email, for one reminder in 30 days if nothing has come <span class="opt">(optional)</span><input type="email" name="contact" autocomplete="email" /></label>' +
          '<input type="text" name="website" tabindex="-1" autocomplete="off" class="my-sr" aria-hidden="true" />' +
          '<p class="mf-err" role="alert" hidden></p><div class="mf-row"><button type="submit" class="btn main">Let the family know</button><button type="button" class="btn rq-x">Close</button></div></form>' +
          '<p class="rq-st" role="status"></p>';
        var src = $('.src-note', body); body.insertBefore(sent, src || null);
      }
    });
  }
  function rqLoad() {
    if (CFG.demo) return;
    fetch(ENDPOINT + '?requests=' + encodeURIComponent(ARCH), { method: 'GET' }).then(function (r) { return r.json(); }).then(function (j) {
      if (!j || !j.ok || !Array.isArray(j.open)) return;
      rqOpen = {}; j.open.forEach(function (id) { rqOpen[String(id)] = 1; }); rqMark();
    }).catch(function () {});
  }
  document.addEventListener('click', function (e) {
    var t = e.target.closest && e.target.closest('.rq-anyway-b, .rq-open, .rq-x'); if (!t) return;
    var body = t.closest('.ask-body');
    if (t.classList.contains('rq-anyway-b')) { body.classList.add('rq-anyway'); body.classList.remove('rq-on'); var h = $('.rq-held', body); if (h) h.parentNode.removeChild(h); var st0 = $('.steps', body); if (st0) { st0.setAttribute('tabindex', '-1'); st0.focus(); } return; }
    var f = $('.rq-form', body), ob = $('.rq-open', body);
    if (t.classList.contains('rq-open')) { f.hidden = !f.hidden; ob.setAttribute('aria-expanded', String(!f.hidden)); if (!f.hidden) f.elements['name'].focus(); return; }
    f.hidden = true; ob.setAttribute('aria-expanded', 'false'); ob.focus();
  });
  document.addEventListener('submit', function (e) {
    var f = e.target; if (!f.classList || !f.classList.contains('rq-form')) return; e.preventDefault();
    var a = f.closest('details.ask'), body = f.closest('.ask-body'), err = $('.mf-err', f), st = $('.rq-st', body), go = $('button[type="submit"]', f);
    var c = f.elements['contact'].value.trim();
    if (c && !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(c)) { err.hidden = false; err.textContent = 'That email doesn’t look right. You can also leave it empty.'; f.elements['contact'].focus(); return; }
    err.hidden = true; go.disabled = true; go.textContent = 'Sending…';
    var li = a.closest('li'), qs = (li && li.getAttribute('data-q') || '').split(' ').filter(Boolean), openQ = $('details.my[open]');
    var q = openQ && qs.indexOf(openQ.id) >= 0 ? openQ.id : (qs[0] || '');
    var body2 = { kind: 'record-request', archive: ARCH, office: a.id, officeName: ($('.who', a) || {}).textContent || '', question: q,
      name: f.elements['name'].value.trim(), contact: c, website: f.elements['website'].value };
    fetch(ENDPOINT, { method: 'POST', headers: { 'Content-Type': 'text/plain;charset=utf-8' }, body: JSON.stringify(body2) })
      .then(function (r) { return r.json(); }).then(function (j) {
        if (!j || !j.ok) throw new Error(j && j.error || 'server');
        f.hidden = true; $('.rq-open', body).hidden = true;
        st.textContent = 'Thank you. The family will see that this record has been asked for.' + (c ? ' If nothing has come in 30 days, we’ll send you one reminder.' : '');
        rqOpen[a.id] = 1; body.classList.add('rq-anyway'); rqMark(); st.focus && st.setAttribute('tabindex', '-1'); st.focus();
      }).catch(function () { go.disabled = false; go.textContent = 'Let the family know'; err.hidden = false; err.textContent = 'That didn’t go through. Please try again in a minute.'; });
  });

  // Search box, ?q= and ?person=. Searching looks through every branch, so nothing found is hidden by a pill.
  var qIn = $('#my-q'), pBox = $('#my-person');
  if (qIn) {
    var qLive = document.createElement('span'); qLive.id = 'my-q-n'; qLive.className = 'my-sr'; qLive.setAttribute('role', 'status'); qIn.parentNode.appendChild(qLive);
    var qT = null;
    qIn.addEventListener('input', function () { clearTimeout(qT); qT = setTimeout(function () { findQ = qIn.value.trim().slice(0, 80); filter(); var o = $('details.my[open]'); saveState(o && !o.parentElement.hidden ? o.id : ''); if (deckOn) { dpos = 0; deckShow(false); } }, 180); });
    qIn.addEventListener('keydown', function (e) { if (e.key === 'Enter') { e.preventDefault(); var f = deckOn ? $('#stg-q') : $('#my-list > li:not([hidden]) summary'); if (f) f.focus(); } });
  }
  function setPerson(pid) {
    findP = pid && PEOPLE[pid] ? pid : '';
    if (pBox) { pBox.hidden = !findP; if (findP) $('b', pBox).textContent = PEOPLE[findP]; }
    var fr = (params.get('from') || '').toUpperCase();   // came from a Wheel card: one way back to it
    if (pBox && findP && /^P\d{3}$/.test(fr) && !$('.my-person-back', pBox)) { var a2 = document.createElement('a'); a2.className = 'my-person-back'; a2.href = 'wheel.html?person=' + fr; a2.textContent = 'Back to the Family Wheel'; pBox.appendChild(a2); }
    filter();
  }
  if (pBox) $('#my-person-x').addEventListener('click', function () { setPerson(''); var o = $('details.my[open]'); saveState(o ? o.id : ''); dpos = 0; deckShow(false); if (qIn) qIn.focus(); });
  if (params.get('q') && qIn) { qIn.value = params.get('q').slice(0, 80); findQ = qIn.value.trim(); }
  setPerson((params.get('person') || '').toUpperCase());
  setView(params.get('view') === 'list' ? 'list' : 'cards');
  if (!CFG.demo && $('details.ask')) probe();
  if (params.get('open')) openQuestion(params.get('open'), true); else openHash();
  window.addEventListener('hashchange', openHash);
})();

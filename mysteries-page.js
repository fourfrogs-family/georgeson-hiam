/* Family Mysteries: shared page behaviour for every archive (13 Dec 2026).
   The same file ships in each archive; tools/mysteries/solve_page.py writes the page around it.
   Branch pills, family lines, Solve a clue, example answers that arrive one at a time (example archive only),
   and "Ask for the record": step-by-step help to write to a record office. Nothing is ever sent or saved by this page. */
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
  function filter() {
    var shown = 0;
    $$('#my-list > li').forEach(function (li) { var on = (!sel.size || sel.has(li.dataset.b)) && onLines(li); li.hidden = !on; if (on) shown++; });
    var none = $('#my-none'); if (!none) return; none.hidden = shown > 0;
    if (!none.dataset.t) none.dataset.t = none.textContent;
    none.textContent = window.FFLines && FFLines.active().length ? 'No open questions about the family lines picked.' : none.dataset.t;
  }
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

  /* ---- Links straight to a question or an office ---- */
  function openHash() {
    var id = decodeURIComponent(location.hash.slice(1)); if (!id) return;
    if (id.indexOf('ask-') === 0) { openAsk(id); return; }
    var d = document.getElementById(id); if (!d || d.tagName !== 'DETAILS') return;
    var li = d.parentElement; if (li.hidden) { sel = new Set(); pills(); filter(); }
    d.open = true; d.scrollIntoView({ block: 'start' });
    var sm = $('summary', d); var f = function () { sm.focus({ preventScroll: true }); };
    requestAnimationFrame(f); if (document.readyState !== 'complete') window.addEventListener('load', function () { requestAnimationFrame(f); }, { once: true });
  }
  var from = new URLSearchParams(location.search).get('from');
  if (from && /^P\d{3}$/i.test(from)) {
    var d0 = location.hash && document.getElementById(decodeURIComponent(location.hash.slice(1)));
    var links = d0 && $('.links', d0);
    if (links) { var a = document.createElement('a'); a.href = 'wheel.html?person=' + from.toUpperCase(); a.textContent = 'Back to the family tree'; links.insertBefore(a, links.firstChild); }
  }
  openHash(); window.addEventListener('hashchange', openHash);
})();

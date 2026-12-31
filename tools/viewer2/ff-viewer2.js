/* FF-VIEWER2-26DEC: written by tools/viewer_round2_26dec.py, identical in every archive. Halley, 26 Dec 2026, every picture viewer:
   - zoom in steps (125, 150, 200, 300 %) with +, − and Fit, never all-or-nothing;
   - a caption is never empty, and never says who is not named (Tag and People already cover who is in a picture);
     a short caption ends with an invitation, "Share some information about this photo", that opens Add something for it;
   - a small red flag in the button row: a note about this picture to the family's review list (no remove button);
   - one picture shown twice (a small and a large copy) is one item.
   Halley, 29 Dec 2026 (BAR-29DEC): one row of buttons, the same in every viewer, at the right:
     Read the text, Highlight, Source, People, Flip, zoom, flag. Every button is always there, in the same place; one that has
     nothing to show for this picture is dimmed (still readable, and announced as unavailable), never taken away.
     People turns into Tag when nobody is named yet; when some are named, "Tag someone else" is under the names.
   Halley, 31 Dec 2026 (FLIP-31DEC): a photograph with writing on its back is one post. "Flip", in the button row beside
     the zoom, turns it to the back and again to the front; dimmed, like every button, when a picture has no back.
     Which pictures have one: photo-sides-data.js, written by tools/photo_sides_31dec.py from tools/photo-sides.json.
   Viewers: Collection and Discoveries (#v-img), the Wheel (#lb-img) and the StoryMap (#lightbox-img). */
(function () {
  if (window.__ffViewer2) return; window.__ffViewer2 = 1;
  var CFG = window.FF_VIEWER2 || {};
  var STEPS = [0, 125, 150, 200, 300];
  var SAME = CFG.same || {};   // small copy -> large copy of the same picture
  var V = [
    { img: 'v-img', cap: 'v-caption', meta: 'v-meta', title: 'v-title', row: function () { return document.querySelector('#viewer .vbtns'); }, own: true },
    { img: 'lb-img', cap: 'lb-caption', meta: 'lb-type', title: 'lb-title', row: function () { var b = document.getElementById('lb-src-btn'); return b && b.parentNode; } },
    { img: 'lightbox-img', cap: 'lightbox-caption', meta: 'lightbox-meta', title: 'lightbox-title', row: function () { var b = document.getElementById('lightbox-src-btn'); return b && b.parentNode; } }
  ];
  var $ = function (id) { return document.getElementById(id); };
  var bare = function (u) { return String(u || '').split('?')[0].split('#')[0].split('/').pop(); };

  /* ---------- captions ---------- */
  // Sentences that only say who is (or is not) in the picture: Tag and People already show that.
  var STOCK = [
    /(?:^|\s)[^.]*\b(?:is|are) in this (?:picture|photo|photograph)\./gi,
    /(?:^|\s)(?:The|Their|Her|His)?\s*(?:other\s)?(?:others?|people|rest|men|women|children|daughters|sons|friends|guests|names)(?: in (?:the|this) (?:picture|photo))? (?:is|are) not (?:named|known|identified)\./gi
  ];
  function clean(t) { t = String(t || ''); STOCK.forEach(function (re) { t = t.replace(re, ' '); }); return t.replace(/\s+/g, ' ').trim(); }
  function isPhoto(meta) { return /photo|portrait|grave|headstone|monument|place|homestead|picture/i.test(meta || ''); }
  function shareHref(f) {
    if (!/^img-[a-z0-9]{6,16}\.(jpg|jpeg|png|webp)$/.test(f) || !CFG.code) return 'add.html';
    return 'add.html?archive=' + CFG.code + '&kind=photo&photo=' + encodeURIComponent(f);
  }
  var SKIP = '.ff2-share, .pc-who, .pc-alt';   // not the caption's own words: the share link, the "People in this photo" list, the other-copy line
  function own(cap) { return [].slice.call(cap.childNodes).filter(function (n) { return n.nodeType === 3 || (n.nodeType === 1 && !n.matches(SKIP)); }); }
  // 06 F-v2-g: in a caption with linked names, cut a stock sentence where it sits, names inside it included, and leave the rest in place
  function cutStock(cap) {
    var nodes = own(cap), full = '', at = [];
    nodes.forEach(function (n) { at.push([n, full.length]); full += n.textContent; });
    var spans = [];
    STOCK.forEach(function (re) { re.lastIndex = 0; var m; while ((m = re.exec(full))) spans.push([m.index, m.index + m[0].length]); });
    if (!spans.length) return false;
    spans.sort(function (x, y) { return y[0] - x[0]; });
    spans.forEach(function (sp) {
      at.slice().reverse().forEach(function (e) {
        var n = e[0], a = e[1], z = a + n.textContent.length;
        if (z <= sp[0] || a >= sp[1] || !n.parentNode) return;
        if (n.nodeType === 1) { if (a >= sp[0] && z <= sp[1]) n.remove(); return; }
        var t = n.nodeValue, i = Math.max(0, sp[0] - a), j = Math.min(t.length, sp[1] - a);
        n.nodeValue = t.slice(0, i) + (i && j < t.length ? ' ' : '') + t.slice(j);
      });
    });
    return true;
  }
  function fixCaption(v) {
    var cap = $(v.cap), img = $(v.img); if (!cap || !img) return;
    var link = cap.querySelector('.ff2-share'), nodes = own(cap);
    var plain = nodes.every(function (n) { return n.nodeType === 3; });
    if (!plain) cutStock(cap);
    var txt = own(cap).map(function (n) { return n.textContent; }).join('');
    var meta = ($(v.meta) || {}).textContent || '', title = (($(v.title) || {}).textContent || '').trim();
    var t = plain ? clean(txt) : txt.replace(/\s+/g, ' ').trim(), year = (meta.match(/\b(1[5-9]\d\d|20\d\d)\b/) || [])[1];
    if (!t && title) t = title.replace(/[.\s]+$/, '') + (year && title.indexOf(year) < 0 ? ', ' + year : '') + '.';
    var src = img.getAttribute('src'), want = t.length < 90 && src ? shareHref(bare(src)) : '';
    var words = 'Share some information about this ' + (isPhoto(meta) ? 'photo' : 'record');
    var textOk = plain ? t === txt.trim() : !!txt.trim() || !t;   // 06 F-v2-a: a caption with linked names is never rebuilt
    if (textOk && (want ? link && link.getAttribute('href') === want && link.textContent === words : !link)) return;   // already right
    if (!textOk) {
      var tx = own(cap).filter(function (n) { return n.nodeType === 3; });
      cap.insertBefore(document.createTextNode(t), tx[0] || cap.firstChild);
      tx.forEach(function (n) { n.remove(); });
    }
    if (link) link.remove();
    if (want) { var a = document.createElement('a'); a.className = 'ff2-share'; a.href = want; a.textContent = words; cap.appendChild(a); }
  }

  /* ---------- zoom in steps ---------- */
  function lvl(img) { return +(img.getAttribute('data-z') || 0); }
  function setLevel(id, z, fx, fy) {
    var img = $(id); if (!img) return;
    var box = img.closest('.zoom-box') || img.parentNode, was = lvl(img);
    z = Math.max(0, Math.min(STEPS.length - 1, z | 0));
    if (fx == null) { fx = was && img.offsetWidth ? (box.scrollLeft + box.clientWidth / 2) / img.offsetWidth : .5; fy = was && img.offsetHeight ? (box.scrollTop + box.clientHeight / 2) / img.offsetHeight : .5; }
    img.setAttribute('data-z', String(z));
    img.classList.toggle('is-zoomed', z > 0);
    if (z && !(z === 1 && img.classList.contains('zoom-family'))) img.style.setProperty('width', STEPS[z] + '%', 'important'); else img.style.removeProperty('width');
    // 06 F-v2-b: a page cap (max-width/max-height) must not stop the steps at the picture's own size
    ['max-width', 'max-height'].forEach(function (k) { if (z) img.style.setProperty(k, 'none', 'important'); else img.style.removeProperty(k); });
    if (z) { img.style.setProperty('height', 'auto', 'important'); img.style.setProperty('flex', 'none', 'important'); } else { img.style.removeProperty('height'); img.style.removeProperty('flex'); }
    box.style.alignItems = z ? 'flex-start' : ''; box.style.justifyContent = z ? 'flex-start' : ''; box.style.overflow = 'auto';
    if (!z) { box.scrollTop = 0; box.scrollLeft = 0; }
    else requestAnimationFrame(function () { box.scrollLeft = img.offsetWidth * fx - box.clientWidth / 2; box.scrollTop = img.offsetHeight * fy - box.clientHeight / 2; });
    sync(id);
  }
  function sync(id) {
    var g = document.querySelector('.ff2-zg[data-for="' + id + '"]'), img = $(id); if (!g || !img) return;
    var z = lvl(img);
    g.querySelector('.ff2-in').disabled = z >= STEPS.length - 1;
    g.querySelector('.ff2-out').disabled = z <= 0;
    var fit = g.querySelector('.ff2-fit'); fit.disabled = z <= 0;
    fit.firstChild.textContent = z ? STEPS[z] + '%' : 'Fit';
    fit.setAttribute('aria-label', z ? 'Zoomed to ' + STEPS[z] + '%. Back to fit' : 'Fit to window');
  }
  function zoomGroup(id) {
    var old = document.querySelector('.zoom-btn[data-zoom-for="' + id + '"]'); if (!old || document.querySelector('.ff2-zg[data-for="' + id + '"]')) return;
    var g = document.createElement('div'); g.className = 'ff2-zg'; g.setAttribute('data-for', id); g.setAttribute('role', 'group'); g.setAttribute('aria-label', 'Zoom');
    g.innerHTML = '<button type="button" class="ff2-in" aria-label="Zoom in"><span aria-hidden="true">+</span></button>' +
      '<button type="button" class="ff2-out" aria-label="Zoom out"><span aria-hidden="true">\u2212</span></button>' +
      '<button type="button" class="ff2-fit"><span>Fit</span></button>';
    old.parentNode.insertBefore(g, old); old.hidden = true; old.style.display = 'none'; old.setAttribute('aria-hidden', 'true'); old.tabIndex = -1;
    var img = $(id);
    g.querySelector('.ff2-in').addEventListener('click', function (e) { e.stopPropagation(); setLevel(id, lvl(img) + 1); });
    g.querySelector('.ff2-out').addEventListener('click', function (e) { e.stopPropagation(); setLevel(id, lvl(img) - 1); });
    g.querySelector('.ff2-fit').addEventListener('click', function (e) { e.stopPropagation(); setLevel(id, 0); });
    sync(id);
  }
  // The Wheel and the StoryMap call these from their own code and from the picture's onclick
  if (typeof window.setDocZoom === 'function') window.setDocZoom = function (id, on) { setLevel(id, on ? 1 : 0); };
  if (typeof window.toggleDocZoom === 'function') window.toggleDocZoom = function (id, ev) {
    var img = $(id); if (!img) return; var z = lvl(img), fx = null, fy = null;
    if (ev && ev.target === img) { var r = img.getBoundingClientRect(); fx = (ev.clientX - r.left) / r.width; fy = (ev.clientY - r.top) / r.height; }
    setLevel(id, z >= STEPS.length - 1 ? 0 : z + 1, fx, fy);
  };

  // Family Mysteries draws its own viewer and asks for the same zoom steps here
  window.FFViewer2 = { level: setLevel, step: function (id, ev) {
    var img = $(id), z = lvl(img), fx = null, fy = null;
    if (ev && ev.target === img) { var r = img.getBoundingClientRect(); fx = (ev.clientX - r.left) / r.width; fy = (ev.clientY - r.top) / r.height; }
    setLevel(id, z >= STEPS.length - 1 ? 0 : z + 1, fx, fy);
  } };

  /* ---------- the red flag ---------- */
  var FLAG = '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 21V4"/><path d="M5 4h11l-2 4 2 4H5" fill="currentColor"/></svg>';
  function flagButton(v) {
    var row = v.row(); if (!row || row.querySelector('.ff2-flag')) return;
    var b = document.createElement('button'); b.type = 'button'; b.className = 'zoom-btn ff2-flag';
    b.setAttribute('aria-label', 'Flag this picture'); b.title = 'Flag this picture: tell us if something seems wrong';
    b.innerHTML = FLAG + '<span class="ff2-sr">Flag this picture</span>';
    b.addEventListener('click', function (e) {
      e.stopPropagation();
      var img = $(v.img), f = bare(img && img.getAttribute('src')), title = (($(v.title) || {}).textContent || '').trim();
      if (window.FFFeedback) window.FFFeedback.open({ heading: 'Flag this picture', back: b,
        intro: 'Tell us anything that seems wrong. We read every note, and nothing changes until it has been checked.',
        label: 'What seems wrong', hint: 'For example: a wrong name or date, or a picture that does not belong here.',
        about: 'Flag · ' + (title || '') + (/^img-[a-z0-9]{6,16}\.(jpg|jpeg|png|webp)$/.test(f) ? (title ? ' · ' : '') + f : '') });   // 06 L-v2-i: never a data: URL
      else location.href = shareHref(f);
    });
    row.appendChild(b);
  }

  /* ---------- the button row (BAR-29DEC) ----------
     The pages and their tools still say what a picture has, each in its own way (hidden, display:none, disabled, .hl-none).
     This reads that and never writes it, so those tools stay as they are; the buttons move into one row of their own. */
  var SLOTS = [['read', '#v-read-btn,#lb-read-btn,#lightbox-read-btn'], ['hl', '#v-hl-btn,.hl-btn,.ff-hl-btn'], ['src', '#v-src-btn,#lb-src-btn,#lightbox-src-btn'],
    ['ppl', '#v-ppl-btn,#lb-ppl-btn,#lightbox-ppl-btn'], ['tag', '#v-tag-btn'], ['flip', '.ff2-flip'], ['big', '#v-zoom-btn'], ['old', '.zoom-btn[data-zoom-for]'], ['zg', '#v-zg,.ff2-zg'], ['flag', '.ff2-flag']];
  function slotOf(el) { for (var i = 0; i < SLOTS.length; i++) if (el.matches(SLOTS[i][1])) return i; return -1; }   // -1: something only a few pictures have; it goes first, so nothing else moves
  function has(b) { return !!b && !b.hidden && !b.disabled && b.style.display !== 'none' && b.style.visibility !== 'hidden' && !b.classList.contains('hl-none'); }
  function put(el, k, val) { if (val == null) { if (el.hasAttribute(k)) el.removeAttribute(k); } else if (el.getAttribute(k) !== val) el.setAttribute(k, val); }
  function bar(v) {
    var old = v.row(); if (!old) return;
    v.box = document.getElementById(v.own ? 'viewer' : v.img === 'lb-img' ? 'lightbox-modal' : 'photo-lightbox');   // every control of this viewer, wherever it was (one zoom group still floated on the picture)
    var el = document.createElement('div'); el.className = 'ff2-bar'; el.setAttribute('role', 'group'); el.setAttribute('aria-label', 'Picture buttons');
    if (v.own) old.parentNode.insertBefore(el, old.nextSibling); else old.appendChild(el);
    var extras = [];   // "Help name the faces" and "At the same table", which only a few pictures have: they sit with the words, so the picture and the row keep their size (Halley, 30 Dec)
    function gather() {
      [].slice.call((v.box || old).querySelectorAll('.zoom-btn, #v-zg, .ff2-zg')).forEach(function (b) { if (b.parentNode !== el && !b.parentNode.closest('.ff2-bar') && extras.indexOf(b) < 0) el.appendChild(b); });
      [].forEach.call(el.querySelectorAll('#v-name-btn,#v-hh-btn'), function (b) { if (v.own && $(v.cap)) extras.push(b); });
      extras.forEach(function (b) { var c = $(v.cap); if (c.contains(b)) return; b.classList.add('ff2-x'); c.insertBefore(b, c.clientWidth >= 600 ? c.firstChild : null); });   // beside the first words on a computer, after them on a phone
      var now = [].slice.call(el.children), want = now.slice().sort(function (a, b) { return slotOf(a) - slotOf(b) || now.indexOf(a) - now.indexOf(b); });
      if (want.some(function (b, i) { return b !== now[i]; })) want.forEach(function (b) { el.appendChild(b); });
      now.forEach(function (b) { var i = slotOf(b); put(b, 'data-ff2', i < 0 ? 'more' : SLOTS[i][0]); });
    }
    function get(k) { return el.querySelector('[data-ff2="' + k + '"]'); }
    function state() {
      gather();
      ['read', 'hl', 'src', 'ppl', 'flip'].forEach(function (k) {
        var b = get(k); if (!b) return; var on = has(b);
        put(b, 'aria-disabled', on ? null : 'true'); put(b, 'tabindex', on ? null : '-1'); put(b, 'aria-hidden', null);
        if (k === 'ppl' && !on && b.lastChild.textContent !== ' People') b.lastChild.textContent = ' People';   // never "People 0"
      });
      var pb = get('ppl'), pt = pb ? pb.textContent.trim() : '';
      if (/^People/.test(pt)) put(pb, 'aria-label', pb.getAttribute('aria-disabled') ? 'People, no one named yet' : pt + ' in this picture');   // the spoken name starts with the words on the button
      var ppl = get('ppl'), tag = get('tag'), can = !!tag && !tag.hidden, tagging = can && tag.getAttribute('aria-pressed') === 'true';
      var art = $('v-art'), typed = !!art && !art.hidden && has(get('big'));
      put(el, 'data-who', can && (tagging || !has(ppl)) ? 'tag' : 'ppl');
      put(el, 'data-zoom', typed ? 'big' : 'zg');   // a typed newspaper article has Bigger text where a picture has zoom
      // some people are named already: Tag waits under their names
      var names = ppl && ((v.own && ($(v.cap) || el).querySelector('.pc-who:not(.pc-which)')) || (ppl.getAttribute('aria-expanded') === 'true' ? $(v.img.split('-')[0] + '-tx') : null));
      var more = v.box && v.box.querySelector('.ff2-more');
      if (more && !(can && names && names.contains(more))) { more.remove(); more = null; }
      if (can && names && !more && has(ppl)) {
        more = document.createElement('button'); more.type = 'button'; more.className = 'ff2-more'; more.textContent = 'Tag someone else';
        more.addEventListener('click', function (e) { e.stopPropagation(); if (tag.getAttribute('aria-pressed') !== 'true') tag.click(); state(); tag.focus({ preventScroll: true }); });
        names.appendChild(more);
      }
      fit();
    }
    el.addEventListener('click', function (e) { if (e.target.closest('[aria-disabled="true"]')) { e.preventDefault(); e.stopPropagation(); } }, true);
    state();
    var opt = { childList: true, subtree: true, attributes: true, attributeFilter: ['hidden', 'style', 'disabled', 'class', 'aria-pressed', 'aria-expanded', 'aria-hidden', 'tabindex'] };
    new MutationObserver(state).observe(el, opt);
    new MutationObserver(state).observe(old, { childList: true });
    var cap = $(v.cap); if (cap && v.own) new MutationObserver(state).observe(cap, { childList: true });
    function fit() {
      if (!el.clientWidth) return;
      el.classList.toggle('is-narrow', el.clientWidth < 800);   // phones, small tablets, the newspaper side column: two fixed rows
      el.classList.toggle('is-tiny', el.clientWidth < 480);   // words only, so every word fits
      el.classList.toggle('is-mini', el.clientWidth < 325);   // a 320 phone, or a phone with Bigger text: three fixed rows
      var need = 0; [].forEach.call(el.children, function (b) { if (b.offsetWidth) need += b.offsetWidth + 8; });
      el.classList.toggle('is-two', need - 8 > el.clientWidth);   // the few pictures with an extra button that does not fit: it goes on a line above, the rest stay put
    }
    if (window.ResizeObserver) new ResizeObserver(fit).observe(el); window.addEventListener('resize', fit); fit();
  }

  /* ---------- one picture shown twice ---------- */
  function sameCopies() {
    if (!Object.keys(SAME).length) return;
    var key = function (x) { return x && bare(x.f || x.u || x.url); };
    var cap = function (x) { return x && (x.c || x.caption) || ''; };
    function fold(list, get) {   // keep the large copy, carry the small copy's caption to it, drop the small copy
      var have = {}; list.forEach(function (x) { var k = key(get(x)); if (k) have[k] = get(x); });
      return list.filter(function (x) {
        var d = get(x), k = key(d), big = SAME[k];
        if (big && have[big]) { var B = have[big]; if (!cap(B) && cap(d)) { if ('caption' in B || B.url) B.caption = cap(d); else B.c = cap(d); } return false; }
        return true;
      });
    }
    if (typeof window.getImages === 'function') { var gi = window.getImages; window.getImages = function (p) { return fold(gi.apply(this, arguments), function (x) { return x; }); }; }
    if (typeof window.openDocs === 'function') { var od = window.openDocs; window.openDocs = function (list, pos) {
      var docs = typeof DOCS !== 'undefined' ? DOCS : [], get = function (i) { return typeof i === 'number' ? docs[i] : i; };
      var tapped = list[pos || 0], t = get(tapped), out = fold(list.slice(), get);
      if (out.indexOf(tapped) < 0 && t) { var big = SAME[key(t)]; tapped = out.filter(function (i) { return key(get(i)) === big; })[0]; }
      return od.call(this, out, Math.max(0, out.indexOf(tapped)));
    }; }
    if (typeof window.docWords === 'function') { var dw = window.docWords; window.docWords = function (list) { var docs = typeof DOCS !== 'undefined' ? DOCS : []; return dw.call(this, fold(list.slice(), function (i) { return typeof i === 'number' ? docs[i] : i; })); }; }
  }

  /* ---------- front and back (FLIP-31DEC) ---------- */
  var SIDES = (window.FF_SIDES || {}).posts || {}, FRONT = {};   // front file -> {back, alt, say, note, whole}; back file -> front file
  Object.keys(SIDES).forEach(function (f) { FRONT[SIDES[f].back] = f; });
  function still() { return document.documentElement.classList.contains('ff-calm') || (window.matchMedia && matchMedia('(prefers-reduced-motion:reduce)').matches); }
  function flipper(v) {
    var img = $(v.img), row = v.row(); if (!img || !row) return;
    var b = document.createElement('button'); b.type = 'button'; b.className = 'zoom-btn ff2-flip'; b.hidden = true;
    b.innerHTML = '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 12a8 8 0 0 1 14-5.300L20 9M20 4v5h-5M20 12a8 8 0 0 1-14 5.300L4 15M4 20v-5h5"/></svg><span> Flip</span>';
    var say = document.createElement('span'); say.className = 'ff2-sr'; say.setAttribute('role', 'status');
    row.appendChild(b); row.parentNode.insertBefore(say, row);
    var turning = 0, mine = false, alt = '', box = $(v.own ? 'viewer' : v.img === 'lb-img' ? 'lightbox-modal' : 'photo-lightbox');
    function side() { var f = bare(img.getAttribute('src')); return SIDES[f] ? [f, false] : FRONT[f] ? [FRONT[f], true] : null; }
    var asked = false;
    function state() {
      var s = side(), want = v.own && (window.FF_SIDES || {}).open;
      if (want && !asked && s) {   // an old link to the picture of both backs opens on the back
        asked = true; if (s[0] === want && !s[1]) { alt = img.alt || SIDES[want].title; img.src = img.getAttribute('src').replace(s[0], SIDES[want].back); s = side(); }
      }
      if (s && s[1]) setTimeout(function () { var n = side(); if (n && n[1]) put(img, 'alt', SIDES[n[0]].alt); }, 0);   // after a page's own alt text
      else if (!mine) say.textContent = '';
      mine = false; b.hidden = !s; box.classList.toggle('ff2-back', !!(s && s[1]));
      if (!s) { turning++; img.classList.remove('ff2-turn'); say.textContent = ''; put(b, 'aria-label', 'Flip, no picture of the back'); return; }
      put(b, 'aria-label', s[1] ? 'Flip to the front' : 'Flip to the back');
      if (!s[1]) { new Image().src = img.getAttribute('src').replace(s[0], SIDES[s[0]].back); }   // ready before it is asked for
    }
    function flip() {
      var s = side(); if (!s) return; var d = SIDES[s[0]], me = ++turning, from = img.getAttribute('src'), to = from.replace(s[1] ? d.back : s[0], s[1] ? s[0] : d.back);
      function swap() {
        if (!s[1]) alt = img.alt;
        setTo(0); mine = true; img.src = to; img.alt = s[1] ? alt : d.alt;
        say.textContent = s[1] ? 'The front' : 'The back. ' + d.say;
      }
      if (still()) { swap(); return; }
      setTo(0); img.classList.add('ff2-turn');
      setTimeout(function () {
        if (me !== turning || img.getAttribute('src') !== from) { img.classList.remove('ff2-turn'); return; }   // another picture was opened meanwhile
        swap(); var open = function () { if (me === turning) requestAnimationFrame(function () { img.classList.remove('ff2-turn'); }); };
        if (img.decode) img.decode().then(open, open); else open();
      }, 170);
    }
    function setTo(z) { if (lvl(img) || z) { if (v.own && $('v-zfit')) $('v-zfit').click(); else setLevel(v.img, z); } }
    b.addEventListener('click', function (e) { e.stopPropagation(); flip(); });
    // names are pinned to the face, so Tag turns the picture to its front first
    document.addEventListener('click', function (e) {
      var s = side(), g = s && s[1] && e.target.closest && e.target.closest('#v-tag-btn'); if (!g) return;
      e.preventDefault(); e.stopPropagation(); turning++; img.src = img.getAttribute('src').replace(SIDES[s[0]].back, s[0]); img.alt = alt;
      setTimeout(function () { g.click(); }, 50);   // the tagger starts afresh for each picture, so ask it once it has seen the front
    }, true);
    new MutationObserver(state).observe(img, { attributes: true, attributeFilter: ['src'] });
    // Source says where the two sides come from, with the untouched pictures
    var tx = $(v.img.split('-')[0] + '-tx'), sb = $(v.img.split('-')[0] + '-src-btn');
    if (tx && sb) new MutationObserver(function () {
      var s = side(), d = s && SIDES[s[0]]; if (!d || !d.whole || sb.getAttribute('aria-expanded') !== 'true' || !tx.firstChild || tx.querySelector('.ff2-whole')) return;
      var dir = img.getAttribute('src').replace(/[^\/]*$/, ''), p = document.createElement('p'); p.className = 'ff2-whole plain'; p.appendChild(document.createTextNode(d.note + ' '));
      d.whole.forEach(function (w, i) { if (i) p.appendChild(document.createTextNode(' \u00b7 ')); var a = document.createElement('a'); a.href = dir + w[0]; a.textContent = w[1]; p.appendChild(a); });
      tx.appendChild(p);
    }).observe(tx, { childList: true, attributes: true });
    state();
  }

  var CSS = '#v-img,#lb-img,#lightbox-img{transition:transform .17s ease-in}.ff2-turn{transform:perspective(1400px) rotateY(90deg)!important}' +
    'html.ff-calm :is(#v-img,#lb-img,#lightbox-img){transition:none}@media (prefers-reduced-motion:reduce){#v-img,#lb-img,#lightbox-img{transition:none}}' +
    '.ff2-back .pt-layer{display:none!important}.ff2-whole a{color:inherit;text-decoration:underline;text-underline-offset:2px}' +
    '.ff2-share{display:block;margin-top:.3em;font-style:italic;font-weight:400;color:#756b78;text-decoration:underline;text-decoration-thickness:1px;text-underline-offset:2px}' +
    '.ff2-share:hover,.ff2-share:focus-visible{color:#2a1a2c}' +
    '.ff2-zg{display:inline-flex;flex:none;align-items:stretch;border:1px solid #2a1a2c;border-radius:999px;background:#fff;overflow:hidden}' +
    '.ff2-zg button{min-height:36px;min-width:40px;padding:0 10px;border:0;border-left:1px solid #d9d0bf;background:transparent;color:#2a1a2c;font:600 15px/1 Inter,system-ui,sans-serif;cursor:pointer;display:flex;align-items:center;justify-content:center}' +
    '.ff2-zg button:first-child{border-left:0}.ff2-zg button span{font-size:15px}.ff2-zg .ff2-fit span{font-size:15px;min-width:2.9em;text-align:center}' +
    '.ff2-zg button:hover:not(:disabled){background:#f4efe4}.ff2-zg button:disabled{color:#8a8290;cursor:default}.ff2-zg button:focus-visible{outline:3px solid #351f38;outline-offset:-3px}' +
    '.ff2-flag{color:#b3261e!important;justify-content:center;min-width:40px!important;min-height:36px!important}.ff2-flag svg{width:16px;height:16px}.ff2-flag:hover{background:#fdecea!important}' +
    '.ff2-sr{position:absolute!important;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0);white-space:nowrap}' +
    '#lightbox-caption,#photo-lightbox #pt-with{order:-1}' +   /* StoryMap: the caption sits right under the picture; Tag joins the button row */
    '@media (pointer:coarse){.ff2-zg button,.ff2-flag{min-height:44px!important;min-width:44px!important}}' + BARCSS();
  function BARCSS() {
    var B = ':is(.ff2-bar,#a#a#a#a)', S = function (k) { return B + '>[data-ff2="' + k + '"]'; };   // :is() lifts these above the older per-viewer rules
    return B + '{display:flex!important;flex:1 1 100%;width:100%;box-sizing:border-box;flex-wrap:wrap;justify-content:flex-end;align-items:center;gap:8px}' +
      B + '>*{order:0!important;margin:0!important;grid-row:auto!important}' +
      B + '>.zoom-btn{display:inline-flex!important;visibility:visible!important;align-items:center;justify-content:center;min-height:44px!important;min-width:0;padding:0 13px!important;box-sizing:border-box;opacity:1!important}' +
      S('more') + '[hidden]{display:none!important}' +
      B + '>:is([data-ff2="ppl"],[data-ff2="tag"]){min-width:122px!important}' +   // one slot: People 12, Tag and Done are the same width
      B + '[data-who="ppl"]>[data-ff2="tag"],' + B + '[data-who="tag"]>[data-ff2="ppl"],' + B + '[data-zoom="zg"]>[data-ff2="big"],' + B + '[data-zoom="big"]>[data-ff2="zg"],' + S('old') + '{display:none!important}' +
      S('flip') + '{min-width:80px!important}' + S('big') + '{min-width:155px!important}' + S('zg') + '{display:inline-flex!important;visibility:visible!important;position:static!important;flex:none;align-items:stretch;border:1px solid #2a1a2c!important;border-radius:999px!important;background:#fff!important;box-shadow:none!important;overflow:hidden}' +
      S('zg') + '>button{min-height:42px!important;min-width:44px!important;padding:0 10px;border-left-color:#d9d0bf;color:#2a1a2c;font:600 15px/1 Inter,system-ui,sans-serif}' + S('zg') + '>button:last-child{min-width:65px!important}' +
      S('zg') + ' .zl{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0);white-space:nowrap}' +
      S('flag') + '{min-width:44px!important;padding:0!important}' +
      B + ' [aria-disabled="true"],' + B + ' button:disabled{color:#756b78!important;background:#fff!important;cursor:default!important}' + B + '>[aria-disabled="true"]{border-color:#cdc4cb!important}' +
      B + '>.zoom-btn:focus-visible{outline:3px solid #351f38;outline-offset:2px}' +
      B + '.is-narrow{display:grid!important;grid-template-columns:repeat(12,minmax(0,1fr));gap:6px}' +
      B + '.is-narrow>.zoom-btn{width:100%;min-width:0!important;padding:0 4px!important;grid-column:span 4!important;white-space:nowrap}' + B + '.is-narrow>.zoom-btn>svg{flex:none}' +
      B + '.is-narrow>[data-ff2="more"]{grid-column:1/-1!important}' + B + '.is-narrow>[data-ff2="read"]{grid-column:span 5!important}' + B + '.is-narrow>[data-ff2="src"]{grid-column:span 3!important}' +
      B + '.is-narrow>:is([data-ff2="ppl"],[data-ff2="tag"]){grid-column:span 3!important;min-width:0!important}' + B + '.is-narrow>[data-ff2="flip"]{grid-column:span 2!important;min-width:0!important}' + B + '.is-narrow>:is([data-ff2="zg"],[data-ff2="big"]){grid-column:span 5!important;width:100%}' + B + '.is-narrow>[data-ff2="zg"]>button{flex:1 1 0;min-width:0!important;padding:0 4px}' + B + '.is-narrow>[data-ff2="flag"]{grid-column:span 2!important}' +
      B + '.is-tiny>.zoom-btn:not(.ff2-flag)>svg{display:none!important}' + S('flag') + '>svg{display:block!important;width:16px;height:16px}' +
      B + '.is-mini>:is([data-ff2="read"],[data-ff2="hl"]){grid-column:span 6!important}' + B + '.is-mini>[data-ff2="src"]{grid-column:span 4!important}' + B + '.is-mini>:is([data-ff2="ppl"],[data-ff2="tag"]){grid-column:span 5!important}' + B + '.is-mini>[data-ff2="flip"]{grid-column:span 3!important}' + B + '.is-mini>:is([data-ff2="zg"],[data-ff2="big"]){grid-column:span 9!important}' + B + '.is-mini>[data-ff2="flag"]{grid-column:span 3!important}' +
      // Bigger text draws a quarter larger, so 36 is still a 45 px button; three rows then take little more room than two did (not on the Wheel or Map, whose viewers undo that enlarging)
      'html.ff-big #viewer ' + B + '.is-mini{gap:5px}html.ff-big #viewer ' + B + '.is-mini>.zoom-btn,html.ff-big #viewer ' + B + '.is-mini>[data-ff2="zg"]>button{min-height:36px!important}' +
      // where Bigger text makes the viewer taller than the screen, the row stays in view and the words scroll behind it
      '@media (max-width:640px){html.ff-big #viewer,html.ff-big #viewer .vbox{scrollbar-gutter:stable}}' +   // a scroll bar that comes and goes would push the buttons sideways
      'html.ff-big #viewer:not(.np) ' + B + '.is-narrow{position:sticky;bottom:10px;z-index:4;background:var(--parch,#f7f3ec);box-shadow:0 0 0 6px var(--parch,#f7f3ec),0 8px 0 6px var(--parch,#f7f3ec)}' +
      // Family Mysteries on a computer: one height for every picture, so the row under it never moves
      '@media (min-width:641px){#viewer.ff2-my .vbox{height:min(92vh,860px)}#viewer.ff2-my .zoom-box{flex:1 1 0;min-height:120px}}' +
      '#viewer .vbar>.vbtns{display:none!important}' +
      B + ' .pt-dt{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0);white-space:nowrap}' +
      B + '.is-two:not(.is-narrow)::before{content:"";flex:0 0 100%;order:1}' + B + '.is-two:not(.is-narrow)>:not([data-ff2="more"]){order:2!important}' +
      // tagging on a phone: the photo gets the room, and Done stays in reach
      '@media (max-width:640px){#viewer.pt-on.pt-on .vbar{display:flex!important}#viewer.pt-on .vbar>:not(.ff2-bar){display:none!important}#viewer.pt-on ' + B + '>:not([data-ff2="tag"]){display:none!important}#viewer.pt-on ' + B + '>[data-ff2="tag"]{grid-column:1/-1!important}}' +
      '@media (min-width:1000px){#viewer.np ' + B + '{grid-column:2!important;grid-row:4!important;padding:12px 20px 14px;border-top:1px solid var(--hair,#d9d0bf)}}' +
      '.zoom-btn.ff2-x{margin:6px 8px 2px 0!important}@media (min-width:641px){.zoom-btn.ff2-x{float:right;margin:2px 4px 6px 14px!important}}.zoom-btn.ff2-x[hidden]{display:none!important}' +
      '.ff2-more{display:inline-flex;align-items:center;min-height:44px;margin:4px 0 0;padding:0 13px;border:1px solid #2a1a2c;border-radius:999px;background:#fff;color:#2a1a2c;font:600 15px/1 Inter,system-ui,sans-serif;cursor:pointer}.ff2-more:hover{background:#f4efe4}.ff2-more:focus-visible{outline:3px solid #351f38;outline-offset:2px}' +
      '@media (forced-colors:active){' + B + ' [aria-disabled="true"],' + B + ' button:disabled{color:GrayText!important;border-color:GrayText!important}}';
  }
  // 06 L-v2-d: Escape on the flag card closes only the card, not the viewer underneath
  window.addEventListener('keydown', function (e) { if (e.key === 'Escape' && document.querySelector('dialog.fffd[open]')) e.stopPropagation(); }, true);
  function start() {
    var st = document.createElement('style'); st.id = 'ff-viewer2-css'; st.textContent = CSS; document.head.appendChild(st);
    sameCopies();
    V.forEach(function (v) {
      var img = $(v.img), cap = $(v.cap); if (!img || !cap) return;
      var myst = !!$('v-wrong-btn');   // Family Mysteries: its captions belong to the question, and its flag opens the question's own form
      if (myst) $('viewer').classList.add('ff2-my');
      zoomGroup(v.img);   // Collection and Discoveries have a zoom group of their own, so nothing is added there
      flagButton(v);
      flipper(v);
      bar(v);
      var run = function () { if (!myst) fixCaption(v); sync(v.img); };
      new MutationObserver(run).observe(img, { attributes: true, attributeFilter: ['src'] });
      new MutationObserver(run).observe(cap, { childList: true, characterData: true, subtree: true });
      run();
    });
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', start); else start();
})();

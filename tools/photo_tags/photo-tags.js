/* Tag people in a photo, inside the Finds picture viewer (Halley, 14 Dec 2026; reworked to her screen recording the same day).
   The same file is in georgeson-hiam, harris-ledford-archive and mustermann-vandersample (source: tools/photo_tags/photo-tags.js;
   installed by tools/photo_tags_14dec.py, which also writes photo-tags-data.js). Change all three together.

   How it works, as in her recording:
   - "Tag" sits on the photo, top right. Press it, then click a person: a square marks the spot and a box opens right
     under it with a "Type any name" field. Names show at once (people linked to the photo first, then people of that
     branch who were alive that year) and narrow as you type.
   - Choosing a name puts a name label on the photo at that spot, straight away. Click the next person to tag them too.
     Your own labels have an x to take them off. Labels show while tagging and when the pointer is over the photo;
     "With ..." under the caption names the keeper-approved people.
   - Each name goes to the keepers as a suggestion (the existing Code.gs v8 feedback intake, FF reference). Others see a
     name only after a keeper approves it; tools/photo_tags_14dec.py then adds the photo to that person's pictures.
     Being in a photo adds a picture only, never an event in their life.

   Privacy: suggestions come only from the people this archive already shows (DISCOVERY_PEOPLE, which leaves out anyone
   who may be living), narrowed to the shared branches on a ?share= link. A typed name goes to the keepers and stays on
   this device as the tagger's own label; nobody else sees it. */
(function () {
  /* 19 Dec 2026 (Halley: "the tag option should also appear in carousel view and ideally on any carousel sitewide that
     shows a photo where we don't know everyone in it"): the same tagger runs in each site picture viewer. Finds keeps
     Tag on every album photo (FF_ALBUM); a page without the album (Family Mysteries, the Wheel, StoryMap) offers Tag
     only on photos with people nobody has named yet (FF_TAGS.unk: the photos with people nobody has named).
     Viewers: [box, picture, caption]. The first one on the page is used. */
  var T = window.FF_TAGS, VIEWERS = [['viewer', 'v-img', 'v-caption'], ['lightbox-modal', 'lb-img', 'lb-caption'], ['photo-lightbox', 'lightbox-img', 'lightbox-caption']], V = null, IMG = null, CAP = null;
  VIEWERS.some(function (v) { var a = document.getElementById(v[0]), b = document.getElementById(v[1]), c = document.getElementById(v[2]); if (a && b && c && a.contains(b)) { V = a; IMG = b; CAP = c; return true; } return false; });
  var PHOTOS = window.FF_ALBUM || (T && T.unk) || [];
  if (!T || !V || !IMG || !PHOTOS.length) return;
  var ENDPOINT = T.ep, EMAIL = 'ribbit@fourfrogs.family', BOX = IMG.parentNode, VB = V.querySelector('.vbox') || V.firstElementChild;
  if (getComputedStyle(BOX).display === 'contents') BOX = BOX.parentNode;   // the Wheel's picture sits in a display:contents crop wrapper
  VB.classList.add('pt-vb');
  function shut() { return V.hidden || V.classList.contains('hidden'); }
  function $(s, r) { return (r || document).querySelector(s); }
  function $$(s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); }
  function esc(s) { return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]; }); }
  function norm(t) { return String(t).toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g, '').replace(/["“”]/g, ''); }
  /* ---- Finding a person by any name they went by (Halley, 19 Dec 2026: "Known nicknames should surface the right
     people"). A search word matches the start of any word of the recorded name, a nickname in quotes, a usual short
     form of the first name (Margaret: Peggy, Maggie), another name the tree records (married names, other spellings),
     or a word one letter off ("Margret"). Every word typed must match. Same block in mysteries-page.js and photo-tags.js. ---- */
  var FF_NICK = { margaret: ['peggy', 'peg', 'maggie', 'meg', 'madge', 'daisy', 'greta', 'gretchen'], elizabeth: ['betsy', 'betty', 'beth', 'bess', 'bessie', 'liz', 'lizzie', 'eliza', 'libby', 'elsie'],
    mary: ['polly', 'molly', 'mamie', 'mae', 'maria', 'marie'], catherine: ['kate', 'kitty', 'katie', 'cathy'], katherine: ['kate', 'kitty', 'katie', 'kathy'], katharina: ['kate', 'katie', 'katrina'],
    william: ['bill', 'billy', 'will', 'willie'], robert: ['bob', 'bobby', 'rob', 'bert'], richard: ['dick', 'rick'], henry: ['hank', 'harry'], john: ['jack', 'johnny'], johann: ['john', 'hans'],
    james: ['jim', 'jimmy', 'jamie'], charles: ['charlie', 'chuck'], edward: ['ed', 'ted', 'ned', 'eddie'], leonard: ['len', 'lenny'], walter: ['walt'], thomas: ['tom', 'tommy'],
    joseph: ['joe', 'joey'], josef: ['joe'], dorothy: ['dot', 'dolly', 'dottie'], sarah: ['sally', 'sadie'], susan: ['sue', 'susie'], frances: ['fanny', 'fran'], martha: ['patsy', 'mattie'],
    abigail: ['abby', 'nabby'], wilhelmina: ['minnie', 'mina'], johanna: ['jenny', 'hanna'], kirsten: ['kate'], benjamin: ['ben'], samuel: ['sam'], theodore: ['ted', 'teddy'],
    frederick: ['fred', 'freddie'], albert: ['al', 'bert'], alfred: ['alf', 'fred'], rebecca: ['becky'], patricia: ['pat', 'patty'], barbara: ['barb'], helen: ['nell', 'nellie'],
    eleanor: ['nell', 'nellie', 'ellie'], ellen: ['nell', 'nellie'], isabella: ['bella'], virginia: ['ginny'], lucinda: ['lucy', 'cindy'], anna: ['annie'], amelia: ['emily', 'millie'],
    emilia: ['amelia', 'emily'], antonia: ['toni'], clifford: ['cliff'], donald: ['don', 'donnie'], clitus: ['cletus'], leonardo: ['leo'], lawrence: ['larry'], raymond: ['ray'] };
  // NAMES-SCRIPTS-01JAN: every script keeps its letters and marks (the vowel signs in கமலா, the dots that turn か into が)
  var NM_ODD = { 'ø': 'o', 'æ': 'ae', 'œ': 'oe', 'ß': 'ss', 'ł': 'l', 'đ': 'd', 'ð': 'd', 'þ': 'th', 'ı': 'i' };
  var NM_CJK = /^[\p{Script=Han}\p{Script=Hiragana}\p{Script=Katakana}\p{Script=Hangul}]/u;   // often written with no space between the names
  function nmIn(w, x) { var i = x.indexOf(w); return i === 0 || (i > 0 && NM_CJK.test(w)); }
  function nmNorm(t) { return String(t == null ? '' : t).toLowerCase().replace(/[øæœßłđðþı]/g, function (c) { return NM_ODD[c]; }).normalize('NFD').replace(/[\u0300-\u036f]/g, '').normalize('NFC').replace(/[\u200c\u200d]/g, '').replace(/[\u01c0-\u01c3\u02b0-\u02ff]/g, ' ').replace(/[^\p{L}\p{M}\p{N}]+/gu, ' '); }
  function nmLong(w) { return w.replace(/\p{M}/gu, '').length >= 5; }   // long enough to forgive one wrong letter
  function nmWhole(a) { return a.length > 1 && a.every(function (w) { return NM_CJK.test(w); }) ? a.concat(a.join('')) : a; }   // 山田 花子 typed as 山田花子
  function nmWords(t) { return nmNorm(t).split(/\s+/).filter(Boolean); }
  function nmKeys(name, aka) {
    var own = nmWords(name), first = nmWords(String(name).replace(/["\u201c\u201d(][^"\u201c\u201d)]*["\u201c\u201d)]/g, ' '))[0] || '', other = [];
    (FF_NICK[first] || []).forEach(function (w) { other.push(w); });
    var ak = []; (aka || []).forEach(function (a) { nmWhole(nmWords(a)).forEach(function (w) { other.push(w); ak.push(w); }); });
    var called = [first].concat(FF_NICK[first] || [], nmWords((String(name).match(/["\u201c][^"\u201d]*["\u201d]/g) || []).join(' ')));   // the name they were called by
    return { own: nmWhole(own), other: other, ak: ak, called: called };
  }
  function nmNear(a, b) {   // one letter added, left out or changed
    if (Math.abs(a.length - b.length) > 1) return false;
    var i = 0, j = 0, d = 0;
    while (i < a.length && j < b.length) { if (a[i] === b[j]) { i++; j++; continue; } if (++d > 1) return false; if (a.length > b.length) i++; else if (b.length > a.length) j++; else { i++; j++; } }
    return d + (a.length - i) + (b.length - j) <= 1;
  }
  function nameScore(q, name, aka) {   // 0: no match; more is better
    var qs = nmWords(q); if (!qs.length) return 0;
    var k = nmKeys(name, aka), s = 0;
    for (var i = 0; i < qs.length; i++) {
      var w = qs[i], pre = function (x) { return nmIn(w, x); };
      if (k.own.some(pre)) { s += 3; continue; }
      if (k.other.some(pre)) { s += 2; continue; }
      if (nmLong(w) && k.own.concat(k.ak).some(function (x) { return nmNear(w, x) || nmNear(w, x.slice(0, w.length)) || nmNear(w, x.slice(0, w.length + 1)); })) { s += 1; continue; }
      return 0;
    }
    if (k.called.some(function (x) { return x.indexOf(qs[0]) === 0 || (nmLong(qs[0]) && nmNear(qs[0], x)); })) s += 0.5;   // "margaret" finds a Margaret before a Lucy Margaret (06 L-ta-a)
    return s;
  }
  function fileOf(src) { try { src = decodeURIComponent(src); } catch (e) {} return src.split('?')[0].split('#')[0]; }
  function bare(f) { return String(f || '').replace(/^\.\//, ''); }
  function listNames(a) { return a.length < 2 ? a.join('') : a.slice(0, -1).join(', ') + ' and ' + a[a.length - 1]; }
  var share = (new URLSearchParams(location.search).get('share') || '').split(',').filter(Boolean);
  // People a visitor may pick: the archive's public list, only the shared branches on a share link.
  var PEOPLE = (T.P || []).filter(function (p) { return !share.length || share.indexOf(p[3]) >= 0; });
  var BYID = {}; PEOPLE.forEach(function (p) { BYID[p[0]] = p; });

  /* ---------- styles (one block, so the three archives stay identical) ---------- */
  var st = document.createElement('style');
  st.textContent = [
    '#viewer .vbox{position:relative}',
    '#viewer .vbar .zoom-btn{min-height:44px}',
    '#v-tag-btn{position:absolute;z-index:6;display:inline-flex;align-items:center;gap:6px;min-height:44px;min-width:44px;padding:0 14px;border-radius:999px;border:1px solid rgba(255,255,255,.7);background:rgba(24,28,26,.78);color:#fff;font:600 15px/1 Inter,system-ui,sans-serif;cursor:pointer}',
    '#v-tag-btn[hidden]{display:none!important}',
    '#v-tag-btn.in-row{position:static!important;background:#fff;color:#2a1a2c;border:1px solid #2a1a2c;box-shadow:none;min-height:44px;padding:0 13px;font:600 15px Inter,system-ui,sans-serif}#v-tag-btn.in-row:hover{background:#f4efe4}#v-tag-btn.in-row[aria-pressed="true"]{background:#2a1a2c;color:#fff}#v-tag-btn.in-row[hidden]{display:inline-flex!important;visibility:hidden}',   /* VIEWER-FOOTER-25DEC */   /* 06 F-tv-a: a page rule (the Wheel lightbox) must not show a hidden Tag */
    '#v-tag-btn:hover{background:rgba(24,28,26,.92)}',
    '#v-tag-btn[aria-pressed="true"]{background:#fff;color:#2a1a2c;border-color:#2a1a2c}',
    '#v-tag-btn:focus-visible{outline:3px solid #F2C14E;outline-offset:2px}',
    '.pt-layer{position:absolute;z-index:3;pointer-events:none}',
    '#viewer.pt-on .pt-layer{pointer-events:auto;cursor:crosshair;touch-action:manipulation}',
    '.pt-layer:focus-visible{outline:3px solid #F2C14E;outline-offset:-3px}',
    '.pt-lab{position:absolute;transform:translate(-50%,14px);display:inline-flex;align-items:center;gap:2px;max-width:46%;padding:0 4px 0 12px;min-height:32px;border-radius:8px;background:#fff;color:#2a1a2c;font:600 15px/1.2 Inter,system-ui,sans-serif;white-space:nowrap;box-shadow:0 2px 8px rgba(0,0,0,.45);opacity:0;transition:opacity .12s;box-sizing:border-box}',
    '.pt-lab::before{content:"";position:absolute;left:50%;top:-6px;margin-left:-6px;border:6px solid transparent;border-top:0;border-bottom-color:#fff}',
    '.pt-lab span{overflow:hidden;text-overflow:ellipsis;padding-right:8px}',
    '.pt-lab.mine{border:2px dashed #2a1a2c;background:#FFFDF6}',
    '.pt-lab.mine::before{border-bottom-color:#2a1a2c;top:-8px}',
    '.pt-lab .pt-x{position:relative;flex:none;width:28px;height:28px;margin:0;padding:0;border:0;border-radius:999px;background:transparent;color:#2a1a2c;font:700 17px/28px Inter,sans-serif;cursor:pointer;pointer-events:auto}',
    '.pt-lab .pt-x::after{content:"";position:absolute;inset:-8px}',   /* a 44 px target */
    '.pt-lab .pt-x:hover{background:#efe8dc}',
    '.pt-lab .pt-x:focus-visible{outline:3px solid #8C2F39;outline-offset:1px}',
    '#viewer:not(.pt-on) .pt-lab .pt-x{display:none}',
    '#viewer.pt-on .pt-lab,#viewer .zoom-box:hover .pt-lab,#viewer .zoom-box:focus-within .pt-lab{opacity:1}',
    '.pt-spot{position:absolute;width:64px;height:64px;transform:translate(-50%,-50%);border:3px solid #fff;border-radius:6px;box-shadow:0 0 0 1px rgba(0,0,0,.6),inset 0 0 0 1px rgba(0,0,0,.4)}',
    '#pt-pop{position:absolute;z-index:20;width:280px;max-width:calc(100% - 16px);padding:10px;border-radius:10px;background:#fff;box-shadow:0 10px 28px rgba(0,0,0,.45);font:400 15px/1.4 Inter,system-ui,sans-serif;color:#2a1a2c;box-sizing:border-box}',
    '#pt-pop .pt-q{position:relative}',
    '#pt-pop .pt-q svg{position:absolute;left:10px;top:50%;margin-top:-8px;pointer-events:none}',
    '#pt-pop input[type=text]{display:block;width:100%;min-height:44px;padding:0 10px 0 34px;border:1px solid #8a8090;border-radius:8px;font:400 16px Inter,system-ui,sans-serif;color:#2a1a2c;background:#F7F4EE;box-sizing:border-box}',
    '#pt-pop input[type=text]:focus{outline:3px solid #8C2F39;outline-offset:1px;background:#fff}',
    '#pt-pop ul{margin:8px 0 0;padding:0;list-style:none;max-height:240px;overflow:auto}',
    '#pt-pop li{display:flex;align-items:center;gap:8px;min-height:44px;padding:2px 10px;border-radius:8px;cursor:pointer}',
    '#pt-pop li[aria-selected="true"]{box-shadow:inset 0 0 0 2px #2a1a2c;background:#F2EEE6}',
    '#pt-pop li:hover{background:#F2EEE6}',
    '#pt-pop li .pt-av{flex:none;width:26px;height:26px;border-radius:999px;background:var(--c,#4a4250);color:#fff;font:700 15px/26px Inter,sans-serif;text-align:center}',
    '#pt-pop li .pt-nm{flex:1;min-width:0}',
    '#pt-pop li .pt-y{display:block;font-size:15px;color:#5b5360}',
    '#pt-pop li.typed{font-style:italic}',
    '#pt-pop select{display:block;width:100%;min-height:44px;margin-top:4px;padding:0 8px;border:1px solid #8a8090;border-radius:8px;font:400 15px Inter,system-ui,sans-serif;background:#fff;color:#2a1a2c}',
    '#pt-pop label.pt-wl{display:block;margin-top:8px;font-weight:600}',
    '#pt-pop .pt-foot{margin:8px 2px 0;font-size:15px;color:#5b5360}',
    '#pt-with{flex:1 1 100%;margin:-2px 0 4px;font:400 15px/1.5 Inter,system-ui,sans-serif;color:#2a1a2c}',
    '#pt-with a{font-weight:700;color:inherit;text-decoration:underline;text-underline-offset:.25em}',
    '#pt-toast{position:absolute;z-index:7;left:50%;transform:translateX(-50%);max-width:calc(100% - 24px);margin:0;padding:8px 14px;border-radius:10px;background:rgba(24,28,26,.92);color:#fff;font:500 15px/1.4 Inter,system-ui,sans-serif;text-align:center}',
    '#pt-toast a{color:#fff;font-weight:700}',
    '.pt-sr{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0);white-space:nowrap}',
    'html.ff-big #pt-pop{width:330px;font-size:17px}html.ff-big .pt-lab{font-size:15px;min-height:36px}html.ff-big #v-tag-btn:not(.in-row){font-size:16px;min-height:48px}html.ff-big #pt-with{font-size:17px}',
    '@media (hover:none){#viewer .zoom-box:hover .pt-lab{opacity:0}#viewer.pt-on .zoom-box .pt-lab{opacity:1}}',
    '@media (max-width:640px){#viewer.pt-on .vbar,#viewer.pt-on .varrow{display:none!important}#pt-pop{position:fixed;left:8px!important;right:8px;top:auto!important;bottom:8px;width:auto;max-width:none}html.ff-big #pt-pop{width:auto}#pt-pop ul{max-height:34dvh}}',
    '@media (prefers-reduced-motion:reduce){.pt-lab{transition:none}}'
  ].join('').replace(/#viewer/g, '#' + V.id).replace(/\.vbox/g, '.pt-vb');   // the same rules for whichever viewer this page has
  document.head.appendChild(st);

  /* ---------- the current photo ---------- */
  var ALBUM = {}; PHOTOS.forEach(function (x) { ALBUM[bare(x.f)] = x; });
  function current() {
    if (shut()) return null;
    var f = fileOf(IMG.getAttribute('src') || ''), hit = ALBUM[bare(f)];
    if (!hit) { var b = f.split('/').pop(), by = Object.keys(ALBUM).filter(function (k) { return k.split('/').pop() === b; }); if (by.length === 1) hit = ALBUM[by[0]]; }
    if (!hit) return null;
    if (share.length && !hit.bs.some(function (b) { return share.indexOf(b) >= 0; })) return null;
    return hit;
  }
  var cur = null, on = false, spot = null, fi = -1, kbd = false;   // kbd: the last thing used was the keyboard
  document.addEventListener('keydown', function () { kbd = true; }, true);
  document.addEventListener('pointerdown', function () { kbd = false; }, true);
  function back() { if (kbd && on) layer.focus(); else if (document.activeElement && pop === null && VB.contains(document.activeElement) && document.activeElement.tagName === 'INPUT') document.activeElement.blur(); }
  // Names this device has tagged: { file: [ {id,name,x,y,face,where,ref} ] }. Only on this device.
  var MKEY = 'ff-tags-mine:' + location.pathname.slice(0, location.pathname.lastIndexOf('/') + 1), MINE = {};
  try { MINE = JSON.parse(localStorage.getItem(MKEY) || '{}') || {}; } catch (e) { MINE = {}; }
  function saveMine() { try { localStorage.setItem(MKEY, JSON.stringify(MINE)); } catch (e) {} }
  function mine() { return cur ? (MINE[bare(cur.f)] = MINE[bare(cur.f)] || []) : []; }
  function faces() { return cur ? (T.faces || {})[bare(cur.f)] || [] : []; }
  function approved() { return cur ? ((T.ok || {})[bare(cur.f)] || []).filter(function (a) { return BYID[a[0]]; }) : []; }
  function taken() { var h = {}; approved().forEach(function (a) { h[a[0]] = 1; }); mine().forEach(function (t) { if (t.id) h[t.id] = 1; }); return h; }

  /* ---------- the Tag button, on the photo, top right ---------- */
  var btn = document.createElement('button');
  btn.type = 'button'; btn.id = 'v-tag-btn'; btn.setAttribute('aria-pressed', 'false'); btn.hidden = true;
  var ICON = '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M20.6 13.4 13.4 20.6a2 2 0 0 1-2.8 0L3 13V3h10l7.6 7.6a2 2 0 0 1 0 2.8z"/><circle cx="7.5" cy="7.5" r="1.5"/></svg>';
  function label() { btn.innerHTML = ICON + '<span>' + (on ? 'Done<span class="pt-dt"> tagging</span>' : 'Tag') + '</span>'; if (typeof placeBtn === 'function' && btn.parentNode) { placeBtn(); requestAnimationFrame(placeBtn); } }   // 06 L-tg3-a: the wider label stays on the photo
  var ROW = (function () { var r = V.querySelector('#v-read-btn, #lb-read-btn, #lightbox-read-btn, .vbtns'); return r ? (r.classList.contains('vbtns') ? r : r.parentNode) : null; })();   // VIEWER-FOOTER-25DEC: Tag sits in the button row with the other controls (Halley: everything in the footer, sitewide)
  if (ROW) { btn.classList.add('in-row', 'zoom-btn'); label(); ROW.insertBefore(btn, (ROW.querySelector('#v-zg') || {}).nextSibling || ROW.firstChild); }
  else { label(); VB.insertBefore(btn, (function (n) { while (n && n.parentNode !== VB) n = n.parentNode; return n; })(BOX)); }   // before the photo in Tab order: Tag, then the photo (the photo may sit in a wrapper, e.g. the paper's zoom box)
  btn.addEventListener('click', function () { setOn(!on); if (on && kbd) layer.focus(); });
  function boxAt() {   // where the photo box sits inside the viewer: it can be in a positioned wrapper of its own (the paper's zoom box), and then its own offset is 0
    var x = 0, y = 0;
    for (var n = BOX; n && n !== VB && n !== VB.offsetParent; n = n.offsetParent) { x += n.offsetLeft; y += n.offsetTop; }
    return { x: x, y: y };
  }
  function placeBtn() {   // on the photo's own top-right corner (inside what can be seen of it when zoomed)
    if (btn.hidden || ROW) return;   // VIEWER-FOOTER-25DEC: in the row, nothing to place
    var at = boxAt(), top = at.y + Math.max(IMG.offsetTop - BOX.scrollTop, 0), right = at.x + Math.min(IMG.offsetLeft + IMG.offsetWidth - BOX.scrollLeft, BOX.clientWidth);
    btn.style.right = 'auto';
    // when the photo leaves room above it (phones), Tag sits just above its corner so it never covers a face; otherwise in the corner
    var room = IMG.offsetTop - BOX.scrollTop - btn.offsetHeight - 12;
    btn.style.top = (room >= 0 ? top - btn.offsetHeight - 6 : top + 8) + 'px'; btn.style.left = Math.max(at.x + 8, right - btn.offsetWidth - 8) + 'px';
  }
  BOX.addEventListener('scroll', function () { placeBtn(); }, { passive: true });
  // 21 Dec 2026: the photo gets its size after the viewer opens (and the title can wrap), so seat Tag again then
  IMG.addEventListener('load', function () { requestAnimationFrame(placeBtn); });
  if (window.ResizeObserver) { var ro = new ResizeObserver(function () { placeBtn(); }); ro.observe(IMG); ro.observe(BOX); }

  var layer = document.createElement('div'); layer.className = 'pt-layer'; BOX.appendChild(layer);
  var withP = document.createElement('p'); withP.id = 'pt-with'; withP.hidden = true;
  var cap = CAP; cap.parentNode.insertBefore(withP, cap.nextSibling);
  var live = document.createElement('p'); live.className = 'pt-sr'; live.setAttribute('aria-live', 'polite'); VB.appendChild(live);
  function say(t) { live.textContent = ''; setTimeout(function () { live.textContent = t; }, 30); }
  var toast = document.createElement('p'); toast.id = 'pt-toast'; toast.hidden = true; VB.appendChild(toast);
  var tt = null;
  function showToast(h, ms) { toast.innerHTML = h; toast.hidden = false; toast.style.top = (boxAt().y + BOX.clientHeight - toast.offsetHeight - 12) + 'px'; clearTimeout(tt); if (ms) tt = setTimeout(function () { toast.hidden = true; }, ms); }

  function sync() {
    var was = cur && bare(cur.f); cur = current();
    btn.hidden = !cur; requestAnimationFrame(placeBtn);
    if (!cur || (was && was !== bare(cur.f))) setOn(false, true);
    draw(); drawWith();
  }
  function setOn(v, quiet) {
    on = !!v && !!cur; btn.setAttribute('aria-pressed', String(on)); V.classList.toggle('pt-on', on); label();
    closePop(true); fi = -1; toast.hidden = true;
    if (on) {
      layer.tabIndex = 0; layer.setAttribute('role', 'application'); layer.setAttribute('aria-roledescription', 'photo');
      layer.setAttribute('aria-label', 'Photo to tag. Press Enter to name someone' + (faces().length ? ', or the arrow keys to move between faces.' : '.'));
      if (!quiet) { showToast('Click a person to tag them.', 4000); say('Tagging is on. Click a person in the photo, or press Enter to name someone' + (faces().length ? ', or the arrow keys to move between faces.' : '.')); }
    } else { layer.removeAttribute('tabindex'); layer.removeAttribute('role'); layer.removeAttribute('aria-label'); layer.removeAttribute('aria-roledescription'); }
    draw();
  }

  function fitLayer() {
    layer.style.left = IMG.offsetLeft + 'px'; layer.style.top = IMG.offsetTop + 'px';
    layer.style.width = IMG.offsetWidth + 'px'; layer.style.height = IMG.offsetHeight + 'px';
    placeBtn();
  }
  IMG.addEventListener('load', fitLayer);
  if (window.ResizeObserver) { var ro = new ResizeObserver(fitLayer); ro.observe(IMG); ro.observe(BOX); }
  window.addEventListener('resize', fitLayer);
  new MutationObserver(sync).observe(IMG, { attributes: true, attributeFilter: ['src', 'class'] });
  new MutationObserver(function () { if (shut()) { setOn(false, true); cur = null; btn.hidden = true; } else sync(); }).observe(V, { attributes: true, attributeFilter: ['hidden', 'class'] });

  /* ---------- labels on the photo, and "With ..." under the caption ---------- */
  function draw() {
    if (!cur) { layer.innerHTML = ''; return; }
    var h = '';
    approved().forEach(function (a) { if (a[1] != null) h += '<span class="pt-lab" style="left:' + a[1] + '%;top:' + a[2] + '%"><span>' + esc(BYID[a[0]][1]) + '</span></span>'; });
    mine().forEach(function (t, i) {
      if (t.x == null) return;
      h += '<span class="pt-lab mine" style="left:' + t.x + '%;top:' + t.y + '%"><span>' + esc(t.name) + '</span><button type="button" class="pt-x" data-i="' + i + '" aria-label="Take off ' + esc(t.name) + '">×</button></span>';
    });
    if (spot && spot.x != null) h += '<span class="pt-spot" style="left:' + spot.x + '%;top:' + spot.y + '%" aria-hidden="true"></span>';
    layer.innerHTML = h; fitLayer();
  }
  function drawWith() {
    var A = approved(), M = mine().filter(function (t) { return !A.some(function (a) { return a[0] === t.id; }); });
    withP.hidden = !cur || !(A.length || M.length);
    if (withP.hidden) { withP.innerHTML = ''; return; }
    var names = A.map(function (a) { return '<a href="wheel.html?person=' + encodeURIComponent(a[0]) + '">' + esc(BYID[a[0]][1]) + '</a>'; });
    withP.innerHTML = (names.length ? 'With ' + listNames(names) + '.' : '') +
      (M.length ? (names.length ? ' ' : '') + 'You tagged ' + listNames(M.map(function (t) { return esc(t.name); })) + '.' : '');
  }

  /* ---------- clicking a person ---------- */
  function near(x, y) {   // a click close to a known face uses that face's centre
    var best = -1, bd = 7; faces().forEach(function (fc, i) { var d = Math.hypot(fc.x - x, fc.y - y); if (d < bd) { bd = d; best = i; } }); return best;
  }
  layer.addEventListener('click', function (e) {
    if (!on) return;
    var xb = e.target.closest('.pt-x'); if (xb) { e.stopPropagation(); untag(+xb.getAttribute('data-i')); return; }
    if (e.target.closest('.pt-lab')) return;
    e.stopPropagation();
    var r = layer.getBoundingClientRect(), x = Math.max(0, Math.min(100, (e.clientX - r.left) / r.width * 100)), y = Math.max(0, Math.min(100, (e.clientY - r.top) / r.height * 100));
    var k = near(x, y); if (k >= 0) { x = faces()[k].x; y = faces()[k].y; }
    openPop({ x: Math.round(x * 10) / 10, y: Math.round(y * 10) / 10, n: k >= 0 ? k + 1 : 0 });
  });
  layer.addEventListener('keydown', function (e) {
    if (!on || e.target !== layer) return;
    var F = faces();
    if ((e.key === 'ArrowRight' || e.key === 'ArrowLeft') && F.length) {
      e.preventDefault(); e.stopPropagation();
      fi = e.key === 'ArrowRight' ? (fi + 1) % F.length : (fi <= 0 ? F.length - 1 : fi - 1);
      spot = { x: F[fi].x, y: F[fi].y, n: fi + 1 }; draw(); say('Face ' + (fi + 1) + ' of ' + F.length + (F[fi].w ? ', ' + F[fi].w : '') + '. Press Enter to name them.');
    } else if (e.key === 'ArrowRight' || e.key === 'ArrowLeft') e.stopPropagation();
    else if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); openPop(fi >= 0 ? { x: F[fi].x, y: F[fi].y, n: fi + 1 } : { x: null, y: null }); }
  });

  /* ---------- the box under the spot ---------- */
  var pop = null, hit = [], act = 0;
  function closePop(quiet) {
    if (!pop) return; pop.remove(); pop = null; spot = null; draw();
    if (!quiet) { if (on) layer.focus(); else btn.focus(); }
  }
  function alive(p, y) { return !y || ((!p[4] || p[4] <= y) && (!p[5] || p[5] >= y)); }
  function suggest(q) {
    var y = cur.y, tk = taken(), linked = {}; (cur.pp || []).forEach(function (p) { linked[p[1]] = 1; });
    var pool = PEOPLE.filter(function (p) { return !tk[p[0]]; });
    if (!q) return pool.filter(function (p) { return linked[p[0]] || (cur.bs.indexOf(p[3]) >= 0 && y && alive(p, y)); })
      .sort(function (a, b) { return (linked[b[0]] ? 1 : 0) - (linked[a[0]] ? 1 : 0); }).slice(0, 6);
    var sc = {}; pool.forEach(function (p) { sc[p[0]] = nameScore(q, p[1], p[6]); });   // nicknames, other names and near spellings count (19 Dec)
    return pool.filter(function (p) { return sc[p[0]] > 0; })
      .sort(function (a, b) { var A = (linked[a[0]] ? 0 : 2) + (alive(a, y) ? 0 : 1), B = (linked[b[0]] ? 0 : 2) + (alive(b, y) ? 0 : 1); return A - B || sc[b[0]] - sc[a[0]]; }).slice(0, 7);
  }
  function initials(n) {
    var w = String(n).replace(/["“”][^"“”]*["“”]|\([^)]*\)/g, ' ').trim().split(/\s+/).filter(Boolean);
    function one(x) { return (String(x || '').match(/^.\p{M}*/u) || [''])[0]; }   // a letter keeps its vowel sign
    return (one(w[0]) + (w.length > 1 ? one(w[w.length - 1]) : '')).toUpperCase();
  }
  function openPop(s) {
    closePop(true); spot = s; draw();
    var noSpot = s.x == null;
    pop = document.createElement('div'); pop.id = 'pt-pop'; pop.setAttribute('role', 'dialog'); pop.setAttribute('aria-label', 'Name this person');
    pop.innerHTML = '<div class="pt-q"><svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="#5b5360" stroke-width="2.4" stroke-linecap="round" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="M21 21l-4.3-4.3"/></svg>' +
      '<input id="pt-who" type="text" role="combobox" aria-autocomplete="list" aria-expanded="true" aria-controls="pt-list" autocomplete="off" spellcheck="false" placeholder="Type any name" aria-label="Name this person: type any name" /></div>' +
      '<ul id="pt-list" role="listbox" aria-label="Names"></ul>' +
      (noSpot ? '<label class="pt-wl" for="pt-where">Where they are</label><select id="pt-where"><option value="">Not saying</option>' +
        ['Front, left', 'Front, middle', 'Front, right', 'Back, left', 'Back, middle', 'Back, right', 'On their own'].map(function (w) { return '<option>' + w + '</option>'; }).join('') + '</select>' : '') +
      '<p class="pt-foot">A keeper checks each name before others see it.</p>';
    VB.appendChild(pop);
    var inp = $('#pt-who', pop), list = $('#pt-list', pop);
    function place() {   // right under the spot, centred on it; flipped above when there is no room; kept inside the photo area
      if (window.innerWidth <= 640) return;
      var br = BOX.getBoundingClientRect(), vr = VB.getBoundingClientRect(), w = pop.offsetWidth, h = pop.offsetHeight, lr = layer.getBoundingClientRect();
      var px = noSpot ? lr.left + lr.width / 2 : lr.left + lr.width * s.x / 100, sy = noSpot ? lr.top + lr.height / 2 : lr.top + lr.height * s.y / 100;
      var below = noSpot ? sy - h / 2 : sy + 36, above = sy - 36 - h;
      var top = noSpot || below + h <= vr.bottom - 8 ? below : (above >= vr.top + 8 ? above : vr.bottom - 8 - h);
      var left = Math.max(br.left + 8, Math.min(px - w / 2, br.right - w - 8));
      pop.style.left = (left - vr.left) + 'px'; pop.style.top = (Math.max(vr.top + 8, top) - vr.top) + 'px';
    }
    function show() {
      var q = norm(inp.value.trim()), typed = inp.value.trim();
      hit = suggest(q);
      list.innerHTML = hit.map(function (p, i) {
        return '<li role="option" id="pt-o' + i + '" data-i="' + i + '" aria-selected="false"><span class="pt-av" style="--c:' + esc((T.col || {})[p[3]] || '#4a4250') + '" aria-hidden="true">' + esc(initials(p[1])) + '</span>' +
          '<span class="pt-nm">' + esc(p[1]) + (p[2] ? '<span class="pt-y">' + esc(p[2]) + '</span>' : '') + '</span></li>'; }).join('') +
        (typed ? '<li role="option" id="pt-o' + hit.length + '" data-i="-1" class="typed" aria-selected="false">Use “' + esc(typed) + '”</li>' : '');
      list.hidden = !list.children.length; inp.setAttribute('aria-expanded', String(!list.hidden));
      mark(list.children.length ? 0 : -1); place();
      say(q ? (hit.length ? hit.length + (hit.length === 1 ? ' name' : ' names') + '. Arrow keys to choose, Enter to tag.' : 'No one on the tree matches. Press Enter to use what you typed.') :
        (hit.length ? hit.length + ' suggested names. Type to search.' : 'Type a name.'));
    }
    function mark(i) { var o = $$('li', list); o.forEach(function (x, j) { x.setAttribute('aria-selected', String(j === i)); }); act = i; if (o[i]) { inp.setAttribute('aria-activedescendant', o[i].id); o[i].scrollIntoView({ block: 'nearest' }); } else inp.removeAttribute('aria-activedescendant'); }
    function choose(i) {
      var typed = inp.value.trim(), p = i >= 0 && i < hit.length ? hit[i] : null;
      if (!p && !typed) { inp.focus(); return; }
      if (!p) { var same = hit.filter(function (x) { return norm(x[1]) === norm(typed); }); if (same.length === 1) p = same[0]; }
      var t = p ? { id: p[0], name: p[1] } : { id: '', name: typed };
      if (spot.x != null) { t.x = spot.x; t.y = spot.y; } if (spot.n) t.face = spot.n;
      var ws = $('#pt-where', pop); if (ws && ws.value) t.where = ws.value;
      tag(t);
    }
    inp.addEventListener('input', show);
    pop.addEventListener('keydown', function (e) {
      if (e.isComposing || e.keyCode === 229) { e.stopPropagation(); return; }   // still composing a word
      if (e.key === 'ArrowLeft' || e.key === 'ArrowRight') e.stopPropagation();   // the viewer's arrows step pictures
      if (e.key === 'Escape') { e.stopPropagation(); e.preventDefault(); closePop(); return; }
      if (e.key === 'Tab') { var f = $$('input,select', pop); e.preventDefault(); if (f.length > 1) f[(f.indexOf(document.activeElement) + (e.shiftKey ? f.length - 1 : 1)) % f.length].focus(); return; }
      if (e.target !== inp) return;
      var n = $$('li', list).length;
      if (e.key === 'ArrowDown' && n) { e.preventDefault(); mark((act + 1) % n); }
      else if (e.key === 'ArrowUp' && n) { e.preventDefault(); mark((act - 1 + n) % n); }
      else if (e.key === 'Enter') { e.preventDefault(); var li = $$('li', list)[act]; choose(li ? +li.getAttribute('data-i') : -1); }
    });
    list.addEventListener('mousedown', function (e) { e.preventDefault(); });
    list.addEventListener('click', function (e) { var li = e.target.closest('li'); if (li) choose(+li.getAttribute('data-i')); });
    pop.addEventListener('click', function (e) { e.stopPropagation(); });
    show(); inp.focus();
  }
  // a click anywhere else in the viewer closes the box (the viewer stays open); a click on the photo opens a new one there
  V.addEventListener('click', function (e) { if (pop && !pop.contains(e.target) && !layer.contains(e.target)) closePop(true); }, true);

  /* ---------- tagging and untagging: each name goes to the keepers as it is made ---------- */
  var ready = null, queue = [];
  function probe(then) {
    if (ready !== null) { then(); return; }
    try { fetch(ENDPOINT, { method: 'GET' }).then(function (r) { return r.json(); }).then(function (j) { ready = !!(j && j.ok && +j.version >= 6); then(); })
      .catch(function () { ready = false; then(); }); } catch (e) { ready = false; then(); }
  }
  function where(t) { return t.face ? ', face ' + t.face + ' in the numbered photo' : t.x != null ? ', at ' + Math.round(t.x) + '% across and ' + Math.round(t.y) + '% down' : t.where ? ', ' + t.where : ', no spot marked'; }
  function note(t, file, title, withdraw) {
    var o = { file: file, name: t.name }; if (t.id) o.pid = t.id; if (t.x != null) { o.x = t.x; o.y = t.y; } if (t.face) o.face = t.face; if (t.where) o.where = t.where;
    return (withdraw ? 'Photo tag taken off by the person who made it' + (t.ref ? ' (was ' + t.ref + ')' : '') + '. Ignore that name.' :
      'Photo tag' + (T.demo ? ' (example archive)' : '') + ': a name for someone in a photo. It stays a suggestion until a keeper approves it.') + '\n' +
      'Photo: ' + title + ' (' + file + ')\n' +
      '  ' + t.name + (t.id ? ' (on the tree, ' + t.id + ')' : ' (typed in, not picked from the tree)') + where(t) + '\n' +
      (withdraw ? '' : 'Approving it adds this photo to that person\'s pictures only. It adds no event to their life.\n') +
      (withdraw ? 'UNTAG ' : 'TAGS ') + JSON.stringify([o]);
  }
  function post(text) {
    return fetch(ENDPOINT, { method: 'POST', headers: { 'Content-Type': 'text/plain;charset=utf-8' },
      body: JSON.stringify({ kind: 'feedback', note: text, name: '', contact: '', website: '', page: location.href.split('#')[0], title: document.title,
        screen: window.innerWidth + 'x' + window.innerHeight, settings: document.documentElement.classList.contains('ff-big') ? 'bigger text' : '',
        browser: (navigator.userAgent.match(/(Firefox|Edg|Chrome|Safari)\/[\d]+/) || [''])[0] }) })
      .then(function (r) { return r.json(); }).then(function (j) { if (!j || !j.ok) throw new Error('server'); return j; });
  }
  function failed(text) {
    queue.push(text);
    var href = 'mailto:' + EMAIL + '?subject=' + encodeURIComponent('Names for a photo') + '&body=' + encodeURIComponent(queue.join('\n\n') + '\n\nPage: ' + location.href.split('#')[0]);
    showToast('That name didn\'t reach the keepers. <a href="' + esc(href) + '">Send it by email</a>', 0);
  }
  // Where they live, asked once before anything goes to the family's script without signing in (31 Dec 2026). Resolves true only when it may go.
  function mayGo() {
    return (window.FFCountry ? Promise.resolve() : new Promise(function (ok, no) { var s = document.createElement('script'); s.src = '/ff-country.js'; s.onload = ok; s.onerror = no; document.head.appendChild(s); }))
      .then(function () { return window.FFCountry.check(); });
  }
  function tag(t) {
    var mark = cur, had = pop;
    mayGo().then(function (yes) { if (yes && cur === mark) tagNow(t); else if (!yes && pop === had && had) { var i = $('input', had); if (i) i.focus(); } },
      function () { showToast('That name didn\'t go. Check your connection and try again.', 6000); });
  }
  function tagNow(t) {
    mine().push(t); saveMine(); closePop(true); draw(); drawWith(); back();
    say(t.name + ' tagged. A keeper checks each name before others see it.');
    var file = bare(cur.f), title = cur.t, text = note(t, file, title, false);
    probe(function () {
      if (!ready) { failed(text); return; }
      post(text).then(function (j) {
        var rc = j.receipt && /^FF-[A-Z0-9]{4}-[A-Z0-9]{4}$/.test(j.receipt) ? j.receipt : '';
        if (rc) { t.ref = rc; if (t.gone) { post(note(t, file, title, true)).catch(function () {}); return; } saveMine(); keepReceipt(rc, (T.q || {})[file] || 'tag-' + file.split('/').pop().replace(/\.[a-z]+$/i, '').replace(/^img-/, '')); }
      }).catch(function () { failed(text); });
    });
  }
  function untag(i) {
    var t = mine().splice(i, 1)[0]; if (!t) return; t.gone = true; saveMine(); draw(); drawWith();
    say(t.name + ' taken off.'); back();
    if (t.ref && ready) post(note(t, bare(cur.f), cur.t, true)).catch(function () {});
  }
  var RKEY = 'ff-receipts:' + location.pathname.slice(0, location.pathname.lastIndexOf('/') + 1);
  function keepReceipt(r, q) {   // the same list as Family Mysteries: reference, question id and day only
    var a; try { a = JSON.parse(localStorage.getItem(RKEY) || '[]'); } catch (e) { a = []; } if (!Array.isArray(a)) a = [];
    a = a.filter(function (x) { return x.r !== r; }); a.push({ r: r, q: q, at: new Date().toISOString().slice(0, 10) });
    try { localStorage.setItem(RKEY, JSON.stringify(a.slice(-20))); } catch (e) {}
  }

  sync();
})();

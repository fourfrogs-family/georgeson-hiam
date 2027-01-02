/* Family-only pictures on archive pages (Wheel, secret-link Wheels, Finds).
   A picture whose file is in FF_FAMILY_MEDIA (family-media-list.js) is not in the public site.
   Clippings in FF_FAMILY_MEDIA.open (anyone with the archive link, code word or QR; Halley 19 Dec 2026):
   shown through a 10-minute link from the archive's clipping-links function (FF_FAMILY_MEDIA.links).
   Other family-only files: signed in as a member of this archive, fetched from the private store and shown.
   Anyone else: a plain "family clipping" tile is shown instead, never the file.
   The database decides who is a member; this script only asks. 19 Dec 2026. */
(function () {
  var M = window.FF_FAMILY_MEDIA;
  if (!M || !M.keys || !M.keys.length || !window.MutationObserver) return;
  var KEYS = {}; M.keys.forEach(function (k) { KEYS[k] = 1; });
  var OPEN = {}; (M.open || []).forEach(function (k) { OPEN[k] = 1; });
  var links = {}, wanted = {}, timer = null;   // name -> {url, at}; name -> [resolve]
  var RE = /(?:^|\/)(?:(thumbs|frames|web)\/)?img-([a-z0-9]{10})\.jpg(?:[?#].*)?$/;
  var STORE = 'fff-signin';
  var cache = {};          // object name -> Promise<blob URL | null>
  var auth = null;         // Promise<FFF | null>

  function match(src) {
    var path = String(src || '').split('#')[0];
    try { var u = new URL(path, location.href); if (u.origin !== location.origin) return null; path = u.pathname; } catch (e) { return null; }
    var m = RE.exec(path);
    return m && KEYS[m[2]] ? { kind: m[1] || '', name: 'img-' + m[2] + '.jpg' } : null;
  }

  function hasStoredSession() {
    try { return !!(localStorage.getItem(STORE) || sessionStorage.getItem(STORE)); } catch (e) { return false; }
  }

  function load(src) {
    return new Promise(function (ok, no) {
      var s = document.createElement('script');
      s.src = src; s.onload = ok; s.onerror = no; document.head.appendChild(s);
    });
  }

  // Only someone who has signed in on this site loads the sign-in library at all.
  function getAuth() {
    if (auth) return auth;
    if (!hasStoredSession()) return (auth = Promise.resolve(null));
    auth = (window.supabase ? Promise.resolve() : load('/keeper/vendor/supabase-2.45.4.js'))
      .then(function () { return window.FFF ? null : load('/fff-auth.js'); })
      .then(function () {
        var F = window.FFF;
        if (F && F.sb && F.sb.auth.onAuthStateChange) {
          F.sb.auth.onAuthStateChange(function (ev) { if (ev === 'SIGNED_OUT') forget(); });
        }
        return F || null;
      })
      .catch(function () { return null; });
    return auth;
  }

  function forget() {
    Object.keys(cache).forEach(function (k) {
      cache[k].then(function (u) { if (u) URL.revokeObjectURL(u); });
    });
    cache = {};
    auth = Promise.resolve(null);
    document.querySelectorAll('img[data-ff-family]').forEach(function (img) {
      if (!OPEN[img.getAttribute('data-ff-family').slice(4, 14)]) img.src = tile();
    });
  }

  function fetchObject(F, session, object) {
    return fetch(F.url + '/storage/v1/object/authenticated/' + M.bucket + '/' + encodeURIComponent(object), {
      headers: { apikey: F.key, Authorization: 'Bearer ' + session.access_token },
      cache: 'no-store', credentials: 'omit', referrerPolicy: 'no-referrer'
    }).then(function (r) { return r.ok ? r.blob() : null; })
      .then(function (b) { return b && b.type === 'image/jpeg' ? URL.createObjectURL(b) : null; })
      .catch(function () { return null; });
  }

  // Open clippings: one request for every clipping on screen, links reused for 8 of their 10 minutes.
  function openLink(name) {
    var have = links[name];
    if (have && Date.now() - have.at < 480000) return Promise.resolve(have.url);
    return new Promise(function (resolve) {
      (wanted[name] = wanted[name] || []).push(resolve);
      if (timer) return;
      timer = setTimeout(function () {
        var batch = wanted; wanted = {}; timer = null;
        var names = Object.keys(batch);
        for (var i = 0; i < names.length; i += 30) ask(names.slice(i, i + 30), batch);   // the function answers 30 names at a time
      }, 30);
    });
  }

  function ask(names, batch) {
    fetch(M.links + '?n=' + names.map(encodeURIComponent).join(','), { cache: 'no-store', credentials: 'omit', referrerPolicy: 'no-referrer' })
      .then(function (r) { return r.ok ? r.json() : {}; })
      .catch(function () { return {}; })
      .then(function (got) {
        names.forEach(function (n) {
          var u = got && typeof got[n] === 'string' && got[n].indexOf('https://') === 0 ? got[n] : null;
          if (u) links[n] = { url: u, at: Date.now() };
          batch[n].forEach(function (res) { res(u); });
        });
      });
  }

  // SMALL-COPY-27DEC: a picture in a list needs no more than its frame can show. When the store holds a mid-size copy
  // ("web--img-….jpg", within 760 x 1000 px) a frame that small on this screen gets it; without one, the full file as before.
  // The viewer always gets the full file.
  function small(img) {
    var box = img.parentElement, d = window.devicePixelRatio || 1;
    return !!box && box.clientWidth > 0 && box.clientWidth * d <= 1000 && box.clientHeight * d <= 1300;
  }

  // thumbs/frames/web copies are stored as "thumbs--img-….jpg"; fall back to the full file.
  function get(hit) {
    if (OPEN[hit.name.slice(4, 14)] && M.links) {
      // thumbs/web/frames copy when the store has one (frames are their own crops), else the full file
      if (!hit.kind) return openLink(hit.name);
      var both = [openLink(hit.kind + '--' + hit.name), openLink(hit.name)];
      return both[0].then(function (u) { return u || both[1]; });
    }
    var key = (hit.kind ? hit.kind + '--' : '') + hit.name;
    if (cache[key]) return cache[key];
    cache[key] = getAuth().then(function (F) {
      if (!F) return null;
      return F.sb.auth.getSession().then(function (res) {
        var session = res && res.data && res.data.session;
        if (!session) return null;
        return fetchObject(F, session, key).then(function (u) {
          return u || (hit.kind ? fetchObject(F, session, hit.name) : null);
        });
      });
    }).catch(function () { return null; });
    return cache[key];
  }

  function esc(s) { return String(s).replace(/[&<>"']/g, function (c) { return '&#' + c.charCodeAt(0) + ';'; }); }
  var TILE = null;
  function tile() {
    if (TILE) return TILE;
    var svg = '<svg xmlns="http://www.w3.org/2000/svg" width="600" height="400" viewBox="0 0 600 400">' +
      '<rect width="600" height="400" fill="#f4efe3"/>' +
      '<text x="300" y="235" text-anchor="middle" font-family="Georgia,serif" font-size="30" fill="#351f38">' + esc('Family clipping') + '</text>' +
      '<text x="300" y="280" text-anchor="middle" font-family="system-ui,sans-serif" font-size="22" fill="#4a514d">' + esc('Sign in with your family account to see it') + '</text></svg>';
    TILE = 'data:image/svg+xml;charset=utf-8,' + encodeURIComponent(svg);
    return TILE;
  }

  // REAL-CLIPPINGS-31DEC: what an open clipping shows until its picture arrives, or when it can't be fetched
  function word(lines) {   // short stacked lines: a tall photo frame shows only the middle half of this card
    var top = 212 - (lines.length - 1) * 23;
    return 'data:image/svg+xml;charset=utf-8,' + encodeURIComponent('<svg xmlns="http://www.w3.org/2000/svg" width="600" height="400" viewBox="0 0 600 400"><rect width="600" height="400" fill="#f4efe3"/>' +
      '<g text-anchor="middle" font-family="system-ui,sans-serif" font-size="36" fill="#4a514d">' + lines.map(function (s, i) { return '<text x="300" y="' + (top + i * 46) + '">' + s + '</text>'; }).join('') + '</g></svg>');
  }
  // LOADING-WORDS-2JAN (Halley: "even when it is a picture not an article… can we have more fun with that language"): the words
  // fit what is coming, from the lists in family-media-list.js; a picture on no list gets words that suit anything. Each picture
  // always gets the same line. Many of these are obituaries, so the lines stay gentle. | starts a new line; 16 letters a line at most.
  var SAY = {
    photo: ['Dusting off|the photo…', 'Opening|the album…', 'Hopping to|the album…'],
    clipping: ['Unfolding|the paper…', 'Smoothing|the creases…', 'Opening the|scrapbook…'],
    record: ['Opening|the drawer…', 'Untying|the ribbon…', 'Dusting off|the page…'],
    picture: ['Up in|the attic…', 'Opening|the trunk…', 'Hopping|right to it…']
  };
  var KIND = {};
  [['photos', 'photo'], ['clippings', 'clipping'], ['records', 'record']].forEach(function (p) { (M[p[0]] || []).forEach(function (k) { KIND[k] = p[1]; }); });
  function kind(name) { return KIND[name.slice(4, 14)] || 'picture'; }
  function wait(name) {
    var say = SAY[kind(name)], n = 0;
    for (var i = 4; i < 14; i++) n = (n * 31 + name.charCodeAt(i)) % 997;
    return word(say[n % say.length].split('|'));
  }
  function missed(img, name) {
    var say = ['This ' + kind(name), 'didn’t load.', 'Refresh the page', 'to try again.'];
    img.src = word(say); img.alt = say.join(' ');
  }

  // PAGE-SPEED-27DEC: a lazy picture in a long list (the Gazette, the album) is fetched when it comes near the screen,
  // not for the whole list at once. Until then it is a blank card of the tile's size.
  var BLANK = 'data:image/svg+xml;charset=utf-8,' + encodeURIComponent('<svg xmlns="http://www.w3.org/2000/svg" width="600" height="400" viewBox="0 0 600 400"><rect width="600" height="400" fill="#f4efe3"/></svg>');
  var later = window.IntersectionObserver ? new IntersectionObserver(function (es) {
    es.forEach(function (e) {
      if (!e.isIntersecting) return;
      later.unobserve(e.target);
      var raw = e.target.getAttribute('data-ff-family-src');
      if (raw) { e.target.removeAttribute('data-ff-family-src'); handle(e.target, raw); }
    });
  }, { rootMargin: '500px 0px' }) : null;

  function handle(img, near) {
    var raw = near || img.getAttribute('src');
    if (!raw || /^(data:|blob:)/.test(raw)) return;
    var hit = match(raw);
    if (!hit) { img.removeAttribute('data-ff-family-src'); return; }
    if (!near && later && img.loading === 'lazy') {
      img.setAttribute('data-ff-family', hit.name);
      img.setAttribute('data-ff-family-req', '');
      img.setAttribute('data-ff-family-src', raw);
      img.removeAttribute('srcset');
      if (img.alt && !/family account/.test(img.alt)) img.setAttribute('data-ff-family-alt', img.alt);
      img.src = OPEN[hit.name.slice(4, 14)] ? wait(hit.name) : BLANK;
      later.unobserve(img); later.observe(img);
      return;
    }
    var token = String(Math.random());
    img.setAttribute('data-ff-family', hit.name);
    img.setAttribute('data-ff-family-req', token);
    img.removeAttribute('srcset');
    if (img.alt && !/family account/.test(img.alt)) img.setAttribute('data-ff-family-alt', img.alt);
    if (near) img.removeAttribute('data-ff-family-src');
    img.src = OPEN[hit.name.slice(4, 14)] ? wait(hit.name) : tile();
    if (near && !hit.kind && OPEN[hit.name.slice(4, 14)] && small(img)) hit.kind = 'web';
    get(hit).then(function (url) {
      if (img.getAttribute('data-ff-family-req') !== token) return;
      if (url) {
        // the words stay until the picture has arrived, so the frame is never empty
        var pre = new Image(), mine = function () { return img.getAttribute('data-ff-family-req') === token; };
        pre.referrerPolicy = 'no-referrer';
        pre.onload = function () {
          if (!mine()) return;
          img.referrerPolicy = 'no-referrer';
          img.src = url;
          var a = img.getAttribute('data-ff-family-alt'); if (a) img.alt = a;
        };
        pre.onerror = function () { if (mine()) missed(img, hit.name); };
        pre.src = url;
      } else {
        if (OPEN[hit.name.slice(4, 14)]) { missed(img, hit.name); return; }
        if (near) img.src = tile();
        img.alt = 'Family clipping. Sign in with your family account to see it.';
      }
    });
  }

  function scan(root) {
    if (!root || root.nodeType !== 1) return;
    if (root.tagName === 'IMG') handle(root);
    else if (root.querySelectorAll) root.querySelectorAll('img[src]').forEach(function (i) { handle(i); });   // one argument only: forEach's index would arrive as `near`
  }

  new MutationObserver(function (list) {
    list.forEach(function (m) {
      if (m.type === 'attributes') { if (m.target.tagName === 'IMG') handle(m.target); }
      else m.addedNodes.forEach(scan);
    });
  }).observe(document.documentElement, { subtree: true, childList: true, attributes: true, attributeFilter: ['src'] });

  if (document.body) scan(document.body);
  document.addEventListener('DOMContentLoaded', function () { scan(document.body); });
  window.FFFamilyMedia = { match: match, refresh: function () { scan(document.body); } };
})();

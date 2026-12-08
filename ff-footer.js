/* Four Frogs Family corporate footer (MKT-FOOTER-001, claude/design-mkt-footer-001-v1.md v1.1).
   One shared file, byte-identical on every site: the brand pages, every family archive, customer site and the example
   family archive. Change it here and copy it to every repo in the same round (the same-fix-everywhere rule).

   How a page uses it:  <script src="ff-footer.js" data-variant="archive" defer></script>
     data-variant="archive"  family and customer archives.
     (no attribute)          brand pages.
   Contact is its own page (/contact/), linked under Company, not a footer column (founder, 7 Dec 2026, 2:03 pm).
   Scrolling pages: the footer replaces an existing footer band (footer.band / .ff-band) or goes at the end of the page.
   Full-screen pages (wheel*, storymap*): a 52 px "Site info" bar under the app opens the footer in a bottom sheet (§5a).
   No copyright row until CAF confirms the legal entity (§8a); no planned link until its page is live (§3). */
(function () {
  if (window.__ffFooter) return; window.__ffFooter = 1;
  var me = document.currentScript;
  var archive = !!(me && me.getAttribute('data-variant') === 'archive');
  var page = (location.pathname.split('/').pop() || 'index.html').toLowerCase();
  var fullScreen = /^(wheel|storymap)/.test(page);

  var EXPLORE = archive ? [
    ['See an example family archive', 'https://fourfrogs.family/mustermann-vandersample/']   // 'How I built this' removed (founder, 7 Dec 2026, 4:28 pm); 'Your family' removed: it led to the waitlist page under a misleading label (Marketing Bible audit, founder GO 7 Dec 12:10 pm)
  ] : [   // brand pages, waitlist announcement (founder brief, 7 Dec 2026, 11:25 am): no demo links
    ['About us', 'https://fourfrogs.family/about/'],
    ['Our philosophy', 'https://fourfrogs.family/our-philosophy/']   // 'How I built this' removed (founder, 7 Dec 2026, 4:28 pm)
  ];
  // Inside the example archive, its own link only confuses (persona review, 7 Dec 2026): leave it out there.
  if (/^\/mustermann-vandersample(\/|$)/.test(location.pathname)) EXPLORE = EXPLORE.filter(function (x) { return x[1].indexOf('/mustermann-vandersample/') < 0; });
  var COMPANY = archive ? [['About us', 'https://fourfrogs.family/about/'], ['Join the waitlist', 'https://fourfrogs.family/your-family/#waitlist'], ['Contact', 'https://fourfrogs.family/contact/'], ['Privacy notice', 'https://fourfrogs.family/privacy/']]   // waitlist: founder, 6 Dec, 2:56 am; About us: founder directive, 6 Dec, 2:34 pm
    : [['Join the waitlist', 'https://fourfrogs.family/your-family/#waitlist'], ['Contact', 'https://fourfrogs.family/contact/'], ['Privacy notice', 'https://fourfrogs.family/privacy/']];

  var FROG = '<svg class="ffcf-frog" viewBox="0 0 64 64" aria-hidden="true" focusable="false">' +
    '<ellipse cx="32" cy="40" rx="24" ry="17" fill="#cad942"/><circle cx="19" cy="22" r="9" fill="#cad942"/>' +
    '<circle cx="45" cy="22" r="9" fill="#cad942"/><circle cx="19" cy="21" r="4" fill="#f1e7cf"/>' +
    '<circle cx="45" cy="21" r="4" fill="#f1e7cf"/><circle cx="19" cy="21" r="2" fill="#2a1a2c"/>' +
    '<circle cx="45" cy="21" r="2" fill="#2a1a2c"/><path d="M21 43 Q32 51 43 43" fill="none" stroke="#2a1a2c" ' +
    'stroke-width="2" stroke-linecap="round"/><ellipse cx="17" cy="58" rx="8" ry="4" fill="#a9b636"/>' +
    '<ellipse cx="47" cy="58" rx="8" ry="4" fill="#a9b636"/></svg>';

  var CSS =
    '.ffcf{--p:#351f38;--dp:#4a2f4e;--c:#f1e7cf;--l:#cad942;background:var(--p);color:var(--c);border-top:6px solid var(--dp);' +
      'font:400 17px/1.55 Inter,system-ui,-apple-system,"Segoe UI",sans-serif;text-align:left;margin:12px 0 0;box-sizing:border-box}' +
    'footer.ffcf{padding:0;margin:12px 0 0}.ffcf-sheet footer.ffcf{margin:0}' +
    '.ffcf *,.ffcf *::before,.ffcf *::after{box-sizing:border-box}' +
    '.ffcf-in{max-width:1440px;margin:0 auto;padding:24px 48px 20px;display:grid;grid-template-columns:4fr 3fr 3fr;gap:32px;align-items:start}' +
    '.ffcf-brand a{display:inline-flex;align-items:center;gap:12px;min-height:44px;color:var(--c);text-decoration:none;' +
      'font:700 19px/1.2 "Grandstander",Georgia,serif;word-spacing:.22em}' +
    '.ffcf-frog{width:40px;height:40px;flex:none}' +
    '.ffcf-brand p{margin:4px 0 0;font-size:15px;line-height:1.55;color:var(--c)}' +
    '.ffcf h2{margin:0 0 4px;font:600 15px/1.4 Inter,system-ui,sans-serif;letter-spacing:.06em;text-transform:uppercase;color:var(--c)}' +
    '.ffcf ul{list-style:none;margin:0;padding:0}' +
    '.ffcf li a{display:flex;align-items:center;min-height:44px;color:var(--c);text-decoration:none;font-size:17px;overflow-wrap:anywhere}' +
    '.ffcf a:hover{color:#fff;text-decoration:underline;text-decoration-color:var(--l);text-decoration-thickness:2px;text-underline-offset:5px}' +
    '.ffcf a:focus-visible,.ffcf button:focus-visible{outline:3px solid var(--l)!important;outline-offset:3px!important;border-radius:4px}' +
    '@media (max-width:1023px){.ffcf-in{grid-template-columns:repeat(2,minmax(0,1fr));padding:24px 32px 20px;gap:24px}.ffcf-brand{grid-column:1/-1}}' +
    '@media (max-width:659px){.ffcf-in{display:block;padding:20px 16px 16px}.ffcf-frog{width:36px;height:36px}' +
      '.ffcf nav{margin-top:12px}.ffcf li a{min-height:44px;border-top:1px solid var(--dp);justify-content:space-between;gap:12px}' +
      '.ffcf li:last-child a{border-bottom:1px solid var(--dp)}' +
      '.ffcf li a::after{content:"";flex:none;width:9px;height:9px;border-right:2px solid var(--c);border-top:2px solid var(--c);transform:rotate(45deg);margin-right:6px}' +
      '.ffcf li a:focus-visible{outline-offset:-3px!important}}' +
    /* full-screen pages: the bar under the app, and the sheet */
    '.ffcf-bar{flex:none;display:flex;align-items:center;justify-content:center;gap:10px;width:100%;height:52px;margin:0;border:0;' +
      'border-top:1px solid #4a2f4e;background:#351f38;color:#f1e7cf;font:600 15px/1 Inter,system-ui,sans-serif;cursor:pointer;position:relative;z-index:5}' +
    '.ffcf-bar::after{content:"";width:8px;height:8px;border-left:2px solid #f1e7cf;border-top:2px solid #f1e7cf;transform:translateY(2px) rotate(45deg)}' +
    '.ffcf-bar:focus-visible{outline:3px solid #cad942!important;outline-offset:-5px!important;border-radius:0}' +
    '.ffcf-dim{position:fixed;inset:0;background:rgba(26,22,27,.55);z-index:1000}' +
    '.ffcf-sheet{position:fixed;left:0;right:0;bottom:0;max-height:82vh;max-height:82dvh;overflow:auto;z-index:1001;background:#351f38;' +
      'border-radius:16px 16px 0 0;box-shadow:0 -8px 30px rgba(0,0,0,.3)}' +
    '.ffcf-sheet .ffcf{margin:0;border-top:0}' +
    '.ffcf-close{display:flex;align-items:center;justify-content:center;gap:8px;min-height:44px;margin:8px 16px 0 auto;padding:0 16px;' +
      'border:1px solid #8a6a8d;border-radius:999px;background:transparent;color:#f1e7cf;font:600 15px/1 Inter,system-ui,sans-serif;cursor:pointer}' +
    '.ffcf-top{display:flex;justify-content:flex-end;padding:8px 8px 0}' +
    '@media (prefers-reduced-motion:reduce){.ffcf *,.ffcf-sheet{transition:none!important;animation:none!important}}';

  function links(items) {
    return '<ul>' + items.map(function (x) { return '<li><a href="' + x[1] + '">' + x[0] + '</a></li>'; }).join('') + '</ul>';
  }
  function footerHTML(idp) {
    return '<div class="ffcf-in">' +
      '<div class="ffcf-brand"><a href="https://fourfrogs.family/">' + FROG + '<span>Four Frogs Family</span></a>' +   // not "Made by": the tagline below already says Made (founder, 7 Dec 2026, 2:02 pm)
      '<p>Made with every generation in mind.</p></div>' +
      (EXPLORE.length ? '<nav aria-labelledby="' + idp + '-explore"><h2 id="' + idp + '-explore">Explore</h2>' + links(EXPLORE) + '</nav>' : '') +   // no empty Explore heading inside the example archive
      '<nav aria-labelledby="' + idp + '-company"><h2 id="' + idp + '-company">Company</h2>' + links(COMPANY) + '</nav>' +
      '</div>';
  }
  function addCSS() {
    var s = document.createElement('style'); s.id = 'ffcf-css'; s.textContent = CSS; document.head.appendChild(s);
  }
  function scrolling() {
    var f = document.createElement('footer'); f.className = 'ffcf'; f.innerHTML = footerHTML('ffcf');
    var old = document.querySelector('footer.band, .ff-band');
    if (old) old.parentNode.replaceChild(f, old); else document.body.appendChild(f);
    // A page's own closing note stays as page content above the footer; it is no longer a second footer landmark.
    [].forEach.call(document.querySelectorAll('footer:not(.ffcf)'), function (x) { if (!x.closest('.ffcf')) x.setAttribute('role', 'note'); });
  }
  function sheet() {
    var bar = document.createElement('button');
    bar.type = 'button'; bar.className = 'ffcf-bar'; bar.id = 'ffcf-bar';
    bar.setAttribute('aria-expanded', 'false'); bar.setAttribute('aria-controls', 'ffcf-sheet');
    bar.textContent = 'Four Frogs Family · Site info';
    document.body.appendChild(bar);
    var dim, box;
    function close() {
      if (!box) return;
      box.remove(); dim.remove(); box = dim = null;
      bar.setAttribute('aria-expanded', 'false'); document.removeEventListener('keydown', onKey, true); bar.focus();
    }
    function onKey(e) {
      if (e.key === 'Escape') { e.preventDefault(); close(); return; }
      if (e.key !== 'Tab' || !box) return;
      var f = [].slice.call(box.querySelectorAll('a[href],button')); if (!f.length) return;
      var first = f[0], last = f[f.length - 1];
      if (e.shiftKey && document.activeElement === first) { e.preventDefault(); last.focus(); }
      else if (!e.shiftKey && document.activeElement === last) { e.preventDefault(); first.focus(); }
    }
    function open() {
      dim = document.createElement('div'); dim.className = 'ffcf-dim'; dim.addEventListener('click', close);
      box = document.createElement('div'); box.className = 'ffcf-sheet'; box.id = 'ffcf-sheet';
      box.setAttribute('role', 'dialog'); box.setAttribute('aria-modal', 'true'); box.setAttribute('aria-label', 'Site info');
      box.innerHTML = '<div class="ffcf-top"><button type="button" class="ffcf-close">Close site info</button></div>' +
        '<footer class="ffcf">' + footerHTML('ffcfs') + '</footer>';
      document.body.appendChild(dim); document.body.appendChild(box);
      box.querySelector('.ffcf-close').addEventListener('click', close);
      bar.setAttribute('aria-expanded', 'true'); document.addEventListener('keydown', onKey, true);
      box.querySelector('.ffcf-close').focus();
    }
    bar.addEventListener('click', function () { box ? close() : open(); });
  }
  // Archive pages: the row with the section menu and Home stays on screen while you scroll (founder, 7 Dec 2026, 4:26 pm).
  // Only that row stays: anything above it in the header (the branch pills, moved up on phones) scrolls away.
  function stickyMenu() {
    var h = document.querySelector('header.top'), nav = h && h.querySelector('nav.site-nav');
    if (!h || !nav) return;
    var st = document.createElement('style'); st.id = 'ffsh-css';
    st.textContent = 'header.top.ffsh{position:sticky;z-index:45}' +
      '@media (max-width:899px){header.top.ffsh>.lead,header.top.ffsh>.bar{order:-5!important}}' +   // these scroll away; Home and the menu stay

      'html.ffsh-on{scroll-padding-top:calc(var(--ffh,0px) + 8px)}' +
      'html.ffsh-on .crown,html.ffsh-on .pp-bar,html.ffsh-on #x-stage,html.ffsh-on .ystrip{top:var(--ffh,0px)!important}' +
      'html.ffsh-on .lanehead{top:calc(var(--ffh,0px) + 92px)!important}' +
      'html.ffsh-on #x-left,html.ffsh-on #x-side{top:calc(var(--ffh,0px) + 12px)!important}';
    document.head.appendChild(st);
    h.classList.add('ffsh'); document.documentElement.classList.add('ffsh-on');
    function fit() {
      // Short windows (phones on their side, 200% zoom): the bar would take too much of the screen, so it scrolls normally.
      var on = window.innerHeight >= 500;
      h.classList.toggle('ffsh', on); document.documentElement.classList.toggle('ffsh-on', on);
      if (!on) { h.style.top = ''; h.style.minHeight = ''; return; }
      // Home and Bigger text are positioned inside the header on some pages: keep the bar tall enough to hold them.
      h.style.minHeight = '';
      var hb = h.getBoundingClientRect().bottom, low = hb;
      [].forEach.call(h.querySelectorAll('.site-home,.ff-textsize'), function (x) { var b = x.getBoundingClientRect(); if (b.height) low = Math.max(low, b.bottom + 6); });
      if (low > hb + 1) h.style.minHeight = Math.ceil(h.getBoundingClientRect().height + (low - hb)) + 'px';
      var hr = h.getBoundingClientRect(), home = h.querySelector('.site-home');
      var rowTop = nav.getBoundingClientRect().top; if (home) rowTop = Math.min(rowTop, home.getBoundingClientRect().top);
      var hide = Math.max(0, Math.round(rowTop - hr.top - 6)); if (hide < 12) hide = 0;
      h.style.top = (-hide) + 'px';
      document.documentElement.style.setProperty('--ffh', Math.round(hr.height - hide) + 'px');
    }
    fit(); window.addEventListener('resize', fit);
    if (window.ResizeObserver) new ResizeObserver(fit).observe(h);
  }
  function start() { addCSS(); if (fullScreen) sheet(); else { scrolling(); if (archive) stickyMenu(); } }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', start); else start();
})();

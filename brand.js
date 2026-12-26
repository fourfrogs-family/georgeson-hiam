/* The "Made by" band that used to be drawn here is replaced by the corporate footer, ff-footer.js
   (MKT-FOOTER-001, founder 6 Dec 2026, 1:27 am). */

/* a11y Round 7 (Dec 2026): keyboard and screen-reader help for the viewer and pop-ups. Works on any page that has them;
   does nothing on pages that don't. A7.3 focus in and back, A7.4 picture alt text, A7.5 reduced motion for d3. */
(function () {
  var reduce = window.matchMedia && matchMedia("(prefers-reduced-motion: reduce)").matches;
  // A7.5: d3 transitions (the Wheel) run instantly when the visitor asked for less motion.
  if (reduce && window.d3 && d3.transition && d3.transition.prototype) {
    var tp = d3.transition.prototype, dur = tp.duration, del = tp.delay;
    tp.duration = function () { return arguments.length ? dur.call(this, 0) : dur.call(this); };
    tp.delay = function () { return arguments.length ? del.call(this, 0) : del.call(this); };
  }
  var lastAct = 0;
  ["keydown", "pointerdown"].forEach(function (t) { document.addEventListener(t, function () { lastAct = Date.now(); }, true); });
  function visible(el) { return !!el && !el.classList.contains("hidden") && getComputedStyle(el).display !== "none" && el.getClientRects().length > 0; }
  function focusables(el) {
    return [].slice.call(el.querySelectorAll('a[href],button,input,select,textarea,[tabindex]:not([tabindex="-1"])'))
      .filter(function (x) { return !x.disabled && x.getClientRects().length > 0 && getComputedStyle(x).visibility !== "hidden"; });
  }
  // A7.3: the viewer and pop-ups. [box, title id, first control to focus]
  var MODALS = [["lightbox-modal", "lb-title", "lb-close"], ["photo-lightbox", "lightbox-title", "lightbox-close-btn"],
                ["share-modal", "share-title", null], ["people-modal", null, null]];
  var open = [];
  function setup() {
    MODALS.forEach(function (m) {
      var el = document.getElementById(m[0]); if (!el) return;
      var box = el.querySelector('[role="dialog"]') || el;
      if (!box.getAttribute("role")) box.setAttribute("role", "dialog");
      box.setAttribute("aria-modal", "true");
      if (m[1] && document.getElementById(m[1]) && !box.getAttribute("aria-labelledby")) box.setAttribute("aria-labelledby", m[1]);
      var was = visible(el), opener = null;
      new MutationObserver(function () {
        var now = visible(el); if (now === was) return; was = now;
        if (now) {
          opener = document.activeElement; open.push(el);
          setTimeout(function () {
            var first = (m[2] && document.getElementById(m[2])) || focusables(el)[0];
            if (first && !el.contains(document.activeElement)) first.focus();
          }, 60);
        } else {
          open = open.filter(function (x) { return x !== el; });
          if (opener && document.contains(opener) && opener.getClientRects().length) opener.focus();
          opener = null;
        }
      }).observe(el, { attributes: true, attributeFilter: ["class", "style", "hidden"] });
    });
    // Tab stays inside the pop-up that is open.
    document.addEventListener("keydown", function (e) {
      if (e.key !== "Tab" || !open.length) return;
      var el = open[open.length - 1], f = focusables(el); if (!f.length) return;
      var a = f[0], z = f[f.length - 1];
      if (!el.contains(document.activeElement)) { e.preventDefault(); a.focus(); }
      else if (e.shiftKey && document.activeElement === a) { e.preventDefault(); z.focus(); }
      else if (!e.shiftKey && document.activeElement === z) { e.preventDefault(); a.focus(); }
    });
    // Esc closes the viewer on pages whose viewer had no Esc of its own (the StoryMap). Pages that already close it
    // on Esc have hidden it by now, so this does nothing there.
    document.addEventListener("keydown", function (e) {
      if (e.key !== "Escape" || !open.length) return;
      var el = open[open.length - 1]; if (!visible(el)) return;
      var m = MODALS.filter(function (x) { return x[0] === el.id; })[0], c = m && m[2] && document.getElementById(m[2]);
      if (c) c.click();
    });
    // A7.4: the viewer's picture is described by its heading.
    [["lb-img", "lb-title"], ["lightbox-img", "lightbox-title"]].forEach(function (p) {
      var img = document.getElementById(p[0]), t = document.getElementById(p[1]); if (!img || !t) return;
      function sync() { img.alt = (t.textContent || "").trim() || "Family record"; }
      new MutationObserver(sync).observe(img, { attributes: true, attributeFilter: ["src"] });
      new MutationObserver(sync).observe(t, { childList: true, characterData: true, subtree: true });
    });
    // A7.3: choosing a person on the Wheel (from search or a wedge) moves focus to their card's name.
    if (typeof window.selectAncestor === "function" && document.getElementById("dossier-content")) {
      var sa = window.selectAncestor;
      window.selectAncestor = function () {
        var r = sa.apply(this, arguments), userAct = Date.now() - lastAct < 800;
        if (userAct) setTimeout(function () {
          var h = document.querySelector("#dossier-content h1, #dossier-content h2, #dossier-content h3");
          if (h) { h.setAttribute("tabindex", "-1"); h.focus({ preventScroll: true }); }
        }, 120);
        return r;
      };
    }
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", setup); else setup();
})();

/* Bigger text (Dec 2026): the button beside Home. Whole page 25% bigger, remembered in this browser.
   The size itself is set before the page draws by one line in <head>; this adds the button and keeps it in step. */
(function () {
  var KEY = "ff-bigger-text", on = document.documentElement.classList.contains("ff-big");
  function label() { return on ? "Normal text" : "Bigger text"; }
  function add() {
    var home = document.querySelector(".site-home"); if (!home || document.querySelector(".ff-textsize")) return;
    var b = document.createElement("button"); b.type = "button"; b.className = "ff-textsize"; b.setAttribute("aria-pressed", String(on));
    b.innerHTML = '<span class="aa" aria-hidden="true">A<span>A</span></span><span class="w">' + label() + "</span>";
    b.addEventListener("click", function () {
      on = !on; try { localStorage.setItem(KEY, on ? "1" : "0"); } catch (e) {}
      document.documentElement.classList.toggle("ff-big", on);
      b.setAttribute("aria-pressed", String(on)); b.querySelector(".w").textContent = label();
      window.dispatchEvent(new Event("resize"));
    });
    home.insertAdjacentElement("afterend", b);
    // Brand pass (7 Dec 2026): on a computer the button sits beside Home at Home's own height, whatever sits above
    // the header (the brand bar), so it is never covered.
    function align() {
      b.style.top = "";
      if (getComputedStyle(b).position === "absolute" && b.offsetParent === home.offsetParent) b.style.top = home.offsetTop + "px";
    }
    align(); window.addEventListener("resize", align); window.addEventListener("load", align);
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", add); else add();
})();

/* N22-SHOWING (Halley's pick B, 4 Dec 2026; tools/pills_one_rule.py): a short line under the branch pills names
   what is on ("Showing: Georgeson and Rosenow"). Nothing when All is on. Reads each pill's aria-pressed. */
(function () {
  var ROWS = ["#pills", "#branch-pills", "#all-branches-tab"];
  function rowOf(sel) { var el = document.querySelector(sel); return el && sel === "#all-branches-tab" ? el.parentElement : el; }
  function words(list) { return list.length < 2 ? list.join("") : list.slice(0, -1).join(", ") + " and " + list[list.length - 1]; }
  function paint(row) {
    var btns = Array.prototype.filter.call(row.querySelectorAll("button"), function (b) { return b.hasAttribute("aria-pressed"); });
    if (!btns.length) return;
    var all = btns.filter(function (b) { return /^All\b/.test(b.textContent.trim()); })[0];
    var on = btns.filter(function (b) { return b !== all && b.getAttribute("aria-pressed") === "true"; })
      .map(function (b) { return b.textContent.replace(/\s+/g, " ").trim(); });
    var line = row.querySelector(":scope > .ff-showing");
    var text = (all && all.getAttribute("aria-pressed") === "true") || !on.length ? "" : "Showing: " + words(on);
    if (!text) { if (line) line.remove(); return; }
    if (!line) { line = document.createElement("span"); line.className = "ff-showing"; line.setAttribute("aria-live", "polite"); row.appendChild(line); }
    if (line.textContent !== text) line.textContent = text;
    if (getComputedStyle(row).flexWrap === "nowrap") row.style.flexWrap = "wrap";
  }
  function watch() {
    ROWS.forEach(function (sel) {
      var row = rowOf(sel); if (!row || row.dataset.ffShowing) return;
      row.dataset.ffShowing = "1";
      var busy = false;
      new MutationObserver(function () { if (busy) return; busy = true; paint(row); busy = false; })
        .observe(row, { childList: true, subtree: true, attributes: true, attributeFilter: ["aria-pressed"] });
      paint(row);
    });
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", watch); else watch();
  window.addEventListener("load", watch);
})();
/* /N22-SHOWING */

/* HDR-13DEC (Halley, 13 Dec 2026, pick A): a My account button in every archive header, beside the menu.
   15 Dec 2026 (Founder directive "Account menu and account management"): what the menu holds is drawn by the shared
   account menu, /assets/engine/account/v1.0.0/ff-account.js (signed out: Sign in, Create an account, Preferences; signed
   in: name, role here, My account, My Wheels, Preferences, Sign out). Until it loads, or if it can't, the menu offers
   Sign in and Preferences. tools/header_wheel_13dec.py, same in all three archives. */
(function () {
  var ACCOUNT_JS = "/assets/engine/account/v1.0.0/ff-account.js";
  var ICON = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="8" r="4"/><path d="M4 20.5c1.6-3.6 4.6-5.5 8-5.5s6.4 1.9 8 5.5"/></svg>';
  function add() {
    var nav = document.querySelector("header nav.site-nav, .sitebar nav.site-nav");
    if (!nav || document.querySelector(".ff-acct")) return;
    var wrap = document.createElement("div"); wrap.className = "ff-acct-w";
    var b = document.createElement("button"); b.type = "button"; b.className = "ff-acct";
    b.setAttribute("aria-expanded", "false"); b.setAttribute("aria-controls", "ff-acct-menu"); b.setAttribute("aria-label", "My account");
    b.innerHTML = ICON + '<span class="w">Account</span>';
    var m = document.createElement("div"); m.className = "ff-acct-menu"; m.id = "ff-acct-menu"; m.hidden = true;
    var back = encodeURIComponent(location.pathname + location.search + location.hash);
    m.innerHTML = '<ul><li><a href="/sign-in/?next=' + back + '">Sign in</a></li><li><button type="button" class="ffcf-set">Preferences</button></li></ul>';
    wrap.appendChild(b); wrap.appendChild(m);
    var sc = document.createElement("script"); sc.src = ACCOUNT_JS; sc.async = true;
    sc.onload = function () { if (window.FFAccount) FFAccount.mount(b, m); };
    document.head.appendChild(sc);
    // a computer: inside the dark menu bar, at its right end; a phone: after the menu, beside Bigger text (brand.css)
    var wide = window.matchMedia("(min-width: 900px)");
    function place() { if (wide.matches) { if (wrap.parentElement !== nav) nav.appendChild(wrap); } else if (wrap.parentElement === nav || !wrap.parentElement) nav.insertAdjacentElement("afterend", wrap); }
    place();
    if (wide.addEventListener) wide.addEventListener("change", place); else if (wide.addListener) wide.addListener(place);
    // the archive home page: its phone row of branch links goes above Home, where every other page has its branch names
    var famP = document.querySelector(".fam-phone"), bar = document.querySelector(".sitebar");
    if (famP && bar && famP.compareDocumentPosition(bar) & Node.DOCUMENT_POSITION_PRECEDING) bar.insertAdjacentElement("beforebegin", famP);
    // the phone layout puts it beside Bigger text; on a computer it follows the menu (brand.css HDR-13DEC)
    function show(on) {
      m.hidden = !on; b.setAttribute("aria-expanded", String(on));
      if (on) { var f = m.querySelector("a, button"); if (f) f.focus(); }
    }
    b.addEventListener("click", function () { show(m.hidden); });
    m.addEventListener("click", function (e) { if (e.target.closest("a, button")) show(false); });
    document.addEventListener("click", function (e) { if (!m.hidden && !wrap.contains(e.target)) show(false); });
    document.addEventListener("keydown", function (e) { if (e.key === "Escape" && !m.hidden) { show(false); b.focus(); } });
    wrap.addEventListener("focusout", function (e) { if (!m.hidden && e.relatedTarget && !wrap.contains(e.relatedTarget)) show(false); });
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", add); else add();
  // Wheel, coloured by branch: the key row is the branch pills, in the look of the Origin pattern's pills (Halley, 15 Dec
  // 2026: "branches need to become clickable pills"). One row, the same place and height as every other key row, with
  // the Origin row's arrows at both ends. All + one pill per branch, from FF_LINES_DATA: a ?share= link has already cut
  // that list (branch-share.js), so a pill can never bring back a branch the link leaves out, and All means everyone
  // the link shares. A pill changes the visitor's choice ("You're exploring", FFExplore) the way Change does; one pill
  // shows that branch alone, more pills show those branches together, All (or every pill) shows everyone. A page
  // without the explore shell gets the same by pressing its own hidden branch buttons.
  function branchNote() {
    var keys = document.getElementById("wh-keys");
    if (!keys) return false;
    if (document.getElementById("ff-branch-note")) return true;
    var n = document.createElement("div"); n.id = "ff-branch-note";
    var D = window.FF_LINES_DATA, B = D && D.branches ? D.branches.filter(function (b) { return b && b.key && b.name && b.color; }) : [];
    var O = window.FFShare && FFShare.known && FFShare.known.length ? FFShare.known : [];   // the archive's own family order
    B.sort(function (x, y) { var i = O.indexOf(x.key), j = O.indexOf(y.key); return (i < 0 ? 99 : i) - (j < 0 ? 99 : j); });
    if (!B.length) { n.textContent = "Each colour is a family branch."; keys.appendChild(n); return true; }
    var ALLK = B.map(function (b) { return b.key; }), NAME = {};
    B.forEach(function (b) { NAME[b.key] = b.name; });
    n.setAttribute("role", "group"); n.setAttribute("aria-label", "Family branches. The colours on the Wheel");
    var row = document.createElement("div"); row.className = "ff-bp-row";
    function arrow(id, txt, label) { var b = document.createElement("button"); b.type = "button"; b.id = id; b.className = "cty-arr ff-bp-arr"; b.textContent = txt; b.setAttribute("aria-label", label); b.title = label; return b; }
    var prev = arrow("ff-bp-prev", "‹", "Earlier branches"), next = arrow("ff-bp-next", "More ›", "More branches");
    function pill(k, name, color) {
      var b = document.createElement("button"); b.type = "button"; b.className = "ff-bp"; b.setAttribute("data-k", k);
      if (color) { var sw = document.createElement("span"); sw.className = "ff-bp-sw"; sw.style.background = color; sw.setAttribute("aria-hidden", "true"); b.appendChild(sw); }
      var t = document.createElement("span"); t.textContent = name; b.appendChild(t);
      b.addEventListener("click", function () { choose(k); });
      return b;
    }
    row.appendChild(pill("", "All"));
    B.forEach(function (b) { row.appendChild(pill(b.key, b.name, b.color)); });
    n.appendChild(prev); n.appendChild(row); n.appendChild(next);
    keys.appendChild(n);
    function nativeBtns() { var box = document.getElementById("branch-pills"); return box ? [].slice.call(box.querySelectorAll("button")) : []; }
    function nativeKey(el) {
      var t = (el.textContent || "").replace(/\s+/g, " ").trim().toLowerCase();
      if (/^all\b/.test(t)) return "";
      for (var i = 0; i < ALLK.length; i++) if (t.indexOf(NAME[ALLK[i]].toLowerCase()) === 0) return ALLK[i];
      return null;
    }
    // what is shown now: list = the branches picked (empty = everyone); exact = only whole branches are picked
    function current() {
      var X = window.FFExplore;
      if (X && X.state) {
        var st = X.state() || {}, list = (X.branches() || []).filter(function (k) { return ALLK.indexOf(k) >= 0; });
        var exact = !st.p && !st.l && !(st.cmp && st.cmp.some(function (k) { return String(k).indexOf("|") >= 0; }));
        return { list: list, exact: exact };
      }
      var on = []; nativeBtns().forEach(function (el) { var k = nativeKey(el); if (k && el.getAttribute("aria-pressed") === "true" && on.indexOf(k) < 0) on.push(k); });
      return { list: on.length >= ALLK.length ? [] : on, exact: true };
    }
    function choose(k) {
      var X = window.FFExplore;
      if (X && X.set) {
        if (!k) X.everyone();
        else {
          var c = current(), sel = c.exact ? c.list.slice() : [], i = sel.indexOf(k);
          if (i >= 0) sel.splice(i, 1); else sel.push(k);
          sel = ALLK.filter(function (x) { return sel.indexOf(x) >= 0; });
          if (!sel.length || sel.length >= ALLK.length) X.everyone();
          else if (sel.length === 1) X.set({ b: sel[0] });
          else X.set({ cmp: sel });
        }
      } else {
        var el = nativeBtns().filter(function (x) { return nativeKey(x) === k; })[0]; if (el) el.click();
      }
      paint(); setTimeout(paint, 300);
    }
    function paint() {
      var c = current(), all = !c.list.length;
      [].forEach.call(row.querySelectorAll(".ff-bp"), function (b) {
        var k = b.getAttribute("data-k"), on = k ? c.list.indexOf(k) >= 0 : all;
        b.setAttribute("aria-pressed", String(on));
        b.title = k ? (on ? "Take the " + NAME[k] + " branch off" : "Show the " + NAME[k] + " branch") : "Show the whole family";
      });
      ends();
    }
    function ends() {
      var s = row.scrollLeft < 4, e = row.scrollLeft + row.clientWidth >= row.scrollWidth - 4;
      prev.setAttribute("aria-disabled", String(s)); next.setAttribute("aria-disabled", String(e)); row.classList.toggle("more", !e);
    }
    var still = matchMedia("(prefers-reduced-motion: reduce)");
    prev.addEventListener("click", function () { if (prev.getAttribute("aria-disabled") !== "true") row.scrollBy({ left: -row.clientWidth * 0.8, behavior: still.matches ? "auto" : "smooth" }); });
    next.addEventListener("click", function () {
      if (next.getAttribute("aria-disabled") === "true") return;
      var r = row.getBoundingClientRect(), cut = [].filter.call(row.children, function (k) { return k.getBoundingClientRect().right > r.right - 30; })[0];
      row.scrollBy({ left: cut ? cut.getBoundingClientRect().left - r.left : row.clientWidth * 0.8, behavior: still.matches ? "auto" : "smooth" });
    });
    row.addEventListener("scroll", ends, { passive: true }); window.addEventListener("resize", ends);
    document.addEventListener("ff-family-change", paint);
    var nb = document.getElementById("branch-pills");
    if (nb && window.MutationObserver) new MutationObserver(function () { setTimeout(paint, 0); }).observe(nb, { subtree: true, childList: true, attributes: true, attributeFilter: ["aria-pressed"] });
    paint(); setTimeout(paint, 800); window.addEventListener("load", function () { setTimeout(paint, 1200); });
    return true;
  }
  if (!branchNote()) { var tries = 0, t = setInterval(function () { if (branchNote() || ++tries > 40) clearInterval(t); }, 250); }
  // Counts as one compact row of number + icon (Halley, 13 Dec 4:13 pm PT: "57 ancestors / 68 photos and documents
  // is taking up way too much room ... maybe 57 and then a person icon"; 4:14 pm: all pages, the Timeline too).
  // The page's own code keeps writing words ("57 ancestors"); this turns them into icons, and the words stay as the
  // control's accessible name, so screen readers still hear "57 ancestors".
  var IC = {
    person: '<path d="M12 12a4 4 0 1 0 0-8 4 4 0 0 0 0 8zm-7 8a7 7 0 0 1 14 0"/>',
    photo: '<path d="M4 8h3l2-3h6l2 3h3v11H4z"/><circle cx="12" cy="13" r="3.5"/>',
    doc: '<path d="M7 3h7l4 4v14H7z"/><path d="M14 3v4h4M10 12h5M10 16h5"/>',
    place: '<path d="M12 21s-6-6.2-6-11a6 6 0 0 1 12 0c0 4.8-6 11-6 11z"/><circle cx="12" cy="10" r="2.2"/>',
    event: '<path d="M6 21V4M6 4h11l-2 4 2 4H6"/>'
  };
  var KIND = { ancestor: "person", ancestors: "person", people: "person", person: "person", photo: "photo", photos: "photo",
    document: "doc", documents: "doc", record: "doc", records: "doc", place: "place", places: "place",
    milestone: "event", milestones: "event" };
  function svg(k) { return '<svg class="ff-ic" viewBox="0 0 24 24" aria-hidden="true" focusable="false">' + IC[k] + "</svg>"; }
  function iconise(el) {
    if (!el || el.dataset.ffBusy) return;
    var raw = el.textContent.replace(/\s+/g, " ").trim();
    var re = /(\d[\d,]*)\s+(ancestors?|people|person|photos?|documents?|records?|places?|milestones?)\b/gi, m, out = "";
    while ((m = re.exec(raw))) out += '<span class="ff-cnt">' + m[1] + svg(KIND[m[2].toLowerCase()]) + "</span>";
    if (!out) return;
    el.dataset.ffBusy = "1";
    // the words go in a visually hidden span, so screen readers read them on a button and on a plain span alike (06 F-bp-e)
    var words = raw.replace(/\s*[→›]\s*$/, "");
    if (!el.title) el.title = words;
    el.innerHTML = '<span class="ff-cnt-row" aria-hidden="true">' + out + '</span><span class="ff-cnt-sr"></span>';
    el.querySelector(".ff-cnt-sr").textContent = words; el.classList.add("ff-counts");
    delete el.dataset.ffBusy;
  }
  var COUNT_IDS = ["line-people-btn", "line-docs-btn", "tl-docs-badge", "tl-count-badge"];
  function watchCounts() {
    var found = false;
    COUNT_IDS.forEach(function (id) {
      var el = document.getElementById(id);
      if (!el || el.dataset.ffWatch) return;
      found = true; el.dataset.ffWatch = "1"; iconise(el);
      new MutationObserver(function () { if (!el.querySelector(".ff-cnt-sr")) iconise(el); })
        .observe(el, { childList: true, characterData: true, subtree: true });
    });
    var row = document.getElementById("line-people-btn");
    if (row && row.parentElement) row.parentElement.classList.add("ff-count-row");
    return found;
  }
  if (!watchCounts()) { var ct = 0, cti = setInterval(function () { if (watchCounts() || ++ct > 40) clearInterval(cti); }, 250); }
  // Map of moves, all branches: the overview writes its own count buttons (.ov-count) and rewrites them as the map changes
  function ovCounts() {
    // and a place count after them, which opens Places on the map (Halley: "XX places icon")
    document.querySelectorAll(".ov-counts").forEach(function (row) {
      if (row.querySelector(".ff-place") || typeof window.ovStops !== "function") return;
      var n = 0;
      try { var seen = {}; window.ovStops().forEach(function (e) { if (e && e.loc && !seen[e.loc]) { seen[e.loc] = 1; n++; } }); } catch (err) { return; }
      var go = document.getElementById("mf-places");
      if (!n || !go) return;
      var b = document.createElement("button"); b.type = "button"; b.className = "ov-count ff-place";
      b.title = "Show the places on the map"; b.textContent = n + (n === 1 ? " place" : " places");
      b.addEventListener("click", function () { var g = document.getElementById("mf-places"); if (g) g.click(); });
      row.appendChild(b);
    });
    document.querySelectorAll(".ov-count").forEach(function (el) { if (!el.querySelector(".ff-cnt-sr")) iconise(el); });
  }
  if (document.getElementById("line-filters") || document.querySelector(".ov-count")) {
    var ovT = 0;
    new MutationObserver(function () { if (!ovT) ovT = setTimeout(function () { ovT = 0; ovCounts(); }, 30); })
      .observe(document.body, { childList: true, subtree: true, characterData: true });
    ovCounts();
  }
})();
/* /HDR-13DEC */
/* COUNCIL-14DEC: the open My account menu always ends on screen. Its height is set from where it actually opens
   (headers differ by page and Bigger text zooms the page), and it scrolls inside itself (Council 13 Dec, item 3). */
(function () {
  function fit() {
    var m = document.getElementById("ff-acct-menu");
    if (!m || m.hidden) return;
    m.style.maxHeight = "";
    var z = parseFloat(getComputedStyle(document.documentElement).zoom) || 1;
    var r = m.getBoundingClientRect();
    var room = (window.innerHeight - r.top - 8) / z;
    if (r.bottom > window.innerHeight - 8) m.style.maxHeight = Math.max(120, Math.floor(room)) + "px";
  }
  document.addEventListener("click", function (e) { if (e.target.closest && e.target.closest(".ff-acct")) setTimeout(fit, 0); });
  window.addEventListener("resize", fit);
})();
/* /COUNCIL-14DEC */

/* ADD-15DEC (Halley, 14 Dec 2026: "an immediately recognizable Add something action"). tools/add_something_15dec.py,
   same in all three archives. Always shown, before My account (under it, full width, below 375 px). */
(function () {
  var ICON = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" aria-hidden="true"><path d="M12 5v14M5 12h14"/></svg>';
  function add() {
    if (document.querySelector(".ff-add")) return;
    var acct = document.querySelector(".ff-acct-w"); if (!acct) return false;
    var a = document.createElement("a"); a.className = "ff-add"; a.href = "add.html";   /* ADD-PAGE-26DEC: the family's own Add something page */
    a.innerHTML = ICON + '<span>Add something</span>'; a.title = 'Add something';
    acct.insertAdjacentElement("beforebegin", a);
    // keep it beside My account when the account button moves between the phone row and the menu bar
    new MutationObserver(function () { if (a.nextElementSibling !== acct && acct.parentElement) acct.insertAdjacentElement("beforebegin", a); })
      .observe(document.body, { childList: true, subtree: true });
    return true;
  }
  function go() { if (add() === false) setTimeout(go, 50); }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", go); else go();
})();
/* /ADD-15DEC */

/* VIEWER-FRESH-19DEC (FQC-050, same in all three archives): when a viewer turns to the next picture, the old
   picture is hidden until the new one has loaded, so a title and caption never sit over someone else's photo. */
(function () {
  var IDS = ["v-img", "lb-img", "lightbox-img"];
  var css = document.createElement("style");
  css.textContent = "img.ff-img-wait{visibility:hidden}";
  document.head.appendChild(css);
  function watch(im) {
    if (!im || im.dataset.ffFresh) return; im.dataset.ffFresh = "1";
    function done() { im.classList.remove("ff-img-wait"); }
    im.addEventListener("load", done); im.addEventListener("error", done);
    new MutationObserver(function () {
      if (im.getAttribute("src") && !im.complete) im.classList.add("ff-img-wait"); else done();
    }).observe(im, { attributes: true, attributeFilter: ["src"] });
  }
  function go() { IDS.forEach(function (id) { watch(document.getElementById(id)); }); }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", go); else go();
})();
/* /VIEWER-FRESH-19DEC */

/* FAMILY-ONLY-PHOTO-19DEC (same in all three archives): a few photos are kept for signed-in family only (family-media.html).
   On the open site their picture can't load, so show a quiet note where the picture would be, never a broken image. */
(function () {
  var css = document.createElement("style");
  css.textContent = ".ff-img-family{position:relative;background:#efe8da!important}.ff-img-family>img.ff-img-gone{visibility:hidden!important}" +
    ".ff-img-family::after{content:attr(data-ff-note);position:absolute;inset:0;display:flex;align-items:center;justify-content:center;padding:8px;text-align:center;font:600 12px/1.35 Inter,system-ui,sans-serif;color:#4a4250;pointer-events:none}";
  document.head.appendChild(css);
  document.addEventListener("error", function (e) {
    var im = e.target;
    if (!im || im.tagName !== "IMG" || !/(^|\/)(thumbs|frames|web|images)\/img-[a-z0-9]{10}\.jpg(\?|$)/.test(im.getAttribute("src") || "")) return;
    var box = im.parentElement; if (!box) return;
    im.classList.add("ff-img-gone"); im.classList.remove("ff-img-wait");
    box.classList.add("ff-img-family"); box.setAttribute("data-ff-note", "Family photo: sign in to see it");
  }, true);
  document.addEventListener("load", function (e) {   // the next picture in a viewer loaded: take the note away
    var im = e.target; if (!im || im.tagName !== "IMG" || !im.classList.contains("ff-img-gone")) return;
    im.classList.remove("ff-img-gone"); if (im.parentElement) im.parentElement.classList.remove("ff-img-family");
  }, true);
})();
/* /FAMILY-ONLY-PHOTO-19DEC */

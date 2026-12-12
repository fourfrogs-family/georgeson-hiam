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

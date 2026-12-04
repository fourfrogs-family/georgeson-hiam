/* Load the lighter copy of a big picture (web/<name>.jpg, about 2000 px) instead of the full scan,
   and the full scan again when someone presses Zoom in. Originals are untouched.
   The list of pictures that have a copy is in pictures-web.js (tools/pictures_web.py). 3 Dec 2026. */
(function () {
  var W = window.FF_WEB; if (!W || !W.names) return;
  var HAS = {}; W.names.forEach(function (n) { HAS[n] = 1; });
  var DIR = W.dir || '';
  function light(u) {
    if (!u || typeof u !== 'string' || /^(data:|blob:|https?:|\/\/)/i.test(u)) return null;
    var q = u.search(/[?#]/), path = q < 0 ? u : u.slice(0, q);
    if (DIR && path.indexOf(DIR) !== 0) return null;
    var rest = path.slice(DIR.length); if (rest.indexOf('/') >= 0) return null;
    var name; try { name = decodeURIComponent(rest); } catch (e) { name = rest; }
    if (name.normalize) name = name.normalize('NFC');
    if (!HAS[name]) return null;
    return DIR + 'web/' + encodeURIComponent(name.replace(/\.[^.]+$/, '')) + '.jpg';
  }
  var d = Object.getOwnPropertyDescriptor(HTMLImageElement.prototype, 'src');
  var setA = Element.prototype.setAttribute;
  function choose(img, u) {
    var l = light(u);
    if (!l) { delete img.dataset.ffFull; return u; }
    img.dataset.ffFull = u;
    return img.classList.contains('is-zoomed') ? u : l;
  }
  if (d && d.set) Object.defineProperty(HTMLImageElement.prototype, 'src', {
    configurable: true, enumerable: d.enumerable, get: d.get,
    set: function (v) { d.set.call(this, choose(this, v)); }
  });
  Element.prototype.setAttribute = function (k, v) {
    if (this instanceof HTMLImageElement && String(k).toLowerCase() === 'src') v = choose(this, v);
    return setA.call(this, k, v);
  };
  function fix(img) {
    var a = img.getAttribute('src'); if (!a || img.dataset.ffFull) return;
    var l = light(a); if (!l) return;
    img.dataset.ffFull = a; if (!img.classList.contains('is-zoomed')) setA.call(img, 'src', l);
  }
  new MutationObserver(function (ms) {
    ms.forEach(function (m) {
      if (m.type === 'childList') m.addedNodes.forEach(function (n) {
        if (n.nodeType !== 1) return;
        if (n.tagName === 'IMG') fix(n); else if (n.querySelectorAll) n.querySelectorAll('img[src]').forEach(fix);
      });
      else if (m.type === 'attributes' && m.target.tagName === 'IMG' && m.target.dataset.ffFull &&
               m.target.classList.contains('is-zoomed') && m.target.getAttribute('src') !== m.target.dataset.ffFull) {
        setA.call(m.target, 'src', m.target.dataset.ffFull);   // Zoom in: the full scan
      }
    });
  }).observe(document.documentElement, { childList: true, subtree: true, attributes: true, attributeFilter: ['class'] });
  document.addEventListener('DOMContentLoaded', function () { document.querySelectorAll('img[src]').forEach(fix); });
})();

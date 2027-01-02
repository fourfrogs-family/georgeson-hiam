/* The gift edition uses the same short-lived links as the family clippings.
   Only the catalog loads on entry. A reader opening a clipping fetches its image group. */
(function () {
  'use strict';
  var edition = 'gh-gazette-7c4f31-', pending = null, ready = false;
  var groups = new Map();
  async function read(part) {
    var media = window.FF_FAMILY_MEDIA;
    if (!media || !media.links || !Number.isInteger(part) || part < 1 || part > 22) throw new Error('Edition unavailable');
    var file = edition + part + '.json', api = new URL(media.links);
    api.searchParams.set('n', file);
    var opts = { credentials: 'omit', cache: 'no-store', referrerPolicy: 'no-referrer', redirect: 'error' };
    var response = await fetch(api.href, opts);
    if (!response.ok) throw new Error('Clipping link unavailable');
    var link = (await response.json())[file];
    if (!link || new URL(link).origin !== api.origin ||
        new URL(link).pathname !== '/storage/v1/object/sign/' + media.bucket + '/' + file) throw new Error('Unknown clipping');
    var result = await fetch(link, opts);
    if (!result.ok) throw new Error('Clipping unavailable');
    var values = await result.json();
    if (!Array.isArray(values)) throw new Error('Invalid edition');
    return values;
  }
  function article(row) {
    var branch = row.branch.toLowerCase();
    if (!row.title || !row.desc || !Number.isInteger(row.year) || !Array.isArray(row.views) ||
        !Array.isArray(row.links) || !/^(georgeson|rosenow|hiam|berg)$/.test(branch)) throw new Error('Incomplete article');
    return {
      head: row.title, y: row.year, date: row.date, bs: [branch], who: row.who || [],
      deck: row.status, body: row.desc.split(/\n\n+/), cite: 'Source: ' + row.cite, summaryOnly: true,
      tags: [row.date, row.branch, row.kind], gift: { kind: row.kind, views: row.views, links: row.links }
    };
  }
  function notice(msg, retry) {
    var n = document.getElementById('pd-edition'), paper = document.getElementById('pd');
    if (!n) {
      n = document.createElement('p'); n.id = 'pd-edition'; n.setAttribute('role', 'status');
      n.style.cssText = 'margin:8px 0;font-size:16px'; paper.parentNode.insertBefore(n, paper);
    }
    n.textContent = msg;
    if (retry) retryButton(n, retry);
  }
  function retryButton(where, retry) {
    var b = document.createElement('button'); b.type = 'button'; b.textContent = 'Try again';
    b.style.cssText = 'font:inherit;min-height:44px;margin-left:8px;cursor:pointer';
    b.onclick = retry; where.appendChild(b);
  }
  function load(done) {
    if (ready || pending) return;
    var delay = setTimeout(function () { notice('Opening the rest of the newspaper collection…'); }, 750);
    pending = read(22).then(function (rows) {
      if (!rows.length) throw new Error('Missing edition');
      var added = rows.map(article);
      Array.prototype.push.apply(window.DISCOVERY_PAPERS, added);
      ready = true;
      clearTimeout(delay);
      var n = document.getElementById('pd-edition'); if (n) n.remove();
      done();
    }).catch(function () {
      clearTimeout(delay); pending = null;
      if (!ready) notice('Some newspapers could not be opened. ', function () { load(done); });
    });
  }
  function clips(part) {
    if (!groups.has(part)) {
      if (groups.size >= 3) groups.delete(groups.keys().next().value);
      groups.set(part, read(part).catch(function (err) { groups.delete(part); throw err; }));
    }
    return groups.get(part);
  }
  function showClip(root, view, number, count, title) {
    var area = document.createElement('div'), label = count > 1 ? 'Clipping ' + number + ' of ' + count : 'Clipping';
    area.style.cssText = 'margin:14px 0;max-width:100%'; root.appendChild(area);
    function display() {
      area.textContent = 'Opening clipping…';
      clips(view[0]).then(function (images) {
        if (!root.contains(area)) return;
        var source = images[view[1]];
        if (!/^data:image\/(?:jpeg|png);base64,/.test(source)) throw new Error('Missing scan');
        var frame = document.createElement('div'), pic = document.createElement('img'), box = view[2];
        var pane = document.createElement('div'), toggle = document.createElement('button');
        area.textContent = ''; pane.style.cssText = 'max-width:100%;overflow:auto';
        frame.style.cssText = 'width:100%;position:relative'; pic.style.cssText = 'display:block;width:100%;height:auto;max-width:none;cursor:zoom-in';
        pic.alt = label + ' — ' + title; pic.src = source; frame.appendChild(pic);
        if (box && box.length === 4 && box.every(function (n) { return Number.isFinite(n) && n >= 0 && n <= 1; })) {
          var mark = document.createElement('span');
          mark.style.cssText = 'position:absolute;pointer-events:none;outline:2px solid #b04223;box-shadow:0 0 0 3px #fff9';
          ['left', 'top', 'width', 'height'].forEach(function (key, i) { mark.style[key] = box[i] * 100 + '%'; });
          frame.appendChild(mark);
        }
        pane.appendChild(frame);
        toggle.type = 'button'; toggle.textContent = 'Enlarge clipping' + (count > 1 ? ' ' + number : '');
        toggle.style.cssText = 'display:block;min-height:44px;font:600 15px system-ui;border:1px solid currentColor;background:transparent;color:inherit;border-radius:5px;padding:5px 14px;margin:0 0 8px;cursor:pointer';
        var large = false;
        toggle.onclick = pic.onclick = function () {
          large = !large;
          frame.style.width = large ? Math.max(pic.naturalWidth, pane.clientWidth * 2) + 'px' : '100%';
          pic.style.cursor = large ? 'zoom-out' : 'zoom-in';
          toggle.textContent = (large ? 'Fit clipping' : 'Enlarge clipping') + (count > 1 ? ' ' + number : '');
          pane.scrollLeft = large && box ? Math.max(0, box[0] * frame.offsetWidth - 10) : 0;
        };
        area.appendChild(toggle); area.appendChild(pane);
      }).catch(function () {
        area.textContent = 'This clipping is temporarily unavailable. '; retryButton(area, display);
      });
    }
    display();
  }
  function decorate(root, paper) {
    var gift = paper.gift, line = document.createElement('p');
    line.className = 'ct'; line.textContent = paper.cite; root.appendChild(line);
    gift.views.forEach(function (v, i) { showClip(root, v, i + 1, gift.views.length, paper.head); });
    gift.links.forEach(function (href, i) {
      var news = /^https:\/\/www\.newspapers\.com\/image\/[0-9]+\/$/.test(href);
      if (!news && !/^https:\/\/www\.mybetlachbranches\.com\/files\/[\w-]+\.htm$/.test(href)) return;
      var p = document.createElement('p'), a = document.createElement('a');
      p.className = 'ct'; a.href = href; a.target = '_blank'; a.rel = 'noopener noreferrer';
      a.textContent = news ? 'Original newspaper page' + (gift.links.length > 1 ? ' ' + (i + 1) : '') : 'Read the family account';
      a.style.cssText = 'display:inline-flex;align-items:center;min-height:44px;color:inherit;text-decoration:underline';
      p.appendChild(a);
      if (news && i === 0) p.appendChild(document.createTextNode(' · Newspapers.com may require a subscription.'));
      root.appendChild(p);
    });
    root.scrollTop = 0;
  }
  function catalog() { return read(22).then(function (rows) { if (!rows.length) throw new Error('Missing edition'); return rows.map(article); }); }   // the list alone, in the same order (the Calendar)
  window.FFGiftPapers = { load: load, decorate: decorate, catalog: catalog };
}());

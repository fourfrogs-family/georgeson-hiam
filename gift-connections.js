/* Family-link edition. Only an approved reading copy can be added to these pages.
   Keep original paper, book and question addresses stable. Never persist signed links. */
(function () {
  'use strict';
  if (window.FFGiftFinds) return;
  var file = 'gh-finds-b1ac92.json', data, index;
  var query = new URLSearchParams(location.search);
  var opts = { credentials: 'omit', cache: 'no-store', referrerPolicy: 'no-referrer', redirect: 'error' };
  function allowed(x) {
    var S = window.FFShare;
    return !(S && S.on) || (x.branches || [x.b]).every(function (b) { return S.keys.indexOf(b) >= 0; });
  }
  var byId = function (id) { return document.getElementById(id); };
  function el(tag, text, cls) {
    var n = document.createElement(tag);
    if (text) n.textContent = text;
    if (cls) n.className = cls;
    return n;
  }
  function link(label, url) {
    var a = el('a', label);
    if (/^(discoveries|storymap|wheel|mysteries)\.html[?#]/.test(url)) a.href = url;
    return a;
  }
  async function fetchCopy() {
    if (location.hostname !== 'fourfrogs.family' && location.hostname !== 'www.fourfrogs.family') return null;
    var media = window.FF_FAMILY_MEDIA || {};
    var u = new URL(media.links || 'https://nxxbizvubhudwqahkgbg.supabase.co/functions/v1/gh-clipping-links');
    u.searchParams.set('n', file);
    var r = await fetch(u.href, opts);
    if (!r.ok) throw Error();
    var url = (await r.json())[file];
    if (!url || new URL(url).origin !== u.origin ||
        new URL(url).pathname !== '/storage/v1/object/sign/gh-family-media/' + file) throw Error();
    var res = await fetch(url, opts);
    if (!res.ok) throw Error();
    var d = await res.json();
    if (d.v !== 1 || !d.papers.every(function (p, i) { return p.id === 49 + i; }) ||
        !d.stories.every(function (s, i) { return s.id === 117 + i; })) throw Error();
    return d;
  }
  function extendSearch() {
    if (!data || !index || index._gift) return;
    index._gift = true;
    function add(kind, items) {
      var list = index[kind] || [], known = new Set(list.map(function (x) { return x.u; }));
      items.filter(allowed).forEach(function (x) {
        if (known.has(x.u)) return;
        list.push({ n: kind === 'mystery' ? (x.label || x.t) : x.t || x.n, u: x.u, b: x.branches || [x.b], y: x.date || String(x.y || ''),
          s: x.s || x.kind || x.pl || '', x: [x.d || x.x, x.h, x.t, x.label, (x.tags || []).join(' ')].join(' ') });
      });
    }
    add('paper', data.papers);
    add('story', data.stories);
    add('record', data.trails);
    add('mystery', data.questions);
  }
  // The generated base index loads on demand.
  index = window.FF_SEARCH;
  if (!index) Object.defineProperty(window, 'FF_SEARCH', { configurable: true,
    get: function () { return index; }, set: function (v) { index = v; extendSearch(); } });
  var ready = fetchCopy().then(function (d) {
    data = d; extendSearch(); return d;
  }).catch(function () { return null; });
  var styles = '.gf-box{box-sizing:border-box;max-width:100%;margin:.7rem 0;padding:.8rem 1rem;border:1px solid #bfcfc3;border-radius:12px;background:#fafbf6;color:#203f38;text-align:left;line-height:1.5;font:normal 1rem/1.5 system-ui;overflow-wrap:anywhere}' +
    '.gf-box summary,.gf-box button{cursor:pointer;font-weight:650;min-height:36px;padding:.3rem 0;color:#225648}.gf-box summary{display:list-item;list-style:revert}.gf-box p,.gf-box h3{margin:.45rem 0}.gf-box h3{font-size:1.13rem;line-height:1.32}.gf-box a,.gf-refs a{color:#17594c!important;text-decoration:underline!important;text-underline-offset:.17em}' +
    '.gf-box a{display:inline-block;max-width:100%;padding:5px 0}.gf-box input,.gf-box select{font:inherit;padding:.45em;border:1px solid #90aa9c;border-radius:7px;max-width:100%;background:white;color:#243b34;margin:.3rem .45rem .3rem 0}.gf-box input{width:min(100%,25em)}' +
    '.gf-box button,.gf-lead{border:1px solid #79998b;background:white;border-radius:8px;padding:.4em .7em;cursor:pointer;color:#245749;font:600 .96rem/1.4 system-ui}.gf-box button:focus-visible,.gf-box a:focus-visible,.gf-box summary:focus-visible,.gf-lead:focus-visible{outline:3px solid #a55621;outline-offset:2px}.gf-box .gf-row{border-top:1px solid #cedcd3;padding:.55em 0}.gf-box .gf-label{font-size:.88em;color:#47685e}.gf-box[open]>summary{margin-bottom:.4em}.gf-box details{margin:.35rem 0}.gf-box .gf-row[open]{padding-bottom:.9em}.gf-box .gf-row:last-child{padding-bottom:0}.gf-box [hidden]{display:none!important}.gf-refs{margin:.55em 0}.gf-refs a{display:block;padding:4px 0}';
  function row(parent, label, items) {
    items = items.filter(Boolean);
    if (!items.length) return;
    var p = el('p'); p.append(el('strong', label + '  '));
    items.forEach(function (a, i) { if (i) p.append('  ·  '); p.append(a); });
    parent.append(p);
  }
  function article(i) { return i < 49 ? data.oldPapers[i] : data.papers[i - 49]; }
  function book(i) { return i < 117 ? data.oldBooks[i] : data.stories[i - 117]; }
  function door(s) { return s && (!s.b && !s.branches || allowed(s)) ? link(s.label || s.t || s.n, s.u) : null; }
  function newspaper(i) {
    var x = article(i);
    return x && (!x.b || allowed(x)) ? link((x.t || x.n) + (x.date ? ' · ' + x.date : ''), x.u) : null;
  }
  function onWheel(p) { return link(data.names[p], 'wheel.html?person=' + p); }
  function references(box, ids) {
    var list = ids.map(newspaper).filter(Boolean), parent = box;
    if (list.length > 4) { parent = el('details'); parent.append(el('summary', 'Read all ' + list.length + ' sources')); box.append(parent); }
    row(parent, list.length > 1 ? 'Sources' : 'Source', list);
  }
  function related(box, x) {
    row(box, 'Stories', (x.books || []).map(function (i) { return door(book(i)); }));
    row(box, 'Solve a mystery', (x.qs || []).map(function (i) { return door(data.questions[i - 1]); })
      .concat((x.existing || []).map(function (id) { return door(data.oldQuestions[id]); })));
    row(box, 'On the map', (x.places || []).map(function (p) { return link(data.places[p], 'storymap.html?place=' + encodeURIComponent(p) + '&branch=' + encodeURIComponent(x.branches[x.branches.length - 1])); }));
    row(box, 'On the Wheel', x.who.map(onWheel));
    references(box, x.refs);
  }
  // A newspaper name can refer to several people. Keep the shared linker's place
  // and date links, and only retain personal links supported by this reading.
  function checkNames(root, x) {
    if (!x || !root) return;
    root.querySelectorAll('a.ff-ln[data-ln="person"]').forEach(function (a) {
      var pid = new URL(a.href, location.href).searchParams.get('person');
      if (!pid || !(x.who || []).includes(pid)) a.replaceWith(document.createTextNode(a.textContent));
    });
  }
  function storyLinks(box, s) {
    if (!data) return;
    checkNames(box,s);
    data.questions.filter(allowed).filter(function (q) { return q.story === s.key; }).forEach(function (q) {
      var p = el('p'); p.append(link('Solve a mystery · ' + (q.label || q.t), q.u)); box.append(p);
    });
  }
  function inPaper(root, i) {
    ready.then(function (d) {
      if (!d || root.dataset.gfPaper !== String(i) || !root.isConnected || i < 0) return;
      var box = el('div', '', 'gf-box'), p = article(i);
      if (i >= 49) checkNames(root,p);
      var ss = d.stories.filter(function (s) { return s.refs.includes(i); }).map(door);
      if (p && p.books) ss = ss.concat(p.books.map(function (id) { return door(book(id)); }));
      row(box, 'Stories', ss);
      row(box, 'Solve a mystery', d.questions.filter(function (q) { return q.refs.includes(i); }).map(door));
      row(box, 'Read together', d.trails.filter(function (t) { return t.refs.includes(i); }).map(door));
      if (p && p.b && allowed(p)) {
        row(box, 'Wheel context', p.who.map(onWheel));
        row(box, 'Explore', [link('More on these topics', 'discoveries.html?view=cards&collection=topics&paperKey=' + i)]);
      }
      if (box.childNodes.length) root.append(box);
    });
  }
  function panel(label) { var box = el('details', '', 'gf-box'); box.append(el('summary', label)); return box; }
  function trailBlock(list, label, target) {
    var block = panel(label), focus;
    list.filter(allowed).forEach(function (t) {
      var det = el('details', '', 'gf-row');
      det.append(el('summary', t.t), el('p', t.d)); related(det, t); block.append(det);
      if (String(t.id) === target) { block.open = det.open = true; focus = det; }
    });
    if (focus) setTimeout(function () { focus.scrollIntoView({ block: 'center' }); }, 260);
    return block;
  }
  function topics(parent, d) {
    var pp = d.papers.filter(allowed), box = panel('Explore the newspaper collection by topic'), controls = el('div'),
        search = el('input'), group = el('select'), branch = el('select'), result = el('div'), count = el('p', '', 'gf-label');
    search.type = 'search'; search.placeholder = 'Name, place, food or phrase'; search.setAttribute('aria-label', search.placeholder);
    function select(n, label, values) {
      n.setAttribute('aria-label', label); n.add(new Option(label, ''));
      Array.from(new Set(values)).sort().forEach(function (v) { n.add(new Option(v[0].toUpperCase()+v.slice(1), v)); });
    }
    select(group, 'All topics', pp.flatMap(function (x) { return x.tags; }));
    select(branch, 'All branches', pp.map(function (x) { return x.b; }));
    controls.append(search, group, branch); count.setAttribute('role','status');
    box.append(controls,count,result); parent.append(box);
    var key = query.get('paperKey'), first = pp.find(function (x) { return String(x.id) === key; });
    if (first) group.value = first.tags[0];
    function draw() {
      var words = search.value.trim().toLowerCase().split(/\s+/);
      var rows = pp.filter(function (x) {
        var s = [x.n,x.x,x.date,x.s,x.label].join(' ').toLowerCase();
        return (!branch.value || branch.value === x.b) && (!group.value || x.tags.includes(group.value)) &&
          words.every(function (w) { return s.includes(w); });
      });
      if (first && rows.includes(first)) rows = [first].concat(rows.filter(function (r) { return r !== first; }));
      count.textContent = rows.length + (rows.length === 1 ? ' article' : ' articles');
      result.replaceChildren();
      var from = 0, more = el('button','Show more'); more.type = 'button';
      function batch() {
        more.remove();
        rows.slice(from, from + 12).forEach(function (p) {
          var item = el('div','','gf-row'); item.append(newspaper(p.id), el('p', [p.s,p.label].filter(Boolean).join(' · '),'gf-label'),
            el('p',p.x.slice(0,200) + (p.x.length > 200 ? '…' : ''))); result.append(item);
        });
        from += 12; if (from < rows.length) result.append(more);
      }
      more.onclick = batch; batch();
    }
    controls.oninput = draw; box.ontoggle = function () { if (box.open && !result.childNodes.length) draw(); };
    if (query.get('collection') === 'topics') { box.open = true; draw(); setTimeout(function () { box.scrollIntoView({block:'center'}); },250); }
  }
  function questions(d) {
    var list = byId('my-list'), template = list.querySelector('.my-acts');
    d.questions.filter(allowed).forEach(function (q) {
      if (byId(q.id)) return;
      var li = el('li'), det = el('details','','my'), summary = el('summary'), meta = el('span','','meta slots');
      li.dataset.b = q.b; det.id = q.id;
      det.style.setProperty('--c', {berg:'#8C5A2B',georgeson:'#316659',rosenow:'#754258',hiam:'#24567a'}[q.b]);
      meta.append(el('span',q.b[0].toUpperCase() + q.b.slice(1) + ' family','s1'), el('span','Family memories and records','s2'), el('span','Open question','s3'));
      var toggles = el('span','','tog'); toggles.append(el('span','Read question','o'),el('span','Close question','c'));
      summary.append(el('h2',q.t,'q'),meta,toggles);
      var body = el('div','','my-body'), band = el('div','','my-band'), cols = el('div','','my-cols'),
          sources = el('div'), lead = el('div'), src = el('ul','','src'), links = el('p','','links');
      if (template) band.append(template.cloneNode(true));
      band.append(el('div','','my-slot'),el('p',q.d,'my-need'));
      q.refs.forEach(function (i) {
        var x = article(i), item = el('li'), a = newspaper(i);
        if (!a) return;
        a.className = 'rec-tx'; item.append(a, el('span', ' · ' + [x.s,x.label].filter(Boolean).join(' · '))); src.append(item);
      });
      sources.append(el('h3','Read the sources'),src);
      var btn = el('button','Generate a lead','gf-lead'), tip = el('p',q.h,'gf-tip');
      tip.hidden = true; btn.type = 'button'; btn.setAttribute('aria-expanded','false');
      lead.append(el('h3','What to look for'),btn,tip);
      var s = d.stories.find(function (x) { return x.key === q.story && allowed(x); });
      if (s) links.append(door(s));
      q.who.forEach(function (p) { links.append(' ',onWheel(p)); });
      cols.append(sources,lead); body.append(band,cols,links);
      var cfg = el('script'); cfg.type = 'application/json'; cfg.className = 'my-data';
      cfg.textContent = JSON.stringify({ ev:[],form:{ask:q.t,fields:[{k:'note',label:'What you found or remember'}],photo:false,person:q.who[0] || ''} });
      body.append(cfg); det.append(summary,body); li.append(det); list.append(li);
      if (window.FFLink && FFLink.nodes) { var clue = band.querySelector('.my-need'); clue.setAttribute('data-ln','1'); FFLink.nodes(clue,q.who); checkNames(clue,q); }
    });
    document.addEventListener('click',function (e) {
      var b = e.target.closest('.gf-lead'); if (!b) return;
      var p = b.nextElementSibling; p.hidden = !p.hidden;
      b.setAttribute('aria-expanded', String(!p.hidden)); b.textContent = p.hidden ? 'Generate a lead' : 'Hide this lead';
    });
    Object.keys(d.oldQuestions).forEach(function (id) {
      var root = byId(id); if (!root) return;
      var box = el('div','','gf-refs'), rows = d.trails.filter(allowed).filter(function (t) { return t.existing.includes(id); });
      if (!rows.length) return;
      row(box,'Read together',rows.map(door));
      var ids = Array.from(new Set(rows.flatMap(function (t) { return t.refs; })));
      references(box,ids); (root.querySelector('.my-cols > div') || root).append(box);
    });
  }
  function wheel(d, pid) {
    var id = byId('wc-name'), card = id && id.closest('.wc-id');
    if (!card || !pid) return;
    var old = byId('gf-wheel'); if (old) old.remove();
    var select = function (x) { return allowed(x) && x.who.includes(pid); };
    var pp = d.papers.filter(select), ss = d.stories.filter(select), tt = d.trails.filter(select), qq = d.questions.filter(select);
    if (!pp.length && !ss.length && !tt.length && !qq.length) return;
    var box = panel('Family stories and newspaper connections'); box.id = 'gf-wheel';
    row(box,'On the Bookshelf',ss.map(door)); row(box,'Open questions',qq.map(door)); row(box,'Read together',tt.map(door));
    if (pp.length) box.append(el('p','These articles can mention relatives or give family context. Check each source for the name and relationship.','gf-label'));
    row(box,'Newspapers',pp.map(function (x) { return newspaper(x.id); }));
    card.after(box);
  }
  function maps(d) {
    var layer = ((window.FF_MAP_LAYERS || {}).layers || []).find(function (x) { return x.id === 'x-stories'; });
    if (layer) d.stories.filter(allowed).filter(function (s) { return s.ll; }).forEach(function (s) {
      var id = 'x-stories:' + s.place;
      var point = layer.journeys.find(function (x) { return x.id === id; });
      if (!point) {
        point = {id:id, group:s.b, groups:[], title:s.pl, from:s.pl, pts:[s.ll], guess:[], rows:[]};
        layer.journeys.push(point);
      }
      if (!point.groups.includes(s.b)) point.groups.push(s.b);
      point.rows.push({y:s.y,t:s.t,x:s.d,pic:'',who:s.who.map(function (p) { return {n:d.names[p],pid:p}; }),b:s.b});
      point.rows.sort(function (a,b) { return (a.y || 0) - (b.y || 0); });
      point.y0 = Math.min(s.y,point.y0 || s.y); point.y1 = Math.max(s.y,point.y1 || s.y);
      point.when = point.y0 === point.y1 ? String(point.y0) : point.y0 + ' to ' + point.y1;
    });
    var list = d.trails.filter(function (x) { return x.places.length || x.kind === 'Journeys'; }).filter(allowed);
    function insert(anchor, label) {
      if (!anchor || !list.length) return;
      var box = trailBlock(list,label,query.get('trail')); anchor.before(box);
    }
    insert(byId('era-cards-list'),'Follow places in the papers');
    insert(byId('timeline-content'),'Stories and journeys in the papers');
    var all = byId('ov-panel');
    if (all && list.length) {
      function present() {
        if (byId('gf-overview')) return;
        var box = trailBlock(list,'Trace the family journeys',query.get('trail')); box.id = 'gf-overview'; all.prepend(box);
      }
      present(); new MutationObserver(present).observe(all,{childList:true});
    }
  }
  function discoveries(d) {
    var view = byId('view-cards'), dz = byId('dz'); if (!view || !dz) return;
    var spot = el('section'); spot.style.cssText='max-width:100%;width:100%;grid-column:1/-1';
    dz.before(spot);
    var set = d.trails.filter(allowed);
    if (set.length) spot.append(trailBlock(set,'Read the stories together · ' + set.length + ' connections',query.get('trail')));
    topics(spot,d);
    var bookDoor = el('div','','gf-box');
    row(bookDoor,'From the family kitchen',[link('Open the Kitchen shelf','discoveries.html?view=stories&shelf=kitchen')]);
    var stories = d.stories.filter(allowed).filter(function (s) { return s.tp === 'Kitchen'; });
    if (stories.length) {
      var list = el('details'); list.append(el('summary','Read ' + stories.length + ' new kitchen stories'));
      stories.forEach(function (s) { var item = el('div'); item.append(door(s)); list.append(item); });
      bookDoor.append(list); spot.append(bookDoor);
    }
  }
  function calendar(d, mentions, update) {
    var seen = new Set(mentions.map(function (m) { return m.h; }));
    d.papers.concat(d.stories).filter(allowed).forEach(function (x) {
      if (x.day.length !== 3 || seen.has(x.u)) return;
      mentions.push({m:x.day[0],d:x.day[1],y:x.day[2],t:x.t || x.n,k:x.n ? 'Newspaper issue' : 'Story',h:x.u,b:[x.b]});
      seen.add(x.u);
    });
    update();
  }
  function addBooks(d, books, kitchen) {
    if (books.length !== d.stories[0].id) return;
    d.stories.forEach(function (s) {
      if (!allowed(s)) { books.push({off:'discoveries.html',b:'',t:'',d:'',who:[]}); return; }
      books.push(s);
      if (s.tp === 'Kitchen') kitchen.stories.push(s.id);
    });
  }
  function mapLore(d, lore, timeline) {
    d.stories.filter(allowed).filter(function (s) { return s.y; }).forEach(function (s) {
      var item = {year:s.y,title:s.t,place:s.pl,b:s.b,lk:s.line,desc:s.d,who:s.who,ll:s.ll,pid:s.place,f:''};
      if (s.ll) lore.push(item); else timeline.push(item);
    });
  }
  function mount() {
    var css = el('style',styles); document.head.append(css);
    ready.then(function (d) {
      if (!d) {
        if ((query.has('trail') || query.has('collection') || Number(query.get('book')) >= 117 || /^gazette-/.test(query.get('open') || '')) &&
            location.hostname === 'fourfrogs.family') {
          var n = el('div','This reading could not be loaded. ','gf-box'), b = el('button','Try again');
          b.onclick = function () { location.reload(); }; n.append(b); document.body.prepend(n);
        }
        return;
      }
      if (byId('view-stories')) discoveries(d);
      if (byId('era-cards-list')) maps(d);
      if (byId('wc-name') || /\/wheel\.html$/.test(location.pathname)) {
        var changed = function () {
          if (typeof ANCESTORS === 'undefined' || typeof state === 'undefined') return;
          var p = ANCESTORS[state.selectedAhn];
          if (p && !p.private) wheel(d,p.pid);
        };
        changed();
        new MutationObserver(function (records) {
          if (records.some(function (m) { return Array.from(m.addedNodes).some(function (n) {
            return n.nodeType === 1 && (n.id === 'wc-name' || n.querySelector('#wc-name'));
          }); })) changed();
        }).observe(document.body,{subtree:true,childList:true});
      }
    });
  }
  window.FFGiftFinds = {ready:ready, questions:questions, calendar:calendar, mapLore:mapLore,
    addBooks:addBooks, storyLinks:storyLinks, inPaper:inPaper};
  document.addEventListener('DOMContentLoaded',mount,{once:true});
})();

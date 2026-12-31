"""One connected photo journey in Finds (Council evening review, 13 Dec 2026, first release candidate).

    python3 -I tools/journey_14dec.py <archive-dir> [--check] [--remove]

Identical in every archive. Adds one block to discoveries.html (between JOURNEY-14DEC markers, after the Finds room
block) so that:
  - discoveries.html?photo=<image file> opens the shared picture viewer on that photo, if it is one of this archive's
    album photos and the visitor's share link includes its family (else the page opens as usual and says nothing);
  - while the viewer is open the address carries photo= (and zoom=1 when zoomed), so Back from another page returns
    to the same photo at the same zoom; closing the viewer takes them out again;
  - discoveries.html?photo= also opens one of the archive's records (a census page, a certificate) the same way;
  - a census page with a household in tools/households.json gets an "At the same table" panel in the viewer: the
    people the census-taker listed together, as he wrote them, with links to the Family Wheel for people already on
    it and to other censuses of the same people. Households not yet checked by a second reader show only with ?draft=1;
  - a photo that has a "Who is in this photo?" question gets a "Help name the faces" button in the viewer, which opens
    mysteries.html?open=photo-<file stem>&from=finds (Family Mysteries adds "Back to the photo in Finds").
The list of photos with a question comes from tools/mysteries/solve-data.json. Re-run after solve-data.json changes and
after finds_room_14dec.py / album_records_13dec.py (they rewrite the blocks this one sits after).
--check: exit 1 if discoveries.html would change. --remove: take the block out.
"""
import sys, os, re, json

START, END = '  /* <!-- JOURNEY-14DEC --> */', '  /* <!-- /JOURNEY-14DEC --> */'
AFTER = '  /* <!-- /FINDS-ROOM-14DEC --> */'

JS = r'''
  /* ---- One photo journey (JOURNEY-14DEC, Council evening review 13 Dec): Finds viewer state in the address,
     and "Help name the faces" for a photo that has a question. Built by tools/journey_14dec.py. ---- */
  var JY_Q = __QUESTIONS__;
  var JY_H = __HOUSEHOLDS__;
  (function () { var st = document.createElement('style'); st.textContent = '#v-tx ol.jy-hh{margin:6px 0 10px;padding:0;list-style:none;display:grid;gap:6px}#v-tx ol.jy-hh li{display:grid;gap:1px;padding:6px 10px;border-left:3px solid var(--c,#4a4250);background:rgba(0,0,0,.04);border-radius:4px}#v-tx .jy-n{font-weight:700}#v-tx .jy-d{font-size:.92em}#v-tx .jy-oth{display:flex;flex-wrap:wrap;gap:6px}#v-tx .jy-oth .zoom-btn{min-height:44px}'; document.head.appendChild(st); })();
  var jyBtn = null;
  function jyParams(photo, zoom) {
    var q = new URLSearchParams(location.search); q.delete('photo'); q.delete('zoom');
    if (photo) { q.set('photo', photo); if (zoom) q.set('zoom', '1'); }
    var s = q.toString(); return location.pathname + (s ? '?' + s : '') + location.hash;
  }
  function jyN(f) { return String(f || '').replace(/^\.\//, ''); }
  function jyFind(f) {   // [list, index] of an album photo or record this visit may see
    var hit = null, by = [], base = function (v) { return v.split('/').pop(); }; f = jyN(f);
    [ALBUM, RECORDS].forEach(function (L) { if (!hit) L.forEach(function (x, k) { if (!hit && jyN(x.f) === f && arSeen(x)) hit = [L, k]; }); });
    // a bare file name also opens a picture kept in a folder (images/img-1.jpg), when only one picture has that name
    if (!hit && f.indexOf('/') < 0) [ALBUM, RECORDS].forEach(function (L) { L.forEach(function (x, k) { if (base(jyN(x.f)) === f && arSeen(x)) by.push([L, k]); }); });
    return hit || (by.length === 1 ? by[0] : null);
  }
  function jyCur() { var d = viewer.list[viewer.pos]; return d && jyFind(d.f) ? jyN(d.f) : ''; }
  function jyHH(f) { var h = JY_H[jyN(f)]; return h && (h.checked || state.draft) ? h : null; }
  var jyHB = null;
  function jyHousehold() {
    var d = viewer.list[viewer.pos], h = jyHH(d.f), panel = document.getElementById('v-tx'); if (!h) return;
    viewer.open = viewer.open === 'hh' ? null : 'hh';
    ['read', 'src', 'ppl'].forEach(function (j) { document.getElementById('v-' + j + '-btn').setAttribute('aria-expanded', 'false'); });
    jyHB.setAttribute('aria-expanded', String(viewer.open === 'hh'));
    if (viewer.open !== 'hh') { panel.hidden = true; panel.innerHTML = ''; return; }
    var pids = h.people.map(function (x) { return x.pid; }).filter(Boolean), others = [];
    RECORDS.forEach(function (x) { if (x.f !== d.f && arSeen(x) && /census/i.test(x.k || '') && x.pp.some(function (q) { return pids.indexOf(q[1]) >= 0; })) others.push(x); });
    others.sort(function (a, b) { return (a.y || 0) - (b.y || 0); });
    panel.innerHTML = '<h4>At the same table</h4>' +
      '<p class="plain">The ' + esc(h.census) + ' lists these people together' + (h.dwelling ? ' at dwelling ' + esc(h.dwelling) : '') + ', ' + esc(h.where) + ', on ' + esc(h.when) +
      (h.by ? ', written by ' + esc(h.by) : '') + '. Each relationship is to the head of the household, as it was written.' + (h.surname_note ? ' ' + esc(h.surname_note) : '') + '</p>' +
      '<ol class="jy-hh">' + h.people.map(function (x) {
        return '<li><span class="jy-n">' + (x.pid ? '<a href="wheel.html?person=' + encodeURIComponent(x.pid) + '">' + esc(x.name) + '</a>' : esc(x.name)) + '</span>' +
          '<span class="jy-r">' + esc(x.rel) + (x.age ? ' · age ' + esc(x.age) : '') + '</span>' +
          '<span class="jy-d">Born in ' + esc(x.born) + (x.parents_born ? '; parents born in ' + esc(x.parents_born.split(', ')[0] === x.parents_born.split(', ')[1] ? x.parents_born.split(', ')[0] : x.parents_born.replace(', ', ' and ')) : '') +
          (x.work && x.work !== 'None' ? '. ' + esc(x.work) : '') + (x.extra ? '. ' + esc(x.extra) : '') + '.</span></li>'; }).join('') + '</ol>' +
      (others.length ? '<h4>Other censuses with them</h4><p class="jy-oth">' + others.map(function (x) { return '<button type="button" class="zoom-btn" data-jy-f="' + esc(x.f) + '">' + esc(x.yl || x.y || '') + '</button>'; }).join('') + '</p>' : '') +
      (h.checked ? '' : '<p class="plain"><em>Draft: read from this page, not yet checked by a second reader.</em></p>');
    panel.hidden = false; panel.scrollTop = 0;
  }
  document.getElementById('viewer').addEventListener('click', function (e) {
    var b = e.target.closest('[data-jy-f]'); if (!b) return;
    var hit = jyFind(b.getAttribute('data-jy-f')); if (hit) arOpen(hit[0], hit[1], null);
  });
  function jySync() {
    var open = !document.getElementById('viewer').hidden, f = open ? jyCur() : '';
    var z = open && document.getElementById('v-img').classList.contains('is-zoomed');
    try { history.replaceState(history.state, '', jyParams(f, z)); } catch (e) {}
    if (!jyBtn) {
      jyBtn = document.createElement('a'); jyBtn.id = 'v-name-btn'; jyBtn.className = 'zoom-btn'; jyBtn.style.textDecoration = 'none';
      jyBtn.innerHTML = '<svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="9" cy="8" r="3.5"/><path d="M2.5 20c.8-3.6 3.4-5.5 6.5-5.5s5.7 1.9 6.5 5.5"/><path d="M17 8h5M19.5 5.5v5"/></svg><span> Help name the faces</span>';
      var z0 = document.getElementById('v-zoom-btn'); z0.parentNode.insertBefore(jyBtn, z0);
    }
    if (!jyHB) {
      jyHB = document.createElement('button'); jyHB.type = 'button'; jyHB.id = 'v-hh-btn'; jyHB.className = 'zoom-btn'; jyHB.setAttribute('aria-expanded', 'false');
      jyHB.innerHTML = '<svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 10h18M5 10v9M19 10v9"/><circle cx="8" cy="6" r="2"/><circle cx="16" cy="6" r="2"/></svg><span> At the same table</span>';
      var p0 = document.getElementById('v-ppl-btn'); p0.parentNode.insertBefore(jyHB, p0.nextSibling);
      jyHB.addEventListener('click', jyHousehold);
      ['read', 'src', 'ppl'].forEach(function (j) { document.getElementById('v-' + j + '-btn').addEventListener('click', function () { jyHB.setAttribute('aria-expanded', 'false'); }); });
    }
    var d = viewer.list[viewer.pos], qid = d && JY_Q[jyN(d.f)];
    jyHB.hidden = !(d && jyHH(d.f)); jyHB.setAttribute('aria-expanded', 'false');
    jyBtn.hidden = !qid;
    if (qid) jyBtn.href = 'mysteries.html?open=' + encodeURIComponent(qid) + '&from=finds';
  }
  showInViewer = (function (orig) { return function () { orig.apply(this, arguments); jySync(); }; })(showInViewer);
  openViewer = (function (orig) { return function () { orig.apply(this, arguments); jySync(); }; })(openViewer);   // 06 L-jr-a: photo= in the address as soon as a picture opens
  document.getElementById('v-close').addEventListener('click', jySync);   // the close button holds the unwrapped closeViewer
  setZoom = (function (orig) { return function (on) { orig.apply(this, arguments); if (!document.getElementById('viewer').hidden) jySync(); }; })(setZoom);
  closeViewer = (function (orig) { return function () { orig.apply(this, arguments); jySync(); }; })(closeViewer);
  setTimeout(function () {   // after the page has drawn itself: a ?photo= link opens that photo
    var q = new URLSearchParams(location.search), f = q.get('photo'); if (!f) return; var was = window.FF_SIDES && FF_SIDES.was[f]; if (was) { f = was[0]; if (was[1]) FF_SIDES.open = f; }   /* PHOTO-SIDES-31DEC: an old link opens the new post */
    var hit = jyFind(f);
    if (!hit) { try { history.replaceState(history.state, '', jyParams('', false)); } catch (e) {} return; }
    arOpen(hit[0], hit[1], null);
    if (q.get('zoom') === '1') setZoom(true);
  }, 0);
'''


def questions(repo):
    p = os.path.join(repo, 'tools', 'mysteries', 'solve-data.json')
    if not os.path.exists(p):
        return {}
    data = json.load(open(p, encoding='utf-8'))
    out = {}
    for q in data.get('questions', []):
        ph = q.get('photo') or {}
        if ph.get('src') and q.get('id'):
            out[re.sub(r'^\./', '', ph['src'])] = q['id']
    return out


def households(repo):
    p = os.path.join(repo, 'tools', 'households.json')
    if not os.path.exists(p):
        return {}
    return {k: v for k, v in json.load(open(p, encoding='utf-8')).items() if not k.startswith('_')}


def main():
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    repo = args[0] if args else '.'
    path = os.path.join(repo, 'discoveries.html')
    html = open(path, encoding='utf-8').read()
    old = html
    html = re.sub(re.escape(START) + r'.*?' + re.escape(END) + r'\n', '', html, flags=re.S)
    if '--remove' not in sys.argv:
        if AFTER not in html:
            sys.exit('journey_14dec: the Finds room block is missing; run tools/finds_room_14dec.py first')
        block = (START + JS.replace('__QUESTIONS__', json.dumps(questions(repo), sort_keys=True))
                 .replace('__HOUSEHOLDS__', json.dumps(households(repo), sort_keys=True, ensure_ascii=False).replace('</', '<\\/')) + END + '\n')
        html = html.replace(AFTER + '\n', AFTER + '\n' + block, 1)
    if '--check' in sys.argv:
        print('up to date' if html == old else 'discoveries.html would change')
        sys.exit(0 if html == old else 1)
    if html != old:
        open(path, 'w', encoding='utf-8').write(html)
    print('journey_14dec:', 'removed' if '--remove' in sys.argv else 'wired', path)


if __name__ == '__main__':
    main()

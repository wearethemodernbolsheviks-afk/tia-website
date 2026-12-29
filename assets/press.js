/* Samizdat press: lay a text out as A5 pages and impose them for a folded booklet. */
(function () {
  'use strict';
  var out = document.getElementById('ps-out'); if (!out) return;
  var $ = function (id) { return document.getElementById(id); };
  var path = new URLSearchParams(location.search).get('t') || '';
  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  var meta = null, blocks = [], heads = [];

  if (!/^\/archive\/[a-z0-9\-\/]+\/$/.test(path)) {
    $('ps-title').innerHTML = 'Open a text in the archive and press <b>Print as booklet</b>. <a href="/archive/">Go to the archive →</a>';
    $('ps-go').hidden = true; return;
  }
  fetch(path).then(function (r) { return r.text(); }).then(function (h) {
    var doc = new DOMParser().parseFromString(h, 'text/html');
    try { meta = JSON.parse(doc.getElementById('rd-meta').textContent); } catch (e) { meta = { title: doc.title, by: '', url: path }; }
    meta.held = /Hosted with permission/.test(doc.body.textContent);
    var art = doc.querySelector('article.text');
    blocks = Array.prototype.filter.call(art ? art.children : [], function (b) { return /^(P|H2|H3|BLOCKQUOTE|PRE)$/.test(b.tagName) && b.textContent.trim(); })
      .map(function (b) { b.querySelectorAll('a.pl, sup, .fn-ref').forEach(function (x) { x.remove(); }); return { tag: b.tagName.toLowerCase(), html: b.innerHTML, text: b.textContent }; });
    blocks.forEach(function (b, i) { if (b.tag === 'h2') heads.push([b.text.trim().slice(0, 70), i]); });
    var sel = $('ps-c'), total = blocks.reduce(function (a, b) { return a + b.text.length; }, 0);
    heads.forEach(function (hd, k) { var o = document.createElement('option'); o.value = k; o.textContent = hd[0]; sel.appendChild(o); });
    if (total > 350000 && heads.length) { sel.querySelector('option[value=all]').textContent = 'The whole text (very long: choose a part)'; sel.value = '0'; }
    $('ps-title').textContent = meta.title + (meta.by ? ' · ' + meta.by : '');
    document.title = meta.title + ' · Samizdat press · TIA';
  }).catch(function () { $('ps-title').textContent = 'That text could not be loaded.'; });

  function part() {
    var v = $('ps-c').value;
    if (v === 'all' || !heads.length) return { b: blocks, sub: '' };
    var k = +v, a = heads[k][1], z = heads[k + 1] ? heads[k + 1][1] : blocks.length;
    return { b: blocks.slice(a, z), sub: heads[k][0] };
  }
  function qrSvg(text) {
    if (!window.qrcodegen) return '';
    var q = qrcodegen.QrCode.encodeText(text, qrcodegen.QrCode.Ecc.MEDIUM), s = q.size, d = '';
    for (var y = 0; y < s; y++) for (var x = 0; x < s; x++) if (q.getModule(x, y)) d += 'M' + x + ' ' + y + 'h1v1h-1z';
    return '<svg viewBox="-1 -1 ' + (s + 2) + ' ' + (s + 2) + '" xmlns="http://www.w3.org/2000/svg"><path d="' + d + '" fill="#000"/></svg>';
  }
  function newPage(fs) { var p = document.createElement('div'); p.className = 'ps-pg'; p.style.setProperty('--fs', fs + 'pt'); var c = document.createElement('div'); c.className = 'ps-in'; c.style.cssText = 'height:100%;overflow:hidden'; p.appendChild(c); return p; }
  function paginate(list, fs) {
    var meas = document.createElement('div'); meas.style.cssText = 'position:absolute;left:-9999px;top:0;visibility:hidden'; document.body.appendChild(meas);
    var pages = [], pg = newPage(fs), c = pg.firstChild; meas.appendChild(pg);
    var over = function () { return c.scrollHeight > c.clientHeight + 1; };
    var flush = function () { pages.push(pg); meas.removeChild(pg); pg = newPage(fs); c = pg.firstChild; meas.appendChild(pg); };
    var queue = list.map(function (b) { return { tag: b.tag, html: b.html, cont: false }; });
    while (queue.length) {
      var b = queue.shift(), el = document.createElement(b.tag); el.innerHTML = b.html; if (b.cont || !c.children.length) el.className = 'first';
      c.appendChild(el);
      if (!over()) continue;
      if (b.tag !== 'p' && b.tag !== 'blockquote') { c.removeChild(el); if (c.children.length) { flush(); queue.unshift(b); } else { c.appendChild(el); flush(); } continue; }
      // split the paragraph at the last word that fits
      var words = el.textContent.split(/(\s+)/), lo = 0, hi = words.length;
      while (lo < hi) { var mid = (lo + hi + 1) >> 1; el.textContent = words.slice(0, mid).join(''); if (over()) hi = mid - 1; else lo = mid; }
      if (lo < 2) { c.removeChild(el); if (c.children.length) { flush(); queue.unshift(b); continue; } el.textContent = words.join(''); flush(); continue; }
      el.textContent = words.slice(0, lo).join('');
      queue.unshift({ tag: b.tag, html: esc(words.slice(lo).join('').replace(/^\s+/, '')), cont: true });
      flush();
    }
    if (c.children.length) pages.push(pg); else meas.removeChild(pg);
    document.body.removeChild(meas);
    return pages;
  }
  function cover(fs, sub) {
    var p = newPage(fs); p.classList.add('ps-cover'); p.innerHTML = '<div><div class="k">TECHNICAL INVARIANCE AUTHORITY · ' + esc(String(meta.year || '')) + '</div><h1>' + esc(meta.title) + '</h1>' +
      (sub ? '<div class="by" style="color:#FF2A2A;margin-bottom:3mm">' + esc(sub) + '</div>' : '') + '<div class="by">' + esc(meta.by || '') + '</div><div class="bar"></div></div>' +
      '<div class="foot"><span>The full text, free:<br>invariancetech.info' + esc(meta.url || path) + (meta.held ? '' : '<br><br>Public domain. Copy it, print it, pass it on.') + '</span>' + qrSvg('https://invariancetech.info' + (meta.url || path)) + '</div>';
    return p;
  }
  function back(fs) { var p = newPage(fs); p.classList.add('ps-back'); p.innerHTML = '<div>Printed from the open archive of world Marxism at invariancetech.info. The texts there are free to read. Most are in the public domain, and the rest are hosted with permission.</div>'; return p; }
  function blank(fs) { return newPage(fs); }

  $('ps-go').addEventListener('click', function () {
    if (!blocks.length) return;
    var fs = parseFloat($('ps-s').value), lay = $('ps-l').value, pr = part();
    out.innerHTML = '<p class="tl2-n">Laying out…</p>';
    setTimeout(function () {
      var body = paginate(pr.b, fs);
      var pages = [cover(fs, pr.sub)].concat(body);
      if (lay === 'booklet') { while ((pages.length + 1) % 4) pages.push(blank(fs)); }
      pages.push(back(fs));
      pages.forEach(function (p, i) { if (i && i < pages.length - 1 && !p.classList.contains('ps-cover') && p.firstChild && p.firstChild.children && p.firstChild.children.length) { var n = document.createElement('div'); n.className = 'num'; n.textContent = i + 1; p.appendChild(n); } });
      out.innerHTML = '';
      var st = document.getElementById('ps-page-style') || document.head.appendChild(Object.assign(document.createElement('style'), { id: 'ps-page-style' }));
      if (lay === 'booklet') {
        st.textContent = '@media print { @page { size: A4 landscape; margin: 0; } }';
        var N = pages.length;
        for (var s = 0; s < N / 4; s++) {
          [[N - 1 - 2 * s, 2 * s], [2 * s + 1, N - 2 - 2 * s]].forEach(function (pair) {
            var sh = document.createElement('div'); sh.className = 'ps-sheet landscape'; sh.appendChild(pages[pair[0]]); sh.appendChild(pages[pair[1]]); out.appendChild(sh);
          });
        }
        $('ps-help').textContent = N + ' pages on ' + N / 4 + ' sheets of A4. Print on both sides, flipping on the short edge, at actual size (100%). Fold the stack in half and staple along the fold.';
      } else {
        st.textContent = '@media print { @page { size: A5; margin: 0; } }';
        pages.forEach(function (p) { var sh = document.createElement('div'); sh.className = 'ps-sheet single'; sh.appendChild(p); out.appendChild(sh); });
        $('ps-help').textContent = pages.length + ' A5 pages. Print at actual size (100%).';
      }
      $('ps-print').hidden = false;
    }, 30);
  });
  $('ps-print').addEventListener('click', function () { window.print(); });
})();

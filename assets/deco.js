/* TIA site script: the colour key under the header, and on the home page "Continue reading" and "On this day".
   Reading progress is kept on this device only (localStorage), written by the reader. */
(function () {
  'use strict';
  function get(k, d) { try { var v = localStorage.getItem(k); return v ? JSON.parse(v) : d; } catch (e) { return d; } }
  function esc(s) { return String(s == null ? '' : s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }

  /* the colour key: the band of colours under the header opens it */
  var btn = document.querySelector('.dk-strip[aria-controls]'), key = document.getElementById('dk-key');
  if (btn && key) {
    var set = function (open) { key.hidden = !open; btn.setAttribute('aria-expanded', open ? 'true' : 'false'); };
    btn.addEventListener('click', function () { set(key.hidden); });
    var x = key.querySelector('.dk-key-x');
    if (x) x.addEventListener('click', function () { set(false); btn.focus(); });
    document.addEventListener('keydown', function (e) { if (e.key === 'Escape' && !key.hidden) { set(false); btn.focus(); } });
    document.addEventListener('click', function (e) { if (!key.hidden && !key.contains(e.target) && !btn.contains(e.target)) set(false); });
  }

  /* the slim bar once the header is out of view (not on reading pages, which have their own) */
  var head = document.querySelector('.dk-head'), bar = document.querySelector('.dk-bar');
  if (head && bar && !document.getElementById('rd-mini') && 'IntersectionObserver' in window) {
    new IntersectionObserver(function (en) {
      var on = !en[0].isIntersecting;
      document.documentElement.classList.toggle('dk-scrolled', on);
      if (on) { bar.removeAttribute('inert'); bar.removeAttribute('aria-hidden'); Array.prototype.forEach.call(bar.querySelectorAll('a'), function (a) { a.removeAttribute('tabindex'); }); }
      else { bar.setAttribute('inert', ''); bar.setAttribute('aria-hidden', 'true'); }
    }).observe(head);
  }

  /* sections ease in as they come into view */
  var reduce = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;
  if (!reduce && 'IntersectionObserver' in window) {
    var io = new IntersectionObserver(function (en) {
      en.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); } });
    }, { rootMargin: '0px 0px -8% 0px' });
    Array.prototype.forEach.call(document.querySelectorAll('.dk-sec, .hm-stats, .hm-today'), function (s) {
      if (s.getBoundingClientRect().top > innerHeight) { s.classList.add('dk-rv'); io.observe(s); }
    });
  }

  /* count the visit: no cookies, nothing stored on this device (see worker/index.js) */
  if (/invariancetech\.info$/.test(location.hostname) && navigator.sendBeacon && !/bot|crawl|spider|headless/i.test(navigator.userAgent)) {
    try { navigator.sendBeacon('/api/hit', JSON.stringify({ p: location.pathname, r: document.referrer })); } catch (e) {}
  }

  /* the news banner: shown until its date, unless closed on this device */
  var news = document.querySelector('.dk-news');
  if (news) {
    var closed = get('tia-news-closed', '');
    if (new Date().toISOString().slice(0, 10) < news.getAttribute('data-news-until') && closed !== news.getAttribute('data-news-until')) news.hidden = false;
    news.querySelector('button').addEventListener('click', function () { news.hidden = true; try { localStorage.setItem('tia-news-closed', JSON.stringify(news.getAttribute('data-news-until'))); } catch (e) {} });
  }

  /* the menu on phones */
  var burger = document.querySelector('.dk-burger'), nav = document.querySelector('.dk-nav');
  if (burger && nav) burger.addEventListener('click', function () {
    var open = !nav.classList.contains('open');
    nav.classList.toggle('open', open); burger.setAttribute('aria-expanded', open ? 'true' : 'false');
  });

  /* the search box for everything: "/" or the Search button opens it */
  var pal = document.getElementById('dk-pal');
  if (pal) {
    var pin = pal.querySelector('input'), pres = pal.querySelector('.dk-pal-r'), full = pal.querySelector('[data-full]');
    var idx = null, hits = [], cur = 0, lastFocus = null;
    var fold = function (t) { return String(t || '').toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g, ''); };
    var ORDER = ['Pages', 'Actions', 'Marxists', 'Other thinkers', 'Texts here', 'Linked works', 'Territories', 'Atlas'];
    var load = function () {
      if (idx) return Promise.resolve(idx);
      return fetch('/assets/search.json').then(function (r) { return r.json(); }).then(function (d) {
        idx = d.map(function (h) { h.f = fold(h.t + ' ' + h.s + ' ' + h.y); h.ft = fold(h.t); return h; }); return idx;
      });
    };
    var render = function () {
      var v = fold(pin.value.trim());
      full.href = '/archive/' + (v ? '?q=' + encodeURIComponent(pin.value.trim()) : '');
      if (!idx) { pres.innerHTML = '<li class="none">Loading…</li>'; return; }
      if (v.length < 2) {
        hits = idx.filter(function (h) { return h.g === 'Pages' || (h.g === 'Texts here' && /manifesto|capital, volume i$|junius|socialism: utopian/i.test(h.t)); });
      } else {
        var ws = v.split(/\s+/);
        hits = idx.filter(function (h) { return ws.every(function (w) { return h.f.indexOf(w) >= 0; }); })
          .map(function (h) { h.sc = (h.ft.indexOf(ws[0]) === 0 ? 0 : h.ft.indexOf(ws[0]) > 0 ? 1 : 2) + ORDER.indexOf(h.g) * 0.1; return h; })
          .sort(function (a, b) { return a.sc - b.sc; }).slice(0, 40);
      }
      var groups = {};
      hits.forEach(function (h) { (groups[h.g] = groups[h.g] || []).push(h); });
      hits = [];
      var html = '';
      ORDER.forEach(function (g) {
        if (!groups[g]) return;
        html += '<li class="g" role="presentation">' + esc(g) + '</li>';
        groups[g].slice(0, g === 'Atlas' ? 6 : 8).forEach(function (h) {
          var ext = /^https?:/.test(h.u);
          html += '<li role="presentation"><a class="it" role="option" id="pal-' + hits.length + '" href="' + esc(h.u) + '"' + (ext ? ' target="_blank" rel="noopener"' : '') + ' style="--c: ' + esc(h.c) + '">' +
            '<span class="y">' + esc(h.y) + '</span><b>' + esc(h.t) + (ext ? ' ↗' : '') + '</b><small>' + esc(h.s) + '</small></a></li>';
          hits.push(h);
        });
      });
      pres.innerHTML = html || '<li class="none">Nothing by that name. Try searching inside the full texts below.</li>';
      cur = 0; mark();
    };
    var mark = function () {
      Array.prototype.forEach.call(pres.querySelectorAll('[role=option]'), function (a, i) {
        a.setAttribute('aria-selected', i === cur ? 'true' : 'false');
        if (i === cur) { a.scrollIntoView({ block: 'nearest' }); pin.setAttribute('aria-activedescendant', a.id); }
      });
    };
    var openPal = function () {
      lastFocus = document.activeElement; pal.hidden = false; document.documentElement.style.overflow = 'hidden';
      pin.value = ''; render(); pin.focus(); load().then(render);
    };
    var closePal = function () { pal.hidden = true; document.documentElement.style.overflow = ''; if (lastFocus && lastFocus.focus) lastFocus.focus(); };
    Array.prototype.forEach.call(document.querySelectorAll('[data-find]'), function (b) { b.addEventListener('click', openPal); });
    pin.addEventListener('input', render);
    pin.addEventListener('keydown', function (e) {
      var n = pres.querySelectorAll('[role=option]').length;
      if (e.key === 'ArrowDown') { e.preventDefault(); cur = Math.min(n - 1, cur + 1); mark(); }
      else if (e.key === 'ArrowUp') { e.preventDefault(); cur = Math.max(0, cur - 1); mark(); }
      else if (e.key === 'Enter') { e.preventDefault(); var a = pres.querySelector('[aria-selected=true]'); if (a) a.click(); else location.href = full.href; }
    });
    pal.addEventListener('click', function (e) { if (e.target === pal) closePal(); });
    document.addEventListener('keydown', function (e) {
      if (e.key === 'Escape' && !pal.hidden) { closePal(); return; }
      var t = e.target, typing = t && (t.isContentEditable || /^(INPUT|TEXTAREA|SELECT)$/.test(t.tagName));
      if (!typing && pal.hidden && ((e.key === '/' && !document.querySelector('.rd-find input')) || ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === 'k'))) { e.preventDefault(); openPal(); }
    });
  }

  /* "In this text": step through the passages that name a person or place */
  document.addEventListener('click', function (e) {
    var b = e.target.closest && e.target.closest('.ent-j');
    if (!b) return;
    var ids = (b.getAttribute('data-at') || '').split(' ').filter(Boolean);
    if (!ids.length) return;
    var n = (+b.getAttribute('data-i') || 0) % ids.length;
    b.setAttribute('data-i', n + 1);
    Array.prototype.forEach.call(document.querySelectorAll('.ent-j.on'), function (x) { if (x !== b) x.classList.remove('on'); });
    b.classList.add('on');
    b.title = (n + 1) + ' of ' + ids.length;
    var el = document.getElementById(ids[n]);
    if (!el) return;
    el.scrollIntoView({ block: 'center', behavior: 'smooth' });
    el.classList.remove('ent-flash'); void el.offsetWidth; el.classList.add('ent-flash');
    var dm = b.closest('details'); if (dm && innerWidth < 1000) dm.open = false;
  });

  /* reading paths on the home page: tick off what has been read on this device */
  var paths = document.querySelectorAll('[data-path] [data-u]');
  if (paths.length) {
    var pr = get('tia-prog-v1', {}) || {}, byUrl = {};
    Object.keys(pr).forEach(function (k) { if (pr[k] && pr[k].url) byUrl[pr[k].url] = pr[k].pct || 0; });
    Array.prototype.forEach.call(document.querySelectorAll('[data-path]'), function (box) {
      var items = box.querySelectorAll('[data-u]'), done = 0, next = null;
      Array.prototype.forEach.call(items, function (li) {
        var pct = byUrl[li.getAttribute('data-u')] || 0;
        if (pct >= 99) { li.classList.add('done'); done++; } else if (pct >= 1) li.classList.add('going');
        if (!next && pct < 99) next = li;
      });
      var c = box.querySelector('[data-count]'); if (c) c.textContent = done + '/' + items.length + ' read';
      var go = box.querySelector('[data-go]'); if (go && next && done) { go.href = next.getAttribute('data-u'); go.textContent = 'Continue →'; }
    });
  }

  /* continue reading */
  var cont = document.getElementById('dk-continue');
  if (cont) {
    var all = get('tia-prog-v1', {}) || {};
    var keys = Object.keys(all).filter(function (k) { return all[k] && all[k].url && all[k].pct >= 1; })
      .sort(function (a, b) { return all[b].t - all[a].t; }).slice(0, 3);
    if (keys.length) {
      var listEl = cont.querySelector('[data-list]');
      var defaults = Array.prototype.slice.call(listEl.children).filter(function (li) {
        var a = li.querySelector('a'); return a && !keys.some(function (k) { return all[k].url === a.getAttribute('href'); });
      }).slice(0, Math.max(0, 3 - keys.length)).map(function (li) { return li.outerHTML; }).join('');
      listEl.innerHTML = keys.map(function (k) {
        var r = all[k], done = r.pct >= 99;
        var ticks = (r.ch || []).map(function (c) { return '<u style="left: ' + c + '%"></u>'; }).join('');
        return '<li><a class="dk-cr" href="' + esc(r.url) + (!done && r.p ? '#' + esc(r.p) : '') + '" style="--c: ' + esc(r.c || '#FF2A2A') + '">' +
          '<b>' + esc(r.title || k) + '</b><small>' + esc(r.by || '') + (r.cht && !done ? ' · ' + esc(r.cht.length > 44 ? r.cht.slice(0, 42) + '…' : r.cht) : '') + '</small>' +
          '<span class="mini-bar" aria-hidden="true"><i style="width: ' + Math.min(100, r.pct) + '%"></i>' + ticks + '</span>' +
          '<em>' + (done ? 'Finished · read again →' : Math.floor(r.pct) + '% read · continue →') + '</em></a></li>';
      }).join('') + defaults;
      var empty = cont.querySelector('[data-empty]');
      if (empty) empty.hidden = true;
      var h = cont.querySelector('[data-head]');
      if (h) h.textContent = 'Continue reading';
    }
  }

  /* on this day: works and letters from the complete works dated to today's day and month */
  var otd = document.getElementById('dk-otd');
  if (otd) {
    var MON = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December'];
    var d = new Date(), mm = String(d.getMonth() + 1).padStart(2, '0'), dd = String(d.getDate()).padStart(2, '0');
    var dayEl = otd.querySelector('[data-day]');
    if (dayEl) dayEl.textContent = d.getDate() + ' ' + MON[d.getMonth()];
    var list = otd.querySelector('[data-list]');
    fetch('/archive/onthisday/' + mm + '.json').then(function (r) { if (!r.ok) throw new Error(r.status); return r.json(); }).then(function (m) {
      var items = (m.d && m.d[dd]) || [];
      if (!items.length) { list.innerHTML = '<li class="none">Nothing in the archive is dated to this day.</li>'; return; }
      list.innerHTML = items.slice(0, 5).map(function (it) {
        var a = m.a[it[2]] || ['', '#FF2A2A'];
        var ext = /^https?:/.test(it[3]);
        return '<li style="--c: ' + esc(a[1]) + '"><span class="y">' + it[0] + '</span><span class="t"><a href="' + esc(it[3]) + '"' + (ext ? ' target="_blank" rel="noopener"' : '') + '>' +
          esc(it[1]) + (ext ? ' ↗' : '') + '</a><small><i class="dm" aria-hidden="true"></i>' + esc(a[0]) + (it[4] ? ' · letter' : '') + '</small></span></li>';
      }).join('');
    }).catch(function () { list.innerHTML = '<li class="none">The day\'s list could not be loaded just now.</li>'; });
  }
})();

/* Reading progress as a hexagon that fills from the bottom, on every full text. */
(function () {
  var art = document.querySelector('article.text');
  if (!art || !window.requestAnimationFrame) return;
  var box = document.createElement('div'); box.className = 'hx-prog'; box.setAttribute('aria-hidden', 'true');
  var P = '23,2 44,14 44,38 23,50 2,38 2,14';
  box.innerHTML = '<svg viewBox="0 0 46 52"><defs><clipPath id="hxp-c"><polygon points="' + P + '"/></clipPath></defs>' +
    '<polygon points="' + P + '" fill="rgba(0,0,0,.75)" stroke="#5A2226" stroke-width="2"/>' +
    '<rect id="hxp-f" x="0" y="52" width="46" height="52" fill="#FF2A2A" clip-path="url(#hxp-c)"/>' +
    '<polygon points="' + P + '" fill="none" stroke="#FF2A2A" stroke-width="2" opacity=".8"/></svg><b>0%</b>';
  document.body.appendChild(box);
  var f = box.querySelector('#hxp-f'), t = box.querySelector('b'), queued = false;
  function upd() {
    queued = false;
    var r = art.getBoundingClientRect(), h = r.height - innerHeight;
    var p = h > 0 ? Math.max(0, Math.min(1, -r.top / h)) : (r.top < innerHeight ? 1 : 0);
    // the reader's own count ("42% read", by paragraph) wins where there is one, so the two never disagree
    var here = document.getElementById('rd-here'), m = here && /(\d+)% read/.exec(here.textContent);
    if (m) p = Math.min(1, +m[1] / 100);
    f.setAttribute('y', (52 * (1 - p)).toFixed(1)); t.textContent = Math.round(p * 100) + '%';
    box.style.opacity = r.top < innerHeight * 0.5 ? '1' : '0';
  }
  addEventListener('scroll', function () { if (!queued) { queued = true; requestAnimationFrame(upd); } }, { passive: true });
  addEventListener('resize', upd); upd();
  var here = document.getElementById('rd-here');
  if (here && window.MutationObserver) new MutationObserver(function () { if (!queued) { queued = true; requestAnimationFrame(upd); } }).observe(here, { childList: true, characterData: true, subtree: true });
})();

/* Spread captions light up word by word; heroes marked .lit get dust drifting through their beam of light. */
(function () {
  var cap = document.querySelectorAll('[data-wsp]');
  if (cap.length) {
    if (!('IntersectionObserver' in window)) cap.forEach(function (c) { c.classList.add('on'); });
    else { var io = new IntersectionObserver(function (es) { es.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add('on'); io.unobserve(e.target); } }); }, { threshold: 0.6 }); cap.forEach(function (c) { io.observe(c); }); }
  }
  if (matchMedia('(prefers-reduced-motion: reduce)').matches) return;
  document.querySelectorAll('.lit').forEach(function (host) {
    var cv = document.createElement('canvas'); cv.className = 'dust'; host.insertBefore(cv, host.firstChild);
    var g = cv.getContext('2d'), P = [], w = 0, h = 0, dpr = Math.min(2, devicePixelRatio || 1), on = true;
    function size() { w = host.clientWidth; h = host.clientHeight; cv.width = w * dpr; cv.height = h * dpr; g.setTransform(dpr, 0, 0, dpr, 0, 0); }
    size(); addEventListener('resize', size);
    for (var i = 0; i < 90; i++) P.push({ x: Math.random(), y: Math.random(), r: Math.random() * 1.3 + 0.3, v: Math.random() * 0.00025 + 0.00006, a: Math.random() * 6.28 });
    new IntersectionObserver(function (es) { on = es[0].isIntersecting; }).observe(host);
    (function tick() {
      requestAnimationFrame(tick); if (!on) return;
      g.clearRect(0, 0, w, h);
      P.forEach(function (p) {
        p.y -= p.v; p.a += 0.01; p.x += Math.sin(p.a) * 0.00015; if (p.y < -0.02) { p.y = 1.02; p.x = Math.random(); }
        var bx = 0.72 - (p.y * 0.35), d = Math.abs(p.x - bx), lit = Math.max(0, 1 - d / 0.22);   // brighter inside the beam
        g.fillStyle = 'rgba(205,225,245,' + (0.08 + 0.55 * lit).toFixed(2) + ')';
        g.beginPath(); g.arc(p.x * w, p.y * h, p.r, 0, 6.283); g.fill();
      });
    })();
  });
})();

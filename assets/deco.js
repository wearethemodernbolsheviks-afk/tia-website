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

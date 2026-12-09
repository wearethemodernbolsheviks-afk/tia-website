// sheet style: the index menu on small screens, schedule rows as links, the archive filter, and the reading scale
(function () {
  var rail = document.querySelector('[data-rail]'), menu = document.querySelector('[data-menu]');
  if (menu) menu.addEventListener('click', function () { var o = rail.classList.toggle('open'); menu.setAttribute('aria-expanded', o); });

  document.addEventListener('click', function (e) {
    var tr = e.target.closest('tr[data-href]');
    if (tr && !e.target.closest('a')) location.href = tr.getAttribute('data-href');
  });

  // archive: tendency tabs and the live filter
  var sch = document.querySelector('[data-sch]');
  if (sch) {
    var q = document.querySelector('[data-q]'), cnt = document.querySelector('[data-count]'), tab = 'all';
    var rows = [].slice.call(sch.querySelectorAll('[data-row], [data-hdr]'));
    var apply = function () {
      var s = (q.value || '').trim().toLowerCase(), n = 0;
      rows.forEach(function (r) {
        if (r.hasAttribute('data-hdr')) { r.hidden = !!s || !(tab === 'all' || tab === r.dataset.hdr); return; }
        var ok = (tab === 'all' || r.dataset.t === tab || r.dataset.k === tab) && (!s || r.dataset.s.indexOf(s) > -1); r.hidden = !ok; if (ok) n++;
      });
      cnt.textContent = n + (n === 1 ? ' writer' : ' writers') + ' shown';
    };
    document.querySelectorAll('[data-tab]').forEach(function (b) {
      b.addEventListener('click', function () {
        tab = b.dataset.tab;
        document.querySelectorAll('[data-tab]').forEach(function (x) { x.setAttribute('aria-pressed', x === b); });
        apply();
      });
    });
    q.addEventListener('input', apply);
    var p = new URLSearchParams(location.search).get('q'); if (p) { q.value = p; apply(); }
  }

  // reader: the scale bar along the foot of the sheet, and the contents entry for where you are
  var text = document.querySelector('[data-text]');
  if (text) {
    var fill = document.querySelector('[data-fill]'), pct = document.querySelector('[data-pct] b');
    var heads = [].slice.call(text.querySelectorAll('h2')), links = {};
    document.querySelectorAll('.s-rd-toc a').forEach(function (a) { links[a.getAttribute('href').slice(1)] = a; });
    var tick = function () {
      var r = text.getBoundingClientRect(), h = r.height - innerHeight;
      var f = Math.max(0, Math.min(1, -r.top / (h > 0 ? h : 1)));
      fill.style.width = (f * 100).toFixed(1) + '%'; pct.textContent = Math.round(f * 100);
      var cur = null; heads.forEach(function (h2) { if (h2.getBoundingClientRect().top < 140) cur = h2.id; });
      Object.keys(links).forEach(function (k) { links[k].classList.toggle('on', k === cur); });
    };
    addEventListener('scroll', tick, { passive: true }); tick();
  }

  addEventListener('keydown', function (e) {
    if (e.key === '/' && !/INPUT|TEXTAREA/.test(document.activeElement.tagName)) { var i = document.querySelector('.s-sh-q input'); if (i) { e.preventDefault(); i.focus(); } else location.href = '/proto/archive/'; }
  });
})();

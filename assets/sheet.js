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
    var tq = new URLSearchParams(location.search).get('t'), tb = tq && document.querySelector('[data-tab="' + tq.replace(/[^a-z-]/g, '') + '"]'); if (tb) tb.click();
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

  // the corner animation: the Sun goes straight on through the galaxy and the Earth winds round it, one turn a year
  var cv = document.querySelector('[data-orbit]');
  if (cv) {
    var LENS = window.TIALens ? TIALens.attach(cv, { trail: 0.55, bloom: 1.25 }) : null, ctx = LENS ? LENS.ctx : cv.getContext('2d'), yr = document.querySelector('[data-yr]'), W = 0, H = 0, dpr = 1;
    var still = matchMedia('(prefers-reduced-motion: reduce)').matches, START = 14, run = true, t0 = null, trail = [], stars = [];
    var TILT = 1.05;           // the Earth's orbit stands at about 60 degrees to the way the Sun is going
    var SPD = 30;              // how far along the path the Sun goes in one turn, in pixels
    var size = function () {
      var r = cv.getBoundingClientRect(); dpr = Math.min(2, devicePixelRatio || 1);
      W = r.width; H = r.height; if (LENS) LENS.resize(W * dpr, H * dpr); else { cv.width = W * dpr; cv.height = H * dpr; }
      stars = []; for (var i = 0; i < 70; i++) stars.push([Math.random() * W * 3, Math.random() * H, Math.random()]);
    };
    var frame = function (now) {
      if (!run) return;
      if (t0 === null) t0 = now;
      var turns = (still ? 7.3 : 0) + START * !still + (still ? 0 : (now - t0) / 1000 * 0.55);      // a year every 1.8 seconds
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0); ctx.clearRect(0, 0, W, H);
      var sx = W * 0.62, sy = H * 0.52, R = Math.min(H * 0.27, 62), shift = turns * SPD;
      // stars drift past, slower the further away, so the camera keeps pace with the Sun
      for (var i = 0; i < stars.length; i++) {
        var st = stars[i], x = ((st[0] - shift * (0.15 + st[2] * 0.35)) % (W * 3) + W * 3) % (W * 3) - W;
        if (x < 0 || x > W) continue;
        ctx.fillStyle = 'rgba(241,238,234,' + (0.2 + st[2] * 0.5).toFixed(2) + ')'; ctx.fillRect(x, st[1], st[2] > 0.8 ? 1.6 : 1, st[2] > 0.8 ? 1.6 : 1);
      }
      // the Sun's straight path, ticked every year
      ctx.strokeStyle = 'rgba(241,238,234,0.28)'; ctx.lineWidth = 1; ctx.beginPath(); ctx.moveTo(0, sy); ctx.lineTo(W, sy); ctx.stroke();
      var off = (shift % SPD);
      for (var x = sx - off; x > 0; x -= SPD) { ctx.beginPath(); ctx.moveTo(x, sy - 3); ctx.lineTo(x, sy + 3); ctx.stroke(); }
      // the Earth's coil: where it has been, behind the Sun, fading with age
      var n = Math.floor(turns * 90), pts = [];
      for (var k = Math.max(0, n - 1350); k <= n; k++) {
        var a = k / 90 * Math.PI * 2, back = (n - k) / 90 * SPD;
        var dx = R * Math.cos(a) * Math.cos(TILT), dz = R * Math.cos(a) * Math.sin(TILT), dy = R * Math.sin(a);
        pts.push([sx - back + dx, sy + dy * 0.92, dz, (n - k) / 1350]);
      }
      for (var j = 1; j < pts.length; j++) {
        var p = pts[j - 1], q = pts[j], age = q[3], front = q[2] > 0;
        ctx.strokeStyle = 'rgba(255,42,42,' + ((1 - age) * (front ? 0.95 : 0.35)).toFixed(3) + ')';
        ctx.lineWidth = front ? 1.4 : 1;
        ctx.beginPath(); ctx.moveTo(p[0], p[1]); ctx.lineTo(q[0], q[1]); ctx.stroke();
      }
      var e = pts[pts.length - 1];
      var drawEarth = function () {
        ctx.fillStyle = '#FF2A2A'; ctx.beginPath(); ctx.arc(e[0], e[1], e[2] > 0 ? 3.2 : 2.4, 0, 7); ctx.fill();
        ctx.fillStyle = 'rgba(241,238,234,0.72)'; ctx.font = '11px Invariance Text, monospace'; ctx.fillText('EARTH', e[0] + 7, e[1] - 6);
      };
      if (e[2] <= 0) drawEarth();
      // the Sun, which goes straight on
      ctx.strokeStyle = 'rgba(241,238,234,0.9)'; ctx.lineWidth = 1; ctx.beginPath(); ctx.arc(sx, sy, 7, 0, 7); ctx.stroke();
      ctx.fillStyle = '#F1EEEA'; ctx.beginPath(); ctx.arc(sx, sy, 2, 0, 7); ctx.fill();
      ctx.fillStyle = 'rgba(241,238,234,0.72)'; ctx.fillText('SUN', sx - 10, sy + 22);
      if (W > 480) ctx.fillText('230 km/s →', W - 74, sy - 8);
      if (e[2] > 0) drawEarth();
      if (yr) yr.innerHTML = 'Years<b>' + Math.max(0, Math.floor(turns - (still ? 0 : START))).toLocaleString() + '</b>';
      if (LENS) LENS.present(now / 1000);
      if (!still) requestAnimationFrame(frame);
    };
    size(); addEventListener('resize', size);
    if ('IntersectionObserver' in window && !still) {
      new IntersectionObserver(function (es) { var vis = es[0].isIntersecting; if (vis && !run) { run = true; requestAnimationFrame(frame); } else if (!vis) run = false; }).observe(cv);
    }
    document.addEventListener('visibilitychange', function () { if (document.hidden) run = false; else if (!still && !run) { run = true; requestAnimationFrame(frame); } });
    requestAnimationFrame(frame);
  }

  addEventListener('keydown', function (e) {
    if (e.key === '/' && !/INPUT|TEXTAREA/.test(document.activeElement.tagName)) { var i = document.querySelector('.s-sh-q input'); if (i) { e.preventDefault(); i.focus(); } else location.href = '/proto/archive/'; }
  });
})();
// the rail globe sits under whatever the rail holds above it (search, the app, the sound switch), never across it
(function () {
  var g = document.querySelector('.s-railglobe'); if (!g) return;
  var place = function () {
    var nr = document.querySelector('.dk-nav .dk-nr'); if (!nr || getComputedStyle(g).display === 'none') return;
    var top = Math.round(nr.getBoundingClientRect().bottom + 24);
    g.style.top = top + 'px';
    g.style.visibility = (top + g.offsetHeight > innerHeight - 12) ? 'hidden' : '';
  };
  place(); addEventListener('resize', place); addEventListener('load', place);
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(place);
  new MutationObserver(place).observe(document.documentElement, { attributes: true, attributeFilter: ['data-theme'] });
})();
// the home index's last cell spans whatever its last row has left over, so the plate fills the gap exactly
(function () {
  var g = document.querySelector('.s-ixg'), c = g && g.querySelector('.s-ixpl'); if (!c) return;
  c.textContent = g.getAttribute('data-ixpl') || '';
  var fit = function () {
    var cols = getComputedStyle(g).gridTemplateColumns.split(' ').filter(Boolean).length || 1;
    var n = g.querySelectorAll('.s-ixc').length, left = cols - (n % cols);
    c.style.setProperty('--sp', String(left === cols ? cols : left));
  };
  fit(); addEventListener('resize', fit);
})();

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

  // the corner animation, to scale: the Sun goes straight on at about 230 km/s (some 48.5 AU a year) while the Earth
  // goes round it at 1 AU, in an orbit tilted about 57 degrees to the Sun's way, so the Earth's path is a long, shallow coil
  var cv = document.querySelector('[data-orbit]');
  if (cv) {
    var ctx = cv.getContext('2d'), yr = document.querySelector('[data-yr]'), W = 0, H = 0, dpr = 1;
    var still = matchMedia('(prefers-reduced-motion: reduce)').matches, run = true, t0 = null, stars = [];
    var AU_YEAR = 48.5, TILT = 57 * Math.PI / 180, YEAR_S = 4, START = 2.25, SAMPLES = 360, EX = 6;   // EX: across the path drawn six times larger, as in a diagram
    var size = function () {
      var r = cv.getBoundingClientRect(); dpr = Math.min(2, devicePixelRatio || 1);
      W = r.width; H = r.height; cv.width = W * dpr; cv.height = H * dpr;
      stars = []; for (var i = 0; i < 80; i++) stars.push([Math.random() * W * 3, Math.random() * H, Math.random()]);
    };
    var frame = function (now) {
      if (!run) return;
      if (t0 === null) t0 = now;
      var years = START + (still ? 0 : (now - t0) / 1000 / YEAR_S);
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0); ctx.clearRect(0, 0, W, H);
      var sx = W * 0.7, sy = H * 0.5;
      var SPD = W * 0.34;                 // pixels the Sun goes in a year
      var AU = SPD / AU_YEAR;             // so one AU is this many pixels: everything to the same scale
      var shift = years * SPD;
      ctx.font = '9px Monogrid, monospace';
      for (var i = 0; i < stars.length; i++) {
        var st = stars[i], x = ((st[0] - shift * (0.04 + st[2] * 0.08)) % (W * 3) + W * 3) % (W * 3) - W;
        if (x < 0 || x > W) continue;
        ctx.fillStyle = 'rgba(241,238,234,' + (0.18 + st[2] * 0.5).toFixed(2) + ')'; ctx.fillRect(x, st[1], st[2] > 0.85 ? 1.6 : 1, st[2] > 0.85 ? 1.6 : 1);
      }
      // the Sun's straight path, ticked where it was at each new year
      ctx.strokeStyle = 'rgba(241,238,234,0.22)'; ctx.lineWidth = 1; ctx.beginPath(); ctx.moveTo(0, sy); ctx.lineTo(W, sy); ctx.stroke();
      var frac = years % 1;
      ctx.fillStyle = 'rgba(241,238,234,0.45)';
      for (var y = 0; y < 4; y++) {
        var tx = sx - (frac + y) * SPD; if (tx < 6) break; if (Math.floor(years - START) - y < 0) break;
        ctx.beginPath(); ctx.moveTo(tx, sy - 4); ctx.lineTo(tx, sy + 4); ctx.stroke();
        ctx.fillText(String(Math.floor(years - START) - y), tx - 3, sy + 16);
      }
      // the Earth's path, back to the left edge
      var n = Math.floor(years * SAMPLES), back = Math.ceil(sx / SPD * SAMPLES) + 2, prev = null, e = null;
      for (var k = n - back; k <= n; k++) {
        var a = k / SAMPLES * Math.PI * 2, along = (n - k) / SAMPLES * SPD;
        var dx = AU * Math.cos(a) * Math.cos(TILT), dz = AU * EX * Math.cos(a) * Math.sin(TILT), dy = AU * EX * Math.sin(a);
        var pt = [sx - along + dx, sy - dy, dz, (n - k) / back];
        if (prev) {
          var front = pt[2] > 0;
          ctx.strokeStyle = 'rgba(255,42,42,' + ((1 - pt[3] * 0.75) * (front ? 1 : 0.4)).toFixed(3) + ')';
          ctx.lineWidth = front ? 1.5 : 1;
          ctx.beginPath(); ctx.moveTo(prev[0], prev[1]); ctx.lineTo(pt[0], pt[1]); ctx.stroke();
        }
        prev = pt; e = pt;
      }
      var earth = function () {
        ctx.fillStyle = '#FF2A2A'; ctx.beginPath(); ctx.arc(e[0], e[1], 2.6, 0, 7); ctx.fill();
        ctx.fillStyle = 'rgba(241,238,234,0.7)'; ctx.fillText('EARTH', e[0] + 6, e[1] - 8);
      };
      if (e[2] <= 0) earth();
      // the Sun: far smaller than the orbit at this scale, so a point with a ring to find it
      ctx.fillStyle = '#F1EEEA'; ctx.beginPath(); ctx.arc(sx, sy, 2.2, 0, 7); ctx.fill();
      ctx.strokeStyle = 'rgba(241,238,234,0.5)'; ctx.beginPath(); ctx.arc(sx, sy, 6, 0, 7); ctx.stroke();
      ctx.fillStyle = 'rgba(241,238,234,0.7)'; ctx.fillText('SUN', sx - 26, sy - 10);
      if (e[2] > 0) earth();
      // scale and direction
      ctx.strokeStyle = 'rgba(241,238,234,0.5)'; ctx.fillStyle = 'rgba(241,238,234,0.55)';
      var bx = 16, by = H - 44, bl = AU * 10;
      ctx.beginPath(); ctx.moveTo(bx, by); ctx.lineTo(bx + bl, by); ctx.moveTo(bx, by - 3); ctx.lineTo(bx, by + 3); ctx.moveTo(bx + bl, by - 3); ctx.lineTo(bx + bl, by + 3); ctx.stroke();
      ctx.fillText('10 AU', bx + bl + 6, by + 3);
      ctx.fillText('230 km/s · 48.5 AU a year →', W - 176, H - 40);
      ctx.fillText('Earth’s orbit 57° to the Sun’s path', bx, 20); ctx.fillText('Along the path to scale \u00B7 across it \u00D76', bx, 33);
      if (yr) yr.innerHTML = 'Years<b>' + Math.floor(years - (still ? 0 : START)).toLocaleString() + '</b>' + Math.round((years - (still ? 0 : START)) * AU_YEAR).toLocaleString() + ' AU';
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

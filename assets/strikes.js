/* The class struggle monitor. Data: assets/strikes/data.json (tools/build_strikes.py); the US outline from assets/borders/world-2010.json.
   A strike map that plays 1984-2020 month by month, a union-density tile map, and the wage share since 1950. */
(function () {
  'use strict';
  var $ = function (id) { return document.getElementById(id); };
  if (!$('cs-app')) return;
  function esc(s) { return String(s == null ? '' : s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  var MON = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December'];
  var reduce = matchMedia('(prefers-reduced-motion: reduce)').matches, D;

  /* ---------------------------------------------------------------- the strike map */
  var cv = $('cs-map'), ctx = cv.getContext('2d'), cw, ch, dpr, bg = document.createElement('canvas'), bctx = bg.getContext('2d'), us = [];
  var R = Math.PI / 180, p1 = 29.5 * R, p2 = 45.5 * R, n = (Math.sin(p1) + Math.sin(p2)) / 2, Cc = Math.cos(p1) * Math.cos(p1) + 2 * n * Math.sin(p1), r0 = Math.sqrt(Cc - 2 * n * Math.sin(37.5 * R)) / n;
  function alb(lon, lat) { var r = Math.sqrt(Cc - 2 * n * Math.sin(lat * R)) / n, t = n * (lon + 96) * R; return [r * Math.sin(t), r0 - r * Math.cos(t)]; }
  var BX = [1e9, -1e9], BY = [1e9, -1e9], k, ox, oy;
  [[-124.8, 48.5], [-124.5, 40], [-117, 32.5], [-97.4, 25.8], [-80.1, 25], [-67, 44.8], [-95, 49.4], [-110, 49], [-82.5, 24.6], [-70, 41.5]].forEach(function (c) { var q = alb(c[0], c[1]); BX[0] = Math.min(BX[0], q[0]); BX[1] = Math.max(BX[1], q[0]); BY[0] = Math.min(BY[0], q[1]); BY[1] = Math.max(BY[1], q[1]); });
  function P(lon, lat) { var q = alb(lon, lat); return [ox + (q[0] - BX[0]) * k, oy + (BY[1] - q[1]) * k]; }
  function size() {
    var r = cv.getBoundingClientRect(); dpr = Math.min(2, devicePixelRatio || 1); cw = r.width; ch = r.height;
    cv.width = cw * dpr; cv.height = ch * dpr; ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    k = Math.min((cw - 24) / (BX[1] - BX[0]), (ch - 40) / (BY[1] - BY[0])); ox = (cw - (BX[1] - BX[0]) * k) / 2; oy = (ch - (BY[1] - BY[0]) * k) / 2 + 8;
    bg.width = cv.width; bg.height = cv.height; bctx.setTransform(dpr, 0, 0, dpr, 0, 0); bctx.clearRect(0, 0, cw, ch);
    bctx.fillStyle = '#120C0C'; bctx.strokeStyle = '#3A2222'; bctx.lineWidth = 1;
    us.forEach(function (poly) {
      bctx.beginPath();
      poly.forEach(function (ring) { var on = false; for (var i = 0; i < ring.length; i += 2) { var lo = ring[i] / 100, la = ring[i + 1] / 100; if (lo < -130 || la > 50) { on = false; continue; } var q = P(lo, la); on ? bctx.lineTo(q[0], q[1]) : bctx.moveTo(q[0], q[1]); on = true; } bctx.closePath(); });
      bctx.fill(); bctx.stroke();
    });
    pts = D.fmcs.map(function (f) { var q = P(f[1], f[2]); return [q[0], q[1]]; });
    if (!playing) paint();
  }
  var pts = [], cur = 0, playing = false, last = 0, hide = {}, T0, T1;
  function rad(w) { return Math.max(1.2, Math.sqrt(w) * .09 * Math.max(.7, cw / 900)); }
  function paint() {
    ctx.clearRect(0, 0, cw, ch); ctx.drawImage(bg, 0, 0, cw, ch);
    var F = D.fmcs, hi = Math.floor(cur), yrs = 0, wk = 0, live = 0;
    ctx.globalCompositeOperation = 'lighter';
    for (var i = 0; i < F.length; i++) {
      var f = F[i]; if (f[0] > hi) break;
      var age = cur - f[0], inYear = Math.floor(f[0] / 12) === Math.floor(hi / 12);
      if (inYear) { yrs++; wk += f[3]; }
      if (hide[f[4]] || age > 14) continue;
      var a = age < 1 ? 1 : Math.max(0, .75 - age / 18), r = rad(f[3]), c = D.ind[f[4]][1];
      if (age < 1.5) { live++; ctx.strokeStyle = c; ctx.globalAlpha = (1 - age / 1.5) * .9; ctx.lineWidth = 1.2; ctx.beginPath(); ctx.arc(pts[i][0], pts[i][1], r + 4 + age * 14, 0, 7); ctx.stroke(); }
      ctx.globalAlpha = a; ctx.fillStyle = c; ctx.beginPath(); ctx.arc(pts[i][0], pts[i][1], r, 0, 7); ctx.fill();
    }
    ctx.globalAlpha = 1; ctx.globalCompositeOperation = 'source-over';
    var y = Math.floor(hi / 12);
    $('cs-yr').textContent = y; $('cs-mo').textContent = MON[hi % 12];
    $('cs-n').textContent = yrs.toLocaleString(); $('cs-w').textContent = wk.toLocaleString();
    $('cs-slider').value = hi;
  }
  function tick(now) {
    if (!playing) return;
    if (now - last > 90) { cur = Math.min(T1, Math.floor(cur) + 1); last = now; paint(); if (cur >= T1) { stop(); return; } }
    requestAnimationFrame(tick);
  }
  function play() { if (cur >= T1) cur = T0; playing = true; $('cs-play').textContent = 'Pause'; $('cs-play').setAttribute('aria-pressed', 'true'); requestAnimationFrame(tick); }
  function stop() { playing = false; $('cs-play').textContent = cur >= T1 ? 'Play again' : 'Play'; $('cs-play').setAttribute('aria-pressed', 'false'); }
  function hover(e) {
    var r = cv.getBoundingClientRect(), x = e.clientX - r.left, y = e.clientY - r.top, best = -1, bd = 1e9, hi = Math.floor(cur);
    for (var i = 0; i < D.fmcs.length; i++) {
      var f = D.fmcs[i]; if (f[0] > hi) break; if (f[6] < 0 || cur - f[0] > 14 || hide[f[4]]) continue;
      var d = (pts[i][0] - x) * (pts[i][0] - x) + (pts[i][1] - y) * (pts[i][1] - y); if (d < bd) { bd = d; best = i; }
    }
    var tip = $('cs-tip');
    if (best < 0 || bd > 400) { tip.hidden = true; return; }
    var f = D.fmcs[best], nm = D.names[f[6]];
    tip.innerHTML = '<b>' + esc(nm[0]) + '</b><span>' + esc(nm[1]) + ' · ' + esc(nm[2]) + '</span><span>' + f[3].toLocaleString() + ' out · ' + esc(nm[3]) + (nm[4] ? ' to ' + esc(nm[4]) : '') + (f[5] ? ' · ' + f[5] + ' days' : '') + '</span>';
    tip.hidden = false; tip.style.left = Math.min(x + 14, cw - 260) + 'px'; tip.style.top = (y + 14) + 'px';
  }

  /* ---------------------------------------------------------------- union density tiles */
  var GRID = [['AK', 0, 0], ['ME', 10, 0], ['VT', 9, 1], ['NH', 10, 1], ['WA', 0, 2], ['ID', 1, 2], ['MT', 2, 2], ['ND', 3, 2], ['MN', 4, 2], ['IL', 5, 2], ['WI', 6, 2], ['MI', 7, 2], ['NY', 8, 2], ['RI', 9, 2], ['MA', 10, 2],
    ['OR', 0, 3], ['NV', 1, 3], ['WY', 2, 3], ['SD', 3, 3], ['IA', 4, 3], ['IN', 5, 3], ['OH', 6, 3], ['PA', 7, 3], ['NJ', 8, 3], ['CT', 9, 3], ['CA', 0, 4], ['UT', 1, 4], ['CO', 2, 4], ['NE', 3, 4], ['MO', 4, 4],
    ['KY', 5, 4], ['WV', 6, 4], ['VA', 7, 4], ['MD', 8, 4], ['DE', 9, 4], ['AZ', 1, 5], ['NM', 2, 5], ['KS', 3, 5], ['AR', 4, 5], ['TN', 5, 5], ['NC', 6, 5], ['SC', 7, 5], ['DC', 8, 5], ['OK', 3, 6], ['LA', 4, 6],
    ['MS', 5, 6], ['AL', 6, 6], ['GA', 7, 6], ['HI', 0, 7], ['TX', 3, 7], ['FL', 8, 7]];
  function tiles() {
    var s = 46, g = 4, mx = 0, yr = '2020';
    GRID.forEach(function (t) { var v = D.density[t[0]]; if (v && v[yr]) mx = Math.max(mx, v[yr][0]); });
    var out = '<svg viewBox="0 0 ' + (11 * (s + g)) + ' ' + (8 * (s + g)) + '" role="img" aria-label="Union membership by state, 2020">';
    GRID.forEach(function (t) {
      var v = D.density[t[0]], d = v && v[yr], x = t[1] * (s + g), y = t[2] * (s + g), f = d ? d[0] / mx : 0;
      var col = d ? 'rgba(52,207,176,' + (.12 + .88 * f).toFixed(2) + ')' : '#151515';
      out += '<g tabindex="0" data-st="' + t[0] + '"><title>' + esc(D.states[t[0]]) + (d ? ': ' + d[0] + '% union members, ' + d[1] + '% covered by a contract (2020)' : ': no figure') + '</title><rect x="' + x + '" y="' + y + '" width="' + s + '" height="' + s + '" fill="' + col + '"/>' +
        '<text x="' + (x + 6) + '" y="' + (y + 16) + '" font-size="11" fill="' + (f > .55 ? '#000' : '#CFE9E2') + '">' + t[0] + '</text>' + (d ? '<text x="' + (x + s - 5) + '" y="' + (y + s - 7) + '" font-size="12" font-weight="700" text-anchor="end" fill="' + (f > .55 ? '#000' : '#EDE6DC') + '">' + d[0].toFixed(0) + '</text>' : '') + '</g>';
    });
    $('cs-tiles').innerHTML = out + '</svg>';
    var ranked = Object.keys(D.density).filter(function (k) { return D.density[k]['2020']; }).sort(function (a, b) { return D.density[b]['2020'][0] - D.density[a]['2020'][0]; });
    $('cs-dens-top').textContent = ranked.slice(0, 3).map(function (k) { return D.states[k] + ' ' + D.density[k]['2020'][0] + '%'; }).join(', ');
    $('cs-dens-low').textContent = ranked.slice(-3).reverse().map(function (k) { return D.states[k] + ' ' + D.density[k]['2020'][0] + '%'; }).join(', ');
  }

  /* ---------------------------------------------------------------- the wage share */
  var LS = { USA: '#FF2A2A', GBR: '#4DA3FF', DEU: '#F2C14E', JPN: '#FF4FA3', KOR: '#34CFB0', MEX: '#FF6B3D', SWE: '#B48CFF', FRA: '#7FE3FF', CHN: '#E8C27A', IND: '#9CE37D', BRA: '#C9824A', ZAF: '#A8A29E', CAN: '#E05A7A', AUS: '#6B8FA8', ITA: '#8A93B8', TUR: '#D6CEC6' };
  var SHORTN = { USA: 'US', GBR: 'UK', KOR: 'S. Korea', ZAF: 'S. Africa' };
  var on = { USA: 1, GBR: 1, DEU: 1, JPN: 1, KOR: 1, MEX: 1 };
  function wage() {
    var W = 780, H = 340, L = 40, B = 26, x = function (y) { return L + (W - L - 110) * (y - 1950) / 69; }, y = function (v) { return H - B - (H - B - 12) * (v - 30) / 50; };
    var s = '<svg viewBox="0 0 ' + W + ' ' + H + '" role="img" aria-label="Labour share of GDP, 1950 to 2019">';
    for (var v = 30; v <= 80; v += 10) s += '<line x1="' + L + '" x2="' + (W - 110) + '" y1="' + y(v) + '" y2="' + y(v) + '" stroke="#1C1C1C"/><text x="' + (L - 6) + '" y="' + (y(v) + 4) + '" font-size="10" fill="#5E5450" text-anchor="end">' + v + '%</text>';
    for (var yr = 1950; yr <= 2019; yr += 10) s += '<text x="' + x(yr) + '" y="' + (H - 8) + '" font-size="10" fill="#5E5450" text-anchor="middle">' + yr + '</text>';
    var labels = [];
    Object.keys(D.labsh).forEach(function (c) {
      var ser = D.labsh[c], act = on[c], col = LS[c] || '#888';
      s += '<path d="' + ser.map(function (p, i) { return (i ? 'L' : 'M') + x(p[0]).toFixed(1) + ',' + y(p[1]).toFixed(1); }).join('') + '" fill="none" stroke="' + (act ? col : '#2A2A2A') + '" stroke-width="' + (act ? 2.2 : 1) + '"' + (act ? '' : ' opacity=".7"') + '/>';
      if (act) { var l = ser[ser.length - 1]; labels.push([y(l[1]), c, col, l[1]]); }
    });
    labels.sort(function (a, b) { return a[0] - b[0]; }); for (var i = 1; i < labels.length; i++) if (labels[i][0] - labels[i - 1][0] < 12) labels[i][0] = labels[i - 1][0] + 12;
    labels.forEach(function (l) { s += '<text x="' + (W - 104) + '" y="' + (l[0] + 4).toFixed(1) + '" font-size="11" fill="' + l[2] + '">' + esc(SHORTN[l[1]] || D.cname[l[1]]) + ' ' + l[3].toFixed(0) + '%</text>'; });
    $('cs-wage').innerHTML = s + '</svg>';
    $('cs-wtoggles').innerHTML = Object.keys(D.labsh).sort(function (a, b) { return D.cname[a].localeCompare(D.cname[b]); }).map(function (c) { return '<button type="button" data-c="' + c + '" aria-pressed="' + !!on[c] + '" style="--c:' + (LS[c] || '#888') + '"><i></i>' + esc({ USA: 'United States', GBR: 'Britain', KOR: 'South Korea' }[c] || D.cname[c]) + '</button>'; }).join('');
  }

  /* ---------------------------------------------------------------- the ticker */
  function ticker() {
    var m = D.majors.slice().sort(function (a, b) { return b.b < a.b ? -1 : 1; }).slice(0, 30);
    var html = m.map(function (x) { return '<span><b>' + esc(x.b.slice(0, 7)) + '</b> ' + esc(x.e) + ' · ' + (x.ua || esc(x.u)) + ' · ' + x.w.toLocaleString() + ' out' + (x.end ? '' : ' <em>still out</em>') + '</span>'; }).join('');
    $('cs-tick').innerHTML = '<div>' + html + html + '</div>';
  }

  Promise.all([fetch('/assets/strikes/data.json').then(function (r) { return r.json(); }), fetch('/assets/borders/world-2010.json').then(function (r) { return r.json(); }).catch(function () { return { f: [] }; })]).then(function (b) {
    D = b[0];
    b[1].f.forEach(function (f) { if (/United States/.test(f.n)) { var p = typeof f.p === 'string' ? JSON.parse(f.p) : f.p; us = us.concat(p); } });
    T0 = D.fmcs[0][0]; T1 = D.fmcs[D.fmcs.length - 1][0]; cur = reduce ? T1 : T0 + 11;
    var sl = $('cs-slider'); sl.min = T0; sl.max = T1; sl.value = cur;
    sl.addEventListener('input', function () { stop(); cur = +sl.value; paint(); });
    $('cs-play').addEventListener('click', function () { playing ? stop() : play(); });
    $('cs-legend').innerHTML = D.ind.map(function (x, i) { return '<button type="button" data-i="' + i + '" aria-pressed="true" style="--c:' + x[1] + '"><i></i>' + esc(x[0]) + '</button>'; }).join('');
    $('cs-legend').addEventListener('click', function (e) { var bt = e.target.closest('[data-i]'); if (!bt) return; var i = +bt.getAttribute('data-i'); hide[i] = !hide[i]; bt.setAttribute('aria-pressed', !hide[i]); paint(); });
    $('cs-wtoggles').addEventListener('click', function (e) { var bt = e.target.closest('[data-c]'); if (!bt) return; var c = bt.getAttribute('data-c'); on[c] = !on[c]; wage(); });
    cv.addEventListener('mousemove', hover); cv.addEventListener('mouseleave', function () { $('cs-tip').hidden = true; });
    size(); tiles(); wage(); ticker();
    if (!reduce && 'IntersectionObserver' in window) {
      var io = new IntersectionObserver(function (es) { if (es[0].isIntersecting) { io.disconnect(); setTimeout(play, 400); } }, { threshold: .5 }); io.observe(cv);
    }
  });
  addEventListener('resize', function () { if (D) size(); });
})();

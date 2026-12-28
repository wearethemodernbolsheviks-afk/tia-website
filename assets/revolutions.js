/* Revolutions: each one played on its own map. The land is a grid of dots; the colour around a place shows who had the upper hand, people move as streams of dots,
   and every event sends a ring through the ground. Text and places: assets/revolutions.json, from content/revolutions.txt. Land: Natural Earth (public domain). */
(function () {
  'use strict';
  var box = document.getElementById('rv'), cv = document.getElementById('rv-cv'); if (!box || !cv) return;
  var g = cv.getContext('2d'), now = document.getElementById('rv-now'), bar = document.getElementById('rv-bar'), play = document.getElementById('rv-play'), db = box.querySelector('.rv-date b'), ds = box.querySelector('.rv-date span');
  var still = matchMedia('(prefers-reduced-motion: reduce)').matches, D, R = null, at = -1, on = false, W = 0, H = 0, dpr = 1, dots = [], n = 0, X, Y, V, G, rings = [], runs = [], due = 0, seen = true, dirty = true, last = 0, fin = false;
  var RED = [255, 48, 56], BLUE = [110, 168, 232], INK = [241, 231, 210];
  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  function hash(i) { var x = Math.sin(i * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); }
  function xy(la, lo) { var b = R.b; return [(lo - b[0]) / (b[2] - b[0]), (b[3] - la) / (b[3] - b[1])]; }
  function size() { var q = cv.getBoundingClientRect(); dpr = Math.min(2, devicePixelRatio || 1); W = q.width; H = q.height; cv.width = Math.round(W * dpr); cv.height = Math.round(H * dpr); g.setTransform(dpr, 0, 0, dpr, 0, 0); dirty = true; }
  function land() { var s = atob(R.m), w = D.w, h = D.h, i, k = 0; X = new Float32Array(w * h); Y = new Float32Array(w * h); for (i = 0; i < w * h; i++) if (s.charCodeAt(i >> 3) >> (7 - (i & 7)) & 1) { X[k] = (i % w + .5) / w; Y[k] = (Math.floor(i / w) + .5) / h; k++; } n = k; V = new Float32Array(n); G = new Float32Array(n); }
  /* the ground takes the colour of whoever won there: nearest first, ragged at the edge */
  function claim(e, now_) { e[8].forEach(function (z) { var p = xy(z[0], z[1]), r = .155; for (var i = 0; i < n; i++) { var d = Math.hypot(X[i] - p[0], (Y[i] - p[1]) * .75); if (d < r * (.45 + .75 * hash(i))) { G[i] = z[2]; if (now_) V[i] = z[2]; } } }); }
  function strike(e, quiet) { claim(e, quiet || still); if (!quiet && !still) { var p = xy(e[3], e[4]); rings.push({ x: p[0], y: p[1], t: 0, k: e[5] }); } dirty = true; }
  function to(i, quiet) {
    at = Math.max(0, Math.min(R.e.length - 1, i)); fin = false; var e = R.e[at], same = at > 0 && !quiet; runs.forEach(function (u) { claim(u.e); }); runs = [];
    if (!same || quiet) { V.fill(0); G.fill(0); rings = []; for (var k = 0; k < at; k++) claim(R.e[k], true); }
    if (e[7] && !still && !quiet) { var a = xy(e[7][0], e[7][1]), b = xy(e[3], e[4]); runs.push({ a: a, b: b, t: 0, k: e[5], e: e, d: 1500 }); } else strike(e, quiet && at > 0);
    db.textContent = e[1]; ds.textContent = e[2]; bar.querySelectorAll('i').forEach(function (x, j) { x.classList.toggle('on', j === at); }); bar.setAttribute('aria-valuenow', at + 1); bar.setAttribute('aria-valuetext', e[1] + ', ' + e[2]);
    now.innerHTML = '<h2>' + esc(R.n) + '</h2><p class="yr">' + esc(D.kind[R.k]) + ', ' + esc(R.y) + '</p>' + (at === 0 ? '<p class="q">' + esc(R.a) + '</p>' : '') + '<h3 class="' + e[5] + '">' + esc(e[1]) + ', ' + esc(e[2]) + '</h3><p>' + esc(e[6]) + '</p>'; due = Math.max(3400, 1500 + e[6].length * 46 + (at === 0 ? R.a.length * 30 : 0)) + (e[7] ? 1100 : 0); dirty = true;
  }
  function end() {
    fin = true; stop(); var j = (D.revs.indexOf(R) + 1) % D.revs.length, x = D.revs[j];
    now.innerHTML = '<h2>' + esc(R.n) + '</h2><p class="yr">' + esc(D.kind[R.k]) + ', ' + esc(R.y) + '</p><h3>What became of it</h3><p>' + esc(R.z) + '</p><p class="q">Read more: ' + esc(R.q) + '.</p><button type="button" data-rev="' + x.id + '" data-run="1">Next: ' + esc(x.n) + ' →</button>';
  }
  function go() { on = true; play.textContent = 'Pause'; if (fin || at >= R.e.length - 1 && due <= 0) to(0, true); if (due <= 0) due = 1; }
  function stop() { on = false; play.textContent = fin ? 'Again' : 'Play'; }
  function pick(id, run, move) {
    var r = D.revs.filter(function (x) { return x.id === id; })[0]; if (!r) return false; R = r; land(); var t0 = Date.parse(r.e[0][0]), t1 = Date.parse(r.e[r.e.length - 1][0]) || 1, m = r.e.length, last_ = -9;
    bar.innerHTML = r.e.map(function (e, i) { var p = .55 * i / (m - 1) + .45 * (Date.parse(e[0]) - t0) / (t1 - t0 || 1); return '<i class="' + e[5] + '" style="left:' + (p * 100).toFixed(2) + '%"></i>'; }).join(''); bar.setAttribute('aria-valuemax', m);
    box.querySelectorAll('.rv-pick [data-rev]').forEach(function (b) { b.setAttribute('aria-current', b.dataset.rev === id); }); rings = []; to(0, true); if (run && !still) go(); else stop();
    if (move) { try { history.replaceState(null, '', '#' + id); } catch (e) {} if (box.getBoundingClientRect().top < -60 || innerWidth < 1100) box.scrollIntoView({ behavior: still ? 'auto' : 'smooth', block: 'start' }); } return true;
  }
  /* ---------- drawing */
  function draw(t, dt) {
    var i, s = Math.max(1.5, W / D.w * .62), px, py; g.clearRect(0, 0, W, H); var B = [[], [], [], [], [], [], [], [], []], busy = false;
    for (i = 0; i < n; i++) { if (V[i] !== G[i]) { V[i] += (G[i] - V[i]) * Math.min(1, dt * .0042); if (Math.abs(V[i] - G[i]) < .02) V[i] = G[i]; busy = true; } B[Math.round((V[i] + 1) * 4)].push(i); }
    for (var q = 0; q < 9; q++) {
      var v = q / 4 - 1, c = v > 0 ? RED : BLUE, a = Math.abs(v); g.fillStyle = 'rgb(' + INK.map(function (z, j) { return Math.round(z * .36 * (1 - a) + c[j] * (v > 0 ? .92 : .80) * a); }).join() + ')';
      for (i = 0; i < B[q].length; i++) {
        var d = B[q][i], x = X[d] * W, y = Y[d] * H, z = s * (1 + .28 * a);
        for (var r = 0; r < rings.length; r++) { var o = rings[r], ox = x - o.x * W, oy = y - o.y * H, l = Math.hypot(ox, oy) || 1, w = (l - o.t * W * .52) / (W * .035); if (w > -3 && w < 3) { var f = Math.exp(-w * w) * (1 - o.t) * 9; x += ox / l * f; y += oy / l * f; z += f * .22; } }
        g.fillRect(x - z / 2, y - z / 2, z, z);
      }
    }
    for (i = rings.length - 1; i >= 0; i--) { rings[i].t += dt / 1700; if (rings[i].t >= 1) rings.splice(i, 1); busy = true; }
    for (i = runs.length - 1; i >= 0; i--) {
      var u = runs[i]; u.t += dt / u.d; busy = true; var A = [u.a[0] * W, u.a[1] * H], Z = [u.b[0] * W, u.b[1] * H], L = Math.hypot(Z[0] - A[0], Z[1] - A[1]) || 1, nx = -(Z[1] - A[1]) / L, ny = (Z[0] - A[0]) / L, bend = Math.min(70, L * .17), col = u.k === 'c' ? '#9CC6F2' : u.k === 'r' ? '#FF5A55' : '#F1E7D2'; g.fillStyle = col; var many = 380 + Math.min(420, L);
      for (var m = 0; m < many; m++) { var h = hash(m + 3), e = (u.t * 1.35 - h * .35); if (e < 0 || e > 1) continue; e = e * e * (3 - 2 * e); var w_ = (hash(m * 3 + 1) + hash(m * 5 + 2) - 1) * (5 + 13 * Math.sin(Math.PI * e)), k = Math.sin(Math.PI * e) * bend + w_; px = A[0] + (Z[0] - A[0]) * e + nx * k; py = A[1] + (Z[1] - A[1]) * e + ny * k; g.fillRect(px - 1.1, py - 1.1, 2.3, 2.3); }
      if (u.t >= 1) { runs.splice(i, 1); strike(u.e, false); }
    }
    /* the places so far, and the one we're at */
    g.textBaseline = 'middle'; var used = [], done = {}, order = []; for (i = at; i >= 0; i--) { var ev = R.e[i]; if (!done[ev[2]]) { done[ev[2]] = 1; order.push(i); } }
    order.forEach(function (i, rank) {
      var e = R.e[i], p = xy(e[3], e[4]), cur = i === at, wait = cur && runs.length; px = p[0] * W; py = p[1] * H; var col = e[5] === 'r' ? '#FF3038' : e[5] === 'c' ? '#7FB0E6' : '#F1E7D2', rr = cur ? 6 : 3.4; g.fillStyle = '#040607'; g.beginPath(); g.arc(px, py, rr + 3, 0, 7); g.fill(); g.fillStyle = col; g.beginPath(); g.arc(px, py, rr, 0, 7); g.fill();
      if (cur && !wait) { g.strokeStyle = col; g.lineWidth = 2; g.beginPath(); g.arc(px, py, 12 + (still ? 0 : 2.5 * Math.sin(t / 260)), 0, 7); g.stroke(); }
      g.font = (cur ? 19 : 14) + 'px Invariance Text, monospace'; var w = g.measureText(e[2]).width, x = px + (cur ? 20 : 10), hgt = cur ? 26 : 19; if (x + w > W - 8) x = px - (cur ? 20 : 10) - w; var bx = [x - 5, py - hgt / 2, w + 10, hgt];
      if (!cur && (W < 520 && rank > 4 || used.some(function (b) { return bx[0] < b[0] + b[2] && bx[0] + bx[2] > b[0] && bx[1] < b[1] + b[3] && bx[1] + bx[3] > b[1]; }))) return; used.push(bx); g.fillStyle = 'rgba(4,6,7,.80)'; g.fillRect(bx[0], bx[1], bx[2], bx[3]); g.fillStyle = cur ? '#FFFFFF' : '#CFC4AF'; g.fillText(e[2], x, py + 1);
    });
    return busy || !still && !fin;
  }
  function frame(t) { var dt = Math.min(60, last ? t - last : 16); last = t; requestAnimationFrame(frame); if (!R || !seen || document.hidden) return; if (on && !runs.length) { due -= dt; if (due <= 0) { if (at < R.e.length - 1) to(at + 1); else end(); } } if (dirty || !still) dirty = draw(t, dt) || false; }
  /* ---------- hands */
  box.addEventListener('click', function (e) { var b = e.target.closest('[data-rev]'); if (b) pick(b.dataset.rev, true, true); });
  play.addEventListener('click', function () { if (on) stop(); else go(); });
  function step(d) { if (on) stop(); if (d > 0 && at >= R.e.length - 1) { end(); dirty = true; return; } to(at + d, d < 0); play.textContent = 'Play'; due = 0; } document.getElementById('rv-prev').addEventListener('click', function () { step(-1); }); document.getElementById('rv-next').addEventListener('click', function () { step(1); });
  function near(x) { var q = bar.getBoundingClientRect(), best = 0, bd = 1e9; bar.querySelectorAll('i').forEach(function (i, j) { var d = Math.abs(i.getBoundingClientRect().left + 2 - x); if (d < bd) { bd = d; best = j; } }); return best; }
  var held = false; bar.addEventListener('pointerdown', function (e) { held = true; try { bar.setPointerCapture(e.pointerId); } catch (x) {} stop(); to(near(e.clientX), true); }); bar.addEventListener('pointermove', function (e) { if (held) { var j = near(e.clientX); if (j !== at) to(j, true); } }); ['pointerup', 'pointercancel'].forEach(function (k) { bar.addEventListener(k, function () { held = false; }); });
  bar.addEventListener('keydown', function (e) { var d = { ArrowRight: 1, ArrowUp: 1, ArrowLeft: -1, ArrowDown: -1 }[e.key]; if (d) { e.preventDefault(); step(d); } });
  if ('IntersectionObserver' in window) new IntersectionObserver(function (e) { seen = e[0].isIntersecting; last = 0; dirty = true; }).observe(cv); if ('ResizeObserver' in window) new ResizeObserver(size).observe(cv); else addEventListener('resize', size);
  addEventListener('hashchange', function () { pick(location.hash.slice(1), true, true); });
  fetch(box.dataset.src).then(function (r) { return r.json(); }).then(function (d) { D = d; size(); if (!pick(location.hash.slice(1), true, false)) pick('haiti-1791', false, false); if (document.fonts) document.fonts.load('19px Invariance Text').then(function () { dirty = true; }, function () {}); requestAnimationFrame(frame); window.REVS = { pick: pick, to: to, end: end, data: d }; }).catch(function () { now.innerHTML = '<p>The maps didn’t load. Everything is written out further down the page.</p>'; });
})();

/* Fingerprints: every text in the galaxy drawn as a flower. Each of its sampled paragraphs is one petal, placed round
   the circle in reading order; its colour is the paragraph's subject cluster and its length how far the paragraph strays
   from the book's own centre of meaning. 30,000 paragraphs, 231 texts, one picture each. */
(function () {
  var wall = document.getElementById('fp-wall'), hero = document.getElementById('fp-hero'); if (!wall) return;
  var PAL = ['#FF2A2A', '#F2C14E', '#34CFB0', '#4DA3FF', '#B48CFF', '#FF6B3D', '#FF4FA3', '#EDE6DC', '#8CC4FF', '#9CE37D', '#FF9F43', '#5FE0C4', '#E87BC4', '#C9824A', '#8A93B8', '#F7E36D', '#7FE3FF', '#FFB08A', '#B9E2A0', '#D0A0FF', '#A0C4FF', '#FF8080'];
  var tip = document.getElementById('fp-tip'), legend = document.getElementById('fp-legend'), M, books = [];
  Promise.all([fetch('/assets/galaxy/meta.json').then(function (r) { return r.json(); }), fetch('/assets/galaxy/points.bin').then(function (r) { return r.arrayBuffer(); })]).then(function (res) {
    M = res[0]; var dv = new DataView(res[1]), N = M.n;
    M.texts.forEach(function (t, i) { books.push({ i: i, t: t, p: [] }); });
    for (var k = 0; k < N; k++) {
      var o = k * 11, x = dv.getInt16(o, true) / 32000, y = dv.getInt16(o + 2, true) / 32000, z = dv.getInt16(o + 4, true) / 32000;
      books[dv.getUint16(o + 6, true)].p.push([dv.getUint16(o + 8, true), dv.getUint8(o + 10), x, y, z]);
    }
    books = books.filter(function (b) { return b.p.length >= 12; });
    books.forEach(function (b) {
      var cx = 0, cy = 0, cz = 0; b.p.forEach(function (q) { cx += q[2]; cy += q[3]; cz += q[4]; }); cx /= b.p.length; cy /= b.p.length; cz /= b.p.length;
      var mx = 0; b.p.forEach(function (q) { q.push(Math.hypot(q[2] - cx, q[3] - cy, q[4] - cz)); mx = Math.max(mx, q[5]); });
      b.p.forEach(function (q) { q[5] /= (mx || 1); }); b.p.sort(function (a, c) { return a[0] - c[0]; });
      var cnt = {}; b.p.forEach(function (q) { cnt[q[1]] = (cnt[q[1]] || 0) + 1; }); b.top = Object.keys(cnt).sort(function (a, c) { return cnt[c] - cnt[a]; }).slice(0, 3).map(Number);
    });
    document.getElementById('fp-count').textContent = N.toLocaleString() + ' paragraphs · ' + books.length + ' texts';
    legend.innerHTML = M.clusters.map(function (c, i) { return '<span><i style="background:' + PAL[i % PAL.length] + '"></i>' + c.split(' · ').slice(0, 2).join(' · ') + '</span>'; }).join('');
    heroStart(); layout(); window.addEventListener('resize', function () { clearTimeout(layout._t); layout._t = setTimeout(layout, 150); });
  }).catch(function () { document.getElementById('fp-count').textContent = 'The data could not be loaded.'; });

  function flower(g, b, cx, cy, R, upto) {
    var n = b.p.length, lim = upto == null ? n : Math.floor(n * upto);
    g.globalCompositeOperation = 'lighter'; g.lineCap = 'round';
    var lw = Math.max(0.6, Math.min(2.2, (R * 6.28) / n * 0.55));
    for (var k = 0; k < lim; k++) {
      var q = b.p[k], a = -Math.PI / 2 + (k / n) * Math.PI * 2, r0 = R * 0.16, r1 = R * (0.32 + 0.68 * Math.pow(q[5], 0.8));
      g.strokeStyle = PAL[q[1] % PAL.length]; g.globalAlpha = 0.55 + 0.45 * q[5]; g.lineWidth = lw;
      g.beginPath(); g.moveTo(cx + Math.cos(a) * r0, cy + Math.sin(a) * r0); g.lineTo(cx + Math.cos(a) * r1, cy + Math.sin(a) * r1); g.stroke();
      if (q[5] > 0.82) { g.fillStyle = g.strokeStyle; g.beginPath(); g.arc(cx + Math.cos(a) * r1, cy + Math.sin(a) * r1, lw * 1.3, 0, 6.283); g.fill(); }
    }
    g.globalAlpha = 1; g.globalCompositeOperation = 'source-over';
    g.fillStyle = '#000'; g.beginPath(); g.arc(cx, cy, R * 0.15, 0, 6.283); g.fill();
    g.strokeStyle = 'rgba(255,255,255,0.18)'; g.lineWidth = 1; g.beginPath(); g.arc(cx, cy, R * 0.15, 0, 6.283); g.stroke();
  }

  // the hero: Capital, Volume I if present, drawn in petal by petal
  function heroStart() {
    var g = hero.getContext('2d'), dpr = Math.min(2, window.devicePixelRatio || 1), b = books.filter(function (x) { return /capital-volume-one/.test(x.t[2]); })[0] || books[0];
    document.getElementById('fp-hero-t').textContent = b.t[0] + ' · ' + b.t[1];
    var t0 = performance.now();
    (function frame(now) {
      var w = hero.clientWidth, h = hero.clientHeight; if (hero.width !== Math.round(w * dpr)) { hero.width = Math.round(w * dpr); hero.height = Math.round(h * dpr); }
      g.setTransform(dpr, 0, 0, dpr, 0, 0); g.clearRect(0, 0, w, h);
      var f = Math.min(1, (now - t0) / 4200); f = 1 - Math.pow(1 - f, 3);
      g.save(); g.translate(w / 2, h / 2); g.rotate((now - t0) / 90000); flower(g, b, 0, 0, Math.min(w, h) * 0.46, f); g.restore();
      requestAnimationFrame(frame);
    })(t0);
  }

  var cells = [], CW = 0;
  function layout() {
    var w = wall.clientWidth, cols = Math.max(2, Math.round(w / 150)); CW = w / cols;
    var rows = Math.ceil(books.length / cols), H = rows * (CW + 28), dpr = Math.min(2, window.devicePixelRatio || 1);
    wall.style.height = H + 'px'; wall.width = Math.round(w * dpr); wall.height = Math.round(H * dpr);
    var g = wall.getContext('2d'); g.setTransform(dpr, 0, 0, dpr, 0, 0); g.fillStyle = '#000'; g.fillRect(0, 0, w, H);
    cells = [];
    books.forEach(function (b, k) {
      var x = (k % cols) * CW, y = Math.floor(k / cols) * (CW + 28);
      flower(g, b, x + CW / 2, y + CW / 2, CW * 0.44);
      g.fillStyle = '#A89C95'; g.font = '10px ' + getComputedStyle(document.body).getPropertyValue('--mono'); g.textAlign = 'center';
      var title = b.t[0].length > 24 ? b.t[0].slice(0, 23) + '…' : b.t[0]; g.fillText(title, x + CW / 2, y + CW + 8);
      g.fillStyle = b.t[3]; g.fillText(b.t[1].length > 24 ? b.t[1].slice(0, 23) + '…' : b.t[1], x + CW / 2, y + CW + 21);
      cells.push([x, y, b]);
    });
  }
  function at(ev) { var r = wall.getBoundingClientRect(), x = ev.clientX - r.left, y = ev.clientY - r.top;
    for (var i = 0; i < cells.length; i++) { var c = cells[i]; if (x >= c[0] && x < c[0] + CW && y >= c[1] && y < c[1] + CW + 28) return c[2]; } return null; }
  wall.addEventListener('mousemove', function (ev) {
    var b = at(ev); if (!b) { tip.hidden = true; wall.style.cursor = ''; return; }
    wall.style.cursor = 'pointer'; tip.hidden = false;
    tip.innerHTML = '<b></b><span></span><em></em>'; tip.querySelector('b').textContent = b.t[0]; tip.querySelector('span').textContent = b.t[1] + ' · ' + b.p.length + ' paragraphs sampled';
    tip.querySelector('em').textContent = 'Mostly: ' + b.top.map(function (c) { return M.clusters[c].split(' · ').slice(0, 2).join(' / '); }).join(';  ');
    tip.style.left = Math.min(window.innerWidth - 300, ev.clientX + 16) + 'px'; tip.style.top = (ev.clientY + 16) + 'px';
  });
  wall.addEventListener('mouseleave', function () { tip.hidden = true; });
  wall.addEventListener('click', function (ev) { var b = at(ev); if (b) location.href = b.t[2]; });
})();

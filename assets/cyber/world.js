/* Recursion, tested. The World Input-Output Database (2014): 44 economies × 56 industries.
   The same change in world final demand is solved twice: once centrally (Jacobi over all 181,152 links) and once by 44 regional
   planners, each solving only its own block and exchanging, round by round, only the outputs other regions buy from it (block Jacobi).
   If Beer is right that viable systems nest, the two answers agree, and the regions need to say very little to each other. */
(function () {
  'use strict';
  var $ = function (id) { return document.getElementById(id); };
  var cv = $('cy-world'); if (!cv) return;
  var GROUPS = [['Food', [0, 2, 4]], ['Health and care', [52]], ['Education', [51]], ['Housing and construction', [26, 43]], ['Energy', [3, 9, 23]],
    ['Cars and trucks', [19]], ['Computers and electronics', [16]], ['Clothing', [5]], ['Transport', [30, 31, 32, 33]], ['Software and telecoms', [38, 39]], ['Everything', null]];
  var M, n, ptr, col, val, y0, xt, reg = 44, S = 56, ring = [], pairs = [], state = { conv: new Float64Array(44), round: 0, busy: false };
  var sel = $('cy-wg'); GROUPS.forEach(function (g, i) { var o = document.createElement('option'); o.value = i; o.textContent = g[0]; sel.appendChild(o); });
  $('cy-wp').addEventListener('input', function () { $('cy-wpv').textContent = (this.value > 0 ? '+' : '') + this.value + '%'; });

  Promise.all([fetch('/assets/models/wiod2014.json').then(function (r) { return r.json(); }), fetch('/assets/models/wiod2014.bin').then(function (r) { return r.arrayBuffer(); })]).then(function (res) {
    M = res[0]; var b = res[1], hd = new Uint32Array(b, 0, 4); n = hd[0]; var nnz = hd[1], o = 16;
    ptr = new Uint32Array(b, o, n + 1); o += (n + 1) * 4; col = new Uint16Array(b, o, nnz); o += nnz * 2; var q = new Uint16Array(b, o, nnz); o += nnz * 2; if (o % 4) o += 4 - o % 4;
    val = new Float64Array(nnz); for (var i = 0; i < nnz; i++) val[i] = Math.exp(M.lo + q[i] / 65535 * (-M.lo));
    var f = new Float32Array(b.slice(o)); y0 = f.subarray(0, n); xt = f.subarray(2 * n, 3 * n);
    // how much of what each economy's industries buy comes from inside it, by value; and the flows between pairs of economies
    var inside = 0, all = 0, flow = new Float64Array(reg * reg);
    for (i = 0; i < n; i++) { var ri = (i / S) | 0; for (var k = ptr[i]; k < ptr[i + 1]; k++) { var j = col[k], rj = (j / S) | 0, fl = val[k] * xt[j]; all += fl; if (ri === rj) inside += fl; else flow[ri * reg + rj] += fl; } }
    state.inside = inside / all;
    for (var a = 0; a < reg; a++) for (var c = a + 1; c < reg; c++) pairs.push([a, c, flow[a * reg + c] + flow[c * reg + a]]);
    pairs.sort(function (p, q2) { return q2[2] - p[2]; }); pairs = pairs.slice(0, 160); state.maxPair = pairs[0][2];
    var tot = []; for (a = 0; a < reg; a++) { var s = 0; for (var j2 = 0; j2 < S; j2++) s += xt[a * S + j2]; tot.push(s); } state.tot = tot;
    // boundary: for each region, which of its industries does any other region buy from
    var bnd = new Uint8Array(n); for (i = 0; i < n; i++) { var r1 = (i / S) | 0; for (k = ptr[i]; k < ptr[i + 1]; k++) if (((col[k] / S) | 0) !== r1) bnd[col[k]] = 1; }
    state.boundary = bnd.reduce(function (s2, x) { return s2 + x; }, 0);
    $('cy-wout').innerHTML = '<b>' + n.toLocaleString() + '</b> industries, <b>' + M.nnz.toLocaleString() + '</b> links.\n<b>' + (state.inside * 100).toFixed(1) + '%</b> of everything industries buy, by value, comes from inside their own economy.\nThat is why the world can be planned by its parts. Press the button.';
    draw();
  });
  window.addEventListener('resize', draw);

  function draw() {
    var dpr = Math.min(2, window.devicePixelRatio || 1), W = cv.clientWidth, H = cv.clientHeight, g = cv.getContext('2d');
    cv.width = W * dpr; cv.height = H * dpr; g.setTransform(dpr, 0, 0, dpr, 0, 0); g.clearRect(0, 0, W, H);
    if (!M) { g.fillStyle = '#9A9089'; g.font = '13px ui-monospace, monospace'; g.fillText('Loading the world table…', 20, 30); return; }
    var cx = W / 2, cy = H / 2, R = Math.min(W, H) * 0.38; ring = [];
    var order = state.tot.map(function (t, i) { return [t, i]; }).sort(function (a, b) { return b[0] - a[0]; });
    var pos = new Array(reg); order.forEach(function (o2, idx) { var a = -Math.PI / 2 + idx / reg * Math.PI * 2; pos[o2[1]] = [cx + R * Math.cos(a), cy + R * Math.sin(a), a]; });
    pairs.forEach(function (p) {
      var A = pos[p[0]], B = pos[p[1]], w = Math.sqrt(p[2] / state.maxPair);
      g.strokeStyle = 'rgba(255,60,50,' + (0.08 + 0.5 * w) + ')'; g.lineWidth = 0.5 + 4 * w;
      g.beginPath(); g.moveTo(A[0], A[1]); g.quadraticCurveTo(cx, cy, B[0], B[1]); g.stroke();
    });
    var maxT = order[0][0];
    for (var i = 0; i < reg; i++) {
      var P = pos[i], r = 4 + 16 * Math.sqrt(state.tot[i] / maxT), cv2 = state.conv[i];
      g.beginPath(); g.arc(P[0], P[1], r, 0, Math.PI * 2); g.fillStyle = '#0B0B0B'; g.fill(); g.strokeStyle = '#6E6660'; g.lineWidth = 1; g.stroke();
      if (cv2 > 0) { g.beginPath(); g.moveTo(P[0], P[1]); g.arc(P[0], P[1], r, -Math.PI / 2, -Math.PI / 2 + Math.PI * 2 * cv2); g.closePath(); g.fillStyle = cv2 >= 1 ? '#FF2A2A' : '#FF9F43'; g.fill(); }
      var lx = cx + (R + r + 12) * Math.cos(P[2]), ly = cy + (R + r + 12) * Math.sin(P[2]);
      g.fillStyle = '#CFC6BD'; g.font = '10px ui-monospace, monospace'; g.textAlign = Math.cos(P[2]) < -0.2 ? 'right' : Math.cos(P[2]) > 0.2 ? 'left' : 'center'; g.textBaseline = 'middle';
      g.fillText(M.countries[i][0], lx, ly);
    }
    g.textAlign = 'center'; g.fillStyle = '#FFFFFF'; g.font = '700 13px ui-monospace, monospace';
    g.fillText(state.round ? 'ROUND ' + state.round : '44 PLANNERS', cx, cy - 8);
    g.fillStyle = '#9A9089'; g.font = '11px ui-monospace, monospace'; g.fillText(state.round ? 'regions talking' : 'lines: inputs bought across borders', cx, cy + 10);
    g.textAlign = 'left'; g.textBaseline = 'alphabetic';
  }

  function demandChange() {
    var gi = +sel.value, pct = +$('cy-wp').value / 100, set = GROUPS[gi][1], dy = new Float64Array(n);
    for (var i = 0; i < n; i++) { var s = i % S; if (!set || set.indexOf(s) >= 0) dy[i] = y0[i] * pct; }
    return dy;
  }
  function central(dy) {
    var t0 = performance.now(), x = Float64Array.from(dy), nx = new Float64Array(n), it, ops = 0;
    for (it = 0; it < 2000; it++) {
      var diff = 0, norm = 0;
      for (var i = 0; i < n; i++) { var s = dy[i]; for (var k = ptr[i]; k < ptr[i + 1]; k++) s += val[k] * x[col[k]]; nx[i] = s; diff += Math.abs(s - x[i]); norm += Math.abs(s); }
      ops += ptr[n]; var t = x; x = nx; nx = t; if (diff <= 1e-11 * Math.max(norm, 1e-30)) { it++; break; }
    }
    return { x: x, iters: it, ms: performance.now() - t0, ops: ops };
  }
  // one outer round of the regional planners: each solves its own block, holding the others' last published outputs fixed
  function regionalRound(dy, x, inner) {
    var nx = Float64Array.from(x), maxChange = 0, tmp = new Float64Array(S);
    for (var r = 0; r < reg; r++) {
      var a = r * S, b = a + S, ext = new Float64Array(S);
      for (var i = a; i < b; i++) { var s = dy[i]; for (var k = ptr[i]; k < ptr[i + 1]; k++) { var j = col[k]; if (j < a || j >= b) s += val[k] * x[j]; } ext[i - a] = s; }
      var loc = nx.subarray(a, b), sweeps = 0;
      for (var it = 0; it < 500; it++) {
        var diff = 0, norm = 0;
        for (i = a; i < b; i++) { var s2 = ext[i - a]; for (k = ptr[i]; k < ptr[i + 1]; k++) { var j2 = col[k]; if (j2 >= a && j2 < b) s2 += val[k] * loc[j2 - a]; } tmp[i - a] = s2; diff += Math.abs(s2 - loc[i - a]); norm += Math.abs(s2); }
        loc.set(tmp); sweeps++; if (diff <= 1e-12 * Math.max(norm, 1e-30)) break;
      }
      inner.sweeps += sweeps;
      var ch = 0, nm = 0; for (i = a; i < b; i++) { ch += Math.abs(nx[i] - x[i]); nm += Math.abs(nx[i]); } var rel = ch / Math.max(nm, 1e-30);
      inner.rel[r] = rel; if (rel > maxChange) maxChange = rel;
    }
    return { x: nx, change: maxChange };
  }

  $('cy-wrun').addEventListener('click', function () {
    if (!M || state.busy) return; state.busy = true; this.disabled = true;
    var dy = demandChange(), cen = central(dy), x = new Float64Array(n), inner = { sweeps: 0, rel: new Float64Array(reg) }, t0 = performance.now(), rounds = 0, first = null;
    state.conv.fill(0); state.round = 0;
    function step() {
      var rr = regionalRound(dy, x, inner); x = rr.x; rounds++; state.round = rounds; if (first == null) first = rr.change || 1;
      for (var r = 0; r < reg; r++) state.conv[r] = inner.rel[r] <= 1e-10 ? 1 : Math.min(0.97, Math.max(0.03, -Math.log10(Math.max(inner.rel[r], 1e-12)) / 10));
      draw();
      if (rr.change > 1e-10 && rounds < 200) { setTimeout(step, 70); return; }
      var ms = performance.now() - t0, md = 0, dsum = 0;
      for (var i = 0; i < n; i++) { md = Math.max(md, Math.abs(x[i] - cen.x[i])); dsum += cen.x[i]; }
      var big = []; for (i = 0; i < n; i++) big.push([cen.x[i], i]); big.sort(function (a, b) { return Math.abs(b[0]) - Math.abs(a[0]); });
      var pct = +$('cy-wp').value;
      $('cy-wout').innerHTML =
        '<em>CENTRAL</em>  one computer, the whole table\n  ' + cen.iters + ' sweeps over ' + M.nnz.toLocaleString() + ' links, ' + cen.ms.toFixed(0) + ' ms\n\n' +
        '<em>RECURSIVE</em>  44 regional planners\n  ' + rounds + ' rounds of talk; ' + Math.round(inner.sweeps / reg) + ' sweeps of its own block per region, in all\n  per round, ' + state.boundary.toLocaleString() + ' numbers cross borders: the outputs others buy\n\n' +
        '<em>AGREEMENT</em>  largest difference between the two answers:\n  $' + (md * 1e6).toFixed(2) + ', on a change in world output of $' + (dsum / 1e6).toFixed(2) + ' trillion\n\n' +
        '<em>WHAT CHANGES MOST</em>  (' + esc(GROUPS[+sel.value][0].toLowerCase()) + ' ' + (pct > 0 ? '+' : '') + pct + '%)\n' +
        big.slice(0, 5).map(function (b) { var i2 = b[1]; return '  ' + esc(M.countries[(i2 / S) | 0][1]) + ', ' + esc(M.sectors[i2 % S].toLowerCase()) + ': ' + (b[0] >= 0 ? '+' : '−') + '$' + Math.abs(b[0] / 1e3).toFixed(1) + ' bn'; }).join('\n') +
        '\n\nSame answer, no central view needed. Each economy keeps its own books; the world plan is the sum of theirs.';
      state.busy = false; $('cy-wrun').disabled = false;
    }
    step();
  });
  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
})();

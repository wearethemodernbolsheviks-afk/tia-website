/* Smooth shapes from the hex world: each group of cells (a country, or all the land) becomes a soft field, a sum of
   one smooth bump per cell, and its outline is traced where the field crosses a level (marching squares), then rounded.
   The strike monitor and the chokepoints map draw countries with it instead of hexagons.
   TIABlobs(cells, rx, ry, level) -> Path2D, where cells are [x, y] in canvas pixels and rx, ry the cell radius. */
(function () {
  'use strict';
  function blob(cells, rx, ry, level) {
    var path = new Path2D(); if (!cells.length) return path;
    level = level || 0.5;
    var sx = rx * 0.85, sy = ry * 0.85, reach = 3;
    var x0 = 1e9, y0 = 1e9, x1 = -1e9, y1 = -1e9;
    cells.forEach(function (c) { x0 = Math.min(x0, c[0]); x1 = Math.max(x1, c[0]); y0 = Math.min(y0, c[1]); y1 = Math.max(y1, c[1]); });
    var st = Math.max(0.6, Math.min(rx, ry) * 0.45);
    x0 -= rx * reach; y0 -= ry * reach; x1 += rx * reach; y1 += ry * reach;
    var nx = Math.ceil((x1 - x0) / st) + 1, ny = Math.ceil((y1 - y0) / st) + 1;
    if (nx * ny > 4e6) { st *= Math.sqrt(nx * ny / 4e6); nx = Math.ceil((x1 - x0) / st) + 1; ny = Math.ceil((y1 - y0) / st) + 1; }
    var F = new Float32Array(nx * ny);
    // splat each cell's bump onto the grid near it
    var kx = Math.ceil(sx * reach / st), ky = Math.ceil(sy * reach / st);
    cells.forEach(function (c) {
      var gi = Math.round((c[0] - x0) / st), gj = Math.round((c[1] - y0) / st);
      for (var j = Math.max(0, gj - ky); j <= Math.min(ny - 1, gj + ky); j++) {
        var dy = (y0 + j * st - c[1]) / sy, dy2 = dy * dy;
        for (var i = Math.max(0, gi - kx); i <= Math.min(nx - 1, gi + kx); i++) {
          var dx = (x0 + i * st - c[0]) / sx, e = dx * dx + dy2; if (e < 9) F[j * nx + i] += Math.exp(-0.5 * e);
        }
      }
    });
    // marching squares: segments between the crossing points on cell edges, then stitched into closed rings
    function val(i, j) { return (i < 0 || j < 0 || i >= nx || j >= ny) ? 0 : F[j * nx + i]; }
    function pt(id) {   // the crossing point on an edge: 'h' edges run (i,j)-(i+1,j), 'v' edges (i,j)-(i,j+1)
      var p = id.split(','), h = p[0] === 'h', i = +p[1], j = +p[2], a = val(i, j), b = h ? val(i + 1, j) : val(i, j + 1), t = (level - a) / ((b - a) || 1e-9);
      t = Math.max(0, Math.min(1, t));
      return h ? [x0 + (i + t) * st, y0 + j * st] : [x0 + i * st, y0 + (j + t) * st];
    }
    var next = {}, segs = [];
    function seg(a, b) { segs.push([a, b]); (next[a] = next[a] || []).push(b); (next[b] = next[b] || []).push(a); }
    for (var j = -1; j < ny; j++) for (var i = -1; i < nx; i++) {
      var tl = val(i, j) >= level, tr = val(i + 1, j) >= level, br = val(i + 1, j + 1) >= level, bl = val(i, j + 1) >= level;
      var k = (tl ? 8 : 0) | (tr ? 4 : 0) | (br ? 2 : 0) | (bl ? 1 : 0); if (k === 0 || k === 15) continue;
      var T = 'h,' + i + ',' + j, R = 'v,' + (i + 1) + ',' + j, B = 'h,' + i + ',' + (j + 1), L = 'v,' + i + ',' + j;
      switch (k) {
        case 1: case 14: seg(L, B); break;
        case 2: case 13: seg(B, R); break;
        case 3: case 12: seg(L, R); break;
        case 4: case 11: seg(T, R); break;
        case 6: case 9: seg(T, B); break;
        case 7: case 8: seg(L, T); break;
        case 5: case 10: {
          var mid = (val(i, j) + val(i + 1, j) + val(i + 1, j + 1) + val(i, j + 1)) / 4 >= level;
          if ((k === 5) === mid) { seg(L, T); seg(B, R); } else { seg(L, B); seg(T, R); }
          break;
        }
      }
    }
    var seen = {};
    Object.keys(next).forEach(function (s) {
      if (seen[s]) return;
      var ring = [], cur = s, prev = null, guard = 0;
      while (cur && !seen[cur] && guard++ < 1e6) {
        seen[cur] = 1; ring.push(pt(cur));
        var n = next[cur], nn = n[0] !== prev ? n[0] : n[1]; if (n.length < 2 && n[0] === prev) nn = null;
        prev = cur; cur = nn;
      }
      if (ring.length < 3) return;
      // round it once (Chaikin) and draw it
      var r2 = [];
      for (var q = 0; q < ring.length; q++) { var A = ring[q], Bp = ring[(q + 1) % ring.length]; r2.push([A[0] * 0.75 + Bp[0] * 0.25, A[1] * 0.75 + Bp[1] * 0.25], [A[0] * 0.25 + Bp[0] * 0.75, A[1] * 0.25 + Bp[1] * 0.75]); }
      path.moveTo(r2[0][0], r2[0][1]); for (var w = 1; w < r2.length; w++) path.lineTo(r2[w][0], r2[w][1]); path.closePath();
    });
    return path;
  }
  window.TIABlobs = blob;
})();

/* At the end of a text: passages elsewhere in the archive that sit closest to this one in the galaxy (same subjects, other writers).
   Loads the galaxy's positions only when the reader gets near the end. */
(function () {
  'use strict';
  var box = document.getElementById('rd-gx'), end = document.querySelector('.rd-end');
  if (!box || !end || !('IntersectionObserver' in window)) return;
  var path = location.pathname.replace(/index\.html$/, '');
  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  var io = new IntersectionObserver(function (es) { if (es.some(function (e) { return e.isIntersecting; })) { io.disconnect(); go(); } }, { rootMargin: '1200px 0px' });
  io.observe(end);
  function go() {
    Promise.all([fetch('/assets/galaxy/meta.json').then(function (r) { return r.json(); }), fetch('/assets/galaxy/points.bin').then(function (r) { return r.arrayBuffer(); })]).then(function (res) {
      var M = res[0], dv = new DataView(res[1]), N = M.n, me = -1;
      M.texts.forEach(function (t, k) { if (t[2] === path) me = k; });
      if (me < 0) return;
      var X = new Float32Array(N), Y = new Float32Array(N), Z = new Float32Array(N), T = new Uint16Array(N), P = new Uint16Array(N), mine = [];
      for (var i = 0; i < N; i++) { var o = i * 11; X[i] = dv.getInt16(o, true); Y[i] = dv.getInt16(o + 2, true); Z[i] = dv.getInt16(o + 4, true); T[i] = dv.getUint16(o + 6, true); P[i] = dv.getUint16(o + 8, true); if (T[i] === me) mine.push(i); }
      if (!mine.length) return;
      // for each of this text's paragraphs, its nearest paragraph from another writer; then rank texts by how often they come up
      var me_by = M.texts[me][1], score = {}, best = {};
      mine.forEach(function (a) {
        var bi = -1, bd = Infinity;
        for (var j = 0; j < N; j++) { if (T[j] === me || M.texts[T[j]][1] === me_by) continue; var dx = X[j] - X[a], dy = Y[j] - Y[a], dz = Z[j] - Z[a], d = dx * dx + dy * dy + dz * dz; if (d < bd) { bd = d; bi = j; } }
        if (bi < 0) return; var t = T[bi]; score[t] = (score[t] || 0) + 1;
        if (!best[t] || bd < best[t][0]) best[t] = [bd, a, bi];
      });
      var top = Object.keys(score).sort(function (a, b) { return score[b] - score[a]; }).slice(0, 4);
      if (!top.length) return;
      box.innerHTML = '<p class="lb">Near this text in the galaxy</p><p class="rd-gx-n">Passages by other writers on the same subjects, found by the <a href="/archive/galaxy/#' + path + '">galaxy</a>.</p><ul>' + top.map(function (k) {
        var t = M.texts[k], b = best[k];
        return '<li style="--c:' + t[3] + '"><a href="' + esc(t[2]) + '#p' + P[b[2]] + '"><b>' + esc(t[1]) + '</b> ' + esc(t[0]) + '</a><small>closest to <a href="#p' + P[b[1]] + '">this passage</a> in the text you just read</small></li>';
      }).join('') + '</ul>';
      box.hidden = false;
    }).catch(function () {});
  }
})();

/* Labour-time pricer: price ÷ value added per hour worked (ILOSTAT, 2021 PPP dollars) = hours of average work. */
(function () {
  'use strict';
  var f = document.getElementById('lt-f'), out = document.getElementById('lt-out'), el = document.getElementById('lt-data'); if (!f || !el) return;
  var D = JSON.parse(el.textContent), C = D.c;
  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  function hrs(h) {
    if (h < 1) return Math.round(h * 60) + ' min';
    if (h < 100) { var m = Math.round(h * 60); return Math.floor(m / 60) + ' h' + (m % 60 ? ' ' + String(m % 60).padStart(2, '0') + ' min' : ''); }
    var days = h / 8; return Math.round(h).toLocaleString() + ' h (' + (days < 400 ? Math.round(days) + ' working days' : (days / 230).toFixed(1) + ' working years') + ')';
  }
  function calc() {
    var price = parseFloat(document.getElementById('lt-p').value) || 0, me = +document.getElementById('lt-c').value;
    if (price <= 0) { out.innerHTML = '<p class="tl2-big">Type a price.</p>'; return; }
    var p21 = price / D.cpi, mine = C[me], h = p21 / mine[1];
    var max = p21 / C[C.length - 1][1];
    var hi = C[0], lo = C[C.length - 1];
    out.innerHTML = '<p class="tl2-big">' + esc(price.toLocaleString()) + ' dollars is about <b>' + hrs(h) + '</b> of average work in ' + esc(mine[0]) + '.</p>' +
      '<div class="tl2-stats"><div><b>' + hrs(p21 / hi[1]) + '</b><small>in ' + esc(hi[0]) + '</small></div><div><b>' + hrs(p21 / lo[1]) + '</b><small>in ' + esc(lo[0]) + '</small></div>' +
      '<div><b>' + (hi[1] / lo[1]).toFixed(1) + '×</b><small>more hours for the same sum, ' + esc(lo[0]) + ' against ' + esc(hi[0]) + '</small></div><div><b>' + mine[1].toFixed(1) + '</b><small>dollars an average hour adds in ' + esc(mine[0]) + ' (2021 PPP)</small></div></div>' +
      '<ul class="tl2-bars">' + C.map(function (c, i) { var x = p21 / c[1]; return '<li' + (i === me ? ' class="me"' : '') + '><span>' + esc(c[0]) + '</span><i style="width:' + Math.max(0.5, x / max * 100).toFixed(1) + '%"></i><em>' + (x < 100 ? x.toFixed(1) : Math.round(x).toLocaleString()) + ' h</em></li>'; }).join('') + '</ul>';
  }
  f.addEventListener('input', calc); f.addEventListener('change', calc);
  Array.prototype.forEach.call(document.querySelectorAll('[data-p]'), function (b) { b.addEventListener('click', function () { document.getElementById('lt-p').value = b.getAttribute('data-p'); calc(); }); });
  calc();
})();

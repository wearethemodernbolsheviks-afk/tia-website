/* Influence map: one writer in the middle, the people before them on the left and after them on the right, with each link explained. */
(function () {
  'use strict';
  var el = document.getElementById('nw-data'); if (!el) return;
  var D = JSON.parse(el.textContent), pick = document.getElementById('nw-pick'), ego = document.getElementById('nw-ego');
  var by = {}; D.nodes.forEach(function (n) { by[n.id] = n; });
  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  function yr(y) { return y < 0 ? -y + ' BC' : String(y); }
  var BACK = { influence: 'Shaped by', partner: 'Worked with', polemic: 'Written against by', debate: 'Debated', break: 'Broke with' };
  var linked = {}; D.links.forEach(function (l) { linked[l.f] = 1; linked[l.t] = 1; });

  // the picker: every writer, grouped by current
  var rows = D.lanes.map(function (name, i) {
    var ns = D.nodes.filter(function (n) { return n.ln === i && linked[n.id]; }).sort(function (a, b) { return a.y - b.y; });
    if (!ns.length) return '';
    return '<div class="row"><span class="ln">' + esc(name) + '</span><div class="ch">' + ns.map(function (n) { return '<button type="button" data-id="' + n.id + '" style="--c: ' + n.c + '">' + esc(n.n) + '</button>'; }).join('') + '</div></div>';
  });
  pick.innerHTML = rows.join('');

  var cur = null;
  function show(id) {
    var n = by[id]; if (!n) return; cur = id;
    Array.prototype.forEach.call(pick.querySelectorAll('button'), function (b) { b.setAttribute('aria-pressed', b.getAttribute('data-id') === id ? 'true' : 'false'); });
    var left = [], right = [];
    D.links.forEach(function (l) {
      if (l.f !== id && l.t !== id) return;
      var o = by[l.f === id ? l.t : l.f], verb = l.f === id ? D.names[l.k] : BACK[l.k];
      var w = l.w ? (l.h ? ' <a href="' + esc(l.h) + '"' + (/^https?:/.test(l.h) ? ' target="_blank" rel="noopener"' : '') + '>' + esc(l.w) + (/^https?:/.test(l.h) ? ' ↗' : ' →') + '</a>' : ' <i>' + esc(l.w) + '</i>') : '';
      var card = { y: o.y, k: l.k, html: '<div class="nw-card" style="--k: ' + D.colours[l.k] + '"><b>' + esc(verb) + '</b><button type="button" data-id="' + o.id + '">' + esc(o.n) + '</button><p>' + esc(l.n) + w + '</p></div>' };
      (o.y < n.y || (o.y === n.y && o.id < n.id) ? left : right).push(card);
    });
    left.sort(function (a, b) { return a.y - b.y; }); right.sort(function (a, b) { return a.y - b.y; });
    ego.innerHTML = '<svg class="lines" aria-hidden="true"></svg>' +
      '<div class="nw-col nw-l"><h3>Before ' + esc(n.n.split(' ').pop()) + '</h3>' + (left.map(function (c) { return c.html; }).join('') || '<p class="nw-none">No one earlier on this map.</p>') + '</div>' +
      '<div class="nw-mid" style="--c: ' + n.c + '"><small>born ' + yr(n.y) + '</small><h2>' + esc(n.n) + '</h2><a href="' + esc(n.u) + '">Open the file →</a></div>' +
      '<div class="nw-col nw-r"><h3>After ' + esc(n.n.split(' ').pop()) + '</h3>' + (right.map(function (c) { return c.html; }).join('') || '<p class="nw-none">No one later on this map.</p>') + '</div>';
    lines();
    if (new URLSearchParams(location.search).get('w') !== id) history.replaceState(null, '', '?w=' + id);
  }
  function lines() {
    var svg = ego.querySelector('svg.lines'), mid = ego.querySelector('.nw-mid'); if (!svg || !mid || getComputedStyle(svg).display === 'none') return;
    var R = ego.getBoundingClientRect(), m = mid.getBoundingClientRect(), d = '';
    var paths = '';
    Array.prototype.forEach.call(ego.querySelectorAll('.nw-card'), function (c) {
      var r = c.getBoundingClientRect(), isL = r.right <= m.left + 1;
      var x1 = (isL ? r.right : r.left) - R.left, y1 = r.top + r.height / 2 - R.top, x2 = (isL ? m.left : m.right) - R.left, y2 = m.top + m.height / 2 - R.top, cx = (x1 + x2) / 2;
      var col = getComputedStyle(c).getPropertyValue('--k').trim();
      paths += '<path d="M' + x1 + ' ' + y1 + 'C' + cx + ' ' + y1 + ' ' + cx + ' ' + y2 + ' ' + x2 + ' ' + y2 + '" stroke="' + col + '" stroke-width="1.5" fill="none" opacity="0.7"/>';
    });
    svg.innerHTML = paths;
  }
  document.addEventListener('click', function (e) { var b = e.target.closest('[data-id]'); if (b && (pick.contains(b) || ego.contains(b))) { show(b.getAttribute('data-id')); if (ego.contains(b)) ego.scrollIntoView({ behavior: 'smooth', block: 'start' }); } });
  addEventListener('resize', function () { if (cur) lines(); });
  var start = new URLSearchParams(location.search).get('w');
  show(by[start] ? start : 'marx');
})();

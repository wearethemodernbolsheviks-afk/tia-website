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

/* The web: a force-directed layout of every writer and link. Hover lights a writer's links; clicking opens them below. */
(function () {
  'use strict';
  var el = document.getElementById('nw-data'), box = document.getElementById('nw-web'), svg = document.getElementById('nw-svg'); if (!el || !box) return;
  var D = JSON.parse(el.textContent), NS = 'http://www.w3.org/2000/svg';
  var linked = {}; D.links.forEach(function (l) { linked[l.f] = (linked[l.f] || 0) + 1; linked[l.t] = (linked[l.t] || 0) + 1; });
  var nodes = D.nodes.filter(function (n) { return linked[n.id]; }).map(function (n, i) {
    var a = i * 2.4; return { id: n.id, n: n.n, c: n.c, y0: n.y, deg: linked[n.id], x: Math.cos(a) * (150 + i * 4), y: Math.sin(a) * (150 + i * 4), vx: 0, vy: 0 };
  });
  var by = {}; nodes.forEach(function (n) { by[n.id] = n; });
  var links = D.links.filter(function (l) { return by[l.f] && by[l.t]; });
  var yrs = nodes.map(function (n) { return Math.max(1600, n.y0); }), ymin = Math.min.apply(null, yrs), ymax = Math.max.apply(null, yrs);
  // simulate: repulsion, springs on links, a gentle pull left-to-right by date so the web reads from old to new
  for (var it = 0; it < 420; it++) {
    var alpha = 1 - it / 420;
    for (var i = 0; i < nodes.length; i++) for (var j = i + 1; j < nodes.length; j++) {
      var a = nodes[i], b = nodes[j], dx = b.x - a.x, dy = b.y - a.y, d2 = dx * dx + dy * dy + 0.01, f = 5200 / d2, d = Math.sqrt(d2);
      a.vx -= dx / d * f; a.vy -= dy / d * f; b.vx += dx / d * f; b.vy += dy / d * f;
    }
    links.forEach(function (l) { var a = by[l.f], b = by[l.t], dx = b.x - a.x, dy = b.y - a.y, d = Math.sqrt(dx * dx + dy * dy) || 1, f = (d - 95) * 0.035; a.vx += dx / d * f; a.vy += dy / d * f; b.vx -= dx / d * f; b.vy -= dy / d * f; });
    nodes.forEach(function (n) {
      var tx = ((Math.max(1600, n.y0) - ymin) / (ymax - ymin || 1) - 0.5) * 900; if (n.y0 < 1600) tx = -560;
      n.vx += (tx - n.x) * 0.012; n.vy += -n.y * 0.006;
      n.x += n.vx * 0.5 * alpha; n.y += n.vy * 0.5 * alpha; n.vx *= 0.6; n.vy *= 0.6;
    });
  }
  // draw
  var g = document.createElementNS(NS, 'g'); svg.appendChild(g);
  var eg = document.createElementNS(NS, 'g'); g.appendChild(eg);
  var edges = links.map(function (l) {
    var p = document.createElementNS(NS, 'path'); p.setAttribute('class', 'e k-' + l.k); p.setAttribute('stroke', D.colours[l.k]); eg.appendChild(p); return { l: l, p: p };
  });
  var nels = nodes.map(function (n) {
    var gg = document.createElementNS(NS, 'g'); gg.setAttribute('class', 'n'); gg.setAttribute('tabindex', '0'); gg.setAttribute('role', 'button'); gg.setAttribute('aria-label', n.n);
    var r = 5 + Math.min(9, n.deg * 0.9);
    gg.innerHTML = '<circle r="' + r + '" fill="' + n.c + '"/><text y="' + (r + 13) + '"></text>';
    gg.querySelector('text').textContent = n.n.length > 16 ? n.n.split(' ').pop() : n.n;
    g.appendChild(gg); n.el = gg; return gg;
  });
  function place() {
    edges.forEach(function (e) { var a = by[e.l.f], b = by[e.l.t], mx = (a.x + b.x) / 2 - (b.y - a.y) * 0.12, my = (a.y + b.y) / 2 + (b.x - a.x) * 0.12; e.p.setAttribute('d', 'M' + a.x + ' ' + a.y + 'Q' + mx + ' ' + my + ' ' + b.x + ' ' + b.y); });
    nodes.forEach(function (n) { n.el.setAttribute('transform', 'translate(' + n.x + ' ' + n.y + ')'); });
  }
  place();
  // view: fit, pan, zoom
  var view = { x: 0, y: 0, k: 1 };
  function fit() {
    var xs = nodes.map(function (n) { return n.x; }), ys = nodes.map(function (n) { return n.y; }), w = box.clientWidth, h = box.clientHeight;
    var x0 = Math.min.apply(null, xs) - 60, x1 = Math.max.apply(null, xs) + 60, y0 = Math.min.apply(null, ys) - 40, y1 = Math.max.apply(null, ys) + 50;
    view.k = Math.min(w / (x1 - x0), h / (y1 - y0)); view.x = w / 2 - (x0 + x1) / 2 * view.k; view.y = h / 2 - (y0 + y1) / 2 * view.k; apply();
  }
  function apply() { g.setAttribute('transform', 'translate(' + view.x + ' ' + view.y + ') scale(' + view.k + ')'); }
  fit(); addEventListener('resize', fit);
  box.addEventListener('wheel', function (e) {
    e.preventDefault(); var r = box.getBoundingClientRect(), mx = e.clientX - r.left, my = e.clientY - r.top, s = Math.exp(-e.deltaY * 0.0015), k = Math.max(0.3, Math.min(4, view.k * s));
    view.x = mx - (mx - view.x) * k / view.k; view.y = my - (my - view.y) * k / view.k; view.k = k; apply();
  }, { passive: false });
  var pts = {}, drag = null, moved = false;
  box.addEventListener('pointerdown', function (e) { pts[e.pointerId] = [e.clientX, e.clientY]; box.setPointerCapture(e.pointerId); moved = false; drag = { x: e.clientX, y: e.clientY, vx: view.x, vy: view.y }; });
  box.addEventListener('pointermove', function (e) {
    if (!pts[e.pointerId]) return;
    var ids = Object.keys(pts);
    if (ids.length === 2) {
      var o = pts[ids[0]], q = pts[ids[1]], d0 = Math.hypot(o[0] - q[0], o[1] - q[1]);
      pts[e.pointerId] = [e.clientX, e.clientY]; o = pts[ids[0]]; q = pts[ids[1]];
      var d1 = Math.hypot(o[0] - q[0], o[1] - q[1]), r = box.getBoundingClientRect(), mx = (o[0] + q[0]) / 2 - r.left, my = (o[1] + q[1]) / 2 - r.top, k = Math.max(0.3, Math.min(4, view.k * d1 / (d0 || 1)));
      view.x = mx - (mx - view.x) * k / view.k; view.y = my - (my - view.y) * k / view.k; view.k = k; apply(); moved = true; return;
    }
    pts[e.pointerId] = [e.clientX, e.clientY];
    if (drag) { var dx = e.clientX - drag.x, dy = e.clientY - drag.y; if (Math.abs(dx) + Math.abs(dy) > 4) moved = true; view.x = drag.vx + dx; view.y = drag.vy + dy; apply(); }
  });
  function up(e) { delete pts[e.pointerId]; drag = null; }
  box.addEventListener('pointerup', function (e) {
    up(e); if (moved) return;
    var t = document.elementFromPoint(e.clientX, e.clientY), n = t && t.closest && t.closest('.n');
    if (n) choose(nodes[nels.indexOf(n)].id);
  });
  box.addEventListener('pointercancel', up);
  // hover
  function hl(id) {
    box.classList.toggle('hov', !!id);
    var on = {}; if (id) on[id] = 1;
    edges.forEach(function (e) { var x = id && (e.l.f === id || e.l.t === id); e.p.classList.toggle('on', !!x); if (x) { on[e.l.f] = 1; on[e.l.t] = 1; } });
    nodes.forEach(function (n) { n.el.classList.toggle('on', !!on[n.id]); });
  }
  nels.forEach(function (el, i) {
    el.addEventListener('pointerenter', function () { hl(nodes[i].id); });
    el.addEventListener('pointerleave', function () { hl(null); });
    el.addEventListener('focus', function () { hl(nodes[i].id); });
    el.addEventListener('keydown', function (e) { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); choose(nodes[i].id); } });
  });
  function choose(id) {
    var b = document.querySelector('#nw-pick [data-id="' + id + '"]'); if (b) b.click();
    document.getElementById('nw-ego').scrollIntoView({ behavior: 'smooth', block: 'start' });
  }
  // mark the selected writer in the web
  new MutationObserver(function () {
    var s = document.querySelector('#nw-pick [aria-pressed="true"]'), id = s && s.getAttribute('data-id');
    nodes.forEach(function (n) { n.el.classList.toggle('sel', n.id === id); });
  }).observe(document.getElementById('nw-pick'), { subtree: true, attributes: true, attributeFilter: ['aria-pressed'] });
})();

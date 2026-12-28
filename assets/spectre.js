/* Spectre: an investigation board over everything the site knows. Search, open a dossier, expand the graph,
   pin things to a board, find the chain that connects two of them, see them on a timeline and a map, and pull up the
   passages in the archive closest in meaning. Data: assets/spectre/graph.json (tools/spectre.py) plus any layers named
   in data-layers (the map of capital, the chokepoints), and the galaxy's vectors for the passages.
   Everything runs in this browser; the board is kept in this browser only. */
(function () {
  'use strict';
  var $ = function (id) { return document.getElementById(id); };
  var root = $('sp-app'); if (!root) return;
  function esc(s) { return String(s == null ? '' : s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  function plural(w) { return /y$/.test(w) && !/[aeiou]y$/.test(w) ? w.slice(0, -1) + 'ies' : /(s|sh|ch|x)$/.test(w) ? w + 'es' : /^Director or/.test(w) ? 'Directors and executives' : /^Owner or/.test(w) ? 'Owners and funds' : (w === 'Person' ? 'People' : w + 's'); }
  function yr(n) { if (n.y == null) return ''; var a = n.y < 0 ? -n.y + ' BC' : n.y; return n.y2 && n.y2 !== n.y ? a + '–' + n.y2 : '' + a; }
  var store = { get: function (k, d) { try { return JSON.parse(localStorage.getItem(k)) || d; } catch (e) { return d; } }, set: function (k, v) { try { localStorage.setItem(k, JSON.stringify(v)); } catch (e) {} } };

  var G, N = {}, ADJ = {}, T, REL, ws = {}, sel = null, board = store.get('spectre-board', []), filt = {};
  var EC = { wrote: '#8A7B75', influence: '#F2C14E', partner: '#34CFB0', polemic: '#FF2A2A', debate: '#4DA3FF', break: '#B48CFF', at: '#3E6FA8', born: '#3E6FA8', founded: '#3E6FA8', site: '#3E6FA8',
    within: '#6B4FA8', read: '#FF4FA3', involves: '#E05A7A', names: '#5A5450', naming: '#C9A44E', uses: '#5E8F48', director: '#4DA3FF', owner: '#FF9F43', ceo: '#FF2A2A', chair: '#FF2A2A', parent: '#FF9F43',
    sector: '#5A5450', hq: '#3E6FA8', feeds: '#FF6B3D', led: '#34CFB0', struck: '#FF2A2A' };

  Promise.all([fetch('/assets/spectre/graph.json').then(function (r) { return r.json(); })].concat(
    (root.getAttribute('data-layers') || '').split(' ').filter(Boolean).map(function (u) { return fetch(u).then(function (r) { return r.ok ? r.json() : null; }).catch(function () { return null; }); })
  )).then(function (res) {
    G = res[0]; T = G.types; REL = G.rel;
    res.slice(1).forEach(function (L) { if (!L) return; Object.assign(T, L.types || {}); Object.assign(REL, L.rel || {}); G.nodes = G.nodes.concat(L.nodes); G.edges = G.edges.concat(L.edges); });
    G.nodes.forEach(function (n) { N[n.i] = n; ADJ[n.i] = []; });
    G.edges.forEach(function (e) { if (!N[e[0]] || !N[e[1]]) return; ADJ[e[0]].push([e[1], e[2], e[3], 1, e[4]]); ADJ[e[1]].push([e[0], e[2], e[3], -1, e[4]]); });
    $('sp-count').textContent = G.nodes.length.toLocaleString() + ' entities · ' + G.edges.length.toLocaleString() + ' links';
    Object.keys(T).forEach(function (t) { filt[t] = true; });
    $('sp-types').innerHTML = Object.keys(T).filter(function (t) { return G.nodes.some(function (n) { return n.t === t; }); }).map(function (t) { return '<button type="button" data-t="' + t + '" aria-pressed="true" style="--c:' + T[t][1] + '"><i style="background:' + T[t][1] + '"></i>' + esc(plural(T[t][0])) + '</button>'; }).join('');
    drawBoard();
    var start = new URLSearchParams(location.hash.slice(1)).get('e');
    open(N[start] ? start : (root.getAttribute('data-start') || 'marx'), true);
  });

  /* ------------------------------------------------------------ search */
  var q = $('sp-q'), res = $('sp-res');
  function score(n, s) { var a = n.n.toLowerCase(); if (a === s) return n.t === 'work' ? 85 : 100; if (a.slice(-s.length - 1) === ' ' + s) return 92; if (a.indexOf(s) === 0) return 80; if (a.indexOf(' ' + s) >= 0) return 60; if (a.indexOf(s) >= 0) return 40; if ((n.d || '').toLowerCase().indexOf(s) >= 0) return 10; return 0; }
  q.addEventListener('input', function () {
    var s = q.value.trim().toLowerCase(); if (s.length < 2) { res.hidden = true; return; }
    var hits = G.nodes.filter(function (n) { return filt[n.t]; }).map(function (n) { var sc = score(n, s); return [sc ? sc + Math.min(10, ADJ[n.i].length / 3) : 0, n]; }).filter(function (x) { return x[0] >= 10; }).sort(function (a, b) { return b[0] - a[0]; }).slice(0, 12);
    res.innerHTML = hits.length ? hits.map(function (x) { var n = x[1]; return '<li><button type="button" data-open="' + esc(n.i) + '"><i style="background:' + T[n.t][1] + '"></i><b>' + esc(n.n) + '</b><small>' + esc(T[n.t][0]) + (yr(n) ? ' · ' + yr(n) : '') + ' · ' + ADJ[n.i].length + ' links</small></button></li>'; }).join('') : '<li class="none">Nothing found.</li>';
    res.hidden = false;
  });
  q.addEventListener('keydown', function (e) { if (e.key === 'Enter') { var b = res.querySelector('[data-open]'); if (b) b.click(); } if (e.key === 'Escape') res.hidden = true; });
  $('sp-types').addEventListener('click', function (e) { var b = e.target.closest('[data-t]'); if (!b) return; var t = b.getAttribute('data-t'); filt[t] = !filt[t]; b.setAttribute('aria-pressed', filt[t]); q.dispatchEvent(new Event('input')); });
  document.addEventListener('click', function (e) {
    if (!e.target.closest('.sp-search')) res.hidden = true;
    var b = e.target.closest('[data-open]');
    if (b && (root.contains(b) || b.closest('.sp-search, .sp-bw, #sp-tl, .cp-two'))) { e.preventDefault(); res.hidden = true; q.value = ''; open(b.getAttribute('data-open')); if (b.closest('.sp-search, .cp-two')) root.scrollIntoView({ block: 'nearest' }); }
  });

  /* ------------------------------------------------------------ the workspace graph */
  var cv = $('sp-cv'), g = cv.getContext('2d'), W = 0, H = 0, dpr = 1, cam = { x: 0, y: 0, k: 1 }, path = null, spawn = 0;
  function fit() { var r = cv.parentNode.getBoundingClientRect(); dpr = Math.min(2, devicePixelRatio || 1); W = r.width; H = r.height; cv.width = W * dpr; cv.height = H * dpr; cv.style.width = W + 'px'; cv.style.height = H + 'px'; }
  addEventListener('resize', function () { fit(); kick(); mapDraw(); }); fit();
  function rank(id) { return ADJ[id].length; }
  // golden-angle spiral, so no two nodes start on top of each other
  function addNode(id, near) { if (ws[id]) return ws[id]; var a = (spawn++) * 2.39996, r = 50 + (spawn % 7) * 12, p = near && ws[near] ? ws[near] : { x: 0, y: 0 }; ws[id] = { id: id, x: p.x + Math.cos(a) * r, y: p.y + Math.sin(a) * r, vx: 0, vy: 0 }; return ws[id]; }
  function expand(id, max) {
    addNode(id);
    var seen = {}, nb = ADJ[id].slice().sort(function (a, b) { return (b[4] || 0) - (a[4] || 0) || rank(b[0]) - rank(a[0]); })
      .filter(function (x) { if (!filt[N[x[0]].t] || seen[x[0]]) return false; seen[x[0]] = 1; return true; });
    nb.slice(0, max || 24).forEach(function (x) { addNode(x[0], id); });
    kick();
  }
  function open(id, fresh) {
    if (!N[id]) return;
    if (fresh || Object.keys(ws).length > 140) { ws = {}; cam = { x: 0, y: 0, k: 1 }; }
    sel = id; path = null; expand(id, 24);
    try { history.replaceState(null, '', '#e=' + encodeURIComponent(id)); } catch (e) {}
    dossier(id); timeline(); mapDraw();
  }
  var alpha = 0, raf = 0;
  function kick() { alpha = 1; if (!raf) raf = requestAnimationFrame(tick); }
  function tick() {
    raf = 0; var ids = Object.keys(ws), L = ids.length, i, j;
    for (i = 0; i < L; i++) { var a = ws[ids[i]]; for (j = i + 1; j < L; j++) {
      var b = ws[ids[j]], dx = b.x - a.x || 0.1, dy = b.y - a.y || 0.1, d2 = Math.max(dx * dx + dy * dy, 400), f = 2600 / d2;   // no closer than 20 px for the force
      if (d2 > 160000) continue; var d = Math.sqrt(d2); a.vx -= f * dx / d; a.vy -= f * dy / d; b.vx += f * dx / d; b.vy += f * dy / d; } }
    links().forEach(function (e) { var a = ws[e[0]], b = ws[e[1]], dx = b.x - a.x, dy = b.y - a.y, d = Math.sqrt(dx * dx + dy * dy) || 1, f = (d - 90) * 0.02; a.vx += f * dx / d; a.vy += f * dy / d; b.vx -= f * dx / d; b.vy -= f * dy / d; });
    ids.forEach(function (id) { var n = ws[id]; n.vx -= n.x * 0.006; n.vy -= n.y * 0.006; if (n.drag || n.pin) { n.vx = n.vy = 0; return; } var sp = Math.hypot(n.vx, n.vy); if (sp > 24) { n.vx *= 24 / sp; n.vy *= 24 / sp; } n.x += n.vx * alpha; n.y += n.vy * alpha; n.vx *= 0.6; n.vy *= 0.6; });
    if (sel && ws[sel] && !ws[sel].drag) { ws[sel].x *= 0.9; ws[sel].y *= 0.9; }
    alpha *= 0.97; draw();
    if (alpha > 0.02) raf = requestAnimationFrame(tick);
  }
  function links() {
    var out = [], seen = {};
    Object.keys(ws).forEach(function (id) { ADJ[id].forEach(function (x) { if (!ws[x[0]]) return; var k = id < x[0] ? id + '|' + x[0] : x[0] + '|' + id; if (seen[k]) return; seen[k] = 1; out.push(x[3] > 0 ? [id, x[0], x[1], x[2]] : [x[0], id, x[1], x[2]]); }); });
    return out;
  }
  var hover = null;
  function scr(n) { return [W / 2 + cam.x + n.x * cam.k, H / 2 + cam.y + n.y * cam.k]; }
  function draw() {
    g.setTransform(dpr, 0, 0, dpr, 0, 0); g.fillStyle = '#06070A'; g.fillRect(0, 0, W, H);
    g.strokeStyle = 'rgba(255,255,255,.035)'; g.lineWidth = 1;
    for (var gx = (cam.x % 40 + 40) % 40; gx < W; gx += 40) { g.beginPath(); g.moveTo(gx, 0); g.lineTo(gx, H); g.stroke(); }
    for (var gy = (cam.y % 40 + 40) % 40; gy < H; gy += 40) { g.beginPath(); g.moveTo(0, gy); g.lineTo(W, gy); g.stroke(); }
    var L = links(), onPath = {};
    if (path) for (var i = 0; i + 1 < path.length; i++) onPath[path[i] + '|' + path[i + 1]] = onPath[path[i + 1] + '|' + path[i]] = 1;
    L.forEach(function (e) {
      var a = scr(ws[e[0]]), b = scr(ws[e[1]]), hot = hover && (e[0] === hover || e[1] === hover) || sel && (e[0] === sel || e[1] === sel), p = onPath[e[0] + '|' + e[1]];
      g.strokeStyle = p ? '#FFFFFF' : EC[e[2]] || '#444'; g.globalAlpha = p ? 1 : hot ? 0.9 : 0.28; g.lineWidth = p ? 3 : hot ? 1.6 : 1;
      g.beginPath(); g.moveTo(a[0], a[1]); g.lineTo(b[0], b[1]); g.stroke();
      if ((hot || p) && cam.k > 0.6) { g.globalAlpha = 0.85; g.fillStyle = '#A89C95'; g.font = '10px Invariance Text, ui-monospace, monospace'; g.textAlign = 'center'; g.fillText((REL[e[2]] || e[2]).toUpperCase(), (a[0] + b[0]) / 2, (a[1] + b[1]) / 2 - 3); }
    });
    g.globalAlpha = 1;
    Object.keys(ws).forEach(function (id) {
      var n = N[id], p = scr(ws[id]), r = Math.max(4, Math.min(16, 3 + Math.sqrt(rank(id)) * 1.6)) * Math.min(1.4, Math.max(0.7, cam.k)), c = T[n.t][1];
      if (id === sel) { g.strokeStyle = c; g.globalAlpha = 0.35; g.lineWidth = 8; g.beginPath(); g.arc(p[0], p[1], r + 6, 0, 7); g.stroke(); g.globalAlpha = 1; }
      g.fillStyle = c; g.beginPath(); g.arc(p[0], p[1], r, 0, 7); g.fill();
      if (board.indexOf(id) >= 0) { g.strokeStyle = '#FF6B3D'; g.lineWidth = 2; g.beginPath(); g.arc(p[0], p[1], r + 3, 0, 7); g.stroke(); }
      if (id === hover) { g.strokeStyle = '#FFF'; g.lineWidth = 1.5; g.beginPath(); g.arc(p[0], p[1], r + 2, 0, 7); g.stroke(); }
      if (cam.k > 0.55 || id === sel || id === hover) { g.font = (id === sel ? '600 13px ' : '12px ') + '"Source Serif 4", Georgia, serif'; g.textAlign = 'center'; g.fillStyle = id === sel ? '#FFFFFF' : '#CFC6BD'; g.fillText(n.n.length > 34 ? n.n.slice(0, 32) + '…' : n.n, p[0], p[1] + r + 13); }
    });
  }
  // pointer: drag nodes, pan, zoom, click to open, double-click to expand
  var drag = null, down = null, pts = {}, lastClick = { id: null, t: 0 };
  function at(e) { var r = cv.getBoundingClientRect(), x = e.clientX - r.left, y = e.clientY - r.top, best = null, bd = 400; Object.keys(ws).forEach(function (id) { var p = scr(ws[id]), d = (p[0] - x) * (p[0] - x) + (p[1] - y) * (p[1] - y); if (d < bd) { bd = d; best = id; } }); return best; }
  cv.addEventListener('pointerdown', function (e) { pts[e.pointerId] = [e.clientX, e.clientY]; cv.setPointerCapture(e.pointerId); var id = at(e); down = { x: e.clientX, y: e.clientY, id: id, cx: cam.x, cy: cam.y }; if (id) { drag = ws[id]; drag.drag = true; } });
  cv.addEventListener('pointermove', function (e) {
    var ids = Object.keys(pts);
    if (pts[e.pointerId] && ids.length === 2) { var o = pts[ids[0]], q2 = pts[ids[1]], d0 = Math.hypot(o[0] - q2[0], o[1] - q2[1]); pts[e.pointerId] = [e.clientX, e.clientY]; o = pts[ids[0]]; q2 = pts[ids[1]]; cam.k = Math.max(0.25, Math.min(3, cam.k * Math.hypot(o[0] - q2[0], o[1] - q2[1]) / (d0 || 1))); draw(); return; }
    if (pts[e.pointerId]) pts[e.pointerId] = [e.clientX, e.clientY];
    if (down && drag) { drag.x += (e.movementX || 0) / cam.k; drag.y += (e.movementY || 0) / cam.k; kick(); return; }
    if (down) { cam.x = down.cx + e.clientX - down.x; cam.y = down.cy + e.clientY - down.y; draw(); return; }
    var h = at(e); if (h !== hover) { hover = h; cv.style.cursor = h ? 'pointer' : 'grab'; draw(); }
  });
  cv.addEventListener('pointerup', function (e) {
    delete pts[e.pointerId];
    if (down && Math.hypot(e.clientX - down.x, e.clientY - down.y) < 5 && down.id) {
      var now = Date.now();
      if (lastClick.id === down.id && now - lastClick.t < 350) { expand(down.id, 30); timeline(); mapDraw(); }
      else { sel = down.id; dossier(sel); draw(); try { history.replaceState(null, '', '#e=' + encodeURIComponent(sel)); } catch (x) {} }
      lastClick = { id: down.id, t: now };
    }
    if (drag) { drag.drag = false; if (down && Math.hypot(e.clientX - down.x, e.clientY - down.y) >= 5) drag.pin = true; }
    drag = null; down = null;
  });
  cv.addEventListener('wheel', function (e) { e.preventDefault(); cam.k = Math.max(0.25, Math.min(3, cam.k * Math.exp(-e.deltaY * 0.0015))); draw(); }, { passive: false });
  cv.addEventListener('pointerleave', function () { hover = null; draw(); });

  /* ------------------------------------------------------------ the dossier */
  var LINK_LABEL = { work: 'Read it', person: 'Open the archive dossier', event: 'See it on the Atlas', party: 'See it on the Atlas', war: 'See it on the Atlas', uprising: 'Open the uprising', state: 'See its borders through time', concept: 'In the glossary', company: 'Its SEC filings', fund: 'On Wikidata', executive: 'On Wikidata', industry: 'In the chokepoint finder', country: 'In the chokepoint finder', strike: 'In the class struggle monitor', union: '' };
  function backLabel(rel) {
    return { wrote: 'Written by', influence: 'Shaped by', partner: 'Worked with', polemic: 'Attacked by', debate: 'Debated with', break: 'Broken with by', at: 'Scene of', born: 'Birthplace of', founded: 'Where these were founded', site: 'Part of', within: 'Inside it', read: 'Recommended for',
      names: 'Named in', uses: 'Used most in', naming: 'Named often by', involves: 'Took part in or appears in', director: 'Directors', owner: 'Owned by', ceo: 'Run by', chair: 'Chaired by', parent: 'Part of', sector: 'Companies in it', hq: 'Headquarters of', feeds: 'Fed by', led: 'Led by', struck: 'Struck by' }[rel] || ('← ' + (REL[rel] || rel));
  }
  function dossier(id) {
    var n = N[id], groups = {};
    ADJ[id].forEach(function (x) { var key = x[1] + (x[3] < 0 ? '<' : '>'); (groups[key] = groups[key] || []).push(x); });
    var order = Object.keys(groups).sort(function (a, b) { return groups[b].length - groups[a].length; });
    var inB = board.indexOf(id) >= 0;
    $('sp-dos').innerHTML = '<p class="sp-t" style="color:' + T[n.t][1] + '">' + esc(T[n.t][0]) + (n.g ? ' · ' + esc(n.g) : '') + '</p><h2>' + esc(n.n) + '</h2>' +
      '<p class="sp-meta">' + [yr(n), n.la != null ? n.la.toFixed(2) + ', ' + n.lo.toFixed(2) : ''].filter(Boolean).map(esc).join(' · ') + (ADJ[id].length ? ' · ' + ADJ[id].length + ' links' : '') + '</p>' +
      (n.d ? '<p class="sp-d">' + esc(n.d) + '</p>' : '') +
      (n.facts ? '<ul class="sp-facts">' + n.facts.map(function (f) { return '<li><span>' + esc(f[0]) + '</span><b>' + esc(f[1]) + '</b></li>'; }).join('') + '</ul>' : '') +
      '<p class="sp-acts">' + (n.u ? '<a class="dk-btn alt" href="' + esc(n.u) + '"' + (/^https?:/.test(n.u) ? ' rel="noopener" target="_blank"' : '') + '>' + esc(LINK_LABEL[n.t] || 'Open') + ' →</a>' : '') +
      '<button type="button" class="dk-btn alt" id="sp-pin">' + (inB ? 'On the board ✓' : 'Pin to board') + '</button><button type="button" class="dk-btn alt" id="sp-more">Pull in more</button></p>' +
      order.map(function (k) {
        var L = groups[k], rel = k.slice(0, -1), back = k.slice(-1) === '<', label = back ? backLabel(rel) : (REL[rel] || rel);
        return '<details' + (L.length <= 8 ? ' open' : '') + '><summary><i style="background:' + (EC[rel] || '#666') + '"></i>' + esc(label) + ' <small>' + L.length + '</small></summary><ul>' +
          L.slice(0, 40).map(function (x) { var m = N[x[0]]; return '<li><button type="button" data-open="' + esc(m.i) + '"><i style="background:' + T[m.t][1] + '"></i>' + esc(m.n) + (yr(m) ? ' <small>' + yr(m) + '</small>' : '') + (x[2] ? '<em>' + esc(x[2]) + '</em>' : '') + '</button></li>'; }).join('') +
          (L.length > 40 ? '<li class="none">and ' + (L.length - 40) + ' more</li>' : '') + '</ul></details>';
      }).join('') +
      '<div class="sp-pass" id="sp-pass"><button type="button" class="sp-x" id="sp-find">Find what the archive says about this</button></div>';
    $('sp-pin').addEventListener('click', function () { var i = board.indexOf(id); if (i >= 0) board.splice(i, 1); else board.unshift(id); store.set('spectre-board', board); dossier(id); drawBoard(); draw(); });
    $('sp-more').addEventListener('click', function () { expand(id, 60); timeline(); mapDraw(); });
    $('sp-find').addEventListener('click', function () { passages(n); });
  }

  /* ------------------------------------------------------------ the board, and the chain between two things */
  function drawBoard() {
    $('sp-bn').textContent = board.length;
    $('sp-board').innerHTML = board.length ? '<ul>' + board.map(function (id) { var n = N[id]; return n ? '<li><label><input type="checkbox" value="' + esc(id) + '" aria-label="Tick ' + esc(n.n) + '"></label><button type="button" data-open="' + esc(id) + '"><i style="background:' + T[n.t][1] + '"></i>' + esc(n.n) + '</button><button type="button" class="sp-x" data-unpin="' + esc(id) + '" aria-label="Unpin">×</button></li>' : ''; }).join('') + '</ul>' +
      '<p class="sp-acts"><button type="button" class="dk-btn alt" id="sp-showb">Lay out the board</button><button type="button" class="dk-btn alt" id="sp-chain">Connect the two ticked</button></p><p class="sp-n" id="sp-chainout"></p>' : '<p class="sp-n">Nothing pinned yet. Pin people, books, events, companies, anything, from their dossiers. The board lives in this browser and nowhere else.</p>';
    document.querySelectorAll('#sp-board [data-unpin]').forEach(function (b) { b.addEventListener('click', function () { board.splice(board.indexOf(b.getAttribute('data-unpin')), 1); store.set('spectre-board', board); drawBoard(); if (sel) dossier(sel); draw(); }); });
    var sb = $('sp-showb'); if (sb) sb.addEventListener('click', function () { ws = {}; board.forEach(function (id) { if (N[id]) addNode(id); }); path = null; kick(); timeline(); mapDraw(); });
    var ch = $('sp-chain'); if (ch) ch.addEventListener('click', function () {
      var t = [].slice.call(document.querySelectorAll('#sp-board input:checked')).map(function (x) { return x.value; });
      if (t.length !== 2) { $('sp-chainout').textContent = 'Tick exactly two things on the board first.'; return; }
      var p = bfs(t[0], t[1]);
      if (!p) { $('sp-chainout').textContent = 'Nothing links these two. Not yet, anyway.'; return; }
      ws = {}; p.forEach(function (id, i) { var n = addNode(id); n.x = (i - (p.length - 1) / 2) * 120; n.y = 0; });
      p.forEach(function (id) { ADJ[id].slice(0, 3).forEach(function (x) { if (!ws[x[0]]) addNode(x[0], id); }); });
      path = p; sel = p[0]; kick(); dossier(sel); timeline(); mapDraw();
      $('sp-chainout').innerHTML = (p.length - 1) + (p.length === 2 ? ' step: ' : ' steps: ') + p.map(function (id) { return esc(N[id].n); }).join(' → ');
    });
  }
  function bfs(a, b) {   // shortest chain, skipping very general hubs so the chain says something
    var prev = {}, Q = [a], seen = {}; seen[a] = 1;
    while (Q.length) {
      var x = Q.shift(); if (x === b) break;
      ADJ[x].forEach(function (y) { var id = y[0]; if (seen[id]) return; if (id !== b && (N[id].t === 'concept' || N[id].t === 'sector')) return; seen[id] = 1; prev[id] = x; Q.push(id); });
    }
    if (!seen[b]) return null;
    var p = [b]; while (p[0] !== a) p.unshift(prev[p[0]]); return p;
  }

  /* ------------------------------------------------------------ timeline and map of the workspace */
  function timeline() {
    var items = Object.keys(ws).map(function (id) { return N[id]; }).filter(function (n) { return n.y != null && n.y > 1500; });
    var el = $('sp-tl'); if (!items.length) { el.innerHTML = '<p class="sp-n">Nothing dated in view.</p>'; return; }
    var y0 = Math.min.apply(null, items.map(function (n) { return n.y; })), y1 = Math.max.apply(null, items.map(function (n) { return n.y2 || n.y; })); if (y1 - y0 < 10) { y0 -= 5; y1 += 5; }
    var w = 1000, h = 90, X = function (y) { return 20 + (y - y0) / (y1 - y0) * (w - 40); }, lanes = {};
    var marks = items.sort(function (a, b) { return a.y - b.y; }).map(function (n) {
      var x = X(n.y), lane = 0; while ((lanes[lane] || -99) > x - 8) lane++; lanes[lane] = x;
      var cy = 18 + (lane % 6) * 11;
      return '<g class="m" data-open="' + esc(n.i) + '"><title>' + esc(n.n + ', ' + yr(n)) + '</title>' + (n.y2 && n.y2 !== n.y ? '<rect x="' + x + '" y="' + (cy - 2) + '" width="' + Math.max(2, X(n.y2) - x) + '" height="4" fill="' + T[n.t][1] + '" opacity=".6"/>' : '') + '<circle cx="' + x.toFixed(1) + '" cy="' + cy + '" r="' + (n.i === sel ? 5 : 3.5) + '" fill="' + T[n.t][1] + '"' + (n.i === sel ? ' stroke="#fff" stroke-width="1.5"' : '') + '/></g>';
    }).join('');
    var ticks = '', step = (y1 - y0) > 200 ? 50 : (y1 - y0) > 80 ? 20 : 10;
    for (var t = Math.ceil(y0 / step) * step; t <= y1; t += step) ticks += '<text x="' + X(t).toFixed(1) + '" y="' + (h - 2) + '" text-anchor="middle">' + t + '</text><line x1="' + X(t).toFixed(1) + '" x2="' + X(t).toFixed(1) + '" y1="8" y2="' + (h - 14) + '"/>';
    el.innerHTML = '<svg viewBox="0 0 ' + w + ' ' + h + '" preserveAspectRatio="none" role="img" aria-label="Timeline of what is in view">' + ticks + marks + '</svg>';
  }
  var land = null;
  fetch('/assets/borders/world-2010.json').then(function (r) { return r.json(); }).then(function (d) { land = d.f; mapDraw(); }).catch(function () {});
  function mapDraw() {
    var c = $('sp-map'); if (!c || !G) return; var r = c.getBoundingClientRect(), d2 = Math.min(2, devicePixelRatio || 1); c.width = r.width * d2; c.height = r.height * d2;
    var m = c.getContext('2d'), w = r.width, h = r.height; m.setTransform(d2, 0, 0, d2, 0, 0); m.fillStyle = '#06070A'; m.fillRect(0, 0, w, h);
    var items = Object.keys(ws).map(function (id) { return N[id]; }).filter(function (n) { return n.la != null; });
    var x0 = -180, x1 = 180, y0 = -60, y1 = 80;
    if (items.length) { var lo = items.map(function (n) { return n.lo; }), la = items.map(function (n) { return n.la; }); x0 = Math.max(-180, Math.min.apply(null, lo) - 12); x1 = Math.min(180, Math.max.apply(null, lo) + 12); y0 = Math.max(-70, Math.min.apply(null, la) - 8); y1 = Math.min(85, Math.max.apply(null, la) + 8); }
    var s = Math.min(w / (x1 - x0), h / (y1 - y0)), ox = (w - (x1 - x0) * s) / 2, oy = (h - (y1 - y0) * s) / 2, P = function (lon, lat) { return [ox + (lon - x0) * s, oy + (y1 - lat) * s]; };
    if (land) { m.fillStyle = '#1C2028'; m.strokeStyle = '#2A2F38'; m.lineWidth = 0.6; land.forEach(function (f) { f.p.forEach(function (poly) { m.beginPath(); poly.forEach(function (ring) { for (var i = 0; i < ring.length; i += 2) { var q = P(ring[i] / 100, ring[i + 1] / 100); if (i) m.lineTo(q[0], q[1]); else m.moveTo(q[0], q[1]); } m.closePath(); }); m.fill('evenodd'); m.stroke(); }); }); }
    links().forEach(function (e) { var a = N[e[0]], b = N[e[1]]; if (a.la == null || b.la == null) return; var p = P(a.lo, a.la), q2 = P(b.lo, b.la); m.strokeStyle = EC[e[2]] || '#555'; m.globalAlpha = 0.5; m.beginPath(); m.moveTo(p[0], p[1]); m.lineTo(q2[0], q2[1]); m.stroke(); m.globalAlpha = 1; });
    items.forEach(function (n) { var p = P(n.lo, n.la); m.fillStyle = T[n.t][1]; m.beginPath(); m.arc(p[0], p[1], n.i === sel ? 5 : 3, 0, 7); m.fill(); if (n.i === sel) { m.strokeStyle = '#fff'; m.stroke(); } });
    if (!items.length) { m.fillStyle = '#6E6660'; m.font = '12px Invariance Text, monospace'; m.fillText('Nothing in view has a place on the map.', 12, 20); }
  }

  /* ------------------------------------------------------------ passages closest in meaning (the galaxy's vectors) */
  var S = null;
  function passages(n) {
    var box = $('sp-pass'); box.innerHTML = '<p class="sp-n">Reading the archive…</p>';
    (S || (S = Promise.all(['meta.json', 'proj.bin', 'vecs.bin', 'points.bin'].map(function (f) { return fetch('/assets/galaxy/' + f).then(function (r) { return f.slice(-4) === 'json' ? r.json() : r.arrayBuffer(); }); })).then(function (b) {
      var M = b[0], idx = {}; M.vocab.forEach(function (w, k) { idx[w] = k; }); return { M: M, proj: new Int8Array(b[1]), vecs: new Int8Array(b[2]), pts: new DataView(b[3]), idx: idx };
    }))).then(function (s) {
      var M = s.M, D = M.dims, v = new Float32Array(D), tf = {}, toks = (n.n + ' ' + n.n + ' ' + (n.d || '')).toLowerCase().match(/[a-z][a-z\-]{2,}/g) || [];
      toks.forEach(function (w) { if (s.idx[w] != null) tf[w] = (tf[w] || 0) + 1; });
      var norm = 0; Object.keys(tf).forEach(function (w) { var wt = (1 + Math.log(tf[w])) * M.idf[s.idx[w]]; tf[w] = wt; norm += wt * wt; }); norm = Math.sqrt(norm) || 1;
      Object.keys(tf).forEach(function (w) { var k = s.idx[w], wt = tf[w] / norm; for (var d = 0; d < D; d++) v[d] += wt * s.proj[k * D + d]; });
      var sc = []; for (var i = 0; i < M.n; i++) { var dot = 0, o = i * D; for (var d = 0; d < D; d++) dot += v[d] * s.vecs[o + d]; sc.push([dot, i]); }
      sc.sort(function (a, b) { return b[0] - a[0]; });
      var seen = {}, top = sc.filter(function (x) { var t = s.pts.getUint16(x[1] * 11 + 6, true); if (seen[t]) return false; seen[t] = 1; return true; }).slice(0, 6);
      box.innerHTML = '<h3>What the archive says</h3><p class="sp-n">The passages closest in meaning to this dossier, found by the galaxy. Some will be on the nose, some sideways.</p><ul>' + top.map(function (x) {
        var t = M.texts[s.pts.getUint16(x[1] * 11 + 6, true)], pid = s.pts.getUint16(x[1] * 11 + 8, true);
        return '<li><a href="' + esc(t[2]) + '#p' + pid + '"><b style="color:' + t[3] + '">' + esc(t[1]) + '</b> ' + esc(t[0]) + '</a></li>';
      }).join('') + '</ul>';
    }).catch(function () { box.innerHTML = '<p class="sp-n">The passages could not be loaded.</p>'; });
  }
  $('sp-reset').addEventListener('click', function () { if (sel) open(sel, true); });
  $('sp-bt').addEventListener('click', function () { var b = $('sp-boardwrap'); b.hidden = !b.hidden; $('sp-bt').setAttribute('aria-expanded', !b.hidden); });
  addEventListener('hashchange', function () { var id = new URLSearchParams(location.hash.slice(1)).get('e'); if (id && id !== sel && N[id]) open(id); });
})();

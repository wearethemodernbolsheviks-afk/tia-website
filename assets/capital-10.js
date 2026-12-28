/* Capital in motion. The engine: 4,320 dots that travel from one arrangement to the next as the page is read. The build joins head.js, one chapter and tail.js (tools/capital/)
   into assets/capital-NN.js. A chapter gives SC, a function for every step, and init(). Words, sums and sources are in tools/capital_NN.py. */
(function () {
  'use strict';
  var root = document.getElementById('wd'), cv = document.getElementById('wd-cv'); if (!root || !cv) return;
  var g = cv.getContext('2d'), key = document.getElementById('wd-key'), still = matchMedia('(prefers-reduced-motion: reduce)').matches, $ = function (s, e) { return (e || document).querySelector(s); }, $$ = function (s, e) { return Array.prototype.slice.call((e || document).querySelectorAll(s)); };
  var N = 4320, X = new Float32Array(N), Y = new Float32Array(N), C = new Float32Array(N * 3), S = new Float32Array(N), TX = new Float32Array(N), TY = new Float32Array(N), TC = new Float32Array(N * 3), TS = new Float32Array(N), K = new Float32Array(N), P = new Float32Array(N);
  var W = 0, H = 0, dpr = 1, img, buf, cur = '', seen = true, last = 0, moving = true, over = null, tick = null, first = true, T0 = 0, small = false;
  var RED = [255, 48, 56], IV = [241, 231, 210], DIM = [74, 71, 64], MID = [140, 132, 116], WHITE = [255, 255, 255], OFF = [4, 6, 7];
  function hash(i) { var x = Math.sin(i * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); }
  for (var i = 0; i < N; i++) { K[i] = 2.6 + 4.2 * hash(i); P[i] = hash(i + 9999); }
  function put(i, x, y, c, s) { TX[i] = x; TY[i] = y; TC[i * 3] = c[0]; TC[i * 3 + 1] = c[1]; TC[i * 3 + 2] = c[2]; TS[i] = s; }
  function jump(i) { X[i] = TX[i]; Y[i] = TY[i]; }                                                    // for dots that flow: no travelling back to the start
  function paint(i, c) { TC[i * 3] = c[0]; TC[i * 3 + 1] = c[1]; TC[i * 3 + 2] = c[2]; }
  function txt(s, x, y, a, c, f) { g.font = (f || (small ? 14 : 16)) + 'px Invariance Text, monospace'; g.textAlign = a || 'center'; g.textBaseline = 'middle'; g.fillStyle = c || '#B9B09E'; g.fillText(s, x, y); }
  function hrs(h) { var f = h % 1, w = Math.floor(h); return (w ? w : f ? '' : '0') + (f === .5 ? '½' : f === .25 ? '¼' : f === .75 ? '¾' : ''); }
  function hhmm(h) { h = (h + 24) % 24; var m = Math.round(h * 60); return ('0' + Math.floor(m / 60) % 24).slice(-2) + ':' + ('0' + m % 60).slice(-2); }

  /* ---------- the ring: 480 lines of 9 dots, three minutes a line, midnight at the top. More than a day goes round again, inside. */
  function geo() { var h = H - (small ? 34 : 44), R = Math.min(W * .5 - (small ? 58 : 78), h * .5 - (small ? 26 : 34)); return { x: W / 2, y: h / 2 + (small ? 2 : 4), R: Math.max(60, R) }; }
  function ring(col, total) {
    var o = geo(), turns = Math.max(1, (total || 24) / 24), cols = turns > 1 ? Math.ceil(total * 20) : 480, tr = Math.min(9, Math.floor(N / cols)), st = Math.min(o.R * .052, o.R * .78 / (turns * tr + 2)) * (turns > 1 ? .8 : 1), gap = tr * st + st * 2.2, s = Math.max(1.3, st * .56);
    for (var i = 0; i < N; i++) { var c = Math.floor(i / tr), t = i % tr; if (c >= cols) { put(i, o.x, o.y, OFF, 0); continue; } var a = (c + .5) / 480 * Math.PI * 2, r = o.R - t * st - (turns > 1 ? (c / 480) * gap : 0); put(i, o.x + Math.sin(a) * r, o.y - Math.cos(a) * r, col((c + .5) / 20, t), s); }
    return { o: o, st: st, tr: tr };
  }
  function marks(names) { return function () { var o = geo(), d = small ? 15 : 20; txt(names[0], o.x, o.y - o.R - d); txt(names[1], o.x + o.R + 12, o.y, 'left'); txt(names[2], o.x, o.y + o.R + d); txt(names[3], o.x - o.R - 12, o.y, 'right'); }; }
  var CLOCK = ['midnight', '6 am', 'noon', '6 pm'], COUNT = ['0', '6 hours', '12', '18'];
  function big(a, b) { var o = geo(); g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillStyle = '#F1E7D2'; g.font = '500 ' + Math.round(o.R * .27) + 'px "Invariance Orbit", Invariance Text, monospace'; g.fillText(a, o.x, o.y - o.R * .03); if (b) txt(b, o.x, o.y + o.R * .2, 'center', '#B9B09E'); }
  function within(h, a, b) { a = (a + 24) % 24; b = (b + 24) % 24; return a <= b ? h >= a && h < b : h >= a || h < b; }

  /* ================ chapter 10, the working day. Three dots for every minute. */
  /* ---------- the line: 5 dots across for every hour, 36 deep */
  var day = 12;
  function line(h) { var u = W * (small ? .9 : .9) / 146, x0 = (W - u * 145) / 2, y0 = H * .46 - u * 18; for (var i = 0; i < N; i++) { var c = Math.floor(i / 36), r = i % 36, hr = (c + .5) / 5; put(i, x0 + (c + Math.floor(c / 5) * 1.05) * u, y0 + r * u, hr < 6 ? IV : hr < h ? RED : DIM, Math.max(1.4, u * .66)); }
    var at = function (hh) { return x0 + (hh * 5 + Math.min(23, hh) * 1.05) * u - u; };
    return function (now) { var h2 = now == null ? h : now, y = y0 + 36 * u + 20, yt = y0 - 20; txt('A', at(0) + 3, yt, 'left', '#F1E7D2', small ? 18 : 24); txt('B', at(6), yt, 'center', '#F1E7D2', small ? 18 : 24); if (h2 > 6.8) txt('C', at(h2), yt, 'center', '#FF5A55', small ? 18 : 24); txt('0', at(0) + 3, y, 'left'); txt('6', at(6), y); txt('12', at(12), y); txt('18', at(18), y); txt('24 h', at(24) + 4, y, 'right'); }; }

  /* ---------- the relays: 36 people, 15 hours from 5.30 to 20.30 in steps of 7½ minutes */
  var OVER = [7, 18, 29], shred = [], pickd = -1, tell = false;
  (function () { for (var r = 0; r < 36; r++) { var need = OVER.indexOf(r) >= 0 ? 104 : 80, on = new Uint8Array(120), runs = [], left = need, q = 0; while (left > 0) { var l = Math.min(left, 4 + Math.floor(hash(r * 31 + q++) * 5) * 4); runs.push(l); left -= l; } var free = 120 - need, gaps = runs.map(function (_, j) { return .15 + hash(r * 77 + j * 5 + 3); }), sum = gaps.reduce(function (a, b) { return a + b; }, 0), p = 0, used = 0; runs.forEach(function (l, j) { var z = Math.min(free - used, Math.round(free * gaps[j] / sum)); used += z; p += z; for (var k = 0; k < l && p < 120; k++) on[p++] = 1; }); var n = on.reduce(function (a, b) { return a + b; }, 0); for (var k = 0; n < need && k < 120; k++) if (!on[k]) { on[k] = 1; n++; } shred.push(on); } })();
  function rows(fn) { var u = W * .92 / 120, x0 = (W - u * 119) / 2, top = small ? 24 : 40, v = (H - top - (small ? 58 : 84)) / 36; for (var i = 0; i < N; i++) { var r = Math.floor(i / 120), c = i % 120; put(i, x0 + c * u, top + (r + .5) * v, fn(r, c), Math.max(1.5, Math.min(u, v) * .72)); }
    return { u: u, x0: x0, top: top, v: v, lab: function () { var y = top + 36 * v + 12; [[4, '6 am'], [52, 'noon'], [100, '6 pm']].forEach(function (z) { txt(z[1], x0 + z[0] * u, y); }); } }; }
  function lunch(c) { return c >= 24 && c < 28 || c >= 60 && c < 68; }

  var who = 'wood', you = { start: 9, end: 17.5, un: 20, way: 60 };
  var SC = {
    dial: function () { ring(function (h) { return within(h, 6, 18) ? RED : DIM; }); var m = marks(CLOCK); tick = function () { return true; }; over = function () { m(); var o = geo(), d = new Date(), h = d.getHours() + d.getMinutes() / 60 + d.getSeconds() / 3600, a = h / 24 * Math.PI * 2; g.strokeStyle = '#FFFFFF'; g.lineWidth = 2; g.beginPath(); g.moveTo(o.x + Math.sin(a) * o.R * .5, o.y - Math.cos(a) * o.R * .5); g.lineTo(o.x + Math.sin(a) * (o.R + 7), o.y - Math.cos(a) * (o.R + 7)); g.stroke(); big(hhmm(h), 'where you are'); }; },
    line: function () { over = line(day); },
    tug: function () { var f = line(12), now = 12; over = function () { f(now); }; if (!still) tick = function (t) { var q = t / 1000; now = Math.max(8, Math.min(16.4, 12 + 2.6 * Math.sin(q * .9) + 1.5 * Math.sin(q * 2.3 + 1))); for (var c = 30; c < 120; c++) { var on = (c + .5) / 5 < now ? RED : DIM; for (var r = 0; r < 36; r++) paint(c * 36 + r, on); } return true; }; },
    estate: function () { week(false); }, mix: function () { week(true); },
    steal: function () {
      var u = W * .84 / 150, x0 = W - u * 149 - W * .03, v = Math.min((H - 120) / 6, u * 5 + 34), y0 = (H - 40 - v * 6) / 2 + 14, i = 0, D = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat'];
      for (var d = 0; d < 6; d++) for (var m = 345; m < (d < 5 ? 1095 : 855); m++) { var q = m - 345, b = m >= 480 && m < 510, n = d < 5 && m >= 780 && m < 840, end = d < 5 ? 1080 : 840, t = m < 360 || m >= end || b && (m < 485 || m >= 505) || n && (m < 790 || m >= 830); put(i++, x0 + Math.floor(q / 5) * u, y0 + d * v + (q % 5) * u, t ? RED : b || n ? DIM : IV, Math.max(1.4, u * .74)); }
      for (; i < N; i++) put(i, W / 2, H / 2, OFF, 0); over = function () { D.forEach(function (n, d) { txt(n, x0 - 10, y0 + d * v + 2 * u, 'right', '#B9B09E', small ? 13 : 15); }); [[3, '6 am'], [75, 'noon'], [147, '6 pm']].forEach(function (z) { txt(z[1], z[0] > 140 ? x0 + 149 * u : x0 + z[0] * u, y0 - 18, z[0] > 140 ? 'right' : 'center'); }); };
    },
    year: function () { var u = Math.min(W * .92 / 176, (H - 80) / 44), x0 = (W - u * 175) / 2, y0 = (H - 40 - u * 43) / 2; for (var i = 0; i < N; i++) { var d = Math.floor(i / 160), k = i % 160; put(i, x0 + (d % 9 * 20 + k % 16) * u, y0 + (Math.floor(d / 9) * 16 + Math.floor(k / 16)) * u, RED, Math.max(1.5, u * .72)); } over = function () { txt('27 working days', W / 2, y0 + 44 * u + 16, 'center', '#F1E7D2', small ? 16 : 20); }; },
    people: function () { var e = $('.wd-w[data-w="' + who + '"]'), h = +e.dataset.h, f = e.dataset.from === '' ? null : +e.dataset.from; ring(h > 24 ? function (q) { return q < h ? RED : DIM; } : h === 24 ? function () { return RED; } : f == null ? function (q) { return q < h ? RED : DIM; } : function (q) { return within(q, f, f + h) ? RED : DIM; }, h); var m = marks(f == null ? COUNT : CLOCK); over = function () { m(); big(hrs(h), 'hours'); }; },
    life: function () { var u = Math.min(W * .9 / 100, (H - 110) / 94), w = u * 100, x0 = (W - w) / 2, base = H - (small ? 62 : 84), i = 0, y, k; var d = 2 * u;
      for (y = 0; y < 50; y++) for (k = 0; k < 72; k++) { if (y < 37) put(i++, x0 + (y * 2 + k % 2 * .84) * u, base - Math.floor(k / 2) * d, RED, Math.max(1.4, u * .7)); else put(i++, x0 + (y * 2 + k % 2 * .84) * u, base - Math.floor(k / 2) * d, DIM, Math.max(1.4, u * .7)); }
      for (y = 0; y < 666; y++) put(i++, x0 + (Math.floor(y / 2) % 37 * 2 + y % 2 * .84) * u, base - (36 + Math.floor(y / 74)) * d, RED, Math.max(1.4, u * .7)); for (; i < N; i++) put(i, W / 2, base, OFF, 0);
      over = function () { txt('year 1', x0, base + 20, 'left'); txt('37', x0 + 73 * u, base + 20, 'center', '#FF5A55'); txt('50', x0 + 99 * u, base + 20, 'right'); }; },
    night: function () { var r = ring(function () { return MID; }), o = r.o, st = r.st, t0 = performance.now(), ph = -1; function crews(sw) { for (var i = 0; i < N; i++) { var c = Math.floor(i / 9), t = i % 9, A = c < 240, a = ((A ? c + 120 : c + 120) + (sw ? 240 : 0) + .5) / 480 * Math.PI * 2, q = o.R - t * st; TX[i] = o.x + Math.sin(a) * q; TY[i] = o.y - Math.cos(a) * q; } }
      var m = marks(CLOCK), hour = 12; crews(false); var col = function (sw) { var dayOn = hour >= 6 && hour < 18, aOn = dayOn !== sw; for (var i = 0; i < N; i++) paint(i, i < 2160 === aOn ? RED : MID); }; col(false);
      over = function () { m(); var a = hour / 24 * Math.PI * 2; g.strokeStyle = '#FFFFFF'; g.lineWidth = 2; g.beginPath(); g.moveTo(o.x + Math.sin(a) * o.R * .3, o.y - Math.cos(a) * o.R * .3); g.lineTo(o.x + Math.sin(a) * (o.R + 7), o.y - Math.cos(a) * (o.R + 7)); g.stroke(); g.fillStyle = '#FF3038'; g.beginPath(); g.arc(o.x, o.y, o.R * .13, 0, 7); g.fill(); txt('furnace', o.x, o.y + o.R * .13 + 16); };
      if (!still) tick = function (t) { var q = (t - t0) / 9000, n = Math.floor(q); hour = (12 + q * 24) % 24; var sw = Math.floor((q + .5) / 2) % 2 === 1; if (sw !== ph) { ph = sw; crews(sw); } col(sw); return true; }; },
    laws: function () { var L = [['1496', 11.5], ['1770', 12], ['1833', 12], ['1847', 10], ['1850', 10.5], ['1866', 8]], u = Math.min(W * .92 / 125, (H - 130) / 48), x0 = (W - u * 124) / 2, base = H - (small ? 62 : 88); for (var i = 0; i < N; i++) { var c = Math.floor(i / 720), k = i % 720, r = Math.floor(k / 15); put(i, x0 + (c * 22 + k % 15) * u, base - r * u, (r + .5) / 2 < L[c][1] ? RED : DIM, Math.max(1.4, u * .72)); } over = function () { L.forEach(function (l, c) { var x = x0 + (c * 22 + 7) * u; txt(l[0], x, base + 20, 'center', '#F1E7D2'); txt(hrs(l[1]) + ' h', x, base - 48 * u - 12, 'center', '#FF5A55'); }); }; },
    shreds: function () { var G = rows(function (r, c) { return shred[r][c] ? tell && OVER.indexOf(r) < 0 ? [96, 26, 30] : RED : r === pickd ? [170, 162, 146] : DIM; }); SC.G = G; over = function () { G.lab(); if (pickd >= 0) { g.strokeStyle = '#FFFFFF'; g.lineWidth = 1.5; g.strokeRect(G.x0 - 7, G.top + pickd * G.v, G.u * 119 + 14, G.v); } }; },
    clock: function () { var G = rows(function (r, c) { return c < 4 || c >= 100 ? OFF : lunch(c) ? DIM : RED; }); over = G.lab; },
    eight: function () { ring(function (h) { return within(h, 9, 17) ? RED : IV; }); over = function () { big('8', 'hours'); }; },
    dead: function () { var R = Math.min(W * .47, (H - 60) * .48), cx = W / 2, cy = (H - 40) / 2 + 6; for (var i = 0; i < N; i++) { var j = i * 2521 % N, r = Math.sqrt((j + .5) / N) * R, a = j * 2.399963; put(i, cx + Math.cos(a) * r, cy + Math.sin(a) * r, RED, Math.max(1.5, R / 105)); } over = null; },
    yours: function () { var len = (you.end - you.start + 24) % 24, un = Math.min(len || 24, you.un / 60), w = you.way / 120; ring(function (h) { return len && within(h, you.start, you.end) ? within(h, you.end - un, you.end) && un ? WHITE : RED : w && len && (within(h, you.start - w, you.start) || within(h, you.end, you.end + w)) ? MID : DIM; }); var m = marks(CLOCK); over = function () { m(); big(hrs(Math.round(len * 4) / 4), 'hours at work'); }; }
  };
  function week(mix) { var u = Math.min(W * .94 / 172, (H - 90) / 34), gap = 4, mid = mix ? 0 : 8, tot = 6 * 24 + 5 * gap + mid, x0 = (W - u * (tot - 1)) / 2, y0 = (H - 40 - u * 29) / 2, i; for (i = 0; i < N; i++) { var red = i >= 2160, d, c, r; if (mix) { var j = red ? i - 2160 : i, k = j * 2 % 720; d = Math.floor(j / 360); r = Math.floor(k / 24); c = k % 24 + ((r + (red ? 1 : 0)) % 2); } else { d = Math.floor(i / 720); c = i % 720 % 24; r = Math.floor(i % 720 / 24); } put(i, x0 + (d * (24 + gap) + (d > 2 ? mid : 0) + c) * u, y0 + r * u, red ? RED : IV, Math.max(1.3, u * .72)); }
    over = function () { var y = y0 + 30 * u + 14; if (mix) ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat'].forEach(function (n, d) { txt(n, x0 + (d * 28 + 12) * u, y); }); else { txt('three days on his own land', x0 + 40 * u, y, 'center', '#F1E7D2', small ? 12 : 16); txt('three on the lord’s', x0 + (132) * u, y, 'center', '#FF5A55', small ? 12 : 16); } }; }

  /* ---------- hands */
  var rate = $('#wd-rate'), hs = $('#wd-hours');
  function setDay(h) { day = h; hs.value = h; $('[data-o="hours"]').textContent = hrs(h); var s = h - 6, p = Math.round(s / 6 * 100); rate.textContent = s ? '6 hours for you, ' + hrs(s) + ' for the owner. Marx calls that a rate of surplus value of ' + p + '%.' : '6 hours for you and none for the owner. He won’t open the mill for that.'; $$('[data-h]', $('#s-line')).forEach(function (b) { b.setAttribute('aria-pressed', +b.dataset.h === h); }); if (cur === 'line') show('line'); }
  hs.addEventListener('input', function () { setDay(+hs.value); }); $$('button[data-h]').forEach(function (b) { b.addEventListener('click', function () { setDay(+b.dataset.h); }); });
  function pick(w) { who = w; $$('.wd-w').forEach(function (e) { e.hidden = e.dataset.w !== w; }); $$('[data-who]').forEach(function (b) { b.setAttribute('aria-pressed', b.dataset.who === w); }); if (cur === 'people') show('people'); }
  $$('[data-who]').forEach(function (b) { b.addEventListener('click', function () { pick(b.dataset.who); }); });
  var rowOut = $('#wd-row'), showB = $('#wd-show'); function count(r) { var n = 0, runs = 0; for (var c = 0; c < 120; c++) if (shred[r][c]) { n++; if (!c || !shred[r][c - 1]) runs++; } return [n / 8, runs]; }
  function row(r) { pickd = r; var c = count(r); rowOut.textContent = 'Person ' + (r + 1) + ': ' + hrs(c[0]) + ' hours, in ' + c[1] + ' pieces.' + (c[0] > 10 ? ' That’s one of the three.' : ' Inside the law.'); show('shreds'); }
  cv.addEventListener('click', function (e) { if (cur !== 'shreds' || !SC.G) return; var y = e.clientY - cv.getBoundingClientRect().top, r = Math.floor((y - SC.G.top) / SC.G.v); if (r >= 0 && r < 36) row(r); });
  showB.addEventListener('click', function () { tell = !tell; showB.setAttribute('aria-pressed', tell); showB.textContent = tell ? 'Hide them' : 'Show the three'; if (tell) { pickd = -1; rowOut.textContent = 'Rows 8, 19 and 30 have been kept for 13 hours.'; } if (cur === 'shreds') show('shreds'); });
  function yours() { ['start', 'end', 'un', 'way'].forEach(function (k) { var v = +$('#wd-' + k).value; you[k] = v; $('[data-o="' + k + '"]').textContent = k === 'start' || k === 'end' ? hhmm(v) : v; }); var len = (you.end - you.start + 24) % 24, d = len ? you.un * 250 / 60 / len : 0; $('#wd-you').textContent = !len ? 'Start and stop are the same, so the ring is empty.' : (you.un ? 'The unpaid minutes add up to ' + (d < 10 ? Math.round(d * 10) / 10 : Math.round(d)) + ' of your working days a year. ' : '') + (you.way ? 'With the way there and back, work takes ' + hrs(Math.round((len + you.way / 60) * 4) / 4) + ' hours of each day.' : ''); if (cur === 'yours') show('yours'); }
  ['start', 'end', 'un', 'way'].forEach(function (k) { $('#wd-' + k).addEventListener('input', yours); });

  function init() { setDay(12); pick('wood'); yours(); }
  var API = { pick: pick, row: row, shred: shred, count: count };
  /* ================ the engine again */
  function show(id) { if (!SC[id]) return; tick = null; over = null; var e = $('#s-' + id); if (id !== cur) { cur = id; key.innerHTML = JSON.parse(e.dataset.key).map(function (k) { return '<li><i style="--wk: ' + k[1] + '"></i>' + k[0] + '</li>'; }).join(''); } SC[id](); if (first || still) { X.set(TX); Y.set(TY); C.set(TC); S.set(TS); first = false; } moving = true; }
  function size() { var q = cv.getBoundingClientRect(); if (!q.width) return; dpr = Math.min(2, devicePixelRatio || 1); W = q.width; H = q.height; small = W < 620; cv.width = Math.round(W * dpr); cv.height = Math.round(H * dpr); img = g.createImageData(cv.width, cv.height); buf = new Uint32Array(img.data.buffer); first = first || !X[0]; if (cur) { show(cur); X.set(TX); Y.set(TY); C.set(TC); S.set(TS); } }
  function frame(t) {
    requestAnimationFrame(frame); var dt = Math.min(.05, last ? (t - last) / 1000 : .016); last = t; if (!cur || !buf || !seen || document.hidden) return; var live = tick ? tick(t) : false; if (!moving && !live) return;
    var far = 0, w = cv.width, h = cv.height; buf.fill(0);
    for (var i = 0; i < N; i++) {
      var k = 1 - Math.exp(-dt * K[i]), kc = 1 - Math.exp(-dt * (K[i] + 2)), dx = TX[i] - X[i], dy = TY[i] - Y[i], m = Math.abs(dx) + Math.abs(dy), b = i * 3; if (m > 26) { var z = Math.min(.55, m / 900); X[i] += (dx - dy * z * (P[i] - .3)) * k; Y[i] += (dy + dx * z * (P[i] - .3)) * k; } else { X[i] += dx * k; Y[i] += dy * k; }
      C[b] += (TC[b] - C[b]) * kc; C[b + 1] += (TC[b + 1] - C[b + 1]) * kc; C[b + 2] += (TC[b + 2] - C[b + 2]) * kc; S[i] += (TS[i] - S[i]) * kc; far = Math.max(far, m, Math.abs(TC[b] - C[b]) * .1, Math.abs(TS[i] - S[i]));
      var s = S[i] * dpr; if (s < .6) continue; var q = Math.max(1, Math.round(s)), px = Math.round(X[i] * dpr - q / 2), py = Math.round(Y[i] * dpr - q / 2), col = 0xff000000 | C[b + 2] << 16 | C[b + 1] << 8 | C[b]; if (px < 0 || py < 0 || px + q > w || py + q > h) continue; for (var y = 0; y < q; y++) { var o = (py + y) * w + px; for (var x = 0; x < q; x++) buf[o + x] = col; }
    }
    g.setTransform(1, 0, 0, 1, 0, 0); g.putImageData(img, 0, 0); g.setTransform(dpr, 0, 0, dpr, 0, 0); if (over) over(); moving = far > .12;
  }

  /* ---------- the text */
  var read = $('#read'), out = $('#wd-rows'), sel = $('#wd-sec'), T = null, asked = false;
  function para(l, u) { return l.map(function (p) { var e = document.createElement('p'); e.textContent = p[1]; return e; }); }
  function chapter(n) { out.textContent = ''; var s = T[n], h = document.createElement('h3'); h.textContent = (n + 1) + '. ' + s.en; out.append(h); s.rows.forEach(function (r) { var d = document.createElement('div'), a = document.createElement('div'), b = document.createElement('div'); d.className = 'wd-row'; b.lang = 'de'; a.append.apply(a, para(r[0])); b.append.apply(b, para(r[1])); d.append(a, b); out.append(d); }); if (n < T.length - 1) { var nx = document.createElement('button'); nx.type = 'button'; nx.textContent = 'Next: ' + T[n + 1].en + ' →'; nx.addEventListener('click', function () { sel.value = n + 1; chapter(n + 1); read.scrollIntoView({ behavior: still ? 'auto' : 'smooth' }); }); out.append(nx); } }
  function load() { if (asked) return; asked = true; fetch(read.dataset.src).then(function (r) { return r.json(); }).then(function (d) { T = d; chapter(+sel.value); }).catch(function () { asked = false; }); }
  sel.addEventListener('change', function () { if (T) chapter(+sel.value); else load(); }); $$('[data-lang]').forEach(function (b) { b.addEventListener('click', function () { out.className = 'wd-rows ' + (b.dataset.lang === 'both' ? '' : b.dataset.lang); $$('[data-lang]').forEach(function (x) { x.setAttribute('aria-pressed', x === b); }); }); });

  init(); size(); show($('.wd-step').dataset.s);
  var steps = $$('.wd-step'); function where() { var mid = innerHeight * (innerWidth <= 980 ? .66 : .5), id = steps[0].dataset.s; steps.forEach(function (s) { if (s.getBoundingClientRect().top < mid) id = s.dataset.s; }); if (id !== cur) show(id); }
  addEventListener('scroll', where, { passive: true }); where();
  if ('IntersectionObserver' in window) { new IntersectionObserver(function (e) { seen = e[0].isIntersecting; last = 0; moving = true; }).observe(cv); new IntersectionObserver(function (e) { if (e[0].isIntersecting) load(); }, { rootMargin: '900px' }).observe(read); } else load();
  if ('ResizeObserver' in window) new ResizeObserver(size).observe(cv); else addEventListener('resize', size); if (document.fonts) document.fonts.ready.then(function () { moving = true; });
  requestAnimationFrame(frame); window.WD = API; API.show = show; API.now = function () { return cur; };
})();

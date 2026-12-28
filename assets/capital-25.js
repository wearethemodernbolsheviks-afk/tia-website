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

  /* ================ chapter 25, the general law of accumulation */
  var GONE = [34, 32, 29], GOLD = [217, 169, 63], EARTH = [110, 91, 60], slack = 20, triple = false, trade = 50, auto = !still, shared = false, eight = false, union = false, form = 0, pile = 40, tenants = 16, pulled = false, eire = 1841, wide = true;
  function head(s, y, c) { g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillStyle = c || '#F1E7D2'; g.font = '500 ' + (small ? 28 : 46) + 'px "Invariance Orbit", Invariance Text, monospace'; g.fillText(s, W / 2, y); }
  function bot() { return H - (small ? 46 : 52); }
  function hide(i) { put(i, Math.max(4, Math.min(W - 4, X[i] || W / 2)), Math.max(4, Math.min(H - 4, Y[i] || H / 2)), OFF, 0); }
  function person(x, y, r, c) { g.fillStyle = c; g.beginPath(); g.arc(x, y - r * 1.5, r * .62, 0, 7); g.fill(); g.beginPath(); g.moveTo(x - r, y + r); g.lineTo(x - r, y); g.arc(x, y, r, Math.PI, 0); g.lineTo(x + r, y + r); g.fill(); }
  function spiral(j, k) { var r = k * Math.sqrt(j + .5), a = j * 2.39996; return [Math.cos(a) * r, Math.sin(a) * r]; }

  /* many capitals into few: whoever is smallest goes to the nearest one that is bigger */
  function capitals() {
    var n = 60, per = 72, cols = small ? 6 : 10, rws = n / cols, wh = bot() - 40, own = new Int16Array(N), slot = new Int16Array(N), B = [], alive = n, i, k = Math.sqrt(W * wh * .36 / (Math.PI * N)), s = Math.max(1.4, k * 1.05);
    for (i = 0; i < n; i++) B.push({ x: (i % cols + .5 + (hash(i + 3) - .5) * .3) * W / cols, y: 34 + (Math.floor(i / cols) + .5 + (hash(i + 90) - .5) * .3) * wh / rws, n: per, w: per + hash(i + 7) * 20, on: true });
    for (i = 0; i < N; i++) { own[i] = Math.floor(i / per); slot[i] = i % per; }
    function lay() { for (var i = 0; i < N; i++) { var b = B[own[i]], p = spiral(slot[i], k); put(i, b.x + p[0], b.y + p[1], b.n > per * 2 ? RED : IV, s); } }
    function part() { for (var z = 0; z < 60; z++) for (var a = 0; a < n; a++) if (B[a].on) { var p = B[a], r = k * Math.sqrt(p.n); for (var c = a + 1; c < n; c++) if (B[c].on) { var q = B[c], dx = q.x - p.x, dy = q.y - p.y, d = Math.sqrt(dx * dx + dy * dy) || 1, o = r + k * Math.sqrt(q.n) + 7 - d; if (o > 0) { dx *= o / d / 2; dy *= o / d / 2; p.x -= dx; p.y -= dy; q.x += dx; q.y += dy; } } p.x = Math.max(r + 4, Math.min(W - r - 4, p.x)); p.y = Math.max(r + 34, Math.min(bot() - r - 4, p.y)); } }
    function eat() { var v = -1, t = -1, d = 1e9, a; for (a = 0; a < n; a++) if (B[a].on && (v < 0 || B[a].w < B[v].w)) v = a; for (a = 0; a < n; a++) if (B[a].on && a !== v) { var e = Math.hypot(B[a].x - B[v].x, B[a].y - B[v].y) - k * Math.sqrt(B[a].n) * 1.5; if (e < d) { d = e; t = a; } } var m = B[t].n; for (var i = 0; i < N; i++) if (own[i] === v) { own[i] = t; slot[i] = m++; } B[t].n = m; B[t].w += B[v].w; B[v].on = false; alive--; part(); }
    if (still) { while (alive > 4) eat(); lay(); } else { lay(); var next = performance.now() + 1700; tick = function (t) { if (alive > 3 && t > next) { next = t + 170 + 380 * (1 - alive / n); eat(); lay(); } return alive > 3; }; }
    over = function () { txt(alive + ' capitals', W / 2, 15, 'center', '#F1E7D2'); };
  }

  var EIRE = [21,914,7,887,20,875,34,881,26,871,32,861,77,835,83,842,86,825,106,822,80,823,80,832,31,825,7,835,0,821,5,810,15,814,17,800,47,785,48,798,57,797,66,790,64,780,81,798,111,795,92,791,97,764,80,754,127,737,120,734,126,713,183,712,257,689,230,684,231,664,202,702,181,710,173,707,181,698,158,705,142,691,137,691,141,698,117,713,82,719,129,674,148,668,169,623,151,620,182,568,212,574,204,565,226,560,233,567,235,552,217,551,232,539,221,537,147,549,138,533,131,547,130,524,138,519,133,514,128,523,125,507,102,530,87,524,102,500,94,507,86,499,79,510,46,502,64,490,42,467,72,467,65,453,95,448,86,442,86,412,138,403,129,399,138,379,86,389,64,375,63,361,32,359,44,347,76,346,83,355,79,363,98,364,87,342,97,324,81,337,74,326,85,322,76,307,82,305,71,298,60,313,63,329,53,326,62,297,55,292,63,282,73,274,90,283,76,295,86,299,96,281,107,286,95,271,105,266,183,274,203,310,216,278,273,283,289,300,297,299,281,288,302,281,288,273,296,270,274,261,303,243,304,231,309,237,343,224,333,219,356,189,331,200,329,191,306,210,316,196,273,196,255,186,254,175,295,152,312,159,290,145,301,135,304,138,324,141,317,135,324,124,313,129,306,119,318,112,305,98,322,82,326,90,333,57,354,57,351,66,378,42,383,46,377,52,389,50,396,63,397,40,406,33,403,49,414,53,406,47,411,33,426,28,447,70,430,87,442,88,424,109,455,87,455,63,442,42,447,24,477,20,468,0,536,38,500,63,488,85,518,86,532,49,563,53,605,35,662,44,672,56,668,80,682,87,680,103,695,113,708,144,715,147,707,138,715,134,725,151,718,169,694,183,691,198,715,179,741,179,764,229,757,262,750,268,745,257,740,250,743,223,723,207,722,215,734,221,728,224,734,241,723,261,745,259,741,283,729,295,698,295,694,326,671,344,637,327,661,348,656,359,623,349,621,377,641,386,643,439,666,465,659,488,649,489,668,513,658,507,645,517,663,533,673,577,670,603,679,616,658,653,645,691,646,721,624,756,622,772,603,767,615,784,621,777,619,784,630,798,621,814,619,806,590,815,555,806,561,795,536,828,540,816,527,788,533,814,524,825,510,827,514,817,510,816,498,826,436,834,432,841,444,845,437,862,417,874,398,865,389,882,392,890,372,905,338,910,346,887,312,888,326,893,331,919,309,938,308,935,304,932,295,959,288,950,263,950,271,952,270,967,246,962,234,978,206,971,190,990,171,993,166,987,174,976,163,986,157,972,99,1000,98,988,139,958,96,972,154,938,156,931,140,921,142,931,129,940,48,963,63,952,59,941,79,933,73,932,75,926,135,891,52,926,38,915,45,906,37,898,21,914], land = null;
  function island() { if (land) return land; land = []; var n = EIRE.length / 2, k = 0; while (land.length < N) { var x = hash(k * 2 + 1) * 764, y = hash(k * 2 + 5003) * 1000, c = false; k++; for (var i = 0, j = n - 1; i < n; j = i++) { var yi = EIRE[i * 2 + 1], yj = EIRE[j * 2 + 1]; if (yi > y !== yj > y && x < (EIRE[j * 2] - EIRE[i * 2]) * (y - yi) / (yj - yi) + EIRE[i * 2]) c = !c; } if (c) land.push([x, y]); } return land; }

  /* somebody lying down: a head and a body, 100 dots */
  function lying(j) { if (j < 20) { var p = spiral(j, .36); return [4 + p[0], 1.5 + p[1]]; } j -= 20; if (j < 36) return [1.5 + j % 6, 4 + Math.floor(j / 6)]; j -= 36; return [[1.5, 2.5, 5.5, 6.5][j % 4], 10 + Math.floor(j / 4) * .8]; }

  var SC = {
    chain: function () {
      var y0 = H * .22, x0 = W * .10, x1 = W * (.34 + .0052 * slack), y1 = bot() - (small ? 34 : 60), sag = (small ? 24 : 50) + slack * (small ? .5 : 1.0), P_ = [], L = [0], i, n = small ? 16 : 20, lw;
      for (i = 0; i <= 200; i++) { var t = i / 200; P_.push([x0 + (x1 - x0) * t, y0 + (y1 - 6 - y0) * t + Math.sin(Math.PI * t) * sag]); if (i) L.push(L[i - 1] + Math.hypot(P_[i][0] - P_[i - 1][0], P_[i][1] - P_[i - 1][1])); } n = Math.round(L[200] / (small ? 17 : 27)); lw = L[200] / n; var per = Math.floor(3900 / n);
      for (i = 0; i < N; i++) { var l = Math.floor(i / per); if (l >= n) { if (i >= N - 400) { var j = i - (N - 400); put(i, x0 - 5 + j % 4 * 2.4, y0 - 24 + Math.floor(j / 4) * (y1 + (small ? 13 : 21) + 24 - y0) / 100, RED, 3); } else hide(i); continue; } var d = (l + .5) * lw, k = 0; while (L[k + 1] < d) k++; var dx = P_[k + 1][0] - P_[k][0], dy = P_[k + 1][1] - P_[k][1], m = Math.hypot(dx, dy), a = (i % per) / per * 6.283 * 2, w = i % per % 2 ? 1 : .8, u = Math.cos(a) * lw * .66 * w, v = Math.sin(a) * lw * (l % 2 ? .13 : .36) * w; dx /= m; dy /= m; put(i, P_[k][0] + dx * u - dy * v, P_[k][1] + dy * u + dx * v, GOLD, small ? 1.6 : 2.3); }
      over = function () { person(x1 + (small ? 14 : 22), y1, small ? 13 : 21, '#F1E7D2'); g.fillStyle = 'rgba(241,231,210,.3)'; g.fillRect(W * .05, y1 + (small ? 13 : 21), W * .9, 1); };
    },
    triple: function () {
      var u = W * .9 / 120, x0 = W * .05, y0 = Math.max(small ? 70 : 110, (bot() - 30 * u) / 2); for (var i = 0; i < N; i++) { var c = Math.floor(i / 30), r = i % 30, mach = i < 600 || i >= 1320, w = !mach && (triple || i < 1200); if (mach && !triple && i >= 600 || !mach && !w) { hide(i); continue; } if (mach) { if (i >= 1320) c = 20 + Math.floor((i - 1320) / 30); if (i >= 1320 + 2280) { hide(i); continue; } put(i, x0 + c * u, y0 + r * u, MID, Math.max(1.4, u * .7)); } else put(i, x0 + ((triple ? 96 : 20) + Math.floor((i - 600) / 30)) * u, y0 + r * u, IV, Math.max(1.4, u * .7)); }
      over = function () { var f = small ? 12 : 16, y = y0 + 30 * u + 18; head(triple ? '£18,000' : '£6,000', y0 - (small ? 26 : 44)); if (triple) { txt('£14,400', x0 + 48 * u, y, 'center', '#B9B09E', f); txt('£3,600', x0 + 108 * u, y, 'center', '#F1E7D2', f); } else { txt('£3,000', x0 + 9 * u, y, 'center', '#B9B09E', f); txt('£3,000', x0 + 31 * u, y, 'center', '#F1E7D2', f); } };
    },
    eat: capitals,
    rail: function () {
      var ty = H * (small ? .66 : .64), i, u = small ? 2.5 : Math.min(4.4, W / 200), base = new Float32Array(N), len = 0;
      function sc() { for (var i = 0; i < N; i++) put(i, 6 + hash(i) * (W - 12), 6 + hash(i + 400) * (bot() - 12), IV, small ? 1.9 : 2.5); }
      function build(red) { for (var i = 0; i < N; i++) { base[i] = -1; if (i < 900) put(i, (i % 300 + .5) * W / 300, ty + Math.floor(i / 300) * 2, RED, 2); else if (i < 1500) { var a = i - 900; put(i, (Math.floor(a / 20) + .5) * W / 30 + (a % 10 - 4.5) * 1.4, ty + 9 + Math.floor(a % 20 / 10) * 2.4, MID, 2); } else if (i < 3300) { var j = i - 1500, c = Math.floor(j / 360), k = j % 360, x, y; if (c === 0) { x = k < 240 ? k % 30 : 20 + (k - 240) % 10; y = k < 240 ? Math.floor(k / 30) : 8 + Math.floor((k - 240) / 10); if (k >= 340) { x = 4 + (k - 340) % 4; y = 8 + Math.floor((k - 340) / 4); } } else { x = k % 30; y = Math.floor(k / 30); if (y > 6 && y < 10 && x % 7 < 4) { x = k % 30; y = 11.6 + (k % 3) * .3; } } base[i] = (c === 0 ? 0 : -c * 33) * u + (c === 0 ? x : x) * u; len = 33 * 4 * u; put(i, W * .5 + base[i] + (small ? 60 : 160), ty - 5 - (y + 1) * u, RED, u * .72); } else put(i, 6 + hash(i) * (W - 12), 6 + hash(i + 400) * (ty * .55), DIM, small ? 1.8 : 2.4); } }
      if (still) { build(); return; } sc(); var t0 = performance.now(), on = false, st = 0; tick = function (t) { if (!on) { if (t - t0 > 1500) { on = true; build(); st = t; } return true; } var e = t - st; if (e > 3000) { var go = (e - 3000) * .06 * Math.min(1, (e - 3000) / 3000), span = W + len + 60 * u, at = W * .5 + (small ? 60 : 160); for (var i = 1500; i < 3300; i++) { var x = (at + base[i] + go + len + 40 * u) % span - len + 0; x = x - 40 * u; TX[i] = x; TS[i] = x < 2 || x > W - 2 ? 0 : u * .72; jump(i); if (x < 2 || x > W - 2) { S[i] = 0; } } } return true; };
      over = function () { txt(on ? 'shares sold' : 'a bit here, a bit there', W / 2, 16, 'center', '#F1E7D2'); };
    },
    army: function () {
      var cols = small ? 60 : 90, rws = N / cols, top = small ? 26 : 34, hh = (bot() - top) * .62, dx = W * .92 / cols, dy = Math.min(dx * 1.15, hh / rws), x0 = W * .04 + dx / 2, y2 = top + rws * dy + (small ? 26 : 44), sh = -1, s = Math.max(1.5, Math.min(dx, dy) * .5), order = [], i, rank = new Int16Array(N);
      for (i = 0; i < N; i++) order.push(i); order.sort(function (a, b) { return hash(a + 17) - hash(b + 17); }); order.forEach(function (d, r) { rank[d] = r; });
      function lay(v) { var out = Math.round(N * (.46 - .0040 * v)); sh = out / N; for (var i = 0; i < N; i++) { if (rank[i] >= out) put(i, x0 + i % cols * dx, top + (Math.floor(i / cols) + .5) * dy, IV, s); else { var r = rank[i], w = Math.floor(W * .92 / (s * 1.9)); put(i, x0 + (r % w) * s * 1.9 + (hash(i) - .5) * s, y2 + Math.floor(r / w) * s * 1.9 + (hash(i + 8) - .5) * s, RED, s); } } }
      lay(auto ? 50 : trade); if (auto) { var t0 = performance.now(), lt = 0; tick = function (t) { if (!auto) return false; if (t - lt > 120) { lt = t; lay(50 + 50 * Math.sin((t - t0) / 2600)); } return true; }; }
      over = function () { txt('at work', x0, top - 13, 'left', '#F1E7D2'); txt('outside the door', x0, y2 - 14, 'left', '#FF5A55'); };
    },
    over: function () {
      var u = Math.min(W * .94 / 20 / 7.6, (bot() - 50) / 12 / 3.8), cw = W * .94 / 20, x0 = W * .03 + (cw - 5 * u) / 2, y1 = bot() - 12 - (small ? 24 : 40), hh = shared ? 8.4 : 12;
      for (var i = 0; i < N; i++) { var p = Math.floor(i / 216), k = i % 216, h = Math.floor(k / 18), d = k % 18, on = shared ? h + (Math.floor(d / 6) + .5) / 3 < 8.4 + .1 : p < 14; put(i, x0 + p * cw + d % 6 * u, y1 - (h * 3.7 + Math.floor(d / 6)) * u, on ? RED : GONE, Math.max(1.2, u * .74)); }
      over = function () { for (var p = 0; p < 20; p++) person(x0 + p * cw + 2.5 * u, y1 + (small ? 16 : 25), small ? 4.4 : 8, shared || p < 14 ? '#F1E7D2' : '#6B665B'); };
    },
    farm: function () {
      var cols = small ? 20 : 30, n = 240, rws = n / cols, gw = W * .92 / cols, top = small ? 50 : 84, gh = (bot() - top - 6) / rws, x0 = W * .04, s = Math.max(1.6, Math.min(gw, gh) * .12);
      for (var i = 0; i < N; i++) {
        if (i < 1920) { var p = Math.floor(i / 8), k = i % 8, off = eight && hash(p * 5 + 2) < .4, c = p % cols, r = Math.floor(p / cols), hd = k < 2; if (off) { put(i, W - 5 - hash(p) * 6, top + (r + .5) * gh, GONE, 0); continue; } put(i, x0 + (c + .5) * gw + (hd ? (k - .5) * s * .9 : (k % 3 - 1) * s * 1.1), top + (r + .5) * gh + (hd ? -s * 1.6 : (Math.floor((k - 2) / 3)) * s * 1.1), IV, s); }
        else { var j = i - 1920, m = Math.floor(j / 200), q = j % 200, mx = W * (.13 + (m % 4) * .245), my = top + (Math.floor(m / 4) + .5) * (bot() - top) / 3, a = q < 80 ? q / 80 * 6.283 : 0, R1 = small ? 13 : 24, vx, vy; if (m > 11) { hide(i); continue; } if (q < 80) { vx = Math.cos(a) * R1; vy = Math.sin(a) * R1; } else if (q < 120) { a = (q - 80) / 40 * 6.283; vx = R1 * 2.1 + Math.cos(a) * R1 * .55; vy = R1 * .45 + Math.sin(a) * R1 * .55; } else { vx = -R1 * .4 + (q - 120) % 16 * R1 * .19; vy = -R1 * 1.1 - Math.floor((q - 120) / 16) * R1 * .19; } put(i, eight ? mx + vx - R1 * .6 : 4, my + vy, RED, eight ? (small ? 2 : 2.8) : 0); }
      }
      over = function () { head(eight ? '8 shillings a week' : '7 shillings a week', top - (small ? 26 : 44)); };
    },
    union: function () {
      var n = 72, i, cx = W / 2, cy = bot() / 2, Rr = Math.min(W * .43, bot() * .42), k = small ? .95 : 1.75, pos = [];
      for (i = 0; i < n; i++) { if (union) { var a = i / n * 6.283 * 1; var rg = i % 2 ? Rr : Rr * .80; pos.push([cx + Math.cos(a) * rg, cy + Math.sin(a) * rg]); } else { var h = Math.floor(i / 2), out = i % 2, c = h % 6, r = Math.floor(h / 6); pos.push([W * (out ? .57 : .07) + (c + .5 + (out ? (hash(i) - .5) * .7 : 0)) * W * .36 / 6, cy + (r - 2.5 + (out ? (hash(i + 4) - .5) * .7 : 0)) * Math.min(W * .36 / 6, bot() * .8 / 6) * (small ? 1.7 : 1.15)]); } }
      for (i = 0; i < N; i++) { var p = pos[Math.floor(i / 60)], q = spiral(i % 60, k); put(i, p[0] + q[0], p[1] + q[1], Math.floor(i / 60) % 2 ? RED : IV, small ? 1.7 : 2.8); }
      over = function () { if (!union) { txt('inside', W * .25, 16, 'center', '#F1E7D2'); txt('outside', W * .75, 16, 'center', '#FF5A55'); g.fillStyle = 'rgba(241,231,210,.4)'; g.fillRect(W / 2, 34, 1, bot() - 50); return; } g.strokeStyle = 'rgba(241,231,210,.5)'; g.lineWidth = 1; g.beginPath(); pos.forEach(function (p, i) { var q = pos[(i + 1) % n]; g.moveTo(p[0], p[1]); g.lineTo(q[0], q[1]); }); g.stroke(); };
    },
    forms: function () {
      var bh = (bot() - 6) / 4, nm = ['floating', 'latent', 'stagnant', 'paupers'], i, bx = new Float32Array(N), by = new Float32Array(N), s = small ? 1.9 : 2.7, x0 = W * .03, w = W * .94, lab = small ? 22 : 30;
      for (i = 0; i < N; i++) { var f = Math.floor(i / 1080), k = i % 1080, y0 = f * bh + lab, hh = bh - lab - 6; if (f < 3) { bx[i] = hash(i) * w; by[i] = y0 + hash(i + 30) * hh; } else { var c = Math.floor(w / (s * 2.1)), r = Math.floor(k / c); bx[i] = (k % c) * s * 2.1 + (hash(i) - .5) * s; by[i] = (f + 1) * bh - 6 - r * s * 2.1 - hash(i + 4) * s; } put(i, x0 + bx[i], by[i], f === form ? RED : MID, s); }
      if (!still) { var t0 = performance.now(); tick = function (t) { var e = t - t0, a = Math.min(1, e / 1500); for (var i = 0; i < 3240; i++) { var f = Math.floor(i / 1080), x; if (f === 0) { x = bx[i] + Math.sin(t / 1500 + hash(i + 12) * 1.5) * w * .16 * a; if (x < 0) x = -x; if (x > w) x = 2 * w - x; } else if (f === 1) { x = (bx[i] + e * .012) % w; if (e > 1500) { if (x < 1) { TX[i] = x0 + x; jump(i); } } } else x = bx[i] + Math.sin(t / 2400 + hash(i + 2) * 40) * 5 * a; TX[i] = x0 + Math.max(0, Math.min(w, x)); if (e > 2200) jump(i); } return true; }; }
      over = function () { nm.forEach(function (n, f) { txt(n, x0, f * bh + lab / 2 - 1, 'left', f === form ? '#FF5A55' : '#B9B09E'); }); };
    },
    age: function () {
      var yrs = [38, 17, 35, 15], A = [0, 38, 55, 90, 105], w = W * .92 / 38, u = Math.min(w / 5.2, (bot() - (small ? 110 : 160)) / 4 / 11), x0 = W * .04, bh = (bot() - (small ? 24 : 40)) / 4;
      for (var i = 0; i < N; i++) { var y = Math.floor(i / 40), k = i % 40; if (y >= 105) { hide(i); continue; } var f = y < 38 ? 0 : y < 55 ? 1 : y < 90 ? 2 : 3, c = y - A[f]; put(i, x0 + c * w + k % 4 * u, (small ? 34 : 50) + f * bh + Math.floor(k / 4) * u, f % 2 ? RED : IV, Math.max(1.3, u * .74)); }
      over = function () { ['Manchester, upper middle class', 'Manchester, workers', 'Liverpool, the better off', 'Liverpool, workers'].forEach(function (n, f) { txt(n + ': ' + yrs[f], x0, (small ? 21 : 32) + f * bh, 'left', f % 2 ? '#FF5A55' : '#F1E7D2'); }); };
    },
    poles: function () {
      var cx = W / 2, cy = (bot() + 6) / 2, Rr = Math.min(W * .44, bot() * .43), la = new Float32Array(N), lo = new Float32Array(N), i, cap = .04 + pile / 100 * .9, s = small ? 2 : 3, tl = -.32;
      for (i = 0; i < N; i++) { la[i] = 1 - 2 * (i + .5) / N; lo[i] = i * 2.39996; }
      function turn(w, go) { for (var i = 0; i < N; i++) { var z = la[i], r = Math.sqrt(1 - z * z), x = Math.cos(lo[i] + w) * r, d = Math.sin(lo[i] + w) * r, y = z * Math.cos(tl) - d * Math.sin(tl) * -1, f = d * Math.cos(tl) + z * Math.sin(tl) * -1, far = f < 0, col = z > 1 - cap ? IV : z < cap - 1 ? RED : DIM; TX[i] = cx + x * Rr; TY[i] = cy - y * Rr; TS[i] = far ? s * .55 : s; if (far) { TC[i * 3] = col[0] * .38; TC[i * 3 + 1] = col[1] * .38; TC[i * 3 + 2] = col[2] * .38; } else paint(i, col); if (go) jump(i); } }
      turn(0); if (!still) { var t0 = performance.now(); tick = function (t) { turn((t - t0) / 7000, t - t0 > 2600); return true; }; }
    },
    rich: function () { var cols = 80, u = Math.min(W * .92 / cols, (bot() - 70) / 58), x0 = (W - u * 79) / 2, y0 = small ? 34 : 50; for (var i = 0; i < N; i++) { var r = Math.floor(i / cols); put(i, x0 + i % cols * u, y0 + (r + (i < 454 ? 0 : 3)) * u, i < 454 ? RED : IV, Math.max(1.4, u * .72)); if (i >= 454 && i < 480) put(i, x0 + (i - 454) * u, y0 + 57 * u, IV, Math.max(1.4, u * .72)); } over = function () { txt('£11,077,238 to 107 people', x0, y0 - (small ? 16 : 22), 'left', '#FF5A55'); txt('£94,358,500 to 332,324 people', x0, y0 + 58 * u + 14, 'left', '#F1E7D2'); }; },
    room: function () {
      var two = tenants === 26, rooms = two ? 2 : 1, each = tenants / rooms, i, sd = Math.min(W * (two ? .46 : .8), (bot() - 30) * (two && small ? .62 : .98)), gap = W * .03, x0 = two ? (W - sd * 2 - gap) / 2 : (W - sd) / 2, y0 = 8 + (bot() - 14 - sd) / 2, cols = 6, rws = 3, cw = (sd - 12) / cols, ch = (sd - 12) / rws, k = Math.min(cw / 7.4, ch / 19.6), wl = 1600;
      for (i = 0; i < N; i++) {
        if (i < tenants * 100) { var p = Math.floor(i / 100), rm = Math.floor(p / each), a = p % each, c = a % cols, r = Math.floor(a / cols), l = lying(i % 100), left = each - r * cols, sh = left < cols ? (cols - left) / 2 * cw : 0; put(i, x0 + rm * (sd + gap) + 6 + sh + c * cw + (cw - 8 * k) / 2 + l[0] * k, y0 + 6 + (r + (rws - Math.ceil(each / cols)) / 2) * ch + (ch - 18 * k) / 2 + l[1] * k, IV, Math.max(1.6, k * .86)); }
        else if (i >= N - wl) { var j = i - (N - wl), q = j % 800, rr = two && j >= 800 ? 1 : 0, e = Math.floor(q / 200), t = (q % 200) / 200 * sd, b = !two && j >= 800 ? 2 : 0; if (e === 2 && t > sd * .42 && t < sd * .58) { hide(i); continue; } put(i, x0 + rr * (sd + gap) + (e === 0 || e === 2 ? t : e === 1 ? sd + b : -b), y0 + (e === 1 || e === 3 ? t : e === 0 ? -b : sd + b), RED, 2.2); }
        else hide(i);
      }
    },
    navvy: function () {
      var S_ = [[.18, .22, 'railway'], [.80, .30, 'drains'], [.24, .76, 'brickfield'], [.76, .78, 'lime kiln'], [.50, .48, 'reservoir']], at = 0, r = Math.min(W, bot()) * (small ? .15 : .16), i;
      function pt(k) { return [S_[k][0] * W, S_[k][1] * (bot() - 10) + 10]; }
      function lay(only) { var p = pt(at), n = N - 600; for (var i = 0; i < N; i++) { if (i < 600) { if (only) continue; var k = Math.floor(i / 120), q = pt(k), a = i % 120 / 120 * 6.283; put(i, q[0] + Math.cos(a) * r, q[1] + Math.sin(a) * r, RED, small ? 1.8 : 2.4); } else { var j = i - 600, d = Math.sqrt(hash(i)) * r * .9, b = hash(i + 60) * 6.283; put(i, p[0] + Math.cos(b) * d, p[1] + Math.sin(b) * d, IV, small ? 1.7 : 2.3); } } }
      lay(); if (!still) { var nx = performance.now() + 2600, o = [1, 2, 4, 3, 0], c = 0; tick = function (t) { if (t > nx) { nx = t + 2900; at = o[c++ % 5]; lay(true); } return true; }; }
      over = function () { S_.forEach(function (s, k) { var p = pt(k); txt(s[2], p[0], p[1] + r + 13, 'center', k === at ? '#F1E7D2' : '#8C8474'); }); };
    },
    crisis: function () {
      var cols = 5, gw = W * .92 / cols, top = small ? 56 : 90, gh = (bot() - top - 4) / 4, k = Math.min(gw, gh) * .44 / Math.sqrt(216), left = 20, i; function lay(v) { for (var i = 0; i < N; i++) { var c = Math.floor(i / 216), p = spiral(i % 216, k); put(i, W * .04 + (c % cols + .5) * gw + p[0], top + (Math.floor(c / cols) + .5) * gh + p[1], c + (i % 216) / 216 < v ? GOLD : GONE, Math.max(1.4, k * 1.15)); } }
      if (still) { left = 0; lay(0); } else { lay(20); var t0 = performance.now(), done = false; tick = function (t) { var v = 20 * Math.max(0, Math.min(1, 1 - (t - t0 - 2200) / 13000)); left = v; if (!done) for (var i = 0; i < N; i++) paint(i, Math.floor(i / 216) + (i % 216) / 216 < v ? GOLD : GONE); done = v === 0; return !done; }; }
      over = function () { var s = Math.floor(left * 20); head(left >= 1 ? '£' + Math.floor(left) : s > 0 ? s + (s === 1 ? ' shilling' : ' shillings') : '£0', top - (small ? 28 : 46), left > 0 ? '#F1E7D2' : '#FF5A55'); };
    },
    prison: function () {
      var V = [1068, 1112, 1473, 1828], nm = ['family', 'prisoner', 'soldier', 'sailor'], cw = W * .92 / 4, u = Math.min(cw * .74 / 20, (bot() - 64) / 72), x0 = W * .04 + (cw - 19 * u) / 2, y1 = bot() - 26, A = [0, 841, 1717, 2877, 4317]; for (var i = 0; i < N; i++) { var f = 0; while (f < 3 && i >= A[f + 1]) f++; var k = i - A[f]; if (i >= 4317) { hide(i); continue; } put(i, x0 + f * cw + k % 20 * u, y1 - Math.floor(k / 20) * u, f ? RED : IV, Math.max(1.4, u * .74)); }
      over = function () { V.forEach(function (v, f) { var x = x0 + f * cw + 9.5 * u, n = Math.ceil((A[f + 1] - A[f]) / 20); txt(nm[f], x, y1 + 18, 'center', f ? '#FF5A55' : '#F1E7D2'); txt(String(v).replace(/(\d)(\d{3})$/, '$1,$2'), x, y1 - n * u - 13, 'center', '#F1E7D2'); }); var y = y1 - 42.5 * u; g.strokeStyle = 'rgba(241,231,210,.55)'; g.setLineDash([4, 5]); g.beginPath(); g.moveTo(x0, y); g.lineTo(W * .96, y); g.stroke(); g.setLineDash([]); };
    },
    village: function () {
      var gy = bot() - 10, mx = W * .27, my = bot() * .42, ox = W * .82, oy = bot() * .66, i, hs = small ? 2 : 3.1, walk = [], cot = function (c) { if (!pulled || c < 5) { var a = c / 30 * 6.283 + .1, r = c % 2 ? 1 : .72; return [mx + Math.cos(a) * W * .22 * r, my + Math.sin(a) * bot() * .33 * r]; } var k = c - 5; return [ox + (k % 5 - 2) * hs * 9.2, oy + (Math.floor(k / 5) - 2) * hs * 9.4]; };
      for (i = 0; i < N; i++) {
        if (i < 1500) { var c = Math.floor(i / 50), k = i % 50, p = cot(c), x, y; if (k < 35) { x = k % 7 - 3; y = Math.floor(k / 7); } else { var t = k - 35; y = t < 7 ? -1 : t < 12 ? -2 : -3; x = t < 7 ? t - 3 : t < 12 ? t - 9 : t - 13; } put(i, p[0] + x * hs * 1.05, p[1] + y * hs * 1.05 - hs, IV, hs * .8); }
        else if (i < 1900) { var j = i - 1500; put(i, mx + (j % 25 - 12) * hs * 1.15, my + (Math.floor(j / 25) - 8) * hs * 1.15, RED, hs * .86); }
        else if (i < 2140) walk.push(i); else { var z = 0, fx, fy; do { fx = 5 + hash(i * 3 + z) * W * .60; fy = 8 + hash(i * 3 + 1 + z * 5) * (gy - 12); z += 577; } while (Math.abs(fx - mx) < 17 * hs && Math.abs(fy - my) < 13 * hs); put(i, fx, fy, EARTH, small ? 1.5 : 2.1); }
      }
      function go(t) { walk.forEach(function (i, n) { var q = (n / walk.length * 2 + t) % 2, f = q < 1 ? q : 2 - q, tx = mx + (hash(n) - .3) * W * .22, ty = my + (hash(n + 9) - .5) * bot() * .6; put(i, ox - hs * 22 + (tx - ox + hs * 22) * f, oy + (ty - oy) * f, IV, pulled ? hs * .9 : 0); }); }
      go(0); if (pulled && !still) { var t0 = performance.now(); tick = function (t) { go((t - t0) / 16000); if (t - t0 > 2600) walk.forEach(jump); return true; }; }
      over = function () { if (pulled) txt('open village', ox, oy + hs * 30, 'center', '#F1E7D2'); txt('the estate', mx, 14, 'center'); };
    },
    ireland: function () {
      var P_ = island(), h = bot() - 16, k = Math.min(h / 1000, W * .62 / 764), x0 = W * .36 + (W * .62 - 764 * k) / 2, y0 = 8 + (h - 1000 * k) / 2, s = Math.max(1.6, k * (small ? 7 : 6.2)), lost = { 1841: 0, 1851: 840, 1861: 1246, 1866: 1430 }[eire];
      for (var i = 0; i < N; i++) { var r = (i * 1597) % N, p = P_[i]; if (r < lost && r < 525) put(i, x0 + p[0] * k, y0 + p[1] * k, [122, 90, 85], s * .85); else if (r < lost) { put(i, W * (.02 + .24 * hash(i + 3)), y0 + (h * .15 + h * .7 * hash(i + 11)), RED, s * .9); } else put(i, x0 + p[0] * k, y0 + p[1] * k, IV, s); }
      over = function () { if (eire > 1841) txt('to America', W * .02, y0 + h * .15 - 16, 'left', '#FF5A55'); };
    },
    today: function () { var cols = small ? 60 : 80, rws = N / cols, u = Math.min(W * .94 / cols, (bot() - 60) / (rws + 1)), x0 = (W - u * (cols - 1)) / 2, y0 = small ? 60 : 92; for (var i = 0; i < N; i++) put(i, x0 + i % cols * u, y0 + Math.floor(i / cols) * u, i < 1969 ? RED : wide ? IV : GONE, Math.max(1.5, u * .7)); over = function () { head(wide ? '408 million' : '186 million', y0 - (small ? 32 : 48), wide ? '#F1E7D2' : '#FF5A55'); }; }
  };

  /* ---------- hands */
  function group(attr, fn) { $$('[data-' + attr + ']').forEach(function (b) { b.addEventListener('click', function () { $$('[data-' + attr + ']').forEach(function (x) { x.setAttribute('aria-pressed', x === b); }); fn(b.getAttribute('data-' + attr)); }); }); }
  function again(id) { if (cur === id) show(id); }
  function pull() { slack = +$('#wd-slack').value; $('[data-o="slack"]').textContent = slack; $('#wd-chain').textContent = slack < 25 ? 'He can’t go far.' : slack < 60 ? 'There’s some slack in it. He can move about.' : slack < 90 ? 'He gets a long way now, and he may forget it’s there.' : 'It’s a very good job. He’s still got to turn up on Monday.'; again('chain'); }
  $('#wd-slack').addEventListener('input', pull); $('#wd-eat').addEventListener('click', function () { again('eat'); });
  $('#wd-trade').addEventListener('input', function () { auto = false; trade = +this.value; $('[data-o="trade"]').textContent = trade < 20 ? 'Crisis' : trade < 45 ? 'Slow' : trade < 75 ? 'Fair' : 'Booming'; again('army'); });
  $('#wd-pile').addEventListener('input', function () { pile = +this.value; $('[data-o="pile"]').textContent = pile; again('poles'); });
  function share(v) { shared = v; $('#wd-over').textContent = v ? 'All twenty work, 8 hours and 24 minutes each. Just as much gets done.' : 'Fourteen of them work twelve hours. Six have nothing. That’s 168 hours between them.'; again('over'); }
  var FORMS = ['Industry throws people out and pulls them back in, over and over. Boys were taken on cheap and let go once they were grown men and had to be paid like it.', 'They’re in the country, not needed on the land any more and waiting for a way into the towns. You only see how many there are when the road opens.', 'They’ve got work, but never regular work. The hours are the longest there are and the pay is the lowest. In 1867 it was mostly sewing at home.', 'At the bottom are the ones on poor relief: orphans, the sick, widows, people maimed by machines, and people who are simply old.'];
  function kind(v) { form = v; $('#wd-form').textContent = FORMS[v]; again('forms'); }
  function rooms(v) { tenants = v; $('#wd-room').textContent = v === 26 ? 'Twenty-six people, and they had two rooms.' : { 16: 'Sixteen', 10: 'Ten', 18: 'Eighteen' }[v] + ' people in one room.'; again('room'); }
  var YEARS = { 1841: '8,222,664 people live in Ireland, and a lot of them have one crop between themselves and hunger.', 1851: '6,623,985. The poor lived on potatoes, and the potatoes rotted. More than a million people died.', 1861: '5,850,309. Small farms are being cleared for cattle. The people who got away send money back so that the next one can go.', 1866: 'About five and a half million, which is what it was in 1801. Between May 1851 and July 1865, 1,591,487 people left.' };
  function year(v) { eire = v; $('#wd-eire').textContent = YEARS[v]; again('ireland'); }
  group('triple', function (v) { triple = v === '1'; again('triple'); }); group('over', function (v) { share(v === '1'); }); group('farm', function (v) { eight = v === '1'; again('farm'); }); group('union', function (v) { union = v === '1'; again('union'); }); group('form', function (v) { kind(+v); }); group('room', function (v) { rooms(+v); }); group('village', function (v) { pulled = v === '1'; again('village'); }); group('eire', function (v) { year(+v); }); group('now', function (v) { wide = v === '1'; again('today'); });
  function init() { pull(); share(false); kind(0); rooms(16); year(1841); if (still) $('[data-o="trade"]').textContent = 'Fair'; }
  var API = {};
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

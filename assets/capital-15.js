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

  /* ================ chapter 15, machinery and modern industry */
  var GONE = [34, 32, 29], spun = 16, cost = 40, wage = 50, awake = 8, miles = 8, after = false, carpet = false, whole = false, yr = 1825, save = 30, way = 'time';
  function nf(x) { return String(x).replace(/\B(?=(\d{3})+$)/g, ','); }
  function head(s, y, c) { g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillStyle = c || '#F1E7D2'; g.font = '500 ' + (small ? 28 : 46) + 'px "Invariance Orbit", Invariance Text, monospace'; g.fillText(s, W / 2, y); }
  function bot() { return H - (small ? 46 : 52); }

  /* cotton at the top, one thread to a spindle, the thread runs down */
  function threads(n) {
    var top = H * .30, end = bot() - (small ? 30 : 44), per = Math.max(8, Math.min(110, Math.floor(2600 / n))), used = Math.min(N, n * per), w = W * .9, x0 = (W - w) / 2, i, s = n > 100 ? 1.5 : small ? 2 : 2.8, sx = new Float32Array(n), cx = new Float32Array(n), u = new Float32Array(used);
    for (i = 0; i < n; i++) { sx[i] = n === 1 ? W / 2 : x0 + w * (i + .5) / n; cx[i] = W / 2 + (sx[i] - W / 2) * .72; }
    function at(i, q) { var j = Math.floor(i / per), v = q * q * .35 + q * .65; return [cx[j] + (sx[j] - cx[j]) * Math.min(1, q * 1.5), top + (end - top) * v]; }
    for (i = 0; i < N; i++) { if (i < used) { u[i] = (i % per + (n > 20 ? hash(Math.floor(i / per) * 7 + 1) : .5)) / per; var p = at(i, u[i]); put(i, p[0], p[1], IV, s); } else { var r = Math.sqrt(hash(i)) , a = hash(i + 77) * 6.283, big_ = Math.sqrt((N - used) / N); put(i, W / 2 + Math.cos(a) * r * W * (.16 + .26 * big_), top * .62 + Math.sin(a) * r * top * .46 * (.35 + .65 * big_), hash(i + 5) < .5 ? MID : [196, 188, 170], small ? 1.8 : 2.4); } }
    if (!still) { var t0 = performance.now(), last_ = 0; tick = function (t) { var d = last_ ? Math.min(50, t - last_) : 16; last_ = t; for (var i = 0; i < used; i++) { u[i] += d * .00011 * (n === 1 ? 1 : 1.7); var p; if (u[i] >= 1) { u[i] -= 1; p = at(i, u[i]); TX[i] = p[0]; TY[i] = p[1]; jump(i); } else { p = at(i, u[i]); TX[i] = p[0]; TY[i] = p[1]; if (t - t0 > 1800) jump(i); } } return true; }; }
    over = function () { g.fillStyle = '#FF3038'; if (n < 40) for (var i = 0; i < n; i++) { g.fillRect(sx[i] - 2, end, 4, small ? 14 : 22); g.fillRect(sx[i] - 6, end + (small ? 5 : 8), 12, 3); } else g.fillRect(x0, end + 4, w, 4); txt(n === 1 ? 'one thread, one spindle' : n + ' spindles at once', W / 2, end + (small ? 28 : 42), 'center', '#F1E7D2'); };
  }
  function blocks(col) { var u = Math.min(W * .92 / 176, (H - 130) / 44), x0 = (W - u * 175) / 2, y0 = (H - 26 - u * 43) / 2 + 14; for (var i = 0; i < N; i++) { var d = Math.floor(i / 160), k = i % 160; put(i, x0 + (d % 9 * 20 + k % 16) * u, y0 + (Math.floor(d / 9) * 16 + Math.floor(k / 16)) * u, col(d, k, i), Math.max(1.5, u * .72)); } return { y: y0, u: u, end: y0 + 44 * u }; }

  /* the cotton trade, 1815 to 1863, from Marx's own list: g good, b bad, m some of both */
  var TRADE = '1815b Depression.|1816b Depression.|1817b Depression.|1818b Depression.|1819b Depression.|1820b Depression.|1821b Depression.|1822g Prosperity.|1823g Prosperity.|1824g The laws against unions go. Factories spread everywhere.|1825b Crisis.|1826b Great misery, and riots among the factory workers.|1827g A slight improvement.|1828g Many more power-looms, and more exports.|1829g Exports beat every year before.|1830b Glutted markets, great distress.|1831b Continued depression.|1832b Continued depression.|1833b Continued depression.|1834g More factories and machines, and not enough hands.|1835g Great prosperity. The hand-loom weavers starve.|1836g Great prosperity.|1837b Depression and crisis.|1838b Depression and crisis.|1839g Revival.|1840b Great depression, riots, and the army called out.|1841b Frightful suffering among the factory workers.|1842b The owners lock the workers out. Crowds stream into the towns and soldiers drive them back.|1843b Great misery.|1844g Revival.|1845g Great prosperity.|1846m Better at first, then worse.|1847b Crisis. Wages are cut by 10% and more.|1848b Still down. Manchester is under military protection.|1849g Revival.|1850g Prosperity.|1851b Falling prices, low wages, frequent strikes.|1852g It starts to improve. The strikes go on.|1853g Exports rise. Eight months of strike and great misery at Preston.|1854m Prosperity, and glutted markets.|1855b News of failures from America and the East.|1856g Great prosperity.|1857b Crisis.|1858g Improvement.|1859g Great prosperity, more factories.|1860g The peak. The markets are so full that they won’t be cleared by 1863.|1861m Good for a while, then the American Civil War.|1862b The cotton famine.|1863b Complete collapse.'.split('|').map(function (x) { return [+x.slice(0, 4), x[4], x.slice(6)]; });

  var SC = {
    hand: function () { threads(1); }, jenny: function () { threads(spun); },
    byhand: function () { var b = blocks(function () { return IV; }); over = function () { head('27,000 hours', b.y - (small ? 24 : 44)); txt('each block is a thousand hours', W / 2, b.end + 14); }; },
    bymule: function () { var b = blocks(function (d, k) { return d === 13 && k % 16 > 4 && k % 16 < 11 && k > 47 && k < 112 ? RED : GONE; }); over = function () { head('150 hours', b.y - (small ? 24 : 44), '#FF5A55'); txt('the same cotton', W / 2, b.end + 14); }; },
    price: function () {
      var top = small ? 30 : 46, end = bot() - 26, v = (end - top) / 130, a = W * .13, bw = W * .30, x2 = W * .57, su = bw / 21, i, s = Math.max(1.4, Math.min(v, su) * .7);
      for (i = 0; i < N; i++) { if (i < 2100) { var r = Math.floor(i / 21); put(i, a + i % 21 * su, end - (r + .5) * v, r < wage ? IV : RED, s); } else { var j = i - 2100, q = Math.floor(j / 17); if (q >= 130) { put(i, x2 + bw / 2, end, OFF, 0); continue; } put(i, x2 + j % 17 * bw / 17, end - (Math.min(q, cost) + .5) * v, q < cost ? MID : OFF, q < cost ? s : 0); } }
      over = function () { g.strokeStyle = '#F1E7D2'; g.lineWidth = 1; g.setLineDash([4, 5]); [wage, 100].forEach(function (z) { g.beginPath(); g.moveTo(a - 8, end - z * v); g.lineTo(x2 + bw + 8, end - z * v); g.stroke(); }); g.setLineDash([]); txt('the work it replaces', a + bw / 2, end + 17); txt('the machine', x2 + bw / 2, end + 17); txt('wages', x2 + bw + 10, end - wage * v - 11, 'right', '#F1E7D2', small ? 12 : 14); txt('all the work', x2 + bw + 10, end - 100 * v - 11, 'right', '#F1E7D2', small ? 12 : 14); };
    },
    family: function () {
      var u = Math.min(W * .92 / 162, (H - 170) / 52), x0 = (W - u * 161) / 2, y1 = (H - 30 - u * 48 - 70) / 2 + 10, y2 = y1 + u * 24 + (small ? 50 : 70);
      for (var i = 0; i < N; i++) { var b = Math.floor(i / 864), k = i % 864, c = k % 36, r = Math.floor(k / 36), bx = b ? (b - 1) * 42 : 63; put(i, x0 + (bx + c) * u, (b ? y2 : y1) + (23 - r) * u, r < (b ? 4 : 12) ? IV : RED, Math.max(1.3, u * .7)); }
      over = function () { txt('before: his day feeds the family', W / 2, y1 + 24 * u + 14); txt('after: four days, four wages', W / 2, y2 + 24 * u + 14); };
    },
    awake: function () { var u = Math.min(W * .9 / 104, (H - 120) / 111), w = 104 * u, x0 = (W - w) / 2, base = bot() - 22; for (var i = 0; i < N; i++) { var q = Math.floor(i / 36), k = i % 36, c = Math.floor(q / awake), r = q % awake; put(i, x0 + (c * 7 + k % 6) * u, base - (r * 7 + Math.floor(k / 6)) * u, RED, Math.max(1.4, u * .72)); }
      over = function () { txt('year 1', x0, base + 20, 'left'); txt(awake === 8 ? 'year 15' : 'year 8', x0 + (awake === 8 ? 104 : 55) * u, base + 20, 'right'); txt(awake + ' hours a day', x0, base - awake * 7 * u - 10, 'left', '#F1E7D2'); }; },
    speed: function () {
      var u = W * .84 / 216, x0 = W * .09, top = small ? 26 : 44, v = (bot() - 6 - top) / 20, row = function (m) { var r = Math.min(19, Math.floor(m)), f = Math.min(1, m - r); return [x0 + (r % 2 ? 1 - f : f) * 215 * u, top + (r + .5) * v]; };
      for (var i = 0; i < N; i++) { var p = row((i % 216 + .5) / 216 + Math.floor(i / 216)); put(i, p[0], p[1], Math.floor(i / 216) < miles ? RED : GONE, Math.max(1.5, Math.min(3.4, v * .3))); }
      var at = miles; if (!still) tick = function (t) { at = t / 14000 % 1 * miles; return true; };
      over = function () { var p = row(at); g.fillStyle = '#FFFFFF'; g.beginPath(); g.arc(p[0], p[1], small ? 5 : 7, 0, 7); g.fill(); for (var r = 4; r < 20; r += 5) txt(r + 1, x0 - 10, top + (r + .5) * v, 'right', r < miles ? '#F1E7D2' : '#6B665B', small ? 12 : 14); };
    },
    factory: function () {
      var cols = small ? 5 : 8, rws = small ? 8 : 5, top = small ? 44 : 66, gw = W * .94 / cols, gh = (bot() - 8 - top) / rws, x0 = W * .03, s = small ? 1.9 : 2.8, st = Math.min(gw * .55 / 10, gh * .42 / 6), i, bx = new Float32Array(N), kind = new Uint8Array(N);
      for (i = 0; i < N; i++) { if (i < 2720) { var m = Math.floor(i / 68), k = i % 68, cx = x0 + (m % cols + .5) * gw, cy = top + (Math.floor(m / cols) + .56) * gh; if (k < 60) put(i, cx + (k % 10 - 4.5) * st, cy + (Math.floor(k / 10) - 2.5) * st, RED, s); else put(i, cx + (k % 2 - .5) * s * 1.7, cy + st * 4.7 + Math.floor((k - 60) / 2) * s * 1.5, IV, s * 1.5); kind[i] = k < 60 ? 1 : 2; } else if (i < 2720 + 320) { put(i, W * .03 + W * .94 * (i - 2720) / 320, top - (small ? 12 : 18), MID, s * .8); } else { var j = i - 3040, l = j % cols, q = Math.floor(j / cols) / Math.ceil((N - 3040) / cols); put(i, x0 + (l + .5) * gw - gw * .40, top - (small ? 12 : 18) + q * (gh * rws - gh * .2), MID, s * .62); } bx[i] = TX[i]; }
      if (!still) { var t0 = performance.now(); tick = function (t) { var a = Math.min(1, (t - t0) / 2500), d = Math.sin(t / 420) * gw * .10 * a, e = Math.sin(t / 420 - .32) * gw * .10 * a; for (var i = 0; i < 2720; i++) { TX[i] = bx[i] + (kind[i] === 1 ? d : e); if (a === 1) jump(i); } return true; }; }
      over = function () { g.fillStyle = '#FF3038'; g.beginPath(); g.arc(W * .5, top - (small ? 12 : 18), small ? 9 : 13, 0, 7); g.fill(); txt('engine', W * .5 + (small ? 16 : 22), top - (small ? 28 : 42), 'left'); };
    },
    smash: function () {
      var u = Math.min(W * .9 / 71, (bot() - 30) / 59), x0 = (W - u * 71) / 2, y0 = 16, torn = function (i) { var c = i % 72, r = Math.floor(i / 72); return c > 30 + 9 * Math.sin(r * .31) + 5 * Math.sin(r * 1.7) - (r - 30) * .35; };
      function lay(cut) { for (var i = 0; i < N; i++) { var c = i % 72, r = Math.floor(i / 72), w = (c + r) % 2 ? IV : RED; if (cut && torn(i)) { var a = hash(i) * 6.283, d = Math.pow(hash(i + 31), .6); put(i, Math.max(6, Math.min(W - 6, W * .72 + Math.cos(a) * d * W * .30 + (hash(i + 9) - .5) * 30)), bot() - 10 - Math.pow(hash(i + 13), 2.2) * H * .42 * (1 - Math.abs(Math.cos(a) * d) * .7), hash(i + 3) < .5 ? w : MID, u * .5); } else put(i, x0 + c * u, y0 + r * u, w, Math.max(1.6, u * .7)); } }
      if (still) lay(true); else { lay(false); var t0 = performance.now(), done = false; tick = function (t) { if (!done && t - t0 > 2600) { done = true; lay(true); } return !done; }; }
    },
    weavers: function () {
      var cols = small ? 60 : 80, rws = Math.ceil(N / cols), top = 14, dx = W * .94 / cols, dy = (bot() - top - 8) / rws, i, gone = function (f) { for (var i = 0; i < N; i++) paint(i, hash(i * 3 + 1) < f ? GONE : IV); };
      for (i = 0; i < N; i++) put(i, W * .03 + (i % cols + .2 + .6 * hash(i)) * dx, top + (Math.floor(i / cols) + .2 + .6 * hash(i + 50)) * dy, IV, small ? 2 : 3); if (still) { gone(.6); return; } var t0 = performance.now(); tick = function (t) { var f = Math.max(0, Math.min(.985, (t - t0 - 1500) / 16000)); gone(f); return f < .985; };
    },
    strike: function () { var u = Math.min(W * .92 / 50, (bot() - 60) / 30), x0 = (W - u * 49) / 2, y0 = (H - 40 - u * 29) / 2 + 18; for (var i = 0; i < N; i++) { if (i < 1500) put(i, x0 + i % 50 * u, y0 + Math.floor(i / 50) * u, after && (i % 50 + Math.floor(i / 50)) % 2 ? GONE : IV, u * .52); else put(i, x0 + i % 50 * u, y0 + Math.floor(i / 50) % 30 * u, OFF, 0); } over = function () { head(after ? '750 men' : '1,500 men', y0 - (small ? 26 : 40), after ? '#FF5A55' : '#F1E7D2'); }; },
    carpet: function () {
      var u = W * .9 / 119, x0 = W * .05, y0 = H * .30, i; for (i = 0; i < N; i++) { var c = Math.floor(i / 36), r = i % 36; put(i, x0 + c * u, y0 + r * u, c < 60 ? MID : carpet && c < 90 ? RED : IV, Math.max(1.4, u * .7)); }
      over = function () { var y = y0 + 36 * u + 20, f = small ? 12 : 16; txt('£3,000 raw material', x0 + 30 * u, y, 'center', '#B9B09E', f); if (carpet) { txt('£1,500', x0 + 75 * u, y, 'center', '#FF5A55', f); txt('machines', x0 + 75 * u, y + f + 4, 'center', '#FF5A55', f); txt('£1,500', x0 + 105 * u, y, 'center', '#F1E7D2', f); txt('wages', x0 + 105 * u, y + f + 4, 'center', '#F1E7D2', f); } else txt('£3,000 wages', x0 + 90 * u, y, 'center', '#F1E7D2', f); var d = W * .9 / 50, yy = y + (small ? 44 : 66); for (var i = 0; i < 100; i++) { g.fillStyle = carpet && i % 50 >= 25 ? '#3A3731' : '#F1E7D2'; g.beginPath(); g.arc(x0 + (i % 50 + .5) * d, yy + Math.floor(i / 50) * d * 1.3, d * .3, 0, 7); g.fill(); } txt(carpet ? '50 at work, 50 sent away' : '100 carpet-makers', W / 2, yy + d * 1.3 + 26, 'center', '#F1E7D2', f); };
    },
    wheel: function () {
      var cx = W / 2, cy = (H - 26) / 2, Rr = Math.min(W * .42, (H - 100) * .46), rr = new Float32Array(N), aa = new Float32Array(N), s = Math.max(1.6, Rr / 88), i;
      for (i = 0; i < N; i++) { var a, r; if (i < 2400) { a = (i % 240) / 240 * 6.2832; r = .66 + Math.floor(i / 240) * .024; } else if (i < 3360) { var j = i - 2400, t = Math.floor(j / 60); a = t / 16 * 6.2832 + (j % 10 - 4.5) * .0245; r = .91 + Math.floor(j % 60 / 10) * .02; } else if (i < 3960) { var q = i - 3360, l = Math.floor(q / 100); r = .22 + Math.floor(q % 100 / 5) * .0225; a = l / 6 * 6.2832 + (q % 5 - 2) * .024 / r; } else { var z = i - 3960; a = z % 60 / 60 * 6.2832; r = .10 + Math.floor(z / 60) * .022; } rr[i] = r * Rr; aa[i] = a; }
      function turn(w, go) { for (var i = 0; i < N; i++) { var x = cx + Math.cos(aa[i] + w) * rr[i]; TS[i] = s; TX[i] = x; TY[i] = cy + Math.sin(aa[i] + w) * rr[i]; paint(i, x < cx ? IV : RED); if (go) jump(i); } }
      turn(0); if (!still) { var t0 = performance.now(); tick = function (t) { turn((t - t0) / 6500, t - t0 > 2200); return true; }; } over = function () { var y = cy + Rr + (small ? 20 : 26); txt('the machine', cx - 14, y, 'right', '#F1E7D2'); txt('owned by capital', cx + 14, y, 'left', '#FF5A55'); };
    },
    cycle: function () {
      var u = W * .92 / 49, x0 = W * .04, mid = (bot() - 20) / 2 + 6, v = Math.min(u * .5, (bot() - 70) / 100); for (var i = 0; i < N; i++) { var c = Math.floor(i / 88), k = i % 88; if (c > 48) { put(i, x0, mid, OFF, 0); continue; } var q = TRADE[c], r = Math.floor(k / 2), x = x0 + (c + .28 + (k % 2) * .42) * u, up = q[1] === 'g' || q[1] === 'm' && k < 44; if (q[1] === 'm') r = Math.floor((k % 44) / 2); put(i, x, mid + (up ? -1 : 1) * (r + 1.6) * v, up ? IV : RED, Math.max(1.4, Math.min(v, u * .4) * .74)); }
      over = function () { [1815, 1830, 1845, 1860].forEach(function (y) { txt(y, x0 + (y - 1814.5) * u, mid + 48 * v + 13); }); var x = x0 + (yr - 1815) * u; g.strokeStyle = '#FFFFFF'; g.lineWidth = 1.5; g.strokeRect(x, mid - 47 * v, u, 94 * v); txt(yr, Math.max(24, Math.min(W - 24, x + u / 2)), mid - 47 * v - 14, 'center', '#FFFFFF'); };
    },
    home: function () {
      var cx = W / 2, cy = (H - 30) / 2, u = small ? 4 : 5.4, i, far = []; for (i = 0; i < N; i++) { if (i < 432) put(i, cx + (i % 24 - 11.5) * u, cy + (Math.floor(i / 24) - 8.5) * u, RED, u * .62); else { var x = 0, y = 0, n = 0; do { x = 8 + hash(i * 2 + n) * (W - 16); y = 8 + hash(i * 2 + 1 + n * 7) * (bot() - 14); n += 991; } while (Math.abs(x - cx) < u * 16 && Math.abs(y - cy) < u * 13); put(i, x, y, IV, small ? 1.9 : 2.5); if (i % 48 === 0) far.push([x, y]); } }
      over = function () { g.strokeStyle = 'rgba(241,231,210,.16)'; g.lineWidth = 1; g.beginPath(); far.forEach(function (p) { g.moveTo(cx, cy); g.lineTo(p[0], p[1]); }); g.stroke(); };
    },
    whole: function () { var cols = small ? 12 : 20, rws = 240 / cols, u = Math.min(W * .94 / (cols * 8 - 2), (bot() - 14) / (rws * 5 - 2)), x0 = (W - u * (cols * 8 - 3)) / 2, y0 = (bot() - u * (rws * 5 - 3)) / 2 + 4; for (var i = 0; i < N; i++) { var m = Math.floor(i / 18), k = i % 18; put(i, x0 + (m % cols * 8 + k % 6) * u, y0 + (Math.floor(m / cols) * 5 + Math.floor(k / 6)) * u, whole ? IV : k === Math.floor(hash(m) * 18) ? RED : DIM, Math.max(1.5, u * .74)); } },
    soil: function () {
      var gy = H * .52, i, cols = 90, dx = W * .96 / cols, dy = (bot() - 6 - gy) / 48, tx = function (i) { var j = Math.floor(hash(i + 40) * 22); return [W * .5 + (j - 10.5) * W * .024 + (hash(i + 60) - .5) * W * .016, gy - 8 - hash(i + 80) * (gy - 50) * (.35 + .65 * hash(j + 7))]; };
      for (i = 0; i < N; i++) put(i, W * .02 + (i % cols + .5 + (hash(i) - .5) * .5) * dx, gy + (Math.floor(i / cols) + .5 + (hash(i + 20) - .5) * .5) * dy, [150, 118, 84], small ? 2 : 2.8);
      function take(f) { for (var i = 0; i < N; i++) if (hash(i * 7 + 3) < f) { var p = tx(i); TX[i] = p[0]; TY[i] = p[1]; paint(i, RED); } } if (still) take(.6); else { var t0 = performance.now(); tick = function (t) { var f = Math.max(0, Math.min(.64, (t - t0 - 1600) / 22000)); take(f); return f < .64; }; } over = function () { txt('town', W * .5, 16, 'center', '#FF5A55'); };
    },
    choice: function () {
      var cols = small ? 2 : 5, rws = 10 / cols, u = Math.min(W * .94 / (cols * 29 - 5), (bot() - 70) / (rws * 23 - 5)), x0 = (W - u * (cols * 29 - 6)) / 2, y0 = (small ? 44 : 66) + (bot() - 70 - u * (rws * 23 - 5)) / 2, out_ = Math.round(save / 10); if (small) { cols = 4; rws = 3; u = Math.min(W * .94 / 111, (bot() - 50) / 64); x0 = (W - u * 110) / 2; y0 = 44; }
      for (var i = 0; i < N; i++) { var m = Math.floor(i / 432), k = i % 432, c = k % 24, r = Math.floor(k / 24); put(i, x0 + (m % cols * 29 + c) * u, y0 + (Math.floor(m / cols) * 23 + r) * u, way === 'time' ? (r + .5) / 18 < save / 100 ? IV : RED : way === 'people' ? m >= 10 - out_ ? GONE : RED : RED, Math.max(1.3, u * .72)); }
      over = function () { head(way === 'time' ? hrs(40 - save * .4) + ' hours a week' : way === 'people' ? out_ + (out_ === 1 ? ' goes' : ' go') : '+' + Math.round(100 * save / (100 - save)) + '% goods', y0 - (small ? 22 : 40)); };
    }
  };

  /* ---------- hands */
  function group(attr, fn) { $$('[data-' + attr + ']').forEach(function (b) { b.addEventListener('click', function () { $$('[data-' + attr + ']').forEach(function (x) { x.setAttribute('aria-pressed', x === b); }); fn(b.getAttribute('data-' + attr)); }); }); }
  function again(id) { if (cur === id) show(id); }
  group('spun', function (v) { spun = +v; again('jenny'); }); group('awake', function (v) { awake = +v; again('awake'); }); group('miles', function (v) { miles = +v; again('speed'); });
  group('after', function (v) { after = v === '1'; again('strike'); }); group('carpet', function (v) { carpet = v === '1'; again('carpet'); }); group('whole', function (v) { whole = v === '1'; again('whole'); });
  function price() { cost = +$('#wd-cost').value; wage = +$('#wd-wage').value; $('[data-o="cost"]').textContent = cost; $('[data-o="wage"]').textContent = wage; $('#wd-price').textContent = cost >= 100 ? 'It takes as much work to make as it saves, or more. Nobody gains by it.' : cost > wage ? 'It would save ' + (100 - cost) + ' hours of work. He won’t buy it, because the wages are cheaper.' : cost === wage ? 'It saves ' + (100 - cost) + ' hours of work, but it costs him the same as the wages. He may as well leave it.' : 'It saves ' + (100 - cost) + ' hours of work and costs less than the wages. He buys it.'; again('price'); }
  ['cost', 'wage'].forEach(function (k) { $('#wd-' + k).addEventListener('input', price); });
  function year(y) { yr = y; $('#wd-yr').value = y; $('[data-o="yr"]').textContent = y; $('#wd-year').textContent = TRADE[y - 1815][2]; again('cycle'); } $('#wd-yr').addEventListener('input', function () { year(+this.value); });
  cv.addEventListener('click', function (e) { if (cur !== 'cycle') return; var y = 1815 + Math.floor((e.clientX - cv.getBoundingClientRect().left - W * .04) / (W * .92 / 49)); if (y >= 1815 && y <= 1863) year(y); });
  function choose() { save = +$('#wd-save').value; $('[data-o="save"]').textContent = save + '%'; var n = Math.round(save / 10); $('#wd-choice').textContent = way === 'time' ? 'All ten stay. They make as much as before, and each of them gets ' + hrs(save * .4) + ' hours a week back.' : way === 'people' ? (n === 1 ? 'One of the ten loses the job.' : 'Of the ten, ' + n + ' lose their jobs.') + ' The others work 40 hours, as before, and the owner keeps ' + (n === 1 ? 'one wage.' : n + ' wages.') : 'All ten stay and work 40 hours. There’s ' + Math.round(100 * save / (100 - save)) + '% more to sell, and it belongs to the owner.'; again('choice'); }
  group('way', function (v) { way = v; choose(); }); $('#wd-save').addEventListener('input', choose);
  function init() { price(); year(1825); choose(); }
  var API = { trade: TRADE };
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

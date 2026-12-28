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


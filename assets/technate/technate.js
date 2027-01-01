/* Technate: the page. The workings are in sim.js, the writing in words.js, the picture in draw.js. */
(function () {
  'use strict';
  var R = document.documentElement, B = document.body;
  try { var ui = JSON.parse(localStorage.getItem('tia-ui') || '{}'), th = new URLSearchParams(location.search).get('theme') || ui.theme; if (th === 'contrast') R.setAttribute('data-hc', ''); } catch (e) {}
  var hc = R.hasAttribute('data-hc'), still = matchMedia('(prefers-reduced-motion: reduce)').matches, Z = window.TechnateSim, W = window.TechnateWords, $ = function (i) { return document.getElementById(i); };
  var cv = $('cv'), draw = window.TechnateDraw(cv, hc), L = $('L'), ord = $('ord'), slip = $('slip'), mid = $('mid'), KEY = 'tia-technate', S = null, queue = [], shown = '', small = function () { return innerWidth <= 900; };
  if (draw) draw.map(cv.dataset.map); var bt = window.TechnateBattle($('bt'), hc), BR = { x: 0, y: 0, r: 1 };
  var esc = function (s) { return String(s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); };

  // numbers
  var PRE = [[1e30, 'quetta'], [1e27, 'ronna'], [1e24, 'yotta'], [1e21, 'zetta'], [1e18, 'exa'], [1e15, 'peta'], [1e12, 'tera'], [1e9, 'giga'], [1e6, 'mega'], [1e3, 'kilo'], [1, '']];
  function sig(x) { return x >= 100 ? Math.round(x).toLocaleString('en') : x >= 10 ? x.toFixed(1) : x.toFixed(2); }
  function pow10(x) { var e = Math.floor(Math.log(x) / Math.LN10 + 1e-9); return (x / Math.pow(10, e)).toFixed(1) + ' × 10' + String(e).replace(/\d/g, function (d) { return '⁰¹²³⁴⁵⁶⁷⁸⁹'[d]; }); }
  function unit(x, u) { if (x >= 1e33) return pow10(x) + ' ' + u + 's'; for (var i = 0; i < PRE.length; i++) if (x >= PRE[i][0]) return sig(x / PRE[i][0]) + ' ' + PRE[i][1] + (PRE[i][1] ? u : u) + 's'; return sig(Math.max(0, x)) + ' ' + u + 's'; }
  var jl = function (x) { return unit(x, 'joule'); }, wt = function (x) { return unit(x, 'watt'); };
  function num(x) { if (x < 1e4) return Math.floor(x).toLocaleString('en'); var N = [[1e12, 'trillion'], [1e9, 'billion'], [1e6, 'million']]; if (x >= 1e15) return pow10(x); for (var i = 0; i < 3; i++) if (x >= N[i][0]) return sig(x / N[i][0]) + ' ' + N[i][1]; return Math.round(x).toLocaleString('en'); }
  function usd(x) { return x < 0 ? '−' + usd(-x) : x >= 1e4 ? '$' + Math.round(x).toLocaleString('en') : '$' + x.toFixed(2); }
  function cents(p) { var c = p * 100; return (c >= 10 ? c.toFixed(1) : c >= 1 ? c.toFixed(2) : c.toPrecision(2).replace(/0+$/, '').replace(/e.*/, '')) + '¢'; }
  function secs(s) { return s < 90 ? Math.ceil(s) + ' seconds' : s < 5400 ? Math.round(s / 60) + ' minutes' : 'hours'; }

  // the count, every figure of it
  var nEl = $('n'), cells = [], nLen = 0, nW = 0, hide = null;
  function count(J) {
    var s = J < 1e15 ? String(Math.floor(J)) : BigInt(Math.floor(J)).toString(), len = s.length, i;
    if (len !== nLen || innerWidth !== nW) {
      nLen = len; nW = innerWidth; nEl.textContent = ''; cells = []; var gr = null;
      for (i = 0; i < len; i++) { if (!gr || (len - i) % 3 === 0) { gr = document.createElement('span'); nEl.appendChild(gr); nEl.appendChild(document.createTextNode(' ')); } var c = document.createElement('i'); gr.appendChild(c); cells.push(c); }
      var wide = innerWidth - (small() ? 32 : 48), G = Math.ceil(len / 3), first = len % 3 || 3, rows = small() ? (G <= 3 ? 1 : G <= 7 ? 2 : G <= 12 ? 3 : G <= 18 ? 4 : 5) : (G <= 7 ? 1 : 2), per = rows === 1 ? first * .84 + (G - 1) * 2.8 : Math.ceil(G / rows) * 2.8, cap = small() ? 76 : Math.min(132, innerHeight * .15); per += .08;
      nEl.style.fontSize = Math.min(cap, wide / per).toFixed(1) + 'px';
    }
    for (i = 0; i < len; i++) if (cells[i].textContent !== s[i]) cells[i].textContent = s[i];
  }
  function compare(J) { var a = W.scale, i = 0; while (i + 1 < a.length && J >= a[i + 1][0] * .999) i++; return J < 50 ? 'Joules. None yet.' : 'joules. <b>' + a[i][1] + '</b>' + (J / a[i][0] >= 2 && i < a.length - 1 && a[i][0] < 1e60 ? ' ' + (J / a[i][0] >= 1000 ? num(J / a[i][0]) : Math.floor(J / a[i][0])) + ' times over.' : ''); }

  // paper
  function stop(t) { return esc(t).replace(/\b(STOP|QUERY)\b/g, '<s>$1</s>'); }
  function paper(id) {
    var d = W.docs[id]; if (!d) return ''; var k = d[0], h = '<div class="pp ' + k + (id === 'sheet' ? ' all' : '') + '"><h3>' + esc(d[1]) + '</h3>';
    if (k === 'log' || k === 'book') h += '<table>' + d[2].map(function (r) { return '<tr><td>' + esc(r[0]) + '</td><td>' + esc(r[1]) + '</td></tr>'; }).join('') + '</table>'; else h += d[2].map(function (p) { return '<p>' + (k === 'wire' ? stop(p) : esc(p)) + '</p>'; }).join('');
    return h + '</div>';
  }
  function show() {
    var q = queue.length; if (!q) return; shown = queue.shift(); var html = shown.indexOf('b:') === 0 ? fight(shown) : paper(shown);
    slip.innerHTML = html + '<div class="more">' + (queue.length ? '<button data-a="next">Next. ' + queue.length + ' waiting</button>' : '') + '<button data-a="papers">All the paper</button></div>'; slip.scrollTop = 0; slip.dataset.at = Date.now(); if (small()) { slip.classList.remove('shut'); clearTimeout(show.t); show.t = setTimeout(function () { slip.classList.add('shut'); }, html.length > 620 ? 15000 : 9000); } else slip.classList.remove('shut');
  }
  var STAR = ['Tau Ceti', 'Epsilon Eridani', '61 Cygni', 'Kapteyn’s Star', 'Ross 128', 'Wolf 1061', 'Gliese 581', 'Trappist-1', 'Fomalhaut', 'Vega', 'the far side of the Milky Way', 'the edge of Andromeda'], NTH = ['', 'Second ', 'Third ', 'Fourth ', 'Fifth ', 'Sixth '];
  function named(n) { var x = W.strikes[n % W.strikes.length], k = Math.floor(n / W.strikes.length); return (k < NTH.length ? NTH[k] : 'Another ') + x[0]; }
  function fight(s) { var i = +s.split(':')[1], x = W.strikes[i % W.strikes.length]; return '<div class="pp chalk"><h3>The fight at ' + STAR[i] + ', and what it’s named after</h3><p>' + x[0] + '</p><p>' + x[1] + '</p></div>'; }
  function paperIn() { S.ev.forEach(function (e) { if (e === 'battle') { var b = S.p4.bat; if (b && b.n <= W.strikes.length) { queue = ['b:' + (b.n - 1)]; slip.dataset.at = 0; } } else if ({ crash: 1, signed: 1, drop: 1, dark: 1, heat: 1, mercury: 1, tin: 1, drift: 1, anti: 1, nine: 1, fork: 1 }[e]) { queue = [e]; slip.dataset.at = 0; } else queue.push(e); }); S.ev.length = 0; if (queue.length > 5) queue = queue.slice(-5); if (queue.length && (!shown || Date.now() - (+slip.dataset.at || 0) > 15000)) show(); else { var n = slip.querySelector('[data-a=next]'); if (queue.length) { if (n) n.textContent = 'Next. ' + queue.length + ' waiting'; else { var m = slip.querySelector('.more'); if (m) m.insertAdjacentHTML('afterbegin', '<button data-a="next">Next. ' + queue.length + ' waiting</button>'); } } } }

  // things on the left
  var html = {}, qty = 1;
  function put(el, h, k) { if (html[k] !== h) { html[k] = h; el.innerHTML = h; } }
  function row(id, n, t, d, ok, a) { return '<button class="row" data-a="' + a + '" data-k="' + id + '" aria-disabled="' + !ok + '"><span class="c">' + n + '</span><span class="t">' + t + '</span><span class="d">' + d + '</span></button>'; }
  var NOTE1 = { hand: 'Seventy-five watts, and 3¢ a second in wages', wheel: 'Two kilowatts, as long as the creek runs', steam: '150 kilowatts', turb: '25 megawatts' };
  var NOTE2 = { hyd: 'Steady', coal: 'Steady. Smoke', wind: 'Mostly at night', sun: 'Mostly at noon', fis: 'Day and night', fus: 'Day and night', store: 'Keeps what you’d have lost' };
  function shape() { // the lasting skeleton of the left column: rebuilt only when the act, or what can be built, changes
    var s = S, k = [s.act, s.red, s.ok_wind, s.ok_sun, s.ok_fis, s.ok_fus, s.ok_store, s.nocoal, s.flat, s.reg >= 18, s.auto, s.p4 && s.p4.war, s.p4 && s.p4.anti, s.one.wheel > 0 || s.m > 14, s.one.steam > 0 || s.one.wheel > 3, s.one.turb > 0 || s.one.steam > 3, s.lines > 0 || s.J > 3000].join();
    if (k === shape.k) return; shape.k = k; html = {}; var h = '';
    if (s.act === 1) {
      h = '<div class="sec"><p class="big" id="a"></p><p class="sub" id="b"></p></div><div class="sec"><h2>A turn sells for</h2>' + (s.auto ? '<p class="sub" id="pv"></p>' : '<div class="pm"><button data-a="p-" aria-label="Lower the price">−</button><span class="v" id="pv"></span><button data-a="p+" aria-label="Raise the price">+</button></div>') + '<p class="sub" id="ph"></p>' + (s.lines > 0 || s.J > 3000 ? '<div id="ln"></div>' : '') + '</div><div class="sec" id="rows"></div>';
    } else if (s.act === 2) {
      h = '<div class="sec"><p class="big" id="a"></p><p class="sub" id="b"></p></div><div class="sec"><h2>' + (s.red ? 'Who it’s for' : 'Share, as set by Control') + '</h2><input type="range" id="sh" min="5" max="80" step="1" aria-label="Share that goes to people" ' + (s.red ? '' : 'disabled') + '><div class="ends"><span>Building more</span><span>Living</span></div><p class="sub" id="shp"></p></div>' + (s.flat ? '' : '<div class="sec low"><h2>The day</h2><canvas id="day" role="img" aria-label="A day’s supply against what’s wanted. Drag the steelworks to another time."></canvas><p class="sub" id="dayp"></p></div>') + '<div class="sec"><div class="ho"><span>Build</span><button data-a="q" data-k="1">1</button><button data-a="q" data-k="10">10</button><button data-a="q" data-k="999">All we can</button></div><div id="rows"></div></div>';
    } else if (s.act === 3) {
      h = '<div class="sec"><p class="big" id="a"></p><p class="sub" id="b"></p></div><div class="sec"><h2>The mirrors are making</h2><input type="range" id="sm" min="0" max="100" step="1" aria-label="How much of the light goes into making more mirrors"><div class="ends"><span>Light for us</span><span>More mirrors</span></div><p class="sub" id="smp"></p></div><div class="sec" id="c"></div>';
    } else {
      h = '<div class="sec"><p class="big" id="a"></p><p class="sub" id="b"></p></div><div class="sec"><h2>What a tin’s good at</h2><p class="sub" id="ptp"></p><div id="st"></div><div id="ptb"></div></div><div class="sec low" id="c" hidden></div>';
    }
    L.innerHTML = h; var r = $('sh'); if (r) { r.value = Math.round(s.sh * 100); r.oninput = function () { S.sh = r.value / 100; }; } r = $('sm'); if (r) { r.value = Math.round(s.sm * 100); r.oninput = function () { S.sm = r.value / 100; }; } if ($('day')) dayDrag($('day'));
  }
  var ST = { reach: ['Going', 'How far they get'], search: ['Looking', 'How many stars they find on the way'], copy: ['Copying', 'How fast one becomes two'], shield: ['Lasting', 'Dust, cold and bad luck kill them'], harvest: ['Mirrors', 'How fast they ring a star'], invar: ['Invariance', 'How well they keep to the sheet. Fewer go over'], force: ['Shutting down', 'How they do against the traders'], convert: ['Converting', 'Dead matter into light'] };
  function left() {
    var s = S, a = $('a'), b = $('b'); shape(); a = $('a'); b = $('b');
    if (s.act === 1) {
      put(a, usd(s.m), 'a'); var C = Z.capW(s), D = Z.demand(s), w = Z.wages(s); put(b, (s.inc >= 0 ? '+' : '') + usd(s.inc) + ' a second' + (w > .005 ? ', after ' + usd(w) + ' in wages' : ''), 'b'); put($('pv'), cents(s.p), 'pv');
      var tip = C < 1 ? 'Anything you can’t sell goes in the batteries.' : C > D * 1.15 ? '<b>You’re making more than people will buy.</b> The rest goes into the ground.' : C < D * .7 ? 'They’d buy more than you can make.' : 'It all sells.'; if (s.cr < 1) tip = '<b>Nobody’s buying.</b> They’ve been laid off. So did everybody else who laid people off.'; put($('ph'), 'You make ' + wt(C) + '. You sell ' + wt(s.sold || 0) + '. ' + tip, 'ph');
      if ($('ln')) { var lc = Z.lineCost(s); put($('ln'), '<button class="bt' + (s.m >= lc ? '' : '') + '" data-a="line" aria-disabled="' + (s.m < lc) + '">String another street<small>' + usd(lc) + '. ' + (s.lines ? s.lines + ' so far' : 'More people to sell to') + '</small></button>', 'ln'); }
      var r = ''; ['hand', 'wheel', 'steam', 'turb'].forEach(function (k) { var v = { hand: 1, wheel: s.one.wheel > 0 || s.m > 14, steam: s.one.steam > 0 || s.one.wheel > 3, turb: s.one.turb > 0 || s.one.steam > 3 }[k]; if (!v || (k === 'hand' && s.did.laid)) return; var p = Z.price(s, k); r += row(k, s.one[k], Z.ONE[k].n, NOTE1[k] + '. <b>' + usd(p) + '</b>', s.m >= p, 'buy'); }); put($('rows'), r, 'rows');
    } else if (s.act === 2) {
      put(a, big(s.E), 'a'); put(b, unitOnly(s.E) + ' in hand, and <b>' + jl(s.inc || 0) + '</b> more a second.' + (s.red ? '' : ' Control’s, strictly.'), 'b');
      put($('shp'), (s.red ? 'People get <b>' + Math.round(s.sh * 100) + '%</b> of it' : 'People get <b>' + Math.round(s.sh * 100) + '%</b>. It isn’t up to you') + '. They work ' + s.week + ' hours a week, and find out <b>' + (Z.found(s) * 60 < 10 ? (Z.found(s) * 60).toFixed(1) : Math.round(Z.found(s) * 60)) + '</b> things a minute.', 'shp');
      if ($('dayp')) { put($('dayp'), 'The steelworks runs when you say. Drag it to where there’s most going spare. <b>' + Math.round(Z.dayShare(s) * 100) + '%</b> of the spare gets used' + (s.short ? '' : '') + '.', 'dayp'); dayDraw($('day')); }
      var h = ''; ['hyd', 'coal', 'wind', 'sun', 'fis', 'fus', 'store'].forEach(function (k) { if (k === 'coal' ? s.nocoal : k !== 'hyd' && !s['ok_' + k]) return; var n = Math.max(1, Math.min(qty, Z.most(s, k))), c = Z.bulk(s, k, n); h += row(k, s.two[k], Z.TWO[k].n, NOTE2[k] + '. <b>' + jl(c) + '</b>' + (n > 1 ? ' for ' + n : ''), s.E >= c, 'buy'); }); put($('rows'), h, 'rows'); L.querySelectorAll('.ho button').forEach(function (x) { x.setAttribute('aria-pressed', +x.dataset.k === qty); });
    } else if (s.act === 3) {
      var pc = s.u * 100; put(a, pc < 1e-3 ? pow10(s.u * Z.SUN).split(' ×')[0] + '×' + pow10(s.u * Z.SUN).split('× ')[1] : pc.toFixed(pc < 1 ? 3 : 1) + '%', 'a'); put(b, pc < 1e-3 ? 'watts off the mirrors. That’s a ' + (1 / s.u > 1e9 ? num(1 / s.u) : num(1 / s.u)) + 'th of the sun.' : 'of the sun, caught', 'b');
      put($('smp'), '<b>' + jl(s.E) + '</b> in hand, ' + jl(s.inc) + ' more a second.', 'smp'); put($('c'), '<h2>' + (s.week ? s.week + ' hours a week' : 'Nobody’s counting hours') + '</h2><p class="sub">People find out <b>' + Math.round(Z.found(s) * (2 - s.sm) * 60) + '</b> things a minute. They find out more when there’s more light coming home.</p>', 'c');
    } else {
      var q4 = s.p4, tr = q4.q / (q4.p + q4.q); put(a, q4.p < 1e6 ? Math.floor(q4.p).toLocaleString('en') : pow10(q4.p).replace(' × ', '×'), 'a'); put(b, 'tins. They’ve found <b>' + num(q4.found) + '</b> stars out of ten thousand billion billion, and ringed ' + num(q4.lit) + '.' + (q4.p < 50 && s.P ? '' : ''), 'b');
      put($('ptp'), q4.pts - q4.used > 0 ? '<b>' + (q4.pts - q4.used) + '</b> to set.' : 'All set. Take one off to move it.', 'ptp');
      var z = ''; Z.STATS.forEach(function (k) { if ((k === 'force' && !q4.war) || (k === 'convert' && !q4.anti)) return; var n = q4.s[k]; z += '<div class="st"><span class="t">' + ST[k][0] + '<small>' + ST[k][1] + '</small></span><span class="q"><button data-a="s-" data-k="' + k + '" aria-label="Less ' + ST[k][0] + '">−</button><b>' + n + '</b><button data-a="s+" data-k="' + k + '" aria-label="More ' + ST[k][0] + '">+</button></span></div>'; }); put($('st'), z, 'st');
      var pc2 = Z.ptCost(s), full = q4.pts >= 20 + Math.floor(q4.won / 2); put($('ptb'), full ? '<p class="sub">That’s all there’s room for in a tin. Every second fight you win makes room for one more.</p>' : '<button class="bt" data-a="pt" aria-disabled="' + (s.E < pc2) + '">Room for one more<small>' + jl(pc2) + (s.E < pc2 ? ', in ' + secs((pc2 - s.E) / Math.max(1, s.inc)) : '') + '</small></button>', 'ptb');
      var x = ''; if (s.docs.indexOf('drift') > -1) x += '<div><h2>' + num(q4.q) + ' traders</h2><p class="sub">Tins that have started to charge each other. They’ve got <b>' + (tr * 100).toFixed(tr < .1 ? 1 : 0) + '%</b> of what’s out there, and nothing gets past them for free.' + (q4.won + q4.lost ? ' Fights won ' + q4.won + ', lost ' + q4.lost + '.' : '') + '</p></div>'; if (q4.anti) x += '<div><h2>' + (q4.conv / Z.DEAD * 100).toFixed(q4.conv / Z.DEAD > .01 ? 1 : 4) + '%</h2><p class="sub">of the dust and dead stars, turned to light</p></div>'; put($('c'), x, 'c'); $('c').hidden = !x;
    }
  }
  function big(x) { if (x >= 1e33) return pow10(x).replace(' × ', '×'); for (var i = 0; i < PRE.length; i++) if (x >= PRE[i][0]) return sig(x / PRE[i][0]); return sig(x); }
  function unitOnly(x) { if (x >= 1e33) return 'joules'; for (var i = 0; i < PRE.length; i++) if (x >= PRE[i][0]) return PRE[i][1] + 'joules'; return 'joules'; }
  function region() {
    var s = S, e = $('rg'); if (s.act !== 2 || s.dropping && !s.red) { put(e, '', 'rg'); return; }
    if (s.reg < 18) { var q = Z.REG[s.reg], rc = Z.regCost(s), ok = s.E >= rc; put(e, '<h2>' + (q[0] ? q[0] + ' ' : '') + q[1] + '</h2><button class="bt" data-a="sync" aria-disabled="' + !ok + '">Bring it in<small>' + jl(rc) + (ok ? '' : ', in ' + secs((rc - s.E) / Math.max(1, s.inc))) + '</small></button>', 'rg'); } else put(e, '<h2>Everybody’s on</h2><p class="sub">' + (s.warm > .5 ? 'The ground’s <b>' + Math.min(1, s.warm).toFixed(2) + '°</b> warmer, just from using it. We stop at one degree.' : 'One line, all the way round.') + '</p>', 'rg');
  }
  function right() {
    region(); var h = '', list = Z.open(S); list.sort(function (a, b) { return (b.big ? 1 : 0) - (a.big ? 1 : 0); });
    list.forEach(function (o) { var c = Z.cost(S, o), ok = Z.can(S, o), p = []; if (c.m) p.push(usd(c.m)); if (c.e) p.push(jl(c.e)); if (c.f) p.push(Math.ceil(c.f) + ' findings'); var pt = p.join(' and ') || 'Nothing to pay'; if (S.act > 1 && !p.length) pt = ''; if (!ok && S.act > 1) { var wa = Math.max(c.f ? (c.f - S.F) / Math.max(1e-6, Z.found(S) * (S.act === 3 ? 2 - S.sm : 1)) : 0, c.e ? (c.e - S.E) / Math.max(1, S.inc) : 0); if (wa > 0) pt += ', in ' + secs(wa); } h += '<button class="o' + (o.big ? ' bg' : '') + (ok ? ' on' : '') + '" data-a="give" data-k="' + o.id + '" aria-disabled="' + !ok + '"><span class="t">' + esc(o.t) + '</span><span class="d">' + esc(o.d) + '</span>' + (pt ? '<span class="p">' + pt + '</span>' : '') + '</button>'; });
    put(ord, (S.act > 1 ? '<p class="sub" style="margin:0 0 8px"><b>' + Math.floor(S.F).toLocaleString('en') + '</b> findings to use</p>' : '') + h, 'ord');
  }

  // the day, drawn as a strip: supply over want, and the steelworks you can move
  function dayDraw(c) {
    var k = Math.min(2, devicePixelRatio || 1), w = c.clientWidth, h = c.clientHeight; if (!w) return; if (c.width !== Math.round(w * k)) { c.width = w * k; c.height = h * k; } var g = c.getContext('2d'); g.setTransform(k, 0, 0, k, 0, 0); g.clearRect(0, 0, w, h); var o = Z.plant(S), N = 72, mx = 0, i, a = [], cs = getComputedStyle(R), ink = cs.getPropertyValue('--ink'), cre = cs.getPropertyValue('--cre'), yel = cs.getPropertyValue('--yel'), by = h - 20;
    for (i = 0; i < N; i++) { var t = i / N * 24, r = Z.caught(S, o, t); r.w = Z.inWin(S, t); a.push(r); mx = Math.max(mx, r.s, r.d); }
    for (i = 0; i < N; i++) { var q = a[i], x0 = i / N * w, bw = w / N - 1.4, H = function (v) { return v / mx * (by - 6); }; g.fillStyle = ink; g.fillRect(x0, by - H(Math.min(q.d, q.s)), bw, H(Math.min(q.d, q.s))); if (q.got > 0) { g.fillStyle = q.w ? yel : cre; g.fillRect(x0, by - H(q.d + q.got), bw, H(q.got)); } if (q.lost > 0) { g.fillStyle = cre; g.globalAlpha = .3; g.fillRect(x0, by - H(q.s), bw, H(q.lost)); g.globalAlpha = 1; } }
    g.fillStyle = yel; for (i = 0; i < N; i++) if (a[i].w) g.fillRect(i / N * w, by + 3, w / N + .5, 5); g.fillStyle = cre; g.fillRect(S.h / 24 * w - 1, 0, 2.5, by + 10); g.font = '400 14px "Invariance Text",sans-serif'; g.textBaseline = 'bottom'; g.fillText('midnight', 0, h + 2); g.textAlign = 'center'; g.fillText('noon', w / 2, h + 2); g.textAlign = 'right'; g.fillText('midnight', w, h + 2); g.textAlign = 'left';
  }
  function dayDrag(c) { var on = false, f = function (e) { var b = c.getBoundingClientRect(); S.wc = Math.max(0, Math.min(23.99, (e.clientX - b.left) / b.width * 24)); dayDraw(c); }; c.onpointerdown = function (e) { on = true; try { c.setPointerCapture(e.pointerId); } catch (x) {} f(e); }; c.onpointermove = function (e) { if (on) f(e); }; c.onpointerup = c.onpointercancel = function () { on = false; }; }

  // the handle
  var ang = .6, vel = 0, hold = false, drag = null, auto = 0, C0 = { x: 0, y: 0, r: 1 };
  function aim(e) { return Math.atan2(-(e.clientY - C0.y), e.clientX - C0.x); }
  function usable() { return S && !S.end && S.act === 1 || S && S.end === 'all' && S.endt > 26; }
  cv.addEventListener('pointerdown', function (e) { if (bt.on()) { var h = bt.tap(e.clientX, e.clientY, BR.x, BR.y, BR.r); if (h === 'out') { S.p4.q *= .94; click('trip'); } return; } if (!usable()) return; drag = aim(e); cv.classList.add('on'); try { cv.setPointerCapture(e.pointerId); } catch (x) {} });
  cv.addEventListener('pointermove', function (e) { if (drag === null) return; var a = aim(e), d = a - drag; while (d > Math.PI) d -= 6.28318; while (d < -Math.PI) d += 6.28318; drag = a; ang += d; vel = vel * .7 + d * 60 * .3; if (S.act === 1) Z.turn(S, Math.min(.5, Math.abs(d) / 6.28318)); });
  ['pointerup', 'pointercancel'].forEach(function (k) { cv.addEventListener(k, function () { drag = null; cv.classList.remove('on'); }); });
  function crank(dt) { var big = S.act === 1 || S.end === 'all'; if (!big) { ang -= dt * .5; return; } if (hold) vel += ((vel < 0 ? -1 : 1) * 8.5 - vel) * Math.min(1, dt * 3); if (drag === null) { ang += vel * dt; if (S.act === 1) Z.turn(S, Math.abs(vel) * dt / 6.28318); vel *= Math.exp(-dt * (hold ? 0 : 1.1)); if (Math.abs(vel) < .02) vel = 0; } if (S.act === 1) ang += dt * Math.min(5, Math.log(1 + Z.capW(S) / 75) * .55) * (S.cr < 1 ? S.cr : 1) * (vel < 0 ? -1 : 1); }

  // bringing a region in: close when the needle's at the top
  var syn = null;
  function syncOn() { if (syn || S.reg >= 18 || S.E < Z.regCost(S)) return; syn = { a: 40 + Math.random() * 280, slip: (Math.random() < .5 ? -1 : 1) * (95 + Math.min(S.reg, 14) * 6), t: 0, msg: '' }; shape.k0 = ''; midNow(); if (small()) scrollTo({ top: 0, behavior: 'smooth' }); }
  function syncHit() { if (!syn || syn.done) return; var off = ((syn.a + 180) % 360 + 360) % 360 - 180, r = Z.sync(S, off); syn.done = 1; syn.off = off; syn.msg = r === 'dead' ? 'Dead on. Five per cent more, for good.' : r === 'ok' ? 'In, with a bump.' : 'Tripped it. Lost some of it in the bang. Have another go.'; if (r === 'trip') B.classList.add('cut'); pulse = 1; click(r); var me = syn; midNow(); setTimeout(function () { B.classList.remove('cut'); if (syn === me) { syn = null; $('scope').hidden = true; midNow(); if (r === 'trip') syncOn(); } }, r === 'trip' ? 1900 : 1500); left(); }
  $('scope').innerHTML = '<svg viewBox="-110 -110 220 220" aria-hidden="true"><circle r="104" fill="var(--ink)"/><path id="dz" fill="var(--yel)" d="M0 0L-12.2 -99.3A100 100 0 0 1 12.2 -99.3Z"/><g stroke="var(--cre)" stroke-width="2">' + Array.apply(0, Array(60)).map(function (_, i) { var a = i * 6 * Math.PI / 180, l = i % 5 ? 92 : 84; return '<path d="M' + (Math.sin(a) * 100).toFixed(1) + ' ' + (-Math.cos(a) * 100).toFixed(1) + 'L' + (Math.sin(a) * l).toFixed(1) + ' ' + (-Math.cos(a) * l).toFixed(1) + '"/>'; }).join('') + '</g><text x="-46" y="44" fill="var(--cre)" font-size="15" text-anchor="middle">slow</text><text x="46" y="44" fill="var(--cre)" font-size="15" text-anchor="middle">fast</text><g id="nd"><path d="M-5 20L0 -94L5 20Z" fill="var(--red)" stroke="var(--cre)" stroke-width="2"/><circle r="10" fill="var(--cre)"/></g></svg>';
  function midNow() {
    var h = '', bigO; if (S.end) h = ''; else if (syn) h = '<p>' + (syn.msg || Z.REG[S.reg][1] + ' is out of step. Close the switch as the needle comes up to the top.') + '</p>' + (syn.done ? '' : '<button class="bt" data-a="close">Close</button>');
    else if (bt.on()) { var bi = bt.info(); h = bi.t < 12.2 ? small() ? '' : '<p>Tap a station to send them all at it. Tap it twice more to finish it.</p>' : '<p>' + (bi.o.win ? 'They’ve gone dark. That’s ours.' : 'They held it.') + '</p>'; }
    else if (S.dropping && !S.red || S.dark > 0) h = '<p class="hz" id="hz">60.00</p>' + (small() && !S.red ? '<button class="bt" data-a="give" data-k="drop">Open your breaker</button>' : '');
    else if (small() && !S.fork && (bigO = Z.open(S).filter(function (o) { return o.big && Z.can(S, o); })[0])) h = '<button class="bt" data-a="give" data-k="' + bigO.id + '">' + esc(bigO.t) + '</button>'; else if (S.act === 2 && small() && S.reg < 18 && S.E >= Z.regCost(S)) h = '<button class="bt" data-a="sync">Bring in ' + Z.REG[S.reg][1].split(',')[0] + '</button>'; else if (S.act === 1 && !S.did.laid) h = (S.J < 400 ? '<p>Drag the handle round, or hold this down.</p>' : '') + '<button class="bt" data-a="turn">Turn</button>';
    if (html.mid !== h) { html.mid = h; mid.innerHTML = h; }
  }

  // sound: the hum of the line, off until asked for
  var AC = null, osc = [], gain = null, snd = false;
  function sound(on) { snd = on; $('snd').textContent = on ? 'Sound’s on' : 'Sound'; if (on && !AC) { try { AC = new (window.AudioContext || window.webkitAudioContext)(); gain = AC.createGain(); gain.gain.value = 0; var f = AC.createBiquadFilter(); f.type = 'lowpass'; f.frequency.value = 420; gain.connect(f); f.connect(AC.destination); [1, 2, 2, 4].forEach(function (m, i) { var o = AC.createOscillator(), g = AC.createGain(); o.type = i < 2 ? 'triangle' : 'sine'; g.gain.value = [.5, .5, 0, .1][i]; o.connect(g); g.connect(gain); o.start(); osc.push([o, m, g]); }); } catch (e) { snd = false; } } if (AC) { AC.resume && AC.resume(); } }
  function hum() { if (!AC) return; var f = S.act === 1 ? 30 + Math.min(30, Math.log(1 + Z.capW(S) + Math.abs(vel) * 20) * 2) : S.hz, v = !snd || S.end === 'lit' ? 0 : S.act === 1 ? Math.min(.05, .002 * Math.log(1 + Z.capW(S) + Math.abs(vel) * 20)) : S.hz < 5 ? 0 : .045; if (S.end === 'all' && S.endt > 16) v = 0; gain.gain.setTargetAtTime(v, AC.currentTime, .2); osc.forEach(function (o) { o[0].frequency.setTargetAtTime(Math.max(8, f * o[1] + (o === osc[2] && syn ? syn.slip / 60 : 0)), AC.currentTime, .1); }); osc[2][2].gain.setTargetAtTime(syn ? .6 : 0, AC.currentTime, .1); }
  function click(k) { if (!snd || !AC) return; var n = AC.createBufferSource(), b = AC.createBuffer(1, 4410, 44100), d = b.getChannelData(0); for (var i = 0; i < d.length; i++) d[i] = (Math.random() * 2 - 1) * Math.exp(-i / (k === 'trip' ? 1400 : 260)); n.buffer = b; var g = AC.createGain(); g.gain.value = .22; n.connect(g); g.connect(AC.destination); n.start(); }

  // the picture
  var V = { a: 0, b: 0, cx: 0, cy: 0, r: 1, lon: -98 * Z.D, lat: 41 * Z.D, reg: new Float32Array(54), f: { T: 0, SPIN: 0, LAY: 1, MIXT: 0, HOUR: 0, ZOOM: 1.75, SUNC: 0, EXPL: 0, TRAD: 0, FIGHT: 0, ALL: 0, HC: hc ? 1 : 0, DARK: 0, PULSE: 0 } }, mix = null, pulse = 0, lay = 1, zoom = 1.75, ms = 16, lastBat = 0, lit = 0;
  Z.REG.forEach(function (r, i) { V.reg[i * 3] = r[2] * Z.D; V.reg[i * 3 + 1] = r[3] * Z.D; });
  function ease(a, b, dt, k) { return a + (b - a) * Math.min(1, dt * (k || 2)); }
  function picture(dt, T) {
    if (!draw) return; var sm = small(), c = parseFloat(getComputedStyle(R).getPropertyValue('--col')) || 0, top = $('top').getBoundingClientRect().bottom, bot = innerHeight, fin = S.end || B.classList.contains('ti'); if (sm) { mid.style.bottom = ''; C0.x = innerWidth / 2; var hh = innerHeight * .58; C0.y = (Math.min(top, hh * .6) + hh - 70) / 2; C0.r = Math.min(innerWidth * .74, (hh - top) * .8); if (C0.r < 120) C0.r = 120; if (S.act === 2 && !(S.reg >= 12 && S.red)) C0.r = Math.max(C0.r, innerWidth * .6); } else { C0.x = innerWidth / 2; var lo = L.querySelector('.low'); bot = lo && !lo.hidden && !fin ? innerHeight - lo.offsetHeight : innerHeight; C0.y = (top + bot) / 2; C0.r = Math.min((innerWidth - 2 * c) * .74, (bot - top) * .64); if (S.act === 2) C0.r = Math.max(C0.r, (innerWidth - 2 * c) * .56); mid.style.bottom = (innerHeight - bot + 24) + 'px'; }
    if (B.classList.contains('ti')) { C0.x = innerWidth * (sm ? .5 : .62); C0.y = innerHeight * (sm ? .36 : .42); C0.r = Math.min(innerWidth, innerHeight) * .75; }
    var want = S.end === 'all' && S.endt > 24 ? 0 : S.act === 1 ? 0 : S.act === 2 ? 1 : S.act === 3 ? 2 : 3, f = V.f; if (B.classList.contains('ti')) want = V.a;
    if (want !== V.a && !mix) { V.b = want; mix = 1e-4; } if (mix) { mix += dt / 2.4; if (mix >= 1) { V.a = V.b; mix = null; f.MIXT = 0; } else f.MIXT = mix; }
    var rr = C0.r; if (V.a === 1 && !mix || V.b === 1) rr = C0.r; V.cx = C0.x; V.cy = C0.y; V.r = rr;
    var n = B.classList.contains('ti') ? 5 : 1 + (S.one.wheel > 0) + (S.one.steam > 0) + (S.one.turb > 0); if (S.end === 'all') n = 1; lay = ease(lay, n, dt, 1.4); f.LAY = lay; f.SPIN = -ang * -1; f.SPIN = -ang;
    f.T = still ? 3 : T; var out = S.reg >= 12 && S.red; zoom = ease(zoom, out ? .66 : 1.5, dt, .5); f.ZOOM = zoom; if (out) { V.lon = still ? V.lon : V.lon + dt * .07; V.lat = ease(V.lat, .32, dt, .4); } if (V.lon > Math.PI) V.lon -= 2 * Math.PI; f.HOUR = S.h / 24 * 6.28;
    for (var i = 0; i < 18; i++) { var g = i < S.reg && S.act >= 2 ? 1 : 0; if (S.dropping && !S.red) { var od = [5, 0, 1, 3, 4, 2, 6, 7]; g = i < S.reg && !(od[i] < S.dropping * 8.5) ? 1 : i === 0 ? 1 : 0; } if (S.dark > 0) g = i < S.reg && (1 - S.dark) * (S.reg + 1) > [3, 2, 4, 5, 6, 7, 0, 1, 1, 8, 9, 10][i] ? 1 : 0; V.reg[i * 3 + 2] = ease(V.reg[i * 3 + 2], g, dt, 2.2); }
    f.SUNC = ease(f.SUNC, S.act === 3 ? Math.max(0, .25 * (1 + Math.log(S.u + 1e-12) / Math.LN10 / 12) + .75 * S.u) : S.act > 3 ? 1 : 0, dt, 1);
    if (S.p4) { var q = S.p4; f.EXPL = ease(f.EXPL, .03 + .97 * Math.log(q.found) / Math.log(Z.STARS), dt, .8); f.TRAD = ease(f.TRAD, q.q < 20 ? 0 : Math.min(.9, .1 + Math.pow(q.q / (q.p + q.q), .5) * .9), dt, .8); if (q.bat && q.bat.t !== lastBat) { lastBat = q.bat.t; f.FIGHT = 1; click('ok'); if (!still && !S.end && !document.hidden) bt.begin({ n: q.bat.n - 1, name: named(q.bat.n - 1), win: q.bat.win, w: q.bat.w }); } f.FIGHT = Math.max(0, f.FIGHT - dt / 5); f.ALL = ease(f.ALL, S.end === 'lit' ? 0 : S.end === 'all' ? .34 + Math.min(1, S.endt / 14) : .34 * q.conv / Z.DEAD, dt, .8); if (S.end === 'lit') f.TRAD = Math.max(0, f.TRAD - dt * .12); }
    f.DARK = ease(f.DARK, S.end === 'all' && S.endt > 17 ? .86 : S.dark > 0 ? Math.min(1, S.dark * 1.5) : 0, dt, S.dark > 0 ? 9 : .7); B.classList.toggle('out', S.dark > .15); pulse = Math.max(0, pulse - dt * 1.4); f.PULSE = still ? 0 : pulse;
    draw.draw(V); if (S.end || S.act < 4) { if (bt.on()) bt.stop(); } else if (bt.on()) { BR.x = C0.x; BR.y = C0.y; BR.r = sm ? Math.min(innerWidth / 2 - 10, (innerHeight * .58 - top) / 2 - 4) : Math.min((innerWidth - 2 * c) / 2 - 12, (bot - top - 54) / 2 - 4); if (BR.r < 130) BR.r = 130; if (!sm) BR.y = top + BR.r + 6; if (sm) BR.y = top + BR.r + 4; bt.frame(dt, BR.x, BR.y, BR.r); if (!bt.on()) bt.stop(); } if (syn) { var z = $('scope'), d = Math.min(sm ? 190 : 250, C0.r * 1.1); z.hidden = false; z.style.cssText = 'width:' + d + 'px;height:' + d + 'px;left:' + (C0.x - d / 2) + 'px;top:' + (C0.y - d / 2 - (sm ? 16 : 20)) + 'px'; }
  }

  // the ends
  function finish() {
    if ($('fin').hidden === false) return; B.classList.add('fin'); slip.innerHTML = ''; var t = W.ends[S.end]; var f = $('fin'); syn = null; $('scope').hidden = true; f.innerHTML = '<div class="k">' + t.map(function (p) { return '<p>' + esc(p) + '</p>'; }).join('') + '<div class="bs"><button class="bt" data-a="again">Start again, knowing what you know</button><button class="bt k" data-a="papers">All the paper</button><button class="bt k" data-a="real">What’s real in this</button></div></div>'; f.hidden = false; scrollTo(0, 0); try { var w = JSON.parse(localStorage.getItem(KEY + '-ends') || '{}'); w[S.end] = 1; localStorage.setItem(KEY + '-ends', JSON.stringify(w)); } catch (e) {}
  }
  function endTick() { if (S.end === 'all' && S.endt > 17) B.classList.add('dark'); if (S.end === 'lit') { var gone = Math.floor(Math.max(0, S.endt - 3) * 7); if (!hide) { hide = cells.map(function (_, i) { return i; }); for (var i = hide.length - 1; i > 0; i--) { var j = Math.floor(Math.random() * (i + 1)), x = hide[i]; hide[i] = hide[j]; hide[j] = x; } } for (var k = 0; k < Math.min(gone, hide.length); k++) cells[hide[k]].className += cells[hide[k]].className.indexOf('z') < 0 ? ' z' : ''; if (gone >= hide.length) $('cmp').textContent = ''; } else count(S.J); }

  // pages over the top
  function page(h) { var p = $('pg'); p.innerHTML = '<button class="x" data-a="shut">Close</button><div class="in">' + h + '</div>'; p.hidden = false; p.scrollTop = 0; p.querySelector('.x').focus(); }
  function papers() { page('<h1>All the paper</h1><div class="all">' + S.docs.slice().reverse().map(paper).join('') + '</div>'); }
  function real() { page('<h1>What’s real in this</h1>' + W.real.map(function (p) { return '<p>' + p + '</p>'; }).join('')); }

  // saving
  function save() { if (!S || B.classList.contains('ti')) return; try { S.at = Date.now(); localStorage.setItem(KEY, JSON.stringify(S)); } catch (e) {} }
  function load() { try { var o = JSON.parse(localStorage.getItem(KEY)); if (o && o.v === 1 && o.t > 1) { var f = Z.fresh(); for (var k in f) if (!(k in o)) o[k] = f[k]; return o; } } catch (e) {} return null; }
  function away() { var s = Math.min(1200, (Date.now() - (S.at || Date.now())) / 1000); if (s < 20 || S.end || S.dropping) return; var j = S.J; for (var i = 0; i < s; i += .5) { if (S.act === 2 && !S.red && S.reg >= 7) break; Z.step(S, .5); } }

  B.addEventListener('click', function (e) {
    var t = e.target.closest('[data-a]'); if (!t) return; var a = t.dataset.a, k = t.dataset.k; if (t.getAttribute('aria-disabled') === 'true') return;
    if (a === 'buy') Z.buy(S, k, S.act === 1 ? 1 : qty); else if (a === 'give') { var act = S.act, red = S.red; if (Z.give(S, k)) { pulse = 1; click('ok'); if (S.act !== act || S.red !== red) { shown = ''; if (small()) scrollTo({ top: 0, behavior: 'smooth' }); } if (k === 'drop') queue = queue.filter(function (q) { return q !== 'drop' && q !== 'why'; }); if (S.end) finish(); } }
    else if (a === 'line') { var c = Z.lineCost(S); if (S.m >= c) { S.m -= c; S.lines++; } } else if (a === 'p-') S.p *= .9; else if (a === 'p+') S.p *= 1 / .9; else if (a === 'q') qty = +k; else if (a === 'sync') syncOn(); else if (a === 'close') syncHit(); else if (a === 's+') Z.set(S, k, 1); else if (a === 's-') Z.set(S, k, -1); else if (a === 'pt') Z.pt(S);
    else if (a === 'next') show(); else if (a === 'papers') papers(); else if (a === 'real') real(); else if (a === 'shut') $('pg').hidden = true; else if (a === 'snd') sound(!snd); else if (a === 'begin' || a === 'on') begin(a === 'on'); else if (a === 'again') { var n = (S.k || 0) + 1; start(Z.fresh(n)); } else if (a === 'wipe') page('<h1>Start again?</h1><p>This throws away the game you’ve got going.</p><button class="bt" data-a="wipe2">Throw it away</button><button class="bt k" data-a="shut">Keep it</button>'); else if (a === 'wipe2') { $('pg').hidden = true; start(Z.fresh(S.k)); }
    if (S && !S.end && !B.classList.contains('ti')) { left(); right(); paperIn(); midNow(); }
  });
  slip.addEventListener('click', function (e) { if (small() && !e.target.closest('button') && e.target.closest('.pp')) slip.classList.toggle('shut'); });
  mid.addEventListener('pointerdown', function (e) { var t = e.target.closest('[data-a]'); if (!t) return; if (t.dataset.a === 'turn') { hold = true; try { t.setPointerCapture(e.pointerId); } catch (x) {} } });
  addEventListener('pointerup', function () { hold = false; }); addEventListener('pointercancel', function () { hold = false; }); addEventListener('blur', function () { hold = false; });
  addEventListener('keydown', function (e) { if (e.key === 'Escape') { $('pg').hidden = true; return; } var tg = e.target.tagName; if (e.key !== ' ' || !S || !$('pg').hidden || B.classList.contains('ti')) return; if (syn) { e.preventDefault(); if (!e.repeat) syncHit(); } else if (S.act === 1 && (tg !== 'BUTTON' || e.target.dataset.a === 'turn')) { e.preventDefault(); hold = true; } });
  addEventListener('keyup', function (e) { if (e.key === ' ') hold = false; }); addEventListener('contextmenu', function (e) { if (e.target.closest('#mid')) e.preventDefault(); });
  addEventListener('pagehide', save); document.addEventListener('visibilitychange', function () { if (document.hidden) { save(); gone = Date.now(); } else if (gone && S && !B.classList.contains('ti')) { S.at = gone; away(); gone = 0; } }); var gone = 0;

  function start(s) { S = s; B.classList.remove('ti', 'fin', 'dark'); $('title').hidden = true; $('fin').hidden = true; shape.k = ''; html = {}; shown = ''; queue = []; slip.innerHTML = ''; nLen = 0; hide = null; vel = 0; syn = null; $('scope').hidden = true; bt.stop(); lastBat = S.p4 && S.p4.bat ? S.p4.bat.t : 0; mix = null; V.lon = -98 * Z.D; V.lat = 41 * Z.D; zoom = S.reg >= 12 && S.red ? .66 : 1.5; V.a = S.act === 1 ? 0 : S.act === 2 ? 1 : S.act === 3 ? 2 : 3; V.f.DARK = 0; V.f.MIXT = 0; V.f.EXPL = 0; V.f.TRAD = 0; V.f.ALL = 0; scrollTo(0, 0);
    if (!S.docs.length) Z.doc(S, 'start'); else if (!S.ev.length) queue = [S.docs[S.docs.length - 1]]; if (S.end) finish(); tick(0, true); save(); }
  function begin(on) { var o = on ? load() : null; if (o) { S = o; away(); } start(o || Z.fresh()); }

  var last = 0, acc = 0, T0 = 0, slow = 0, lastUi = 0;
  function tick(dt, force) {
    B.classList.toggle('a1', S.act === 1 && !S.end); if (!S.end) { count(S.J); } else endTick();
    if (force || T0 - lastUi > .2) { lastUi = T0; var tb = Math.round($('top').getBoundingClientRect().bottom) + 14; if (tb !== tick.b) { tick.b = tb; R.style.setProperty('--tb', tb + 'px'); } var c = S.end === 'lit' ? '' : compare(S.J); if (S.end !== 'lit') put($('cmp'), c, 'cmp'); if (!S.end) { left(); right(); paperIn(); if ((S.dropping || S.dark > 0) && $('hz')) $('hz').textContent = S.hz.toFixed(2); midNow(); } }
  }
  function frame(now) {
    requestAnimationFrame(frame); now /= 1000; var dt = Math.min(.25, now - last || 0); last = now; acc += dt; if (acc < (draw && draw.scale < .8 ? .045 : .028)) return; dt = acc; acc = 0; T0 += dt; var t0 = performance.now();
    if (!B.classList.contains('ti')) { crank(dt); Z.step(S, dt); if (syn && !syn.done) { syn.a += syn.slip * dt; $('nd').setAttribute('transform', 'rotate(' + syn.a.toFixed(1) + ')'); } tick(dt); hum(); } else ang -= dt * .8;
    picture(dt, T0); slow += ((performance.now() - t0) - slow) * .05; if (draw && T0 > 3 && dt > .07 && draw.scale > .6) draw.scale *= .97; if (T0 - saved > 10) { saved = T0; save(); }
  }
  var saved = 0; if (draw) draw.scale = Math.min(devicePixelRatio || 1, small() ? 1.6 : 1.3);
  S = Z.fresh(); var had = load(); B.classList.add('ti'); $('title').querySelector('.bs').innerHTML = had ? '<button class="bt" data-a="on">Carry on</button><button class="bt k" data-a="begin">Start again</button>' : '<button class="bt" data-a="begin">Take the handle</button>';
  window.TECHNATE = { S: function () { return S; }, Z: Z, start: start, syn: function () { return syn; }, hit: syncHit, go: function (n) { for (var i = 0; i < n * 4; i++) Z.step(S, .25); tick(0, true); } };
  requestAnimationFrame(frame);
})();

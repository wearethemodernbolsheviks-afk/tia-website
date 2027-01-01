/* The atlas: one globe of dots for 250 years of risings. It plays the whole story, five short ones, 48 revolutions, ten powers and fourteen lives,
   and then carries on past today. Data: archive/atlas.json, assets/revolutions.json, assets/borders, assets/globe (tools/build_globe.py).
   Land: Natural Earth (public domain). Technical Invariance Authority. */
(function () {
  'use strict';
  try { var ui = JSON.parse(localStorage.getItem('tia-ui') || '{}'), th = new URLSearchParams(location.search).get('theme') || ui.theme; if (th === 'contrast') document.documentElement.setAttribute('data-hc', ''); } catch (e) {}
  var $ = function (i) { return document.getElementById(i); }, D2 = Math.PI / 180, NOW = 2026, Y0 = 1776, FUT = 44, still = matchMedia('(prefers-reduced-motion: reduce)').matches, hc = document.documentElement.hasAttribute('data-hc');
  var cv = $('gl'), lab = $('lab'), g2 = lab.getContext('2d'), say = $('say'), yr = $('year').firstElementChild, tr = $('trace'), tc = tr.firstElementChild, tg = tc.getContext('2d'), playB = $('play');
  var esc = function (s) { return String(s == null ? '' : s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); };
  var get = function (u) { return fetch(u).then(function (r) { if (!r.ok) throw new Error(u); return r.json(); }); }, clamp = function (x, a, b) { return x < a ? a : x > b ? b : x; }, ease = function (u) { u = clamp(u, 0, 1); return u * u * (3 - 2 * u); };
  var hash = function (i) { var x = Math.sin(i * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); }, vec = function (lo, la) { lo *= D2; la *= D2; return [Math.cos(la) * Math.cos(lo), Math.cos(la) * Math.sin(lo), Math.sin(la)]; };
  var INK = hc ? { land: [22, 22, 22], red: [214, 0, 0], blue: [10, 79, 176], gold: [160, 104, 0], brick: [150, 60, 50], dim: [150, 148, 140], g: [1, 1, .973] } : { land: [226, 215, 190], red: [255, 44, 50], blue: [116, 176, 240], gold: [240, 176, 58], brick: [176, 52, 42], dim: [104, 98, 86], g: [.027, .031, .035] };
  var css = function (c, a) { return 'rgba(' + c.map(Math.round).join() + ',' + (a == null ? 1 : a) + ')'; };

  /* ---------- the ground: dots on a ball */
  var gl = cv.getContext('webgl', { antialias: true, alpha: true, premultipliedAlpha: true }), W = 0, H = 0, dpr = 1, R0 = 300, CX = 0, CY = 0;
  if (!gl) { document.body.classList.add('nogl'); $('all').hidden = false; return; }
  var NR = 10;
  function prog(v, f) { var p = gl.createProgram(); [[gl.VERTEX_SHADER, v], [gl.FRAGMENT_SHADER, f]].forEach(function (s) { var x = gl.createShader(s[0]); gl.shaderSource(x, s[1]); gl.compileShader(x); if (!gl.getShaderParameter(x, gl.COMPILE_STATUS)) console.error(gl.getShaderInfoLog(x)); gl.attachShader(p, x); }); gl.bindAttribLocation(p, 0, 'p'); gl.bindAttribLocation(p, 1, 'c'); gl.linkProgram(p); var u = {}, n = gl.getProgramParameter(p, gl.ACTIVE_UNIFORMS); for (var i = 0; i < n; i++) { var a = gl.getActiveUniform(p, i).name.replace('[0]', ''); u[a] = gl.getUniformLocation(p, a); } return { p: p, u: u }; }
  var P1 = prog('precision highp float;attribute vec3 p;attribute vec4 c;uniform mat3 m;uniform vec2 ctr,res;uniform float r,sz,pers;uniform vec4 ring[' + NR + '];uniform vec2 rk[' + NR + '];varying vec4 v;varying float q;' +
    'void main(){float l=c.a;for(int i=0;i<' + NR + ';i++){if(rk[i].x>0.){float d=distance(p,ring[i].xyz),s=rk[i].y,w=(d-ring[i].w*.62*s)/(.045*s);l+=exp(-w*w)*rk[i].x*(1.-ring[i].w);}}' +
    'vec3 o=m*p*(1.+l*.05*pers);float k=1./(1.+.16*pers*(1.-o.z));vec2 a=ctr+vec2(o.x,-o.y)*r*k;gl_Position=vec4(a/res*2.-1.,0.,1.);gl_Position.y*=-1.;' +
    'float f=smoothstep(-.02,.22,o.z);q=o.z;gl_PointSize=sz*(c.rgb==vec3(0.)&&c.a<-.5?0.:1.)*(.5+.5*f)*(1.+clamp(l,0.,2.)*.55)*k;v=vec4(c.rgb*(.62+.38*f+.22*clamp(l,0.,1.5)),o.z>0.?.35+.65*f:.13);}',
    'precision mediump float;varying vec4 v;varying float q;void main(){vec2 d=gl_PointCoord-.5;float a=1.-smoothstep(.40,.5,length(d));if(a<.02)discard;a*=v.a;gl_FragColor=vec4(v.rgb*a,a);}');
  var P2 = prog('attribute vec2 p;varying vec2 v;uniform vec2 ctr,res;uniform float r;void main(){v=p*1.12;vec2 a=ctr+v*r;gl_Position=vec4(a/res*2.-1.,0.,1.);gl_Position.y*=-1.;}',
    'precision highp float;varying vec2 v;uniform vec3 g,e;uniform float warm,hc;void main(){float d=length(v),in_=1.-smoothstep(.994,1.,d),rim=pow(clamp(d,0.,1.),9.)*in_;float li=clamp(.5-.5*(v.x*.6+v.y*.8),0.,1.);vec3 c=g+e*(rim*(.16+.5*li)+warm*.20*in_)*(1.-hc);float h=exp(-max(d-1.,0.)*26.)*(1.-in_)*(.05+.22*li)*(1.-hc);float ln=(1.-smoothstep(.004,.008,abs(d-.996)))*hc;float a=in_*.93;gl_FragColor=vec4(mix(c,vec3(0.),ln)*max(a,ln)+e*h,max(max(a,ln),h));}');
  var quad = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, quad); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 1, -1, -1, 1, 1, 1]), gl.STATIC_DRAW);
  function cloud(xyz) { var n = xyz.length / 3, o = { n: n, p: xyz, c: new Float32Array(n * 4), t: new Float32Array(n * 4), heat: new Float32Array(n), buf: gl.createBuffer(), col: gl.createBuffer(), busy: true, sp: .0118 }; gl.bindBuffer(gl.ARRAY_BUFFER, o.buf); gl.bufferData(gl.ARRAY_BUFFER, xyz, gl.STATIC_DRAW); gl.bindBuffer(gl.ARRAY_BUFFER, o.col); gl.bufferData(gl.ARRAY_BUFFER, o.c, gl.DYNAMIC_DRAW); return o; }
  function settle(o, k) { var c = o.c, t = o.t, b = false, m = o.n * 4, d; for (var i = 0; i < m; i++) { d = t[i] - c[i]; if (d > .003 || d < -.003) { c[i] += d * k; b = true; } else c[i] = t[i]; } if (b || o.busy) { gl.bindBuffer(gl.ARRAY_BUFFER, o.col); gl.bufferSubData(gl.ARRAY_BUFFER, 0, c); } o.busy = false; return b; }
  function draw(o, sz) { gl.uniform1f(P1.u.sz, sz * dpr); gl.bindBuffer(gl.ARRAY_BUFFER, o.buf); gl.vertexAttribPointer(0, 3, gl.FLOAT, false, 0, 0); gl.bindBuffer(gl.ARRAY_BUFFER, o.col); gl.vertexAttribPointer(1, 4, gl.FLOAT, false, 0, 0); gl.enableVertexAttribArray(0); gl.enableVertexAttribArray(1); gl.drawArrays(gl.POINTS, 0, o.n); }
  var MV = 7000, mv = { n: 0, buf: gl.createBuffer(), col: gl.createBuffer(), p: new Float32Array(MV * 3), c: new Float32Array(MV * 4) };
  function put(v, c, lift) { if (mv.n >= MV) return; var i = mv.n++; mv.p[i * 3] = v[0]; mv.p[i * 3 + 1] = v[1]; mv.p[i * 3 + 2] = v[2]; mv.c[i * 4] = c[0] / 255; mv.c[i * 4 + 1] = c[1] / 255; mv.c[i * 4 + 2] = c[2] / 255; mv.c[i * 4 + 3] = lift; }

  /* ---------- looking at it */
  var cam = { lon: 8, lat: 28, z: 1 }, want = { lon: 8, lat: 28, z: 1 }, hold = null, free = 0, M = [1, 0, 0, 0, 1, 0, 0, 0, 1];
  function size() {
    dpr = Math.min(innerWidth < 820 ? 2 : 1.75, devicePixelRatio || 1); W = innerWidth; H = innerHeight; [cv, lab].forEach(function (c) { c.width = Math.round(W * dpr); c.height = Math.round(H * dpr); }); var small = W <= 820 && H > W;
    R0 = small ? Math.min(W * .53, H * .30) : Math.min(W * .37, (H - 176) * .57); CX = small ? W / 2 : W > 820 ? W * .6 : W * .7; CY = small ? 60 + R0 * .9 : (H - 96) / 2 + 12; yr.style.setProperty('--yx', CX - (small ? 0 : W * .10) + 'px'); yr.style.setProperty('--yy', CY + 'px'); document.documentElement.style.setProperty('--dock', small ? '150px' : '118px'); trace(); dirty = true;
  }
  function look() { var a = cam.lon * D2, b = cam.lat * D2, sa = Math.sin(a), ca = Math.cos(a), sb = Math.sin(b), cb = Math.cos(b); M = [-sa, ca, 0, -sb * ca, -sb * sa, cb, cb * ca, cb * sa, sb]; }
  function at(v, lift) { var l = 1 + (lift || 0), pers = Math.min(1, 1 / cam.z), x = (M[0] * v[0] + M[1] * v[1]) * l, y = (M[3] * v[0] + M[4] * v[1] + M[5] * v[2]) * l, z = (M[6] * v[0] + M[7] * v[1] + M[8] * v[2]) * l, k = 1 / (1 + .16 * pers * (1 - z)); return [CX + x * R0 * cam.z * k, CY - y * R0 * cam.z * k, z]; }
  function go(lo, la, z) { want.lon = lo; want.lat = clamp(la, -62, 66); want.z = z; free = 0; if (still) { cam.lon = lo; cam.lat = want.lat; cam.z = z; } dirty = true; }
  function fit(b) { var la = (b[1] + b[3]) / 2, w = (b[2] - b[0]) * D2 * Math.cos(la * D2), h = (b[3] - b[1]) * D2, room = W > 820 ? [W * .62, H - 200] : [W * .94, H * .46]; go((b[0] + b[2]) / 2, la, clamp(.92 * Math.min(room[0] / w, room[1] / h) / R0, 1, 90)); }
  function move(dt) {
    if (hold) return true; var k = 1 - Math.exp(-dt * .0021), d = ((want.lon - cam.lon + 540) % 360) - 180, e = want.lat - cam.lat, z = Math.log(want.z / cam.z), far = Math.hypot(d * Math.cos(cam.lat * D2), e);
    if (free) { free *= Math.exp(-dt * .002); cam.lon += free * dt; want.lon = cam.lon; if (Math.abs(free) < .0004) free = 0; return true; }
    /* a long way round: pull back first, so you see where it is */
    if (far * cam.z > 75 && cam.z > 1.05) z = Math.log(Math.max(1, Math.min(cam.z, 55 / far)) / cam.z) * 1.6; cam.lon += d * k; cam.lat += e * k; cam.z *= Math.exp(z * k); return Math.abs(d) + Math.abs(e) > .01 / cam.z || Math.abs(z) > .002;
  }

  /* ---------- who holds what, and when */
  var land, terr = [], items = [], byId = {}, revs, rings = [], runs = [], year = NOW, patch = null, mode = null, power = null, world = null, dirty = true, LA, LO;
  function tint(o, i, c, k, lift) { var t = o.t, j = i * 4; t[j] += (c[0] / 255 - t[j]) * k; t[j + 1] += (c[1] / 255 - t[j + 1]) * k; t[j + 2] += (c[2] / 255 - t[j + 2]) * k; if (lift != null) t[j + 3] = lift; }
  function paint() {
    var o = land, i, j, n = o.n, t = o.t, L = INK.land, D = INK.dim, base = power ? D : L;
    for (i = 0; i < n; i++) { j = i * 4; t[j] = base[0] / 255; t[j + 1] = base[1] / 255; t[j + 2] = base[2] / 255; t[j + 3] = 0; }
    if (power) { var r = power.rows[power.i], q = power.i ? power.rows[power.i - 1] : null; for (i = 0; i < n; i++) if (r[i]) tint(o, i, r[i] === 1 ? INK.red : r[i] === 2 ? INK.brick : r[i] === 3 ? INK.gold : INK.land, 1, r[i] === 1 ? .5 : .28); else if (q && q[i]) tint(o, i, INK.blue, .55); }
    else if (year <= NOW) { terr.forEach(function (z) { z.p.forEach(function (p) { if (year >= p[0] && year < p[1] + 1) p[2].forEach(function (i) { tint(o, i, z.f ? INK.gold : INK.brick, z.f || (i % 3) ? 1 : .35, .35); }); }); }); }
    if (!power) for (i = 0; i < n; i++) { var h = o.heat[i], a = Math.abs(h); if (a > .04) { tint(o, i, h > 0 ? INK.red : INK.blue, Math.min(1, a * 1.5), Math.max(t[i * 4 + 3], .8 * Math.min(1, a))); } }
    if (world) { var W_ = (year - NOW) / FUT * 27 - .3; for (i = 0; i < n; i++) { var u = W_ - world.ta[i]; if (u >= 0) tint(o, i, u < .7 ? [255, 244, 230] : INK.red, 1, u < .7 ? 2 : .6); else tint(o, i, D, .6); } }
    if (patch) for (i = 0; i < n; i++) if (LO[i] > patch.b[0] && LO[i] < patch.b[2] && LA[i] > patch.b[1] && LA[i] < patch.b[3]) { j = i * 4; t[j] = t[j + 1] = t[j + 2] = 0; t[j + 3] = -1; o.c[j] = o.c[j + 1] = o.c[j + 2] = 0; o.c[j + 3] = -1; } else { j = i * 4; t[j] *= .5; t[j + 1] *= .5; t[j + 2] *= .5; }
    if (!patch) for (i = 0; i < n; i++) if (o.c[i * 4 + 3] === -1) o.c[i * 4 + 3] = 0;
    o.busy = true; dirty = true;
  }
  function hit(lo, la, s, k, scale) { if (still) return; rings.push({ v: vec(lo, la), t: 0, k: s, s: scale || 1 }); if (rings.length > NR) rings.shift(); thud(k || 1); dirty = true; }
  function burn(la, lo, sign, wide) { var v = vec(lo, la), c = Math.cos(wide * 1.25 * D2), P = land.p; for (var i = 0; i < land.n; i++) { var d = P[i * 3] * v[0] + P[i * 3 + 1] * v[1] + P[i * 3 + 2] * v[2]; if (d > c && Math.acos(Math.min(1, d)) / D2 < wide * (.45 + .75 * hash(i))) land.heat[i] = sign; } }
  function cool(dy) { var k = Math.exp(-dy / 2.6), h = land.heat; for (var i = 0; i < h.length; i++) h[i] = Math.abs(h[i]) < .04 ? 0 : h[i] * k; }

  /* ---------- the words */
  function tell(h, cls) { say.className = cls || ''; void say.offsetWidth; say.innerHTML = h; if (!still) say.classList.add('in'); }
  function where(u) { return /^\/atlas\/revolutions\/#/.test(u) ? '<button type="button" class="b r" data-go="' + esc(u.split('#')[1]) + '">See it up close</button>' : ''; }
  function card(it, quiet) {
    var kind = { event: '', war: 'War. ', party: 'Party founded. ', person: '' }[it.k] || ''; if (it.terr) return tell('<p class="wh"><b>' + it.y0 + (it.y1 >= NOW ? ' to now' : it.y1 > it.y0 ? '–' + it.y1 : '') + '</b></p><h2>' + esc(it.n) + '</h2><p>' + esc(it.d) + '</p>');
    var u = it.u || '', big = where(u), ln = u && !big ? '<p class="ln"><a href="' + esc(u) + '">' + (it.k === 'person' ? 'Read what they wrote' : 'Read about it') + '</a></p>' : '';
    tell('<p class="wh">' + kind + '<b>' + (it.k === 'person' ? 'Born ' : '') + it.y + '</b> ' + esc(it.p) + '</p><h2>' + esc(it.t) + '</h2><p>' + esc(it.d) + '</p>' + (quiet ? '' : ln + (big ? '<p class="go">' + big + '</p>' : '')));
  }
  function setYear(y) { var s = y > NOW ? (y >= NOW + FUT - 1 ? 'Year I' : '') : String(Math.floor(y)); if (yr.textContent !== s) yr.textContent = s; }

  /* ---------- a show: either the whole film, which runs on a clock, or a list of steps */
  var show = null, on = false, clock = 0, speed = 1, step = 0, due = 0;
  function playing(v) { on = v; playB.textContent = v ? 'Pause' : 'Play'; dirty = true; }
  function use(s) { show = s; patch = null; power = null; world = null; runs = []; rings = []; cur = null; trail = null; mvKeep = 0; land.heat.fill(0); $('key').innerHTML = (s.key || [['red', 'Workers or rebels hold it'], ['blue', 'The other side takes it'], ['brick', 'A state rules in their name'], ['gold', 'The new republics']]).map(function (k) { return '<li style="--c:' + (k[0] === 'land' ? 'var(--ink)' : 'var(--' + k[0] + ')') + '"><i></i>' + k[1] + '</li>'; }).join(''); document.title = (s.title ? s.title + ' · ' : '') + 'Atlas · Technical Invariance Authority'; if (s.hash != null) try { history.replaceState(null, '', s.hash ? '#' + s.hash : location.pathname + location.search); } catch (e) {} trace(); }
  var film = null, cur = null, trail = null, mvKeep = 0;

  function makeFilm() {
    var main = {}, T = 0, seg = [], ev = items.filter(function (x) { return x.k === 'event' || x.k === 'war'; }), key = {};
    tours.forEach(function (t) { t.stops.forEach(function (s) { key[s] = 1; }); });
    ev.forEach(function (x) { var s = (/^\/atlas\/revolutions/.test(x.u || '') ? 3 : x.u ? 2 : 0) + (key[x.id] ? 2 : 0) + (x.k === 'war' && /World War/.test(x.t) ? 4 : 0); (main[x.y] = main[x.y] || []).push([s, x]); });
    for (var y = Y0; y <= NOW; y++) { var L = (main[y] || []).sort(function (a, b) { return b[0] - a[0]; }), big = L.filter(function (a, i) { return i < 2 && a[0] >= 2 || i < 1 && (y < 1905 || y > 1956) && a[0] >= 0 && L.length; }).map(function (a) { return a[1]; }).sort(function (a, b) { return items.indexOf(a) - items.indexOf(b); }), rest = L.map(function (a) { return a[1]; }).filter(function (x) { return big.indexOf(x) < 0; }), d = big.length ? big.length * 3.1 : rest.length ? .7 : .2; seg.push({ y: y, a: T, d: d, big: big, rest: rest }); T += d; }
    var sparks = []; revs.revs.forEach(function (r) { var w = (r.b[2] - r.b[0]) * Math.cos((r.b[1] + r.b[3]) / 2 * D2); r.e.forEach(function (e) { var y = +e[0].slice(0, 4); if (y >= Y0) sparks.push({ y: y + (+e[0].slice(5, 7) - 1) / 12, e: e, w: w }); }); }); sparks.sort(function (a, b) { return a.y - b.y; });
    film = { seg: seg, end: T, total: T + 29, sparks: sparks, n: ev.length };
  }
  function yearAt(s) { if (s >= film.end) return NOW + .999 + (s - film.end) / 29 * FUT; var a = 0, b = film.seg.length - 1; while (a < b) { var m = a + b + 1 >> 1; if (film.seg[m].a <= s) a = m; else b = m - 1; } var q = film.seg[a]; return q.y + Math.min(.999, (s - q.a) / q.d); }
  function timeOf(y) { if (y > NOW + .999) return film.end + (y - NOW - .999) / FUT * 29; var q = film.seg[clamp(Math.floor(y), Y0, NOW) - Y0]; return q.a + (y - Math.floor(y)) * q.d; }
  function seek(s, quiet) {
    clock = clamp(s, 0, film.total); var y = yearAt(clock); rings = []; land.heat.fill(0); film.spark = 0; film.said = null; world = null;
    film.sparks.forEach(function (x, i) { if (x.y <= y) { film.spark = i + 1; if (y - x.y < 7) x.e[8].forEach(function (z) { burn(z[0], z[1], z[2] * Math.exp(-(y - x.y) / 2.6), clamp(x.w * .155, 1.1, 7)); }); } }); year = y; if (y > NOW + .999) world = seeds(); setYear(y); paint(); if (!quiet) tick(0);
  }
  function tick(dt) {   // the film
    var a = year; clock = Math.min(film.total, clock + dt / 1000 * speed); var y = yearAt(clock); year = y; setYear(y);
    if (y <= NOW + .999) {
      if (y - a > 0) cool(y - a); while (film.spark < film.sparks.length && film.sparks[film.spark].y <= y) { var x = film.sparks[film.spark++], e = x.e; e[8].forEach(function (z) { burn(z[0], z[1], z[2], clamp(x.w * .155, 1.1, 7)); }); hit(e[4], e[3], .55, .4, .5); }
      var q = film.seg[Math.floor(y) - Y0]; if (q.big.length) { var k = Math.min(q.big.length - 1, Math.floor((clock - q.a) / q.d * q.big.length)), it = q.big[k]; if (film.said !== it) { film.said = it; cur = it; card(it, true); hit(it.lon, it.lat, 1.5, 1.2); var eu = it.lon > -12 && it.lon < 42 && it.lat > 34 && it.lat < 64; go(it.lon + (W > 820 ? 6 : 0), it.lat - (eu ? 3 : 6), eu ? 1.9 : 1.35); } }
      else if (q.rest.length && film.said !== q) { film.said = q; q.rest.forEach(function (it) { hit(it.lon, it.lat, .9, .6, .7); }); }
      if (Math.floor(y) !== Math.floor(a) || dt) paint();
    } else { if (film.said !== 'after' && film.said !== 'end') { world = world || seeds(); cur = null; film.said = 'after'; go(100, 20, 1); tell('<p class="wh"><b>After today</b></p><h2>This part hasn’t happened</h2><p>It starts in a few cities and doesn’t stop at a border.</p>'); } var e_ = (y - NOW) / FUT * 27; if (!still) { want.lon = 100 - (clock - film.end) * 15; } world.S.forEach(function (s) { if (!s.hit && e_ > s.t) { s.hit = 1; hit(s.lo, s.la, 1.6, 1); } }); paint(); if (clock >= film.total - 3 && film.said !== 'end') { film.said = 'end'; tell('<p class="wh"><b>Year one</b></p><h1>The International Proletarian Republic</h1><p class="go"><button type="button" class="b r" data-again>Watch it again</button><button type="button" class="b" data-open>Choose another</button></p>', 'fin'); } }
    if (clock >= film.total) playing(false); pos();
  }
  var SE = [[121.5, 31.2, 1.6], [72.9, 19.1, 3], [-46.6, -23.5, 3.7], [28, -26.2, 4.4], [-83, 42.3, 5], [7, 51.5, 5.5], [3.4, 6.5, 6], [106.8, -6.2, 6.4], [31.2, 30, 6.8], [-99.1, 19.4, 7.2], [127, 37.6, 7.5], [29, 41, 7.8], [-58.4, -34.6, 8.1], [90.4, 23.8, 8.4], [51.4, 35.7, 8.7], [151.2, -33.9, 9], [37.6, 55.8, 9.3], [-118.2, 34, 9.6], [15.3, -4.3, 10], [82.9, 55, 10.5], [-77, -12, 11], [-79.4, 43.7, 11.3]], LK = [[0, 10], [0, 7], [0, 13], [1, 13], [1, 14], [1, 8], [2, 12], [2, 20], [3, 18], [3, 6], [4, 21], [4, 17], [5, 16], [5, 11], [6, 8], [7, 15], [8, 11], [9, 17], [9, 20], [11, 14], [16, 19], [19, 0], [5, 21], [6, 2], [18, 8], [12, 3], [15, 17], [10, 17]];
  function seeds() { var S = SE.map(function (s) { return { v: vec(s[0], s[1]), t: s[2], lo: s[0], la: s[1] }; }), ta = new Float32Array(land.n), P = land.p; for (var i = 0; i < land.n; i++) { var b = 99; for (var k = 0; k < S.length; k++) { var v = S[k].v, t = S[k].t + Math.acos(clamp(P[i * 3] * v[0] + P[i * 3 + 1] * v[1] + P[i * 3 + 2] * v[2], -1, 1)) / D2 / 4.2; if (t < b) b = t; } ta[i] = Math.min(21, b + hash(i) * .7); } return { S: S, ta: ta }; }

  function startFilm(from, run) { use({ film: 1, hash: '', title: '1776 to now' }); seek(from || 0, true); cur = null; playing(run !== false && !still || run === true); tick(0); }

  /* steps */
  function steps(s, run, i) { use(s); step = -1; to(i || 0, true); if (run && !still && s.steps.length > 1) playing(true); else playing(false); }
  function to(i, first) {
    i = clamp(i, 0, show.steps.length - 1); var back = first || i !== step + 1; step = i; var s = show.steps[i]; runs.forEach(function (r) { r.done(); }); runs = []; show.enter(i, back); if (s.y != null) { setYear(s.y); } due = (s.ms || clamp(2200 + (say.textContent.length || 0) * 34, 3600, 9500)); pos(); dirty = true;
  }
  function next() { if (!show) return; if (show.film) { var y = Math.floor(year) + 1; while (y <= NOW && !film.seg[y - Y0].big.length) y++; if (y > NOW) y = NOW + 1; seek(timeOf(y) + .01); return; } if (step < show.steps.length - 1) to(step + 1); else if (show.last) show.last(); }
  function prev() { if (!show) return; if (show.film) { var y = Math.ceil(year) - 1; if (year - Math.floor(year) < .3 || on) y = Math.floor(year) - 1; while (y > Y0 && !film.seg[clamp(y, Y0, NOW) - Y0].big.length) y--; seek(timeOf(clamp(y, Y0, NOW)) + .01); return; } to(step - 1); }

  function tour(t, run) { var L = t.stops.map(function (id) { return byId[id]; }).filter(Boolean); steps({ title: t.n, hash: 'tour-' + t.id, steps: L.map(function (x) { return { y: x.y, n: x.t }; }), enter: function (i) { var x = L[i]; year = x.y + .5; cur = x; land.heat.fill(0); L.slice(0, i + 1).forEach(function (z, j) { burn(z.lat, z.lon, i - j < 3 ? 1 : .6, 3.4); }); paint(); card(x); if (!i) say.firstElementChild.insertAdjacentHTML('beforebegin', '<p class="wh">' + esc(t.n) + '</p>'); hit(x.lon, x.lat, 1.6, 1.2); go(x.lon, x.lat - 3, x.lon > -12 && x.lon < 42 && x.lat > 34 ? 2.3 : 1.5); } }, run); }

  /* one revolution, close to: its own fine map laid over the ball */
  function rev(id, run) {
    var r = revs.revs.filter(function (x) { return x.id === id; })[0]; if (!r) return false; var w = revs.w, h = revs.h, bin = atob(r.m), b = r.b, pts = [], uv = [], i;
    for (i = 0; i < w * h; i++) if (bin.charCodeAt(i >> 3) >> (7 - (i & 7)) & 1) { var x = (i % w + .5) / w, y = (Math.floor(i / w) + .5) / h, v = vec(b[0] + x * (b[2] - b[0]), b[3] - y * (b[3] - b[1])); pts.push(v[0], v[1], v[2]); uv.push(x, y); }
    var xy = function (la, lo) { return [(lo - b[0]) / (b[2] - b[0]), (b[3] - la) / (b[3] - b[1])]; }, wide = (b[2] - b[0]) * Math.cos((b[1] + b[3]) / 2 * D2), scale = wide * D2 * .9;
    var t0 = Date.parse(r.e[0][0]), t1 = Date.parse(r.e[r.e.length - 1][0]) || 1, m = r.e.length;
    function claim(e) { e[8].forEach(function (z) { var p = xy(z[0], z[1]); for (var i = 0; i < patch.o.n; i++) if (Math.hypot(uv[i * 2] - p[0], (uv[i * 2 + 1] - p[1]) * .75) < .155 * (.45 + .75 * hash(i))) patch.o.heat[i] = z[2]; }); ink(); }
    function ink() { var o = patch.o; for (var i = 0; i < o.n; i++) { var j = i * 4, a = o.heat[i], c = a > 0 ? INK.red : a < 0 ? INK.blue : INK.land, k = (a ? 1 : .62) * clamp(Math.min(uv[i * 2], 1 - uv[i * 2], uv[i * 2 + 1], 1 - uv[i * 2 + 1]) * 9 + .12, 0, 1); o.t[j] = c[0] / 255 * k; o.t[j + 1] = c[1] / 255 * k; o.t[j + 2] = c[2] / 255 * k; o.t[j + 3] = a ? .9 : 0; } o.busy = true; dirty = true; }
    use({ title: r.n, hash: r.id, key: [['red', 'The rising holds it'], ['blue', 'The other side holds it']], ticks: r.e.map(function (e, i) { return .55 * i / (m - 1) + .45 * (Date.parse(e[0]) - t0) / (t1 - t0 || 1); }), steps: r.e.map(function (e) { return { y: +e[0].slice(0, 4), k: e[5], n: e[1] + ', ' + e[2] }; }),
      enter: function (i, back) {
        var e = r.e[i]; if (back) { patch.o.heat.fill(0); rings = []; for (var k = 0; k < i; k++) claim(r.e[k]); } cur = { lon: e[4], lat: e[3], t: e[2], rev: r, i: i };
        if (e[7] && !still && !back) { var a = vec(e[7][1], e[7][0]), z = vec(e[4], e[3]); runs.push({ a: a, b: z, t: 0, d: 1500, c: e[5] === 'c' ? INK.blue : e[5] === 'r' ? INK.red : INK.land, s: scale, done: function () { claim(e); hit(e[4], e[3], .5, 1, scale); } }); } else { claim(e); hit(e[4], e[3], .5, 1, scale); }
        tell((i ? '' : '<p class="wh">' + esc(revs.kind[r.k]) + ', ' + esc(r.y) + '</p><h2>' + esc(r.n) + '</h2><p>' + esc(r.a) + '</p>') + '<p class="wh' + (e[5] === 'c' ? ' c' : '') + '"' + (i ? '' : ' style="margin-top:18px"') + '><b>' + esc(e[1]) + '</b></p>' + (i ? '<h2>' + esc(e[2]) + '</h2>' : '') + '<p>' + (i ? '' : esc(e[2]) + '. ') + esc(e[6]) + '</p>');
      },
      last: function () { playing(false); var n = revs.revs[(revs.revs.indexOf(r) + 1) % revs.revs.length]; cur = null; tell('<p class="wh">' + esc(r.n) + '</p><h2>What became of it</h2><p>' + esc(r.z) + '</p><p>Read more: ' + esc(r.q) + '.</p><p class="go"><button type="button" class="b r" data-go="' + n.id + '">Next: ' + esc(n.n) + '</button></p><p class="ln"><a href="/atlas/revolutions/#' + r.id + '">Read it written out</a></p>'); show.done = true; dirty = true; } });
    var o = cloud(new Float32Array(pts)); o.sp = scale / .9 / w; patch = { b: b, o: o, r: r }; year = +r.e[0][0].slice(0, 4); paint(); ink(); o.c.set(o.t); fit(b); step = -1; to(0, true); playing(!!run && !still); return true;
  }

  /* one power, year by year */
  function km(v) { return v >= 1e6 ? (v / 1e6).toFixed(v >= 1e7 ? 1 : 2).replace(/\.?0+$/, '') + ' million' : v >= 1000 ? Math.round(v / 1000) + ',000' : v > 0 ? 'under 1,000' : 'none'; }
  function empire(key, run, y) {
    var p = pol.polities.filter(function (x) { return x.key === key; })[0]; if (!p) return false;
    get('/assets/globe/p-' + key + '.json').then(function (E) {
      var rows = E.map(function (r) { var a = new Uint8Array(land.n), i = 0; for (var k = 0; k < r.length; k += 2) { a.fill(r[k], i, i + r[k + 1]); i += r[k + 1]; } return a; }), Y = pol.years, first = 0; while (first < Y.length - 1 && !(p.years[Y[first]] && p.years[Y[first]].core)) first++;
      steps({ title: p.title, hash: 'power-' + key, key: [['red', 'The state itself'], ['brick', 'Colonies'], ['gold', 'Occupied'], ['land', 'Client states'], ['blue', 'Just lost']], steps: Y.map(function (y) { return { y: y, ms: 3400, n: String(y) }; }), ticks: Y.map(function (y) { return (y - 1700) / 310; }),
        enter: function (i) { var y = Y[i], e = p.years[y]; if (!power) { var v = p.view, w = (v[2] - v[0]) % 360; if (w > 200 || w < 0) go(key === 'usa' ? -60 : 30, 22, 1); else fit([v[0] - 6, v[1] - 6, v[2] + 6, v[3] + 6]); if (want.z > 2.4) want.z = 2.4; } power = { rows: rows, i: i }; year = y; cur = null; paint(); thud(.5);
          var tot = e ? e.core + e.dep + e.occ : 0, mv_ = function (l, a) { return a && a.some(function (x) { return x[0].length > 2 && x[1] > tot * .008 && !/^land the source/.test(x[0]); }) ? '<p>' + l + ' ' + a.filter(function (x) { return x[0].length > 2 && x[1] > tot * .008 && !/^land the source/.test(x[0]); }).slice(0, 3).map(function (x) { return esc(x[0]); }).join(', ') + '.</p>' : ''; };
          tell('<p class="wh"><b>' + y + '</b></p><h2>' + esc(e && e.label || p.title) + '</h2>' + (tot ? '<div class="num"><div><b>' + km(tot) + '</b><span>square km' + (e.dep + e.occ > 1000 ? ', ' + Math.round((e.dep + e.occ) / tot * 100) + '% of it somebody else’s' : '') + '</span></div></div>' : '<p>Not on the map this year.</p>') + (e && e.since ? mv_('Since ' + e.since + ' it took land from', e.from) + mv_('It lost land to', e.to) : '')); if (i === Y.length - 1) say.insertAdjacentHTML('beforeend', '<p class="ln"><a href="/atlas/borders/#p=' + key + '&amp;y=' + y + '">All the figures, and what was corrected</a></p>'); } }, run, y ? Math.max(0, Y.indexOf(+y)) : first);
    }).catch(lost); return true;
  }
  function life(i, run) {
    var j = lives[i]; if (!j) return false; var S = j.s, P = items.filter(function (x) { return x.k === 'person' && x.t === j.n; })[0];
    steps({ title: j.n, hash: 'life-' + i, key: [['red', 'Where they went']], steps: S.map(function (s) { return { y: s[0], ms: 3000, n: s[1] + ', ' + s[0] }; }), enter: function (k, back) { var s = S[k], a = S[k - 1]; year = s[0]; paint(); trail = { S: S, k: k, t: back || still ? 1 : 0 }; cur = { lon: s[3], lat: s[2], t: s[1] }; hit(s[3], s[2], .9, .7, .5); var d = a ? Math.acos(clamp(vec(a[3], a[2]).reduce(function (q, v, n) { return q + v * vec(s[3], s[2])[n]; }, 0), -1, 1)) / D2 : 0; go(s[3], s[2] - 1, d > 40 ? 1.15 : 2.3);
      tell('<p class="wh"><b>' + s[0] + (S[k + 1] && S[k + 1][0] > s[0] ? '–' + S[k + 1][0] : '') + '</b> ' + esc(j.n) + '</p><h2>' + esc(s[1]) + '</h2>' + (k ? '' : '<p>' + esc(P ? P.d : '') + ' These are the main places they lived, and some of the years are approximate.</p>') + (k === S.length - 1 ? '<p class="ln"><a href="' + esc(j.u) + '">Read ' + esc(j.n) + '</a></p>' : '')); } }, run); return true;
  }
  function one(it, move) { playing(false); if (!show || !show.film) { use({ film: 1, hash: null }); } clock = timeOf((it.terr ? it.y0 : clamp(it.y, Y0, NOW)) + .5); seek(clock, true); film.said = it; cur = it; card(it); hit(it.lon, it.lat, 1.5, 1.2); if (move !== false) go(it.lon, it.lat - 3, it.terr ? 1.6 : 2.4); try { history.replaceState(null, '', '#' + it.id); } catch (e) {} pos(); }

  /* ---------- the line along the bottom: how much happened each year */
  var TW = 0, TH = 0, marks = [];
  function trace() {
    if (!show && !film) return; var q = tr.getBoundingClientRect(); TW = q.width; TH = q.height; tc.width = Math.round(TW * dpr); tc.height = Math.round(TH * dpr); marks = show && !show.film ? (show.ticks || show.steps.map(function (s, i) { return show.steps.length < 2 ? .5 : i / (show.steps.length - 1); })) : []; pos();
  }
  function pos() {
    if (!TW || !film) return; tg.setTransform(dpr, 0, 0, dpr, 0, 0); tg.clearRect(0, 0, TW, TH); var ink = css(INK.land), red = css(INK.red), low = TH - 20, i; tg.font = '14px "Invariance Text", sans-serif'; tg.textBaseline = 'alphabetic';
    if (!show || show.film) {
      var span = NOW + FUT - Y0, px = function (y) { return (y - Y0) / span * TW; }, mid = low * .56;
      film.load = film.load || (function () { var a = []; film.sparks.forEach(function (x) { var y = Math.floor(x.y); a[y - Y0] = (a[y - Y0] || 0) + 1; }); film.seg.forEach(function (s, k) { a[k] = (a[k] || 0) + (s.big.length + s.rest.length) * 2; }); return a; })();
      for (var x = 0; x < TW; x += 2) { var y = Y0 + x / TW * span, k = Math.floor(y) - Y0, v = y > NOW + 1 ? (y - NOW) / FUT * 13 : film.load[k] || 0, a = mid * .92 * (1 - Math.exp(-v / 6)) * (.35 + .65 * hash(x + 7)) + 1; tg.fillStyle = y <= year ? red : ink; tg.globalAlpha = y <= year ? 1 : y > NOW + 1 ? .25 : .55; tg.fillRect(x, mid - a, 1.1, a * 1.8); }
      tg.globalAlpha = .8; tg.fillStyle = ink; [1800, 1850, 1900, 1950, 2000].forEach(function (y) { tg.fillText(String(y), px(y) - 14, TH - 3); }); if (TW > 560) tg.fillText('Today', px(NOW) - 12, TH - 3); tg.globalAlpha = 1; var c = px(year); tg.fillStyle = ink; tg.fillRect(c - 1, 0, 3, low + 2); tr.setAttribute('aria-valuenow', Math.floor(year)); tr.setAttribute('aria-valuemin', Y0); tr.setAttribute('aria-valuemax', NOW + FUT); tr.setAttribute('aria-valuetext', String(Math.floor(year)));
    } else {
      var n = show.steps.length, xs = marks.map(function (m) { return 8 + m * (TW - 16); }), yb = low * .6; tg.fillStyle = ink; tg.globalAlpha = .35; tg.fillRect(0, yb, TW, 1); tg.globalAlpha = 1;
      for (i = 0; i < n; i++) { var s = show.steps[i], past = i <= step, w = i === step ? 9 : 4, h_ = i === step ? low : low * .5; tg.fillStyle = s.k === 'c' ? css(INK.blue) : past ? red : ink; tg.globalAlpha = past ? 1 : .5; tg.fillRect(xs[i] - w / 2, yb - h_ * .6, w, h_); } tg.globalAlpha = .9; tg.fillStyle = ink; var l = show.steps[step].n || '', tw = tg.measureText(l).width; tg.fillText(l, clamp(xs[step] - tw / 2, 0, Math.max(0, TW - tw)), TH - 3); tg.globalAlpha = 1; tr.setAttribute('aria-valuemin', 1); tr.setAttribute('aria-valuemax', n); tr.setAttribute('aria-valuenow', step + 1); tr.setAttribute('aria-valuetext', l);
    }
  }
  function scrub(e, end) { var q = tr.getBoundingClientRect(), u = clamp((e.clientX - q.left) / q.width, 0, 1); if (show.film) { seek(timeOf(Math.min(NOW + FUT - .01, Y0 + u * (NOW + FUT - Y0))), true); cur = null; if (end) { var s = film.seg[clamp(Math.floor(year), Y0, NOW) - Y0], it = s.big[0] || s.rest[0]; if (year <= NOW + 1) { if (it) { film.said = it; cur = it; card(it); go(it.lon, it.lat - 3, 1.6); } else tell('<p class="wh"><b>' + Math.floor(year) + '</b></p><h2>Nothing on the globe this year</h2>'); } } pos(); } else { var b = 0; marks.forEach(function (m, i) { if (Math.abs(m - u) < Math.abs(marks[b] - u)) b = i; }); if (b !== step) to(b); } }
  var drag = false; tr.addEventListener('pointerdown', function (e) { if (!show) startFilm(0, false); drag = true; try { tr.setPointerCapture(e.pointerId); } catch (x) {} playing(false); scrub(e); }); tr.addEventListener('pointermove', function (e) { if (drag) scrub(e); }); tr.addEventListener('pointerup', function (e) { if (drag) scrub(e, true); drag = false; }); tr.addEventListener('pointercancel', function () { drag = false; });
  tr.addEventListener('keydown', function (e) { var d = { ArrowRight: 1, ArrowUp: 1, ArrowLeft: -1, ArrowDown: -1 }[e.key]; if (d) { e.preventDefault(); e.stopPropagation(); playing(false); if (d > 0) next(); else prev(); } });

  /* ---------- each frame */
  var last = 0, turn = 0;
  function frame(t) {
    requestAnimationFrame(frame); var dt = Math.min(60, last ? t - last : 16); last = t; if (document.hidden || !land) return;
    if (on && !runs.length && show) { if (show.film) tick(dt); else { due -= dt * speed; if (due <= 0) { if (step < show.steps.length - 1) to(step + 1); else if (show.last) show.last(); else playing(false); } } }
    if (!show && !still && !hold) { want.lon -= dt * .004; dirty = true; } var b = move(dt); look(); if (settle(land, 1 - Math.exp(-dt * .006))) b = true; if (patch && settle(patch.o, 1 - Math.exp(-dt * .006))) b = true;
    for (var i = rings.length - 1; i >= 0; i--) { rings[i].t += dt / 1700; if (rings[i].t >= 1) rings.splice(i, 1); b = true; } for (i = runs.length - 1; i >= 0; i--) { runs[i].t += dt / runs[i].d; b = true; if (runs[i].t >= 1) { var r = runs.splice(i, 1)[0]; r.done(); } } if (trail && trail.t < 1) { trail.t = Math.min(1, trail.t + dt / 1300); b = true; }
    if (b || dirty || cur && !still) paintFrame(t); dirty = false;
  }
  function arc(a, b, n, c, lift, to_, jig, s) { var d = Math.acos(clamp(a[0] * b[0] + a[1] * b[1] + a[2] * b[2], -1, 1)), q = Math.sin(d) || 1; for (var i = 0; i <= n; i++) { var u = i / n; if (u > to_) break; var x = Math.sin((1 - u) * d) / q, y = Math.sin(u * d) / q; put([x * a[0] + y * b[0], x * a[1] + y * b[1], x * a[2] + y * b[2]], c, lift * Math.sin(Math.PI * u)); } }
  function paintFrame(t) {
    mv.n = 0; runs.forEach(function (r) { var d = Math.acos(clamp(r.a[0] * r.b[0] + r.a[1] * r.b[1] + r.a[2] * r.b[2], -1, 1)) || 1e-5, q = Math.sin(d), N = [r.a[1] * r.b[2] - r.a[2] * r.b[1], r.a[2] * r.b[0] - r.a[0] * r.b[2], r.a[0] * r.b[1] - r.a[1] * r.b[0]], nl = Math.hypot(N[0], N[1], N[2]) || 1; for (var m = 0; m < 620; m++) { var h = hash(m + 3), e = r.t * 1.35 - h * .35; if (e < 0 || e > 1) continue; e = e * e * (3 - 2 * e); var x = Math.sin((1 - e) * d) / q, y = Math.sin(e * d) / q, w = ((hash(m * 3 + 1) + hash(m * 5 + 2) - 1) * (.012 + .03 * Math.sin(Math.PI * e)) + Math.sin(Math.PI * e) * .09) * r.s / nl; put([x * r.a[0] + y * r.b[0] + N[0] * w, x * r.a[1] + y * r.b[1] + N[1] * w, x * r.a[2] + y * r.b[2] + N[2] * w], r.c, .6); } });
    if (trail) for (var k = 1; k <= trail.k; k++) arc(vec(trail.S[k - 1][3], trail.S[k - 1][2]), vec(trail.S[k][3], trail.S[k][2]), 70, INK.red, 1.6, k === trail.k ? ease(trail.t) : 1);
    if (world) { var e = (year - NOW) / FUT * 27 - .3; LK.forEach(function (l, n) { var a = world.S[l[0]], b = world.S[l[1]], s = Math.max(a.t, b.t) + 1.2 + (n % 5) * .25, u = clamp((e - s) / 2.4, 0, 1); if (u > 0) arc(a.v, b.v, 90, INK.gold, 1.4, u); }); }
    gl.viewport(0, 0, cv.width, cv.height); gl.clearColor(0, 0, 0, 0); gl.clear(gl.COLOR_BUFFER_BIT); gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA); var pers = Math.min(1, 1 / cam.z);
    gl.useProgram(P2.p); gl.disableVertexAttribArray(1); gl.bindBuffer(gl.ARRAY_BUFFER, quad); gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 0, 0); gl.enableVertexAttribArray(0); gl.uniform2f(P2.u.ctr, CX, CY); gl.uniform2f(P2.u.res, W, H); gl.uniform1f(P2.u.r, R0 * cam.z / (1 + .1425 * Math.min(1, 1 / cam.z))); gl.uniform3fv(P2.u.g, INK.g); gl.uniform3f(P2.u.e, 1, .27, .22); gl.uniform1f(P2.u.hc, hc ? 1 : 0); gl.uniform1f(P2.u.warm, world ? clamp((year - NOW) / FUT * 1.4 - .4, 0, 1) : 0); gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4);
    gl.useProgram(P1.p); gl.uniformMatrix3fv(P1.u.m, false, [M[0], M[3], M[6], M[1], M[4], M[7], M[2], M[5], M[8]]); gl.uniform2f(P1.u.ctr, CX, CY); gl.uniform2f(P1.u.res, W, H); gl.uniform1f(P1.u.r, R0 * cam.z); gl.uniform1f(P1.u.pers, pers); var q = new Float32Array(NR * 4), kk = new Float32Array(NR * 2); rings.forEach(function (r, i) { q.set([r.v[0], r.v[1], r.v[2], r.t], i * 4); kk[i * 2] = r.k; kk[i * 2 + 1] = r.s; }); gl.uniform4fv(P1.u.ring, q); gl.uniform2fv(P1.u.rk, kk);
    draw(land, Math.min(26, Math.max(2.1, R0 * cam.z * land.sp * .74))); if (patch) draw(patch.o, Math.max(2, R0 * cam.z * patch.o.sp * .80));
    if (mv.n) { [[mv.buf, mv.p, 3], [mv.col, mv.c, 4]].forEach(function (b) { gl.bindBuffer(gl.ARRAY_BUFFER, b[0]); gl.bufferData(gl.ARRAY_BUFFER, b[1].subarray(0, mv.n * b[2]), gl.DYNAMIC_DRAW); }); draw(mv, trail ? 4.4 : world ? 2.3 : 3); }
    var sh = clamp((cam.z - 1.15) / .5, 0, 1); if (Math.abs(sh - shade) > .02) { shade = sh; $('shade').style.opacity = sh; }
    names(t);
  }
  /* ---------- names on top */
  var spots = [], shade = 0;
  function names(t) {
    g2.setTransform(dpr, 0, 0, dpr, 0, 0); g2.clearRect(0, 0, W, H); spots = []; var used = [], ground = css(INK.g.map(function (x) { return x * 255; }), .84), f = function (n) { return n + 'px "Invariance Text", sans-serif'; }; g2.textBaseline = 'middle';
    function name(p, s, n, col, back, must) { g2.font = f(n); var w = g2.measureText(s).width, x = p[0] + 14, h = n * 1.35; if (x + w > W - 10) x = p[0] - 14 - w; var b = [x - 6, p[1] - h / 2, w + 12, h]; if (!must && (x < 4 || used.some(function (u) { return b[0] < u[0] + u[2] && b[0] + b[2] > u[0] && b[1] < u[1] + u[3] && b[1] + b[3] > u[1]; }))) return; used.push(b); g2.fillStyle = back; g2.fillRect(b[0], b[1], b[2], b[3]); g2.fillStyle = col; g2.fillText(s, x, p[1] + 1); }
    if (cur && !cur.terr) { var p = at(vec(cur.lon, cur.lat), .01); if (p[2] > .05) { var u = still ? .5 : t / 1400 % 1; g2.strokeStyle = css(INK.land, 1 - u); g2.lineWidth = 2; g2.beginPath(); g2.arc(p[0], p[1], 7 + u * 20, 0, 7); g2.stroke(); g2.fillStyle = css(INK.land); g2.beginPath(); g2.arc(p[0], p[1], 5.5, 0, 7); g2.fill(); name(p, cur.p && cur.k !== 'person' ? cur.p : cur.t, W > 820 ? 20 : 17, hc ? '#fff' : '#070809', css(INK.land), true); } }
    if (patch) { var R = patch.r, done = {}; for (var i = step - 1; i >= 0; i--) { var e = R.e[i]; if (done[e[2]] || cur && e[2] === cur.t) continue; done[e[2]] = 1; var q = at(vec(e[4], e[3]), .01); g2.fillStyle = css(e[5] === 'c' ? INK.blue : INK.red); g2.beginPath(); g2.arc(q[0], q[1], 4, 0, 7); g2.fill(); name(q, e[2], 15, css(INK.land), ground); } return; }
    if (trail) { for (i = trail.k - 1; i >= 0; i--) { var s = trail.S[i], z = at(vec(s[3], s[2]), .01); if (z[2] < .1) continue; g2.fillStyle = css(INK.red); g2.beginPath(); g2.arc(z[0], z[1], 4, 0, 7); g2.fill(); name(z, s[1], 15, css(INK.land), ground); } return; }
    if (power || world || !show || !show.film) return; var playing_ = on;
    items.forEach(function (it) { if (it.k === 'person' || it.k === 'party' && playing_ || it === cur || it.y > year) return; var age = year - it.y; if (playing_ && age > 9) return; var q = at(it.v, .01); if (q[2] < .12 || q[0] < 0 || q[0] > W) return; var a = playing_ ? 1 - age / 9 : age < 12 ? 1 : .45; g2.globalAlpha = a; g2.fillStyle = it.k === 'party' ? css(INK.gold) : css(hc ? INK.red : [255, 255, 255]); var r = it.k === 'party' ? 2.6 : 3.4; g2.fillRect(q[0] - r, q[1] - r, r * 2, r * 2); g2.globalAlpha = 1; spots.push([q[0], q[1], it]); });
    if (!playing_ && cam.z > 1.5) spots.filter(function (s) { return year - s[2].y < 6 && s[2].k !== 'party'; }).slice(-9).forEach(function (s) { name(s, s[2].t, 14, css(INK.land), ground); });
  }

  /* ---------- hands */
  var pts = {}, far = 0; cv.addEventListener('pointerdown', function (e) { pts[e.pointerId] = [e.clientX, e.clientY]; try { cv.setPointerCapture(e.pointerId); } catch (x) {} var k = Object.keys(pts); hold = { x: e.clientX, y: e.clientY, lon: cam.lon, lat: cam.lat, z: cam.z, d: k.length > 1 ? Math.hypot(pts[k[0]][0] - pts[k[1]][0], pts[k[0]][1] - pts[k[1]][1]) : 0 }; far = 0; cv.classList.add('held'); });
  cv.addEventListener('pointermove', function (e) { if (!hold || !pts[e.pointerId]) return; pts[e.pointerId] = [e.clientX, e.clientY]; var k = Object.keys(pts); if (k.length > 1) { if (hold.d) cam.z = want.z = clamp(hold.z * Math.hypot(pts[k[0]][0] - pts[k[1]][0], pts[k[0]][1] - pts[k[1]][1]) / hold.d, .8, 90); far = 99; return; } var dx = e.clientX - hold.x, dy = e.clientY - hold.y, s = 57.3 / (R0 * cam.z), a = cam.lon; far = Math.max(far, Math.hypot(dx, dy)); cam.lon = hold.lon - dx * s / Math.max(.35, Math.cos(cam.lat * D2)); cam.lat = clamp(hold.lat + dy * s, -80, 84); free = (cam.lon - a) / 16; want.lon = cam.lon; want.lat = cam.lat; want.z = cam.z; });
  function drop(e) { var n = Object.keys(pts).length; delete pts[e.pointerId]; cv.classList.remove('held'); if (!hold) return; hold = null; if (still) free = 0; if (n > 1) { free = 0; var k = Object.keys(pts)[0]; if (k) hold = { x: pts[k][0], y: pts[k][1], lon: cam.lon, lat: cam.lat, z: cam.z, d: 0 }; return; } if (far < 7 && e.type === 'pointerup') { free = 0; poke(e.clientX, e.clientY); } dirty = true; }
  cv.addEventListener('pointerup', drop); cv.addEventListener('pointercancel', drop);
  cv.addEventListener('wheel', function (e) { e.preventDefault(); want.lon = cam.lon; want.lat = cam.lat; want.z = clamp(want.z * Math.exp(-e.deltaY * .0015), .8, 90); cam.z += (want.z - cam.z) * .4; dirty = true; }, { passive: false });
  function poke(x, y) {
    if (!show) return; if (on) { playing(false); dirty = true; if (show.film) { look(); names(performance.now()); } } if (!show.film) return; var L = spots.filter(function (s) { return Math.hypot(s[0] - x, s[1] - y) < 24; }).sort(function (a, b) { return Math.hypot(a[0] - x, a[1] - y) - Math.hypot(b[0] - x, b[1] - y); }).map(function (s) { return s[2]; });
    if (L.length === 1) { film.said = cur = L[0]; card(L[0]); try { history.replaceState(null, '', '#' + L[0].id); } catch (e) {} } else if (L.length) { cur = null; tell('<h2>' + esc(L[0].p) + '</h2><p class="ln" style="flex-direction:column">' + L.sort(function (a, b) { return a.y - b.y; }).slice(0, 9).map(function (i) { return '<a href="#' + i.id + '">' + i.y + ', ' + esc(i.t) + '</a>'; }).join('') + '</p>'); }
    else { var b = [(x - CX) / (R0 * cam.z), (CY - y) / (R0 * cam.z)], q = b[0] * b[0] + b[1] * b[1]; if (q < 1) { var z = Math.sqrt(1 - q), v = [M[0] * b[0] + M[3] * b[1] + M[6] * z, M[1] * b[0] + M[4] * b[1] + M[7] * z, M[5] * b[1] + M[8] * z], best = -1, bi = 0; for (var i = 0; i < land.n; i++) { var d = land.p[i * 3] * v[0] + land.p[i * 3 + 1] * v[1] + land.p[i * 3 + 2] * v[2]; if (d > best) { best = d; bi = i; } } if (best > .9995) { var T = terr.filter(function (z) { return z.p.some(function (p) { return year >= p[0] && year < p[1] + 1 && p[3].has(bi); }); })[0]; if (T) { cur = T; card(T); } } } } dirty = true;
  }

  /* ---------- choosing */
  var pick = $('pick'), box = pick.querySelector('.in'), q = pick.querySelector('input');
  function li(k, n, s) { return '<li><button type="button" data-' + k + '"><b style="font-weight:400">' + esc(n) + '</b><span>' + esc(s) + '</span></button></li>'; }
  function fill() {
    var s = q.value.trim().toLowerCase(), ok = function (x) { return !s || x.toLowerCase().indexOf(s) >= 0; }, H_ = [], add = function (h, p, L) { if (L.length) H_.push('<h3>' + h + '</h3>' + (p && !s ? '<p>' + p + '</p>' : '') + '<ul>' + L.join('') + '</ul>'); };
    if (!s) H_.push('<ul>' + li('film="1', 'Everything, 1776 to now', mins(film.total)) + '</ul>'); add('Short ones', '', tours.filter(function (t) { return ok(t.n); }).map(function (t) { return li('tour="' + t.id, t.n.replace(/, \d.*$/, ''), (t.n.match(/, (\d{4}.*)$/) || [0, t.stops.length + ' stops'])[1]); }));
    add('Revolutions', 'Each one plays close to, on its own ground.', revs.revs.filter(function (r) { return ok(r.n + ' ' + r.w + ' ' + r.y); }).map(function (r) { return li('go="' + r.id, r.n, r.y); })); add('Powers', 'What each one held, from 1700 to 2010.', pol.polities.filter(function (p) { return ok(p.title); }).map(function (p) { return li('power="' + p.key, p.title, ''); })); add('Lives', 'Where they lived, move by move.', lives.map(function (j, i) { return ok(j.n) ? li('life="' + i, j.n, j.s[0][0] + '–' + j.s[j.s.length - 1][0]) : ''; }).filter(Boolean));
    if (s) { var hit_ = function (k) { return items.filter(function (i) { return k.indexOf(i.k) >= 0 && ok(i.t + ' ' + i.p + ' ' + i.y + ' ' + i.d); }).slice(0, 40).map(function (i) { return li('id="' + i.id, i.t, i.y); }); }; add('Events and wars', '', hit_(['event', 'war'])); add('States', '', terr.filter(function (t) { return ok(t.n); }).map(function (t) { return li('id="' + t.id, t.n, t.y0); })); add('Parties', '', hit_(['party'])); add('People', '', hit_(['person'])); if (!H_.length) H_.push('<p style="margin-top:20px">Nothing on the globe matches that.</p>'); }
    box.innerHTML = H_.join('');
  }
  function mins(s) { var m = s / 60; return m < 1.2 ? 'a minute' : Math.round(m) + ' minutes'; }
  function open(v) { pick.classList.toggle('on', v); $('open').setAttribute('aria-expanded', v); if (v) { fill(); setTimeout(function () { if (W > 820) q.focus(); else pick.querySelector('header button').focus(); }, 60); } else $('open').focus({ preventScroll: true }); }
  q.addEventListener('input', fill); pick.querySelector('header button').addEventListener('click', function () { open(false); });
  document.addEventListener('click', function (e) {
    var b = e.target.closest('[data-go],[data-tour],[data-power],[data-life],[data-id],[data-film],[data-again],[data-open],a[href^="#"]'); if (!b) return; var d = b.dataset, shut = function () { if (pick.classList.contains('on')) open(false); if (!$('all').hidden) { $('all').hidden = true; } };
    if (b.matches('a')) { e.preventDefault(); shut(); route(b.getAttribute('href').slice(1), false); return; } if (d.open != null) return open(true); shut(); if (d.go) rev(d.go, true); else if (d.tour) tour(tours.filter(function (t) { return t.id === d.tour; })[0], true); else if (d.power) empire(d.power, true); else if (d.life) life(+d.life, true); else if (d.id) route(d.id, false); else startFilm(0, true);
  });
  $('open').addEventListener('click', function () { open(!pick.classList.contains('on')); }); $('list').addEventListener('click', function () { playing(false); $('all').hidden = false; $('all').querySelector('button').focus(); }); $('all').querySelector('button').addEventListener('click', function () { $('all').hidden = true; $('list').focus(); });
  playB.addEventListener('click', function () { if (!show) return startFilm(0, true); if (on) return playing(false); if (show.film) { if (clock >= film.total - .1) seek(0); else if (film.said === cur && cur) film.said = null; } else if (step >= show.steps.length - 1) { show.done = false; to(0, true); } playing(true); });
  $('next').addEventListener('click', function () { if (!show) startFilm(0, false); else { playing(false); next(); } }); $('prev').addEventListener('click', function () { if (show) { playing(false); prev(); } }); $('fast').addEventListener('click', function () { speed = speed === 1 ? 2 : 1; this.textContent = speed === 1 ? 'Faster' : 'Slower'; });
  addEventListener('keydown', function (e) { if (e.target.closest('input,textarea')) { if (e.key === 'Escape') open(false); return; } if (e.key === 'Escape') { if (!$('all').hidden) $('all').hidden = true; else if (pick.classList.contains('on')) open(false); return; } if (e.target.closest('button,a') && (e.key === ' ' || e.key === 'Enter')) return; if (e.key === ' ') { e.preventDefault(); playB.click(); } else if (e.key === 'ArrowRight') $('next').click(); else if (e.key === 'ArrowLeft') $('prev').click(); });

  /* a low thump under each rising, if you want it */
  var ac = null, snd = false; function thud(k) { if (!snd || !ac || document.hidden) return; var t = ac.currentTime, o = ac.createOscillator(), g = ac.createGain(); o.frequency.setValueAtTime(74, t); o.frequency.exponentialRampToValueAtTime(31, t + .5); g.gain.setValueAtTime(.0001, t); g.gain.exponentialRampToValueAtTime(.34 * Math.min(1, k), t + .012); g.gain.exponentialRampToValueAtTime(.0001, t + .75); o.connect(g); g.connect(ac.destination); o.start(t); o.stop(t + .8); }
  $('snd').addEventListener('click', function () { snd = !snd; if (snd && !ac) ac = new (window.AudioContext || window.webkitAudioContext)(); if (ac && snd) ac.resume(); this.textContent = snd ? 'Sound on' : 'Sound off'; this.setAttribute('aria-pressed', snd); thud(1); });

  /* ---------- start */
  function route(h, run) {
    h = decodeURIComponent(h || ''); if (!h) return false; if (revs.revs.some(function (r) { return r.id === h; })) return rev(h, run); var m; if (m = h.match(/^tour-(.+)/)) { var t = tours.filter(function (x) { return x.id === m[1]; })[0]; if (t) { tour(t, run); return true; } } if (m = h.match(/^power-([a-z]+)(?:-(\d+))?/)) return empire(m[1], run && !m[2], m[2]); if (m = h.match(/^life-(\d+)/)) return life(+m[1], run);
    if (h === 'revolution') { use({ film: 1, hash: null }); seek(film.end + .01, true); playing(!still); tick(0); return true; } if (m = h.match(/^y(\d{4})$/)) { use({ film: 1, hash: null }); seek(timeOf(clamp(+m[1], Y0, NOW) + .01)); return true; } var it = byId[h]; if (it) { one(it); return true; } return false;
  }
  function cover() { use({ film: 1, hash: null, title: '' }); show = null; year = NOW; setYear(NOW); yr.textContent = '1776'; paint(); playB.textContent = 'Play'; tell('<h1>Atlas</h1><p>' + esc(document.querySelector('meta[name=description]').content) + '</p><p class="go"><button type="button" class="b r" data-film="1">Play it, ' + mins(film.total) + '</button><button type="button" class="b" data-open>Choose one</button></p>'); pos(); }
  function lost() { tell('<h2>The map didn’t load</h2><p>Check your connection and try again. Everything on it is also written out as a list.</p>'); }
  var tours, lives, pol; size(); addEventListener('resize', size); addEventListener('hashchange', function () { route(location.hash.slice(1), true); });
  Promise.all(['/assets/globe/land.json', '/archive/atlas.json', '/assets/revolutions.json', '/assets/atlas_tours.json', '/assets/atlas_journeys.json', '/assets/borders/polities.json'].map(get)).then(function (d) {
    var L = d[0], n = L.n, P = new Float32Array(n * 3); LO = new Float32Array(n); LA = new Float32Array(n); for (var i = 0; i < n; i++) { LO[i] = L.lon[i] / 100; LA[i] = L.lat[i] / 100; P.set(vec(LO[i], LA[i]), i * 3); }
    land = cloud(P); terr = L.terr; terr.forEach(function (t) { t.terr = 1; byId[t.id] = t; t.p.forEach(function (p) { var k = -1; p[2] = p[2].map(function (x) { return k += x; }); p[3] = new Set(p[2]); }); }); items = d[1]; items.forEach(function (x) { byId[x.id] = x; x.v = vec(x.lon, x.lat); }); revs = d[2]; tours = d[3]; lives = d[4]; pol = d[5]; makeFilm(); paint(); land.c.set(land.t); if (!route(location.hash.slice(1), true)) cover(); size(); requestAnimationFrame(frame); if (document.fonts) document.fonts.ready.then(function () { dirty = true; pos(); });
    window.ATLAS = { film: film, seek: seek, cam: cam, want: want, show: function () { return show; }, play: startFilm, rev: rev, power: empire, life: life, pause: function () { playing(false); } };
  }).catch(function (e) { console.error(e); lost(); });
})();

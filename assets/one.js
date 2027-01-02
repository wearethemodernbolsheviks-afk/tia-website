/* Invariance. One set of points, never more and never fewer, arranged into every picture on the site: letters of the Manifesto that make a
   face, a globe, five hundred profits, strokes of an engraving, an emblem. Each section stands on a ground of its own colour, and where two
   meet the edge comes apart in squares. On the home page scrolling moves the points; on section pages the list does; the pointer pushes them.
   Drawn with WebGL 1. With reduced motion nothing moves by itself; without WebGL the plain pictures stay. */
(function () {
  'use strict';
  var root = document.documentElement; if (!root.hasAttribute('data-one')) return;
  var still = matchMedia('(prefers-reduced-motion: reduce)').matches, small = matchMedia('(max-width: 760px)').matches, lean = navigator.connection && navigator.connection.saveData;
  function $(s, r) { return (r || document).querySelector(s); }
  function $$(s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); }
  function el(t, c) { var e = document.createElement(t); if (c) e.className = c; return e; }
  var N = small ? 22000 : 52000;
  function hash(i) { var x = Math.sin(i * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); }
  function hex(h) { h = h.replace('#', ''); return [0, 2, 4].map(function (i) { return parseInt(h.substr(i, 2), 16) / 255; }); }

  /* ---------------------------------------------------------------- the sections: ground, ink, second ink, mark (0 letter, 1 dot, 2 stroke, 3 square), size */
  var INK = {
    open: { g: '#070102', c: '#ff5a50', a: '#ffe9e4', m: 3, s: 1.7 },
    talk: { g: '#a9c4cf', c: '#08151c', a: '#ffffff', m: 1, s: 2.1 },
    read: { g: '#e6dcc6', c: '#17110c', a: '#d3141c', m: 0, s: 7.6 },
    ask: { g: '#a9c4cf', c: '#08151c', a: '#d3141c', m: 1, s: 2 },
    map: { g: '#040607', c: '#e6dcc6', a: '#ff2d33', m: 1, s: 1.9 },
    analyse: { g: '#0b0524', c: '#a78bff', a: '#ffffff', m: 1, s: 2 },
    build: { g: '#ea6c12', c: '#210b00', a: '#210b00', m: 2, s: 4.6 },
    act: { g: '#d3141c', c: '#0d0102', a: '#0d0102', m: 3, s: 2.3 },
    about: { g: '#f3f1ec', c: '#0d0c0b', a: '#d3141c', m: 1, s: 2.4 }
  };
  /* what each picture is and how to take ink from it. inv: ink goes where the picture is dark. lo, hi: the range that counts. f: middle of the crop, across and down, and its height as a share of the picture's */
  var PIC = {
    'red-corridor': { lo: .3, hi: .95, g: 1.3 }, 'megastructure': { inv: 1, auto: .5, g: 1.5 }, 'mural': { from: 'megastructure', inv: 1, auto: .52, g: 1.5, f: [.6, .5, 1, 1.3] }, 'self-made': { inv: 1, lo: .56, hi: .98, g: 1.1 },
    'red-rider': { inv: 1, auto: .5, g: 1.8 }, 'grave-diggers': { inv: 1, auto: .42, g: 1.6, f: [.52, .66, .68] }, 'eye-bomb': { inv: 1, auto: .42, g: 1.7 }, 'window-neon': { inv: 1, auto: .5, g: 1.8 }, 'dusk-train': { inv: 1, auto: .62, g: 1.7 }, 'night-flight': { inv: 1, auto: .4, g: 1.6 },
    'marx-monument': { inv: 1, auto: .4, g: 1.4 }, 'fallen-gaze': { inv: 1, auto: .4, g: 1.5 }, 'sack-of-rome': { inv: 1, auto: .4, g: 1.5 }, 'icarus': { lo: .3, hi: .8, g: 1 }, 'orbit-sphere': { lo: .16, hi: .8, g: .9 }, 'orbit-sketch': { lo: .2, hi: .8, g: .8 }, 'oort-cloud': { lo: .1, hi: .9, g: 1.2 },
    'night-towers': { lo: .12, hi: .8, g: 1.1 }, 'torus-light': { lo: .25, hi: .8, g: .8, f: [.5, .425, .3, 2] }, 'black-hole': { lo: .2, hi: .98, g: 1.3 }, 'concorde-eclipse': { lo: .3, hi: .95, g: 1.3 }, 'lenin-moon': { lo: .06, hi: .75, g: 1 }, 'marx-silhouette': { lo: .25, hi: .7, g: .8 }
  };
  /* the pictures that hold up as ink, page by page; and for the lines of the section pages, by the picture Red corridor gives them */
  var PAGE = { '/mass/': 'black-hole', '/rooms/': 'orbit-sphere', '/rooms/how/': 'orbit-sketch', '/circle/': 'grave-diggers', '/atlas/': '@globe', '/uprisings/': '@globe', '/atlas/borders/': '@globe', '/atlas/narrows/': 'night-flight', '/atlas/revolutions/': 'self-made', '/capital/': 'marx-silhouette', '/capital/the-commodity/': 'two-heads', '/capital/the-trick/': 'torus-light', '/capital/money/': 'black-hole', '/capital/many-hands/': 'pyramids', '/capital/wages/': 'megastructure', '/capital/accumulation/': 'orbit-sphere', '/capital/machinery/': 'control-room', '/capital/the-reserve-army/': 'fallen-gaze', '/capital/blood-and-fire/': 'fallen-angel', '/atlas/infrastructure/': 'night-flight', '/spectre/capital/': '@rays', '/spectre/strikes/': 'dusk-train', '/spectre/chokepoints/': 'torus-light', '/calculators/': 'orbit-sketch', '/plan/': 'orbit-sphere', '/models/': 'orbit-sketch', '/futures/': 'black-hole', '/experiments/cybersyn/': 'mural', '/experiments/drone/': 'concorde-eclipse',
    '/safety/': 'red-rider', '/safety/digital/': 'eye-bomb', '/safety/photos/': 'fallen-gaze', '/rooms/': 'window-neon', '/press/': 'marx-monument', '/app/': 'night-flight', '/archive/all/': 'orbit-sphere', '/circle/': 'icarus', '/librarian/': 'orbit-sketch', '/archive/galaxy/': 'oort-cloud', '/archive/translation/': 'sack-of-rome', '/plates/': 'fallen-gaze', '/about/': '@emblem', '/dispatches/': 'grave-diggers' };
  function pageOf(u) { var best = ''; for (var k in PAGE) if (u.indexOf(k) === 0 && k.length > best.length) best = k; return PAGE[best]; }
  function src(n) { return '/assets/plates/' + n + '.webp'; }
  var mem = {}; function image(u) { return mem[u] || (mem[u] = new Promise(function (ok, no) { var i = new Image(); i.decoding = 'async'; i.onload = function () { ok(i); }; i.onerror = no; i.src = u; })); }
  function get(u, json) { return mem[u] || (mem[u] = fetch(u).then(function (r) { if (!r.ok) throw new Error(u); return json ? r.json() : r.text(); })); }

  /* ---------------------------------------------------------------- arranging the points. Every arrangement is N times (x, y, z, what): x and y from -½ to ½ of its height, y down;
     what: 32 to 126 is a letter, 200 the second ink, 0 the first, -1 stays out of sight */
  var W0 = 256, H = null;   // a Hilbert curve over the picture: neighbours on the curve are neighbours in the picture, so points travel together
  function curve() { if (H) return H; H = new Uint32Array(W0 * W0); for (var d = 0; d < W0 * W0; d++) { var t = d, x = 0, y = 0; for (var s = 1; s < W0; s *= 2) { var rx = 1 & (t / 2), ry = 1 & (t ^ rx), q; if (!ry) { if (rx) { x = s - 1 - x; y = s - 1 - y; } q = x; x = y; y = q; } x += s * rx; y += s * ry; t = Math.floor(t / 4); } H[d] = y * W0 + x; } return H; }
  /* how much ink each of W0 by W0 places wants, 0 to 1 */
  function ink(im, o, cut) {
    var w = im.naturalWidth, h = im.naturalHeight, f = o.f, cv = el('canvas'), c = cv.getContext('2d', { willReadFrequently: true }), sx = 0, sy = 0, sw = w, sh = h; cv.width = cv.height = W0;
    if (f) { sh = h * f[2]; sw = Math.min(w, sh * (f[3] || w / h)); sx = Math.max(0, Math.min(w - sw, f[0] * w - sw / 2)); sy = Math.max(0, Math.min(h - sh, f[1] * h - sh / 2)); }
    if (o.blur) { c.filter = 'blur(' + o.blur + 'px)'; } c.fillStyle = o.under || '#000'; c.fillRect(0, 0, W0, W0); c.drawImage(im, sx, sy, sw, sh, 0, 0, W0, W0); var p = c.getImageData(0, 0, W0, W0).data, d = new Float32Array(W0 * W0);
    var i, l; for (i = 0; i < d.length; i++) { l = Math.max((p[i * 4] * .3 + p[i * 4 + 1] * .59 + p[i * 4 + 2] * .11), o.inv ? 0 : p[i * 4] * .72) / 255; if (o.inv) l = 1 - l; d[i] = l; }
    if (o.auto) { var hist = new Uint32Array(256), n = 0, lo = 0, hi = 1, k; for (i = 0; i < d.length; i++) hist[Math.min(255, Math.floor(d[i] * 256))]++; for (k = 0; k < 256; k++) { n += hist[k]; if (n < d.length * o.auto) lo = k / 256; if (n < d.length * .985) hi = k / 256; } o = { lo: lo, hi: Math.max(lo + .02, hi), g: o.g }; }   // levels taken from the picture itself
    for (i = 0; i < d.length; i++) { l = Math.max(0, Math.min(1, (d[i] - o.lo) / (o.hi - o.lo))); l = Math.pow(l, o.g || 1); var x = i % W0 / W0, y = Math.floor(i / W0) / W0; if (cut !== false) { var ed = Math.max(0, Math.min(1, x / .13, (1 - x) / .13, y / .1, (1 - y) / .1)); l *= ed * ed * (3 - 2 * ed); } d[i] = l; }
    return { d: d, a: sw / sh };
  }
  function stipple(k) {   // evenly spaced along the curve by how much ink there is: a dither
    var d = k.d, h = curve(), out = new Float32Array(N * 4), sum = 0, i, n = 0, acc = 0; for (i = 0; i < d.length; i++) sum += d[i]; var step = sum / N, next = step * .5;
    for (i = 0; i < h.length && n < N; i++) { var c = h[i]; acc += d[c]; while (acc > next && n < N) { var x = (c % W0 + hash(n * 2)) / W0, y = (Math.floor(c / W0) + hash(n * 2 + 1)) / W0; out[n * 4] = (x - .5) * k.a; out[n * 4 + 1] = y - .5; out[n * 4 + 2] = (hash(n + 9) - .5) * .06; n++; next += step; } }
    for (; n < N; n++) { var m = Math.floor(hash(n) * n) * 4; out.copyWithin(n * 4, m, m + 4); } out.a = k.a; return out;
  }
  function typed(k, text) {   // the same picture as a page from a typewriter: real words in reading order, struck again where it should be darker
    var rows = small ? 84 : 112, cw = .55, cols = Math.round(rows * k.a / cw), d = k.d, cells = [], r, c, t = 0, i;
    for (r = 0; r < rows; r++) for (c = 0; c < cols; c++) { var v = 0, n = 0, x0 = Math.floor(c / cols * W0), x1 = Math.max(x0 + 1, Math.floor((c + 1) / cols * W0)), y0 = Math.floor(r / rows * W0), y1 = Math.max(y0 + 1, Math.floor((r + 1) / rows * W0)); for (var y = y0; y < y1; y++) for (var x = x0; x < x1; x++) { v += d[y * W0 + x]; n++; } v /= n; if (v > .1) cells.push([c, r, v]); }
    var strikes = []; cells.forEach(function (q) { var ch = text.charCodeAt(t++ % text.length); if (ch === 32 && q[2] > .5) ch = text.charCodeAt(t++ % text.length); var m = q[2] > .78 ? 4 : q[2] > .55 ? 3 : q[2] > .3 ? 2 : 1; for (i = 0; i < m; i++) strikes.push([(q[0] + .5) / cols, (q[1] + .5) / rows, ch, i]); });
    var h = curve(), at = new Uint32Array(W0 * W0); for (i = 0; i < h.length; i++) at[h[i]] = i; strikes.forEach(function (s) { s[4] = at[Math.min(W0 - 1, Math.floor(s[1] * W0)) * W0 + Math.min(W0 - 1, Math.floor(s[0] * W0))]; }); strikes.sort(function (a, b) { return a[4] - b[4]; });
    var out = new Float32Array(N * 4), M = strikes.length; for (i = 0; i < N; i++) { var j = Math.floor(i * M / N), first = M >= N || i === 0 || Math.floor((i - 1) * M / N) !== j, s = strikes[j], o = i * 4; out[o] = (s[0] - .5) * k.a + (s[3] ? (hash(j) - .5) * .0042 : 0); out[o + 1] = s[1] - .5 + (s[3] ? (hash(j + 5) - .5) * .0042 : 0); out[o + 2] = 0; out[o + 3] = first ? s[2] : -1; }
    out.a = k.a; out.rows = rows; return out;
  }
  function globe(land, ev) {   // z is depth: the globe turns
    var out = new Float32Array(N * 4), i, o, E = Math.min(ev.length, 400), per = small ? 14 : 26, G = E * per, L = Math.floor((N - G) * .84);
    function put(i, lon, lat, r, w) { var a = lon * Math.PI / 180, b = lat * Math.PI / 180, o = i * 4; out[o] = Math.cos(b) * Math.sin(a) * r; out[o + 1] = -Math.sin(b) * r; out[o + 2] = Math.cos(b) * Math.cos(a) * r; out[o + 3] = w; }
    var ls = land.slice().sort(function (a, b) { return a[0] - b[0] || a[1] - b[1]; });
    for (i = 0; i < L; i++) { var q = ls[Math.floor(i * ls.length / L)]; put(i, q[0] + (hash(i) - .5) * 2.5, q[1] + (hash(i + .5) - .5) * 2.5, .5, 0); }
    for (; i < N - G; i++) { var k = i % 24, u = hash(i * 1.7); if (k < 12) put(i, k * 30, u * 180 - 90, .5, 0); else put(i, u * 360, (k - 17.5) * 14, .5, 0); }
    for (var e = 0; e < E; e++) for (var j = 0; j < per; j++, i++) { var h = j / per; put(i, ev[e][0], ev[e][1], .502 + h * h * .1, 200); }   // each event stands up as a needle
    out.a = 1; out.spin = 1; return out;
  }
  function discs(p) {   // the points shared out by profit: every one is worth the same money. p: middle across, middle down, radius, for each company
    var out = new Float32Array(N * 4), M = p.length, sum = 0, i = 0; p.forEach(function (q) { sum += q[2] * q[2]; });
    for (var k = 0, acc = 0; k < M; k++) { acc += p[k][2] * p[k][2]; var e = Math.min(N, Math.round(acc / sum * N)), n = e - i, s = i; for (; i < e; i++) { var r = p[k][2] * .97 * Math.sqrt((i - s + .5) / n), a = (i - s) * 2.399963; out[i * 4] = p[k][0] + Math.cos(a) * r; out[i * 4 + 1] = p[k][1] + Math.sin(a) * r; out[i * 4 + 2] = (hash(k) - .5) * .16; out[i * 4 + 3] = k < 10 ? 200 : 0; } }
    for (; i < N; i++) out[i * 4 + 3] = -1; out.a = 1; return out;
  }
  function sun() {   // a red sun in slices, held up by black threads: Pluribus. The threads are the texts it has read
    var out = new Float32Array(N * 4), i = 0, A = Math.floor(N * .4), R = .27, cy = -.17, K = 26, T = small ? 110 : 190;
    for (; i < A; i++) { var v = hash(i) * 2 - 1, k = Math.floor((v + 1) / 2 * K), m = (k + .5) / K * 2 - 1, q = (v - m) * K / 2, th = m < -.1 ? .98 : 1 - .66 * (m + .1); v = m + q * th * 2 / K; var w = Math.sqrt(Math.max(0, 1 - v * v)), sl = hash(k * 3.3) > .86 ? (hash(k) - .5) * .05 : 0; out[i * 4] = (hash(i + .5) * 2 - 1) * w * R + sl; out[i * 4 + 1] = cy + v * R; out[i * 4 + 2] = .03; out[i * 4 + 3] = 200; }
    for (; i < N; i++) { var j = i % T, u = j / (T - 1) * 2 - 1, s = hash(i * 1.3), x0 = u * R * .95, y0 = cy + Math.sqrt(1 - u * u * .9) * R * .84, x2 = u * .98 + (hash(j) - .5) * .12, y2 = .62, x1 = u * R * 1.25 + (hash(j + 7) - .5) * .05, y1 = .2, o = i * 4; out[o] = (1 - s) * (1 - s) * x0 + 2 * s * (1 - s) * x1 + s * s * x2; out[o + 1] = (1 - s) * (1 - s) * y0 + 2 * s * (1 - s) * y1 + s * s * y2; out[o + 2] = (hash(j + 2) - .5) * .1; out[o + 3] = 0; }
    out.a = 1.15; return out;
  }
  function flat(im) { var k = ink(im, { lo: .3, hi: .5 }, false); return stipple(k); }
  var made = {};
  /* a picture by name: a plate, or one of the drawn ones */
  function arrange(n, extra) {
    var key = n + (extra || ''); if (made[key]) return made[key]; var p;
    if (n === '@marx') p = Promise.all([image('/assets/hexl/marx.webp'), get('/assets/one/words/marx.txt')]).then(function (r) { return typed(ink(r[0], { lo: .06, hi: .62, g: .8, blur: 1.1 }), r[1]); });
    else if (n === '@face') p = Promise.all([image(extra.split('|')[0]), extra.split('|')[1].charAt(0) === '=' ? extra.split('|')[1].slice(1) : get('/assets/one/words/' + extra.split('|')[1] + '.txt')]).then(function (r) { return typed(ink(r[0], { lo: .06, hi: .62, g: .8, blur: 1.1 }), r[1]); });
    else if (n === '@globe') p = Promise.all([get('/assets/atlas_land.json', 1), get('/assets/one/events.json', 1)]).then(function (r) { return globe(r[0], r[1]); });
    else if (n === '@rays') p = get('/assets/one/profits.json', 1).then(discs);
    else if (n === '@sun') p = Promise.resolve(sun());
    else if (n === '@emblem') p = image('/assets/emblem-hss.webp').then(flat);
    else p = image(src((PIC[n] || {}).from || n)).then(function (im) { return stipple(ink(im, PIC[n] || { lo: .1, hi: .85, g: 1.1 })); });
    return (made[key] = p.then(function (a) { a.name = n; return a; }));
  }

  /* ---------------------------------------------------------------- drawing */
  var EDGE = 'uniform float yb,cell,band;float h21(vec2 p){return fract(sin(dot(p,vec2(12.9898,78.233)))*43758.5453);}float low(vec2 p){vec2 c=floor(p/cell);float d=(c.y*cell+cell*.5-yb)/band;return d>.5?1.:d<-.5?0.:step(h21(c)+h21(vec2(floor(c.x/3.),7.))*.35-.17,d+.5);}';
  var VS = 'precision highp float;attribute vec4 A,B,R;uniform vec2 px,mp;uniform vec3 pa,pb;uniform vec4 sty;uniform float k,dp,t,rot,sa,sb,mr;uniform vec3 ca,cb,aa,ab;varying vec3 C;varying float M,O,Q;' + EDGE +
    'vec3 turn(vec3 p,float a){float c=cos(a),s=sin(a);return vec3(p.x*c+p.z*s,p.y,p.z*c-p.x*s);}' +
    'void main(){float e=clamp((k*1.6-R.x*.6),0.,1.);e=e*e*(3.-2.*e);vec3 a=A.xyz,b=B.xyz;float va=1.,vb=1.;if(sty.z>.5){a=turn(a,rot);a.yz=vec2(a.y*.93-a.z*.36,a.z*.93+a.y*.36);va=smoothstep(-.02,.16,a.z);}if(sty.w>.5){b=turn(b,rot);b.yz=vec2(b.y*.93-b.z*.36,b.z*.93+b.y*.36);vb=smoothstep(-.02,.16,b.z);}' +
    'vec2 P=mix(pa.xy+a.xy*pa.z,pb.xy+b.xy*pb.z,e);float w=sin(e*3.14159);P+=vec2(cos(R.y*6.283+t*.3),sin(R.y*6.283+t*.2))*w*(40.+R.z*R.z*260.)*dp;P+=(mp/px-.5)*(mix(a.z,b.z,e))*-60.*dp;P+=vec2(sin(t*1.3+R.y*40.),cos(t*1.1+R.z*40.))*.35*dp;' +
    'vec2 dm=P-mp;float dl=length(dm);if(dl<mr&&dl>.01)P+=dm/dl*(mr-dl)*(mr-dl)/mr*.9;' +
    'float on=low(P);float half2=step(.5,e+(R.w-.5)*.4);C=mix(mix(ca,cb,on),mix(aa,ab,on),step(199.,mix(A.w,B.w,half2)));M=mix(sty.x,sty.y,half2);Q=mix(A.w,B.w,half2);' +
    'O=mix(va*step(-.5,A.w),vb*step(-.5,B.w),e);if(M>.5&&Q>31.&&Q<199.)Q=0.;gl_PointSize=max(1.,mix(sa,sb,e)*dp*(M>.5?.75+R.z*.6:1.)+(M>.5&&M<2.5?1.:0.));gl_Position=vec4(P.x/px.x*2.-1.,1.-P.y/px.y*2.,0.,1.);}';
  var FS = 'precision highp float;varying vec3 C;varying float M,O,Q;uniform sampler2D atl;uniform float al;void main(){float a=1.;vec2 p=gl_PointCoord;if(M<.5){if(Q<33.)discard;float q=floor(Q+.5)-32.;vec2 c=vec2(mod(q,16.),floor(q/16.));a=texture2D(atl,(c+p)/vec2(16.,6.)).a;}else if(M<1.5){a=smoothstep(.5,.34,length(p-.5));}else if(M<2.5){a=step(abs(p.y-.5),.17);}if(a*O<.04)discard;gl_FragColor=vec4(C,a*O*al);}';
  var GV = 'attribute vec2 a;void main(){gl_Position=vec4(a,0.,1.);}';
  var GF = 'precision highp float;uniform vec2 px,cv,fc;uniform vec3 g0,g1;uniform float ph,t,dp,sd,vd;uniform sampler2D im;' + EDGE +
    'vec3 red(vec3 c){float l=max(dot(c,vec3(.3,.59,.11)),c.r*.72);l=smoothstep(.03,.94,l);return l<.62?mix(vec3(.027,.004,.008),vec3(.95,.12,.14),l/.62):mix(vec3(.95,.12,.14),vec3(1.,.93,.9),(l-.62)/.38);}' +
    'void main(){vec2 p=vec2(gl_FragCoord.x,px.y-gl_FragCoord.y);float on=low(p);vec3 o=mix(g0,g1,on);if(ph>0.&&on<.5){vec2 g=p;float gone=1.-ph;vec2 bl=vec2(56.,20.)*dp;vec2 id=floor(p/bl);float h=h21(id+3.);float row=floor(p.y/(5.*dp));g.x+=(h21(vec2(row,floor(gone*24.)))-.5)*step(1.-gone,h21(vec2(row,3.)))*90.*dp*gone;vec2 u=(g/px-.5)*cv+fc;vec3 q=texture2D(im,clamp(u,.001,.999)).rgb;q=vd>0.?mix(red(q),q*.8,vd):red(q);q*=1.+(h21(p+fract(t))-.5)*.09;o=mix(o,q,step(gone*1.15,h));}gl_FragColor=vec4(o,1.);}';
  function Field(cv, o) {
    var gl = this.gl = cv.getContext('webgl', { alpha: false, antialias: false, powerPreference: 'high-performance' }); if (!gl) { root.classList.add('nt-nogl'); return; } this.cv = cv; this.o = o || {}; var me = this;
    function prog(v, f, names) { var p = gl.createProgram(); [[gl.VERTEX_SHADER, v], [gl.FRAGMENT_SHADER, f]].forEach(function (s) { var h = gl.createShader(s[0]); gl.shaderSource(h, s[1]); gl.compileShader(h); if (!gl.getShaderParameter(h, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(h)); gl.attachShader(p, h); }); gl.linkProgram(p); var u = {}; names.split(' ').forEach(function (n) { u[n] = gl.getUniformLocation(p, n); }); return { p: p, u: u }; }
    this.P = prog(VS, FS, 'px mp pa pb sty k dp t rot sa sb mr ca cb aa ab yb cell band atl al'); this.G = prog(GV, GF, 'px cv fc g0 g1 ph t dp im yb cell band vd'); this.loc = ['A', 'B', 'R'].map(function (n) { return gl.getAttribLocation(me.P.p, n); }); this.ga = gl.getAttribLocation(this.G.p, 'a');
    this.quad = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, this.quad); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW);
    var r = new Float32Array(N * 4); for (var i = 0; i < N; i++) { r[i * 4] = i / N * .55 + hash(i) * .45; r[i * 4 + 1] = hash(i * 3.1); r[i * 4 + 2] = hash(i * 5.7); r[i * 4 + 3] = hash(i * 7.3); } this.R = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, this.R); gl.bufferData(gl.ARRAY_BUFFER, r, gl.STATIC_DRAW);
    this.bufs = new Map(); this.a = this.b = null; this.k = 0; this.yb = 1e6; this.g0 = this.g1 = [0, 0, 0]; this.ph = 0; this.mx = this.my = -999; this.rot = -.4; this.on = true; this.atlas();
    new ResizeObserver(function () { me.fit(); me.dirty = true; me.wake(); }).observe(cv); new IntersectionObserver(function (e) { me.on = e[0].isIntersecting; me.wake(); }).observe(cv); document.addEventListener('visibilitychange', function () { me.wake(); }); this.fit();
    function awake() { me.act = performance.now(); } addEventListener('scroll', awake, { passive: true });   // at rest it draws half as often
    addEventListener('pointermove', function (e) { if (e.pointerType !== 'mouse') return; awake(); var q = cv.getBoundingClientRect(); me.tx = (e.clientX - q.left) * me.dp; me.ty = (e.clientY - q.top) * me.dp; if (me.mx < -900) { me.mx = me.tx; me.my = me.ty; } }, { passive: true });
  }
  var F = Field.prototype;
  F.atlas = function () { var gl = this.gl, S = 40, c = el('canvas'), g = c.getContext('2d'), me = this; c.width = S * 16; c.height = S * 6; function paint() { g.clearRect(0, 0, c.width, c.height); g.fillStyle = g.strokeStyle = '#fff'; g.lineWidth = 2.2; g.font = '46px Invariance Text, monospace'; g.textAlign = 'center'; g.textBaseline = 'alphabetic'; for (var i = 0; i < 96; i++) { var ch = String.fromCharCode(32 + i); g.fillText(ch, (i % 16 + .5) * S, (Math.floor(i / 16) + .86) * S); g.strokeText(ch, (i % 16 + .5) * S, (Math.floor(i / 16) + .86) * S); } gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, me.at || (me.at = gl.createTexture())); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, c); [[gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE], [gl.TEXTURE_MIN_FILTER, gl.LINEAR], [gl.TEXTURE_MAG_FILTER, gl.LINEAR]].forEach(function (x) { gl.texParameteri(gl.TEXTURE_2D, x[0], x[1]); }); me.dirty = true; me.wake(); } paint(); if (document.fonts) document.fonts.load('40px Invariance Text').then(paint, function () {}); };
  F.fit = function () { var q = this.cv.getBoundingClientRect(), d = this.dp = Math.min(small ? 2 : 1.75, devicePixelRatio || 1) * (this.low || 1); this.w = q.width; this.h = q.height; this.cv.width = Math.max(2, Math.round(q.width * d)); this.cv.height = Math.max(2, Math.round(q.height * d)); };
  F.buf = function (a) { var b = this.bufs.get(a); if (!b) { var gl = this.gl; b = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, b); gl.bufferData(gl.ARRAY_BUFFER, a, gl.STATIC_DRAW); this.bufs.set(a, b); } return b; };
  /* where a picture stands: middle across, middle down, height, all as shares of the canvas (wide screens, then phones) */
  F.place = function (s) { var p = small ? s.pp || [.5, .4, .7] : s.p || [.74, .47, .88], H1 = Math.min(this.h, innerHeight), h = p[2] * H1, a = s.pts ? s.pts.a : 1, lim = (small ? 1.02 : p[3] || .62) * this.w; if (h * a > lim) h = lim / a; return [p[0] * this.w * this.dp, p[1] * H1 * this.dp, h * this.dp]; };
  F.size = function (s) { var i = s.ink; return i.m === 0 && s.pts && s.pts.rows ? Math.max(4.5, this.place(s)[2] / this.dp / s.pts.rows * 1.12) : i.s * (small ? .92 : Math.max(.85, Math.min(1.35, this.h / 860))); };
  F.photo = function (im, f) { var gl = this.gl, t = this.pt || (this.pt = gl.createTexture()); gl.activeTexture(gl.TEXTURE1); gl.bindTexture(gl.TEXTURE_2D, t); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGB, gl.RGB, gl.UNSIGNED_BYTE, im); [[gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE], [gl.TEXTURE_MIN_FILTER, gl.LINEAR], [gl.TEXTURE_MAG_FILTER, gl.LINEAR]].forEach(function (x) { gl.texParameteri(gl.TEXTURE_2D, x[0], x[1]); }); this.im = im; this.pf = f; this.dirty = true; this.wake(); };
  /* the next frame of a film, into the same place as the photograph */
  F.frame = function (v) { var gl = this.gl; gl.activeTexture(gl.TEXTURE1); gl.bindTexture(gl.TEXTURE_2D, this.pt); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGB, gl.RGB, gl.UNSIGNED_BYTE, v); this.im = v; this.dirty = true; };
  F.wake = function () { if (this.run || !this.gl || !this.on || document.hidden || !this.a) return; this.run = true; var me = this, last = 0; requestAnimationFrame(function f(t) { if (!me.on || document.hidden) { me.run = false; return; } var dt = Math.min(60, last ? t - last : 16); last = t; if (me.step) me.step(dt, t); if (me.tx != null && !still) { me.mx += (me.tx - me.mx) * .16; me.my += (me.ty - me.my) * .16; } if (!still) me.rot += dt * .00009; if (me.busy || me.dirty || t - (me.act || 0) < 4000 || t - (me.drew || 0) > 40) { me.draw(t); me.drew = t; } me.dirty = false; me.slow = (me.slow || 0) + ((dt > 40 ? 1 : 0) - (me.slow || 0)) * .03; if (me.slow > .8 && (me.low || 1) > .55) { me.low = (me.low || 1) * .8; me.slow = 0; me.fit(); } if (!still || me.dirty || me.busy) requestAnimationFrame(f); else me.run = false; }); };
  F.draw = function (t) {
    var gl = this.gl, G = this.G.u, P = this.P.u, W = this.cv.width, Hh = this.cv.height, d = this.dp, a = this.a, b = this.b || a, cell = Math.round((small ? 13 : 20) * d), band = (small ? 110 : 170) * d, tt = still ? 0 : t / 1000; if (!a || !a.pts) return; if (!b.pts) b = a;
    gl.viewport(0, 0, W, Hh); gl.disable(gl.BLEND); gl.useProgram(this.G.p); gl.bindBuffer(gl.ARRAY_BUFFER, this.quad); this.loc.forEach(function (l) { gl.disableVertexAttribArray(l); }); gl.enableVertexAttribArray(this.ga); gl.vertexAttribPointer(this.ga, 2, gl.FLOAT, false, 0, 0);
    gl.uniform2f(G.px, W, Hh); gl.uniform3fv(G.g0, this.g0); gl.uniform3fv(G.g1, this.g1); gl.uniform1f(G.yb, this.yb * d); gl.uniform1f(G.cell, cell); gl.uniform1f(G.band, band); gl.uniform1f(G.t, tt); gl.uniform1f(G.dp, d); gl.uniform1i(G.im, 1); gl.uniform1f(G.ph, this.im ? this.ph : 0); gl.uniform1f(G.vd, this.vd || 0);
    if (this.im) { var ar = W / Hh, ia = (this.im.naturalWidth || this.im.videoWidth) / (this.im.naturalHeight || this.im.videoHeight), z = 1.03, c = ar > ia ? [1 / z, ia / ar / z] : [ar / ia / z, 1 / z]; gl.uniform2f(G.cv, c[0], c[1]); gl.uniform2f(G.fc, Math.min(1 - c[0] / 2, Math.max(c[0] / 2, this.pf[0])), Math.min(1 - c[1] / 2, Math.max(c[1] / 2, this.pf[1]))); } gl.drawArrays(gl.TRIANGLES, 0, 3);
    gl.enable(gl.BLEND); gl.blendFunc(gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA); gl.useProgram(this.P.p); if (this.ga !== this.loc[0]) gl.disableVertexAttribArray(this.ga); var bs = [this.buf(a.pts), this.buf(b.pts), this.R]; this.loc.forEach(function (l, i) { gl.bindBuffer(gl.ARRAY_BUFFER, bs[i]); gl.enableVertexAttribArray(l); gl.vertexAttribPointer(l, 4, gl.FLOAT, false, 0, 0); });
    gl.uniform2f(P.px, W, Hh); gl.uniform2f(P.mp, this.mx < -900 ? W / 2 : this.mx, this.my < -900 ? Hh / 2 : this.my); gl.uniform1f(P.mr, this.mx < -900 || still ? 0 : 120 * d); gl.uniform3fv(P.pa, this.place(a)); gl.uniform3fv(P.pb, this.place(b)); gl.uniform4f(P.sty, a.ink.m, b.ink.m, a.pts.spin || 0, b.pts.spin || 0); gl.uniform1f(P.k, this.k); gl.uniform1f(P.dp, d); gl.uniform1f(P.t, tt); gl.uniform1f(P.rot, this.rot);
    gl.uniform1f(P.sa, this.size(a)); gl.uniform1f(P.sb, this.size(b)); gl.uniform3fv(P.ca, this.c0 || a.C); gl.uniform3fv(P.cb, this.c1 || b.C); gl.uniform3fv(P.aa, this.a0 || a.A); gl.uniform3fv(P.ab, this.a1 || b.A); gl.uniform1f(P.yb, this.yb * d); gl.uniform1f(P.cell, cell); gl.uniform1f(P.band, band); gl.uniform1i(P.atl, 0); gl.uniform1f(P.al, this.al == null ? (small ? .8 : .92) : this.al); gl.drawArrays(gl.POINTS, 0, N);
  };
  function scene(door, name, p, pp, extra) { var i = INK[door]; return { door: door, name: name, ink: i, C: hex(i.c), A: hex(i.a), g: hex(i.g), p: p, pp: pp, extra: extra, pts: null }; }
  function load(s) { if (small && s.name === 'megastructure') s.name = 'mural'; return s.wait || (s.wait = arrange(s.name, s.extra).then(function (a) { s.pts = a; if (s.ink.m === 0 && !a.rows) s.ink = { m: 1, s: 2.2 }; return s; })); }

  /* ---------------------------------------------------------------- the bar takes its colour from what is under it */
  (function () {
    var box = $('#nt-board'), btn = $('.nt-menu'), shut = $('.nt-close'); if (!box || !btn) return;
    function set(on) { box.hidden = !on; btn.setAttribute('aria-expanded', on ? 'true' : 'false'); root.classList.toggle('nt-open', on); if (on) shut.focus({ preventScroll: true }); else btn.focus({ preventScroll: true }); }
    btn.addEventListener('click', function () { set(box.hidden); }); shut.addEventListener('click', function () { set(false); });
    addEventListener('keydown', function (e) { if (box.hidden) return; if (e.key === 'Escape') set(false); if (e.key === 'Tab') { var l = $$('button, a', box), i = l.indexOf(document.activeElement); if (e.shiftKey && i <= 0) { e.preventDefault(); l[l.length - 1].focus(); } else if (!e.shiftKey && i === l.length - 1) { e.preventDefault(); l[0].focus(); } } });
    box.addEventListener('click', function (e) { if (e.target.closest('a')) { box.hidden = true; root.classList.remove('nt-open'); btn.setAttribute('aria-expanded', 'false'); } });
    var cur = $('.nt-row [aria-current]'); if (cur && cur.offsetLeft + cur.offsetWidth > innerWidth - 20) cur.parentNode.scrollLeft = cur.offsetLeft - 20;
    if ($('.nt-home')) return; var y0 = 0; addEventListener('scroll', function () { var y = scrollY; root.classList.toggle('nt-moved', y > innerHeight * .6 && (y < y0 || root.classList.contains('nt-moved'))); if (y > y0 + 6) root.classList.remove('nt-moved'); y0 = y; }, { passive: true });
  })();
  /* how far down the page: a ruler on the right edge */
  function ruler(marks) { var r = el('div', 'nt-rule'); r.setAttribute('aria-hidden', 'true'); var h = el('i'); r.append(h); document.body.append(r); function go() { var m = document.documentElement.scrollHeight - innerHeight; h.style.transform = 'translateY(' + (m > 0 ? Math.min(1, scrollY / m) : 0) * (innerHeight - 3) + 'px)'; } addEventListener('scroll', go, { passive: true }); addEventListener('resize', go); go(); return r; }
  function leave(n) { try { sessionStorage.setItem('nt-pts', n); } catch (e) {} }
  function came() { try { var n = sessionStorage.getItem('nt-pts') || ''; return /^@(marx|globe|rays|sun|emblem)$|^[a-z-]+$/.test(n) ? n : ''; } catch (e) { return ''; } }
  function shown(e) { var io = new IntersectionObserver(function (l) { l.forEach(function (x) { if (x.isIntersecting) { $$('h1, h2', x.target).forEach(function (h) { h.classList.add('in'); }); io.unobserve(x.target); } }); }, { rootMargin: '0px 0px -12% 0px' }); e.forEach(function (x) { io.observe(x.parentNode); }); }

  /* ---------------------------------------------------------------- home */
  /* the question on the front page goes along after a #, which a browser never sends to a server */
  function asker(q) {
    var i = $('input', q), L = ['why do I hate my job?', 'will AI take my job?', 'why am I always broke?', 'what is freedom?', 'why can’t I afford a house?'], n = 0;
    q.addEventListener('submit', function (e) { e.preventDefault(); location.href = '/librarian/#ask=' + encodeURIComponent((i.value.trim() || L[n].charAt(0).toUpperCase() + L[n].slice(1)).slice(0, 400)); });
    if (!matchMedia('(prefers-reduced-motion: reduce)').matches) setInterval(function () { if (!document.hidden && !i.value && document.activeElement !== i) { n = (n + 1) % L.length; i.placeholder = (q.classList.contains('nt-big') ? '' : 'Ask Pluribus: ') + L[n]; } }, 3600);
  }
  function home(H) {
    $$('[data-ask]', H).forEach(asker);
    var box = $('.nt-pic', H), cv = $('canvas', box), els = $$('.nt-scene', H), shell = $('.nt-shell'), f = new Field(cv);
    var S = [scene('open', 'red-corridor', [.5, .5, 1.2, 1.4], [.5, .5, 1]), scene('read', '@marx', [.735, .46, .9], [.5, .33, .52]), scene('ask', '@sun', [.7, .5, 1], [.5, .31, .6]), scene('act', 'self-made', [.75, .5, 1.02], [.54, .33, .56])];
    els.forEach(function (e, i) { e.dataset.door = S[i].door; }); shown($$('h1, h2', H)); ruler(); leave('@marx');
    if (!f.gl) { var plain = function () { var d = 'open'; els.forEach(function (e, i) { if (e.getBoundingClientRect().top < 34) d = S[i].door; }); shell.dataset.on = root.dataset.on = d; }; plain(); addEventListener('scroll', plain, { passive: true }); return; }
    /* past the last picture the bar goes black with the wall of cards */
    var W = $('.nt-wall'); function over() { var o = W && W.getBoundingClientRect().top < 120; if (o && shell.dataset.on !== 'cards') shell.dataset.on = root.dataset.on = 'cards'; return o; } addEventListener('scroll', over, { passive: true });
    var pos = 0, cur = -1;
    function where() { var h = f.h || innerHeight, top = box.getBoundingClientRect().top, i = 0; for (var j = 0; j < els.length; j++) if (els[j].getBoundingClientRect().top - top < h) i = j; var y = els[i].getBoundingClientRect().top - top; return { i: i, y: y, h: h }; }   // the lowest section on the screen, and where it starts
    function tell(now) {
      var w = where(), i = Math.max(1, w.i), p = w.i === 0 ? 0 : Math.max(0, Math.min(1, 1 - w.y / w.h)); pos += (i - 1 + p - pos) * (now || still ? 1 : .16); var want = i - 1 + p, a = Math.min(S.length - 2, Math.floor(pos + 1e-6)), k = pos - a;
      f.a = S[a]; f.b = S[a + 1]; f.k = still ? Math.round(k) : Math.max(0, Math.min(1, (k - .08) / .84)); f.yb = w.i === 0 ? 1e6 : w.y; f.g0 = S[i - 1].g; f.g1 = S[i].g; f.c0 = S[i - 1].C; f.c1 = S[i].C; f.a0 = S[i - 1].A; f.a1 = S[i].A; f.ph = i === 1 ? 1 - Math.max(0, Math.min(1, (p - .02) / .5)) : 0; f.busy = Math.abs(want - pos) > .001;
      [a - 1, a, a + 1, a + 2].forEach(function (n) { if (S[n]) load(S[n]).then(function () { f.dirty = true; }).catch(function () {}); }); if (!f.b.pts) f.k = 0;
      root.classList.toggle('nt-away', scrollY > 60); if (over()) return; var u = w.i === 0 || w.y > 34 ? S[Math.max(0, w.i - 1)] : S[w.i]; if (w.i === 0) u = S[0]; if (u.door !== shell.dataset.on) shell.dataset.on = root.dataset.on = u.door;
    }
    f.step = function (dt) { tell(); roll(dt); }; addEventListener('scroll', function () { f.wake(); }, { passive: true });
    var roll = film(f, H, cv);
    image(src('red-corridor')).then(function (im) { f.photo(im, [.5, .62]); return load(S[0]); }).then(function () { tell(true); box.classList.add('on'); f.wake(); }).catch(function () {}); window.TIAField = f;
  }
  /* the film without its words, silent, in the place of the first photograph. It starts from the same picture. Not with reduced motion, data saving or a slow line; it rests while it is out of sight */
  function film(f, H, cv) {
    var b = $('[data-hold]', H), slow = /2g|3g/.test(navigator.connection && navigator.connection.effectiveType || ''), v, ready = false, seen = -1, busy = false, off = false; try { off = localStorage.getItem('tia-film') === 'off'; } catch (e) {}
    if (still || lean || slow || !b) return function () {};
    /* phones don't all say how good their connection is, so go by how fast this page itself came down: under about 250 KB a second, leave the film until somebody presses Play */
    function crawl() { try { var n = 0, t = 0; performance.getEntriesByType('resource').forEach(function (r) { var z = r.encodedBodySize, d = r.responseEnd - r.responseStart; if (r.transferSize > 2e4 && z > 2e4 && d > 30) { n += z; t += d; } }); return t > 300 && n / t < 250; } catch (e) { return false; } }
    function label() { b.textContent = off ? 'Play' : 'Pause'; b.setAttribute('aria-label', off ? 'Play the film behind the title' : 'Pause the film behind the title'); }
    function run() { if (!v) return; if (off || busy || document.hidden || scrollY > innerHeight * 1.3) v.pause(); else { var p = v.play(); if (p) p.catch(function () {}); } }
    function get() { if (v) return; v = el('video'); v.muted = true; v.defaultMuted = true; v.loop = true; v.playsInline = true; v.setAttribute('playsinline', ''); v.preload = 'auto'; fetch('/assets/film/loop-' + (innerWidth < innerHeight ? 'tall' : 'wide') + '.mp4').then(function (r) { if (!r.ok) throw 0; return r.blob(); }).then(function (x) { v.src = URL.createObjectURL(x); run(); }).catch(function () { b.hidden = true; }); v.addEventListener('playing', function () { ready = true; f.wake(); }); }
    b.hidden = false; label(); b.addEventListener('click', function () { off = !off; try { localStorage.setItem('tia-film', off ? 'off' : 'on'); } catch (e) {} label(); if (!off) get(); run(); });
    function first() { if (crawl()) { off = true; label(); } else get(); } if (!off) { if (document.readyState === 'complete') setTimeout(first, 300); else addEventListener('load', function () { setTimeout(first, 300); }); }
    addEventListener('scroll', run, { passive: true }); document.addEventListener('visibilitychange', run); document.addEventListener('tia-film', function (e) { busy = e.detail; run(); });
    return function (dt) { if (ready && f.pt && f.pf && v.readyState > 1 && v.currentTime !== seen && f.ph > 0) { seen = v.currentTime; f.vd = Math.min(1, (f.vd || 0) + (dt || 16) / 700); f.frame(v); } var q = f.vd || 0; f.al = (small ? .8 : .92) * (1 - q * f.ph); };
  }

  /* ---------------------------------------------------------------- one picture that can become another: section pages, writers, headings */
  function solo(box, door, name, p, pp, extra, night) {
    var f = new Field($('canvas', box)); if (!f.gl) return null; var i0 = INK[door], s = scene(door, name, p, pp, extra), t0 = 0, dur = 1100, next = null, tok = 0; f.g0 = s.g; f.g1 = hex(night || i0.g); f.a = f.b = s; f.k = 1;
    f.step = function (dt, t) { f.yb = night ? f.h - 46 : 1e6; if (t0) { var q = Math.min(1, (t - t0) / dur); f.k = q; f.busy = q < 1; if (q >= 1) { t0 = 0; f.a = f.b; f.k = 0; } } };
    function to(n, ex, quick) { var my = ++tok, z = scene(door, n, p, pp, ex); return load(z).then(function () { if (my !== tok) return; if (f.a === f.b || t0 || true) { if (t0 && f.k > .5) f.a = f.b; f.b = z; } f.k = 0; t0 = still || quick ? performance.now() - dur : performance.now(); f.busy = true; box.classList.add('on'); if (n.charAt(0) !== '@' || n !== '@face') leave(n); f.wake(); }).catch(function () {}); }
    var from = came(), first = from && from !== name && !still ? load(f.a = f.b = scene(door, from, p, pp)) : Promise.resolve(); first.catch(function () {}).then(function () { if (f.a.name !== name && f.a.pts) { box.classList.add('on'); f.wake(); return to(name, extra); } f.a = s; return load(s).then(function () { f.b = s; box.classList.add('on'); if (name !== '@face') leave(name); f.wake(); }); }).catch(function () {}); window.TIAField = f; return { to: to, f: f };
  }
  var DOOR = document.body.dataset.door || 'open', MAIN = { talk: 'orbit-sphere', read: '@marx', map: '@globe', analyse: '@rays', build: 'mural', act: 'self-made', about: '@emblem', open: 'red-corridor' }, NIGHT = { open: '#070102', talk: '#05090c', read: '#0b0806', map: '#040607', analyse: '#0b0524', build: '#0c0502', act: '#0a0102', about: '#0a0a0a' };
  var AT = [.77, .55, .84], ATP = [.5, .32, .4];
  function hub(H) {
    var box = $('.nt-pic', H), shell = $('.nt-shell'); shell.dataset.on = root.dataset.on = DOOR; shown($$('.nt-foot h1', H)); ruler(); if (!$('canvas', box)) box.append(el('canvas'), el('i')); box.classList.remove('nt-still');
    var one = H.classList.contains('nt-one'), words = H.dataset.words, sc;
    if (one && words) sc = solo(box, 'read', '@face', AT, ATP, H.dataset.face + '|' + words); else if (one && H.dataset.face) { var nm = $('.nt-foot h1', H).textContent.normalize('NFD').replace(/[^ -~]/g, '') + ' '; while (nm.length < 9000) nm += nm; sc = solo(box, 'read', '@face', AT, ATP, H.dataset.face + '|=' + nm); if (!sc) box.classList.add('nt-still'); } else sc = solo(box, DOOR, MAIN[DOOR], AT, ATP);
    if (sc && !small) { var wait = 0; $$('.nt-list a[data-pic]', H).forEach(function (a) { function go() { clearTimeout(wait); wait = setTimeout(function () { sc.to(pageOf(a.getAttribute('href')) || a.dataset.pic); }, 70); } a.addEventListener('pointerenter', function (e) { if (e.pointerType === 'mouse') go(); }); a.addEventListener('focus', go); });
      $$('.nt-names a[data-words]', H).forEach(function (a) { function go() { clearTimeout(wait); wait = setTimeout(function () { sc.to('@face', a.dataset.face + '|' + a.dataset.words); }, 90); } a.addEventListener('pointerenter', function (e) { if (e.pointerType === 'mouse') go(); }); a.addEventListener('focus', go); }); }
    var q = $('#ntq', H); if (q) q.addEventListener('input', function () { var v = q.value.trim().toLowerCase(), n = 0; $$('[data-g]', H).forEach(function (g) { var k = 0; $$('li', g).forEach(function (l) { var ok = !v || l.dataset.s.indexOf(v) >= 0 || $('h2', g).textContent.toLowerCase().indexOf(v) >= 0; l.hidden = !ok; if (ok) k++; }); g.hidden = !k; n += k; }); $('.nt-none', H).hidden = n > 0; });
  }
  function cards() { $('.nt-shell').dataset.on = root.dataset.on = 'cards'; ruler(); }   // assets/cards.js draws them
  function hero() {
    var shell = $('.nt-shell'), n = shell && shell.dataset.pic || 'red-corridor', h = $$('.s-tb, .dk-hero, .rd-top, .au-hero, .cy-hero').filter(function (x) { return x.offsetParent && x.offsetWidth > 200; })[0]; if (!h) { var t = $$('main h1').filter(function (x) { return x.offsetWidth; })[0]; h = t && t.parentNode; if (!h || h.offsetWidth < 300) return; }
    shell.dataset.on = root.dataset.on = DOOR; h.classList.add('nt-has'); shown($$('h1', h)); ruler(); var box = el('div', 'nt-pic'); box.append(el('canvas'), el('i')); h.prepend(box); var P = location.pathname;
    n = /^\/archive\/marx\//.test(P) ? '@marx' : pageOf(P) || MAIN[DOOR] || n;
    var w = $('.rd-top') && P.split('/')[2]; if (h.classList.contains('rd-top') && document.body.dataset.words) solo(box, 'read', '@face', [.8, .56, .86], ATP, '/assets/hexl/' + w + '.webp|' + w, h.classList.contains('rd-top') ? INK.read.g : NIGHT[DOOR]); else solo(box, DOOR === 'open' ? 'open' : DOOR, n, [.79, .57, .86, .5], ATP, '', h.classList.contains('rd-top') ? INK.read.g : NIGHT[DOOR]);
  }
  try { var H1 = $('.nt-home'), K = $('.nt-hub'), C = $('.cd-index'); if (H1) home(H1); else if (C) cards(C); else if (K) hub(K); else if ($('.mf')) ruler(); else hero(); } catch (e) { if (window.console) console.warn('One:', e); }
})();

/* The default look, moving. Two ideas from film editing: a slow graded picture with sharp ones landing on it in time, and a cut
   that takes the old picture apart (torn lines, outline, blocks, dots) and builds the next from the pieces.
   The panels on the home page are links, the ruler is the menu, and on every other page the heading's picture is cut in from the last one's. */
(function () {
  'use strict';
  var root = document.documentElement; if (!root.hasAttribute('data-sig')) return;
  var still = matchMedia('(prefers-reduced-motion: reduce)').matches, small = matchMedia('(max-width: 760px)').matches, lean = navigator.connection && navigator.connection.saveData;
  function $(s, r) { return (r || document).querySelector(s); }
  function $$(s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); }
  function el(t, c, x) { var e = document.createElement(t); if (c) e.className = c; if (x != null) e.textContent = x; return e; }
  var pics = {}; function pic(src) { return pics[src] || (pics[src] = new Promise(function (ok, no) { var i = new Image(); i.decoding = 'async'; i.onload = function () { ok(i); }; i.onerror = function () { delete pics[src]; no(new Error(src)); }; i.src = src; })); }

  /* ---------------------------------------------------------------- the cut */
  var VS = 'attribute vec2 a;varying vec2 v;void main(){v=vec2(a.x*.5+.5,.5-a.y*.5);gl_Position=vec4(a,0.,1.);}';
  var FS = 'precision highp float;varying vec2 v;uniform sampler2D A,B;uniform vec2 px,ca,cb,fa,fb;uniform float p,za,zb,sd,dp;uniform vec3 ta,tb;' +
    'float h(vec2 q){return fract(sin(dot(q,vec2(12.9898,78.233))+sd)*43758.5453);}' +
    'vec2 fit(vec2 u,vec2 c,vec2 f,float z){return clamp((u-.5)*c/z+f+(vec2(.5)-f)*0.,.001,.999);}' +
    'vec3 gr(vec3 c,vec3 t){float l=dot(c,vec3(.3,.59,.11)),r=clamp((c.r-max(c.g,c.b)*1.12)*1.7,0.,1.);l=smoothstep(.02,.96,l);vec3 k=t*(l*1.05)+vec3(.55,.72,.7)*pow(l,4.)*.35;return mix(k,vec3(1.,.14,.15)*(.18+l*1.25),r*.92)*.86;}' +
    'vec3 sa(vec2 u){return gr(texture2D(A,fit(u,ca,fa,za)).rgb,ta);}vec3 sb(vec2 u){return gr(texture2D(B,fit(u,cb,fb,zb)).rgb,tb);}' +
    'float lu(vec3 c){return dot(c,vec3(.33));}' +
    'void main(){vec2 g=v*px;vec3 o;if(p>=1.){o=sb(v);}else if(p<=0.){o=sa(v);}else{' +
    'if(p<.26){float k=p/.26;float row=floor(g.y/(5.*dp));float j=(h(vec2(row,floor(p*40.)))-.5)*step(1.-k*.75,h(vec2(row,3.)));o=sa(v+vec2(j*.16*k,0.));o=mix(o,vec3(1.,.16,.16)*lu(o)*1.7,k*.5*step(.6,h(vec2(row,9.))));}' +
    'else if(p<.5){float k=(p-.26)/.24;vec2 e=vec2(1.6*dp)/px;float d=abs(lu(sa(v+vec2(e.x,0.)))-lu(sa(v-vec2(e.x,0.))))+abs(lu(sa(v+vec2(0.,e.y)))-lu(sa(v-vec2(0.,e.y))));o=mix(ta*1.5,vec3(1.,.2,.18),step(.93,h(floor(g/(90.*dp)))))*smoothstep(.06,.34,d)*(1.-k*.75);}' +
    'else{float k=(p-.5)/.5;vec2 bl=vec2(84.,30.)*dp;vec2 id=floor(g/bl);float on=step(h(id),k*1.5);vec2 cell=vec2(7.*dp);vec2 q=(floor(g/cell)+.5)*cell;vec3 m=sb(q/px);float dt=smoothstep(.5,.36,length(fract(g/cell)-.5)/(.35+lu(m)*1.3+k*.6));vec3 dotty=m*dt*1.25;vec3 blk=sb((id+.5)*bl/px);' +
    'o=mix(dotty,blk,step(.8,h(id+7.))*(1.-k));o=mix(o,sb(v),smoothstep(.55,1.,k));o*=on;}}' +
    'o*=1.+(h(g+fract(p))-.5)*.10;gl_FragColor=vec4(o,1.);}';
  /* what the shadows are pushed towards, by section */
  var TINT = { read: [0.10, 0.62, 0.60], map: [0.62, 0.30, 0.20], analyse: [0.16, 0.42, 0.86], build: [0.16, 0.66, 0.44], act: [0.60, 0.20, 0.46], about: [0.10, 0.62, 0.60], none: [0.10, 0.62, 0.60] };
  function Cut(cv, o) {
    this.cv = cv; this.o = o || {}; this.a = this.b = null; this.p = 1; this.on = true; var gl = this.gl = cv.getContext('webgl', { alpha: false, antialias: false, powerPreference: 'low-power' }); if (!gl) return;
    var pr = gl.createProgram(); [[gl.VERTEX_SHADER, VS], [gl.FRAGMENT_SHADER, FS]].forEach(function (s) { var h = gl.createShader(s[0]); gl.shaderSource(h, s[1]); gl.compileShader(h); if (!gl.getShaderParameter(h, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(h)); gl.attachShader(pr, h); }); gl.linkProgram(pr); gl.useProgram(pr);
    var b = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, b); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW); gl.enableVertexAttribArray(0); gl.bindAttribLocation(pr, 0, 'a'); var l = gl.getAttribLocation(pr, 'a'); gl.enableVertexAttribArray(l); gl.vertexAttribPointer(l, 2, gl.FLOAT, false, 0, 0);
    var u = this.u = {}; ['A', 'B', 'px', 'ca', 'cb', 'fa', 'fb', 'p', 'za', 'zb', 'sd', 'dp', 'ta', 'tb'].forEach(function (n) { u[n] = gl.getUniformLocation(pr, n); }); gl.uniform1i(u.A, 0); gl.uniform1i(u.B, 1);
    var me = this; new ResizeObserver(function () { me.fit(); me.draw(); }).observe(cv); new IntersectionObserver(function (e) { me.on = e[0].isIntersecting; me.wake(); }).observe(cv); document.addEventListener('visibilitychange', function () { me.wake(); }); this.fit();
  }
  var C = Cut.prototype;
  C.fit = function () { if (!this.gl) return; var d = Math.min(small ? 1.5 : 1.25, devicePixelRatio || 1), r = this.cv.getBoundingClientRect(); this.dp = d; this.cv.width = Math.max(2, Math.round(r.width * d)); this.cv.height = Math.max(2, Math.round(r.height * d)); this.gl.viewport(0, 0, this.cv.width, this.cv.height); };
  C.tex = function (im) { if (im._t) return im._t; var gl = this.gl, t = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, t); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGB, gl.RGB, gl.UNSIGNED_BYTE, im); [[gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE], [gl.TEXTURE_MIN_FILTER, gl.LINEAR], [gl.TEXTURE_MAG_FILTER, gl.LINEAR]].forEach(function (x) { gl.texParameteri(gl.TEXTURE_2D, x[0], x[1]); }); return (im._t = t); };
  /* cut to a picture. tint: a section. focus: which part to keep when it is cropped */
  C.to = function (im, tint, dur, focus) { var n = { im: im, t: TINT[tint] || TINT.none, f: focus || [0.5, 0.5], z0: performance.now(), dir: Math.random() < 0.5 ? 1 : -1 }; this.a = this.b || n; this.b = n; this.s = Math.random() * 90; this.t0 = performance.now(); this.d = still || !this.a || this.a === n ? 0 : dur || 420; this.p = this.d ? 0 : 1; this.wake(); if (still) this.draw(); };
  C.cover = function (n) { var W = this.cv.width / this.cv.height, w = n.im.naturalWidth / n.im.naturalHeight; return W > w ? [1, w / W] : [W / w, 1]; };
  C.wake = function () { if (this.run || !this.gl || !this.on || document.hidden || !this.b) return; this.run = true; var me = this; requestAnimationFrame(function f(t) { if (!me.on || document.hidden) { me.run = false; return; } if (me.p < 1) me.p = Math.min(1, (t - me.t0) / me.d); if (me.p < 1 || t - (me.last || 0) > 32) { me.draw(t); me.last = t; } if (me.p < 1 || (!still && !me.held)) requestAnimationFrame(f); else me.run = false; }); };
  C.draw = function (t) {
    var gl = this.gl; if (!gl || !this.b) return; t = t || performance.now(); var u = this.u, a = this.a || this.b, b = this.b, me = this;
    function zoom(n) { return still ? 1.04 : 1.04 + Math.min(0.16, (t - n.z0) / 1000 * (me.o.push || 0.012)); }
    function focus(n) { var c = me.cover(n), m = [c[0] / zoom(n) / 2, c[1] / zoom(n) / 2]; return [Math.min(1 - m[0], Math.max(m[0], n.f[0])), Math.min(1 - m[1], Math.max(m[1], n.f[1]))]; }
    gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, this.tex(a.im)); gl.activeTexture(gl.TEXTURE1); gl.bindTexture(gl.TEXTURE_2D, this.tex(b.im));
    gl.uniform2f(u.px, this.cv.width, this.cv.height); gl.uniform2fv(u.ca, this.cover(a)); gl.uniform2fv(u.cb, this.cover(b)); gl.uniform2fv(u.fa, focus(a)); gl.uniform2fv(u.fb, focus(b)); gl.uniform1f(u.za, zoom(a)); gl.uniform1f(u.zb, zoom(b)); gl.uniform1f(u.p, this.p); gl.uniform1f(u.sd, this.s || 1); gl.uniform1f(u.dp, this.dp); gl.uniform3fv(u.ta, a.t); gl.uniform3fv(u.tb, b.t); gl.drawArrays(gl.TRIANGLES, 0, 3);
  };

  /* ---------------------------------------------------------------- the bar, the ruler, the index */
  (function () {
    var head = $('.sg-head'), box = $('#sg-index'), btn = $('.sg-menu'), rule = $('.sg-rule i'); if (!head) return;
    function set(on) { box.hidden = !on; btn.setAttribute('aria-expanded', on ? 'true' : 'false'); $('span', btn).textContent = on ? 'Close' : 'Menu'; root.classList.toggle('sg-open', on); if (on) { var f = $('a', box); if (f) f.focus({ preventScroll: true }); } }
    btn.addEventListener('click', function () { set(box.hidden); });
    addEventListener('keydown', function (e) { if (box.hidden) return; if (e.key === 'Escape') { set(false); btn.focus(); } if (e.key === 'Tab') { var l = [btn].concat($$('a', box)), i = l.indexOf(document.activeElement); if (e.shiftKey && i <= 0) { e.preventDefault(); l[l.length - 1].focus(); } else if (!e.shiftKey && i === l.length - 1) { e.preventDefault(); btn.focus(); } } });
    box.addEventListener('click', function (e) { if (e.target.closest('a')) set(false); });
    var cur = $('.sg-row [aria-current]'); if (cur && cur.offsetLeft + cur.offsetWidth > innerWidth) cur.parentNode.scrollLeft = cur.offsetLeft - 20;
    if (!$('.sg-home')) { var on = function () { var m = document.documentElement.scrollHeight - innerHeight; rule.style.transform = 'scaleX(' + (m > 0 ? Math.min(1, scrollY / m) : 0) + ')'; }; addEventListener('scroll', on, { passive: true }); on(); }
  })();
  function leave(src, tint) { try { sessionStorage.setItem('sg-from', JSON.stringify([src, tint])); } catch (e) {} }
  function came() { try { return JSON.parse(sessionStorage.getItem('sg-from') || 'null'); } catch (e) { return null; } }

  /* ---------------------------------------------------------------- the home page */
  function home(H) {
    var R = JSON.parse(H.getAttribute('data-reel')), S = small ? '-s' : '', cut = new Cut($('.sg-gl', H)), box = $('.sg-panels', H), doors = $$('.sg-doors li', H), pause = $('.sg-pause', H), title = $('.sg-title', H), at = 0, timer = 0, held = false, over = false, first = true;
    var src = function (n) { return '/assets/cut/' + n + S + '.webp'; }, ids = R.doors.map(function (d) { return d.id; });
    /* the running order: every door once with its two panels, then the round pictures, each in the middle, over the doors' backgrounds again */
    var run = []; R.doors.forEach(function (d) { run.push({ k: d.id, p: d.pair.map(function (x, i) { return { s: d.id + '-' + i, w: x[0], u: x[1], c: 'p' + i }; }) }); });
    R.rings.forEach(function (r, i) { run.push({ k: r[2], ring: 1, p: [{ s: 'ring-' + i, w: r[0], u: r[1], c: 'mid' + (i % 2 ? ' big' : '') }] }); });
    var FOCUS = { read: [0.5, 0.45], map: [0.5, 0.4], analyse: [0.35, 0.45], build: [0.5, 0.5], act: [0.5, 0.4] };
    function panels(step) { box.replaceChildren.apply(box, step.p.map(function (p) { var a = el('a', 'sg-p ' + p.c), im = el('img'); im.src = src(p.s); im.alt = ''; im.width = 900; im.height = 506; a.href = p.u; a.append(im, el('span', '', p.w)); return a; })); box.className = 'sg-panels' + (step.ring ? ' ring' : ''); }
    function mark(k, ms) { doors.forEach(function (d) { d.classList.toggle('on', d.dataset.k === k); d.style.setProperty('--ms', ms + 'ms'); }); }
    function preload(i) { var s = run[i % run.length]; pic(src('bg-' + s.k)); s.p.forEach(function (p) { pic(src(p.s)); }); }
    function show(i, quick) {
      clearTimeout(timer); at = i % run.length; var s = run[at], beat = first ? 1000 : 1700;   // the picture, then on the next beat the panels, then the next picture
      pic(src('bg-' + s.k)).then(function (im) {
        if (run[at] !== s) return; if (!s.ring) box.replaceChildren(); cut.to(im, s.k, 420, FOCUS[s.k]); leave(src('bg-' + s.k), s.k); mark(s.k, beat * (s.ring ? 1.6 : 2.4));
        preload(at + 1); timer = setTimeout(function () { panels(s); if (quick || held || over || still) return; timer = setTimeout(next, beat * (s.ring ? 1.1 : 1.4)); }, s.ring ? 120 : quick ? 220 : beat);
      }, function () { timer = setTimeout(next, 800); });
    }
    function next() { if (document.hidden || !cut.on) { timer = setTimeout(next, 700); return; } if (at === run.length - 1) first = false; show(at + 1); }
    function go() { if (!held && !over && !still) { clearTimeout(timer); timer = setTimeout(next, 1100); } }
    function hold(on) { held = on; cut.held = on; H.classList.toggle('held', on); pause.setAttribute('aria-pressed', on ? 'true' : 'false'); $('span', pause).textContent = on ? 'Play' : 'Pause'; if (on) clearTimeout(timer); else { cut.wake(); go(); } }
    pause.onclick = function () { hold(!held); };
    box.addEventListener('pointerover', function () { over = true; clearTimeout(timer); }); box.addEventListener('pointerleave', function () { over = false; go(); }); box.addEventListener('focusin', function () { over = true; clearTimeout(timer); }); box.addEventListener('focusout', function () { over = false; go(); });
    doors.forEach(function (d, i) { function pick() { if (over && at === i) return; over = true; show(ids.indexOf(d.dataset.k), true); } d.addEventListener('pointerenter', function (e) { if (e.pointerType === 'mouse') pick(); }); $('a', d).addEventListener('focus', pick); d.addEventListener('pointerleave', function (e) { if (e.pointerType === 'mouse') { over = false; go(); } }); $('a', d).addEventListener('blur', function () { over = false; go(); }); });
    if (still || lean) pause.hidden = true; if (lean) { held = true; }
    show(0, still); window.TIACut = { show: show, cut: cut, run: run, hold: hold };
  }

  /* ---------------------------------------------------------------- every other page: its picture, cut in from the last page's */
  function hero() {
    var head = $('.sg-head'), k = head && head.dataset.pic, door = head && head.dataset.door || 'none'; if (/^\/archive\/galaxy\//.test(location.pathname)) return;
    var h = $$('.s-tb, .dk-hero, .rd-top, .au-hero, .cy-hero').filter(function (x) { return x.offsetParent && x.offsetWidth > 200; })[0]; if (!h) { var t = $$('main h1').filter(function (x) { return x.offsetWidth; })[0]; h = t && t.parentNode; if (!h || h.offsetWidth < 300) return; h.classList.add('sg-plain'); }
    h.classList.add('sg-has'); var box = el('div', 'sg-hero'), cv = el('canvas'); box.append(cv, el('i')); h.prepend(box); var src = k ? '/assets/plates/' + k + '.webp' : '/assets/cut/bg-' + (TINT[door] && door !== 'none' && door !== 'about' ? door : 'read') + '-s.webp', from = came(), cut = new Cut(cv, { push: 0.006 });
    if (!cut.gl) { box.style.backgroundImage = 'url(' + src + ')'; return; }
    var old = from && from[0] !== src && !still ? pic(from[0]).catch(function () { return null; }) : Promise.resolve(null);
    Promise.all([pic(src), old]).then(function (r) { if (r[1]) { cut.to(r[1], from[1]); cut.to(r[0], door, 520, [0.5, 0.42]); } else cut.to(r[0], door, 0, [0.5, 0.42]); box.classList.add('on'); leave(src, door); }).catch(function () {});
  }
  /* ---------------------------------------------------------------- a list, and the screen beside it */
  function hub(H) {
    var door = H.dataset.door, V = $('.sg-view', H), S = $('.sg-screen', H), links = $$('.sg-list li a[data-p]', H), cut = new Cut($('canvas', V), { push: 0.005 }), base = H.dataset.bg || '/assets/cut/bg-' + door + '.webp', face = H.dataset.face, now = null, bg = '', wait = 0, people = H.classList.contains('sg-writers');
    function show(a, d) {
      if (!a || a === now || !V.offsetWidth) return; now = a; links.forEach(function (x) { x.classList.toggle('on', x === a); }); var want = a.dataset.bg || base;
      if (want !== bg) { bg = want; pic(want).then(function (im) { if (bg !== want) return; cut.to(im, door, d == null ? 360 : d, [0.5, 0.42]); leave(want, door); }).catch(function () {}); }
      screen(a.dataset.p); if (!a.dataset.p) return; if (people) { var c = el('p'); c.append(el('b', '', $('b', a).textContent), ' ' + a.dataset.l); S.append(c); }
    }
    function screen(src) { S.replaceChildren(); if (!src) return; var im = el('img', src === face ? 'face' : ''); im.alt = ''; im.src = src; S.append(im); }
    function soon(a) { clearTimeout(wait); wait = setTimeout(function () { show(a); }, 70); }
    links.forEach(function (a) { a.addEventListener('pointerenter', function (e) { if (e.pointerType === 'mouse') soon(a); }); a.addEventListener('focus', function () { soon(a); }); });
    var from = came(), first = links[0]; if (H.dataset.bg) { bg = base; (from && !still ? pic(from[0]).then(function (im) { cut.to(im, from[1]); }, function () {}) : Promise.resolve()).then(function () { return pic(base); }).then(function (im) { cut.to(im, door, 480, [0.5, 0.42]); leave(base, door); }).catch(function () {}); screen(face); var L = $('.sg-list', H); L.addEventListener('pointerleave', function () { clearTimeout(wait); now = null; links.forEach(function (x) { x.classList.remove('on'); }); screen(face); }); return; }
    if (people) first = links.filter(function (a) { return /\/marx\/$/.test(a.getAttribute('href')); })[0] || first; if (from && !still) pic(from[0]).then(function (im) { cut.to(im, from[1]); show(first, 520); }, function () { show(first, 0); }); else show(first, 0);
    links.slice(0, 7).forEach(function (a) { if (a.dataset.p) pic(a.dataset.p).catch(function () {}); });
    var q = $('#sgq', H); if (q) q.addEventListener('input', function () { var v = q.value.trim().toLowerCase(), n = 0; $$('[data-g]', H).forEach(function (g) { var k = 0; $$('li', g).forEach(function (l) { var ok = !v || l.dataset.s.indexOf(v) >= 0 || $('h2', g).textContent.toLowerCase().indexOf(v) >= 0; l.hidden = !ok; if (ok) k++; }); g.hidden = !k; n += k; }); $('.sg-none', H).hidden = n > 0; if (v && n) { var l = $('li:not([hidden]) a', H); if (l) soon(l); } });
  }
  try { var H = $('.sg-home'), K = $('.sg-hub'); if (H) home(H); else if (K) hub(K); else hero(); } catch (e) { if (window.console) console.warn('Cut:', e); }
})();

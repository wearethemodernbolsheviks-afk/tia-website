/* The Red corridor look, moving. One picture fills the screen in red and black; when the page asks for another, the old one is torn into lines,
   drawn as an outline, and the next is built from its blocks. On the home page scrolling asks; on section pages the list does; from page to page, the last picture is carried over. */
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
  var FS = 'precision highp float;varying vec2 v;uniform sampler2D A,B;uniform vec2 px,ca,cb,fa,fb;uniform float p,za,zb,sd,dp;uniform vec4 ta,tb;' +
    'float h(vec2 q){return fract(sin(dot(q,vec2(12.9898,78.233))+sd)*43758.5453);}' +
    'const vec3 RED=vec3(.95,.12,.14);' +
    /* t: black point, how far the lights go towards white, where the picture starts across the screen (0: it covers all of it), its aspect against the screen's */
    'vec2 fit(vec2 u,vec2 c,vec2 f,float z){return (u-.5)*c/z+f;}' +
    'vec3 gr(vec3 c,vec4 t){float l=max(dot(c,vec3(.3,.59,.11)),c.r*.72);l=smoothstep(t.x,.94,l);vec3 n=vec3(.027,.004,.008);return l<.62?mix(n,RED,l/.62):mix(RED,vec3(1.,.93,.9),(l-.62)/.38*t.y);}' +
    'vec3 at(sampler2D s,vec2 u,vec2 c,vec2 f,float z,vec4 t){if(t.z<=0.)return gr(texture2D(s,clamp(fit(u,c,f,z),.001,.999)).rgb,t);vec2 q=vec2((u.x-t.z)/(1.-t.z),u.y);float a=t.w*(1.-t.z);q=(q-.5)/z+.5;vec2 k=a>1.?vec2((q.x-1.)*a+1.,q.y):vec2(q.x,(q.y-.5)/a+f.y);float m=smoothstep(0.,.1,k.x)*step(k.x,1.)*step(0.,k.y)*step(k.y,1.);return mix(vec3(.027,.004,.008),gr(texture2D(s,clamp(k,.001,.999)).rgb,t),m);}' +
    'vec3 sa(vec2 u){return at(A,u,ca,fa,za,ta);}vec3 sb(vec2 u){return at(B,u,cb,fb,zb,tb);}' +
    'float lu(vec3 c){return dot(c,vec3(.33));}' +
    'void main(){vec2 g=v*px;vec3 o;if(p>=1.){o=sb(v);}else if(p<=0.){o=sa(v);}else{' +
    'if(p<.26){float k=p/.26;float row=floor(g.y/(5.*dp));float j=(h(vec2(row,floor(p*40.)))-.5)*step(1.-k*.75,h(vec2(row,3.)));o=sa(v+vec2(j*.16*k,0.));o=mix(o,RED*lu(o)*2.4,k*.5*step(.6,h(vec2(row,9.))));}' +
    'else if(p<.5){float k=(p-.26)/.24;vec2 e=vec2(1.6*dp)/px;float d=abs(lu(sa(v+vec2(e.x,0.)))-lu(sa(v-vec2(e.x,0.))))+abs(lu(sa(v+vec2(0.,e.y)))-lu(sa(v-vec2(0.,e.y))));o=mix(RED*1.05,vec3(1.,.93,.9),step(.93,h(floor(g/(90.*dp)))))*smoothstep(.06,.34,d)*(1.-k*.75);}' +
    'else{float k=(p-.5)/.5;vec2 bl=vec2(84.,30.)*dp;vec2 id=floor(g/bl);float on=step(h(id),k*1.5);vec2 cell=vec2(7.*dp);vec2 q=(floor(g/cell)+.5)*cell;vec3 m=sb(q/px);float dt=smoothstep(.5,.36,length(fract(g/cell)-.5)/(.35+lu(m)*1.3+k*.6));vec3 dotty=m*dt*1.25;vec3 blk=sb((id+.5)*bl/px);' +
    'o=mix(dotty,blk,step(.8,h(id+7.))*(1.-k));o=mix(o,sb(v),smoothstep(.55,1.,k));o*=on;}}' +
    'o*=1.+(h(g+fract(p))-.5)*.10;gl_FragColor=vec4(o,1.);}';
  /* each picture: its black point, how white its lights may go, where it starts across a wide screen (0: it fills it), which part to keep */
  var PIC = { 'marx-silhouette': [.2, 0, .4, .5, .5], 'red-corridor': [.03, 1, 0, .5, .62], 'lenin-moon': [.02, .8, .38, .5, .45], 'night-towers': [.015, 1, 0, .5, .3], 'megastructure': [.05, .55, 0, .6, .5], 'self-made': [.12, .5, .5, .5, .4], 'dusk-train': [.05, .8, 0, .5, .8],
    'window-neon': [.03, .7, 0, .5, .5], 'two-heads': [.06, .8, .46, .5, .4], 'imagined-meeting': [.05, .8, .4, .5, .45], 'eye-bomb': [.1, .6, 0, .5, .5], 'control-room': [.03, .8, .45, .5, .5], 'ship-sun': [.05, .12, 0, .5, .5], 'red-rider': [.02, 1, 0, .5, .5], 'window-earth': [.03, .8, .3, .5, .5], 'drone-sickle': [.03, 1, 0, .5, .5], 'orbit-sphere': [.04, .8, .42, .5, .5], 'dam': [.1, .5, 0, .5, .5] };
  function spec(n) { return PIC[n] || [.06, .6, 0, .5, .42]; }
  function src(n) { return '/assets/plates/' + n + '.webp'; }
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
  /* cut to a picture, by name. dur: how long the cut takes, 0 for none */
  C.to = function (im, name, dur) { var q = spec(name), n = { im: im, q: q, f: [q[3], q[4]], z0: performance.now() }; this.a = this.b || n; this.b = n; this.s = Math.random() * 90; this.t0 = performance.now(); this.d = still || this.a === n ? 0 : dur == null ? 420 : dur; this.p = this.d ? 0 : 1; this.wake(); if (still) this.draw(); };
  C.cover = function (n) { var W = this.cv.width / this.cv.height, w = n.im.naturalWidth / n.im.naturalHeight; return W > w ? [1, w / W] : [W / w, 1]; };
  C.wake = function () { if (this.run || !this.gl || !this.on || document.hidden || !this.b) return; this.run = true; var me = this; requestAnimationFrame(function f(t) { if (!me.on || document.hidden) { me.run = false; return; } if (me.p < 1) me.p = Math.min(1, (t - me.t0) / me.d); if (me.p < 1 || t - (me.last || 0) > 32) { me.draw(t); me.last = t; } if (me.p < 1 || (!still && !me.held)) requestAnimationFrame(f); else me.run = false; }); };
  C.draw = function (t) {
    var gl = this.gl; if (!gl || !this.b) return; t = t || performance.now(); var u = this.u, a = this.a || this.b, b = this.b, me = this;
    function tone(n) { return [n.q[0], n.q[1], small ? 0 : n.q[2], me.cv.width / me.cv.height / (n.im.naturalWidth / n.im.naturalHeight)]; }
    function zoom(n) { return still ? 1.04 : 1.04 + Math.min(0.16, (t - n.z0) / 1000 * (me.o.push || 0.012)); }
    function focus(n) { var c = me.cover(n), m = [c[0] / zoom(n) / 2, c[1] / zoom(n) / 2]; return [Math.min(1 - m[0], Math.max(m[0], n.f[0])), Math.min(1 - m[1], Math.max(m[1], n.f[1]))]; }
    gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, this.tex(a.im)); gl.activeTexture(gl.TEXTURE1); gl.bindTexture(gl.TEXTURE_2D, this.tex(b.im));
    gl.uniform2f(u.px, this.cv.width, this.cv.height); gl.uniform2fv(u.ca, this.cover(a)); gl.uniform2fv(u.cb, this.cover(b)); gl.uniform2fv(u.fa, focus(a)); gl.uniform2fv(u.fb, focus(b)); gl.uniform1f(u.za, zoom(a)); gl.uniform1f(u.zb, zoom(b)); gl.uniform1f(u.p, this.p); gl.uniform1f(u.sd, this.s || 1); gl.uniform1f(u.dp, this.dp); gl.uniform4fv(u.ta, tone(a)); gl.uniform4fv(u.tb, tone(b)); gl.drawArrays(gl.TRIANGLES, 0, 3);
  };

  /* ---------------------------------------------------------------- the board of every page */
  (function () {
    var box = $('#nt-board'), btn = $('.nt-menu'), shut = $('.nt-close'); if (!box || !btn) return;
    function set(on) { box.hidden = !on; btn.setAttribute('aria-expanded', on ? 'true' : 'false'); root.classList.toggle('nt-open', on); if (on) shut.focus({ preventScroll: true }); else btn.focus({ preventScroll: true }); }
    btn.addEventListener('click', function () { set(box.hidden); }); shut.addEventListener('click', function () { set(false); });
    addEventListener('keydown', function (e) { if (box.hidden) return; if (e.key === 'Escape') set(false); if (e.key === 'Tab') { var l = $$('button, a', box), i = l.indexOf(document.activeElement); if (e.shiftKey && i <= 0) { e.preventDefault(); l[l.length - 1].focus(); } else if (!e.shiftKey && i === l.length - 1) { e.preventDefault(); l[0].focus(); } } });
    box.addEventListener('click', function (e) { if (e.target.closest('a')) { box.hidden = true; root.classList.remove('nt-open'); btn.setAttribute('aria-expanded', 'false'); } });
    var cur = $('.nt-row [aria-current]'); if (cur && cur.offsetLeft + cur.offsetWidth > innerWidth - 20) cur.parentNode.scrollLeft = cur.offsetLeft - 20;
    var y0 = 0; function bar() { var y = scrollY; root.classList.toggle('nt-moved', y > innerHeight * 0.6 && (y < y0 || root.classList.contains('nt-moved'))); if (y > y0 + 6) root.classList.remove('nt-moved'); y0 = y; } addEventListener('scroll', bar, { passive: true });   // out of the way going down, back as soon as you turn
  })();
  function leave(n) { try { sessionStorage.setItem('nt-from', n); } catch (e) {} }
  function came() { try { var n = sessionStorage.getItem('nt-from'); return /^[a-z-]+$/.test(n || '') ? n : null; } catch (e) { return null; } }

  /* a picture that can be cut to another. first: the one it starts with */
  function screen(box, first, push) {
    var cv = $('canvas', box), im0 = $('img', box), cut = new Cut(cv, { push: push || 0.006 }), now = ''; if (!cut.gl) return { to: function (n) { if (im0 && n !== now) { now = n; im0.src = src(n); leave(n); } } };
    function to(n, dur) { if (n === now) return Promise.resolve(); now = n; return pic(src(n)).then(function (im) { if (now !== n) return; cut.to(im, n, dur); box.classList.add('on'); leave(n); }).catch(function () {}); }
    var from = came(); if (from && from !== first && !still) pic(src(from)).then(function (im) { if (now) return; cut.to(im, from, 0); box.classList.add('on'); to(first, 520); }, function () { to(first, 0); }); else to(first, 0);
    return { to: to, cut: cut };
  }

  /* ---------------------------------------------------------------- home */
  function home(H) {
    var scenes = $$('.nt-scene', H), box = $('.nt-pic', H), now = scenes[0];
    function which() { var m = innerHeight * 0.55, s = scenes[0]; scenes.forEach(function (x) { if (x.getBoundingClientRect().top < m) s = x; }); return s; }
    now = which(); function side() { box.classList.toggle('side', now !== scenes[0]); } side(); var sc = screen(box, now.dataset.pic, 0.008), over = null;
    function tell() { var s = which(); if (s !== now) { now = s; side(); sc.to(s.dataset.pic); var i = scenes.indexOf(s); if (scenes[i + 1]) pic(src(scenes[i + 1].dataset.pic)).catch(function () {}); } }
    addEventListener('scroll', tell, { passive: true }); addEventListener('resize', tell); if (scenes[1] && !lean) setTimeout(function () { pic(src(scenes[1].dataset.pic)).catch(function () {}); }, 900);
  }
  /* ---------------------------------------------------------------- section pages, the writers, one writer */
  function hub(H) {
    var box = $('.nt-pic', H), head = $('.nt-shell'); if ($('canvas', box)) { var first = ($('img', box).getAttribute('src') || '').replace(/^.*\/|\.webp$/g, ''), sc = screen(box, first), wait = 0;
      $$('.nt-list a[data-pic]', H).forEach(function (a) { function go() { clearTimeout(wait); wait = setTimeout(function () { sc.to(a.dataset.pic, 340); }, 60); } a.addEventListener('pointerenter', function (e) { if (e.pointerType === 'mouse') go(); }); a.addEventListener('focus', go); if (!lean && !small) setTimeout(function () { pic(src(a.dataset.pic)).catch(function () {}); }, 1200); }); }
    var F = $('.nt-face', H), q = $('#ntq', H);
    if (F) { var on = null, t = 0; var show = function (a) { if (a === on) return; on = a; var im = el('img'); im.alt = ''; im.src = a.dataset.face; F.replaceChildren(im); }; $$('.nt-names a', H).forEach(function (a) { var go = function () { clearTimeout(t); t = setTimeout(function () { show(a); }, 50); }; a.addEventListener('pointerenter', function (e) { if (e.pointerType === 'mouse') go(); }); a.addEventListener('focus', go); }); var m = $('.nt-names a[href="/archive/marx/"]', H); if (m && innerWidth > 760) show(m); }
    if (q) q.addEventListener('input', function () { var v = q.value.trim().toLowerCase(), n = 0; $$('[data-g]', H).forEach(function (g) { var k = 0; $$('li', g).forEach(function (l) { var ok = !v || l.dataset.s.indexOf(v) >= 0 || $('h2', g).textContent.toLowerCase().indexOf(v) >= 0; l.hidden = !ok; if (ok) k++; }); g.hidden = !k; n += k; }); $('.nt-none', H).hidden = n > 0; if (v && n) { var top = $('.nt-names', H).getBoundingClientRect().top; if (top > innerHeight * 0.72) scrollBy({ top: top - innerHeight * 0.55, behavior: still ? 'auto' : 'smooth' }); } });
  }
  /* ---------------------------------------------------------------- every other page */
  function hero() {
    var head = $('.nt-shell'), n = head && head.dataset.pic || 'red-corridor', h = $$('.s-tb, .dk-hero, .rd-top, .au-hero, .cy-hero').filter(function (x) { return x.offsetParent && x.offsetWidth > 200; })[0]; if (!h) { var t = $$('main h1').filter(function (x) { return x.offsetWidth; })[0]; h = t && t.parentNode; if (!h || h.offsetWidth < 300) return; }
    h.classList.add('nt-has'); var box = el('div', 'nt-pic side'); box.append(el('canvas'), el('i')); h.prepend(box); if (/^\/archive\/galaxy\//.test(location.pathname)) n = 'oort-cloud'; screen(box, n);
  }
  try { var H = $('.nt-home'), K = $('.nt-hub'); if (H) home(H); else if (K) hub(K); else hero(); } catch (e) { if (window.console) console.warn('Look:', e); }
})();

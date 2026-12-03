/* TIA-3 viewer: the printable parts (binary STL) placed in the assembled drone, with the bought parts as simple shapes.
   Plain WebGL, no libraries. Drag to turn, scroll or pinch to zoom; pick a part to see it alone. */
(function () {
  'use strict';
  var cv = document.getElementById('dr-cv'); if (!cv) return;
  var gl = cv.getContext('webgl', { antialias: true }) || cv.getContext('experimental-webgl');
  var $ = function (id) { return document.getElementById(id); };
  if (!gl) { $('dr-load').textContent = 'Your browser cannot show 3D here. The files below still download.'; return; }

  var VS = 'attribute vec3 p;attribute vec3 n;uniform mat4 M,V,P;uniform mat3 N;varying vec3 vn;varying vec3 vp;void main(){vec4 w=M*vec4(p,1.);vp=w.xyz;vn=normalize(N*n);gl_Position=P*V*w;}';
  var FS = 'precision mediump float;uniform vec4 c;uniform vec3 L;varying vec3 vn;varying vec3 vp;void main(){vec3 n=normalize(vn);float d=max(dot(n,L),0.)*.75+abs(dot(n,vec3(0.,0.,1.)))*.12+.22;gl_FragColor=vec4(c.rgb*d,c.a);}';
  function sh(t, s) { var o = gl.createShader(t); gl.shaderSource(o, s); gl.compileShader(o); return o; }
  var prog = gl.createProgram(); gl.attachShader(prog, sh(gl.VERTEX_SHADER, VS)); gl.attachShader(prog, sh(gl.FRAGMENT_SHADER, FS)); gl.linkProgram(prog); gl.useProgram(prog);
  var A = { p: gl.getAttribLocation(prog, 'p'), n: gl.getAttribLocation(prog, 'n') }, U = {};
  ['M', 'V', 'P', 'N', 'c', 'L'].forEach(function (k) { U[k] = gl.getUniformLocation(prog, k); });
  gl.enable(gl.DEPTH_TEST); gl.enable(gl.BLEND); gl.blendFunc(gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA);

  function buf(pos, nrm) { var b = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, b); var d = new Float32Array(pos.length * 2); for (var i = 0; i < pos.length / 3; i++) { d.set(pos.subarray ? pos.subarray(i * 3, i * 3 + 3) : pos.slice(i * 3, i * 3 + 3), i * 6); d.set(nrm.subarray ? nrm.subarray(i * 3, i * 3 + 3) : nrm.slice(i * 3, i * 3 + 3), i * 6 + 3); } gl.bufferData(gl.ARRAY_BUFFER, d, gl.STATIC_DRAW); return { b: b, n: pos.length / 3 }; }
  function stl(ab) { // binary STL -> positions and face normals
    var dv = new DataView(ab), n = dv.getUint32(80, true), pos = new Float32Array(n * 9), nrm = new Float32Array(n * 9);
    for (var i = 0; i < n; i++) { var o = 84 + i * 50, nx = dv.getFloat32(o, true), ny = dv.getFloat32(o + 4, true), nz = dv.getFloat32(o + 8, true);
      for (var v = 0; v < 3; v++) { for (var k = 0; k < 3; k++) pos[i * 9 + v * 3 + k] = dv.getFloat32(o + 12 + v * 12 + k * 4, true); nrm[i * 9 + v * 3] = nx; nrm[i * 9 + v * 3 + 1] = ny; nrm[i * 9 + v * 3 + 2] = nz; } }
    return buf(pos, nrm);
  }
  function cyl(r, h, seg) { // a closed cylinder standing on z = 0
    var P = [], N = []; seg = seg || 28;
    for (var i = 0; i < seg; i++) { var a = i / seg * 6.2832, b = (i + 1) / seg * 6.2832, ca = Math.cos(a), sa = Math.sin(a), cb = Math.cos(b), sb = Math.sin(b);
      P.push(r * ca, r * sa, 0, r * cb, r * sb, 0, r * cb, r * sb, h, r * ca, r * sa, 0, r * cb, r * sb, h, r * ca, r * sa, h); for (var k = 0; k < 6; k++) N.push(Math.cos((a + b) / 2), Math.sin((a + b) / 2), 0);
      P.push(0, 0, h, r * ca, r * sa, h, r * cb, r * sb, h, 0, 0, 0, r * cb, r * sb, 0, r * ca, r * sa, 0); N.push(0, 0, 1, 0, 0, 1, 0, 0, 1, 0, 0, -1, 0, 0, -1, 0, 0, -1); }
    return buf(P, N);
  }
  function box() { // unit cube centred in x/y, standing on z = 0
    var F = [[[1, 0, 0], [[.5, -.5, 0], [.5, .5, 0], [.5, .5, 1], [.5, -.5, 1]]], [[-1, 0, 0], [[-.5, .5, 0], [-.5, -.5, 0], [-.5, -.5, 1], [-.5, .5, 1]]], [[0, 1, 0], [[.5, .5, 0], [-.5, .5, 0], [-.5, .5, 1], [.5, .5, 1]]], [[0, -1, 0], [[-.5, -.5, 0], [.5, -.5, 0], [.5, -.5, 1], [-.5, -.5, 1]]], [[0, 0, 1], [[-.5, -.5, 1], [.5, -.5, 1], [.5, .5, 1], [-.5, .5, 1]]], [[0, 0, -1], [[-.5, .5, 0], [.5, .5, 0], [.5, -.5, 0], [-.5, -.5, 0]]]];
    var P = [], N = []; F.forEach(function (f) { var q = f[1];[0, 1, 2, 0, 2, 3].forEach(function (i) { P.push.apply(P, q[i]); N.push.apply(N, f[0]); }); }); return buf(P, N);
  }
  // matrices (column-major)
  function mul(a, b) { var o = new Float32Array(16); for (var i = 0; i < 4; i++) for (var j = 0; j < 4; j++) { var s = 0; for (var k = 0; k < 4; k++) s += a[k * 4 + j] * b[i * 4 + k]; o[i * 4 + j] = s; } return o; }
  function persp(f, a, n, fa) { var t = 1 / Math.tan(f / 2); return new Float32Array([t / a, 0, 0, 0, 0, t, 0, 0, 0, 0, (fa + n) / (n - fa), -1, 0, 0, 2 * fa * n / (n - fa), 0]); }
  function look(e, c, u) { var z = norm(sub(e, c)), x = norm(cross(u, z)), y = cross(z, x); return new Float32Array([x[0], y[0], z[0], 0, x[1], y[1], z[1], 0, x[2], y[2], z[2], 0, -dot(x, e), -dot(y, e), -dot(z, e), 1]); }
  function sub(a, b) { return [a[0] - b[0], a[1] - b[1], a[2] - b[2]]; } function dot(a, b) { return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]; }
  function cross(a, b) { return [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]; } function norm(a) { var l = Math.hypot(a[0], a[1], a[2]) || 1; return [a[0] / l, a[1] / l, a[2] / l]; }
  function model(m3, t, s) { s = s || [1, 1, 1]; // 3x3 row-major rotation, translation, scale
    return new Float32Array([m3[0] * s[0], m3[3] * s[0], m3[6] * s[0], 0, m3[1] * s[1], m3[4] * s[1], m3[7] * s[1], 0, m3[2] * s[2], m3[5] * s[2], m3[8] * s[2], 0, t[0], t[1], t[2], 1]); }
  function nmat(m3) { return new Float32Array([m3[0], m3[3], m3[6], m3[1], m3[4], m3[7], m3[2], m3[5], m3[8]]); }
  var I3 = [1, 0, 0, 0, 1, 0, 0, 0, 1];

  var COL = { print: [1, 0.2, 0.2, 1], tpu: [0.22, 0.22, 0.24, 1], bought: [0.55, 0.58, 0.66, 1], motor: [0.82, 0.8, 0.76, 1], prop: [0.55, 0.65, 1, 0.22], sel: [1, 0.85, 0.35, 1] };
  var meta, mesh = {}, CYL, BOX, DISC, items = [], solo = null, show = { guards: false, feet: true, bought: true }, explode = 0;
  var cam = { a: -0.9, b: 0.75, d: 330 }, target = [0, 0, 14];

  function fit() { var r = cv.getBoundingClientRect(), d = Math.min(2, devicePixelRatio || 1); cv.width = r.width * d; cv.height = r.height * d; gl.viewport(0, 0, cv.width, cv.height); }
  addEventListener('resize', function () { fit(); draw(); });

  fetch('/assets/drone/parts.json').then(function (r) { return r.json(); }).then(function (m) {
    meta = m; CYL = cyl(1, 1); BOX = box(); DISC = cyl(1, 0.6, 48);
    return Promise.all(m.parts.map(function (p) { return fetch('/assets/drone/' + p.key + '.stl').then(function (r) { return r.arrayBuffer(); }).then(function (ab) { mesh[p.key] = stl(ab); }); }));
  }).then(function () {
    meta.assembly.forEach(function (a) { var p = meta.parts.filter(function (q) { return q.key === a.key; })[0]; items.push({ key: a.key, m: a.m, t: a.t, opt: a.opt, col: /TPU/.test(p.mat.split(';')[0]) ? 'tpu' : 'print' }); });
    $('dr-load').hidden = true; fit(); list(); draw();
  }).catch(function () { $('dr-load').textContent = 'The 3D model could not be loaded.'; });

  function drawObj(o, m3, t, s, col) {
    gl.bindBuffer(gl.ARRAY_BUFFER, o.b); gl.enableVertexAttribArray(A.p); gl.enableVertexAttribArray(A.n);
    gl.vertexAttribPointer(A.p, 3, gl.FLOAT, false, 24, 0); gl.vertexAttribPointer(A.n, 3, gl.FLOAT, false, 24, 12);
    gl.uniformMatrix4fv(U.M, false, model(m3, t, s)); gl.uniformMatrix3fv(U.N, false, nmat(m3)); gl.uniform4fv(U.c, col); gl.drawArrays(gl.TRIANGLES, 0, o.n);
  }
  var hover = null;
  function draw() {
    if (!meta) return;
    gl.clearColor(0.03, 0.03, 0.035, 1); gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT);
    var tg = solo ? [0, 0, 0] : target, e = [tg[0] + cam.d * Math.cos(cam.b) * Math.cos(cam.a), tg[1] + cam.d * Math.cos(cam.b) * Math.sin(cam.a), tg[2] + cam.d * Math.sin(cam.b)];
    gl.uniformMatrix4fv(U.P, false, persp(0.6, cv.width / cv.height, 5, 3000)); gl.uniformMatrix4fv(U.V, false, look(e, tg, [0, 0, 1])); gl.uniform3fv(U.L, norm([0.4, -0.5, 0.8]));
    if (solo) { // one part on its own, centred and flat on the bed
      var p = meta.parts.filter(function (q) { return q.key === solo; })[0];
      drawObj(mesh[solo], I3, [0, 0, 0], null, /TPU/.test(p.mat.split(';')[0]) ? COL.tpu : COL.print); return;
    }
    var ex = explode;
    items.forEach(function (it) {
      if (it.opt && !show[it.opt]) return;
      var t = it.t.slice(); if (it.key === 'top-plate' || it.key === 'gps-tray') t[2] += ex * 40; if (it.key === 'camera-plate') { t[1] += ex * 25; t[2] += ex * 12; } if (it.opt) t[2] -= ex * 25;
      drawObj(mesh[it.key], it.m, t, null, hover === it.key ? COL.sel : COL[it.col]);
    });
    if (!show.bought) return;
    var trans = [];
    meta.bought.forEach(function (b) {
      var k = b[0], z = b[3] + (k === 'box' && b[7] && /Battery|GPS/.test(b[7]) ? ex * 40 + (/Battery/.test(b[7]) ? ex * 15 : 0) : k === 'box' && /Camera/.test(b[7] || '') ? ex * 12 : k === 'motor' || k === 'prop' ? ex * 18 : 0);
      if (k === 'standoff') drawObj(CYL, I3, [b[1], b[2], z], [b[4], b[4], b[5]], COL.bought);
      else if (k === 'motor') drawObj(CYL, I3, [b[1], b[2], z], [b[4], b[4], b[5]], COL.motor);
      else if (k === 'box') drawObj(BOX, I3, [b[1], b[2], z], [b[4], b[5], b[6]], /Battery/.test(b[7]) ? [0.3, 0.75, 0.45, 1] : COL.bought);
      else if (k === 'prop') trans.push(b.concat([z]));
    });
    gl.depthMask(false); trans.forEach(function (b) { drawObj(DISC, I3, [b[1], b[2], b[5]], [b[4], b[4], 1], COL.prop); }); gl.depthMask(true);
  }

  // the parts list: name, weight, files; clicking shows that part alone
  function list() {
    $('dr-parts').innerHTML = meta.parts.map(function (p) {
      return '<li data-k="' + p.key + '"><button type="button" class="dr-pn" aria-pressed="false"><b>' + p.name + (p.count > 1 ? ' <i>× ' + p.count + '</i>' : '') + '</b><small>' + p.size[0] + ' × ' + p.size[1] + ' × ' + p.size[2] + ' mm · about ' + p.grams + ' g' + (p.count > 1 ? ' each' : '') + '</small></button>' +
        '<span class="dr-fl"><a href="/assets/drone/' + p.key + '.stl" download>STL</a>' + (p.cut ? '<a href="/assets/drone/' + p.key + '.svg" download>SVG</a><a href="/assets/drone/' + p.key + '.dxf" download>DXF</a>' : '') + '</span><small class="dr-mat">' + p.mat + '</small></li>';
    }).join('');
  }
  $('dr-parts').addEventListener('click', function (e) {
    var b = e.target.closest('.dr-pn'); if (!b) return; var k = b.parentNode.getAttribute('data-k');
    solo = solo === k ? null : k; cam.d = solo ? Math.max(60, Math.max.apply(null, meta.parts.filter(function (q) { return q.key === k; })[0].size) * 2.4) : 330;
    document.querySelectorAll('.dr-pn').forEach(function (x) { x.setAttribute('aria-pressed', x === b && solo ? 'true' : 'false'); });
    $('dr-solo').hidden = !solo; draw();
  });
  $('dr-parts').addEventListener('mouseover', function (e) { var li = e.target.closest('li'); hover = li ? li.getAttribute('data-k') : null; draw(); });
  $('dr-parts').addEventListener('mouseleave', function () { hover = null; draw(); });
  $('dr-solo').addEventListener('click', function () { solo = null; cam.d = 330; $('dr-solo').hidden = true; document.querySelectorAll('.dr-pn').forEach(function (x) { x.setAttribute('aria-pressed', 'false'); }); draw(); });
  ['guards', 'feet', 'bought'].forEach(function (k) { var el = $('dr-' + k); if (el) el.addEventListener('change', function () { show[k] = el.checked; draw(); }); });
  $('dr-ex').addEventListener('input', function (e) { explode = +e.target.value; draw(); });

  // turning and zooming
  var drag = null, pts = {};
  cv.addEventListener('pointerdown', function (e) { pts[e.pointerId] = [e.clientX, e.clientY]; cv.setPointerCapture(e.pointerId); drag = { x: e.clientX, y: e.clientY, a: cam.a, b: cam.b }; });
  cv.addEventListener('pointermove', function (e) {
    if (!pts[e.pointerId]) return; var ids = Object.keys(pts);
    if (ids.length === 2) { var o = pts[ids[0]], q = pts[ids[1]], d0 = Math.hypot(o[0] - q[0], o[1] - q[1]); pts[e.pointerId] = [e.clientX, e.clientY]; o = pts[ids[0]]; q = pts[ids[1]]; cam.d = Math.max(30, Math.min(900, cam.d * d0 / (Math.hypot(o[0] - q[0], o[1] - q[1]) || 1))); draw(); return; }
    pts[e.pointerId] = [e.clientX, e.clientY];
    if (drag) { cam.a = drag.a - (e.clientX - drag.x) * 0.008; cam.b = Math.max(-1.45, Math.min(1.45, drag.b + (e.clientY - drag.y) * 0.008)); draw(); }
  });
  function up(e) { delete pts[e.pointerId]; if (!Object.keys(pts).length) drag = null; }
  cv.addEventListener('pointerup', up); cv.addEventListener('pointercancel', up);
  cv.addEventListener('wheel', function (e) { e.preventDefault(); cam.d = Math.max(30, Math.min(900, cam.d * Math.exp(e.deltaY * 0.0012))); draw(); }, { passive: false });
})();

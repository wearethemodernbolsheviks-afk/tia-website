/* The lens: a small WebGL2 pipeline every figure renders through.
   The figure draws in 2D onto an offscreen canvas; each frame the lens
   1. keeps the brighter of (last frame, faded) and (this frame), so moving light leaves trails and still lines stay put,
   2. takes the bright parts at half, quarter and eighth size and blurs them: bloom,
   3. composes it all with a soft roll-off of highlights, a hair of chromatic aberration, a slight vignette and fine grain.
   With no WebGL2 it hands back the visible canvas's own 2D context and does nothing else. */
(function () {
  'use strict';
  var VS = '#version 300 es\nin vec2 p; out vec2 uv; void main(){ uv = p * 0.5 + 0.5; gl_Position = vec4(p, 0.0, 1.0); }';
  var HEAD = '#version 300 es\nprecision highp float; in vec2 uv; out vec4 o;\n';
  var FS = {
    keep: HEAD + 'uniform sampler2D src, prev; uniform float decay;\n' +
      'void main(){ vec4 a = texture(prev, uv); vec4 b = texture(src, uv); o = max(max(a * decay - 0.006, 0.0), b); }',
    bright: HEAD + 'uniform sampler2D t; uniform float th;\n' +
      'void main(){ vec3 c = texture(t, uv).rgb; float l = max(c.r, max(c.g, c.b)); o = vec4(c * smoothstep(th, th + 0.35, l), 1.0); }',
    blur: HEAD + 'uniform sampler2D t; uniform vec2 d;\n' +
      'void main(){ vec3 c = texture(t, uv).rgb * 0.2270270;\n' +
      ' c += (texture(t, uv + d * 1.3846154).rgb + texture(t, uv - d * 1.3846154).rgb) * 0.3162162;\n' +
      ' c += (texture(t, uv + d * 3.2307692).rgb + texture(t, uv - d * 3.2307692).rgb) * 0.0702703;\n' +
      ' o = vec4(c, 1.0); }',
    copy: HEAD + 'uniform sampler2D t; void main(){ o = vec4(texture(t, uv).rgb, 1.0); }',
    out: HEAD + 'uniform sampler2D a, b1, b2, b3; uniform float k, ca, time, grain; uniform vec2 res;\n' +
      'float h(vec2 p){ return fract(sin(dot(p, vec2(12.9898, 78.233)) + time) * 43758.5453); }\n' +
      'void main(){ vec2 c = uv - 0.5; float r2 = dot(c, c);\n' +
      ' vec2 off = c * ca * 0.006;\n' +
      ' vec3 col = vec3(texture(a, uv + off).r, texture(a, uv).g, texture(a, uv - off).b);\n' +
      ' vec3 bl = texture(b1, uv).rgb * 0.9 + texture(b2, uv).rgb * 0.75 + texture(b3, uv).rgb * 0.6;\n' +
      ' col += bl * k;\n' +
      ' col = col / (1.0 + max(col - 0.85, 0.0) * 0.7);\n' +            // highlights roll off instead of clipping
      ' col *= 1.0 - r2 * 0.35;\n' +                                   // a slight vignette
      ' col += (h(uv * res) - 0.5) * grain;\n' +                       // fine grain
      ' o = vec4(clamp(col, 0.0, 1.0), 1.0); }'
  };

  function attach(canvas, opts) {
    opts = opts || {};
    var gl = null;
    try { gl = canvas.getContext('webgl2', { antialias: false, alpha: false, premultipliedAlpha: false, preserveDrawingBuffer: false }); } catch (e) { gl = null; }
    if (!gl || matchMedia('(prefers-reduced-motion: reduce)').matches && opts.still) {
      var c2 = canvas.getContext('2d');
      return { gl: false, ctx: c2, resize: function (w, h) { canvas.width = w; canvas.height = h; }, present: function () {} };
    }
    var src = document.createElement('canvas'), ctx = src.getContext('2d');
    function compile(type, s) { var x = gl.createShader(type); gl.shaderSource(x, s); gl.compileShader(x); if (!gl.getShaderParameter(x, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(x)); return x; }
    function program(fs) {
      var p = gl.createProgram(); gl.attachShader(p, compile(gl.VERTEX_SHADER, VS)); gl.attachShader(p, compile(gl.FRAGMENT_SHADER, fs));
      gl.bindAttribLocation(p, 0, 'p'); gl.linkProgram(p); var u = {}; p.u = function (n) { return n in u ? u[n] : (u[n] = gl.getUniformLocation(p, n)); }; return p;
    }
    var P = {}; for (var k in FS) P[k] = program(FS[k]);
    var buf = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, buf); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 1, -1, -1, 1, 1, 1]), gl.STATIC_DRAW);
    gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 0, 0);
    function tex(w, h) {
      var t = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, t);
      gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, w, h, 0, gl.RGBA, gl.UNSIGNED_BYTE, null);
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR);
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
      var f = gl.createFramebuffer(); gl.bindFramebuffer(gl.FRAMEBUFFER, f); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, t, 0);
      return { t: t, f: f, w: w, h: h };
    }
    var srcTex = gl.createTexture(), T = null, W = 0, H = 0, flip = 0;
    gl.bindTexture(gl.TEXTURE_2D, srcTex);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR);
    gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
    function resize(w, h) {
      W = Math.max(2, w | 0); H = Math.max(2, h | 0); canvas.width = W; canvas.height = H; src.width = W; src.height = H;
      var h2 = function (n) { return [Math.max(1, W >> n), Math.max(1, H >> n)]; };
      T = { acc: [tex(W, H), tex(W, H)], l1: [tex.apply(null, h2(1)), tex.apply(null, h2(1))], l2: [tex.apply(null, h2(2)), tex.apply(null, h2(2))], l3: [tex.apply(null, h2(3)), tex.apply(null, h2(3))] };
    }
    function pass(p, target, binds, set) {
      gl.useProgram(p);
      gl.bindFramebuffer(gl.FRAMEBUFFER, target ? target.f : null);
      gl.viewport(0, 0, target ? target.w : W, target ? target.h : H);
      var i = 0; for (var n in binds) { gl.activeTexture(gl.TEXTURE0 + i); gl.bindTexture(gl.TEXTURE_2D, binds[n]); gl.uniform1i(p.u(n), i); i++; }
      if (set) set(p);
      gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4);
    }
    function blurLevel(L) {
      pass(P.blur, L[1], { t: L[0].t }, function (p) { gl.uniform2f(p.u('d'), 1 / L[0].w, 0); });
      pass(P.blur, L[0], { t: L[1].t }, function (p) { gl.uniform2f(p.u('d'), 0, 1 / L[0].h); });
    }
    var trail = opts.trail || 0, bloom = opts.bloom == null ? 1.1 : opts.bloom, th = opts.threshold == null ? 0.42 : opts.threshold;
    function present(time) {
      if (!T) return;
      gl.bindTexture(gl.TEXTURE_2D, srcTex);
      gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, true); gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, true);
      gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, src);
      var a = T.acc[flip], b = T.acc[1 - flip]; flip = 1 - flip;
      pass(P.keep, a, { src: srcTex, prev: b.t }, function (p) { gl.uniform1f(p.u('decay'), trail); });
      pass(P.bright, T.l1[0], { t: a.t }, function (p) { gl.uniform1f(p.u('th'), th); });
      blurLevel(T.l1);
      pass(P.copy, T.l2[0], { t: T.l1[0].t }); blurLevel(T.l2);
      pass(P.copy, T.l3[0], { t: T.l2[0].t }); blurLevel(T.l3); blurLevel(T.l3);
      pass(P.out, null, { a: a.t, b1: T.l1[0].t, b2: T.l2[0].t, b3: T.l3[0].t }, function (p) {
        gl.uniform1f(p.u('k'), bloom); gl.uniform1f(p.u('ca'), opts.ca == null ? 1 : opts.ca); gl.uniform1f(p.u('time'), (time || 0) % 100);
        gl.uniform1f(p.u('grain'), opts.grain == null ? 0.035 : opts.grain); gl.uniform2f(p.u('res'), W, H);
      });
    }
    return { gl: true, ctx: ctx, resize: resize, present: present, set: function (o) { if (o.trail != null) trail = o.trail; if (o.bloom != null) bloom = o.bloom; } };
  }
  window.TIALens = { attach: attach };
})();

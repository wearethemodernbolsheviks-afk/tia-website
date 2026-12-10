/* Futures: the megaprojects a planned humanity could take on, drawn live in WebGL2 with real figures beside them.
   Each page holds <figure class="fx" data-fx="NAME"> with a canvas; this file gives it a camera you can drag and zoom,
   read-outs above and controls below (the same instrument as the site's other figures), and draws one of five scenes:
     dyson      a swarm of collectors closing round the Sun
     belt       the asteroid belt, and freighters bringing its metal in
     mars       Mars over a thousand years: air, warmth, a northern sea, green, the lights of its towns
     earth      the Earth repaired: carbon drawn down, a shade at L1, the ice coming back
     europa     a town under the ice of Europa, Jupiter overhead, and a section through the shell to the ocean
   Without WebGL2 the figure shows its still. Reduced motion slows everything to a crawl. */
(function () {
  'use strict';
  var STILL = matchMedia('(prefers-reduced-motion: reduce)').matches;

  // ---------------------------------------------------------------- shared GLSL
  var HEAD = '#version 300 es\nprecision highp float;\n';
  var COMMON = HEAD +
    'uniform vec2 res; uniform float t; uniform vec3 cam, cR, cU, cF; uniform float tanf;\n' +
    'out vec4 o;\n' +
    'vec3 rayDir(vec2 fc){ vec2 p = (fc * 2.0 - res) / res.y; return normalize(cF + (p.x * cR + p.y * cU) * tanf); }\n' +
    'float h1(float n){ return fract(sin(n) * 43758.5453123); }\n' +
    'float h3(vec3 p){ p = fract(p * 0.3183099 + 0.1); p *= 17.0; return fract(p.x * p.y * p.z * (p.x + p.y + p.z)); }\n' +
    'float noise(vec3 x){ vec3 i = floor(x), f = fract(x); f = f * f * (3.0 - 2.0 * f);\n' +
    '  return mix(mix(mix(h3(i), h3(i + vec3(1,0,0)), f.x), mix(h3(i + vec3(0,1,0)), h3(i + vec3(1,1,0)), f.x), f.y),\n' +
    '             mix(mix(h3(i + vec3(0,0,1)), h3(i + vec3(1,0,1)), f.x), mix(h3(i + vec3(0,1,1)), h3(i + vec3(1,1,1)), f.x), f.y), f.z); }\n' +
    'float fbm(vec3 p){ float a = 0.5, s = 0.0; for (int i = 0; i < 6; i++){ s += a * noise(p); p = p * 2.03 + 17.1; a *= 0.5; } return s; }\n' +
    'float fbm3(vec3 p){ float a = 0.5, s = 0.0; for (int i = 0; i < 3; i++){ s += a * noise(p); p = p * 2.03 + 17.1; a *= 0.5; } return s; }\n' +
    'vec2 sph(vec3 ro, vec3 rd, vec3 c, float r){ vec3 oc = ro - c; float b = dot(oc, rd), q = dot(oc, oc) - r * r, h = b * b - q; if (h < 0.0) return vec2(-1.0); h = sqrt(h); return vec2(-b - h, -b + h); }\n' +
    'float stars(vec3 rd){ float s = 0.0; for (int k = 0; k < 2; k++){ vec3 p = rd * (180.0 + float(k) * 210.0); vec3 i = floor(p), f = fract(p) - 0.5; float h = h3(i + float(k) * 31.0);\n' +
    '  s += smoothstep(0.09, 0.0, length(f)) * step(0.982, h) * (h - 0.982) * 55.0; } return s; }\n' +
    'mat3 rotY(float a){ float c = cos(a), s = sin(a); return mat3(c, 0, -s, 0, 1, 0, s, 0, c); }\n' +
    'mat3 rotX(float a){ float c = cos(a), s = sin(a); return mat3(1, 0, 0, 0, c, s, 0, -s, c); }\n' +
    'vec3 tone(vec3 c){ c = max(c, 0.0); c = (c * (2.51 * c + 0.03)) / (c * (2.43 * c + 0.59) + 0.14); return pow(clamp(c, 0.0, 1.0), vec3(1.0 / 2.2)); }\n';

  var VQUAD = HEAD + 'in vec2 p; void main(){ gl_Position = vec4(p, 0.0, 1.0); }';
  // points: the scene's vertex shader computes each body's position from its index; this projects it
  var VPTS = HEAD + 'uniform vec2 res; uniform float t; uniform vec3 cam, cR, cU, cF; uniform float tanf;\n' +
    'float h1(float n){ return fract(sin(n) * 43758.5453123); }\n' +
    'mat3 rotY(float a){ float c = cos(a), s = sin(a); return mat3(c, 0, -s, 0, 1, 0, s, 0, c); }\n' +
    'mat3 rotX(float a){ float c = cos(a), s = sin(a); return mat3(1, 0, 0, 0, c, s, 0, -s, c); }\n' +
    'float sphHit(vec3 ro, vec3 rd, vec3 c, float r){ vec3 oc = ro - c; float b = dot(oc, rd), q = dot(oc, oc) - r * r, h = b * b - q; return h < 0.0 ? -1.0 : -b - sqrt(h); }\n' +
    'bool place(vec3 p, float size){ vec3 v = p - cam; float z = dot(v, cF); if (z < 0.05) { gl_Position = vec4(2, 2, 2, 1); gl_PointSize = 0.0; return false; }\n' +
    '  float a = res.x / res.y; gl_Position = vec4(dot(v, cR) / (z * tanf * a), dot(v, cU) / (z * tanf), clamp(z / 200.0, 0.0, 1.0) * 2.0 - 1.0, 1.0);\n' +
    '  gl_PointSize = clamp(size * res.y / (z * tanf * 900.0), 1.0, 14.0); return true; }\n' +
    'out vec4 vC;\n';
  var FPTS = HEAD + 'in vec4 vC; out vec4 o; void main(){ vec2 q = gl_PointCoord - 0.5; float d = max(abs(q.x), abs(q.y)); float e = smoothstep(0.5, 0.3, d); o = vec4(vC.rgb * vC.a * e, vC.a * e); }';

  // ---------------------------------------------------------------- the scenes
  var S = {};

  S.dyson = {
    cam: { yaw: 0.7, pitch: 0.32, dist: 7.5, min: 2.4, max: 16 },
    read: ['Built', 'Collectors', 'Power caught', 'Times humanity’s use', 'Mass used'],
    ctl: [{ type: 'range', key: 'c', label: 'Swarm built', min: 0, max: 1, step: 0.001, value: 0.22, fmt: function (v) { return (v * 100).toFixed(1) + '%'; } },
          { type: 'range', key: 'spd', label: 'Time', min: 0, max: 4, step: 0.05, value: 1, fmt: function (v) { return v.toFixed(2) + '×'; } }],
    N: 60000,
    frag: COMMON + 'uniform float c;\n' +
      'void main(){ vec3 rd = rayDir(gl_FragCoord.xy), ro = cam; float bright = 1.0 - 0.82 * c;\n' +
      '  vec3 col = stars(rd) * vec3(0.85, 0.9, 1.0) * (1.0 - 0.5 * c);\n' +
      '  float b = dot(-ro, rd); vec3 cp = ro + rd * max(b, 0.0); float d = length(cp);\n' +
      '  if (b > 0.0) { vec3 n = normalize(cp); float st = fbm3(n * 3.0 + vec3(0.0, t * 0.03, 0.0));\n' +
      '    float glow = exp(-(d - 1.0) * 2.4) * (0.35 + 0.5 * st) + exp(-(d - 1.0) * 14.0) * 1.4;\n' +
      '    col += vec3(1.0, 0.5, 0.22) * glow * bright;\n' +
      '    col += vec3(0.9, 0.12, 0.05) * c * 0.9 * exp(-pow(d - 2.3, 2.0) * 1.6) * (0.6 + 0.4 * st); }\n' +   // the swarm's own warm glow as it fills
      '  vec2 h = sph(ro, rd, vec3(0), 1.0);\n' +
      '  if (h.x > 0.0) { vec3 p = ro + rd * h.x, n = normalize(p); float mu = max(dot(n, -rd), 0.0);\n' +
      '    vec3 q = rotY(t * 0.02) * n; float g = fbm(q * 22.0 + t * 0.05) * 0.7 + fbm(q * 60.0 - t * 0.08) * 0.3;\n' +
      '    float spot = smoothstep(0.66, 0.72, fbm3(q * 3.5 + 11.0)) * smoothstep(0.6, 0.2, abs(q.y));\n' +
      '    vec3 s = mix(vec3(1.0, 0.36, 0.08), vec3(1.0, 0.86, 0.55), smoothstep(0.35, 0.75, g)); s *= 1.0 - 0.85 * spot;\n' +
      '    col = s * (0.25 + 0.75 * pow(mu, 0.45)) * 2.6 * bright + col * 0.15; }\n' +
      '  o = vec4(tone(col), 1.0); }',
    vert: VPTS + 'uniform float c, N;\n' +
      'void main(){ float id = float(gl_VertexID); if (id / N > c) { gl_Position = vec4(2, 2, 2, 1); gl_PointSize = 0.0; vC = vec4(0); return; }\n' +
      '  float a = h1(id * 1.37), b = h1(id * 7.13 + 3.0), e = h1(id * 3.31 + 9.0), f = h1(id * 11.7 + 1.0);\n' +
      '  float shell = floor(a * 7.0); float r = 1.65 + shell * 0.2 + b * 0.05;\n' +
      '  float ring = floor(e * 24.0); float inc = (ring / 24.0 - 0.5) * 3.0 + (f - 0.5) * 0.04; float node = ring * 0.77 + shell * 0.4;\n' +
      '  float ph = h1(id * 5.9) * 6.2832 + t * 0.6 * pow(r, -1.5);\n' +
      '  vec3 p = rotY(node) * rotX(inc) * vec3(cos(ph) * r, 0.0, sin(ph) * r);\n' +
      '  vec3 toC = normalize(cam - p); float hid = sphHit(cam, -toC, vec3(0), 1.0); if (hid > 0.0 && hid < length(cam - p)) { gl_Position = vec4(2, 2, 2, 1); gl_PointSize = 0.0; vC = vec4(0); return; }\n' +
      '  if (!place(p, 9.0)) { vC = vec4(0); return; }\n' +
      '  vec3 toS = -normalize(p); float face = dot(toC, toS);\n' +   // panels face the Sun: we see their lit side only from the Sun's side
      '  float glint = pow(max(face, 0.0), 6.0);\n' +
      '  vC = face > 0.0 ? vec4(mix(vec3(0.75, 0.45, 0.2), vec3(1.0, 0.85, 0.6), glint) * (0.5 + 1.5 * glint), 0.95) : vec4(0.04, 0.012, 0.01, 0.92); }',
    tick: function (v, s) {
      var L = 3.828e26, use = 19.7e12, area1au = 4 * Math.PI * Math.pow(1.496e11, 2), merc = 3.301e23;
      var P = v.c * L;
      return { 'Built': (v.c * 100).toFixed(1) + '%', 'Collectors': fmtBig(v.c * area1au / 1e6) + ' km² panels',
               'Power caught': fmtSI(P, 'W'), 'Times humanity’s use': [fmtBig(P / use) + '×', true],
               'Mass used': (v.c * area1au * 1 / merc * 100).toFixed(1) + '% of Mercury' };
    }
  };

  S.belt = {
    cam: { yaw: 0.4, pitch: 0.55, dist: 13, min: 3, max: 30 },
    read: ['Delivered', 'World steel, for scale', 'Freighters', 'Psyche alone would last', 'The whole belt'],
    ctl: [{ type: 'range', key: 'rate', label: 'Metal brought in', min: 6, max: 11, step: 0.01, value: 9.3, fmt: function (v) { return fmtBig(Math.pow(10, v)) + ' t/yr'; } },
          { type: 'range', key: 'spd', label: 'Time', min: 0, max: 4, step: 0.05, value: 1, fmt: function (v) { return v.toFixed(2) + '×'; } }],
    N: 46000,
    frag: COMMON + 'uniform float yr;\n' +
      'float ring(vec3 q, float R, float w){ float r = length(q.xz); return exp(-abs(r - R) / w); }\n' +
      'void main(){ vec3 rd = rayDir(gl_FragCoord.xy), ro = cam; vec3 col = stars(rd) * vec3(0.8, 0.85, 1.0);\n' +
      '  float b = dot(-ro, rd); float d = length(ro + rd * max(b, 0.0)); if (b > 0.0) col += vec3(1.0, 0.7, 0.4) * (exp(-d * 9.0) * 3.0 + exp(-d * 1.6) * 0.18);\n' +
      '  if (abs(rd.y) > 1e-4) { float tp = -ro.y / rd.y; if (tp > 0.0) { vec3 q = ro + rd * tp; float w = 0.006 * tp;\n' +
      '    col += vec3(0.35, 0.55, 0.9) * ring(q, 1.0, w) * 0.5 + vec3(0.9, 0.4, 0.25) * ring(q, 1.524, w) * 0.35 + vec3(0.9, 0.75, 0.55) * ring(q, 5.203, w) * 0.4;\n' +
      '    col += vec3(1.0, 0.16, 0.16) * ring(q, 1.0, w * 3.0) * 0.08; } }\n' +
      // planets on their orbits, at their true relative speeds
      '  vec3 E = vec3(cos(yr * 6.2832), 0.0, sin(yr * 6.2832)) * 1.0, M = vec3(cos(yr * 6.2832 / 1.881 + 2.0), 0.0, sin(yr * 6.2832 / 1.881 + 2.0)) * 1.524, J = vec3(cos(yr * 6.2832 / 11.86 + 4.0), 0.0, sin(yr * 6.2832 / 11.86 + 4.0)) * 5.203;\n' +
      '  for (int k = 0; k < 3; k++){ vec3 P = k == 0 ? E : (k == 1 ? M : J); float r = k == 2 ? 0.22 : 0.07; vec3 cc = k == 0 ? vec3(0.4, 0.65, 1.0) : (k == 1 ? vec3(1.0, 0.45, 0.25) : vec3(1.0, 0.8, 0.6));\n' +
      '    vec2 h = sph(ro, rd, P, r); if (h.x > 0.0) { vec3 n = normalize(ro + rd * h.x - P); col = cc * (0.08 + max(dot(n, normalize(-P)), 0.0)) * 1.4; }\n' +
      '    float bb = dot(P - ro, rd); if (bb > 0.0) { float dd = length(ro + rd * bb - P); col += cc * exp(-dd / (r * 1.6)) * 0.25; } }\n' +
      '  o = vec4(tone(col), 1.0); }',
    vert: VPTS + 'uniform float yr, ships, NA;\n' +
      'void main(){ float id = float(gl_VertexID);\n' +
      '  if (id < NA) { float a = h1(id * 1.91), b = h1(id * 4.7 + 2.0), e = h1(id * 9.1 + 5.0);\n' +
      '    float r = 2.06 + a * 1.24; if (abs(r - 2.50) < 0.035 || abs(r - 2.82) < 0.022 || abs(r - 2.95) < 0.022) r += 0.06;\n' +   // the Kirkwood gaps, cleared by Jupiter
      '    float ph = b * 6.2832 + yr * 6.2832 * pow(r, -1.5); float inc = (e - 0.5) * 0.32;\n' +
      '    vec3 p = vec3(cos(ph) * r, sin(ph * 1.0 + b * 9.0) * r * inc * 0.5, sin(ph) * r);\n' +
      '    if (!place(p, 2.2 + pow(h1(id * 3.3), 30.0) * 10.0)) { vC = vec4(0); return; }\n' +
      '    float lit = 0.35 + 0.65 * h1(id * 2.2); vC = vec4(vec3(0.72, 0.68, 0.62) * lit, 0.85); return; }\n' +
      // freighters, each with a short trail: out from the belt to Earth's orbit on a half-ellipse
      '  float k = floor((id - NA) / 10.0), j = mod(id - NA, 10.0); if (k >= ships) { gl_Position = vec4(2, 2, 2, 1); gl_PointSize = 0.0; vC = vec4(0); return; }\n' +
      '  float s = fract(yr / 1.26 + h1(k * 1.7)) - j * 0.004; float r0 = 2.3 + h1(k * 3.1) * 0.8; float sm = s * s * (3.0 - 2.0 * s);\n' +
      '  float r = mix(r0, 1.0, sm), ang = h1(k * 7.7) * 6.2832 + s * 3.1416 + yr * 6.2832 * pow(r0, -1.5) * 0.2;\n' +
      '  vec3 p = vec3(cos(ang) * r, 0.0, sin(ang) * r); if (!place(p, j < 0.5 ? 6.0 : 3.5)) { vC = vec4(0); return; }\n' +
      '  vC = vec4(vec3(1.0, 0.2, 0.18) * (j < 0.5 ? 2.2 : 1.0), (1.0 - j / 10.0) * (s > 0.0 && s < 1.0 ? 1.0 : 0.0)); }',
    tick: function (v) {
      var t = Math.pow(10, v.rate), steel = 1.89e9, psyche = 2.29e19 / 1000, belt = 2.39e21 / 1000;
      return { 'Delivered': fmtBig(t) + ' t a year', 'World steel, for scale': [(t / steel).toFixed(t / steel < 10 ? 2 : 0) + '× a year’s', t > steel],
               'Freighters': fmtBig(ships(v.rate)), 'Psyche alone would last': fmtYears(psyche / t), 'The whole belt': fmtYears(belt / t) };
    }
  };
  function ships(rate) { return Math.round(Math.min(2400, 20 + Math.pow(10, rate - 6) * 0.25)); }

  S.mars = {
    cam: { yaw: -0.5, pitch: 0.15, dist: 3.2, min: 1.6, max: 8 },
    read: ['Year', 'Air pressure', 'Mean temperature', 'Sea', 'People'],
    ctl: [{ type: 'range', key: 's', label: 'Centuries of work', min: 0, max: 1, step: 0.001, value: 0.0, fmt: function (v) { return '+' + Math.round(v * 1000) + ' yr'; } },
          { type: 'range', key: 'spd', label: 'Spin', min: 0, max: 4, step: 0.05, value: 1, fmt: function (v) { return v.toFixed(2) + '×'; } },
          { type: 'toggle', key: 'towns', label: 'Towns at night', value: true }],
    frag: COMMON + 'uniform float s, spin, towns;\n' +
      'float H(vec3 n){ float h = fbm(n * 2.2) * 0.9 + 0.35 * fbm(n * 7.0 + 3.0) - 0.62;\n' +
      '  h -= 0.5 * smoothstep(-0.2, 0.55, n.y + 0.18 * fbm3(n * 3.0));\n' +                                  // the northern lowlands
      '  h += 0.55 * exp(-pow(length(n - normalize(vec3(-0.55, 0.12, 0.83))), 2.0) * 7.0);\n' +                 // Tharsis
      '  h -= 0.5 * exp(-pow(length(n - normalize(vec3(0.62, -0.62, 0.48))), 2.0) * 14.0);\n' +                 // Hellas
      '  h -= 0.25 * smoothstep(0.03, 0.0, abs(dot(n, normalize(vec3(0.15, 0.98, -0.1))) - 0.0)) * smoothstep(0.2, -0.3, n.z);\n' +   // a canyon
      '  return h; }\n' +
      'void main(){ vec3 rd = rayDir(gl_FragCoord.xy), ro = cam; vec3 L = normalize(vec3(0.85, 0.25, 0.45));\n' +
      '  vec3 col = stars(rd) * vec3(0.85, 0.9, 1.0); float wl = mix(-0.95, -0.12, smoothstep(0.25, 0.85, s));\n' +
      '  float air = smoothstep(0.05, 0.6, s), warm = smoothstep(0.15, 0.75, s), green = smoothstep(0.45, 1.0, s);\n' +
      '  vec2 h = sph(ro, rd, vec3(0), 1.0);\n' +
      '  float b = dot(-ro, rd), d = length(ro + rd * max(b, 0.0));\n' +
      '  vec3 sky = mix(vec3(0.8, 0.55, 0.35), vec3(0.35, 0.6, 1.0), air);\n' +
      '  if (h.x > 0.0) { vec3 p = ro + rd * h.x, n = normalize(p), q = rotY(spin) * n; float e = H(q);\n' +
      '    float dif = max(dot(n, L), 0.0), mu = max(dot(n, -rd), 0.0);\n' +
      '    vec3 rock = mix(vec3(0.42, 0.18, 0.09), vec3(0.78, 0.42, 0.22), fbm3(q * 9.0)) * (0.75 + 0.5 * smoothstep(-0.6, 0.4, e));\n' +
      '    float veg = green * smoothstep(wl + 0.32, wl + 0.02, e) * smoothstep(0.82, 0.45, abs(q.y)) * smoothstep(0.35, 0.6, fbm3(q * 6.0 + 4.0));\n' +
      '    vec3 land = mix(rock, mix(vec3(0.17, 0.3, 0.12), vec3(0.32, 0.36, 0.16), fbm3(q * 14.0)), veg * 0.9);\n' +
      '    float cap = smoothstep(mix(0.9, 0.975, warm), mix(0.93, 0.99, warm), abs(q.y) + 0.04 * fbm3(q * 10.0));\n' +
      '    land = mix(land, vec3(0.92, 0.92, 0.95), cap);\n' +
      '    vec3 c = land * (0.03 + dif);\n' +
      '    if (e < wl) { float dep = clamp((wl - e) * 3.0, 0.0, 1.0); vec3 sea = mix(vec3(0.05, 0.25, 0.32), vec3(0.01, 0.06, 0.16), dep);\n' +
      '      vec3 hv = normalize(L - rd); c = sea * (0.04 + dif) + vec3(1.0, 0.9, 0.8) * pow(max(dot(n, hv), 0.0), 120.0) * 1.4 * dif; }\n' +
      '    float cl = smoothstep(1.0 - 0.32 * air, 1.05, fbm(q * 3.5 + vec3(spin * 0.4, 0.0, 0.0)) + 0.22) * air * 0.8;\n' +   // clouds, as the air thickens
      '    c = mix(c, vec3(1.0) * (0.06 + dif), cl * 0.85);\n' +
      '    float night = smoothstep(0.08, -0.12, dot(n, L));\n' +
      '    float coast = smoothstep(0.1, 0.0, abs(e - wl)) * step(-0.9, wl) + smoothstep(0.4, 0.0, abs(q.y - 0.05)) * 0.5;\n' +
      '    float town = towns * smoothstep(0.08, 0.5, s) * night * step(0.78, noise(q * 70.0)) * smoothstep(0.55, 0.85, noise(q * 9.0)) * (0.4 + coast) * (1.0 - cl);\n' +
      '    c += vec3(1.0, 0.62, 0.3) * town * 1.8;\n' +
      '    c += sky * pow(1.0 - mu, 3.0) * (0.08 + 0.7 * air) * (0.2 + dif);\n' +
      '    col = c; }\n' +
      '  if (b > 0.0 && d > 1.0) col += sky * exp(-(d - 1.0) * mix(40.0, 14.0, air)) * (0.15 + 0.55 * air) * max(dot(normalize(ro + rd * b), L) + 0.4, 0.0);\n' +
      '  o = vec4(tone(col * 1.15), 1.0); }',
    tick: function (v) {
      var s = v.s, sm = function (a, b, x) { var k = Math.min(1, Math.max(0, (x - a) / (b - a))); return k * k * (3 - 2 * k); };
      var air = sm(0.05, 0.6, s), warm = sm(0.15, 0.75, s), sea = sm(0.25, 0.85, s);
      var kPa = 0.6 + (55 - 0.6) * Math.pow(air, 1.3), T = -63 + (63 + 4) * warm, pop = s < 0.06 ? 0 : Math.pow((s - 0.06) / 0.94, 2.2) * 2.4e8;
      return { 'Year': '+' + Math.round(s * 1000), 'Air pressure': kPa.toFixed(kPa < 10 ? 1 : 0) + ' kPa (' + (kPa / 101.3 * 100).toFixed(kPa < 10 ? 1 : 0) + '% of Earth)',
               'Mean temperature': (T > 0 ? '+' : '') + T.toFixed(0) + ' °C', 'Sea': Math.round(sea * 36) + '% of the surface', 'People': pop ? fmtBig(pop) : 'none yet' };
    }
  };

  S.earth = {
    cam: { yaw: 2.2, pitch: 0.25, dist: 3.4, min: 1.7, max: 9 },
    read: ['Year', 'Carbon dioxide', 'Warming, at equilibrium', 'Carbon taken back', 'Shade at L1'],
    ctl: [{ type: 'range', key: 'y', label: 'Years of repair', min: 0, max: 1, step: 0.001, value: 0, fmt: function (v) { return (2026 + Math.round(v * 100)) + ''; } },
          { type: 'range', key: 'shade', label: 'Sunlight shaded', min: 0, max: 2, step: 0.01, value: 0, fmt: function (v) { return v.toFixed(2) + '%'; } },
          { type: 'range', key: 'spd', label: 'Spin', min: 0, max: 4, step: 0.05, value: 1, fmt: function (v) { return v.toFixed(2) + '×'; } }],
    tex: '/assets/futures/land.png', N: 5000,
    frag: COMMON + 'uniform float y, shade, spin; uniform sampler2D land;\n' +
      'void main(){ vec3 rd = rayDir(gl_FragCoord.xy), ro = cam; vec3 L = normalize(vec3(-0.9, 0.18, -0.4));\n' +
      '  vec3 col = stars(rd) * vec3(0.85, 0.9, 1.0); float ice = smoothstep(0.0, 1.0, y);\n' +
      '  vec2 h = sph(ro, rd, vec3(0), 1.0); float b = dot(-ro, rd), d = length(ro + rd * max(b, 0.0));\n' +
      '  if (h.x > 0.0) { vec3 p = ro + rd * h.x, n = normalize(p), q = rotY(spin) * n;\n' +
      '    float lat = asin(clamp(q.y, -1.0, 1.0)), lon = atan(q.x, -q.z);\n' +
      '    float lm = texture(land, vec2(0.5 - lon / 6.2832, 0.5 - lat / 3.1416)).r; lm = smoothstep(0.4, 0.6, lm);\n' +
      '    float dif = max(dot(n, L), 0.0), mu = max(dot(n, -rd), 0.0), al = abs(lat) / 1.5708;\n' +
      '    vec3 green = mix(vec3(0.12, 0.28, 0.1), vec3(0.3, 0.33, 0.16), fbm3(q * 12.0));\n' +
      '    float desert = smoothstep(0.12, 0.2, al) * smoothstep(0.42, 0.3, al) * smoothstep(0.4, 0.6, fbm3(q * 4.0 + 2.0));\n' +
      '    desert *= 1.0 - 0.5 * ice;\n' +                                                                   // deserts give some ground back as the climate settles
      '    vec3 ground = mix(green, vec3(0.62, 0.48, 0.3), desert); ground = mix(ground, vec3(0.38, 0.36, 0.3), smoothstep(0.62, 0.78, al));\n' +
      '    float iceLine = mix(0.8, 0.7, ice) + 0.04 * fbm3(q * 8.0);\n' +                                      // the ice coming back south
      '    float sea_ice = smoothstep(iceLine + 0.06, iceLine + 0.1, al) * (q.y > 0.0 ? 1.0 : 0.85);\n' +
      '    float snow = smoothstep(iceLine - 0.02, iceLine + 0.04, al) * lm;\n' +
      '    vec3 hv = normalize(L - rd);\n' +
      '    vec3 sea = mix(vec3(0.01, 0.05, 0.14), vec3(0.02, 0.12, 0.25), fbm3(q * 6.0)) * (0.03 + dif) + vec3(1.0, 0.92, 0.8) * pow(max(dot(n, hv), 0.0), 140.0) * dif * 1.2;\n' +
      '    vec3 c = mix(sea, ground * (0.03 + dif), lm);\n' +
      '    c = mix(c, vec3(0.92, 0.95, 1.0) * (0.05 + dif), max(snow, sea_ice));\n' +
      '    float cl = smoothstep(0.52, 0.85, fbm(q * 3.2 + vec3(spin * 0.3, 0.0, t * 0.01)) + 0.08 * sin(lat * 5.0));\n' +
      '    c = mix(c, vec3(1.0) * (0.04 + dif * 1.05), cl * 0.9);\n' +
      '    float night = smoothstep(0.05, -0.15, dot(n, L)); c += vec3(1.0, 0.65, 0.3) * night * lm * (1.0 - desert) * smoothstep(0.72, 0.45, al) * step(0.82, noise(q * 90.0)) * smoothstep(0.55, 0.78, noise(q * 7.0)) * (1.0 - cl) * 1.4;\n' +
      '    c += vec3(0.3, 0.55, 1.0) * pow(1.0 - mu, 3.0) * (0.25 + dif) * 0.9;\n' +
      '    col = c * (1.0 - shade * 0.01 * 6.0); }\n' +                                                     // the shade, exaggerated six times so it can be seen
      '  if (b > 0.0 && d > 1.0) col += vec3(0.3, 0.55, 1.0) * exp(-(d - 1.0) * 26.0) * 0.8 * max(dot(normalize(ro + rd * b), L) + 0.3, 0.0);\n' +
      '  o = vec4(tone(col * 1.1), 1.0); }',
    vert: VPTS + 'uniform float shade, N;\n' +
      // the shade: a cloud of thin films far sunward (drawn much closer than the real 1.5 million km)
      'void main(){ float id = float(gl_VertexID); if (id / N > shade / 2.0) { gl_Position = vec4(2, 2, 2, 1); gl_PointSize = 0.0; vC = vec4(0); return; }\n' +
      '  vec3 L = normalize(vec3(-0.9, 0.18, -0.4)); vec3 u = normalize(cross(L, vec3(0, 1, 0))), w = cross(u, L);\n' +
      '  float a = h1(id * 1.3) * 6.2832, r = sqrt(h1(id * 2.9)) * 0.75; vec3 p = L * 4.2 + (u * cos(a) + w * sin(a)) * r + L * (h1(id * 4.4) - 0.5) * 0.1;\n' +
      '  if (!place(p, 3.0)) { vC = vec4(0); return; } float tw = 0.5 + 0.5 * sin(t * 2.0 + id);\n' +
      '  vC = vec4(vec3(0.6, 0.75, 1.0) * (0.35 + 0.65 * tw), 0.7); }',
    tick: function (v) {
      var ppm = 427 - (427 - 300) * smooth(v.y), F = 5.35 * Math.log(ppm / 280) - 1361 * 0.7 / 4 * v.shade / 100, dT = 0.81 * F;
      return { 'Year': String(2026 + Math.round(v.y * 100)), 'Carbon dioxide': ppm.toFixed(0) + ' ppm', 'Warming, at equilibrium': [(dT >= 0 ? '+' : '') + dT.toFixed(2) + ' °C', dT > 1.5],
               'Carbon taken back': fmtBig((427 - ppm) * 7.8 * 1e9) + ' t CO₂', 'Shade at L1': v.shade.toFixed(2) + '% of sunlight' };
    }
  };

  S.europa = {
    cam: { yaw: 0.9, pitch: 0.12, dist: 3.4, min: 1.6, max: 9 },
    read: ['Ice above the town', 'Ocean below', 'Radiation on the surface', 'Gravity', 'Surface'],
    ctl: [{ type: 'range', key: 'ice', label: 'Ice shell', min: 15, max: 25, step: 0.5, value: 20, fmt: function (v) { return v.toFixed(1) + ' km'; } },
          { type: 'range', key: 'town', label: 'Town depth', min: 0, max: 1, step: 0.001, value: 1, fmt: function (v) { return v < 0.02 ? 'on the ice' : (v > 0.98 ? 'at the ocean' : Math.round(v * 100) + '% down'); } },
          { type: 'range', key: 'spd', label: 'Spin', min: 0, max: 4, step: 0.05, value: 1, fmt: function (v) { return v.toFixed(2) + '×'; } }],
    frag: COMMON + 'uniform float spin;\n' +
      'void main(){ vec3 rd = rayDir(gl_FragCoord.xy), ro = cam; vec3 L = normalize(vec3(0.7, 0.2, 0.68));\n' +
      '  vec3 col = stars(rd) * vec3(0.85, 0.9, 1.0);\n' +
      // Jupiter, behind
      '  vec3 JC = vec3(-9.0, 2.2, -16.0); vec2 hj = sph(ro, rd, JC, 7.0);\n' +
      '  if (hj.x > 0.0) { vec3 n = normalize(ro + rd * hj.x - JC); vec3 q = rotY(t * 0.01) * n; float la = q.y + 0.03 * fbm(q * 6.0 + vec3(t * 0.01, 0, 0));\n' +
      '    float band = sin(la * 26.0) * 0.5 + 0.5; vec3 jc = mix(vec3(0.62, 0.45, 0.3), vec3(0.92, 0.85, 0.72), band); jc = mix(jc, vec3(0.75, 0.6, 0.45), fbm(q * 12.0) * 0.5);\n' +
      '    vec2 g = vec2(atan(q.x, q.z) - 0.6, (q.y + 0.38) * 2.6); jc = mix(jc, vec3(0.75, 0.3, 0.18), smoothstep(0.14, 0.08, length(g)) * 0.8);\n' +   // the Great Red Spot
      '    float dif = max(dot(n, L), 0.0); col = jc * (0.02 + dif) * 1.1 + vec3(0.9, 0.7, 0.5) * pow(1.0 - max(dot(n, -rd), 0.0), 4.0) * dif * 0.3; }\n' +
      '  vec2 h = sph(ro, rd, vec3(0), 1.0);\n' +
      '  if (h.x > 0.0) { vec3 p = ro + rd * h.x, n = normalize(p), q = rotY(spin) * n; float dif = max(dot(n, L), 0.0), mu = max(dot(n, -rd), 0.0);\n' +
      '    vec3 ice = mix(vec3(0.82, 0.85, 0.9), vec3(0.72, 0.6, 0.5), smoothstep(0.45, 0.75, fbm(q * 3.0)));\n' +
      '    float lin = 0.0; for (int k = 0; k < 22; k++){ float fk = float(k); vec3 ax = normalize(vec3(h1(fk * 3.1) - 0.5, h1(fk * 5.7) - 0.5, h1(fk * 7.3) - 0.5));\n' +   // the lineae: long arcs of cracked ridge, each a wavering great circle broken in places
    '      float dd = abs(dot(q, ax) + 0.05 * (fbm3(q * 2.5 + fk) - 0.5)); float w = 0.003 + 0.007 * h1(fk * 9.1);\n' +
    '      float on = smoothstep(0.3, 0.46, fbm3(q * 1.3 + fk * 4.0)); lin = max(lin, (smoothstep(w, 0.0, dd) * 0.9 + smoothstep(w * 2.6, w, dd) * 0.25) * on); }\n' +
      '    float chaos = smoothstep(0.62, 0.7, fbm(q * 5.0 + 9.0));\n' +
      '    ice = mix(ice, vec3(0.42, 0.2, 0.1), min(1.0, lin * 1.1)); ice = mix(ice, vec3(0.55, 0.38, 0.28), chaos * 0.6);\n' +
      '    vec3 c = ice * (0.02 + dif) + vec3(0.9, 0.95, 1.0) * pow(max(dot(n, normalize(L - rd)), 0.0), 40.0) * dif * 0.15;\n' +
      '    vec3 site = normalize(vec3(0.3, 0.25, 0.92)); float ds = length(q - site);\n' +                       // the town: its shafts glow through the ice at night
      '    float night = smoothstep(0.1, -0.1, dot(n, L));\n' +
      '    c += vec3(1.0, 0.25, 0.18) * (smoothstep(0.02, 0.0, ds) * 3.0 + exp(-ds * 60.0) * 0.6) * (0.3 + night);\n' +
      '    c += vec3(1.0, 0.6, 0.3) * night * step(0.86, noise(q * 160.0)) * smoothstep(0.08, 0.0, ds) * 2.0;\n' +
      '    col = c + vec3(0.5, 0.6, 0.8) * pow(1.0 - mu, 5.0) * 0.08; }\n' +
      '  o = vec4(tone(col * 1.2), 1.0); }',
    tick: function (v) {
      var above = v.ice * v.town;
      return { 'Ice above the town': above < 0.05 ? 'none: on the surface' : above.toFixed(1) + ' km', 'Ocean below': 'about 100 km deep',
               'Radiation on the surface': [above < 0.01 ? '≈ 5.4 Sv a day: deadly in hours' : 'shut out by the ice', above < 0.01],
               'Gravity': '0.13 g', 'Surface': '−160 °C' };
    },
    section: true
  };

  S.warp = {
    cam: { yaw: 2.86, pitch: 0.16, dist: 3.0, min: 1.4, max: 12 },
    read: ['Speed', 'To Proxima Centauri', 'To the galaxy’s centre', 'To Andromeda', 'Felt on board'],
    ctl: [{ type: 'range', key: 'v', label: 'Speed', min: -1, max: 3.5, step: 0.01, value: 1, fmt: function (v) { var c = Math.pow(10, v); return (c < 1 ? c.toFixed(2) : fmtBig(c)) + ' c'; } },
          { type: 'range', key: 'spd', label: 'Time', min: 0, max: 3, step: 0.05, value: 1, fmt: function (v) { return v.toFixed(2) + '×'; } }],
    frag: COMMON + 'uniform float v;\n' +
      'float sdE(vec3 p, vec3 r){ float k0 = length(p / r), k1 = length(p / (r * r)); return k0 * (k0 - 1.0) / k1; }\n' +
      'float sdT(vec3 p, vec2 t){ vec2 q = vec2(length(p.xy) - t.x, p.z); return length(q) - t.y; }\n' +
      'float ship(vec3 p){ float d = sdE(p - vec3(0, 0, 0.1), vec3(0.16, 0.1, 0.95));\n' +                      // the hull, nose towards +z
      '  d = min(d, sdE(p - vec3(0, 0.07, -0.15), vec3(0.08, 0.06, 0.35)));\n' +
      '  d = min(d, sdT(p - vec3(0, 0, -0.25), vec2(0.62, 0.025)));\n' +                                       // the ring that shapes the bubble
      '  d = min(d, max(abs(p.x) - 0.6, max(abs(p.y) - 0.012, abs(p.z + 0.25) - 0.03)));\n' +                    // the struts to it
      '  return d; }\n' +
      'void main(){ vec3 rd = rayDir(gl_FragCoord.xy), ro = cam; float w = smoothstep(0.0, 1.2, v);\n' +       // how hard the bubble is working: none below light speed
      '  vec3 Z = vec3(0, 0, 1); float R = 1.7;\n' +
      // the bubble: space bent at its wall, squeezed ahead and stretched behind, so the sky seen through it crowds forward
      '  vec2 hb = sph(ro, rd, vec3(0), R); vec3 sd = rd; float rim = 0.0;\n' +
      '  float bb = dot(-ro, rd); float dm = length(ro + rd * bb); rim = exp(-abs(dm - R) * 18.0) * w;\n' +
      '  if (hb.x > 0.0 || length(ro) < R) { sd = normalize(mix(rd, Z, w * 0.4 * smoothstep(R, R * 0.2, dm))); }\n' +
      '  float fwd = dot(sd, Z);\n' +
      // the sky: starlight streaming past, blue ahead and red behind
      '  vec3 col = vec3(0); float n = 1.0 + 9.0 * w;\n' +
      '  for (int i = 0; i < 10; i++){ float fi = float(i); if (fi >= n) break; vec3 q = normalize(sd - Z * fi * 0.012 * w * (1.0 - fwd * fwd + 0.15)); col += stars(rotY(t * 0.002) * q) / n * (1.0 + fi * 0.08); }\n' +
      '  vec3 tint = mix(vec3(1.0, 0.35, 0.25), vec3(0.45, 0.7, 1.0), smoothstep(-0.4, 0.6, fwd));\n' +
      '  col *= mix(vec3(1.0), tint, w) * (1.0 + w * 2.0 * smoothstep(0.8, 1.0, fwd));\n' +
      '  float ang = atan(sd.y, sd.x); float lines = pow(noise(vec3(ang * 40.0, 0.0, t * 0.3)), 8.0) * smoothstep(0.85, 0.99, fwd) * w * 1.5;\n' +   // the tunnel of light ahead
      '  col += vec3(0.6, 0.8, 1.0) * lines + vec3(0.3, 0.55, 1.0) * pow(max(fwd, 0.0), 160.0) * w * 0.9 + vec3(1.0, 0.25, 0.15) * pow(max(-fwd, 0.0), 60.0) * w * 0.5;\n' +
      '  col += mix(vec3(1.0, 0.2, 0.15), vec3(0.4, 0.7, 1.0), 0.5 + 0.5 * dot(normalize(ro + rd * bb), Z)) * rim * 0.7;\n' +
      // the ship, marched
      '  float tt = 0.0, hit = -1.0; for (int i = 0; i < 90; i++){ vec3 p = ro + rd * tt; float d = ship(p); if (d < 0.0015) { hit = tt; break; } tt += d; if (tt > 30.0) break; }\n' +
      '  if (hit > 0.0) { vec3 p = ro + rd * hit; vec2 e = vec2(0.0015, 0.0);\n' +
      '    vec3 nn = normalize(vec3(ship(p + e.xyy) - ship(p - e.xyy), ship(p + e.yxy) - ship(p - e.yxy), ship(p + e.yyx) - ship(p - e.yyx)));\n' +
      '    float fr = pow(1.0 - max(dot(nn, -rd), 0.0), 3.0); vec3 base = vec3(0.05, 0.05, 0.06);\n' +
      '    vec3 c = base * (0.3 + 0.7 * max(dot(nn, normalize(vec3(0.4, 0.8, 0.3))), 0.0));\n' +
      '    c += vec3(0.4, 0.7, 1.0) * max(nn.z, 0.0) * (0.15 + w * 0.6) + vec3(1.0, 0.25, 0.15) * max(-nn.z, 0.0) * (0.1 + w * 0.5);\n' +   // lit by the shifted sky
      '    c += vec3(0.8, 0.85, 1.0) * fr * 0.5;\n' +
      '    float ring = smoothstep(0.08, 0.0, abs(length(p.xy) - 0.62)) * smoothstep(0.06, 0.0, abs(p.z + 0.25));\n' +
      '    c += vec3(1.0, 0.18, 0.12) * ring * (0.25 + 0.9 * w) * (0.85 + 0.15 * sin(t * 12.0));\n' +
      '    col = c; }\n' +
      '  o = vec4(tone(col), 1.0); }',
    tick: function (v) {
      var c = Math.pow(10, v.v), ly = function (d) { return fmtT(d / c); };
      return { 'Speed': [(c < 1 ? c.toFixed(2) : fmtBig(c)) + ' × light', c > 1], 'To Proxima Centauri': ly(4.24), 'To the galaxy’s centre': ly(26000),
               'To Andromeda': ly(2.5e6), 'Felt on board': c > 1 ? 'nothing: the ship sits still in its bubble' : 'ordinary flight' };
    }
  };
  function fmtT(y) { if (y < 1 / 365.25 / 24) return Math.max(1, Math.round(y * 365.25 * 24 * 60)) + ' minutes'; if (y < 2 / 365.25) return (y * 365.25 * 24).toFixed(1) + ' hours'; if (y < 1) return Math.round(y * 365.25) + ' days'; return (y < 10 ? y.toFixed(1) : fmtBig(y)) + ' years'; }

  // ---------------------------------------------------------------- helpers
  function smooth(x) { x = Math.min(1, Math.max(0, x)); return x * x * (3 - 2 * x); }
  function fmtBig(n) {
    if (!isFinite(n)) return '∞';
    var u = [[1e24, ' septillion'], [1e21, ' sextillion'], [1e18, ' quintillion'], [1e15, ' quadrillion'], [1e12, ' trillion'], [1e9, ' billion'], [1e6, ' million'], [1e3, ',000']];
    if (n >= 1e6) for (var i = 0; i < u.length; i++) if (n >= u[i][0]) return (n / u[i][0]).toFixed(n / u[i][0] < 10 ? 1 : 0) + u[i][1];
    return Math.round(n).toLocaleString('en-GB');
  }
  function fmtSI(n, unit) {
    var p = [[1e24, 'Y'], [1e21, 'Z'], [1e18, 'E'], [1e15, 'P'], [1e12, 'T'], [1e9, 'G'], [1e6, 'M'], [1e3, 'k']];
    if (n < 1) return '0 ' + unit;
    for (var i = 0; i < p.length; i++) if (n >= p[i][0]) return (n / p[i][0]).toFixed(n / p[i][0] < 10 ? 2 : 0) + ' ' + p[i][1] + unit;
    return n.toFixed(0) + ' ' + unit;
  }
  function fmtYears(y) { return y > 1e9 ? fmtBig(y) + ' years' : y > 1e6 ? (y / 1e6).toFixed(1) + ' million years' : fmtBig(y) + ' years'; }

  function instrument(fig, spec) {   // the site's instrument: read-outs above, controls below (as figs.js makes them)
    var top = document.createElement('div'); top.className = 's-ins'; var cells = {};
    spec.read.forEach(function (r) { var d = document.createElement('div'); d.className = 's-ro'; var k = document.createElement('span'); k.textContent = r; var v = document.createElement('b'); v.textContent = '–'; d.appendChild(k); d.appendChild(v); top.appendChild(d); cells[r] = v; });
    fig.insertBefore(top, fig.firstChild);
    var vals = {}, ctl = document.createElement('div'); ctl.className = 's-ctl';
    spec.ctl.forEach(function (c) {
      vals[c.key] = c.value;
      if (c.type === 'range') {
        var lab = document.createElement('label'), sp = document.createElement('span'), inp = document.createElement('input'), out = document.createElement('output');
        sp.textContent = c.label; inp.type = 'range'; inp.min = c.min; inp.max = c.max; inp.step = c.step; inp.value = c.value;
        var show = function () { out.textContent = c.fmt ? c.fmt(+inp.value) : inp.value; };
        inp.addEventListener('input', function () { vals[c.key] = +inp.value; show(); });
        c.el = inp; c.show = show;
        lab.appendChild(sp); lab.appendChild(inp); lab.appendChild(out); ctl.appendChild(lab); show();
      } else {
        var b = document.createElement('button'); b.type = 'button'; b.textContent = c.label; b.setAttribute('aria-pressed', c.value ? 'true' : 'false');
        b.addEventListener('click', function () { vals[c.key] = !vals[c.key]; b.setAttribute('aria-pressed', vals[c.key] ? 'true' : 'false'); });
        ctl.appendChild(b);
      }
    });
    var cap = fig.querySelector('figcaption'); fig.insertBefore(ctl, cap || null);
    var last = 0;
    return { v: vals, set: function (o) { var now = performance.now(); if (now - last < 120) return; last = now;
      for (var k in o) { var c = cells[k]; if (!c) continue; var val = o[k], red = false; if (Array.isArray(val)) { red = val[1]; val = val[0]; } if (c.textContent !== String(val)) c.textContent = val; c.classList.toggle('s-r', !!red); } } };
  }

  // the section through Europa's shell, drawn beside the globe
  function section(cv, v) {
    var g = cv.getContext('2d'), W = cv.width, H = cv.height, dpr = W / cv.clientWidth;
    g.clearRect(0, 0, W, H);
    var top = H * 0.08, total = 140, scale = (H * 0.86) / total, iceH = v.ice * scale, oceanH = 100 * scale;
    var x0 = W * 0.2, x1 = W * 0.6;
    g.fillStyle = '#000'; g.fillRect(0, 0, W, top);
    var gi = g.createLinearGradient(0, top, 0, top + iceH); gi.addColorStop(0, '#d9dde4'); gi.addColorStop(1, '#7d8a99'); g.fillStyle = gi; g.fillRect(x0, top, x1 - x0, iceH);
    var go = g.createLinearGradient(0, top + iceH, 0, top + iceH + oceanH); go.addColorStop(0, '#0b2a44'); go.addColorStop(1, '#020a14'); g.fillStyle = go; g.fillRect(x0, top + iceH, x1 - x0, oceanH);
    g.fillStyle = '#2a1a12'; g.fillRect(x0, top + iceH + oceanH, x1 - x0, H - (top + iceH + oceanH));
    // the shaft and the town
    var ty = top + iceH * v.town, cx = (x0 + x1) / 2;
    g.strokeStyle = '#FF2A2A'; g.lineWidth = 2 * dpr; g.beginPath(); g.moveTo(cx, top); g.lineTo(cx, ty); g.stroke();
    g.fillStyle = '#FF2A2A'; g.fillRect(cx - 18 * dpr, ty - 6 * dpr, 36 * dpr, 12 * dpr);
    g.shadowColor = '#FF2A2A'; g.shadowBlur = 16 * dpr; g.fillRect(cx - 18 * dpr, ty - 6 * dpr, 36 * dpr, 12 * dpr); g.shadowBlur = 0;
    g.font = (11 * dpr) + 'px ' + (getComputedStyle(document.body).getPropertyValue('--mono') || 'monospace'); g.fillStyle = 'rgba(241,238,234,.85)'; g.textBaseline = 'middle';
    g.fillText('Surface −160 °C', x1 + 8 * dpr, top); g.fillText('Ice ' + v.ice.toFixed(1) + ' km', x1 + 8 * dpr, top + iceH / 2);
    g.fillText('Ocean ≈ 100 km', x1 + 8 * dpr, top + iceH + oceanH / 2); g.fillText('Rock', x1 + 8 * dpr, top + iceH + oceanH + 12 * dpr);
    g.textAlign = 'right'; g.fillStyle = '#FF2A2A'; g.fillText('Town', x0 - 8 * dpr, ty); g.textAlign = 'left';
    g.strokeStyle = 'rgba(241,238,234,.35)'; g.lineWidth = 1 * dpr; g.strokeRect(x0, top, x1 - x0, H - top - 2);
  }

  // ---------------------------------------------------------------- the stage
  function start(fig) {
    var name = fig.getAttribute('data-fx'), sc = S[name]; if (!sc) return;
    var cv = fig.querySelector('canvas.fx-gl'), gl = null;
    try { gl = cv.getContext('webgl2', { antialias: false, alpha: false, preserveDrawingBuffer: true }); } catch (e) {}
    if (!gl) { fig.classList.add('fx-nogl'); return; }
    function sh(type, src) { var x = gl.createShader(type); gl.shaderSource(x, src); gl.compileShader(x); if (!gl.getShaderParameter(x, gl.COMPILE_STATUS)) { console.error(gl.getShaderInfoLog(x)); throw new Error('shader'); } return x; }
    function prog(v, f) { var p = gl.createProgram(); gl.attachShader(p, sh(gl.VERTEX_SHADER, v)); gl.attachShader(p, sh(gl.FRAGMENT_SHADER, f)); gl.bindAttribLocation(p, 0, 'p'); gl.linkProgram(p); var u = {}; p.u = function (n) { return n in u ? u[n] : (u[n] = gl.getUniformLocation(p, n)); }; return p; }
    var P, Q;
    try { P = prog(VQUAD, sc.frag); if (sc.vert) Q = prog(sc.vert, FPTS); } catch (e) { fig.classList.add('fx-nogl'); return; }
    var vao = gl.createVertexArray(); gl.bindVertexArray(vao);
    var buf = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, buf); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 1, -1, -1, 1, 1, 1]), gl.STATIC_DRAW);
    gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 0, 0);
    var empty = gl.createVertexArray();
    var tex = null;
    if (sc.tex) { tex = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, tex); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, 1, 1, 0, gl.RGBA, gl.UNSIGNED_BYTE, new Uint8Array([0, 0, 0, 255]));
      var im = new Image(); im.onload = function () { gl.bindTexture(gl.TEXTURE_2D, tex); gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, im); gl.generateMipmap(gl.TEXTURE_2D);
        gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.REPEAT); }; im.src = sc.tex; }
    var ins = instrument(fig, sc), v = ins.v;
    var sec = sc.section ? fig.querySelector('canvas.fx-sec') : null;
    var c = { yaw: sc.cam.yaw, pitch: sc.cam.pitch, dist: sc.cam.dist }, tc = { yaw: c.yaw, pitch: c.pitch, dist: c.dist };
    var drag = null;
    cv.addEventListener('pointerdown', function (e) { drag = { x: e.clientX, y: e.clientY }; cv.setPointerCapture(e.pointerId); idle = 0; });
    cv.addEventListener('pointermove', function (e) { if (!drag) return; tc.yaw -= (e.clientX - drag.x) * 0.006; tc.pitch = Math.max(-1.3, Math.min(1.3, tc.pitch + (e.clientY - drag.y) * 0.005)); drag.x = e.clientX; drag.y = e.clientY; });
    cv.addEventListener('pointerup', function () { drag = null; });
    cv.addEventListener('wheel', function (e) { if (!e.ctrlKey && !fig.matches(':hover')) return; e.preventDefault(); tc.dist = Math.max(sc.cam.min, Math.min(sc.cam.max, tc.dist * Math.exp(e.deltaY * 0.0012))); }, { passive: false });
    var W = 0, H = 0;
    function size() { var r = cv.getBoundingClientRect(), d = Math.min(1.75, devicePixelRatio || 1); var px = r.width * r.height * d * d, k = px > 2.4e6 ? Math.sqrt(2.4e6 / px) : 1; W = Math.max(2, r.width * d * k | 0); H = Math.max(2, r.height * d * k | 0); cv.width = W; cv.height = H;
      if (sec) { var rs = sec.getBoundingClientRect(); sec.width = rs.width * d | 0; sec.height = rs.height * d | 0; } }
    size(); addEventListener('resize', size);
    var run = false, t = 0, spin = 0, yr = 0, last = 0, idle = 0;
    function frame(now) {
      if (!run) return;
      var dt = Math.min(0.05, (now - (last || now)) / 1000); last = now; idle += dt;
      var spd = (v.spd == null ? 1 : v.spd) * (STILL ? 0.1 : 1);
      t += dt * spd; spin += dt * 0.06 * spd; yr += dt * 0.18 * spd;
      if (!drag && idle > 4 && !STILL) tc.yaw += dt * 0.025;   // a slow turn when left alone
      c.yaw += (tc.yaw - c.yaw) * 0.12; c.pitch += (tc.pitch - c.pitch) * 0.12; c.dist += (tc.dist - c.dist) * 0.12;
      var cp = Math.cos(c.pitch), pos = [c.dist * cp * Math.sin(c.yaw), c.dist * Math.sin(c.pitch), c.dist * cp * Math.cos(c.yaw)];
      var f = norm([-pos[0], -pos[1], -pos[2]]), r = norm(cross(f, [0, 1, 0])), u = cross(r, f), tanf = Math.tan(0.42);
      gl.viewport(0, 0, W, H);
      function common(p) { gl.useProgram(p); gl.uniform2f(p.u('res'), W, H); gl.uniform1f(p.u('t'), t); gl.uniform3fv(p.u('cam'), pos); gl.uniform3fv(p.u('cR'), r); gl.uniform3fv(p.u('cU'), u); gl.uniform3fv(p.u('cF'), f); gl.uniform1f(p.u('tanf'), tanf);
        for (var k in v) gl.uniform1f(p.u(k), typeof v[k] === 'boolean' ? (v[k] ? 1 : 0) : v[k]);
        gl.uniform1f(p.u('spin'), spin); gl.uniform1f(p.u('yr'), yr); if (sc.N) gl.uniform1f(p.u('N'), sc.N); }
      gl.disable(gl.BLEND); common(P); if (tex) { gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, tex); gl.uniform1i(P.u('land'), 0); }
      gl.uniform1f(P.u('towns'), v.towns ? 1 : 0);
      gl.bindVertexArray(vao); gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4);
      if (Q) {
        gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA); common(Q);
        var n = sc.N;
        if (name === 'belt') { var NA = 40000, sh = ships(v.rate); gl.uniform1f(Q.u('NA'), NA); gl.uniform1f(Q.u('ships'), sh); n = NA + sh * 10; }
        gl.bindVertexArray(empty); gl.drawArrays(gl.POINTS, 0, n);
      }
      ins.set(sc.tick(v));
      if (sec) section(sec, v);
      requestAnimationFrame(frame);
    }
    new IntersectionObserver(function (es) { var vis = es[0].isIntersecting; if (vis && !run) { run = true; last = 0; requestAnimationFrame(frame); } else if (!vis) run = false; }, { rootMargin: '100px' }).observe(fig);
    document.addEventListener('visibilitychange', function () { if (document.hidden) run = false; });
  }
  function norm(a) { var l = Math.hypot(a[0], a[1], a[2]) || 1; return [a[0] / l, a[1] / l, a[2] / l]; }
  function cross(a, b) { return [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]; }

  Array.prototype.forEach.call(document.querySelectorAll('figure.fx[data-fx]'), start);
})();

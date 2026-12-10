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
    'mat3 rotZ(float a){ float c = cos(a), s = sin(a); return mat3(c, s, 0, -s, c, 0, 0, 0, 1); }\n' +
    'vec3 ll(float la, float lo){ la = radians(la); lo = radians(lo); return vec3(-cos(la) * sin(lo), sin(la), -cos(la) * cos(lo)); }\n' +   // latitude, east longitude to a unit vector (the convention the Earth's map uses)
    'vec3 tone(vec3 c){ c = max(c, 0.0); c = (c * (2.51 * c + 0.03)) / (c * (2.43 * c + 0.59) + 0.14); return pow(clamp(c, 0.0, 1.0), vec3(1.0 / 2.2)); }\n';

  var VQUAD = HEAD + 'in vec2 p; void main(){ gl_Position = vec4(p, 0.0, 1.0); }';
  // points: the scene's vertex shader computes each body's position from its index; this projects it
  var VPTS = HEAD + 'uniform vec2 res; uniform float t; uniform vec3 cam, cR, cU, cF; uniform float tanf;\n' +
    'float h1(float n){ return fract(sin(n) * 43758.5453123); }\n' +
    'mat3 rotY(float a){ float c = cos(a), s = sin(a); return mat3(c, 0, -s, 0, 1, 0, s, 0, c); }\n' +
    'mat3 rotX(float a){ float c = cos(a), s = sin(a); return mat3(1, 0, 0, 0, c, s, 0, -s, c); }\n' +
    'mat3 rotZ(float a){ float c = cos(a), s = sin(a); return mat3(c, s, 0, -s, c, 0, 0, 0, 1); }\n' +
    'float kepE(float M, float e){ float E = M; for (int i = 0; i < 6; i++) E -= (E - e * sin(E) - M) / (1.0 - e * cos(E)); return E; }\n' +   // Kepler's equation, by Newton's method
    'float sphHit(vec3 ro, vec3 rd, vec3 c, float r){ vec3 oc = ro - c; float b = dot(oc, rd), q = dot(oc, oc) - r * r, h = b * b - q; return h < 0.0 ? -1.0 : -b - sqrt(h); }\n' +
    'bool place(vec3 p, float size){ vec3 v = p - cam; float z = dot(v, cF); if (z < 0.05) { gl_Position = vec4(2, 2, 2, 1); gl_PointSize = 0.0; return false; }\n' +
    '  float a = res.x / res.y; gl_Position = vec4(dot(v, cR) / (z * tanf * a), dot(v, cU) / (z * tanf), clamp(z / 3000.0, 0.0, 1.0) * 2.0 - 1.0, 1.0);\n' +
    '  gl_PointSize = clamp(size * res.y / (z * tanf * 900.0), 1.0, 14.0); return true; }\n' +
    'out vec4 vC;\n';
  var FPTS = HEAD + 'in vec4 vC; out vec4 o; void main(){ vec2 q = gl_PointCoord - 0.5; float d = max(abs(q.x), abs(q.y)); float e = smoothstep(0.5, 0.3, d); o = vec4(vC.rgb * vC.a * e, vC.a * e); }';

  // ---------------------------------------------------------------- the scenes
  var S = {};

  // world-space helpers shared with the labels (the same conventions as the shaders)
  function ll(la, lo) { la *= Math.PI / 180; lo *= Math.PI / 180; return [-Math.cos(la) * Math.sin(lo), Math.sin(la), -Math.cos(la) * Math.cos(lo)]; }
  function rY(a, v) { var c = Math.cos(a), s = Math.sin(a); return [c * v[0] + s * v[2], v[1], -s * v[0] + c * v[2]]; }
  function rZ(a, v) { var c = Math.cos(a), s = Math.sin(a); return [c * v[0] - s * v[1], s * v[0] + c * v[1], v[2]]; }
  function body(tilt, spin, la, lo) { return rZ(tilt, rY(-spin, ll(la, lo))); }   // a point on a tilted, turning globe, in world space
  function sc3(v, k) { return [v[0] * k, v[1] * k, v[2] * k]; }
  var AU_RS = 215.03;   // one astronomical unit in solar radii

  S.dyson = {
    cam: { yaw: 0.7, pitch: 0.32, dist: 7.5, min: 2.4, max: 16 }, camReal: { dist: 620, min: 120, max: 1400 },
    read: ['Built', 'Power caught', 'Times humanity’s use', 'Mass used', 'Orbits'],
    ctl: [{ type: 'range', key: 'c', label: 'Swarm built', min: 0, max: 1, step: 0.001, value: 0.22, fmt: function (v) { return (v * 100).toFixed(1) + '%'; } },
          { type: 'range', key: 'spd', label: 'Time', min: 0, max: 4, step: 0.05, value: 1, fmt: function (v) { return v.toFixed(2) + '×'; } },
          { type: 'toggle', key: 'real', label: 'True distances', value: false },
          { type: 'toggle', key: 'lab', label: 'Labels', value: true }],
    N: 60000,
    frag: COMMON + 'uniform float c;\n' +
      'void main(){ vec3 rd = rayDir(gl_FragCoord.xy), ro = cam; float bright = 1.0 - 0.82 * c;\n' +
      '  vec3 col = stars(rd) * vec3(0.85, 0.9, 1.0) * (1.0 - 0.5 * c);\n' +
      '  float b = dot(-ro, rd); vec3 cp = ro + rd * max(b, 0.0); float d = length(cp);\n' +
      '  if (b > 0.0) { vec3 n = normalize(cp); float st = fbm3(n * 3.0 + vec3(0.0, t * 0.03, 0.0));\n' +
      '    float glow = exp(-(d - 1.0) * 2.4) * (0.35 + 0.5 * st) + exp(-(d - 1.0) * 14.0) * 1.4;\n' +      // the corona
      '    col += vec3(1.0, 0.5, 0.22) * glow * bright; }\n' +
      '  vec2 h = sph(ro, rd, vec3(0), 1.0);\n' +
      '  if (h.x > 0.0) { vec3 p = ro + rd * h.x, n = normalize(p); float mu = max(dot(n, -rd), 0.0);\n' +
      '    vec3 q = rotY(t * 0.02) * n; float g = fbm(q * 22.0 + t * 0.05) * 0.7 + fbm(q * 60.0 - t * 0.08) * 0.3;\n' +   // granulation
      '    float spot = smoothstep(0.66, 0.72, fbm3(q * 3.5 + 11.0)) * smoothstep(0.6, 0.2, abs(q.y));\n' +              // sunspots keep to low latitudes
      '    vec3 s = mix(vec3(1.0, 0.36, 0.08), vec3(1.0, 0.86, 0.55), smoothstep(0.35, 0.75, g)); s *= 1.0 - 0.85 * spot;\n' +
      '    col = s * (0.4 + 0.6 * mu) * 2.6 * bright + col * 0.15; }\n' +                                                    // limb darkening, I = I0 (0.4 + 0.6 mu)
      '  o = vec4(tone(col), 1.0); }',
    vert: VPTS + 'uniform float c, N, yr, real;\n' +
      'void main(){ float id = float(gl_VertexID); if (id / N > c) { gl_Position = vec4(2, 2, 2, 1); gl_PointSize = 0.0; vC = vec4(0); return; }\n' +
      '  float a = h1(id * 1.37), b = h1(id * 7.13 + 3.0), e = h1(id * 3.31 + 9.0), f = h1(id * 11.7 + 1.0);\n' +
      '  float shell = floor(a * 7.0), au = 0.39 + shell * 0.1 + b * 0.01;\n' +                                   // seven shells from Mercury’s orbit (0.39 AU) to 0.99 AU
      '  float r = mix(1.65 + shell * 0.2 + b * 0.05, au * 215.03, real);\n' +                                   // drawn compressed, or at the true distance
      '  float ring = floor(e * 24.0); float inc = (ring / 24.0 - 0.5) * 3.0 + (f - 0.5) * 0.04; float node = ring * 0.77 + shell * 0.4;\n' +
      '  float ph = h1(id * 5.9) * 6.2832 + yr * 6.2832 / pow(au, 1.5);\n' +                                   // Kepler’s third law: period in years = (a in AU)^1.5
      '  vec3 p = rotY(node) * rotX(inc) * vec3(cos(ph) * r, 0.0, sin(ph) * r);\n' +
      '  vec3 toC = normalize(cam - p); float hid = sphHit(cam, -toC, vec3(0), 1.0); if (hid > 0.0 && hid < length(cam - p)) { gl_Position = vec4(2, 2, 2, 1); gl_PointSize = 0.0; vC = vec4(0); return; }\n' +
      '  if (!place(p, mix(9.0, 120.0, real))) { vC = vec4(0); return; }\n' +
      '  vec3 toS = -normalize(p); float face = dot(toC, toS); float glint = pow(max(face, 0.0), 6.0);\n' +
      '  vC = face > 0.0 ? vec4(mix(vec3(0.75, 0.45, 0.2), vec3(1.0, 0.85, 0.6), glint) * (0.5 + 1.5 * glint), 0.95) : vec4(0.04, 0.012, 0.01, 0.92); }',
    tick: function (v) {
      var L = 3.828e26, use = 19.7e12, area1au = 4 * Math.PI * Math.pow(1.496e11, 2), merc = 3.301e23, P = v.c * L;
      return { 'Built': (v.c * 100).toFixed(1) + '%', 'Power caught': fmtSI(P, 'W'), 'Times humanity’s use': [fmtBig(P / use) + '×', true],
               'Mass used': (v.c * area1au / merc * 100).toFixed(1) + '% of Mercury', 'Orbits': '0.39–0.99 AU · 88 to 361 days' };
    },
    labels: function (v, st) {
      var R = v.real, out = [{ p: [0, 1.05, 0], t: 'The Sun', s: '1.39 million km across · surface 5,772 K' }];
      var ri = R ? 0.39 * AU_RS : 1.65, ro = R ? 0.99 * AU_RS : 2.9;
      out.push({ p: [ri, 0, 0], t: 'Inner shell', s: R ? '0.39 AU · a year of 88 days' : 'drawn at 1.7 solar radii; really 0.39 AU (84)' });
      out.push({ p: [-ro * 0.7, ro * 0.7, 0], t: 'Outer shell', s: R ? '0.99 AU · 361 days' : 'really 0.99 AU (213 solar radii)' });
      var am = st.yr * 6.2832 / 0.2408, rm = R ? 0.387 * AU_RS : 1.5;
      out.push({ p: [Math.cos(am) * rm, 0, Math.sin(am) * rm], t: 'Mercury', s: 'the quarry · 0.39 AU', red: true, dot: true });
      if (R) { var ae = st.yr * 6.2832; out.push({ p: [Math.cos(ae) * AU_RS, 0, Math.sin(ae) * AU_RS], t: 'Earth', s: '1 AU', dot: true }); }
      return out;
    }
  };

  // the named bodies of the belt: semi-major axis (AU), period (years), starting angle
  var BELT_BODIES = [['Ceres', 2.77, 4.60, 0.6, 'largest body in the belt · 939 km'], ['Vesta', 2.36, 3.63, 2.4, '525 km · a stony-iron world'], ['16 Psyche', 2.92, 4.99, 4.1, '226 km · mostly iron and nickel']];
  S.belt = {
    cam: { yaw: 0.4, pitch: 0.95, dist: 13.5, min: 3, max: 30 },
    read: ['Delivered', 'World steel, for scale', 'Freighters', 'Psyche alone would last', 'One trip'],
    ctl: [{ type: 'range', key: 'rate', label: 'Metal brought in', min: 6, max: 11, step: 0.01, value: 9.3, fmt: function (v) { return fmtBig(Math.pow(10, v)) + ' t/yr'; } },
          { type: 'range', key: 'spd', label: 'Time', min: 0, max: 4, step: 0.05, value: 1, fmt: function (v) { return v.toFixed(2) + '×'; } },
          { type: 'toggle', key: 'lab', label: 'Labels', value: true }],
    N: 46000,
    frag: COMMON + 'uniform float yr;\n' +
      'float ring(vec3 q, float R, float w){ float r = length(q.xz); return exp(-abs(r - R) / w); }\n' +
      'void main(){ vec3 rd = rayDir(gl_FragCoord.xy), ro = cam; vec3 col = stars(rd) * vec3(0.8, 0.85, 1.0);\n' +
      '  float b = dot(-ro, rd); float d = length(ro + rd * max(b, 0.0)); if (b > 0.0) col += vec3(1.0, 0.7, 0.4) * (exp(-d * 9.0) * 3.0 + exp(-d * 1.6) * 0.18);\n' +
      '  if (abs(rd.y) > 1e-4) { float tp = -ro.y / rd.y; if (tp > 0.0) { vec3 q = ro + rd * tp; float w = 0.006 * tp;\n' +
      '    col += vec3(0.35, 0.55, 0.9) * ring(q, 1.0, w) * 0.5 + vec3(0.9, 0.4, 0.25) * ring(q, 1.524, w) * 0.35 + vec3(0.9, 0.75, 0.55) * ring(q, 5.203, w) * 0.4;\n' +
      // one freighter route drawn whole: a Hohmann transfer from 2.7 AU, the Sun at its focus: r = a(1 - e²) / (1 + e cos(θ - ω))
      '    float th = atan(q.z, q.x), aT = 1.85, eT = 0.4595, rr = aT * (1.0 - eT * eT) / (1.0 + eT * cos(th - 0.6));\n' +
      '    col += vec3(1.0, 0.16, 0.16) * exp(-abs(length(q.xz) - rr) / w) * 0.45 * step(0.5, fract(th * 18.0));\n' +
      '    col += vec3(0.9) * (exp(-abs(length(q.xz) - 2.50) / w) + exp(-abs(length(q.xz) - 2.82) / w) + exp(-abs(length(q.xz) - 2.95) / w)) * 0.05 * step(0.6, fract(th * 40.0)); } }\n' +   // the three main Kirkwood gaps, dotted
      '  vec3 E = vec3(cos(yr * 6.2832), 0.0, sin(yr * 6.2832)) * 1.0, M = vec3(cos(yr * 6.2832 / 1.881 + 2.0), 0.0, sin(yr * 6.2832 / 1.881 + 2.0)) * 1.524, J = vec3(cos(yr * 6.2832 / 11.86 + 4.0), 0.0, sin(yr * 6.2832 / 11.86 + 4.0)) * 5.203;\n' +
      '  for (int k = 0; k < 6; k++){ vec3 P; float r; vec3 cc;\n' +
      '    if (k == 0) { P = E; r = 0.07; cc = vec3(0.4, 0.65, 1.0); } else if (k == 1) { P = M; r = 0.06; cc = vec3(1.0, 0.45, 0.25); } else if (k == 2) { P = J; r = 0.22; cc = vec3(1.0, 0.8, 0.6); }\n' +
      '    else { float A = k == 3 ? 2.77 : (k == 4 ? 2.36 : 2.92), T = k == 3 ? 4.60 : (k == 4 ? 3.63 : 4.99), ph = k == 3 ? 0.6 : (k == 4 ? 2.4 : 4.1); P = vec3(cos(yr * 6.2832 / T + ph), 0.0, sin(yr * 6.2832 / T + ph)) * A; r = 0.035; cc = k == 5 ? vec3(1.0, 0.35, 0.3) : vec3(0.85, 0.82, 0.78); }\n' +
      '    vec2 h = sph(ro, rd, P, r); if (h.x > 0.0) { vec3 n = normalize(ro + rd * h.x - P); col = cc * (0.08 + max(dot(n, normalize(-P)), 0.0)) * 1.4; }\n' +
      '    float bb = dot(P - ro, rd); if (bb > 0.0) { float dd = length(ro + rd * bb - P); col += cc * exp(-dd / (r * 1.6)) * 0.25; } }\n' +
      '  o = vec4(tone(col), 1.0); }',
    vert: VPTS + 'uniform float yr, ships, NA;\n' +
      'void main(){ float id = float(gl_VertexID);\n' +
      '  if (id < NA) { float a = h1(id * 1.91), b = h1(id * 4.7 + 2.0), e = h1(id * 9.1 + 5.0);\n' +
      '    float r = 2.06 + a * 1.24; if (abs(r - 2.50) < 0.035 || abs(r - 2.82) < 0.022 || abs(r - 2.95) < 0.022) r += 0.06;\n' +   // the Kirkwood gaps: 3:1, 5:2 and 7:3 resonances with Jupiter
      '    float ph = b * 6.2832 + yr * 6.2832 * pow(r, -1.5); float inc = (e - 0.5) * 0.32;\n' +
      '    vec3 p = vec3(cos(ph) * r, sin(ph + b * 9.0) * r * inc * 0.5, sin(ph) * r);\n' +
      '    if (!place(p, 2.2 + pow(h1(id * 3.3), 30.0) * 10.0)) { vC = vec4(0); return; }\n' +
      '    vC = vec4(vec3(0.72, 0.68, 0.62) * (0.35 + 0.65 * h1(id * 2.2)), 0.85); return; }\n' +
      // freighters on true Hohmann ellipses: out from aphelion r0 to perihelion at 1 AU, position from Kepler’s equation
      '  float k = floor((id - NA) / 10.0), j = mod(id - NA, 10.0); if (k >= ships) { gl_Position = vec4(2, 2, 2, 1); gl_PointSize = 0.0; vC = vec4(0); return; }\n' +
      '  float r0 = 2.3 + h1(k * 3.1) * 0.8, aT = (r0 + 1.0) / 2.0, eT = (r0 - 1.0) / (r0 + 1.0), T = 0.5 * pow(aT, 1.5), cyc = T + 0.35;\n' +
      '  float s = fract(yr / cyc + h1(k * 1.7)) * cyc / T - j * 0.004;\n' +
      '  if (s < 0.0 || s > 1.0) { gl_Position = vec4(2, 2, 2, 1); gl_PointSize = 0.0; vC = vec4(0); return; }\n' +
      '  float E = kepE(3.14159265 + s * 3.14159265, eT); float r = aT * (1.0 - eT * cos(E));\n' +
      '  float nu = 2.0 * atan(sqrt((1.0 + eT) / (1.0 - eT)) * tan(E * 0.5)); float w = h1(k * 7.7) * 6.2832;\n' +
      '  vec3 p = vec3(cos(w + nu) * r, 0.0, sin(w + nu) * r); if (!place(p, j < 0.5 ? 6.0 : 3.5)) { vC = vec4(0); return; }\n' +
      '  vC = vec4(vec3(1.0, 0.2, 0.18) * (j < 0.5 ? 2.2 : 1.0), 1.0 - j / 10.0); }',
    tick: function (v) {
      var t = Math.pow(10, v.rate), steel = 1.89e9, psyche = 2.29e19 / 1000;
      return { 'Delivered': fmtBig(t) + ' t a year', 'World steel, for scale': [(t / steel).toFixed(t / steel < 10 ? 2 : 0) + '× a year’s', t > steel],
               'Freighters': fmtBig(ships(v.rate)), 'Psyche alone would last': fmtYears(psyche / t), 'One trip': '1.26 yr · Δv 4.8 + 6.2 km/s' };
    },
    labels: function (v, st) {
      var y = st.yr, P = function (a, T, ph) { var g = y * 6.2832 / T + ph; return [Math.cos(g) * a, 0, Math.sin(g) * a]; };
      var out = [{ p: [0, 0.12, 0], t: 'The Sun' },
        { p: P(1, 1, 0), t: 'Earth', s: '1.00 AU · 1 year', dot: false }, { p: P(1.524, 1.881, 2), t: 'Mars', s: '1.52 AU · 1.88 years' }, { p: P(5.203, 11.86, 4), t: 'Jupiter', s: '5.20 AU · 11.9 years' }];
      BELT_BODIES.forEach(function (b) { out.push({ p: P(b[1], b[2], b[3]), t: b[0], s: b[4], red: b[0] === '16 Psyche' }); });
      [[2.50, '3:1'], [2.82, '5:2'], [2.95, '7:3']].forEach(function (g, i) { var a = 3.7 + i * 0.75; out.push({ p: [Math.cos(a) * g[0], 0, Math.sin(a) * g[0]], t: 'Kirkwood gap ' + g[1], s: g[0].toFixed(2) + ' AU, cleared by Jupiter', small: true }); });
      var aT = 1.85, eT = 0.4595, th = 0.6 + 3.14159, rr = aT * (1 - eT * eT) / (1 + eT * Math.cos(th - 0.6));
      out.push({ p: [Math.cos(th) * rr, 0, Math.sin(th) * rr], t: 'A freighter’s route', s: 'Hohmann transfer, 2.7 AU to 1 AU', red: true, small: true });
      return out;
    }
  };
  function ships(rate) { return Math.round(Math.min(2400, 20 + Math.pow(10, rate - 6) * 0.25)); }

  var MARS_TILT = 25.19 * Math.PI / 180;
  var MARS_FEATURES = [['Olympus Mons', 18.65, 226.2, 'the highest volcano known · about 22 km'], ['Tharsis Montes', 1.5, 247.0, 'three shield volcanoes in a line'],
    ['Valles Marineris', -13.9, 300.8, 'a canyon 4,000 km long, up to 7 km deep'], ['Hellas Planitia', -42.4, 70.5, 'impact basin, 2,300 km · 7 km deep'],
    ['Argyre Planitia', -49.7, 316.0, 'impact basin, 1,800 km'], ['Utopia Planitia', 46.7, 117.5, 'the largest basin · northern lowlands'], ['Elysium Mons', 25.0, 147.2, 'volcano, 12.6 km'],
    ['North polar cap', 88, 0, 'water ice'], ['South polar cap', -87, 0, 'water ice under CO₂ ice']];
  S.mars = {
    cam: { yaw: -0.5, pitch: 0.15, dist: 3.2, min: 1.6, max: 8 },
    read: ['Year', 'Air pressure', 'Mean temperature', 'Sea', 'People', 'To be outside'],
    ctl: [{ type: 'range', key: 's', label: 'Centuries of work', min: 0, max: 1, step: 0.001, value: 0.0, fmt: function (v) { return '+' + Math.round(v * 1000) + ' yr'; } },
          { type: 'range', key: 'spd', label: 'Spin', min: 0, max: 4, step: 0.05, value: 1, fmt: function (v) { return v.toFixed(2) + '×'; } },
          { type: 'toggle', key: 'towns', label: 'Towns at night', value: true }, { type: 'toggle', key: 'lab', label: 'Labels', value: true }],
    frag: COMMON + 'uniform float s, spin, towns;\n' +
      'float bump(vec3 n, vec3 c, float k){ vec3 d = n - c; return exp(-dot(d, d) * k); }\n' +
      // the terrain is modelled, not mapped, but the great features sit at their true latitude and longitude
      'float H(vec3 n){ float h = fbm(n * 2.4) * 0.55 + 0.3 * fbm(n * 7.0 + 3.0) - 0.42;\n' +
      '  h -= 0.55 * smoothstep(-0.3, 0.42, n.y + 0.16 * fbm3(n * 3.0) - 0.1);\n' +                                       // the dichotomy: the north is 5 km lower
      '  h += 0.45 * bump(n, ll(2.0, 255.0), 9.0);\n' +                                                                   // the Tharsis rise
      '  h += 0.9 * bump(n, ll(18.65, 226.2), 320.0) + 0.5 * (bump(n, ll(-8.4, 239.9), 1400.0) + bump(n, ll(1.5, 247.0), 1400.0) + bump(n, ll(11.8, 255.5), 1400.0));\n' +   // Olympus Mons; Arsia, Pavonis, Ascraeus
      '  h += 0.5 * bump(n, ll(25.0, 147.2), 900.0);\n' +                                                                 // Elysium Mons
      '  h -= 0.8 * bump(n, ll(-42.4, 70.5), 14.0) + 0.5 * bump(n, ll(-49.7, 316.0), 24.0) + 0.3 * bump(n, ll(46.7, 117.5), 9.0);\n' +   // Hellas, Argyre, Utopia
      '  float la = degrees(asin(clamp(n.y, -1.0, 1.0))), lo = degrees(atan(-n.x, -n.z));\n' +
      '  h -= 0.55 * smoothstep(2.2, 0.0, abs(la - (-10.0 - 0.09 * (lo + 60.0)))) * smoothstep(-97.0, -90.0, lo) * smoothstep(-36.0, -44.0, lo);\n' +   // Valles Marineris, 95 W to 40 W
      '  return h; }\n' +
      'void main(){ vec3 rd = rayDir(gl_FragCoord.xy), ro = cam; vec3 L = normalize(vec3(0.85, 0.25, 0.45));\n' +
      '  vec3 col = stars(rd) * vec3(0.85, 0.9, 1.0); float wl = mix(-0.95, -0.12, smoothstep(0.25, 0.85, s));\n' +
      '  float air = smoothstep(0.05, 0.6, s), warm = smoothstep(0.15, 0.75, s), green = smoothstep(0.45, 1.0, s);\n' +
      '  vec2 h = sph(ro, rd, vec3(0), 1.0); float b = dot(-ro, rd), d = length(ro + rd * max(b, 0.0));\n' +
      '  vec3 sky = mix(vec3(0.8, 0.55, 0.35), vec3(0.35, 0.6, 1.0), air);\n' +
      '  if (h.x > 0.0) { vec3 p = ro + rd * h.x, n = normalize(p), q = rotY(spin) * rotZ(-0.4397) * n; float e = H(q);\n' +        // axial tilt 25.19 degrees
      '    float dif = max(dot(n, L), 0.0), mu = max(dot(n, -rd), 0.0);\n' +
      '    vec3 rock = mix(vec3(0.42, 0.18, 0.09), vec3(0.78, 0.42, 0.22), fbm3(q * 9.0)) * (0.7 + 0.55 * smoothstep(-0.7, 0.5, e));\n' +
      '    float veg = green * smoothstep(wl + 0.32, wl + 0.02, e) * smoothstep(0.82, 0.45, abs(q.y)) * smoothstep(0.35, 0.6, fbm3(q * 6.0 + 4.0));\n' +
      '    vec3 land = mix(rock, mix(vec3(0.17, 0.3, 0.12), vec3(0.32, 0.36, 0.16), fbm3(q * 14.0)), veg * 0.9);\n' +
      '    float cap = smoothstep(mix(0.9, 0.975, warm), mix(0.93, 0.99, warm), abs(q.y) + 0.04 * fbm3(q * 10.0));\n' +
      '    land = mix(land, vec3(0.92, 0.92, 0.95), cap);\n' +
      '    vec3 c = land * (0.03 + dif);\n' +
      '    if (e < wl) { float dep = clamp((wl - e) * 3.0, 0.0, 1.0); vec3 sea = mix(vec3(0.05, 0.25, 0.32), vec3(0.01, 0.06, 0.16), dep);\n' +
      '      vec3 hv = normalize(L - rd); c = sea * (0.04 + dif) + vec3(1.0, 0.9, 0.8) * pow(max(dot(n, hv), 0.0), 120.0) * 1.4 * dif; }\n' +
      '    float cl = smoothstep(1.0 - 0.32 * air, 1.05, fbm(q * 3.5 + vec3(spin * 0.4, 0.0, 0.0)) + 0.22) * air * 0.8;\n' +
      '    c = mix(c, vec3(1.0) * (0.06 + dif), cl * 0.85);\n' +
      '    float night = smoothstep(0.08, -0.12, dot(n, L));\n' +
      '    float coast = smoothstep(0.1, 0.0, abs(e - wl)) * step(-0.9, wl) + smoothstep(0.4, 0.0, abs(q.y - 0.05)) * 0.5;\n' +
      '    float town = towns * smoothstep(0.08, 0.5, s) * night * step(0.78, noise(q * 70.0)) * smoothstep(0.55, 0.85, noise(q * 9.0)) * (0.4 + coast) * (1.0 - cl);\n' +
      '    c += vec3(1.0, 0.62, 0.3) * town * 1.8;\n' +
      '    c += sky * pow(1.0 - mu, 3.0) * (0.08 + 0.7 * air) * (0.2 + dif);\n' +
      '    col = c; }\n' +
      '  if (b > 0.0 && d > 1.0) col += sky * exp(-(d - 1.0) * mix(40.0, 14.0, air)) * (0.15 + 0.55 * air) * max(dot(normalize(ro + rd * b), L) + 0.4, 0.0);\n' +
      '  o = vec4(tone(col * 1.15), 1.0); }',
    model: function (s) {
      var sm = function (a, b, x) { var k = Math.min(1, Math.max(0, (x - a) / (b - a))); return k * k * (3 - 2 * k); };
      var air = sm(0.05, 0.6, s), warm = sm(0.15, 0.75, s), sea = sm(0.25, 0.85, s);
      return { kPa: 0.6 + (55 - 0.6) * Math.pow(air, 1.3), T: -63 + 67 * warm, sea: sea, o2: 16 * sm(0.62, 1.0, s), pop: s < 0.06 ? 0 : Math.pow((s - 0.06) / 0.94, 2.2) * 2.4e8 };
    },
    tick: function (v) {
      var m = this.model(v.s), out;
      if (m.kPa < 6.3) out = ['Pressure suit', true]; else if (m.o2 < 16) out = 'Oxygen mask, warm clothes'; else out = 'Open air';
      return { 'Year': '+' + Math.round(v.s * 1000), 'Air pressure': m.kPa.toFixed(m.kPa < 10 ? 1 : 0) + ' kPa (' + (m.kPa / 101.3 * 100).toFixed(m.kPa < 10 ? 1 : 0) + '% of Earth)',
               'Mean temperature': (m.T > 0 ? '+' : '') + m.T.toFixed(0) + ' °C', 'Sea': Math.round(m.sea * 36) + '% of the surface', 'People': m.pop ? fmtBig(m.pop) : 'none yet', 'To be outside': out };
    },
    labels: function (v, st) {
      var out = MARS_FEATURES.map(function (f) { return { p: body(MARS_TILT, st.spin, f[1], f[2]), t: f[0], s: f[3], surf: true }; });
      if (v.s > 0.3) out.push({ p: body(MARS_TILT, st.spin, 60, 180), t: 'Oceanus Borealis', s: 'the sea that would fill the northern lowlands', surf: true, red: true });
      return out;
    }
  };

  var EARTH_TILT = 23.44 * Math.PI / 180, SUNDIR = norm([-0.9, 0.18, -0.4]);
  S.earth = {
    cam: { yaw: 3.05, pitch: 0.38, dist: 3.4, min: 1.7, max: 9 },
    read: ['Year', 'Carbon dioxide', 'Warming, at equilibrium', 'Carbon taken back', 'Shade at L1', 'The shade’s forcing'],
    ctl: [{ type: 'range', key: 'y', label: 'Years of repair', min: 0, max: 1, step: 0.001, value: 0, fmt: function (v) { return (2026 + Math.round(v * 100)) + ''; } },
          { type: 'range', key: 'shade', label: 'Sunlight shaded', min: 0, max: 2, step: 0.01, value: 0, fmt: function (v) { return v.toFixed(2) + '%'; } },
          { type: 'range', key: 'spd', label: 'Spin', min: 0, max: 4, step: 0.05, value: 1, fmt: function (v) { return v.toFixed(2) + '×'; } },
          { type: 'toggle', key: 'lab', label: 'Labels', value: true }],
    tex: '/assets/futures/land.png', N: 5000,
    frag: COMMON + 'uniform float y, shade, spin; uniform sampler2D land;\n' +
      'void main(){ vec3 rd = rayDir(gl_FragCoord.xy), ro = cam; vec3 L = normalize(vec3(-0.9, 0.18, -0.4));\n' +
      '  vec3 col = stars(rd) * vec3(0.85, 0.9, 1.0); float ice = smoothstep(0.0, 1.0, y);\n' +
      '  vec2 h = sph(ro, rd, vec3(0), 1.0); float b = dot(-ro, rd), d = length(ro + rd * max(b, 0.0));\n' +
      '  if (h.x > 0.0) { vec3 p = ro + rd * h.x, n = normalize(p), q = rotY(spin) * rotZ(-0.4091) * n;\n' +   // axial tilt 23.44 degrees
      '    float lat = asin(clamp(q.y, -1.0, 1.0)), lon = atan(q.x, -q.z);\n' +
      '    float lm = texture(land, vec2(0.5 - lon / 6.2832, 0.5 - lat / 3.1416)).r; lm = smoothstep(0.4, 0.6, lm);\n' +
      '    float dif = max(dot(n, L), 0.0), mu = max(dot(n, -rd), 0.0), al = abs(lat) / 1.5708;\n' +
      '    vec3 green = mix(vec3(0.12, 0.28, 0.1), vec3(0.3, 0.33, 0.16), fbm3(q * 12.0));\n' +
      '    float desert = smoothstep(0.12, 0.2, al) * smoothstep(0.42, 0.3, al) * smoothstep(0.4, 0.6, fbm3(q * 4.0 + 2.0)) * (1.0 - 0.5 * ice);\n' +
      '    vec3 ground = mix(green, vec3(0.62, 0.48, 0.3), desert); ground = mix(ground, vec3(0.38, 0.36, 0.3), smoothstep(0.62, 0.78, al));\n' +
      '    float iceLine = mix(0.8, 0.7, ice) + 0.04 * fbm3(q * 8.0);\n' +
      '    float sea_ice = smoothstep(iceLine + 0.06, iceLine + 0.1, al) * (q.y > 0.0 ? 1.0 : 0.85);\n' +
      '    float sheet = lm * (smoothstep(-0.70, -0.78, q.y) + smoothstep(0.08, 0.0, length(q - ll(72.0, -40.0)) - 0.12));\n' +   // the Antarctic and Greenland ice sheets
      '    float snow = max(smoothstep(iceLine - 0.02, iceLine + 0.04, al) * lm, clamp(sheet, 0.0, 1.0));\n' +
      '    vec3 hv = normalize(L - rd);\n' +
      '    vec3 sea = mix(vec3(0.01, 0.05, 0.14), vec3(0.02, 0.12, 0.25), fbm3(q * 6.0)) * (0.03 + dif) + vec3(1.0, 0.92, 0.8) * pow(max(dot(n, hv), 0.0), 140.0) * dif * 1.2;\n' +
      '    vec3 c = mix(sea, ground * (0.03 + dif), lm);\n' +
      '    c = mix(c, vec3(0.92, 0.95, 1.0) * (0.05 + dif), max(snow, sea_ice));\n' +
      '    float cl = smoothstep(0.52, 0.85, fbm(q * 3.2 + vec3(spin * 0.3, 0.0, t * 0.01)) + 0.08 * sin(lat * 5.0));\n' +
      '    c = mix(c, vec3(1.0) * (0.04 + dif * 1.05), cl * 0.9);\n' +
      '    float night = smoothstep(0.05, -0.15, dot(n, L)); c += vec3(1.0, 0.65, 0.3) * night * lm * (1.0 - desert) * smoothstep(0.72, 0.45, al) * step(0.82, noise(q * 90.0)) * smoothstep(0.55, 0.78, noise(q * 7.0)) * (1.0 - cl) * 1.4;\n' +
      '    c += vec3(0.3, 0.55, 1.0) * pow(1.0 - mu, 3.0) * (0.25 + dif) * 0.9;\n' +
      '    col = c * (1.0 - shade * 0.01 * 6.0); }\n' +
      '  if (b > 0.0 && d > 1.0) col += vec3(0.3, 0.55, 1.0) * exp(-(d - 1.0) * 26.0) * 0.8 * max(dot(normalize(ro + rd * b), L) + 0.3, 0.0);\n' +
      '  o = vec4(tone(col * 1.1), 1.0); }',
    vert: VPTS + 'uniform float shade, N;\n' +
      'void main(){ float id = float(gl_VertexID); if (id / N > shade / 2.0) { gl_Position = vec4(2, 2, 2, 1); gl_PointSize = 0.0; vC = vec4(0); return; }\n' +
      '  vec3 L = normalize(vec3(-0.9, 0.18, -0.4)); vec3 u = normalize(cross(L, vec3(0, 1, 0))), w = cross(u, L);\n' +
      '  float a = h1(id * 1.3) * 6.2832, r = sqrt(h1(id * 2.9)) * 0.5; vec3 p = L * 4.2 + (u * cos(a) + w * sin(a)) * r + L * (h1(id * 4.4) - 0.5) * 1.6;\n' +   // a long cloud along the Sun line, as in the design
      '  if (!place(p, 3.0)) { vC = vec4(0); return; } float tw = 0.5 + 0.5 * sin(t * 2.0 + id);\n' +
      '  vC = vec4(vec3(0.6, 0.75, 1.0) * (0.35 + 0.65 * tw), 0.7); }',
    tick: function (v) {
      var ppm = 427 - (427 - 300) * smooth(v.y), Fs = 1361 * 0.7 / 4 * v.shade / 100, F = 5.35 * Math.log(ppm / 280) - Fs, dT = 0.81 * F;
      return { 'Year': String(2026 + Math.round(v.y * 100)), 'Carbon dioxide': ppm.toFixed(0) + ' ppm', 'Warming, at equilibrium': [(dT >= 0 ? '+' : '') + dT.toFixed(2) + ' °C', dT > 1.5],
               'Carbon taken back': fmtBig((427 - ppm) * 7.8 * 1e9) + ' t CO₂', 'Shade at L1': v.shade.toFixed(2) + '% of sunlight', 'The shade’s forcing': '−' + Fs.toFixed(2) + ' W/m²' };
    },
    labels: function (v, st) {
      var out = [{ p: body(EARTH_TILT, st.spin, 64.04, -21.4), t: 'CarbFix, Iceland', s: 'CO₂ turned to stone in basalt', surf: true, red: true },
        { p: body(EARTH_TILT, st.spin, 74, -41), t: 'Greenland ice sheet', s: '1.7 million km²', surf: true },
        { p: body(EARTH_TILT, st.spin, -80, 30), t: 'Antarctic ice sheet', s: '14 million km²', surf: true }];
      // the sea-ice edge, labelled on whichever meridian faces the viewer
      var ice = smooth(v.y), latI = (0.8 - 0.1 * ice + 0.08) * 90, cam = st.cam, bq = rY(st.spin, rZ(-EARTH_TILT, norm(cam))), lon = -Math.atan2(bq[0], -bq[2]) * 180 / Math.PI;
      out.push({ p: body(EARTH_TILT, st.spin, latI, lon), t: 'Sea-ice edge', s: 'about ' + Math.round(latI) + '° N', surf: true, small: true });
      if (v.shade > 0.02) out.push({ p: sc3(SUNDIR, 4.2), t: 'The shade at L1', s: 'drawn at 4 Earth radii; really 235 (1.5 million km)', red: true });
      return out;
    }
  };

  // Europa keeps one face to Jupiter. Sub-Jupiter point (0 N, 0 E) turned towards it; the Sun goes round once an orbit, 3.55 days
  var J_DIR = norm([-0.42, 0.06, -0.9]), J_YAW = Math.atan2(-J_DIR[0], -J_DIR[2]), J_DIST = 430, J_R = 44.8;   // Europa radii: Jupiter 71,492 km at 671,100 km
  var EUROPA_FEATURES = [['Conamara Chaos', 9.7, 86.3, 'ice broken into rafts: thin shell, warm below'], ['Pwyll crater', -25.2, 88.6, 'a young crater with bright rays'],
    ['Thera Macula', -46.7, 182.0, 'dark chaos, possibly over a lake in the ice'], ['Sub-Jupiter point', 0, 0, 'Jupiter stands overhead here, always']];
  S.europa = {
    cam: { yaw: -0.15, pitch: 0.12, dist: 3.4, min: 1.6, max: 9 },
    read: ['Ice above the town', 'Ocean below', 'Radiation on the surface', 'Europa’s day', 'Light at the town'],
    ctl: [{ type: 'range', key: 'ice', label: 'Ice shell', min: 15, max: 25, step: 0.5, value: 20, fmt: function (v) { return v.toFixed(1) + ' km'; } },
          { type: 'range', key: 'town', label: 'Town depth', min: 0, max: 1, step: 0.001, value: 1, fmt: function (v) { return v < 0.02 ? 'on the ice' : (v > 0.98 ? 'at the ocean' : Math.round(v * 100) + '% down'); } },
          { type: 'range', key: 'spd', label: 'Time', min: 0, max: 4, step: 0.05, value: 1, fmt: function (v) { return v.toFixed(2) + '×'; } },
          { type: 'toggle', key: 'lab', label: 'Labels', value: true }],
    frag: COMMON + 'uniform float sunph; uniform vec3 jdir; uniform float jyaw;\n' +
      'void main(){ vec3 rd = rayDir(gl_FragCoord.xy), ro = cam; vec3 L = rotY(jyaw + sunph) * vec3(0.0, 0.06, 1.0); L = normalize(L);\n' +
      '  vec3 col = stars(rd) * vec3(0.85, 0.9, 1.0);\n' +
      '  vec3 JC = jdir * 430.0; vec2 hj = sph(ro, rd, JC, 44.8);\n' +
      '  if (hj.x > 0.0) { vec3 n = normalize(ro + rd * hj.x - JC); vec3 q = rotY(t * 0.01) * n; float la = q.y + 0.03 * fbm(q * 6.0 + vec3(t * 0.01, 0, 0));\n' +
      '    float band = sin(la * 26.0) * 0.5 + 0.5; vec3 jc = mix(vec3(0.62, 0.45, 0.3), vec3(0.92, 0.85, 0.72), band); jc = mix(jc, vec3(0.75, 0.6, 0.45), fbm(q * 12.0) * 0.5);\n' +
      '    vec2 g = vec2(atan(q.x, q.z) - 0.6, (q.y + 0.38) * 2.6); jc = mix(jc, vec3(0.75, 0.3, 0.18), smoothstep(0.14, 0.08, length(g)) * 0.8);\n' +
      '    float dif = max(dot(n, L), 0.0); col = jc * (0.01 + dif) * 1.1; }\n' +   // Jupiter in phase: lit by the same Sun
      '  vec2 h = sph(ro, rd, vec3(0), 1.0);\n' +
      '  if (h.x > 0.0) { vec3 p = ro + rd * h.x, n = normalize(p), q = rotY(-jyaw) * n; float mu = max(dot(n, -rd), 0.0);\n' +
      '    float lit = sph(p + n * 0.001, L, JC, 44.8).x > 0.0 ? 0.0 : 1.0;\n' +                                // eclipse: in Jupiter’s shadow once an orbit
      '    float dif = max(dot(n, L), 0.0) * lit;\n' +
      '    vec3 ice = mix(vec3(0.82, 0.85, 0.9), vec3(0.72, 0.6, 0.5), smoothstep(0.45, 0.75, fbm(q * 3.0)));\n' +
      '    float lin = 0.0; for (int k = 0; k < 22; k++){ float fk = float(k); vec3 ax = normalize(vec3(h1(fk * 3.1) - 0.5, h1(fk * 5.7) - 0.5, h1(fk * 7.3) - 0.5));\n' +
      '      float dd = abs(dot(q, ax) + 0.05 * (fbm3(q * 2.5 + fk) - 0.5)); float w = 0.003 + 0.007 * h1(fk * 9.1);\n' +
      '      float on = smoothstep(0.3, 0.46, fbm3(q * 1.3 + fk * 4.0)); lin = max(lin, (smoothstep(w, 0.0, dd) * 0.9 + smoothstep(w * 2.6, w, dd) * 0.25) * on); }\n' +
      '    float chaos = smoothstep(0.62, 0.7, fbm(q * 5.0 + 9.0)) + smoothstep(0.16, 0.08, length(q - ll(9.7, 86.3))) * smoothstep(0.4, 0.55, fbm(q * 18.0));\n' +   // Conamara Chaos
      '    ice = mix(ice, vec3(0.42, 0.2, 0.1), min(1.0, lin * 1.1)); ice = mix(ice, vec3(0.55, 0.38, 0.28), clamp(chaos, 0.0, 1.0) * 0.6);\n' +
      '    ice = mix(ice, vec3(0.3, 0.18, 0.12), smoothstep(0.09, 0.05, length(q - ll(-46.7, 182.0))) * 0.7);\n' +           // Thera Macula
      '    float pw = length(q - ll(-25.2, 88.6)); ice = mix(ice, vec3(0.97, 0.98, 1.0), smoothstep(0.03, 0.0, pw) + smoothstep(0.012, 0.0, abs(fract(atan(q.y + 0.42, q.x) * 3.0) - 0.5) * pw) * smoothstep(0.35, 0.03, pw) * 0.6);\n' +   // Pwyll and its rays
      '    vec3 c = ice * (0.012 + dif) + vec3(0.9, 0.95, 1.0) * pow(max(dot(n, normalize(L - rd)), 0.0), 40.0) * dif * 0.15;\n' +
      '    c += ice * vec3(0.9, 0.75, 0.6) * max(dot(n, jdir), 0.0) * 0.035;\n' +                                // Jupiter-shine on the near side
      '    vec3 site = ll(5.0, 80.0); float ds = length(q - site), night = 1.0 - smoothstep(-0.1, 0.1, dot(n, L) * lit);\n' +
      '    c += vec3(1.0, 0.25, 0.18) * (smoothstep(0.02, 0.0, ds) * 3.0 + exp(-ds * 60.0) * 0.6) * (0.3 + night);\n' +
      '    c += vec3(1.0, 0.6, 0.3) * night * step(0.86, noise(q * 160.0)) * smoothstep(0.08, 0.0, ds) * 2.0;\n' +
      '    col = c + vec3(0.5, 0.6, 0.8) * pow(1.0 - mu, 5.0) * 0.06; }\n' +
      '  o = vec4(tone(col * 1.2), 1.0); }',
    uniforms: function (gl, P, st) { gl.uniform1f(P.u('sunph'), st.days / 3.551 * 6.2832); gl.uniform3fv(P.u('jdir'), J_DIR); gl.uniform1f(P.u('jyaw'), J_YAW); },
    tick: function (v, st) {
      var above = v.ice * v.town, ph = (st.days / 3.551) % 1;
      var site = rY(J_YAW, ll(5, 80)), L = norm(rY(J_YAW + ph * 6.2832, [0, 0.06, 1])), sun = site[0] * L[0] + site[1] * L[1] + site[2] * L[2];
      var ecl = Math.abs(ph - 0.5) < 0.0225;   // behind Jupiter for about 2.6 hours of each 85-hour orbit
      return { 'Ice above the town': above < 0.05 ? 'none: on the surface' : above.toFixed(1) + ' km', 'Ocean below': 'about 100 km deep',
               'Radiation on the surface': [above < 0.01 ? '≈ 5.4 Sv a day: deadly in hours' : 'shut out by the ice', above < 0.01],
               'Europa’s day': 'day ' + (ph * 3.551).toFixed(2) + ' of 3.55', 'Light at the town': ecl ? ['eclipse: in Jupiter’s shadow', true] : (sun > 0 ? 'sunlit' : 'night, Jupiter overhead') };
    },
    labels: function (v, st) {
      var out = EUROPA_FEATURES.map(function (f) { return { p: rY(J_YAW, ll(f[1], f[2])), t: f[0], s: f[3], surf: true }; });
      out.push({ p: rY(J_YAW, ll(5, 80)), t: 'The town', s: 'under the ice beside Conamara, where the shell may be thin', surf: true, red: true });
      out.push({ p: sc3(J_DIR, J_DIST - J_R * 0.2).map(function (x, i) { return x + [0, J_R * 1.05, 0][i]; }), t: 'Jupiter', s: '671,100 km away · 12° across the sky' });
      return out;
    },
    section: true
  };

  S.warp = {
    cam: { yaw: 2.86, pitch: 0.16, dist: 3.0, min: 1.4, max: 12 },
    read: ['Speed', 'To Proxima Centauri', 'To the galaxy’s centre', 'To Andromeda', 'Felt on board'],
    ctl: [{ type: 'range', key: 'v', label: 'Speed', min: -1, max: 3.5, step: 0.01, value: 1, fmt: function (v) { var c = Math.pow(10, v); return (c < 1 ? c.toFixed(2) : fmtBig(c)) + ' c'; } },
          { type: 'range', key: 'spd', label: 'Time', min: 0, max: 3, step: 0.05, value: 1, fmt: function (v) { return v.toFixed(2) + '×'; } },
          { type: 'toggle', key: 'lab', label: 'Labels', value: true }],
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
    },
    labels: function (v) {
      var on = v.v > 0;
      return [{ p: [0, 0, 1.8], t: on ? 'Space contracts ahead' : 'Bubble at rest', s: on ? 'θ < 0: the stars ahead crowd in, blue-shifted' : 'below light speed the drive is off', red: false },
              { p: [0, 0, -1.8], t: on ? 'Space expands behind' : '', s: on ? 'θ > 0: what is left behind falls away, red-shifted' : '', red: true },
              { p: [0, 1.72, 0], t: 'The bubble wall', s: 'where the negative energy has to be, a ring round the ship', red: true },
              { p: [0, 0.14, 0.3], t: 'The ship', s: 'in flat space inside: no acceleration felt', small: true }];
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
    // labels: names and figures pinned to the bodies in the scene, redrawn each frame from the same camera
    var wrap = cv.parentNode, lab = document.createElement('div'); lab.className = 'fx-lab'; lab.setAttribute('aria-hidden', 'true'); wrap.appendChild(lab);
    var labEls = [];
    function drawLabels(items, pos, f, r, u, tanf) {
      var cw = cv.clientWidth, ch = cv.clientHeight, asp = cw / ch, n = 0;
      if (v.lab !== false) items.forEach(function (it) {
        if (!it.t) return;
        var p = it.p, d = [p[0] - pos[0], p[1] - pos[1], p[2] - pos[2]], z = d[0] * f[0] + d[1] * f[1] + d[2] * f[2]; if (z < 0.05) return;
        if (it.surf) { var nl = Math.hypot(p[0], p[1], p[2]) || 1, vv = norm([-d[0], -d[1], -d[2]]); if ((p[0] * vv[0] + p[1] * vv[1] + p[2] * vv[2]) / nl < 0.12) return; }
        var x = (d[0] * r[0] + d[1] * r[1] + d[2] * r[2]) / (z * tanf * asp), y = (d[0] * u[0] + d[1] * u[1] + d[2] * u[2]) / (z * tanf);
        var X = (x * 0.5 + 0.5) * cw, Y = (0.5 - y * 0.5) * ch; if (X < 4 || Y < 4 || X > cw - 4 || Y > ch - 4) return;
        var el = labEls[n] || (labEls[n] = lab.appendChild(document.createElement('div')));
        var key = it.t + '|' + (it.s || '') + '|' + (it.red ? 1 : 0) + (it.small ? 1 : 0);
        if (el._k !== key) { el._k = key; el.innerHTML = '<i></i><span><b>' + it.t + '</b>' + (it.s ? '<small>' + it.s + '</small>' : '') + '</span>'; }
        el.className = 'fx-l' + (it.red ? ' r' : '') + (it.small ? ' sm' : '') + (X > cw - 250 ? ' lt' : '');
        el.style.transform = 'translate(' + X.toFixed(1) + 'px,' + Y.toFixed(1) + 'px)'; el.style.display = ''; n++;
      });
      for (var k = n; k < labEls.length; k++) labEls[k].style.display = 'none';
    }
    var lastReal = !!v.real;
    var sec = sc.section ? fig.querySelector('canvas.fx-sec') : null;
    var c = { yaw: sc.cam.yaw, pitch: sc.cam.pitch, dist: sc.cam.dist }, tc = { yaw: c.yaw, pitch: c.pitch, dist: c.dist };
    var drag = null;
    cv.addEventListener('pointerdown', function (e) { drag = { x: e.clientX, y: e.clientY }; cv.setPointerCapture(e.pointerId); idle = 0; });
    cv.addEventListener('pointermove', function (e) { if (!drag) return; tc.yaw -= (e.clientX - drag.x) * 0.006; tc.pitch = Math.max(-1.3, Math.min(1.3, tc.pitch + (e.clientY - drag.y) * 0.005)); drag.x = e.clientX; drag.y = e.clientY; });
    cv.addEventListener('pointerup', function () { drag = null; });
    cv.addEventListener('wheel', function (e) { if (!e.ctrlKey && !fig.matches(':hover')) return; e.preventDefault(); var lm = v.real && sc.camReal ? sc.camReal : sc.cam; tc.dist = Math.max(lm.min, Math.min(lm.max, tc.dist * Math.exp(e.deltaY * 0.0012))); }, { passive: false });
    var W = 0, H = 0;
    function size() { var r = cv.getBoundingClientRect(), d = Math.min(1.75, devicePixelRatio || 1); var px = r.width * r.height * d * d, k = px > 2.4e6 ? Math.sqrt(2.4e6 / px) : 1; W = Math.max(2, r.width * d * k | 0); H = Math.max(2, r.height * d * k | 0); cv.width = W; cv.height = H;
      if (sec) { var rs = sec.getBoundingClientRect(); sec.width = rs.width * d | 0; sec.height = rs.height * d | 0; } }
    size(); addEventListener('resize', size);
    var run = false, t = 0, spin = 0, yr = 0, days = 0, last = 0, idle = 0, labT = 0;
    function frame(now) {
      if (!run) return;
      var dt = Math.min(0.05, (now - (last || now)) / 1000); last = now; idle += dt;
      var spd = (v.spd == null ? 1 : v.spd) * (STILL ? 0.1 : 1);
      t += dt * spd; spin += dt * 0.06 * spd; yr += dt * 0.18 * spd; days += dt * 0.06 * spd;
      var lim = v.real && sc.camReal ? sc.camReal : sc.cam;
      if (!!v.real !== lastReal) { lastReal = !!v.real; tc.dist = lim.dist; }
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
      var st = { t: t, spin: spin, yr: yr, days: days, cam: pos };
      if (sc.uniforms) sc.uniforms(gl, P, st);
      gl.bindVertexArray(vao); gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4);
      if (Q) {
        gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA); common(Q);
        var n = sc.N;
        if (name === 'belt') { var NA = 40000, sh = ships(v.rate); gl.uniform1f(Q.u('NA'), NA); gl.uniform1f(Q.u('ships'), sh); n = NA + sh * 10; }
        gl.bindVertexArray(empty); gl.drawArrays(gl.POINTS, 0, n);
      }
      ins.set(sc.tick(v, st));
      if (sc.labels && now - labT > 33) { labT = now; drawLabels(sc.labels(v, st), pos, f, r, u, tanf); }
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

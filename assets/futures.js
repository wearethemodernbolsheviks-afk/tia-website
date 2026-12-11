/* Futures: the megaprojects a planned humanity could take on, drawn live in WebGL2 with real figures beside them.
   Each page holds <figure class="fx" data-fx="NAME"> with a canvas; this file gives it a camera you can drag and zoom,
   read-outs above and controls below (the same instrument as the site's other figures), and draws one of five scenes:
     dyson      a swarm of collectors closing round the Sun
     belt       the asteroid belt, and freighters bringing its metal in
     mars       Mars over a thousand years: air, warmth, a northern sea, green, the lights of its towns
     earth      the Earth repaired: carbon drawn down, a shade at L1, the ice coming back
     europa     a town under the ice of Europa, Jupiter overhead, and a section through the shell to the ocean
     warp       a ship in an Alcubierre bubble
     oneill     an O'Neill cylinder and its twin, spinning for gravity, mirrors opening and closing the day
     elevator   a space elevator: tether, station, counterweight, climber, and the taper each material needs
     tokamak    ITER's tokamak, cut away, with a 0-D model of its fusion power
     grid       a world grid: deserts and windy seas feeding the night side through HVDC
     venus      a floating city in the clouds of Venus, held up by the air it breathes
     moon       a Moon base and the electric track that throws its cargo into space
     sahara     desalinated seawater, pumped inland to green the Sahara
     rail       a high-speed rail network joining every inhabited continent but Australia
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


  // ---------------------------------------------------------------- O'Neill cylinder (Island Three, 1976)
  // Units: one cylinder radius. Length 8 radii (8 km across by 32 km long at full size). Axis along z, pointed at the Sun.
  // Six strips of 60°: three of land, three of window; a long mirror hinged at the far end of each window throws sunlight in.
  var ONEILL_TWIN = -9.0;
  S.oneill = {
    cam: { yaw: 0.75, pitch: 0.3, dist: 9, min: 2.5, max: 34 },
    read: ['Radius', 'Spin', 'Rim speed', 'Gravity, floor to axis', 'Head to foot', 'A ball dropped 10 m', 'Land', 'Air to fill it'],
    ctl: [{ type: 'range', key: 'r', label: 'Radius', min: 0.1, max: 8, step: 0.05, value: 4, fmt: function (v) { return v.toFixed(2) + ' km'; } },
          { type: 'range', key: 'g', label: 'Gravity', min: 0.1, max: 1.2, step: 0.01, value: 1, fmt: function (v) { return v.toFixed(2) + ' g'; } },
          { type: 'range', key: 'spd', label: 'Time', min: 0, max: 30, step: 0.5, value: 6, fmt: function (v) { return v.toFixed(1) + '×'; } },
          { type: 'toggle', key: 'cut', label: 'Cut away', value: true },
          { type: 'toggle', key: 'lab', label: 'Labels', value: true }],
    frag: COMMON + 'uniform float r, g, cut, rot, al;\n' +
      'const float HL = 4.0;\n' +
      'const vec3 L0 = vec3(0.07875, 0.15750, 0.98438);\n' +
      'float strip(float phi){ return mod(floor(phi / 1.0472), 2.0); }\n' +                  // 0 land, 1 window
      'vec3 land(vec3 q, float phi, float day){ vec3 gp = vec3(phi * 3.0, q.z * 1.6, 0.0);\n' +
      '  float f = fbm3(gp * 2.0), fields = step(0.5, fract(q.z * 6.0 + floor(phi * 30.0) * 0.37));\n' +
      '  vec3 c = mix(vec3(0.10, 0.22, 0.07), vec3(0.32, 0.30, 0.12), fields * 0.6 + f * 0.4);\n' +
      '  float riv = smoothstep(0.02, 0.0, abs(fract(phi / 1.0472) - 0.5 - 0.06 * sin(q.z * 2.2)));\n' +   // a river down each valley
      '  c = mix(c, vec3(0.05, 0.12, 0.22), riv);\n' +
      '  float town = step(0.86, noise(vec3(phi * 40.0, q.z * 14.0, 1.0))) * smoothstep(0.55, 0.75, noise(vec3(phi * 6.0, q.z * 2.0, 3.0)));\n' +
      '  c = mix(c, vec3(0.5, 0.47, 0.42), town * 0.7);\n' +
      '  return c * (0.04 + 0.9 * day) + vec3(1.0, 0.7, 0.35) * town * (1.0 - day) * 0.9; }\n' +
      // one cylinder: returns colour with coverage in a; t of the first surface in tn
      'vec4 cyl(vec3 ro, vec3 rd, vec3 c, float sg, float day, out float tn){ vec3 o = ro - c; tn = 1e9;\n' +
      '  float a = dot(rd.xy, rd.xy), b = dot(o.xy, rd.xy), q = dot(o.xy, o.xy) - 1.0, h = b * b - a * q;\n' +
      '  if (h < 0.0 || a < 1e-7) return vec4(0);\n' +
      '  h = sqrt(h); float t1 = (-b - h) / a, t2 = (-b + h) / a;\n' +
      '  float tz0 = (-HL - o.z) / rd.z, tz1 = (HL - o.z) / rd.z; float tin = max(t1, min(tz0, tz1)), tout = min(t2, max(tz0, tz1));\n' +
      '  if (tin > tout || tout < 0.0) return vec4(0);\n' +
      '  vec3 camxy = normalize(vec3(o.xy, 0.0) + 1e-5);\n' +
      '  vec3 p1 = o + rd * tin; tn = tin; bool side = abs(tin - t1) < 1e-4;\n' +
      '  if (!side) { float rr = length(p1.xy); float hub = smoothstep(0.16, 0.14, rr); float spoke = smoothstep(0.03, 0.0, abs(fract(atan(p1.y, p1.x) / 1.0472 + sg * rot / 1.0472) - 0.5) * rr);\n' +
      '    vec3 cc = vec3(0.14, 0.14, 0.15) * (0.25 + max(dot(vec3(0, 0, sign(p1.z)), L0), 0.0)) * (0.7 + 0.3 * fbm3(p1 * 20.0)) + vec3(0.08) * spoke + vec3(1.0, 0.3, 0.2) * hub * 0.4;\n' +
      '    return vec4(cc, 1.0); }\n' +
      '  float ang1 = atan(p1.y, p1.x), phi1 = mod(ang1 - sg * rot, 6.2832);\n' +
      '  float cutHere = cut * step(0.72, dot(normalize(p1.xy), camxy.xy)) * step(0.0, p1.z);\n' +   // the quarter facing you, open
      '  float win = strip(phi1);\n' +
      '  if (win < 0.5 && cutHere < 0.5) { vec3 n = vec3(normalize(p1.xy), 0.0);\n' +           // the hull over the land: rock and steel, dark
      '    float panel = smoothstep(0.04, 0.0, abs(fract(p1.z * 3.0) - 0.5) - 0.46) + smoothstep(0.04, 0.0, abs(fract(phi1 * 9.0) - 0.5) - 0.46);\n' +
      '    vec3 cc = vec3(0.10, 0.10, 0.11) * (0.08 + max(dot(n, L0), 0.0) * 1.6 + 0.25 * max(dot(n, -rd), 0.0)) * (0.8 + 0.3 * fbm3(p1 * 9.0)) + vec3(0.03) * panel;\n' +
      '    return vec4(cc, 1.0); }\n' +
      // through a window or the cut: the inside wall opposite
      '  vec3 p2 = o + rd * tout; float ang2 = atan(p2.y, p2.x), phi2 = mod(ang2 - sg * rot, 6.2832); vec3 inside;\n' +
      '  if (abs(tout - t2) < 1e-4) { inside = strip(phi2) < 0.5 ? land(p2, phi2, day) : vec3(0.55, 0.75, 1.0) * (0.04 + 0.75 * day); }\n' +
      '  else inside = vec3(0.16, 0.16, 0.17) * (0.1 + day);\n' +
      '  float path = tout - tin; inside = mix(inside, vec3(0.45, 0.62, 0.9) * (0.04 + day * 0.6), 1.0 - exp(-path * 0.12));\n' +   // air inside: blue haze over distance
      '  float cl = smoothstep(0.62, 0.8, fbm3(vec3(phi2 * 4.0, p2.z * 1.2, t * 0.02))) * 0.5; inside = mix(inside, vec3(0.9) * (0.05 + day), cl * 0.45);\n' +
      '  if (win > 0.5 && cutHere < 0.5) { float rib = smoothstep(0.03, 0.0, abs(fract(p1.z * 2.0) - 0.5) - 0.47);\n' +   // the window: glass on a frame of ribs
      '    vec3 n = vec3(normalize(p1.xy), 0.0); float fr = pow(1.0 - abs(dot(n, rd)), 4.0);\n' +
      '    inside = mix(inside, vec3(0.06), rib * 0.8) + vec3(0.25, 0.32, 0.4) * fr * 0.3; }\n' +
      '  if (cutHere > 0.5) { float edge = smoothstep(0.03, 0.0, abs(dot(normalize(p1.xy), camxy.xy) - 0.72)); inside += vec3(1.0, 0.25, 0.2) * edge * 0.6; }\n' +
      '  return vec4(inside, 1.0); }\n' +
      // the three mirrors of one cylinder
      'vec4 mirrors(vec3 ro, vec3 rd, vec3 c, float sg, out float tn){ tn = 1e9; vec4 res = vec4(0);\n' +
      '  for (int k = 0; k < 3; k++){ float ph = (float(k) * 2.0 + 1.5) * 1.0472 + sg * rot;\n' +
      '    vec3 rr = vec3(cos(ph), sin(ph), 0.0), tt = vec3(-sin(ph), cos(ph), 0.0), d = normalize(vec3(0, 0, cos(al)) + rr * sin(al));\n' +
      '    vec3 n = normalize(cross(tt, d)), h0 = c + rr + vec3(0, 0, -HL);\n' +
      '    float dn = dot(rd, n); if (abs(dn) < 1e-5) continue; float th = dot(h0 - ro, n) / dn; if (th < 0.0 || th > tn) continue;\n' +
      '    vec3 p = ro + rd * th - h0; float u = dot(p, tt), v = dot(p, d); if (abs(u) > 0.5 || v < 0.0 || v > 8.0) continue;\n' +
      '    tn = th; vec3 rf = reflect(rd, n * sign(-dn)); float strut = smoothstep(0.02, 0.0, abs(fract(v * 1.5) - 0.5) - 0.48) + smoothstep(0.015, 0.0, 0.5 - abs(u));\n' +
      '    vec3 cc = vec3(0.05, 0.055, 0.06) + stars(rf) * 0.6 + vec3(1.0, 0.95, 0.85) * pow(max(dot(rf, L0), 0.0), 300.0) * 3.0 + vec3(0.06) * strut;\n' +
      '    res = vec4(cc, 1.0); }\n' +
      '  return res; }\n' +
      'void main(){ vec3 rd = rayDir(gl_FragCoord.xy), ro = cam; float day = smoothstep(0.08, 0.3, al);\n' +
      '  vec3 col = stars(rd) * vec3(0.85, 0.9, 1.0);\n' +
      '  float sd = dot(rd, L0); col += vec3(1.0, 0.95, 0.85) * (pow(max(sd, 0.0), 2000.0) * 4.0 + pow(max(sd, 0.0), 60.0) * 0.12);\n' +
      '  float ta, tb, tm1, tm2; vec4 A = cyl(ro, rd, vec3(0), 1.0, day, ta); vec4 M1 = mirrors(ro, rd, vec3(0), 1.0, tm1);\n' +
      '  vec4 B = cyl(ro, rd, vec3(ONEILL_X, 0.0, 0.0), -1.0, day, tb); vec4 M2 = mirrors(ro, rd, vec3(ONEILL_X, 0.0, 0.0), -1.0, tm2);\n' +
      '  float best = 1e9; vec3 c = col;\n' +
      '  if (B.a > 0.0 && tb < best) { best = tb; c = B.rgb; } if (M2.a > 0.0 && tm2 < best) { best = tm2; c = M2.rgb; }\n' +
      '  if (A.a > 0.0 && ta < best) { best = ta; c = A.rgb; } if (M1.a > 0.0 && tm1 < best) { best = tm1; c = M1.rgb; }\n' +
      '  o = vec4(tone(c * 1.15), 1.0); }',
    uniforms: function (gl, P, st) {
      var v = this._v, w = Math.sqrt(v.g * 9.81 / (v.r * 1000));
      this._rot = (this._rot || 0) + (st.t - (this._lt || 0)) * w; this._lt = st.t;   // the true spin rate, times the Time setting
      var day = 0.5 + 0.5 * Math.sin(st.t * 2 * Math.PI / (24 * 3600) * 400);       // mirrors open and close once a day (sped up 400× more)
      this._al = 0.04 + 0.3 * day;
      gl.uniform1f(P.u('rot'), this._rot); gl.uniform1f(P.u('al'), this._al);
    },
    tick: function (v) {
      this._v = v;
      var R = v.r * 1000, gg = v.g * 9.81, w = Math.sqrt(gg / R), T = 2 * Math.PI / w, rpm = 60 / T, rim = w * R;
      var r0 = R - 10, s = Math.sqrt(R * R - r0 * r0), drift = R * (s / r0 - Math.atan(s / r0));
      var land = 3 * (Math.PI * R / 3) * 8 * R / 1e6, air = 1.2 * Math.PI * R * R * 8 * R;
      return { 'Radius': v.r.toFixed(2) + ' km, ' + (8 * v.r).toFixed(0) + ' km long', 'Spin': [rpm.toFixed(2) + ' turns a minute (' + (T < 120 ? T.toFixed(0) + ' s' : (T / 60).toFixed(1) + ' min') + ')', rpm > 2],
               'Rim speed': (rim * 3.6).toFixed(0) + ' km/h', 'Gravity, floor to axis': v.g.toFixed(2) + ' g to 0 g',
               'Head to foot': [(1.8 / R * 100).toFixed(2) + '% less at the head', 1.8 / R > 0.01], 'A ball dropped 10 m': 'lands ' + (drift * 100).toFixed(1) + ' cm antispinward',
               'Land': fmtBig(land) + ' km²', 'Air to fill it': fmtBig(air / 1000) + ' t' };
    },
    labels: function (v, st) {
      var rot = this._rot || 0, out = [];
      var wp = 3.5 * 1.0472 + rot, lp = 2.5 * 1.0472 + rot;
      out.push({ p: [Math.cos(wp) * 1.02, Math.sin(wp) * 1.02, 1.5], t: 'Window', s: 'one of three, 60° wide, the full length', small: false });
      out.push({ p: [Math.cos(lp) * 1.02, Math.sin(lp) * 1.02, -1.0], t: 'Land valley', s: 'soil and rock on the inside of the hull: shielding too', small: false });
      var mp = 3.5 * 1.0472 + rot, al = this._al || 0.2, mx = Math.cos(mp) * (1 + Math.sin(al) * 6.5), my = Math.sin(mp) * (1 + Math.sin(al) * 6.5);
      out.push({ p: [mx, my, -4 + 6.5 * Math.cos(al)], t: 'Mirror', s: 'opens by day, closes by night: the hinge sets the hour', red: true });
      out.push({ p: [0, 0, 4.05], t: 'Sunward end', s: 'axis points at the Sun; docks at the hub, where there is no weight', small: true });
      out.push({ p: [ONEILL_TWIN, 1.05, 2.0], t: 'Its twin', s: 'turns the other way, so the pair can be steered without fighting gyroscopes', small: true });
      return out;
    }
  };
  S.oneill.frag = S.oneill.frag.replace(/ONEILL_X/g, ONEILL_TWIN.toFixed(1));

  // ---------------------------------------------------------------- the space elevator
  // Units: one Earth radius (6,378 km). Anchor on the equator at 0°, 85° W, in the open Pacific. Geostationary at 42,164 km from the centre.
  var GM_E = 3.986004e14, R_E = 6.378137e6, W_E = 7.2921e-5, R_GEO = Math.cbrt(GM_E / (W_E * W_E));
  var TOP_KM = 100000, ANCHOR = [0, -85];
  var MATS = [['Steel wire', 5e9, 7900], ['Kevlar', 3.6e9, 1440], ['Zylon', 5.8e9, 1560], ['Carbon fibre (T1100)', 7e9, 1790], ['Carbon nanotube, as tested', 63e9, 1300], ['Graphene, ideal', 130e9, 2260]];
  function taper(m, sf) { var dPhi = GM_E / R_E - GM_E / R_GEO - 0.5 * W_E * W_E * (R_GEO * R_GEO - R_E * R_E); return Math.exp(dPhi * m[2] / (m[1] / sf)); }
  S.elevator = {
    cam: { yaw: 2.0, pitch: 0.18, dist: 15, min: 2.2, max: 60 },
    read: ['Tether', 'Taper, base to the station', 'Climber', 'Weight it feels', 'If it let go', 'Up to the station'],
    ctl: [{ type: 'range', key: 'm', label: 'Material', min: 0, max: 5, step: 1, value: 4, fmt: function (v) { return MATS[v][0]; } },
          { type: 'range', key: 'kmh', label: 'Climb speed', min: 50, max: 600, step: 10, value: 200, fmt: function (v) { return v + ' km/h'; } },
          { type: 'range', key: 'spd', label: 'Time', min: 0, max: 4, step: 0.05, value: 1, fmt: function (v) { return v.toFixed(2) + '×'; } },
          { type: 'toggle', key: 'lab', label: 'Labels', value: true }],
    tex: '/assets/futures/land.png', N: 1400,
    frag: COMMON + 'uniform float spin, top, geo, clim; uniform vec3 ax; uniform sampler2D land;\n' +
      'vec3 earth(vec3 n, vec3 rd, vec3 L){ vec3 q = rotY(spin) * rotZ(-0.4091) * n; float lat = asin(clamp(q.y, -1.0, 1.0)), lon = atan(q.x, -q.z);\n' +
      '  float lm = smoothstep(0.4, 0.6, texture(land, vec2(0.5 - lon / 6.2832, 0.5 - lat / 3.1416)).r); float dif = max(dot(n, L), 0.0), al = abs(lat) / 1.5708;\n' +
      '  vec3 ground = mix(vec3(0.12, 0.27, 0.1), vec3(0.55, 0.45, 0.3), smoothstep(0.12, 0.2, al) * smoothstep(0.42, 0.3, al) * smoothstep(0.4, 0.6, fbm3(q * 4.0 + 2.0)));\n' +
      '  vec3 sea = vec3(0.01, 0.06, 0.16) * (0.03 + dif) + vec3(1.0, 0.92, 0.8) * pow(max(dot(n, normalize(L - rd)), 0.0), 140.0) * dif;\n' +
      '  vec3 c = mix(sea, ground * (0.03 + dif), lm); c = mix(c, vec3(0.92) * (0.05 + dif), smoothstep(0.76, 0.82, al));\n' +
      '  float cl = smoothstep(0.52, 0.85, fbm(q * 3.2 + vec3(spin * 0.3, 0.0, t * 0.01))); c = mix(c, vec3(1.0) * (0.04 + dif), cl * 0.85);\n' +
      '  float night = smoothstep(0.05, -0.15, dot(n, L)); c += vec3(1.0, 0.65, 0.3) * night * lm * step(0.84, noise(q * 90.0)) * smoothstep(0.55, 0.78, noise(q * 7.0)) * (1.0 - cl);\n' +
      '  return c + vec3(0.3, 0.55, 1.0) * pow(1.0 - max(dot(n, -rd), 0.0), 3.0) * (0.25 + dif) * 0.9; }\n' +
      // closest approach of the ray to the segment from a to b: returns (distance, t along ray, s along segment 0..1)
      'vec3 seg(vec3 ro, vec3 rd, vec3 a, vec3 b){ vec3 u = b - a, w = ro - a; float A = dot(u, u), B = dot(u, rd), D = dot(u, w), E = dot(rd, w); float den = A - B * B;\n' +
      '  float s = clamp((D - B * E) / max(den, 1e-6), 0.0, 1.0); float tr = max(dot(a + u * s - ro, rd), 0.0); return vec3(length(ro + rd * tr - a - u * s), tr, s); }\n' +
      'void main(){ vec3 rd = rayDir(gl_FragCoord.xy), ro = cam; vec3 L = normalize(vec3(-0.9, 0.18, -0.4));\n' +
      '  vec3 col = stars(rd) * vec3(0.85, 0.9, 1.0); vec2 h = sph(ro, rd, vec3(0), 1.0); float te = h.x > 0.0 ? h.x : 1e9;\n' +
      '  float b = dot(-ro, rd), d = length(ro + rd * max(b, 0.0));\n' +
      '  if (h.x > 0.0) col = earth(normalize(ro + rd * h.x), rd, L);\n' +
      '  if (b > 0.0 && d > 1.0) col += vec3(0.3, 0.55, 1.0) * exp(-(d - 1.0) * 26.0) * 0.8 * max(dot(normalize(ro + rd * b), L) + 0.3, 0.0);\n' +
      // the tether: a ribbon too thin to see from here, drawn as a line one pixel or so wide
      '  vec3 sg = seg(ro, rd, ax, ax * top); float px = sg.y * tanf * 2.0 / res.y;\n' +
      '  if (sg.y < te) { float ln = exp(-pow(sg.x / (px * 0.9), 2.0)); float lit = 0.55 + 0.45 * max(dot(normalize(cross(ax, rd)), L), 0.0);\n' +
      '    col = mix(col, vec3(0.85, 0.82, 0.78) * lit, ln * 0.85); }\n' +
      // the station at geostationary height, the counterweight at the top, the climber
      '  vec2 hs = sph(ro, rd, ax * geo, 0.09); if (hs.x > 0.0 && hs.x < te) { vec3 n = normalize(ro + rd * hs.x - ax * geo); col = vec3(0.7, 0.7, 0.72) * (0.08 + max(dot(n, L), 0.0)) + vec3(1.0, 0.2, 0.15) * 0.25; te = hs.x; }\n' +
      '  vec2 hc = sph(ro, rd, ax * top, 0.22); if (hc.x > 0.0 && hc.x < te) { vec3 n = normalize(ro + rd * hc.x - ax * top); col = vec3(0.35, 0.3, 0.27) * (0.06 + max(dot(n, L), 0.0)) * (0.7 + 0.5 * fbm3(n * 6.0)); te = hc.x; }\n' +
      '  vec3 cp = ax * clim; vec3 sc = seg(ro, rd, cp, cp + ax * 0.0001); float pc = sc.y * tanf * 2.0 / res.y;\n' +
      '  if (sc.y < te) col += vec3(1.0, 0.18, 0.12) * exp(-pow(sc.x / (pc * 3.5), 2.0)) * 1.6;\n' +
      '  o = vec4(tone(col * 1.1), 1.0); }',
    vert: VPTS + 'uniform float geo, N; uniform vec3 eqN;\n' +
      'void main(){ float id = float(gl_VertexID); vec3 u = normalize(cross(eqN, vec3(0.3, 0.1, 1.0))), w = cross(eqN, u);\n' +
      '  float a = id / N * 6.2832; vec3 p = (u * cos(a) + w * sin(a)) * geo;\n' +   // the geostationary ring, dotted
      '  if (!place(p, 1.6)) { vC = vec4(0); return; } vC = vec4(vec3(0.5, 0.7, 1.0), 0.22); }',
    uniforms: function (gl, P, st) {
      var v = this._v, ax = body(EARTH_TILT, st.spin, ANCHOR[0], ANCHOR[1]);
      var hrs = st.t * 6, km = (hrs * v.kmh) % TOP_KM; this._km = km;   // one second is six hours
      this._ax = ax; this._eq = rZ(EARTH_TILT, [0, 1, 0]);
      gl.uniform3fv(P.u('ax'), ax); gl.uniform1f(P.u('top'), 1 + TOP_KM * 1000 / R_E); gl.uniform1f(P.u('geo'), R_GEO / R_E); gl.uniform1f(P.u('clim'), 1 + km * 1000 / R_E);
    },
    qUniforms: function (gl, Q) { gl.uniform1f(Q.u('geo'), R_GEO / R_E); gl.uniform3fv(Q.u('eqN'), this._eq || [0, 1, 0]); },
    tick: function (v) {
      this._v = v; var m = MATS[v.m], tp = taper(m, 2), km = this._km || 0, r = R_E + km * 1000;
      var gEff = (GM_E / (r * r) - W_E * W_E * r) / 9.80665, vt = W_E * r, a = 1 / (2 / r - vt * vt / GM_E), esc = Math.sqrt(2 * GM_E / r), fate;
      if (vt >= esc) fate = 'flung out of Earth’s pull at ' + (vt / 1000).toFixed(2) + ' km/s';
      else if (r < R_GEO) { var peri = 2 * a - r; fate = peri < R_E + 100e3 ? 'falls back and burns up' : 'an elliptical orbit, low point ' + fmtBig((peri - R_E) / 1000) + ' km'; }
      else { var apo = 2 * a - r; fate = 'an orbit out to ' + fmtBig((apo - R_E) / 1000) + ' km'; }
      if (Math.abs(r - R_GEO) < 300e3) fate = 'stays where it is: this is geostationary orbit';
      return { 'Tether': m[0] + ': ' + (m[1] / 1e9).toFixed(1) + ' GPa, ' + m[2] + ' kg/m³',
               'Taper, base to the station': [tp < 1e4 ? '×' + tp.toFixed(tp < 10 ? 1 : 0) : '×' + tp.toExponential(1).replace('e+', ' × 10^'), tp > 20],
               'Climber': fmtBig(km) + ' km up', 'Weight it feels': (gEff >= 0 ? '' : 'outward ') + Math.abs(gEff * 100).toFixed(gEff * gEff < 1e-4 ? 2 : 1) + '% of Earth’s',
               'If it let go': fate, 'Up to the station': (35786 / v.kmh / 24).toFixed(1) + ' days at ' + v.kmh + ' km/h' };
    },
    labels: function (v, st) {
      var ax = this._ax || [1, 0, 0], k = 1000 / R_E, at = function (km) { return sc3(ax, 1 + km * k); };
      return [{ p: sc3(ax, 1.0), t: 'Anchor', s: 'a floating platform on the equator, 0° 85° W, out of the storm tracks', surf: true, red: true },
              { p: at(35786), t: 'Station at 35,786 km', s: 'geostationary: here the tether neither pulls up nor down', red: true },
              { p: at(TOP_KM), t: 'Counterweight', s: '100,000 km up: its outward pull keeps the whole line taut' },
              { p: at(this._km || 0), t: 'Climber', s: 'driven by laser or power along the ribbon; no rocket', small: true }];
    }
  };

  // ---------------------------------------------------------------- the tokamak (ITER's dimensions)
  // Units: metres. Major radius 6.2, minor radius 2.0, elongation 1.7, triangularity 0.33. Plasma volume 830 m³.
  function svDT(T) {   // Bosch and Hale (1992) D-T reactivity, m³/s, T in keV
    var C = [1.17302e-9, 1.51361e-2, 7.51886e-2, 4.60643e-3, 1.35e-2, -1.0675e-4, 1.366e-5], BG = 34.3827, mc2 = 1124656;
    var th = T / (1 - T * (C[1] + T * (C[3] + T * C[5])) / (1 + T * (C[2] + T * (C[4] + T * C[6])))), xi = Math.cbrt(BG * BG / (4 * th));
    return C[0] * th * Math.sqrt(xi / (mc2 * T * T * T)) * Math.exp(-3 * xi) * 1e-6;
  }
  function plasma(v) {
    var n = v.n * 1e20, T = v.T, V = 830, e = 1.602e-19;
    var Pf = 0.25 * n * n * svDT(T) * 17.59e6 * e * V, Pa = Pf * 3.52 / 17.59, W = 3 * n * T * 1e3 * e * V, Pl = W / v.tau, Pb = 5.35e-37 * 1.7 * n * n * Math.sqrt(T) * V;
    var Ph = Pl + Pb - Pa;
    return { Pf: Pf, Pa: Pa, Pl: Pl, Pb: Pb, Ph: Ph, Q: Ph > 0 ? Pf / Ph : Infinity, ntt: n * T * v.tau };
  }
  S.tokamak = {
    cam: { yaw: 0.78, pitch: 0.42, dist: 24, min: 9, max: 50 },
    read: ['Plasma', 'Fusion power', 'Heat from the alphas', 'Heat lost', 'Heating needed', 'Gain, Q', 'Triple product'],
    ctl: [{ type: 'range', key: 'T', label: 'Temperature', min: 2, max: 40, step: 0.1, value: 8.9, fmt: function (v) { return v.toFixed(1) + ' keV'; } },
          { type: 'range', key: 'n', label: 'Density', min: 0.3, max: 1.6, step: 0.01, value: 1.0, fmt: function (v) { return v.toFixed(2) + ' × 10²⁰/m³'; } },
          { type: 'range', key: 'tau', label: 'Confinement time', min: 0.3, max: 6, step: 0.05, value: 3.4, fmt: function (v) { return v.toFixed(2) + ' s'; } },
          { type: 'toggle', key: 'cut', label: 'Cut away', value: true },
          { type: 'toggle', key: 'lab', label: 'Labels', value: true }],
    N: 9000,
    frag: COMMON + 'uniform float T, n, cut, glow;\n' +
      'const float R0 = 6.2, A = 2.0, K = 1.7, D = 0.33;\n' +
      'float psi(vec3 p, float s){ float rho = length(p.xz) - R0; float y = p.y / (K * A * s); return length(vec2((rho + D * A * s * y * y) / (A * s), y)); }\n' +   // a D-shaped flux surface, scaled by s
      'float wedge(vec3 p){ return max(-p.x, -p.z); }\n' +                         // the quarter x > 0, z > 0, taken out
      'float coils(vec3 p){ float ph = atan(p.z, p.x), k = 6.2832 / 18.0; float pl = (mod(ph + k * 0.5, k) - k * 0.5) * length(p.xz);\n' +
      '  float ring = abs(psi(p, 2.05) - 1.0) * 3.4 - 0.5; return max(ring, abs(pl) - 0.42); }\n' +
      'float solid(vec3 p){ float d = abs(psi(p, 1.32) - 1.0) * 2.4 - 0.18;\n' +   // the vacuum vessel
      '  d = min(d, abs(psi(p, 1.12) - 1.0) * 2.2 - 0.12);\n' +   // the blanket
      '  d = min(d, coils(p));\n' +
      '  d = min(d, max(length(p.xz) - 2.1, abs(p.y) - 6.2));\n' +                // the central solenoid
      '  vec2 pf[6] = vec2[6](vec2(4.3, 7.6), vec2(8.4, 6.5), vec2(12.0, 3.3), vec2(12.0, -2.3), vec2(8.4, -6.7), vec2(4.3, -7.6));\n' +
      '  for (int i = 0; i < 6; i++) d = min(d, length(vec2(length(p.xz) - pf[i].x, p.y - pf[i].y)) - 0.38);\n' +   // the poloidal field coils
      '  if (cut > 0.5) d = max(d, -wedge(p) - 0.0); return d; }\n' +
      'vec3 nrm(vec3 p){ vec2 e = vec2(0.01, 0.0); return normalize(vec3(solid(p + e.xyy) - solid(p - e.xyy), solid(p + e.yxy) - solid(p - e.yxy), solid(p + e.yyx) - solid(p - e.yyx))); }\n' +
      'void main(){ vec3 rd = rayDir(gl_FragCoord.xy), ro = cam; vec3 col = vec3(0.0);\n' +
      '  float tt = 0.0, hit = -1.0; for (int i = 0; i < 120; i++){ vec3 p = ro + rd * tt; float d = solid(p); if (d < 0.004) { hit = tt; break; } tt += d * 0.8; if (tt > 90.0) break; }\n' +
      '  float tmax = hit > 0.0 ? hit : 90.0;\n' +
      // the plasma: a glow through its volume, brightest at the core
      '  float em = 0.0; vec2 bt = sph(ro, rd, vec3(0), R0 + A + 0.2); if (bt.y > 0.0) { float s0 = max(bt.x, 0.0), s1 = min(bt.y, tmax), ds = (s1 - s0) / 64.0;\n' +
      '    for (int i = 0; i < 64; i++){ vec3 p = ro + rd * (s0 + ds * (float(i) + 0.5)); float q = psi(p, 1.0); if (q < 1.0) em += (1.0 - q * q) * ds; } }\n' +
      '  if (hit > 0.0) { vec3 p = ro + rd * hit, nn = nrm(p); vec3 L = normalize(vec3(0.4, 0.8, 0.5));\n' +
      '    float q1 = psi(p, 1.32), q2 = psi(p, 1.12), cs = coils(p), isCoil = step(cs, 0.01), isSol = step(length(p.xz) - 2.1, 0.01) * step(abs(p.y), 6.2);\n' +
      '    vec3 base = vec3(0.32, 0.33, 0.35);\n' +                                   // steel
      '    base = mix(base, vec3(0.55, 0.36, 0.18), isCoil);\n' +                    // the coils in their copper-brown cases
      '    base = mix(base, vec3(0.42, 0.28, 0.2), isSol);\n' +
      '    float tile = step(0.92, max(fract(atan(p.z, p.x) * 30.0), fract(p.y * 2.0))); base = mix(base, base * 0.6, tile * step(abs(q2 - 1.0), 0.08));\n' +
      '    float cutf = cut * step(abs(wedge(p)), 0.02); base = mix(base, vec3(0.75, 0.2, 0.15), cutf * 0.6);\n' +   // the cut faces, in red
      '    float glowLit = clamp(1.0 - abs(q2 - 1.0), 0.0, 1.0) * glow;\n' +
      '    col = base * (0.06 + 0.8 * max(dot(nn, L), 0.0)) + vec3(0.9, 0.35, 0.8) * glowLit * 0.25 * max(dot(nn, -normalize(vec3(p.x, 0.0, p.z))), 0.0); }\n' +
      '  col += vec3(1.0, 0.38, 0.85) * em * 0.13 * glow + vec3(1.0, 0.9, 1.0) * em * em * 0.004 * glow;\n' +
      '  o = vec4(tone(col * 1.2), 1.0); }',
    vert: VPTS + 'uniform float N, glow;\n' +
      'void main(){ float id = float(gl_VertexID); float s = 0.15 + 0.82 * sqrt(h1(id * 1.7)), q = 1.0 + 2.0 * s * s;\n' +   // safety factor: about 1 at the core, 3 at the edge
      '  float ph = h1(id * 3.1) * 6.2832 + t * (0.25 + 0.2 * h1(id)) * (h1(id * 9.0) < 0.5 ? 1.0 : -0.6); float th = h1(id * 5.3) * 6.2832 + ph / q;\n' +   // round the torus and, slower, round the minor axis: a helix
      '  float R = 6.2 + 2.0 * s * cos(th + 0.33 * sin(th)), Z = 1.7 * 2.0 * s * sin(th);\n' +
      '  vec3 p = vec3(R * cos(ph), Z, R * sin(ph)); if (!place(p, 2.4)) { vC = vec4(0); return; }\n' +
      '  vC = vec4(mix(vec3(1.0, 0.95, 1.0), vec3(1.0, 0.35, 0.8), s), (0.25 + 0.5 * (1.0 - s)) * glow); }',
    uniforms: function (gl, P) { var g = this._g || 1; gl.uniform1f(P.u('glow'), g); },
    qUniforms: function (gl, Q) { gl.uniform1f(Q.u('glow'), this._g || 1); },
    tick: function (v) {
      var r = plasma(v); this._g = Math.min(2.2, 0.35 + Math.sqrt(r.Pf / 5e8) * 0.8 + v.T / 40);
      var mw = function (x) { return x >= 1e9 ? (x / 1e9).toFixed(2) + ' GW' : (x / 1e6).toFixed(x < 1e7 ? 1 : 0) + ' MW'; };
      return { 'Plasma': (v.T * 11.6).toFixed(0) + ' million °C, ' + v.n.toFixed(2) + ' × 10²⁰ ions/m³', 'Fusion power': mw(r.Pf), 'Heat from the alphas': mw(r.Pa) + ' (a fifth)',
               'Heat lost': mw(r.Pl + r.Pb), 'Heating needed': r.Ph > 0 ? mw(r.Ph) : ['none: it burns on its own', false], 'Gain, Q': [isFinite(r.Q) ? r.Q.toFixed(r.Q < 10 ? 2 : 0) : 'ignited', r.Q < 1],
               'Triple product': (r.ntt / 1e21).toFixed(2) + ' × 10²¹ keV·s/m³' };
    },
    labels: function (v) {
      var a = Math.PI / 4, c = Math.cos(a), s = Math.sin(a);
      return [{ p: [6.2 * c, 0, 6.2 * s], t: 'Plasma', s: 'deuterium and tritium, 830 m³, held off the walls by the field', red: true },
              { p: [-11.6, 1.5, 3.0], t: 'Toroidal field coil', s: '18 of them, niobium-tin at 4 K, 11.8 T at the conductor' },
              { p: [0, 6.6, 0], t: 'Central solenoid', s: 'a transformer: drives 15 MA round the plasma' },
              { p: [8.8 * c, 2.9, 8.8 * s], t: 'Blanket', s: 'stops the neutrons; in a power plant it breeds tritium from lithium', small: true },
              { p: [5.4 * c, -4.3, 5.4 * s], t: 'Divertor', s: 'the exhaust: up to 10 MW per m² on its tiles', small: true },
              { p: [12.0, -2.3, -1.5], t: 'Poloidal field coil', s: 'six rings that shape and hold the plasma', small: true }];
    }
  };

  // ---------------------------------------------------------------- the world grid
  // Demand from Ember's Global Electricity Review 2025 (2024 figures); sources at real deserts and windy seas; HVDC losses 3.5% per 1,000 km plus 1.5% at the converters.
  var HUBS = [['China', 32, 113, 10066], ['United States', 38, -95, 4401], ['European Union', 49, 8, 2727], ['India', 22, 79, 2054], ['Russia', 56, 60, 1170], ['Japan', 36, 138, 990], ['Brazil', -15, -48, 740],
              ['Middle East', 26, 47, 2183], ['Africa', 3, 20, 2183], ['South-East Asia', 5, 105, 2183], ['Rest of the Americas', 5, -75, 2183]];
  var SOLAR = [['Sahara', 24, 10], ['Arabia', 23, 48], ['Thar', 27, 71], ['Gobi', 41, 95], ['Mojave and Sonora', 33, -112], ['Atacama', -24, -69], ['Australian interior', -24, 133], ['Kalahari', -24, 21]];
  var WIND = [['North Sea', 56, 3], ['Great Plains', 40, -100], ['Inner Mongolia', 43, 112], ['Patagonia', -46, -69], ['Kazakh steppe', 48, 68]];
  var TWH = HUBS.reduce(function (a, h) { return a + h[3]; }, 0);   // about 30,900 TWh a year: 3.5 TW on average
  function gcKm(a, b) { var d = ll(a[1], a[2]), e = ll(b[1], b[2]); return 6371 * Math.acos(Math.max(-1, Math.min(1, d[0] * e[0] + d[1] * e[1] + d[2] * e[2]))); }
  var MAXARC = 28;
  S.grid = {
    cam: { yaw: -2.44, pitch: 0.38, dist: 3.1, min: 1.6, max: 8 },
    read: ['Time (UTC)', 'World demand now', 'Sun now', 'Wind now', 'Through the cables', 'Lost on the way', 'From storage', 'Short, now', 'Short, last day', 'Solar land needed'],
    ctl: [{ type: 'range', key: 'sol', label: 'Solar share', min: 0, max: 100, step: 1, value: 55, fmt: function (v) { return v + '%'; } },
          { type: 'range', key: 'win', label: 'Wind share', min: 0, max: 100, step: 1, value: 30, fmt: function (v) { return v + '%'; } },
          { type: 'range', key: 'sto', label: 'Storage', min: 0, max: 24, step: 0.5, value: 4, fmt: function (v) { return v + ' h'; } },
          { type: 'range', key: 'spd', label: 'Time', min: 0, max: 4, step: 0.05, value: 1, fmt: function (v) { return v.toFixed(2) + '×'; } },
          { type: 'toggle', key: 'hv', label: 'World grid', value: true },
          { type: 'toggle', key: 'lab', label: 'Labels', value: true }],
    tex: '/assets/futures/land.png', N: MAXARC * 90,
    frag: COMMON + 'uniform vec3 Ls; uniform sampler2D land; uniform vec3 sp[13];\n' +
      'void main(){ vec3 rd = rayDir(gl_FragCoord.xy), ro = cam; vec3 L = Ls;\n' +
      '  vec3 col = stars(rd) * vec3(0.85, 0.9, 1.0); vec2 h = sph(ro, rd, vec3(0), 1.0); float b = dot(-ro, rd), d = length(ro + rd * max(b, 0.0));\n' +
      '  if (h.x > 0.0) { vec3 n = normalize(ro + rd * h.x); float lat = asin(clamp(n.y, -1.0, 1.0)), lon = atan(-n.x, -n.z);\n' +
      '    float lm = smoothstep(0.4, 0.6, texture(land, vec2(0.5 + lon / 6.2832, 0.5 - lat / 3.1416)).r); float dif = max(dot(n, L), 0.0), al = abs(lat) / 1.5708;\n' +
      '    vec3 ground = mix(vec3(0.12, 0.25, 0.1), vec3(0.55, 0.45, 0.3), smoothstep(0.12, 0.2, al) * smoothstep(0.42, 0.3, al) * smoothstep(0.4, 0.6, fbm3(n * 4.0 + 2.0)));\n' +
      '    vec3 sea = vec3(0.01, 0.05, 0.13) * (0.05 + dif) + vec3(1.0, 0.92, 0.8) * pow(max(dot(n, normalize(L - rd)), 0.0), 140.0) * dif * 0.8;\n' +
      '    vec3 c = mix(sea, ground * (0.05 + dif), lm); c = mix(c, vec3(0.9) * (0.06 + dif), smoothstep(0.76, 0.82, al) * lm);\n' +
      '    float night = smoothstep(0.05, -0.12, dot(n, L)); c += vec3(1.0, 0.65, 0.3) * night * lm * step(0.84, noise(n * 90.0)) * smoothstep(0.55, 0.78, noise(n * 7.0)) * 0.8;\n' +
      '    c += vec3(1.0, 0.85, 0.4) * smoothstep(0.012, 0.0, abs(dot(n, L))) * 0.05;\n' +   // the line between day and night
      '    for (int i = 0; i < 13; i++){ float k = smoothstep(0.035, 0.02, length(n - sp[i])); c = mix(c, i < 8 ? vec3(1.0, 0.75, 0.2) * (0.25 + dif) : vec3(0.5, 0.85, 1.0) * 0.6, k * 0.85); }\n' +   // the solar fields and wind farms
      '    c += vec3(0.3, 0.55, 1.0) * pow(1.0 - max(dot(n, -rd), 0.0), 3.0) * (0.2 + dif) * 0.8; col = c; }\n' +
      '  if (b > 0.0 && d > 1.0) col += vec3(0.3, 0.55, 1.0) * exp(-(d - 1.0) * 26.0) * 0.8 * max(dot(normalize(ro + rd * b), L) + 0.3, 0.0);\n' +
      '  o = vec4(tone(col * 1.1), 1.0); }',
    vert: VPTS + 'uniform vec3 aS[' + MAXARC + '], aD[' + MAXARC + ']; uniform float aF[' + MAXARC + '];\n' +
      'void main(){ int id = gl_VertexID; int k = id / 90; float i = float(id - k * 90); float f = aF[k];\n' +
      '  if (f < 0.002) { gl_Position = vec4(2, 2, 2, 1); gl_PointSize = 0.0; vC = vec4(0); return; }\n' +
      '  vec3 a = aS[k], b = aD[k]; float om = acos(clamp(dot(a, b), -1.0, 1.0)); float s = fract(i / 90.0 + t * 0.12 / max(om, 0.2));\n' +
      '  vec3 p = (sin((1.0 - s) * om) * a + sin(s * om) * b) / max(sin(om), 1e-4); p *= 1.0 + 0.06 * om * sin(3.1416 * s);\n' +   // a great circle, lifted in the middle
      '  vec3 dd = p - cam; float th = sphHit(cam, normalize(dd), vec3(0), 0.995); if (th > 0.0 && th < length(dd)) { gl_Position = vec4(2, 2, 2, 1); gl_PointSize = 0.0; vC = vec4(0); return; }\n' +
      '  if (!place(p, 5.0 + 9.0 * sqrt(f))) { vC = vec4(0); return; } vC = vec4(vec3(1.0, 0.3, 0.2), 0.55 + 0.45 * min(1.0, f * 3.0)); }',
    _soc: null, _hist: null,
    uniforms: function (gl, P, st) {
      var v = this._v; if (!v) return;
      var utc = (st.t * 1.0) % 24; this._utc = utc;   // one second is one hour
      var doy = 80, dec = 23.44 * Math.sin(2 * Math.PI * (doy - 80) / 365), slon = -15 * (utc - 12); var Ls = ll(dec, slon); this._L = Ls;
      gl.uniform3fv(P.u('Ls'), Ls);
      var spv = []; SOLAR.concat(WIND).forEach(function (s) { spv.push.apply(spv, ll(s[1], s[2])); }); gl.uniform3fv(P.u('sp'), spv);
      this.model(v, st);
    },
    model: function (v, st) {
      var meanTW = TWH / 8766, win = Math.min(v.win, 100 - v.sol), firm = Math.max(0, 100 - v.sol - win), Ls = this._L, utc = this._utc;
      var dt = Math.min(0.2, Math.max(0, st.t - (this._lt == null ? st.t : this._lt))); this._lt = st.t;   // simulated hours since the last frame
      var dem = HUBS.map(function (h) { var loc = (utc + h[2] / 15 + 24) % 24; return h[3] / 8766 * (1 + 0.16 * Math.sin((loc - 10) / 24 * 2 * Math.PI) + 0.06 * Math.sin((loc - 17) / 12 * 2 * Math.PI)); });
      var sun = SOLAR.map(function (s) { var cz = Math.max(0, dot3(ll(s[1], s[2]), Ls)); var mean = Math.cos(s[1] * Math.PI / 180) / Math.PI; return meanTW * v.sol / 100 / SOLAR.length * cz / mean; });
      var wnd = WIND.map(function (w, i) { return meanTW * win / 100 / WIND.length * (0.65 + 0.35 * Math.sin(st.t * 0.07 + i * 2.1) * Math.sin(st.t * 0.031 + i)); });
      var sup = SOLAR.concat(WIND), gen = sun.concat(wnd);
      var need = dem.map(function (d) { return d * (1 - firm / 100); });   // firm power (hydro, nuclear, geothermal) covers its share where it is used
      var left = gen.slice(), arcs = [], sent = 0, lost = 0;
      var capKm = v.hv ? 20000 : 2500;
      var order = HUBS.map(function (h, i) { return i; });
      order.forEach(function (hi) {
        var ds = sup.map(function (s, si) { return [gcKm(HUBS[hi], s), si]; }).sort(function (a, b) { return a[0] - b[0]; });
        ds.forEach(function (x) {
          if (need[hi] <= 1e-6 || x[0] > capKm || left[x[1]] <= 0) return;
          var eff = 1 - (x[0] / 1000 * 0.035 + (x[0] > 300 ? 0.015 : 0)); if (eff <= 0.2) return;
          var take = Math.min(left[x[1]], need[hi] / eff); left[x[1]] -= take; need[hi] -= take * eff;
          if (x[0] > 300) { sent += take; lost += take * (1 - eff); if (arcs.length < MAXARC) arcs.push([x[1], hi, take]); }
        });
      });
      // storage: charged from what was left over, drawn where demand is still unmet. One pool on the world grid, one per hub without it
      var cap = v.sto * meanTW, nH = HUBS.length;
      if (!this._soc || this._soc.length !== nH + 1) { this._soc = new Array(nH + 1).fill(0.5); }
      var spare = left.reduce(function (a, b) { return a + b; }, 0), fromSto = 0, short = 0;
      if (v.hv) { var s0 = this._soc[nH] * cap, deficit = need.reduce(function (a, b) { return a + b; }, 0), out = Math.min(deficit, s0 / Math.max(dt, 1e-3), cap > 0 ? cap : 0);
        if (cap <= 0) out = 0; fromSto = out; short = deficit - out; var inn = Math.min(spare * 0.9, (cap - s0) / Math.max(dt, 1e-3));
        if (cap > 0) this._soc[nH] = Math.max(0, Math.min(1, (s0 + (inn * 0.9 - out) * dt) / cap)); }
      else { var self = this; need.forEach(function (d, i) { var c = cap * dem[i] / meanTW, s0 = self._soc[i] * c, out = c > 0 ? Math.min(d, s0 / Math.max(dt, 1e-3)) : 0; fromSto += out; short += d - out;
          var mySpare = spare * dem[i] / meanTW, inn = c > 0 ? Math.min(mySpare * 0.9, (c - s0) / Math.max(dt, 1e-3)) : 0; if (c > 0) self._soc[i] = Math.max(0, Math.min(1, (s0 + (inn * 0.9 - out) * dt) / c)); }); }
      var D = dem.reduce(function (a, b) { return a + b; }, 0);
      this._h = this._h || []; this._h.push([dt, short, D]); var tot = 0; while (this._h.length > 1) { tot = this._h.reduce(function (a, x) { return a + x[0]; }, 0); if (tot > 24) this._h.shift(); else break; }
      var sh24 = this._h.reduce(function (a, x) { return a + x[0] * x[1]; }, 0) / Math.max(1e-6, this._h.reduce(function (a, x) { return a + x[0] * x[2]; }, 0));
      this._r = { D: D, sun: sun.reduce(function (a, b) { return a + b; }, 0), wind: wnd.reduce(function (a, b) { return a + b; }, 0), sent: sent, lost: lost, sto: fromSto, short: short, sh24: sh24, arcs: arcs };
    },
    qUniforms: function (gl, Q) {
      var r = this._r, S_ = [], D_ = [], F = []; var sup = SOLAR.concat(WIND);
      for (var k = 0; k < MAXARC; k++) { var a = r && r.arcs[k]; if (a) { S_.push.apply(S_, ll(sup[a[0]][1], sup[a[0]][2])); D_.push.apply(D_, ll(HUBS[a[1]][1], HUBS[a[1]][2])); F.push(a[2]); } else { S_.push(0, 1, 0); D_.push(0, 1, 0); F.push(0); } }
      gl.uniform3fv(Q.u('aS'), S_); gl.uniform3fv(Q.u('aD'), D_); gl.uniform1fv(Q.u('aF'), F);
    },
    tick: function (v) {
      this._v = v; var r = this._r; if (!r) return {};
      var u = this._utc || 0, hh = Math.floor(u), mm = Math.floor((u - hh) * 60), tw = function (x) { return x.toFixed(2) + ' TW'; };
      var win = Math.min(v.win, 100 - v.sol), solTWh = TWH * v.sol / 100, km2 = solTWh * 1e9 / 220 / 1e6;   // 220 kWh per m² of land a year, panels and spacing together, in a desert
      return { 'Time (UTC)': (hh < 10 ? '0' : '') + hh + ':' + (mm < 10 ? '0' : '') + mm, 'World demand now': tw(r.D), 'Sun now': tw(r.sun), 'Wind now': tw(r.wind) + (win < v.win ? ' (capped)' : ''),
               'Through the cables': v.hv ? tw(r.sent) : 'none: no world grid', 'Lost on the way': r.sent > 0 ? (100 * r.lost / r.sent).toFixed(1) + '%' : '–', 'From storage': tw(r.sto),
               'Short, now': [tw(Math.max(0, r.short)), r.short > 0.01], 'Short, last day': [(100 * r.sh24).toFixed(1) + '% of demand', r.sh24 > 0.005],
               'Solar land needed': fmtBig(km2) + ' km² (' + Math.round(Math.sqrt(km2)) + ' km square)' };
    },
    labels: function (v) {
      var r = this._r, out = [];
      HUBS.slice(0, 7).forEach(function (h) { out.push({ p: ll(h[1], h[2]), t: h[0], s: fmtBig(h[3]) + ' TWh a year', surf: true, small: true }); });
      var gen = r ? r : null;
      SOLAR.forEach(function (s, i) { if (i % 2 === 0) out.push({ p: ll(s[1], s[2]), t: s[0], s: 'solar', surf: true, red: true, small: true }); });
      out.push({ p: ll(WIND[0][1], WIND[0][2]), t: WIND[0][0], s: 'offshore wind', surf: true, small: true });
      if (this._L) out.push({ p: sc3(this._L, -1.0), t: 'Night', s: 'fed from the day side, or from storage', surf: true });
      return out;
    }
  };
  function dot3(a, b) { return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]; }

  // ---------------------------------------------------------------- a floating city on Venus
  // The atmosphere after the Venus International Reference Atmosphere (VIRA), rounded: altitude km, temperature K, pressure bar.
  var VIRA = [[40, 417.6, 3.501], [42, 403.5, 2.836], [44, 388.2, 2.274], [46, 372.2, 1.800], [48, 357.6, 1.406], [50, 350.5, 1.066], [52, 341.2, 0.798], [54, 320.4, 0.588],
              [56, 299.9, 0.424], [58, 278.9, 0.299], [60, 262.8, 0.236], [62, 254.0, 0.180], [64, 248.0, 0.135], [66, 241.0, 0.098], [68, 235.0, 0.070], [70, 229.8, 0.037]];
  var VWIND = [[40, 40], [50, 60], [60, 90], [70, 100]];   // the super-rotating wind, m/s, roughly
  function interp(tab, x, col) { if (x <= tab[0][0]) return tab[0][col]; for (var i = 1; i < tab.length; i++) if (x <= tab[i][0]) { var a = tab[i - 1], b = tab[i], f = (x - a[0]) / (b[0] - a[0]); return a[col] + (b[col] - a[col]) * f; } return tab[tab.length - 1][col]; }
  function venus(v) {
    var T = interp(VIRA, v.alt, 1), P = interp(VIRA, v.alt, 2) * 1e5, rhoC = P * 0.04401 / (8.314 * T), rhoA = P * 0.02897 / (8.314 * T), lift = rhoC - rhoA;
    var V = v.mass * 1e6 / lift, R = Math.cbrt(3 * V / (4 * Math.PI)), u = interp(VWIND, v.alt, 1);
    return { T: T, P: P, lift: lift, V: V, R: R, u: u, lap: 2 * Math.PI * (6051.8 + v.alt) * 1000 / u / 86400 };
  }
  S.venus = {
    cam: { yaw: 0.6, pitch: 0.12, dist: 5.2, min: 2.4, max: 14 },
    read: ['Altitude', 'Outside', 'Air inside lifts', 'Envelope needed', 'People, at 50 t each', 'Wind', 'Once round Venus'],
    ctl: [{ type: 'range', key: 'alt', label: 'Altitude', min: 40, max: 70, step: 0.5, value: 54, fmt: function (v) { return v.toFixed(1) + ' km'; } },
          { type: 'range', key: 'mass', label: 'Mass to float', min: 10, max: 1000, step: 10, value: 100, fmt: function (v) { return fmtBig(v * 1000) + ' t'; } },
          { type: 'range', key: 'spd', label: 'Time', min: 0, max: 4, step: 0.05, value: 1, fmt: function (v) { return v.toFixed(2) + '×'; } },
          { type: 'toggle', key: 'lab', label: 'Labels', value: true }],
    frag: COMMON + 'uniform float alt, rad;\n' +
      'float env(vec3 p){ vec3 q = p / vec3(rad, rad * 0.82, rad); return (length(q) - 1.0) * rad * 0.82; }\n' +
      'float deck(vec3 p){ vec3 q = p - vec3(0.0, -rad * 0.82 - 0.32, 0.0); float d = max(length(q.xz) - rad * 0.55, abs(q.y) - 0.07);\n' +
      '  for (int i = 0; i < 5; i++){ float a = float(i) * 1.2566; vec3 c = vec3(cos(a), 0.0, sin(a)) * rad * 0.32; d = min(d, length(q - c - vec3(0.0, 0.05, 0.0)) - 0.16 * rad); }\n' +
      '  d = min(d, length(q - vec3(0.0, 0.08, 0.0)) - 0.24 * rad);\n' +
      '  float teth = 1e3; for (int i = 0; i < 8; i++){ float a = float(i) * 0.7854; vec2 c = vec2(cos(a), sin(a)) * rad * 0.5; teth = min(teth, max(length(p.xz - c) - 0.012, abs(p.y + rad * 0.82 * 0.6) - rad * 0.3)); }\n' +
      '  return min(d, teth); }\n' +
      'float map(vec3 p){ return min(env(p), deck(p)); }\n' +
      'vec3 nrm(vec3 p){ vec2 e = vec2(0.003, 0.0); return normalize(vec3(map(p + e.xyy) - map(p - e.xyy), map(p + e.yxy) - map(p - e.yxy), map(p + e.yyx) - map(p - e.yyx))); }\n' +
      'void main(){ vec3 rd = rayDir(gl_FragCoord.xy), ro = cam; vec3 L = normalize(vec3(0.5, 0.55, -0.4));\n' +
      '  float hi = (alt - 40.0) / 30.0;\n' +
      '  vec3 sky = mix(vec3(0.42, 0.24, 0.08), vec3(0.85, 0.6, 0.3), clamp(rd.y * 1.2 + 0.35, 0.0, 1.0)); sky = mix(sky * 0.55, sky, hi);\n' +
      '  sky += vec3(1.0, 0.85, 0.55) * pow(max(dot(rd, L), 0.0), 18.0) * (0.3 + 0.9 * hi) + vec3(1.0, 0.95, 0.8) * pow(max(dot(rd, L), 0.0), 400.0) * hi * 3.0;\n' +
      '  vec3 col = sky;\n' +
      // the cloud deck below, streaming past in the super-rotation
      '  float yc = -3.2 - hi * 4.0; if (rd.y < 0.0) { float tc = (yc - ro.y) / rd.y; vec3 p = ro + rd * tc; vec3 q = vec3(p.x * 0.18 + t * 0.6, 0.0, p.z * 0.18);\n' +
      '    float c = fbm(q + fbm3(q * 0.5) * 1.5); vec3 cc = mix(vec3(0.38, 0.22, 0.08), vec3(1.0, 0.82, 0.5), smoothstep(0.3, 0.75, c)) * (0.5 + 0.5 * hi);\n' +
      '    col = mix(cc, sky, 1.0 - exp(-tc * (0.012 + 0.02 * (1.0 - hi)))); }\n' +
      '  float tt = 0.0, hit = -1.0; for (int i = 0; i < 90; i++){ vec3 p = ro + rd * tt; float d = map(p); if (d < 0.002) { hit = tt; break; } tt += d; if (tt > 40.0) break; }\n' +
      '  if (hit > 0.0) { vec3 p = ro + rd * hit, n = nrm(p); float isEnv = step(env(p), deck(p) + 0.001);\n' +
      '    float gore = smoothstep(0.96, 1.0, abs(cos(atan(p.z, p.x) * 12.0))) * 0.25 + smoothstep(0.97, 1.0, abs(cos(p.y / rad * 9.0))) * 0.12;\n' +
      '    vec3 base = mix(vec3(0.5, 0.42, 0.33), vec3(0.88, 0.86, 0.8) * (1.0 - gore), isEnv);\n' +
      '    base = mix(base, vec3(0.05, 0.08, 0.16), isEnv * step(0.55, p.y / (rad * 0.82)) * step(0.6, fract(atan(p.z, p.x) * 3.0)));\n' +   // solar film on the crown
      '    float dif = max(dot(n, L), 0.0), amb = 0.35 + 0.25 * n.y;\n' +
      '    vec3 c = base * (dif * vec3(1.0, 0.86, 0.62) * 1.1 + amb * vec3(0.6, 0.45, 0.25)) + vec3(1.0, 0.8, 0.5) * pow(max(dot(reflect(rd, n), L), 0.0), 30.0) * 0.4 * isEnv;\n' +
      '    float win = (1.0 - isEnv) * step(0.5, fract(p.x * 14.0 + p.z * 9.0)) * step(abs(n.y), 0.6); c += vec3(1.0, 0.75, 0.4) * win * 0.35;\n' +
      '    col = mix(c, sky, 1.0 - exp(-hit * 0.015)); }\n' +
      '  col = mix(col, vec3(0.8, 0.6, 0.32), (1.0 - hi) * 0.12);\n' +   // the haze thickens lower down
      '  o = vec4(tone(col * 0.9), 1.0); }',
    uniforms: function (gl, P) { var v = this._v; if (!v) return; var r = venus(v); gl.uniform1f(P.u('rad'), Math.max(0.35, Math.min(3.2, r.R / 340))); },
    tick: function (v) {
      this._v = v; var r = venus(v);
      return { 'Altitude': v.alt.toFixed(1) + ' km', 'Outside': (r.T - 273.15).toFixed(0) + ' °C, ' + (r.P / 1e5).toFixed(2) + ' bar' + (Math.abs(r.T - 293) < 15 && Math.abs(r.P / 1e5 - 1) < 0.5 ? ' (much like Earth)' : ''),
               'Air inside lifts': r.lift.toFixed(2) + ' kg per m³', 'Envelope needed': fmtBig(r.V) + ' m³: a ball ' + Math.round(2 * r.R) + ' m across',
               'People, at 50 t each': fmtBig(v.mass * 1000 / 50), 'Wind': r.u.toFixed(0) + ' m/s', 'Once round Venus': r.lap.toFixed(1) + ' Earth days' };
    },
    labels: function (v) {
      var rad = Math.max(0.35, Math.min(3.2, venus(v).R / 340));
      return [{ p: [rad * 0.72, rad * 0.5, 0], t: 'Envelope', s: 'filled with ordinary air: on Venus, breathable air is a lifting gas', red: true },
              { p: [0, rad * 0.82 * 0.9, -rad * 0.3], t: 'Solar film', s: 'sunlight above the clouds: about 2,600 W/m² at the top', small: true },
              { p: [rad * 0.55, -rad * 0.82 - 0.32, 0], t: 'The town', s: 'a shirt-sleeve deck under the envelope', small: true },
              { p: [3.5, -3.2 - (v.alt - 40) / 30 * 4.0, 2.5], t: 'Clouds of sulphuric acid', s: 'the deck drifts west with the wind', small: true }];
    }
  };

  // ---------------------------------------------------------------- a Moon base and its electric launch track
  var GM_MOON = 4.9048695e12, R_MOON = 1737400;
  function driver(v) {
    var a = v.acc * 9.80665, L = v.len * 1000, vx = Math.sqrt(2 * a * L), tt = vx / a, vo = Math.sqrt(GM_MOON / R_MOON), ve = Math.sqrt(2 * GM_MOON / R_MOON);
    var e = 0.5 * vx * vx, eGrid = e / 0.8;   // the electric drive at 80% efficiency
    return { a: a, v: vx, t: tt, vo: vo, ve: ve, e: e, eg: eGrid, P: eGrid * v.cargo * 1000 / 3.156e7 };
  }
  S.moon = {
    cam: { yaw: 0.35, pitch: 0.19, dist: 11, min: 4, max: 40 },
    read: ['Exit speed', 'Time on the track', 'Where it goes', 'Energy per kilogram', 'Average power for the cargo', 'Payload feels'],
    ctl: [{ type: 'range', key: 'len', label: 'Track length', min: 1, max: 20, step: 0.1, value: 10, fmt: function (v) { return v.toFixed(1) + ' km'; } },
          { type: 'range', key: 'acc', label: 'Acceleration', min: 3, max: 100, step: 1, value: 30, fmt: function (v) { return v + ' g'; } },
          { type: 'range', key: 'cargo', label: 'Cargo a year', min: 1000, max: 1000000, step: 1000, value: 100000, fmt: function (v) { return fmtBig(v) + ' t'; } },
          { type: 'range', key: 'spd', label: 'Time', min: 0, max: 4, step: 0.05, value: 1, fmt: function (v) { return v.toFixed(2) + '×'; } },
          { type: 'toggle', key: 'lab', label: 'Labels', value: true }],
    N: 400,
    frag: COMMON + 'uniform float len;\n' +
      'float hgt(vec2 p){ float h = 0.25 * fbm3(vec3(p * 0.08, 1.0)) + 0.04 * noise(vec3(p * 1.3, 2.0));\n' +
      '  for (int i = 0; i < 6; i++){ vec2 c = vec2(h1(float(i) * 7.1) - 0.5, h1(float(i) * 3.3) - 0.5) * 60.0; float r = 1.0 + 4.0 * h1(float(i) * 5.7); float d = length(p - c) / r;\n' +
      '    h += (d < 1.0 ? (d * d - 1.0) * 0.35 * r * 0.15 : 0.0) + 0.12 * r * 0.15 * exp(-pow((d - 1.0) * 5.0, 2.0)); }\n' +
      '  return h * smoothstep(0.3, 2.0, abs(p.y)); }\n' +
      'float track(vec3 p){ float hl = len * 0.5; vec3 q = p - vec3(0.0, 0.18, 0.0); float d = max(max(abs(q.x) - hl, abs(q.y) - 0.035), abs(q.z) - 0.06);\n' +
      '  float pyl = max(max(abs(mod(q.x + 0.25, 0.5) - 0.25) - 0.02, abs(q.z) - 0.02), max(abs(q.y + 0.1) - 0.1, abs(q.x) - hl)); return min(d, pyl); }\n' +
      'float domes(vec3 p){ float d = 1e3; for (int i = 0; i < 4; i++){ vec3 c = vec3(-len * 0.5 - 1.2 + float(i) * 0.7, 0.0, 1.0 + float(i - (i / 2) * 2) * 0.8); d = min(d, length(p - c) - 0.35); }\n' +
      '  d = min(d, max(length(p.xz - vec2(-len * 0.5 - 0.6, -1.0)) - 0.6, abs(p.y) - 0.04)); return d; }\n' +   // a landing pad
      'float map(vec3 p){ return min(min(p.y - hgt(p.xz), track(p)), domes(p)); }\n' +
      'vec3 nrm(vec3 p){ vec2 e = vec2(0.004, 0.0); return normalize(vec3(map(p + e.xyy) - map(p - e.xyy), map(p + e.yxy) - map(p - e.yxy), map(p + e.yyx) - map(p - e.yyx))); }\n' +
      'void main(){ vec3 rd = rayDir(gl_FragCoord.xy), ro = cam; vec3 L = normalize(vec3(0.8, 0.16, 0.25)); vec3 E = normalize(vec3(-0.5, 0.18, -0.85));\n' +
      '  vec3 col = vec3(stars(rd) * 0.8); float ed = acos(clamp(dot(rd, E), -1.0, 1.0));\n' +
      '  if (ed < 0.0166) { vec3 n = normalize(vec3((rd - E * dot(rd, E)) / 0.0166) + E * sqrt(max(0.0, 1.0 - pow(ed / 0.0166, 2.0)))); float lm = step(0.55, fbm3(n * 4.0));\n' +
      '    col = (mix(vec3(0.05, 0.15, 0.4), vec3(0.3, 0.32, 0.2), lm) + vec3(0.9) * smoothstep(0.55, 0.7, fbm3(n * 6.0 + 3.0))) * (0.15 + max(dot(n, L), 0.0)); }\n' +
      '  float tt = 0.0, hit = -1.0; for (int i = 0; i < 140; i++){ vec3 p = ro + rd * tt; float d = map(p); if (d < 0.002 * tt) { hit = tt; break; } tt += d * 0.7; if (tt > 120.0) break; }\n' +
      '  if (hit > 0.0) { vec3 p = ro + rd * hit, n = nrm(p); float dif = max(dot(n, L), 0.0);\n' +
      '    float sh = 1.0; float s = 0.05; for (int i = 0; i < 24; i++){ float d = map(p + L * s); sh = min(sh, 12.0 * d / s); s += clamp(d, 0.05, 1.0); if (sh < 0.01 || s > 20.0) break; } sh = clamp(sh, 0.0, 1.0);\n' +
      '    float kt = step(track(p), 0.003), kd = step(domes(p), 0.003);\n' +
      '    vec3 base = vec3(0.2, 0.195, 0.19) * (0.7 + 0.6 * noise(p * 6.0));\n' +
      '    base = mix(base, vec3(0.55, 0.57, 0.62) * (0.6 + 0.4 * step(0.5, fract(p.x * 8.0))), kt);\n' +   // the coils along the track
      '    base = mix(base, vec3(0.85, 0.84, 0.8), kd);\n' +
      '    col = base * (dif * sh * 1.9 + 0.012);\n' +
      '    col += vec3(1.0, 0.65, 0.3) * kd * step(0.85, fract(atan(p.z - 1.0, p.x) * 6.0)) * step(0.02, p.y) * step(p.y, 0.12) * 0.6; }\n' +   // windows
      '  o = vec4(tone(col * 1.15), 1.0); }',
    vert: VPTS + 'uniform float N, len, acc, spd;\n' +
      'void main(){ float id = float(gl_VertexID); float a = acc * 9.80665e-3, hl = len * 0.5; float ve = sqrt(2.0 * a * len), te = ve / a;\n' +   // km and seconds
      '  float per = 2.0, tau = mod(t - id * per, N * per);\n' +   // one launch every two seconds
      '  float x, y = 0.18; if (tau < te) x = -hl + 0.5 * a * tau * tau; else { float d = ve * (tau - te); x = hl + d; y += d * d / (2.0 * 1737.4) * 25.0; }\n' +   // the ground curving away, drawn 25 times higher
      '  if (x > 160.0) { gl_Position = vec4(2, 2, 2, 1); gl_PointSize = 0.0; vC = vec4(0); return; }\n' +
      '  if (!place(vec3(x, y, 0.0), 6.0)) { vC = vec4(0); return; } vC = vec4(1.0, 0.35, 0.25, tau < te ? 1.0 : 0.85); }',
    tick: function (v) {
      var r = driver(v), fate = r.v < r.vo ? ['falls back to the Moon', true] : r.v < r.ve ? 'lunar orbit (needs a kick to circularise)' : 'escapes the Moon: on to Earth orbit or L5';
      var kwh = r.e / 3.6e6;
      return { 'Exit speed': (r.v / 1000).toFixed(2) + ' km/s (orbit ' + (r.vo / 1000).toFixed(2) + ', escape ' + (r.ve / 1000).toFixed(2) + ')', 'Time on the track': r.t.toFixed(1) + ' s', 'Where it goes': fate,
               'Energy per kilogram': kwh.toFixed(2) + ' kWh, ' + (r.eg / 3.6e6).toFixed(2) + ' from the grid', 'Average power for the cargo': fmtSI(r.P, 'W'), 'Payload feels': v.acc + ' g: ore and water, not people' };
    },
    labels: function (v) {
      var hl = v.len / 2, r = driver(v);
      return [{ p: [0, 0.25, 0], t: 'Mass driver', s: v.len.toFixed(1) + ' km of coils: a linear motor, powered by sunlight', red: true },
              { p: [-hl - 1.0, 0.4, 1.4], t: 'The base', s: 'pressurised domes under regolith', small: true },
              { p: [-hl - 0.6, 0.05, -1.0], t: 'Landing pad', small: true },
              { p: [hl + 20, 0.18 + 400 / (2 * 1737.4) * 25, 0], t: 'Payloads', s: (r.v / 1000).toFixed(2) + ' km/s, one every two seconds', small: true },
              { p: [-0.5 * 180, 0.18 * 180, -0.85 * 180], t: 'Earth', s: 'about 2° across, as it really looks from the Moon', small: true }];
    }
  };

  // ---------------------------------------------------------------- greening the Sahara with desalinated water
  var DESAL = [['Tarfaya', 27.9, -12.9], ['Nouadhibou', 20.9, -17.0], ['Gabès', 33.9, 10.1], ['Benghazi', 32.1, 20.1], ['Marsa Matruh', 31.35, 27.2], ['Hurghada', 27.2, 33.8], ['Port Sudan', 19.6, 37.2]];
  var OASES = [[25.5, -9.0], [21.5, -12.0], [27.0, 5.5], [24.5, 9.5], [25.0, 17.5], [24.2, 23.3], [24.0, 28.5], [21.0, 33.0], [18.5, 30.0], [17.5, 8.5]];
  var PIPES = [[0, 0], [1, 1], [0, 2], [2, 3], [2, 2], [3, 4], [3, 5], [4, 6], [5, 7], [6, 8], [2, 9]];   // [plant, oasis]
  var SAHARA_KM2 = 9.2e6, NILE_KM3 = 84, DESAL_KM3 = 36;
  function sahara(v) {
    var m3 = v.water * 1e9, kwhDesal = m3 * v.kwh, kwhPump = m3 * (1000 * 9.81 * 400 / 0.8 / 3.6e6 + 0.1 * v.dist / 100);   // lift to 400 m at 80%, plus friction at 0.1 kWh/m³ per 100 km (assumed)
    var twh = (kwhDesal + kwhPump) / 1e9, km2 = m3 / 1.0 / 1e6;   // irrigated at one metre of water a year
    return { twh: twh, gw: twh * 1000 / 8766, km2: km2, frac: km2 / SAHARA_KM2, solar: twh * 1e9 / 220 / 1e6, co2: km2 * 100 * 5.5 };
  }
  S.sahara = {
    cam: { yaw: -2.88, pitch: 0.38, dist: 2.05, min: 1.35, max: 6 },
    read: ['Water', 'Land made green', 'Electricity for it', 'Solar land to make it', 'Carbon drawn down', 'Against today'],
    ctl: [{ type: 'range', key: 'water', label: 'Desalinated water', min: 5, max: 1500, step: 5, value: 200, fmt: function (v) { return v + ' km³ a year'; } },
          { type: 'range', key: 'kwh', label: 'Desalination energy', min: 2.5, max: 6, step: 0.1, value: 3.5, fmt: function (v) { return v.toFixed(1) + ' kWh/m³'; } },
          { type: 'range', key: 'dist', label: 'Pipe length', min: 100, max: 1500, step: 50, value: 700, fmt: function (v) { return v + ' km'; } },
          { type: 'range', key: 'spd', label: 'Time', min: 0, max: 4, step: 0.05, value: 1, fmt: function (v) { return v.toFixed(2) + '×'; } },
          { type: 'toggle', key: 'lab', label: 'Labels', value: true }],
    tex: '/assets/futures/land.png', N: PIPES.length * 80,
    frag: COMMON + 'uniform sampler2D land; uniform vec3 oz[10], dz[7]; uniform float grr, gsh;\n' +
      'void main(){ vec3 rd = rayDir(gl_FragCoord.xy), ro = cam; vec3 L = normalize(vec3(0.35, 0.55, -0.75));\n' +
      '  vec3 col = stars(rd) * vec3(0.85, 0.9, 1.0); vec2 h = sph(ro, rd, vec3(0), 1.0); float b = dot(-ro, rd), d = length(ro + rd * max(b, 0.0));\n' +
      '  if (h.x > 0.0) { vec3 n = normalize(ro + rd * h.x); float lat = asin(clamp(n.y, -1.0, 1.0)), lon = atan(-n.x, -n.z), la = degrees(lat), lo = degrees(lon);\n' +
      '    float lm = smoothstep(0.4, 0.6, texture(land, vec2(0.5 + lon / 6.2832, 0.5 - lat / 3.1416)).r); float dif = max(dot(n, L), 0.0), al = abs(lat) / 1.5708;\n' +
      '    float des = smoothstep(0.08, 0.16, al) * smoothstep(0.42, 0.3, al);\n' +
      '    vec3 ground = mix(vec3(0.12, 0.25, 0.1), vec3(0.72, 0.55, 0.33) * (0.85 + 0.3 * fbm3(n * 30.0)), des * smoothstep(0.35, 0.6, fbm3(n * 4.0 + 2.0) + 0.3 * des));\n' +
      '    float g = 0.0; for (int i = 0; i < 10; i++){ float k = length(n - oz[i]); g = max(g, smoothstep(grr * (1.1 + 0.5 * fbm3(n * 60.0)), grr * 0.5, k)); }\n' +   // green round each oasis
      '    for (int i = 0; i < 7; i++){ float k = length(n - dz[i]); g = max(g, smoothstep(grr * 0.9, grr * 0.3, k)); }\n' +
      '    float sahel = smoothstep(2.5 * gsh, 0.0, abs(la - 14.5)) * step(-17.0, lo) * step(lo, 40.0) * gsh * smoothstep(0.35, 0.55, fbm3(n * 40.0));\n' +   // and along the Sahel, a green wall
      '    g = max(g, sahel) * lm * step(-18.0, lo) * step(lo, 40.0) * step(12.0, la) * step(la, 34.0);\n' +
      '    ground = mix(ground, vec3(0.08, 0.3, 0.07) * (0.8 + 0.4 * fbm3(n * 80.0)), g * 0.9);\n' +
      '    vec3 sea = vec3(0.01, 0.05, 0.13) * (0.05 + dif) + vec3(1.0, 0.92, 0.8) * pow(max(dot(n, normalize(L - rd)), 0.0), 140.0) * dif * 0.8;\n' +
      '    vec3 c = mix(sea, ground * (0.05 + dif), lm); c = mix(c, vec3(0.9) * (0.06 + dif), smoothstep(0.76, 0.82, al) * lm);\n' +
      '    for (int i = 0; i < 7; i++){ float k = smoothstep(0.012, 0.007, length(n - dz[i])); c = mix(c, vec3(0.4, 0.8, 1.0), k); }\n' +   // the desalination plants
      '    c += vec3(0.3, 0.55, 1.0) * pow(1.0 - max(dot(n, -rd), 0.0), 3.0) * (0.2 + dif) * 0.8; col = c; }\n' +
      '  if (b > 0.0 && d > 1.0) col += vec3(0.3, 0.55, 1.0) * exp(-(d - 1.0) * 26.0) * 0.8 * max(dot(normalize(ro + rd * b), L) + 0.3, 0.0);\n' +
      '  o = vec4(tone(col * 1.1), 1.0); }',
    vert: VPTS + 'uniform vec3 aS[' + PIPES.length + '], aD[' + PIPES.length + ']; uniform float flow;\n' +
      'void main(){ int id = gl_VertexID; int k = id / 80; float i = float(id - k * 80);\n' +
      '  vec3 a = aS[k], b = aD[k]; float om = acos(clamp(dot(a, b), -1.0, 1.0)); float s = fract(i / 80.0 + t * 0.05 / max(om, 0.05));\n' +
      '  vec3 p = (sin((1.0 - s) * om) * a + sin(s * om) * b) / max(sin(om), 1e-4); p *= 1.002;\n' +
      '  vec3 dd = p - cam; float th = sphHit(cam, normalize(dd), vec3(0), 0.998); if (th > 0.0 && th < length(dd) - 0.003) { gl_Position = vec4(2, 2, 2, 1); gl_PointSize = 0.0; vC = vec4(0); return; }\n' +
      '  if (!place(p, 3.0 + 4.0 * flow)) { vC = vec4(0); return; } vC = vec4(0.35, 0.8, 1.0, 0.8); }',
    uniforms: function (gl, P) {
      var v = this._v; if (!v) return; var r = sahara(v);
      var oz = [], dz = []; OASES.forEach(function (o) { oz.push.apply(oz, ll(o[0], o[1])); }); DESAL.forEach(function (o) { dz.push.apply(dz, ll(o[1], o[2])); });
      gl.uniform3fv(P.u('oz'), oz); gl.uniform3fv(P.u('dz'), dz);
      var each = r.km2 * 0.7 / (OASES.length + DESAL.length * 0.5); gl.uniform1f(P.u('grr'), Math.sqrt(each / Math.PI) / 6371 * 2.5);   // radius of each green patch (drawn 2.5 times wider, so it shows)
      gl.uniform1f(P.u('gsh'), Math.min(1, r.km2 * 0.3 / 3e5));
    },
    qUniforms: function (gl, Q) {
      var S_ = [], D_ = []; PIPES.forEach(function (pp) { var a = DESAL[pp[0]], o = OASES[pp[1]]; S_.push.apply(S_, ll(a[1], a[2])); D_.push.apply(D_, ll(o[0], o[1])); });
      gl.uniform3fv(Q.u('aS'), S_); gl.uniform3fv(Q.u('aD'), D_); gl.uniform1f(Q.u('flow'), Math.min(1, (this._v ? this._v.water : 200) / 600));
    },
    tick: function (v) {
      this._v = v; var r = sahara(v);
      return { 'Water': v.water + ' km³ a year: ' + (v.water / NILE_KM3).toFixed(1) + ' Niles', 'Land made green': fmtBig(r.km2) + ' km², ' + (100 * r.frac).toFixed(1) + '% of the Sahara',
               'Electricity for it': fmtBig(r.twh) + ' TWh a year (' + fmtBig(r.gw) + ' GW)', 'Solar land to make it': fmtBig(r.solar) + ' km² of desert',
               'Carbon drawn down': fmtBig(r.co2 / 1e6) + ' million t CO₂ a year, once the trees grow', 'Against today': (v.water / DESAL_KM3).toFixed(1) + '× all the world’s desalination' };
    },
    labels: function (v) {
      var out = [];
      [0, 2, 4, 6].forEach(function (i) { var d = DESAL[i]; out.push({ p: ll(d[1], d[2]), t: d[0], s: 'desalination, solar powered', surf: true, small: true }); });
      out.push({ p: ll(24.2, 23.3), t: 'Kufra', s: 'oasis farms here already pump fossil water', surf: true, red: true, small: true });
      out.push({ p: ll(14.5, 0), t: 'The Sahel', s: 'a green wall against the desert', surf: true, small: true });
      out.push({ p: ll(30.0, 31.2), t: 'The Nile', s: NILE_KM3 + ' km³ a year at Aswan', surf: true, small: true });
      return out;
    }
  };

  // ---------------------------------------------------------------- a world high-speed rail network
  var CITY = { lis: ['Lisbon', 38.72, -9.14], mad: ['Madrid', 40.42, -3.7], par: ['Paris', 48.86, 2.35], lon: ['London', 51.51, -0.13], ber: ['Berlin', 52.52, 13.4], war: ['Warsaw', 52.23, 21.01], mos: ['Moscow', 55.76, 37.62],
    eka: ['Yekaterinburg', 56.84, 60.6], nov: ['Novosibirsk', 55.03, 82.92], irk: ['Irkutsk', 52.29, 104.28], bei: ['Beijing', 39.9, 116.4], sha: ['Shanghai', 31.23, 121.47], can: ['Guangzhou', 23.13, 113.26],
    han: ['Hanoi', 21.03, 105.85], bkk: ['Bangkok', 13.76, 100.5], kul: ['Kuala Lumpur', 3.14, 101.69], sin: ['Singapore', 1.35, 103.82], vie: ['Vienna', 48.21, 16.37], ist: ['Istanbul', 41.01, 28.98],
    ank: ['Ankara', 39.93, 32.86], teh: ['Tehran', 35.69, 51.39], del: ['Delhi', 28.61, 77.21], kol: ['Kolkata', 22.57, 88.36], kun: ['Kunming', 25.04, 102.71], dam: ['Damascus', 33.51, 36.29],
    cai: ['Cairo', 30.04, 31.24], kha: ['Khartoum', 15.5, 32.56], add: ['Addis Ababa', 9.03, 38.74], nai: ['Nairobi', -1.29, 36.82], dar: ['Dar es Salaam', -6.79, 39.21], lus: ['Lusaka', -15.39, 28.32],
    jnb: ['Johannesburg', -26.2, 28.05], cpt: ['Cape Town', -33.92, 18.42], cas: ['Casablanca', 33.57, -7.59], dak: ['Dakar', 14.72, -17.47], abj: ['Abidjan', 5.36, -4.01], los: ['Lagos', 6.52, 3.38],
    van: ['Vancouver', 49.28, -123.12], sfo: ['San Francisco', 37.77, -122.42], lax: ['Los Angeles', 34.05, -118.24], dal: ['Dallas', 32.78, -96.8], chi: ['Chicago', 41.88, -87.63], nyc: ['New York', 40.71, -74.01],
    mex: ['Mexico City', 19.43, -99.13], pan: ['Panama City', 8.98, -79.52], bog: ['Bogotá', 4.71, -74.07], lim: ['Lima', -12.05, -77.04], scl: ['Santiago', -33.45, -70.67], bue: ['Buenos Aires', -34.6, -58.38], sao: ['São Paulo', -23.55, -46.63] };
  var LINES = [['lis', 'mad', 'par', 'ber', 'war', 'mos', 'eka', 'nov', 'irk', 'bei', 'sha', 'can', 'han', 'bkk', 'kul', 'sin'], ['lon', 'par'], ['ber', 'vie', 'ist', 'ank', 'teh', 'del', 'kol', 'kun', 'can'],
               ['ank', 'dam', 'cai', 'kha', 'add', 'nai', 'dar', 'lus', 'jnb', 'cpt'], ['mad', 'cas', 'dak', 'abj', 'los'], ['van', 'sfo', 'lax', 'dal', 'chi', 'nyc'], ['dal', 'mex', 'pan', 'bog', 'lim', 'scl', 'bue', 'sao']];
  var SEGS = []; LINES.forEach(function (l) { for (var i = 1; i < l.length; i++) SEGS.push([l[i - 1], l[i]]); });
  function ckm(a, b) { return gcKm(['', CITY[a][1], CITY[a][2]], ['', CITY[b][1], CITY[b][2]]) * 1.15; }   // track runs about 15% longer than the great circle
  var NET_KM = SEGS.reduce(function (s, x) { return s + ckm(x[0], x[1]); }, 0);
  function route(ids) { var k = 0; for (var i = 1; i < ids.length; i++) k += ckm(ids[i - 1], ids[i]); return [k, ids.length - 2]; }
  var ROUTES = [['Lisbon to Beijing', ['lis', 'mad', 'par', 'ber', 'war', 'mos', 'eka', 'nov', 'irk', 'bei']], ['Cairo to Cape Town', ['cai', 'kha', 'add', 'nai', 'dar', 'lus', 'jnb', 'cpt']],
                ['London to Singapore', ['lon', 'par', 'ber', 'vie', 'ist', 'ank', 'teh', 'del', 'kol', 'kun', 'can', 'han', 'bkk', 'kul', 'sin']], ['New York to Los Angeles', ['nyc', 'chi', 'dal', 'lax']]];
  function fmtH(h) { var d = Math.floor(h / 24), hh = Math.round(h - d * 24); if (hh === 24) { d++; hh = 0; } return (d ? d + ' d ' : '') + hh + ' h'; }
  S.rail = {
    cam: { yaw: -2.09, pitch: 0.6, dist: 2.45, min: 1.5, max: 8 },
    read: ['Network', 'Top speed', 'Lisbon to Beijing', 'Cairo to Cape Town', 'London to Singapore', 'New York to Los Angeles', 'Energy per passenger-km'],
    ctl: [{ type: 'range', key: 'vmax', label: 'Top speed', min: 160, max: 600, step: 10, value: 350, fmt: function (v) { return v + ' km/h' + (v > 400 ? ' (maglev)' : ''); } },
          { type: 'range', key: 'stop', label: 'Minutes at each city', min: 0, max: 30, step: 1, value: 10, fmt: function (v) { return v + ' min'; } },
          { type: 'range', key: 'spd', label: 'Time', min: 0, max: 4, step: 0.05, value: 1, fmt: function (v) { return v.toFixed(2) + '×'; } },
          { type: 'toggle', key: 'lab', label: 'Labels', value: true }],
    tex: '/assets/futures/land.png', N: SEGS.length * 120,
    frag: S.grid.frag.replace('uniform vec3 sp[13];', 'uniform vec3 sp[13]; uniform vec3 cz[' + Object.keys(CITY).length + '];')
      .replace(/for \(int i = 0; i < 13; i\+\+\)\{[^\n]*\n/, "for (int i = 0; i < " + Object.keys(CITY).length + "; i++){ float k = smoothstep(0.012, 0.007, length(n - cz[i])); c = mix(c, vec3(1.0, 0.95, 0.85), k * 0.9); }\n"),
    vert: VPTS + 'uniform vec3 aS[' + SEGS.length + '], aD[' + SEGS.length + ']; uniform float aL[' + SEGS.length + ']; uniform float vmax;\n' +
      'void main(){ int id = gl_VertexID; int k = id / 120; float i = float(id - k * 120);\n' +
      '  vec3 a = aS[k], b = aD[k]; float om = acos(clamp(dot(a, b), -1.0, 1.0)); bool train = i >= 100.0; float s;\n' +
      '  if (train) { float j = i - 100.0; s = fract(t * vmax * 0.8 / aL[k] + floor(j / 4.0) * 0.2 + mod(j, 4.0) * 0.003 + h1(float(k) * 3.7)); }\n' +   // five trains a segment, four cars each, averaging 80% of top speed: one second is one hour
      '  else s = i / 99.0;\n' +
      '  vec3 p = (sin((1.0 - s) * om) * a + sin(s * om) * b) / max(sin(om), 1e-4); p *= 1.003;\n' +
      '  vec3 dd = p - cam; float th = sphHit(cam, normalize(dd), vec3(0), 0.998); if (th > 0.0 && th < length(dd) - 0.003) { gl_Position = vec4(2, 2, 2, 1); gl_PointSize = 0.0; vC = vec4(0); return; }\n' +
      '  if (!place(p, train ? 6.0 : 2.6)) { vC = vec4(0); return; } vC = train ? vec4(1.0, 0.95, 0.8, 1.0) : vec4(1.0, 0.25, 0.2, 0.75); }',
    uniforms: function (gl, P, st) {
      var Ls = ll(12, 60 + 25 * Math.sin(st.t * 0.05)); gl.uniform3fv(P.u('Ls'), Ls); this._L = Ls;
      var sp = []; for (var i = 0; i < 13; i++) sp.push(0, 0, 0); gl.uniform3fv(P.u('sp'), sp);
      var cz = []; Object.keys(CITY).forEach(function (k) { cz.push.apply(cz, ll(CITY[k][1], CITY[k][2])); }); gl.uniform3fv(P.u('cz'), cz);
    },
    qUniforms: function (gl, Q) {
      var S_ = [], D_ = [], Lk = []; SEGS.forEach(function (s) { S_.push.apply(S_, ll(CITY[s[0]][1], CITY[s[0]][2])); D_.push.apply(D_, ll(CITY[s[1]][1], CITY[s[1]][2])); Lk.push(ckm(s[0], s[1])); });
      gl.uniform3fv(Q.u('aS'), S_); gl.uniform3fv(Q.u('aD'), D_); gl.uniform1fv(Q.u('aL'), Lk);
    },
    tick: function (v) {
      var avg = v.vmax * 0.8, out = { 'Network': fmtBig(NET_KM) + ' km, ' + Object.keys(CITY).length + ' cities', 'Top speed': v.vmax + ' km/h, averaging ' + Math.round(avg) };
      ROUTES.forEach(function (r) { var x = route(r[1]); out[r[0]] = fmtH(x[0] / avg + x[1] * v.stop / 60) + ' (' + fmtBig(x[0]) + ' km)'; });
      var e = 0.03 + 0.05 * Math.pow(v.vmax / 300, 2);   // kWh per passenger-km: rolling and auxiliary loads, plus air drag rising with the square of speed
      out['Energy per passenger-km'] = e.toFixed(2) + ' kWh, against roughly 0.4 in jet fuel by air';
      return out;
    },
    labels: function () {
      var out = []; ['lis', 'bei', 'sin', 'cpt', 'nyc', 'lax', 'sao', 'del', 'mos', 'cai', 'los'].forEach(function (k, i) { out.push({ p: ll(CITY[k][1], CITY[k][2]), t: CITY[k][0], surf: true, small: true }); });
      out.push({ p: ll(CITY.bei[1], CITY.bei[2]), t: 'Beijing', s: 'China already runs about 48,000 km of high-speed line', surf: true, red: true });
      out.push({ p: ll(36.0, -5.6), t: 'Strait of Gibraltar', s: 'a tunnel, about 40 km', surf: true, small: true });
      out.push({ p: ll(8.0, -77.5), t: 'Darién Gap', s: 'the one missing link in the Americas', surf: true, small: true });
      return out;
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
    var ins = instrument(fig, sc), v = ins.v; sc._v = v;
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
    var tall = (function () { var r = fig.querySelector('.fx-wrap').getBoundingClientRect(); return r.width && r.height > r.width ? Math.min(1.9, Math.pow(r.height / r.width, 0.85)) : 1; })();   // a portrait screen: step back so the whole thing fits across
    var c = { yaw: sc.cam.yaw, pitch: sc.cam.pitch, dist: Math.min(sc.cam.max, sc.cam.dist * tall) }, tc = { yaw: c.yaw, pitch: c.pitch, dist: c.dist };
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
        gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA); common(Q); if (sc.qUniforms) sc.qUniforms(gl, Q, st);
        var n = sc.N;
        if (name === 'belt') { var NA = 40000, sh = ships(v.rate); gl.uniform1f(Q.u('NA'), NA); gl.uniform1f(Q.u('ships'), sh); n = NA + sh * 10; }
        gl.bindVertexArray(empty); gl.drawArrays(gl.POINTS, 0, n);
      }
      ins.set(sc.tick(v, st));
      if (sc.labels && now - labT > 33) { labT = now; drawLabels(sc.labels(v, st), pos, f, r, u, tanf); }
      if (sec) section(sec, v);
      requestAnimationFrame(frame);
    }
    var inView = false;
    function go() { if (inView && !document.hidden && !run) { run = true; last = 0; requestAnimationFrame(frame); } else if (!inView || document.hidden) run = false; }
    new IntersectionObserver(function (es) { inView = es[0].isIntersecting; go(); }, { rootMargin: '100px' }).observe(fig);
    document.addEventListener('visibilitychange', go);
  }
  function norm(a) { var l = Math.hypot(a[0], a[1], a[2]) || 1; return [a[0] / l, a[1] / l, a[2] / l]; }
  function cross(a, b) { return [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]; }

  Array.prototype.forEach.call(document.querySelectorAll('figure.fx[data-fx]'), start);
})();

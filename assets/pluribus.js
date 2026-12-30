/* Pluribus: ask the archive. Everything here happens in the reader's own browser.
   1. look: a model turns the question into a few searches; the word index (librarian/data, built by tools/build_librarian.py)
      ranks every passage for each of them with BM25, and the lists are merged;
   2. read: the best seven passages, numbered, go to the model, which may use nothing else and must say which it used;
   3. check: every quotation in the answer is looked for, word for word, in what it read. One that isn't there is struck out.
   The model is Qwen3 in the page itself (wllama, which is llama.cpp built for browsers), on the graphics chip if the browser lets it
   and on the processor if not; or one already running on this computer (anything that speaks the
   OpenAI chat API), or none, and then the passages alone are shown. */
(() => {
  'use strict';
  const root = document.querySelector('[data-pluribus]'); if (!root) return;
  const D = '/librarian/data/', ENGINE = '/assets/pluribus/', FILES = location.origin + '/api/model/', SHOW = 14;
  const $ = (s, r) => (r || root).querySelector(s), $$ = (s, r) => [...(r || root).querySelectorAll(s)];
  const esc = (s) => String(s).replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  const num = (n) => n.toLocaleString('en'), many = (n, a, b) => num(n) + ' ' + (n === 1 ? a : b);
  const keep = { get() { try { return JSON.parse(localStorage.getItem('tia-pluribus') || '{}'); } catch (e) { return {}; } }, set(o) { try { localStorage.setItem('tia-pluribus', JSON.stringify({ ...keep.get(), ...o })); } catch (e) {} } };

  /* ---------- the index ---------- */
  let busy = false, meta = null, works = null, stop = null, writers = [], started = null; const shards = {}, groups = {};
  async function gz(url) {
    const r = await fetch(url); if (!r.ok) throw new Error('Part of the index didn’t arrive. Check the connection and ask again.'); const b = new Uint8Array(await r.arrayBuffer());
    if (b[0] !== 0x1f || b[1] !== 0x8b) return JSON.parse(new TextDecoder().decode(b));   // the host had unpacked it already
    return new Response(new Blob([b]).stream().pipeThrough(new DecompressionStream('gzip'))).json();
  }
  const ready = () => started || (started = Promise.all(['meta', 'works'].map((f) => fetch(D + f + '.json').then((r) => r.json()))).then(([m, w]) => {
    meta = m; works = w; stop = new Set(m.stop); const by = new Map();
    w.forEach((x, i) => { x.e = i + 1 < w.length ? w[i + 1].s : m.n; if (!by.has(x.author)) by.set(x.author, { name: x.author, b: x.b, n: 0, works: [] }); const a = by.get(x.author); a.n += x.e - x.s; a.works.push(x); x.a = a; });
    writers = [...by.values()].sort((a, b) => a.b - b.b || (a.name < b.name ? -1 : 1)); writers.forEach((a, i) => { a.i = i; });
  }).catch((e) => { started = null; throw e; }));
  const words = (t) => (t.toLowerCase().match(/[\p{L}]+(?:['’][\p{L}]+)?/gu) || []).map((w) => w.replace(/’/g, "'"));
  const fnv = (s) => { let h = 0x811c9dc5; for (const b of new TextEncoder().encode(s)) { h ^= b; h = Math.imul(h, 0x01000193) >>> 0; } return h >>> 0; };
  const cached = (c, k, u) => c[k] || (c[k] = gz(D + u).catch((e) => { delete c[k]; throw e; }));
  const shard = (n) => cached(shards, n, 'i/' + String(n).padStart(4, '0') + '.gz'), group = (n) => cached(groups, n, 'c/' + String(n).padStart(3, '0') + '.gz');
  const workOf = (ci) => { let a = 0, b = works.length - 1; while (a < b) { const m = (a + b + 1) >> 1; if (works[m].s <= ci) a = m; else b = m - 1; } return works[a]; };
  const passage = async (ci) => { const p = (await group(Math.floor(ci / meta.group)))[ci % meta.group]; return { ci, w: works[p[0]], a: p[1], h: p[2], t: p[3] }; };
  function variants(t) { const v = [t]; if (t.length > 3) v.push(/s$/.test(t) && !/ss$/.test(t) ? t.slice(0, -1) : t + 's'); if (/ies$/.test(t)) v.push(t.slice(0, -3) + 'y'); else if (/y$/.test(t) && t.length > 3) v.push(t.slice(0, -1) + 'ies'); return v; }
  /* a writer's name in the question means that writer, so it steers the search and isn't looked for as a word */
  const surname = (a) => (a.name === 'Marx and Engels' ? 'marx and engels' : a.name.split(' ').pop().toLowerCase()), called = (a) => (a.name === 'Marx and Engels' ? ['marx', 'engels'] : [surname(a)]), label = (a) => (a.name === 'Marx and Engels' ? a.name : a.name.split(' ').pop());
  const named = (q) => { const w = new Set(words(q).map((x) => x.replace(/'s$/, ''))); return writers.filter((a) => (surname(a) === 'smith' ? /\badam smith\b/i.test(q) : surname(a) !== 'party' && called(a).some((x) => w.has(x)))); };
  async function rank(q, only) {
    const names = new Set(named(q).flatMap(called)), terms = [...new Set(words(q).map((w) => w.replace(/'s$/, '')).filter((w) => w.length > 1 && !stop.has(w) && !names.has(w)))]; if (!terms.length) return [];
    const look = terms.flatMap((t) => variants(t).map((v, i) => ({ t, v, w: i ? .6 : 1 }))); await Promise.all(look.map(async (l) => { l.p = (await shard(fnv(l.v) % meta.shards))[l.v]; }));
    const sc = new Map(), hit = new Map();
    for (const l of look) { if (!l.p) continue; const idf = Math.log(1 + (meta.n - l.p[0] + .5) / (l.p[0] + .5)); for (let i = 1; i < l.p.length; i += 2) { const ci = l.p[i], tf = l.p[i + 1]; if (only && !only.has(workOf(ci).a)) continue; sc.set(ci, (sc.get(ci) || 0) + l.w * idf * tf * 2.2 / (tf + 1.2 * (.25 + .75 * meta.lens[ci] / meta.avg))); if (!hit.has(ci)) hit.set(ci, new Set()); hit.get(ci).add(l.t); } }
    return [...sc].map(([ci, s]) => [ci, s * (.55 + .45 * hit.get(ci).size / terms.length)]).sort((a, b) => b[1] - a[1]).slice(0, 80);
  }
  /* several searches, one list. Passages that turn up in more than one search rise */
  async function find(qs, q, only, spread) {
    const lists = await Promise.all(qs.map((x) => rank(x, only))), f = new Map(); lists.forEach((l, k) => l.forEach(([ci], i) => f.set(ci, (f.get(ci) || 0) + (k ? 1 : 1.5) / (30 + i))));
    const top = [...f].sort((a, b) => b[1] - a[1]), ps = await Promise.all(top.slice(0, spread ? 60 : 36).map(([ci]) => passage(ci))), w = words(q), pairs = []; for (let i = 0; i + 1 < w.length; i++) if (!stop.has(w[i]) || !stop.has(w[i + 1])) pairs.push(' ' + w[i] + ' ' + w[i + 1] + ' ');
    ps.forEach((p) => { const low = ' ' + words(p.t).join(' ') + ' '; p.s = f.get(p.ci) * (1 + .18 * pairs.filter((x) => low.includes(x)).length); }); ps.sort((a, b) => b.s - a.s);
    const perW = {}, perA = {}, out = [], rest = []; for (const p of ps) { const a = p.w.a.i; if ((perW[p.w.id] = (perW[p.w.id] || 0) + 1) > 2 || (spread && (perA[a] = (perA[a] || 0) + 1) > 2)) rest.push(p); else out.push(p); }
    return { ps: out.concat(spread ? [] : rest).slice(0, SHOW), found: top.map((x) => x[0]) };
  }

  /* ---------- the skyline: every passage in the archive is one cell, every writer a tower, oldest on the left ---------- */
  const sky = $('[data-sky]'), tip = $('[data-tip]'); let L = null, lit = { found: [], read: [], cited: [] };
  function layout() {
    const W = sky.parentElement.clientWidth, d = Math.min(3, devicePixelRatio || 1), k = Math.max(1, Math.round((W < 700 ? 1 : 2) * d)), cols = Math.floor(W * d / k), gap = 2; let R = 20; const wide = (r) => writers.reduce((n, a) => n + Math.ceil(a.n / r) + gap, -gap); while (wide(R) > cols) R += 2;
    let x = Math.floor((cols - wide(R)) / 2); const T = writers.map((a) => { const w = Math.max(1, Math.ceil(a.n / R)), t = { a, x, w }; x += w + gap; return t; }); L = { W, d, k, cols, R, T, lab: Math.round(24 * d) };
    sky.width = cols * k; sky.height = R * k + L.lab; sky.style.width = cols * k / d + 'px'; sky.style.height = (R * k + L.lab) / d + 'px'; paint(); frame();
  }
  const cellOf = (ci) => { const w = workOf(ci), t = L.T[w.a.i]; let j = ci - w.s; for (const x of w.a.works) { if (x === w) break; j += x.e - x.s; } return [t.x + j % t.w, L.R - 1 - Math.floor(j / t.w)]; };
  function paint() {
    if (!L) return; const g = sky.getContext('2d'), c = getComputedStyle(sky), k = L.k, z = k > 1 ? k - (k > 3 ? 1 : 0) : 1; g.clearRect(0, 0, sky.width, sky.height); g.fillStyle = c.color; const any = lit.found.length;
    for (const t of L.T) { let j = 0; t.a.works.forEach((w, i) => { g.globalAlpha = (i % 2 ? .3 : .44) * (any ? .5 : 1); const n = w.e - w.s, a = j, b = j + n; for (let r = Math.floor(a / t.w); r * t.w < b; r++) { const x0 = Math.max(a - r * t.w, 0), x1 = Math.min(b - r * t.w, t.w); if (z === k) g.fillRect((t.x + x0) * k, (L.R - 1 - r) * k, (x1 - x0) * k, k); else for (let q = x0; q < x1; q++) g.fillRect((t.x + q) * k, (L.R - 1 - r) * k, z, z); } j = b; }); }
    const dots = (l, s, al, col) => { g.globalAlpha = al; g.fillStyle = col; for (const ci of l) { const [x, y] = cellOf(ci); g.fillRect((x + .5) * k - s * L.d / 2, (y + .5) * k - s * L.d / 2, s * L.d, s * L.d); } }; dots(lit.found, 3, .95, c.color); dots(lit.read, 8, 1, c.color); dots(lit.cited, 10, 1, c.getPropertyValue('--pl-red'));
    g.globalAlpha = 1; g.fillStyle = c.color; g.font = 13 * L.d + 'px ' + c.fontFamily; g.textBaseline = 'bottom'; let end = -9; const on = new Set([...lit.read, ...lit.cited].map((ci) => workOf(ci).a.i)); for (const t of L.T.slice().sort((a, b) => on.has(b.a.i) - on.has(a.a.i) || b.a.n - a.a.n)) { t.lab = null; const s = label(t.a), w = g.measureText(s).width, x = Math.max(0, Math.min(sky.width - w, (t.x + t.w / 2) * k - w / 2)); if (L.T.some((o) => o.lab && x < o.lab[1] + 9 * L.d && x + w > o.lab[0] - 9 * L.d)) continue; t.lab = [x, x + w]; g.globalAlpha = on.size && !on.has(t.a.i) ? .55 : .9; g.fillText(s, x, sky.height); } L.T.forEach((t) => { delete t.lab; }); g.globalAlpha = 1;
  }
  const at = (e) => { const b = sky.getBoundingClientRect(), x = Math.floor((e.clientX - b.left) * L.d / L.k), y = L.R - 1 - Math.floor((e.clientY - b.top) * L.d / L.k), t = L.T.find((o) => x >= o.x && x < o.x + o.w); if (!t || y < 0) return null; let j = y * t.w + x - t.x; for (const w of t.a.works) { if (j < w.e - w.s) return { w, ci: w.s + j }; j -= w.e - w.s; } return null; };
  const near = (e) => { const b = sky.getBoundingClientRect(), x = e.clientX - b.left, y = e.clientY - b.top; let best = null, bd = 9; for (const ci of [...lit.cited, ...lit.read]) { const [u, v] = cellOf(ci), q = Math.hypot((u + .5) * L.k / L.d - x, (v + .5) * L.k / L.d - y); if (q < bd) { bd = q; best = { w: workOf(ci), ci }; } } return best || at(e); };
  sky.addEventListener('pointermove', (e) => { if (!L) return; const p = near(e); sky.style.cursor = p ? 'pointer' : ''; tip.hidden = !p; if (p) { tip.textContent = p.w.author + ', ' + p.w.title + (p.w.year ? ', ' + p.w.year : ''); const b = sky.parentElement.getBoundingClientRect(), x = e.clientX - b.left; tip.style.left = Math.min(x + 14, Math.max(0, b.width - tip.offsetWidth)) + 'px'; tip.style.top = e.clientY - b.top + 18 + 'px'; } });
  sky.addEventListener('pointerleave', () => { tip.hidden = true; });
  sky.addEventListener('click', async (e) => { const p = L && near(e); if (!p) return; try { const q = await passage(p.ci); location.href = q.w.path + '#' + q.a; } catch (x) { say(x.message, 1); } });
  /* the picture: threads rising from the towers, each a run of passages, into a sun cut in slices. The passages it reads
     send up a thread of their own from their exact square, and the ones it cites stay red */
  const art = $('[data-art]'), hero = art.parentElement, calm = matchMedia('(prefers-reduced-motion: reduce)').matches; let A = null, rays = null, mx = -1, heat = 0, seen = true, raf = 0, prev = 0, born = 0;
  function frame() { if (!L) return; const b = hero.getBoundingClientRect(), k = sky.getBoundingClientRect(), w = $('.pl-word').getBoundingClientRect(), d = Math.min(2, devicePixelRatio || 1), small = b.width < 761; art.width = b.width * d; art.height = b.height * d;
    const sun = small ? { x: b.width * .64, y: w.bottom - b.top + 62, r: Math.min(104, b.width * .25) } : { x: b.width * .755, y: w.bottom - b.top + b.width * .035, r: Math.min(b.width * .142, 250) };
    const S = [], step = small ? 260 : 120; L.T.forEach((t) => { const n = Math.max(1, Math.round(t.a.n / step)), px = L.k / L.d; for (let i = 0; i < n; i++) { const c = Math.min(t.w - 1, Math.floor((i + .5) / n * t.w)), rows = Math.floor(t.a.n / t.w) + (c < t.a.n % t.w ? 1 : 0); S.push([k.left - b.left + (t.x + c + .5) * px, k.top - b.top + (L.R - rows) * px, Math.random() * 6.28, .5 + Math.random()]); } });
    A = { w: b.width, h: b.height, d, sun, S, small, kx: k.left - b.left, ky: k.top - b.top, red: '#D3141C', ink: getComputedStyle(hero).color }; rays = null; kick(); }
  function curve(x, y, a, sway, t) { const s = A.sun, u = (x - s.x) / A.w, ex = s.x + Math.max(-.93, Math.min(.93, u * 2.1)) * s.r, ey = s.y + Math.sqrt(Math.max(0, 1 - ((ex - s.x) / s.r) ** 2)) * s.r * .8, q = Math.sin(t * .5 + a) * sway; let lean = 0; if (mx >= 0) { const g = Math.exp(-(((x - mx) / 130) ** 2)); lean = (mx - x) * g * .5; } const m = (y - ey); return [x, y, x + q + lean, y - m * .56, ex + u * s.r * 1.3 + q * .6 + lean * .4, ey + m * .42, ex, ey]; }
  const bez = (c, t) => { const u = 1 - t, a = u * u * u, b = 3 * u * u * t, d = 3 * u * t * t, e = t * t * t; return [a * c[0] + b * c[2] + d * c[4] + e * c[6], a * c[1] + b * c[3] + d * c[5] + e * c[7]]; };
  function scene(now) {
    raf = 0; if (!A) return; if (now - prev < 30 && !calm) { raf = requestAnimationFrame(scene); return; } prev = now; const g = art.getContext('2d'), t = calm ? 1 : now / 1000, s = A.sun; heat += ((busy ? 1 : 0) - heat) * .06;
    if (!rays) { rays = [...new Set([...lit.cited, ...lit.read])].map((ci) => { const [x, y] = cellOf(ci), px = L.k / L.d; return [A.kx + (x + .5) * px, A.ky + (y + .5) * px, lit.cited.includes(ci), Math.random()]; }); born = now; }
    g.setTransform(A.d, 0, 0, A.d, 0, 0); g.clearRect(0, 0, A.w, A.h); const dim = rays.length ? .5 : 1, w = 8 + heat * 16;
    g.strokeStyle = A.ink; g.lineWidth = .7; g.globalAlpha = (A.small ? .42 : .4) * dim; g.beginPath(); for (const p of A.S) { const c = curve(p[0], p[1], p[2], w * p[3], t); g.moveTo(c[0], c[1]); g.bezierCurveTo(c[2], c[3], c[4], c[5], c[6], c[7]); } g.stroke();
    /* the sun: slices, each a little out of true, worse the harder it is working */
    g.globalAlpha = 1; g.fillStyle = A.red; const n = 46, hh = s.r * 2 / n; for (let i = 0; i < n; i++) { const y = -s.r + (i + .5) * hh, hw = Math.sqrt(Math.max(0, s.r * s.r - y * y)), low = i / n, slip = Math.sin(i * 1.7 + t * (1 + heat * 5)) * Math.sin(i * .37 - t * .7) * (3 + heat * 34) * (.35 + low), th = hh * (low < .42 ? 1.06 : 1.06 - (low - .42) * 1.35); g.fillRect(s.x - hw + slip, s.y + y - hh / 2, hw * 2, th); }
    const grow = calm ? 1 : Math.min(1, (now - born) / 1100), e = 1 - (1 - grow) ** 3; for (const r of rays) { const c = curve(r[0], r[1], r[3] * 6.28, 10, t); g.strokeStyle = r[2] ? A.red : A.ink; g.globalAlpha = r[2] ? 1 : .85; g.lineWidth = r[2] ? 3 : 1.5; g.beginPath(); for (let i = 0; i <= 40; i++) { const p = bez(c, i / 40 * e); i ? g.lineTo(p[0], p[1]) : g.moveTo(p[0], p[1]); } g.stroke(); if (r[2]) { g.fillStyle = A.red; g.beginPath(); g.arc(r[0], r[1], 6, 0, 6.3); g.fill(); } if (!calm && grow === 1) { const p = bez(c, (t * .22 + r[3]) % 1); g.fillStyle = r[2] ? A.red : A.ink; g.beginPath(); g.arc(p[0], p[1], r[2] ? 5 : 3, 0, 6.3); g.fill(); } }
    g.globalAlpha = 1; if (!calm && seen && !document.hidden) raf = requestAnimationFrame(scene);
  }
  const kick = () => { if (!raf && A) raf = requestAnimationFrame(scene); };
  new IntersectionObserver((e) => { seen = e[0].isIntersecting; if (seen) kick(); }).observe(hero); document.addEventListener('visibilitychange', () => { if (!document.hidden) kick(); });
  if (!calm) { hero.addEventListener('pointermove', (e) => { if (e.pointerType !== 'mouse') return; mx = e.clientX - hero.getBoundingClientRect().left; }); hero.addEventListener('pointerleave', () => { mx = -1; }); }
  function light(o) { Object.assign(lit, o); paint(); const on = new Set([...lit.read, ...lit.cited].map((ci) => workOf(ci).a.i)); root.classList.toggle('pl-lit', on.size > 0); rays = null; kick(); }

  /* ---------- the models ---------- */
  const QWEN = [['Qwen3-0.6B-Q4_K_M.gguf', 'Small', '0.4 GB', 'Runs nearly anywhere, phones included. Quick, and careless with detail.'], ['Qwen3-1.7B-Q4_K_M.gguf', 'Medium', '1.1 GB', 'Most laptops. Fine for short answers.'], ['Qwen3-4B-Q4_K_M.gguf', 'Large', '2.5 GB', 'Laptops with a decent graphics chip. It reads a good deal better.'], ['Qwen3-8B-Q4_K_M.gguf', 'Largest', '5 GB', 'Desktops and gaming laptops.']];
  let gpu = !!navigator.gpu, engine = null, engineId = '', lib = null, thread = [], halt = null;
  const val = (n) => { const r = $(`input[name="${n}"]:checked`); return r ? r.value : ''; }, mode = () => val('pl-mode') || 'search', way = () => val('pl-way') || 'answer', qwen = () => QWEN.find((m) => m[0] === val('pl-qwen')) || QWEN[0];
  /* what it can read at once: on the processor every word it reads costs time, so it gets fewer passages and writes less */
  const lim = () => (mode() === 'qwen' && !gpu ? { read: 4, w: 100, ctx: 2560, out: 260, long: 380 } : { read: 7, w: 180, ctx: 4096, out: 560, long: 750 });
  const say = (t, bad) => { const s = $('[data-status]'); s.textContent = t; s.classList.toggle('bad', !!bad); };
  const bar = (n) => { $('[data-bar]').style.width = n + '%'; };
  const wasm = () => { try { return typeof WebAssembly === 'object' && typeof WebAssembly.instantiate === 'function'; } catch (e) { return false; } }, quiet = { debug() {}, log() {}, warn() {}, error: (...a) => console.warn('Pluribus:', ...a) };
  const engineLib = async () => { if (!lib) { lib = await import(ENGINE + 'wllama.js').catch(() => { throw new Error('The engine didn’t load. Check the connection and ask again.'); }); Object.assign(lib.DOWNLOAD_CONFIG, { partSize: 32 << 20, savePrefixEvery: 32 << 20 }); } return lib; };   // small steps, so a broken download loses little
  const abs = (f) => new URL(ENGINE + f, location.href).href, off = async () => { const e = engine; engine = null; engineId = ''; if (e) await e.exit().catch(() => {}); }, net = (t) => /fetch|network|http|status|\b(50\d|40\d)\b/i.test(t);
  /* our own address first, and Hugging Face itself if that fails. Whichever one worked is remembered, because the saved file goes by its address */
  const sources = (m) => { const a = [FILES + m[0], 'https://huggingface.co/unsloth/' + m[0].replace('-Q4_K_M.gguf', '-GGUF') + '/resolve/main/' + m[0]], k = (keep.get().from || {})[m[0]]; return k ? [k, ...a.filter((x) => x !== k)] : a; };
  async function start(m, ngl) { let bad; for (const u of sources(m)) { try { const w = await startFrom(u, m, ngl); keep.set({ from: { ...(keep.get().from || {}), [m[0]]: u } }); return w; } catch (e) { if (halt.signal.aborted || !net(String((e && e.message) || e))) throw e; bad = bad || e; } } throw bad; }
  async function startFrom(u, m, ngl) {
    const L = await engineLib(), w = new L.Wllama({ default: abs('wllama.wasm') }, { logger: quiet, allowOffline: true }); w.setCompat({ wasm: abs('compat.wasm') });
    try { await w.loadModelFromUrl(u, { retries: 4, n_ctx: lim().ctx, n_parallel: 1, n_batch: ngl ? 1024 : 128, n_ubatch: ngl ? 512 : 128, n_gpu_layers: ngl, signal: halt.signal, progressCallback: ({ loaded, total }) => { const n = Math.floor(loaded / total * 100); bar(n); say(n < 100 ? `Downloading Qwen3, ${n}% of ${m[2]}. Only this once.` : 'Starting it up…'); } }); return w; } catch (e) { await w.exit().catch(() => {}); throw e; }
  }
  async function load(m) {
    if (engine && engineId === m[0]) return engine; say('Starting the engine…'); await off(); if (navigator.storage && navigator.storage.persist) navigator.storage.persist().catch(() => {});
    try { engine = await start(m, gpu ? 99999 : 0); } catch (e) {
      if (halt.signal.aborted) throw new Error('Stopped.'); if (!gpu || net(String(e && e.message))) throw plainly(e);
      console.warn('Pluribus: the graphics chip refused it, so it goes to the processor.', e); noGPU(); say('Trying it on the processor…'); try { engine = await start(m, 0); } catch (x) { throw plainly(x); }
    }
    engineId = m[0]; bar(0); keep.set({ got: [...new Set([...(keep.get().got || []), m[0]])] }); return engine;
  }
  function plainly(e) { const t = String((e && e.message) || e); console.warn('Pluribus:', e); if (/quota|space/i.test(t)) return new Error('There isn’t room for it on this device. Free some space, or take a smaller size.'); if (net(t)) return new Error('The download broke off. Ask again and it carries on from where it stopped.'); if (/memory|alloc|oom|abort/i.test(t)) return new Error('That size doesn’t fit in this browser’s memory. Take a smaller one.'); return new Error('The model wouldn’t start here (' + t.slice(0, 120) + '). Try a smaller size, or another browser.'); }
  async function ask(msgs, max, onText) {
    if (mode() === 'qwen') {
      const e = await load(qwen()); let out = '', first = true; say(onText ? 'Reading…' : 'Working out what to look for…');
      try {
        for await (const c of await e.createChatCompletion({ messages: msgs, stream: true, temperature: .25, top_p: .9, max_tokens: max, penalty_repeat: 1.05, cache_prompt: true, return_progress: true, abortSignal: halt.signal, chat_template_kwargs: { enable_thinking: false } })) {
          const g = c.prompt_progress; if (g && g.total && first && onText) { const n = Math.round(g.processed / g.total * 100); bar(n); say(`Reading, ${n}%`); }
          const d = c.choices && c.choices[0] && c.choices[0].delta && c.choices[0].delta.content; if (d) { if (first) { first = false; bar(0); } out += d; if (onText) onText(out); }
        }
      } catch (x) { if (!halt.signal.aborted) { await off(); throw plainly(x); } } return out;
    }
    const base = ($('[data-base]').value || 'http://localhost:11434').replace(/\/+$/, '').replace(/\/v1$/, ''), model = $('[data-model]').value || 'qwen3:8b'; let r;
    try { r = await fetch(base + '/v1/chat/completions', { method: 'POST', signal: halt.signal, headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ model, messages: msgs, stream: true, temperature: .25, max_tokens: max + 200 }) }); } catch (e) { if (halt.signal.aborted) return ''; throw new Error('Nothing answered at ' + base + '. Is the model running, and is it allowed to talk to this site? The steps are under “Which model answers”.'); }
    if (!r.ok) throw new Error('The model on this computer answered with an error, ' + r.status + '. Check its name.'); const rd = r.body.getReader(), dec = new TextDecoder(); let buf = '', out = '';
    try { for (;;) { const x = await rd.read(); if (x.done) break; buf += dec.decode(x.value, { stream: true }); const l = buf.split('\n'); buf = l.pop(); for (const s of l) { const d = s.trim(); if (!d.startsWith('data:') || d.endsWith('[DONE]')) continue; try { const c = JSON.parse(d.slice(5)).choices[0].delta.content; if (c) { out += c; if (onText) onText(out); } } catch (e) {} } } } catch (e) { if (!halt.signal.aborted) throw e; } return out;
  }
  const bare = (t) => t.replace(/<think>[\s\S]*?(<\/think>|$)/g, '').trim();
  async function plan(q) {
    const t = bare(await ask([{ role: 'system', content: 'You help search a library of Marx, Engels, Lenin, the communist left and older philosophers. Given a question, write three short searches of two to five words each, in English, using words those writers would have used themselves. One search on each line. No numbers, no quotation marks, nothing else.' }, { role: 'user', content: q + ' /no_think' }], 70));
    return [...new Set(t.split('\n').map((l) => l.replace(/^[\s\d.)*•-]+/, '').replace(/["“”]/g, '').trim()).filter((l) => l && l.split(/\s+/).length <= 8 && words(l).some((w) => !stop.has(w))))].slice(0, 3);
  }
  const SYS = 'You answer questions from an archive of political and philosophical texts. Use only the numbered passages you are given. After each claim put the number of the passage it comes from, like [1] or [2][4]. When you quote, copy the words exactly from a passage and put them in quotation marks. Never invent a quotation, a date or a title, and add nothing from outside the passages. Say which writer holds which view. Passages headed Marx and Engels may be by either of them, or a note by their editors. If the passages do not answer the question, say so plainly. ';
  function prompt(q, ps, cmp) {
    const m = [{ role: 'system', content: SYS + (cmp ? 'Go through it writer by writer: what each one says about the question, in their own terms, then where they agree and where they differ. Do not judge between them. ' : `Answer in ${lim().read < 7 ? 'three to five' : 'four to eight'} sentences. `) + 'Write in the language of the question.' }], last = thread[thread.length - 1];
    if (last && last.text) m.push({ role: 'user', content: last.q }, { role: 'assistant', content: last.text.replace(/\s*\[[\d,\s]+\]/g, '').slice(0, 700) });
    m.push({ role: 'user', content: 'Passages:\n\n' + ps.map((p, i) => `[${i + 1}] ${p.w.author}, ${piece(p)}${p.w.title}${p.w.year ? ' (' + p.w.year + ')' : ''}:\n${p.t.split(/\s+/).slice(0, lim().w).join(' ')}`).join('\n\n') + '\n\nQuestion: ' + q + ' /no_think' }); return m;
  }

  /* ---------- checking the quotations ---------- */
  const norm = (s) => s.toLowerCase().replace(/[‘’`´]/g, "'").replace(/[^\p{L}\p{N}']+/gu, ' ').replace(/(^|\s)'+|'+(\s|$)/g, '$1$2').replace(/\s+/g, ' ').trim();
  function where(quote, ps) { const bits = quote.split(/\s*(?:\.\s?\.\s?\.|…|\[[^\]]*\])\s*/).map(norm).filter(Boolean); if (!bits.length) return -1; return ps.findIndex((p) => { const t = ' ' + (p.norm || (p.norm = norm(p.t))) + ' '; let i = 0; return bits.every((b) => { const k = t.indexOf(' ' + b + ' ', i); if (k < 0) return false; i = k + b.length; return true; }); }); }
  function render(text, ps, done) {
    const t = bare(text), used = new Set(), st = { ok: 0, bad: 0 }, cite = (n) => { const p = ps[n - 1]; if (!p) return ''; used.add(p.ci); return `<a class="pl-c" href="${esc(p.w.path)}#${esc(p.a)}" title="${esc(p.w.author + ', ' + p.w.title)}">${n}</a>`; };
    const plain = (s) => esc(s).replace(/\*\*(.+?)\*\*/g, '<b>$1</b>').replace(/^#+\s*/gm, '').replace(/\[(\d+(?:\s*[,;]\s*\d+)*)\]/g, (m, l) => l.split(/[,;]/).map((x) => cite(+x)).join('')).replace(/ +([.,;])/g, '$1');
    let h = '', i = 0; if (done) for (const m of t.matchAll(/“([^”]{2,900})”|"([^"\n]{2,900})"/g)) {
      const s = m[1] || m[2], body = s.replace(/\s*\[\d+\]/g, ''), n = norm(body).split(' ').length; h += plain(t.slice(i, m.index)); i = m.index + m[0].length; if (n < 4) { h += '“' + plain(s) + '”'; continue; }
      const k = where(body, ps); if (k >= 0) { st.ok++; h += `<q class="ok">${esc(body)}</q>`; if (!new RegExp('^[^\\w\\[]{0,3}(\\[\\d+\\])*\\[' + (k + 1) + '\\]').test(t.slice(i, i + 24))) h += cite(k + 1); } else { st.bad++; h += `<q class="bad" title="These words aren’t in the passages it read">${esc(body)}</q>`; }
    }
    h += plain(t.slice(i)); return { html: h.split(/\n{2,}/).filter((x) => x.trim()).map((x) => '<p>' + x.trim().replace(/\n/g, '<br>') + '</p>').join(''), used: [...used], ...st };
  }

  /* ---------- a question ---------- */
  const piece = (p) => (p.w.author === 'Marx and Engels' && p.h ? (p.h === p.h.toUpperCase() ? p.h.charAt(0) + p.h.slice(1).toLowerCase().replace(/\b(marx|engels|hegel|paris|german|germany|france|french|england|english|prussian?|russian?|america|europe|commune|ireland|irish|india|china|proudhon|ricardo|smith)\b/g, (x) => x[0].toUpperCase() + x.slice(1)).replace(/^[ivxlc]+(?=\.)/i, (x) => x.toUpperCase()).replace(/^((?:[IVXLC]+|\d+)\. )([a-z])/, (x, y, z) => y + z.toUpperCase()).replace(/^(Ch\. \d+: )([a-z])/, (x, y, z) => y + z.toUpperCase()) : p.h) + ', in ' : '');
  function source(p, i, qw) { const w = p.t.split(/\s+/), t = esc(w.slice(0, 75).join(' ') + (w.length > 75 ? ' …' : '')).replace(/[\p{L}']+/gu, (x) => (qw.has(x.toLowerCase()) ? '<mark>' + x + '</mark>' : x)); return `<li data-ci="${p.ci}"><a href="${esc(p.w.path)}#${esc(p.a)}"><span class="pl-n">${i}</span><span class="pl-by"><b>${esc(p.w.author)}</b> ${esc(piece(p) + p.w.title)}${p.w.year ? ', ' + esc(p.w.year) : ''}</span><span class="pl-x">${t}</span></a></li>`; }
  function consent(box, m) { return new Promise((ok) => { const d = document.createElement('div'); d.className = 'pl-get'; d.innerHTML = `<p>The passages are below. To write an answer from them, your browser has to download the model first: ${m[2]}, once. After that it stays on this device.${gpu ? '' : ' This browser can’t use the graphics chip, so give it a minute or two for each answer.'}</p><div class="pl-row"><button type="button" class="pl-b on">Download ${m[2]} and answer</button><button type="button" class="pl-b">The passages are enough</button></div>`; const [y, n] = $$('button', d); y.onclick = () => { d.remove(); ok(true); }; n.onclick = () => { d.remove(); ok(false); }; box.append(d); }); }
  async function run() {
    const q = $('[data-q]').value.trim(); if (!q || busy) return; busy = true; halt = new AbortController(); root.classList.add('pl-busy'); $('[data-go]').textContent = 'Stop'; $('[data-q]').blur();
    const cmp = way() === 'compare', m = mode(), pick = $('[data-writer]').value, turn = document.createElement('article'); turn.className = 'pl-turn'; turn.innerHTML = `<h2>${esc(q)}</h2><p class="pl-trace"></p><div class="pl-ans" aria-live="polite"></div><div class="pl-src"></div>`;
    $('[data-thread]').prepend(turn); $('[data-thread]').hidden = false; const tr = $('.pl-trace', turn),  ans = $('.pl-ans', turn), src = $('.pl-src', turn), note = (t) => { const s = document.createElement('span'); s.textContent = t; tr.append(s); }, rec = { q, text: '' };
    try {
      await ready(); light({ found: [], read: [], cited: [] }); say(`Searching ${num(meta.n)} passages…`); const last = thread[thread.length - 1], full = last && (words(q).filter((w) => !stop.has(w)).length < 3 || /\b(he|she|it|they|them|that|this|his|her|their)\b/i.test(q)) ? last.q + ' ' + q : q, who = named(q), only = pick ? new Set([writers[+pick]]) : who.length && !(cmp && who.length < 2) ? new Set(who) : null;
      let qs = [full], hit = await find(qs, full, only, cmp); const show = () => { const qw = new Set(words(qs.join(' ')).filter((w) => !stop.has(w) && w.length > 2)), a = m === 'search' ? hit.ps.length : lim().read; src.innerHTML = `<h3>${m === 'search' ? 'Passages, best first' : 'What it read'}</h3><ol>${hit.ps.slice(0, a).map((p, i) => source(p, i + 1, qw)).join('')}</ol>` + (hit.ps.length > a ? `<details><summary>${many(hit.ps.length - a, 'more passage', 'more passages')} it found and didn’t use</summary><ol>${hit.ps.slice(a).map((p, i) => source(p, a + i + 1, qw)).join('')}</ol></details>` : ''); light({ found: hit.found, read: hit.ps.slice(0, a).map((p) => p.ci), cited: [] }); };
      if (hit.ps.length) show(); const model = m === 'qwen' && !engine && !(keep.get().got || []).includes(qwen()[0]) && hit.ps.length ? (say('Found some. One thing first.'), await consent(ans, qwen())) : m !== 'search';
      if (model && lim().read === 7) { say('Working out what to look for…'); const more = await plan(full).catch((e) => { if (e instanceof TypeError || halt.signal.aborted) return []; throw e; }); if (more.length) { note('Searched for: ' + more.join('; ')); qs = [full, ...more]; hit = await find(qs, full, only, cmp); } }
      if (!hit.ps.length) { ans.innerHTML = '<p>Nothing in the archive matches those words. Try others, or ask about a writer by name.</p>'; say(''); return; }
      show(); const read = hit.ps.slice(0, lim().read); note(`Found ${many(hit.found.length, 'passage', 'passages')} by ${many(new Set(hit.found.map((c) => workOf(c).a.i)).size, 'writer', 'writers')}`);
      if (only) note('Only ' + [...only].map((a) => a.name).join(' and ')); if (!model) { if (m !== 'search') $('h3', src).textContent = 'Passages, best first'; say(''); return; }
      say('Reading…'); note('Read ' + read.length); let raw = 0; rec.text = bare(await ask(prompt(q, read, cmp), cmp ? lim().long : lim().out, (t) => { if (raw) return; raw = requestAnimationFrame(() => { raw = 0; if (!rec.text) { say('Writing…'); ans.innerHTML = render(t, read).html; } }); }));
      if (!rec.text) { ans.innerHTML = halt.signal.aborted ? '<p>Stopped.</p>' : '<p>The model had nothing to say. Ask it again, or try a bigger one.</p>'; return; }
      const r = render(rec.text, read, true), all = r.ok + r.bad; ans.innerHTML = r.html; light({ cited: r.used }); $$('li', src).forEach((l) => l.classList.toggle('used', r.used.includes(+l.dataset.ci)));
      note(all ? (r.bad ? `Checked ${many(all, 'quotation', 'quotations')}, and ${r.bad} of them ${r.bad === 1 ? 'isn’t' : 'aren’t'} in the text` : all === 1 ? 'Checked 1 quotation, and it’s in the text' : `Checked ${all} quotations, and they’re all in the text`) : 'It didn’t quote anybody'); if (!r.used.length) note('It didn’t say where it got this, so don’t rely on it');
      const foot = document.createElement('div'); foot.className = 'pl-row'; foot.innerHTML = '<button type="button" class="pl-b">Copy the answer</button>'; foot.firstChild.onclick = async (e) => { const b = e.currentTarget; try { await navigator.clipboard.writeText(copy(q, ans, read, r.used)); b.textContent = 'Copied'; } catch (x) { b.textContent = 'The browser wouldn’t copy it'; } setTimeout(() => { b.textContent = 'Copy the answer'; }, 2500); }; ans.append(foot); say('');
    } catch (e) { say(e.message || String(e), true); if (!ans.innerHTML) ans.innerHTML = src.innerHTML ? '' : '<p>That didn’t work.</p>'; }
    finally { thread.push(rec); busy = false; bar(0); root.classList.remove('pl-busy'); $('[data-go]').textContent = 'Ask'; $('[data-again]').hidden = false; $('[data-q]').value = ''; $('[data-q]').placeholder = 'Ask something else'; if (halt.signal.aborted) say('Stopped.'); }
  }
  function copy(q, ans, read, used) { const c = ans.cloneNode(true); $$('.pl-row', c).forEach((x) => x.remove()); $$('.pl-c', c).forEach((x) => { x.textContent = ' [' + x.textContent + ']'; }); $$('q', c).forEach((x) => { x.textContent = x.className === 'bad' ? '[words that aren’t in the text, removed]' : '“' + x.textContent + '”'; }); return q + '\n\n' + $$('p', c).map((p) => p.textContent.trim()).join('\n\n') + '\n\n' + read.map((p, i) => (used.includes(p.ci) ? `[${i + 1}] ${p.w.author}, ${p.w.title}${p.w.year ? ', ' + p.w.year : ''}: ${location.origin}${p.w.path}#${p.a}\n` : '')).join('') + '\nWritten by a small AI model from these passages. Check it before you use it.'; }

  /* ---------- the page ---------- */
  $('[data-qwen]').innerHTML = QWEN.map((m, i) => `<label><input type="radio" name="pl-qwen" value="${m[0]}"${i === 0 ? ' checked' : ''}><span><b>${m[1]}, ${m[2]}</b><small>${m[3]}</small></span></label>`).join('');
  const sync = () => { root.dataset.mode = mode(); keep.set({ mode: mode(), way: way(), base: $('[data-base]').value, model: $('[data-model]').value, qwen: val('pl-qwen') }); };
  const tick = (n, v) => { const e = $(`input[name="${n}"][value="${v}"]`); if (e && !e.disabled) e.checked = true; };
  const was = keep.get(); for (const k of ['mode', 'way', 'qwen']) if (was[k]) tick('pl-' + k, was[k]); if (was.base) $('[data-base]').value = was.base; if (was.model) $('[data-model]').value = was.model;
  function noGPU() { gpu = false; $('[data-nogpu]').hidden = false; }
  const can = (async () => {                                       // a browser can have the interface and no chip behind it
    try { if (!navigator.gpu || !await navigator.gpu.requestAdapter()) noGPU(); } catch (e) { noGPU(); }
    if (!wasm()) { $('[data-nogpu]').textContent = 'This browser can’t run a model at all, so you’ll get the passages.'; const r = $('input[value="qwen"]'); r.disabled = true; if (r.checked) tick('pl-mode', 'search'); }
    if (!QWEN.some((m) => m[0] === was.qwen) && gpu && !matchMedia('(pointer: coarse)').matches) tick('pl-qwen', QWEN[1][0]); root.dataset.mode = mode();
  })();
  root.addEventListener('change', sync); root.dataset.mode = mode();
  $('[data-form]').addEventListener('submit', (e) => { e.preventDefault(); if (busy) { halt.abort(); say('Stopping…'); return; } can.then(run); });
  $$('[data-try]').forEach((b) => b.addEventListener('click', () => { if (busy) return; $('[data-q]').value = b.textContent; tick('pl-way', b.dataset.try || 'answer'); can.then(run); }));
  $('[data-again]').addEventListener('click', () => { if (busy) return; thread = []; $('[data-thread]').replaceChildren(); $('[data-thread]').hidden = true; $('[data-again]').hidden = true; light({ found: [], read: [], cited: [] }); say(''); $('[data-q]').focus(); });
  $('[data-forget]').addEventListener('click', async () => { const m = qwen(); if (busy) return; try { const L = await engineLib(); if (engineId === m[0]) await off(); await new L.ModelManager({ allowOffline: true, logger: quiet }).cacheManager.deleteMany((e) => ((e.metadata && e.metadata.originalURL) || e.name).includes(m[0])); keep.set({ got: (keep.get().got || []).filter((x) => x !== m[0]) }); say(m[1] + ' is off this device.'); } catch (e) { say(e.message || String(e), true); } });
  $('[data-origin]').textContent = location.origin; const ask0 = new URLSearchParams(location.search).get('q'); if (ask0) { $('[data-q]').value = ask0.slice(0, 400); can.then(run); }
  ready().then(() => { $('[data-writer]').insertAdjacentHTML('beforeend', writers.map((a, i) => [a, i]).sort((x, y) => (surname(x[0]) < surname(y[0]) ? -1 : 1)).map(([a, i]) => `<option value="${i}">${esc(a.name)}</option>`).join('')); (document.fonts ? document.fonts.ready : Promise.resolve()).then(layout); let t = 0, w = innerWidth; addEventListener('resize', () => { if (innerWidth === w) return; w = innerWidth; clearTimeout(t); t = setTimeout(layout, 150); }); new MutationObserver(paint).observe(document.documentElement, { attributes: true, attributeFilter: ['data-theme'] }); new ResizeObserver(() => { if (A && Math.abs(hero.offsetHeight - A.h) > 2) frame(); }).observe(hero); }).catch(() => say('The index didn’t load. Reload the page to try again.', true));
})();

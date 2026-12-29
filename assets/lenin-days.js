/* Lenin, day by day: a line for each year, a mark for each thing he wrote, and one bright column for the day you pick. */
(async () => {
  const root = document.querySelector('[data-lenin]'), $ = s => root.querySelector(s), cv = $('[data-art]'), tip = $('[data-tip]'), selD = $('[data-d]'), selM = $('[data-m]');
  const M = 'January February March April May June July August September October November December'.split(' '), LEN = [31, 29, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31], Y0 = 1893, YN = 31;
  const start = LEN.map((_, i) => LEN.slice(0, i).reduce((a, b) => a + b, 0)), doy = (m, d) => start[m - 1] + d - 1, back = n => { let m = 0; while (n >= LEN[m]) n -= LEN[m++]; return [m + 1, n + 1]; };
  const isL = t => /^(letter|telegram|note to|telephone|telephoned|to (?!the pop)|direct|postcard)/i.test(t), still = matchMedia('(prefers-reduced-motion: reduce)').matches;
  let data; try { data = await (await fetch(root.dataset.src)).json(); } catch { $('[data-h]').textContent = 'The list didn’t load. Reload the page to try again.'; return; }
  const P = data.p.map(([y, m, d, t, w, v, a]) => ({ y, m, d, t, w, l: isL(t), u: `/archive/lenin/${data.v[v][0]}/#${a}`, n: d && d <= LEN[m - 1] ? doy(m, d) : -1 }));
  const by = Array.from({ length: 366 }, () => []); P.forEach(p => p.n >= 0 && by[p.n].push(p));
  let day, beam = 0, W, H, g, base, L = 58, T = 40, raf = 0;
  const now = new Date(), hash = /^#(\d\d?)-(\d\d?)$/.exec(location.hash);
  day = hash && +hash[1] >= 1 && +hash[1] <= 12 && +hash[2] >= 1 && +hash[2] <= LEN[hash[1] - 1] ? doy(+hash[1], +hash[2]) : doy(now.getMonth() + 1, now.getDate()); beam = day;
  const shown = p => $('[data-l]').checked || !p.l, x = n => L + (n + .5) * (W - L - 16) / 366, row = () => (H - T - 14) / YN, y = yr => T + (yr - Y0 + .5) * row();
  function mark(c, p, k, hot) {
    const h = Math.min(row() * 2.6, 2 + Math.sqrt(p.w) * row() / 34), a = hot ? 1 : p.l ? .55 : .85;
    c.globalAlpha = a; c.fillStyle = hot ? '#FFF6F2' : p.l ? '#CDA19A' : '#F0232B'; const w = hot ? 3 : Math.max(1.1, (W - L) / 620);
    c.fillRect(x(p.n) - w / 2 + (k % 5 - 2) * w * .5, y(p.y) + row() * .38 - h, w, h); c.globalAlpha = 1;
  }
  function paint() {                                    // the whole picture without the bright column, kept as an image
    const r = Math.min(devicePixelRatio || 1, 2); W = cv.clientWidth; H = cv.clientHeight; L = W < 600 ? 40 : 74; cv.width = W * r; cv.height = H * r; g = cv.getContext('2d'); g.setTransform(r, 0, 0, r, 0, 0);
    base = document.createElement('canvas'); base.width = cv.width; base.height = cv.height; const c = base.getContext('2d'); c.setTransform(r, 0, 0, r, 0, 0); c.fillStyle = '#070102'; c.fillRect(0, 0, W, H);
    c.font = `${W < 600 ? 11 : 13}px ${getComputedStyle(document.body).fontFamily}`; c.textBaseline = 'middle';
    for (let i = 0; i < YN; i++) { c.fillStyle = '#24090C'; c.fillRect(L, y(Y0 + i) + row() * .38, W - L - 16, 1); if (row() > 15 || i % 2 === 0) { c.fillStyle = '#A97A74'; c.textAlign = 'right'; c.fillText(Y0 + i, L - 9, y(Y0 + i) + row() * .2); } }
    c.textAlign = 'left'; M.forEach((m, i) => { c.fillStyle = '#A97A74'; c.fillText(W < 600 ? m[0] : W < 1000 ? m.slice(0, 3) : m, x(start[i]), 18); c.fillStyle = '#3E1216'; c.fillRect(x(start[i]) - 1, 28, 1, 7); });
    P.forEach((p, i) => p.n >= 0 && shown(p) && mark(c, p, i)); draw();
  }
  function draw() {
    g.drawImage(base, 0, 0, W, H); const b = x(beam), gr = g.createLinearGradient(b - 46, 0, b + 46, 0); gr.addColorStop(0, 'rgba(240,35,43,0)'); gr.addColorStop(.5, 'rgba(240,35,43,.34)'); gr.addColorStop(1, 'rgba(240,35,43,0)');
    g.fillStyle = gr; g.fillRect(b - 46, 28, 92, H); g.fillStyle = '#FF4A4A'; g.fillRect(b - .5, 28, 1, H); by[Math.round(beam)].forEach((p, i) => shown(p) && mark(g, p, i, 1));
  }
  function slide() { const d = day - beam; beam = still || Math.abs(d) < .6 ? day : beam + d * .22; draw(); raf = beam === day ? 0 : requestAnimationFrame(slide); }
  function list() {
    const [m, d] = back(day), L2 = by[day].filter(shown).sort((a, b) => a.y - b.y || a.l - b.l), box = $('[data-list]'), h = $('[data-h]'); h.textContent = `${d} ${M[m - 1]}`; box.textContent = '';
    if (selD.length !== LEN[m - 1]) { selD.textContent = ''; for (let i = 1; i <= LEN[m - 1]; i++) selD.add(new Option(i, i)); } selD.value = d; selM.value = m;
    let yr = 0, col; for (const p of L2) {
      if (p.y !== yr) { const r = document.createElement('div'), b = document.createElement('b'); col = document.createElement('div'); r.className = 'ld-y'; b.textContent = yr = p.y; r.append(b, col); box.append(r); }
      const a = document.createElement('a'), s = document.createElement('span'); a.href = p.u; a.textContent = p.t; s.textContent = `${p.w.toLocaleString('en')} words`; a.append(s); col.append(a);
    }
    if (!L2.length) { const e = document.createElement('p'); e.textContent = 'Only letters and telegrams on this day. Tick the box to see them.'; box.append(e); }
  }
  function go(n, keep) { day = (n + 366) % 366; const [m, d] = back(day); if (!keep) try { history.replaceState(null, '', `#${m}-${d}`); } catch {} list(); if (!raf) raf = requestAnimationFrame(slide); }
  const at = e => { const r = cv.getBoundingClientRect(); return [Math.max(0, Math.min(365, Math.round((e.clientX - r.left - L) / (W - L - 16) * 366 - .5))), e.clientX - r.left, e.clientY - r.top]; };
  cv.addEventListener('pointermove', e => {
    if (e.pointerType === 'touch') return; const [n, px, py] = at(e), yr = Math.floor((py - T) / row()) + Y0; let best = null;
    for (let k = -2; k <= 2; k++) for (const p of by[n + k] || []) if (p.y === yr && shown(p) && (!best || Math.abs(p.n - n) < Math.abs(best.n - n) || p.n === best.n && p.w > best.w)) best = p;
    tip.hidden = !best; if (best) { const [m, d] = back(best.n); tip.textContent = `${d} ${M[m - 1]} ${best.y}: ${best.t}`; tip.style.transform = `translate(${Math.min(px + 14, W - 290)}px, ${Math.min(py + 14, H - 70)}px)`; }
  });
  cv.addEventListener('pointerleave', () => { tip.hidden = true; }); cv.addEventListener('click', e => go(at(e)[0]));
  cv.addEventListener('keydown', e => { const k = { ArrowLeft: -1, ArrowRight: 1, PageUp: -30, PageDown: 30 }[e.key]; if (k) { e.preventDefault(); go(day + k); } });
  root.querySelectorAll('[data-step]').forEach(b => b.addEventListener('click', () => go(day + +b.dataset.step))); $('[data-today]').addEventListener('click', () => { const t = new Date(); go(doy(t.getMonth() + 1, t.getDate())); });
  selM.addEventListener('change', () => go(doy(+selM.value, Math.min(+selD.value, LEN[selM.value - 1])))); selD.addEventListener('change', () => go(doy(+selM.value, +selD.value)));
  $('[data-l]').addEventListener('change', () => { list(); paint(); }); $('[data-form]').addEventListener('submit', e => e.preventDefault());
  let t; new ResizeObserver(() => { clearTimeout(t); t = setTimeout(paint, 60); }).observe(cv); list(); paint(); document.fonts?.ready.then(paint);
})();

/* BEHIND JUPITER — SIM-02. A tube shooter: ride the rim of the transit tube, carry the last box through six sectors,
   past Helios-Orbital, to the fleet behind Jupiter. Each sector is a tube with a different number of sides. */
(() => {
  'use strict';
  const G = window.TIAGame;
  const wrap = document.getElementById('game');
  const cv = document.getElementById('bj-cv');
  const g = cv.getContext('2d');
  const MONO = "'JetBrains Mono', ui-monospace, monospace";
  const RED = '#E8222A', INK = '#F2ECE4', DIM = '#A89C95', AMBER = '#F2B33D', GREEN = '#39D98A', BLUE = '#4DA3FF', CYAN = '#7FE3FF';
  let W = 960, H = 540, dpr = 1;

  const over = document.createElement('div'); over.className = 'g-over'; wrap.appendChild(over);
  const forceBtn = document.createElement('button'); forceBtn.type = 'button'; forceBtn.className = 'bj-force'; forceBtn.textContent = 'FORCE'; forceBtn.setAttribute('aria-label', 'Use Force: clears the tube'); wrap.appendChild(forceBtn);

  const fit = () => {
    const r = wrap.getBoundingClientRect();
    dpr = Math.min(2, window.devicePixelRatio || 1);
    W = r.width; H = r.height;
    cv.width = Math.round(W * dpr); cv.height = Math.round(H * dpr);
    cv.style.width = W + 'px'; cv.style.height = H + 'px';
  };
  window.addEventListener('resize', fit);
  fit();

  /* ------------------------------------------------------------ the sectors: one tube shape each */
  const SECTORS = [
    { name: 'SECTOR 1 · THE BELT', sub: 'Six sides. Rocks split when you hit them.', sides: 6, star: 0, quota: 16, rate: 1.25, mix: { rock: 5, drone: 3 }, col: BLUE },
    { name: 'SECTOR 2 · LEDGER FIELD', sub: 'Eight sides. Auditors leave lines in the tube: shoot them down before the jump.', sides: 8, star: 0, quota: 22, rate: 1.05, mix: { drone: 4, rock: 2, auditor: 3 }, col: '#6FB8FF' },
    { name: 'SECTOR 3 · EXCLUSION ZONE', sub: 'Five sides, and the walls lean in.', sides: 5, star: 0.32, quota: 26, rate: 0.95, mix: { drone: 4, auditor: 2, picket: 2, rock: 2 }, col: '#9C8CFF' },
    { name: 'SECTOR 4 · THE PICKET LINE', sub: 'Four sides. Helios pickets fire down the lanes.', sides: 4, star: 0, quota: 26, rate: 0.85, mix: { picket: 4, drone: 3, auditor: 1 }, col: AMBER },
    { name: 'SECTOR 5 · THE APPROACH', sub: 'Ten sides. Jupiter is close.', sides: 10, star: 0.18, quota: 32, rate: 0.72, mix: { drone: 5, picket: 3, auditor: 2, rock: 2 }, col: '#FF9F43' },
    { name: 'SECTOR 6 · HELIOS-ORBITAL', sub: 'Twelve sides. Break every plate of the station.', sides: 12, star: 0, quota: 14, rate: 1.1, mix: { drone: 4, picket: 1 }, col: RED, boss: true },
  ];
  const shape = (sec) => Array.from({ length: sec.sides }, (_, i) => {
    const a = -Math.PI / 2 + Math.PI / sec.sides + i * 2 * Math.PI / sec.sides;
    const r = sec.star && i % 2 ? 1 - sec.star : 1;
    return [Math.cos(a) * r, Math.sin(a) * r];
  });

  /* ------------------------------------------------------------ projection: depth 0 is the rim, 1 the far end */
  const DEPTH = 6.2;
  let cam = { x: 0, y: 0 };
  const proj = (x, y, z) => {
    const R = Math.min(W, H * 1.15) * (W < H ? 0.48 : 0.43), s = 1 / (1 + z * DEPTH);
    const cx = W / 2, cy = H * 0.47;
    return [cx + (x * R + cam.x) * s, cy + (y * R + cam.y) * s, s];
  };
  // a point along lane i at fraction t across it, at depth z
  const lanePt = (V, i, t, z) => {
    const n = V.length, a = V[((i % n) + n) % n], b = V[(((i + 1) % n) + n) % n];
    return proj(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, z);
  };

  /* ------------------------------------------------------------ state */
  let S = null;
  const keys = {};
  const rnd = (a, b) => a + Math.random() * (b - a);
  const stars = Array.from({ length: 160 }, () => ({ a: rnd(0, Math.PI * 2), r: rnd(0.05, 1), z: rnd(0, 1) }));
  let autoFire = false;

  function newGame() {
    S = { t: 0, score: 0, hull: 3, shield: 1, force: 2, rapid: 0, inv: 2, fireCd: 0, moveCd: 0, over: false, won: false, paused: false,
      sec: 0, V: null, lane: 0, pos: 0, spawned: 0, spawnT: 1.5, foes: [], shots: [], eshots: [], spikes: [], drops: [], parts: [], texts: [],
      warp: 0, warpFrom: null, kills: 0, boss: null, flash: 0, banner: 0 };
    enterSector(0);
  }
  function enterSector(k) {
    const sec = SECTORS[k];
    S.sec = k; S.V = shape(sec); S.lane = Math.floor(sec.sides / 2) % sec.sides; S.pos = S.lane;
    S.spawned = 0; S.spawnT = 1.6; S.foes = []; S.shots = []; S.eshots = []; S.spikes = []; S.drops = [];
    S.boss = sec.boss ? { plates: Array(sec.sides).fill(3), core: 12, fireT: 2, rot: 0 } : null;
    S.banner = 3.2;
  }

  /* ------------------------------------------------------------ sound */
  const sfx = {
    fire: () => G.tone({ f: 880, f2: 420, d: 0.06, v: 0.05, type: 'square' }),
    hit: () => G.noise({ d: 0.15, v: 0.18, cut: 2400 }),
    boom: () => G.noise({ d: 0.5, v: 0.32, cut: 900 }),
    move: () => G.tone({ f: 180, d: 0.03, v: 0.03, type: 'triangle' }),
    pick: () => { G.tone({ f: 660, d: 0.08, v: 0.08 }); G.tone({ f: 990, d: 0.1, v: 0.08, delay: 0.07 }); },
    hurt: () => { G.noise({ d: 0.6, v: 0.4, cut: 600 }); G.tone({ f: 120, f2: 40, d: 0.5, v: 0.2, type: 'sawtooth' }); },
    warp: () => G.tone({ f: 120, f2: 1600, d: 1.6, v: 0.12, type: 'sawtooth' }),
    force: () => { G.noise({ d: 0.9, v: 0.4, cut: 3000 }); G.tone({ f: 60, f2: 900, d: 0.7, v: 0.2, type: 'sine' }); },
  };

  /* ------------------------------------------------------------ spawning */
  function pickType(mix) {
    const tot = Object.values(mix).reduce((a, b) => a + b, 0); let r = Math.random() * tot;
    for (const k in mix) { r -= mix[k]; if (r <= 0) return k; }
    return 'drone';
  }
  function spawn() {
    const sec = SECTORS[S.sec], n = sec.sides, type = pickType(sec.mix), lane = Math.floor(Math.random() * n), boost = 1 + S.sec * 0.08;
    const f = { type, lane, z: 1, hp: 1, t: 0, step: 0 };
    if (type === 'drone') { f.v = rnd(0.16, 0.24) * boost; }
    if (type === 'rock') { f.v = rnd(0.1, 0.15) * boost; f.hp = 2; f.big = true; f.spin = rnd(0, 6); }
    if (type === 'auditor') { f.v = rnd(0.12, 0.17) * boost; f.turn = rnd(0.15, 0.35); f.back = false; f.spike = { lane, z: 1 }; S.spikes.push(f.spike); }
    if (type === 'picket') { f.v = 0.18 * boost; f.stop = rnd(0.55, 0.8); f.fireT = rnd(0.8, 1.8); f.hp = 2; }
    S.foes.push(f);
  }

  /* ------------------------------------------------------------ actions */
  function fire() {
    if (S.fireCd > 0 || S.warp) return;
    S.fireCd = S.rapid > 0 ? 0.075 : 0.14;
    if (S.shots.length > 8) return;
    S.shots.push({ lane: S.lane, z: 0.01 });
    sfx.fire();
  }
  function useForce() {
    if (!S || S.over || S.won || S.warp || S.force <= 0) return;
    S.force--; S.flash = 0.5; sfx.force();
    S.foes.forEach(f => { burst(f.lane, f.z, f.type === 'rock' ? '#C9B8A6' : RED, 14); S.score += 50; S.kills++; });
    S.foes = []; S.eshots = [];
    if (S.boss) S.boss.plates = S.boss.plates.map(p => Math.max(0, p - 1));
  }
  function damage() {
    if (S.inv > 0 || S.warp) return;
    if (S.shield > 0) { S.shield--; S.inv = 1.4; sfx.hit(); text('SHIELD HELD', AMBER); return; }
    S.hull--; S.inv = 2.2; S.flash = 0.35; sfx.hurt(); burst(S.lane, 0, INK, 26);
    S.foes = S.foes.filter(f => f.z > 0.35); S.eshots = [];
    if (S.hull <= 0) { S.over = true; setTimeout(() => endScreen(false), 1400); }
  }
  function burst(lane, z, col, n) {
    const p = lanePt(S.V, lane, 0.5, z);
    for (let i = 0; i < n; i++) { const a = rnd(0, Math.PI * 2), v = rnd(40, 220) * p[2] * 1.6; S.parts.push({ x: p[0], y: p[1], vx: Math.cos(a) * v, vy: Math.sin(a) * v, life: rnd(0.4, 0.9), col }); }
  }
  function text(s, col) { S.texts.push({ s, col: col || INK, life: 1.6 }); }
  function kill(f) {
    S.kills++; sfx.hit();
    const pts = { drone: 150, rock: 100, auditor: 250, picket: 300 }[f.type] || 100;
    S.score += pts; burst(f.lane, f.z, f.type === 'rock' ? '#C9B8A6' : f.type === 'picket' ? AMBER : RED, 12);
    if (f.type === 'rock' && f.big) {
      const n = S.V.length;
      [-1, 1].forEach(d => S.foes.push({ type: 'rock', lane: (f.lane + d + n) % n, z: f.z, hp: 1, v: f.v * 1.4, big: false, spin: rnd(0, 6), t: 0 }));
    }
    if (Math.random() < 0.09) S.drops.push({ kind: ['B', 'P', 'F', 'B'][Math.floor(Math.random() * 4)], lane: f.lane, z: f.z });
  }

  /* ------------------------------------------------------------ update */
  function update(dt) {
    if (!S || S.paused) return;
    S.t += dt;
    const sec = SECTORS[S.sec], n = S.V.length;
    S.banner = Math.max(0, S.banner - dt); S.flash = Math.max(0, S.flash - dt); S.inv = Math.max(0, S.inv - dt);
    S.fireCd -= dt; S.moveCd -= dt; S.rapid = Math.max(0, S.rapid - dt);

    // the jump between sectors: dive down the tube
    if (S.warp) {
      S.warp += dt;
      if (S.warp > 2.2) {
        S.warp = 0;
        if (S.sec + 1 < SECTORS.length) { enterSector(S.sec + 1); text('SECTOR ' + (S.sec + 1), CYAN); }
      }
      updateParts(dt); return;
    }
    if (S.over || S.won) { updateParts(dt); return; }

    // moving around the rim
    const left = keys.ArrowLeft || keys.KeyA, right = keys.ArrowRight || keys.KeyD;
    if ((left || right) && S.moveCd <= 0) { S.lane = (S.lane + (left ? -1 : 1) + n) % n; S.moveCd = 0.09; sfx.move(); }
    if (touch && touch.steps) { S.lane = (S.lane + touch.steps + n * 10) % n; touch.steps = 0; }
    let d = S.lane - S.pos; if (d > n / 2) d -= n; if (d < -n / 2) d += n;
    S.pos += d * Math.min(1, dt * 22); S.pos = (S.pos + n) % n;
    if (keys.Space || autoFire) fire();

    // camera leans away from the player, so the tube turns as you go round it
    const mid = lanePt(S.V, S.lane, 0.5, 0);
    const tx = -(mid[0] - W / 2) * 0.22, ty = -(mid[1] - H * 0.47) * 0.22;
    cam.x += (tx - cam.x) * Math.min(1, dt * 4); cam.y += (ty - cam.y) * Math.min(1, dt * 4);

    // spawning
    S.spawnT -= dt;
    if (S.spawned < sec.quota && S.spawnT <= 0) { spawn(); S.spawned++; S.spawnT = sec.rate * rnd(0.6, 1.3); }

    // shots
    S.shots.forEach(s => { s.z += dt * 2.4; });
    S.shots = S.shots.filter(s => {
      if (s.z > 1) {
        if (S.boss) {
          const b = S.boss;
          if (b.plates[s.lane] > 0) { b.plates[s.lane]--; sfx.hit(); burst(s.lane, 1, RED, 6); S.score += 40; if (!b.plates[s.lane]) { S.score += 400; sfx.boom(); } }
          else if (b.plates.every(p => p <= 0)) { b.core--; burst(s.lane, 1, AMBER, 8); S.score += 80; if (b.core <= 0) winGame(); }
        }
        return false;
      }
      for (const f of S.foes) if (f.lane === s.lane && Math.abs(f.z - s.z) < 0.055) { f.hp--; if (f.hp <= 0) { f.dead = true; kill(f); } else { sfx.hit(); burst(f.lane, f.z, DIM, 4); } return false; }
      for (const e of S.eshots) if (e.lane === s.lane && Math.abs(e.z - s.z) < 0.05) { e.dead = true; S.score += 20; return false; }
      for (const sp of S.spikes) if (sp.lane === s.lane && s.z >= sp.z - 0.02 && sp.z < 1) { sp.z = Math.min(1, sp.z + 0.09); S.score += 10; burst(sp.lane, sp.z, GREEN, 3); return false; }
      return true;
    });

    // enemies
    S.foes.forEach(f => {
      if (f.dead) return;
      f.t += dt;
      if (f.type === 'drone') {
        if (f.z > 0) f.z = Math.max(0, f.z - f.v * dt);
        else { // on the rim: crawl towards the player one lane at a time
          f.step += dt;
          if (f.step > 0.55) { f.step = 0; let dd = S.lane - f.lane; if (dd > n / 2) dd -= n; if (dd < -n / 2) dd += n; if (dd) f.lane = (f.lane + Math.sign(dd) + n) % n; }
        }
        if (f.z === 0 && f.lane === S.lane) { f.dead = true; burst(f.lane, 0, RED, 10); damage(); }
      } else if (f.type === 'rock') {
        f.z -= f.v * dt; f.spin += dt * 2;
        if (f.z <= 0) { f.dead = true; if (f.lane === S.lane) damage(); }
      } else if (f.type === 'auditor') {
        if (!f.back) { f.z -= f.v * dt; if (f.z <= f.turn) f.back = true; f.spike.z = Math.min(f.spike.z, f.z); }
        else { f.z += f.v * dt * 0.8; if (f.z >= 1) f.dead = true; }
      } else if (f.type === 'picket') {
        if (f.z > f.stop) f.z -= f.v * dt;
        else {
          f.fireT -= dt; f.step += dt;
          if (f.fireT <= 0) { S.eshots.push({ lane: f.lane, z: f.z }); f.fireT = rnd(1.2, 2.2) - S.sec * 0.08; G.tone({ f: 300, f2: 150, d: 0.08, v: 0.04, type: 'sawtooth' }); }
          if (f.step > 2.4) { f.step = 0; f.lane = (f.lane + (Math.random() < 0.5 ? -1 : 1) + n) % n; }
        }
      }
    });
    S.foes = S.foes.filter(f => !f.dead);
    S.spikes = S.spikes.filter(sp => sp.z < 1);

    // enemy shots come up the lanes
    S.eshots.forEach(e => { e.z -= dt * 0.55; if (e.z <= 0 && !e.dead) { e.dead = true; if (e.lane === S.lane) damage(); } });
    S.eshots = S.eshots.filter(e => !e.dead);

    // the station
    if (S.boss) {
      const b = S.boss; b.rot += dt * 0.4; b.fireT -= dt;
      if (b.fireT <= 0) { b.fireT = rnd(0.7, 1.4); const lanes = b.plates.map((p, i) => i).filter(i => b.plates[i] > 0); const l = lanes.length ? lanes[Math.floor(Math.random() * lanes.length)] : Math.floor(Math.random() * n); S.eshots.push({ lane: l, z: 0.98 }); }
      if (S.spawned >= sec.quota && S.foes.length < 3 && Math.random() < dt * 0.6) { spawn(); }
    }

    // pick-ups ride up to the rim
    S.drops.forEach(p => { p.z -= dt * 0.4; if (p.z <= 0) { p.dead = true; if (p.lane === S.lane) take(p.kind); } });
    S.drops = S.drops.filter(p => !p.dead);

    // sector cleared: jump
    if (!S.boss && S.spawned >= sec.quota && !S.foes.length && !S.eshots.length) startWarp();
    updateParts(dt);
  }
  function take(k) {
    sfx.pick();
    if (k === 'B') { S.shield = Math.min(2, S.shield + 1); text('BOX · SHIELD', AMBER); }
    if (k === 'P') { S.rapid = 12; text('PROGRAM · RAPID FIRE', GREEN); }
    if (k === 'F') { S.force = Math.min(4, S.force + 1); text('FORCE +1', INK); }
    S.score += 100;
  }
  function startWarp() {
    // a line left in your lane catches you on the way through
    if (S.spikes.some(sp => sp.lane === S.lane && sp.z < 0.92)) { text('CAUGHT ON AN AUDIT LINE', RED); damage(); if (S.over) return; }
    S.warp = 0.001; sfx.warp(); S.score += 1000 + 250 * S.sec; S.spikes = [];
  }
  function winGame() {
    S.won = true; S.boss.core = 0; sfx.boom(); S.flash = 1;
    for (let i = 0; i < S.V.length; i++) burst(i, 1, i % 2 ? AMBER : RED, 18);
    setTimeout(() => endScreen(true), 2200);
  }
  function updateParts(dt) {
    S.parts.forEach(p => { p.x += p.vx * dt; p.y += p.vy * dt; p.vx *= 0.96; p.vy *= 0.96; p.life -= dt; });
    S.parts = S.parts.filter(p => p.life > 0);
    S.texts.forEach(t => { t.life -= dt; }); S.texts = S.texts.filter(t => t.life > 0);
  }

  /* ------------------------------------------------------------ drawing */
  const line = (a, b, col, w) => { g.strokeStyle = col; g.lineWidth = w; g.beginPath(); g.moveTo(a[0], a[1]); g.lineTo(b[0], b[1]); g.stroke(); };
  function draw() {
    g.setTransform(dpr, 0, 0, dpr, 0, 0);
    g.fillStyle = '#050304'; g.fillRect(0, 0, W, H);
    if (!S) { drawIdle(); return; }
    const sec = SECTORS[S.sec], V = S.V, n = V.length, col = sec.col;
    const wz = S.warp ? Math.min(1, S.warp / 2.2) : 0;   // the dive: everything rushes towards you

    // stars stream out of the tube
    g.fillStyle = INK;
    stars.forEach(s => {
      s.z -= (S.warp ? 0.9 : 0.06) * (1 / 60); if (s.z <= 0) { s.z = 1; s.a = rnd(0, Math.PI * 2); }
      const p = proj(Math.cos(s.a) * s.r * 2.4, Math.sin(s.a) * s.r * 2.4, s.z * 3);
      g.globalAlpha = 0.25 + 0.6 * (1 - s.z); g.fillRect(p[0], p[1], 1.4, 1.4);
    });
    g.globalAlpha = 1;

    // Jupiter grows behind the last sectors
    if (S.sec >= 4) {
      const p = proj(0, 0, 1.05), r = (S.sec === 4 ? 40 : 90) * (W / 960) * (1 + wz);
      const gr = g.createRadialGradient(p[0] - r * 0.3, p[1] - r * 0.3, r * 0.1, p[0], p[1], r);
      gr.addColorStop(0, '#E9C79A'); gr.addColorStop(0.6, '#B9784A'); gr.addColorStop(1, '#3A1A0C');
      g.save(); g.beginPath(); g.arc(p[0], p[1], r, 0, 7); g.clip(); g.fillStyle = gr; g.fillRect(p[0] - r, p[1] - r, r * 2, r * 2);
      g.globalAlpha = 0.35; g.fillStyle = '#7A3B1C'; for (let k = -3; k <= 3; k++) g.fillRect(p[0] - r, p[1] + k * r * 0.24, r * 2, r * 0.08);
      g.restore(); g.globalAlpha = 1;
    }

    // the tube
    const zoff = wz * 0.9;
    const zz = z => Math.max(0, z - zoff);
    g.save();
    g.shadowColor = col; g.shadowBlur = 8;
    for (let i = 0; i < n; i++) {
      const a = proj(V[i][0], V[i][1], zz(0)), b = proj(V[i][0], V[i][1], zz(1));
      line(a, b, col, 1.2);
    }
    const ring = (z, w, c) => { g.strokeStyle = c; g.lineWidth = w; g.beginPath(); for (let i = 0; i <= n; i++) { const p = proj(V[i % n][0], V[i % n][1], z); i ? g.lineTo(p[0], p[1]) : g.moveTo(p[0], p[1]); } g.stroke(); };
    ring(zz(0), 2, col); ring(zz(1), 1, col);
    for (let k = 1; k < 5; k++) { g.globalAlpha = 0.18; ring(zz(k / 5), 1, col); }
    g.globalAlpha = 1;
    // the player's lane, lit
    if (!S.over) {
      const i = S.lane, q = [lanePt(V, i, 0, zz(0)), lanePt(V, i, 1, zz(0)), lanePt(V, i, 1, zz(1)), lanePt(V, i, 0, zz(1))];
      g.fillStyle = 'rgba(127, 227, 255, 0.07)'; g.beginPath(); q.forEach((p, k) => k ? g.lineTo(p[0], p[1]) : g.moveTo(p[0], p[1])); g.closePath(); g.fill();
      line(q[0], q[3], CYAN, 1.6); line(q[1], q[2], CYAN, 1.6);
    }
    g.restore();

    // audit lines
    S.spikes.forEach(sp => { line(lanePt(V, sp.lane, 0.5, zz(1)), lanePt(V, sp.lane, 0.5, zz(sp.z)), GREEN, 2); const t = lanePt(V, sp.lane, 0.5, zz(sp.z)); g.fillStyle = GREEN; g.fillRect(t[0] - 2, t[1] - 2, 4, 4); });

    // the station at the far end
    if (S.boss) {
      const b = S.boss;
      for (let i = 0; i < n; i++) {
        if (b.plates[i] <= 0) continue;
        const q = [lanePt(V, i, 0.08, 1), lanePt(V, i, 0.92, 1), lanePt(V, i, 0.92, 0.93), lanePt(V, i, 0.08, 0.93)];
        g.fillStyle = b.plates[i] === 3 ? 'rgba(232,34,42,0.75)' : b.plates[i] === 2 ? 'rgba(232,34,42,0.5)' : 'rgba(232,34,42,0.28)';
        g.beginPath(); q.forEach((p, k) => k ? g.lineTo(p[0], p[1]) : g.moveTo(p[0], p[1])); g.closePath(); g.fill();
      }
      const c = proj(0, 0, 1), cr = 22 * (W / 960) * (S.won ? 3 : 1);
      g.save(); g.translate(c[0], c[1]); g.rotate(b.rot);
      g.strokeStyle = b.plates.every(p => p <= 0) ? AMBER : RED; g.lineWidth = 2;
      g.beginPath(); for (let k = 0; k < 6; k++) { const a = k * Math.PI / 3; g.lineTo(Math.cos(a) * cr, Math.sin(a) * cr); } g.closePath(); g.stroke();
      g.fillStyle = INK; g.font = `700 ${Math.round(9 * W / 960 + 4)}px ${MONO}`; g.textAlign = 'center'; g.rotate(-b.rot); g.fillText('HELIOS', 0, 4);
      g.restore();
    }

    // enemies
    S.foes.forEach(f => {
      const z = zz(f.z), p = lanePt(V, f.lane, 0.5, z), l = lanePt(V, f.lane, 0.1, z), r = lanePt(V, f.lane, 0.9, z), s = p[2];
      g.lineWidth = 2;
      if (f.type === 'drone') {   // a bow-tie that flips as it crawls
        const k = f.z === 0 ? Math.sin(f.t * 10) : 1;
        g.strokeStyle = RED; g.beginPath(); g.moveTo(l[0], l[1]); g.lineTo(p[0], p[1] - 14 * s * k); g.lineTo(r[0], r[1]); g.lineTo(p[0], p[1] + 14 * s * k); g.closePath(); g.stroke();
      } else if (f.type === 'rock') {
        const rr = (f.big ? 26 : 15) * s * W / 960 * 1.6; g.strokeStyle = '#C9B8A6'; g.beginPath();
        for (let k = 0; k < 7; k++) { const a = f.spin + k * Math.PI * 2 / 7, q = rr * (0.75 + 0.25 * Math.sin(k * 2.3)); g.lineTo(p[0] + Math.cos(a) * q, p[1] + Math.sin(a) * q); }
        g.closePath(); g.stroke();
      } else if (f.type === 'auditor') {
        const q = 16 * s * W / 960 * 1.6; g.strokeStyle = GREEN; g.strokeRect(p[0] - q, p[1] - q * 0.6, q * 2, q * 1.2);
        g.beginPath(); g.moveTo(p[0] - q * 0.6, p[1]); g.lineTo(p[0] + q * 0.6, p[1]); g.stroke();
      } else if (f.type === 'picket') {
        const q = 20 * s * W / 960 * 1.6; g.strokeStyle = AMBER; g.beginPath(); g.moveTo(p[0], p[1] - q); g.lineTo(p[0] + q, p[1]); g.lineTo(p[0], p[1] + q); g.lineTo(p[0] - q, p[1]); g.closePath(); g.stroke();
        g.beginPath(); g.arc(p[0], p[1], q * 0.3, 0, 7); g.stroke();
      }
    });
    // enemy shots, player shots, pick-ups
    S.eshots.forEach(e => { const p = lanePt(V, e.lane, 0.5, zz(e.z)); g.fillStyle = AMBER; g.beginPath(); g.arc(p[0], p[1], Math.max(2, 6 * p[2] * W / 960 * 1.6), 0, 7); g.fill(); });
    S.shots.forEach(s => { const a = lanePt(V, s.lane, 0.5, zz(s.z)), b = lanePt(V, s.lane, 0.5, zz(s.z + 0.05)); line(a, b, '#FFFFFF', 3); });
    S.drops.forEach(d => {
      const p = lanePt(V, d.lane, 0.5, zz(d.z)), q = Math.max(6, 16 * p[2] * W / 960 * 1.6), c = d.kind === 'B' ? AMBER : d.kind === 'P' ? GREEN : INK;
      g.strokeStyle = c; g.lineWidth = 2; g.strokeRect(p[0] - q, p[1] - q, q * 2, q * 2);
      g.fillStyle = c; g.font = `700 ${Math.round(q * 1.3)}px ${MONO}`; g.textAlign = 'center'; g.textBaseline = 'middle'; g.fillText(d.kind, p[0], p[1] + 1); g.textBaseline = 'alphabetic';
    });

    // the courier: a claw on the rim
    if (!S.over && !(S.inv > 0 && Math.floor(S.t * 12) % 2)) {
      const u = S.pos + 0.5, i0 = Math.floor(u), tt = u - i0, a = lanePt(V, i0, tt, zz(0));   // u runs along the rim: lane k's centre is k + 0.5
      const ua = S.pos + 0.04, ub = S.pos + 0.96, e0 = lanePt(V, Math.floor(ua), ua - Math.floor(ua), zz(0)), e1 = lanePt(V, Math.floor(ub), ub - Math.floor(ub), zz(0));
      const c = proj(0, 0, 0.35);
      const inx = (c[0] - a[0]) * 0.16, iny = (c[1] - a[1]) * 0.16;
      g.save(); g.shadowColor = AMBER; g.shadowBlur = 14; g.strokeStyle = S.rapid > 0 ? GREEN : AMBER; g.lineWidth = 2.5;
      g.beginPath(); g.moveTo(e0[0], e0[1]); g.lineTo(a[0] + inx * 1.6, a[1] + iny * 1.6); g.lineTo(e1[0], e1[1]); g.lineTo(a[0] + inx * 0.5, a[1] + iny * 0.5); g.closePath(); g.stroke();
      g.fillStyle = INK; g.fillRect(a[0] + inx - 3, a[1] + iny - 3, 6, 6);
      if (S.shield > 0) { g.strokeStyle = 'rgba(242,179,61,0.5)'; g.lineWidth = 1; g.beginPath(); g.arc(a[0] + inx, a[1] + iny, 22, 0, 7); g.stroke(); }
      g.restore();
    }

    // sparks
    S.parts.forEach(p => { g.globalAlpha = Math.max(0, Math.min(1, p.life * 1.6)); g.fillStyle = p.col; g.fillRect(p.x, p.y, 2.2, 2.2); });
    g.globalAlpha = 1;
    if (S.flash > 0) { g.fillStyle = `rgba(255,255,255,${S.flash * 0.6})`; g.fillRect(0, 0, W, H); }
    if (S.warp) { g.fillStyle = `rgba(127,227,255,${Math.sin(wz * Math.PI) * 0.18})`; g.fillRect(0, 0, W, H); }
    hud(sec);
  }
  function hud(sec) {
    const fs = Math.max(11, Math.round(W / 80));
    g.font = `700 ${fs}px ${MONO}`; g.textAlign = 'left'; g.fillStyle = INK;
    g.fillText('SCORE ' + String(S.score).padStart(6, '0'), 16, 26);
    g.fillStyle = DIM; g.fillText('HULL', 16, 26 + fs * 1.6);
    for (let i = 0; i < 3; i++) { g.fillStyle = i < S.hull ? RED : '#3A2A2A'; g.fillRect(16 + fs * 3.2 + i * fs * 1.3, 26 + fs * 0.75, fs, fs * 0.9); }
    g.fillStyle = DIM; g.fillText('SHIELD ' + '■'.repeat(S.shield) + '□'.repeat(2 - S.shield) + '   FORCE ' + S.force + (S.rapid > 0 ? '   PROGRAM ' + Math.ceil(S.rapid) : ''), 16, 26 + fs * 3.2);
    g.textAlign = 'right'; g.fillStyle = sec.col; g.fillText(sec.name, W - 16, 26);
    const prog = S.boss ? 1 - S.boss.plates.reduce((a, b) => a + b, 0) / (3 * S.V.length) : S.spawned / sec.quota;
    g.fillStyle = '#2A2224'; g.fillRect(W - 16 - 180, 36, 180, 4); g.fillStyle = sec.col; g.fillRect(W - 16 - 180, 36, 180 * Math.min(1, prog), 4);
    if (S.banner > 0 || S.warp) {
      const a = S.warp ? 1 : Math.min(1, S.banner);
      g.globalAlpha = a; g.textAlign = 'center';
      const big = Math.max(18, Math.round(W / 30));
      g.font = `800 ${big}px Inter, ${MONO}`; g.fillStyle = INK;
      const s2 = S.warp ? SECTORS[Math.min(SECTORS.length - 1, S.sec + 1)] : sec;
      g.fillText(S.warp ? 'JUMP · ' + s2.name : sec.name, W / 2, H * 0.84);
      g.font = `500 ${fs}px ${MONO}`; g.fillStyle = DIM; g.fillText(S.warp ? 'Hold on.' : sec.sub, W / 2, H * 0.84 + fs * 1.8);
      g.globalAlpha = 1;
    }
    S.texts.forEach((t, k) => { g.globalAlpha = Math.min(1, t.life); g.textAlign = 'center'; g.font = `700 ${fs}px ${MONO}`; g.fillStyle = t.col; g.fillText(t.s, W / 2, H * 0.12 + k * fs * 1.5); });
    g.globalAlpha = 1;
    if (S.paused) { g.fillStyle = 'rgba(5,3,4,0.6)'; g.fillRect(0, 0, W, H); g.fillStyle = INK; g.textAlign = 'center'; g.font = `800 ${Math.round(W / 28)}px Inter, ${MONO}`; g.fillText('PAUSED · P TO GO ON', W / 2, H / 2); }
  }
  function drawIdle() {   // the tube turning slowly behind the start card
    const V = shape(SECTORS[Math.floor(performance.now() / 3000) % SECTORS.length]), n = V.length;
    cam.x = Math.sin(performance.now() / 2000) * 40; cam.y = Math.cos(performance.now() / 2600) * 20;
    g.strokeStyle = BLUE; g.lineWidth = 1; g.globalAlpha = 0.6;
    for (let i = 0; i < n; i++) { const a = proj(V[i][0], V[i][1], 0), b = proj(V[i][0], V[i][1], 1); g.beginPath(); g.moveTo(a[0], a[1]); g.lineTo(b[0], b[1]); g.stroke(); }
    [0, 0.25, 0.5, 1].forEach(z => { g.beginPath(); for (let i = 0; i <= n; i++) { const p = proj(V[i % n][0], V[i % n][1], z); i ? g.lineTo(p[0], p[1]) : g.moveTo(p[0], p[1]); } g.stroke(); });
    g.globalAlpha = 1;
  }

  /* ------------------------------------------------------------ loop */
  let last = performance.now();
  function loop(now) {
    const dt = Math.min(0.05, (now - last) / 1000); last = now;
    update(dt); draw();
    requestAnimationFrame(loop);
  }
  requestAnimationFrame(loop);

  /* ------------------------------------------------------------ screens */
  function intro() {
    const best = G.best('behind-jupiter').best;
    over.hidden = false;
    over.innerHTML = `<div class="g-card"><div class="k">SIM-02 · USSR 2089 · MARCH 2141</div><h1>BEHIND<br>JUPITER</h1>
      <p>You fly the courier with the last box: Lenin and Bordiga, with the marginal notes. The only way through is the transit tube, six sectors long, each a different shape, and Helios-Orbital is waiting at the end of it.</p>
      <p>Ride the rim of the tube and fire down the lanes. Catch <b style="color:#F2B33D">B</b> for shields, <b style="color:#39D98A">P</b> for rapid fire and <b>F</b> for force, which clears the tube. Shoot the green audit lines out of your lane before the jump.</p>
      <div class="q">“The proletarians have nothing to lose but their chains.” — The Communist Manifesto</div>
      ${best ? `<p class="k" style="color:#A89C95">BEST ON THIS DEVICE · ${best}</p>` : ''}
      <div class="row"><button class="btn-g" type="button" data-go>▶ LAUNCH</button></div></div>`;
    over.querySelector('[data-go]').addEventListener('click', begin);
    over.querySelector('[data-go]').focus();
  }
  function begin() {
    G.unlock(); newGame(); over.hidden = true; over.innerHTML = '';
    const qs = new URLSearchParams(location.search);
    if (qs.get('sector')) enterSector(Math.max(0, Math.min(SECTORS.length - 1, (+qs.get('sector') || 1) - 1)));
    if (qs.get('god')) { S.hull = 99; }
  }
  function endScreen(win) {
    const bonus = win ? S.hull * 2000 + S.shield * 500 : 0;
    S.score += bonus;
    const b = G.best('behind-jupiter', S.score);
    over.hidden = false;
    over.innerHTML = `<div class="g-card"><div class="k">${win ? 'MARCH 4, 2141 · THE PORTAL IS OPEN' : 'SIGNAL LOST · ' + SECTORS[S.sec].name}</div>
      <h2>${win ? 'THE BOX GOT THROUGH' : 'COURIER DOWN'}</h2>
      <p>${win ? 'The fleet has the box. A face the size of a moon turns towards the Earth, and the message goes out on every carrier, in every language: you have until October 9.' : 'The box is lost in the tube. Somewhere a cell in Rotterdam waits for texts that will not come. Try again.'}</p>
      <div class="stat"><div>SCORE<b>${S.score}</b></div><div>DESTROYED<b>${S.kills}</b></div><div>SECTOR<b>${S.sec + 1}/6</b></div>${win ? `<div>HULL BONUS<b>${bonus}</b></div>` : ''}<div>BEST<b>${b.best}</b></div></div>
      ${b.isNew ? '<p class="k">NEW BEST ON THIS DEVICE</p>' : ''}
      <div class="row"><button class="btn-g" type="button" data-go>▶ FLY AGAIN</button><a class="btn-g gh" href="/archive/">READ THE TEXTS</a><a class="btn-g gh" href="/arcade/">ALL GAMES</a></div></div>`;
    over.querySelector('[data-go]').addEventListener('click', begin);
  }

  /* ------------------------------------------------------------ input */
  const pause = (v) => { if (!S || S.over || S.won) return; S.paused = v === undefined ? !S.paused : v; };
  window.addEventListener('keydown', e => {
    if (['ArrowUp', 'ArrowDown', 'ArrowLeft', 'ArrowRight', 'Space'].includes(e.code)) e.preventDefault();
    if (!keys[e.code] && S && !S.paused && (e.code === 'ArrowLeft' || e.code === 'KeyA' || e.code === 'ArrowRight' || e.code === 'KeyD')) S.moveCd = 0;
    keys[e.code] = true;
    if (e.code === 'KeyX' || e.code === 'KeyK') useForce();
    if (e.code === 'KeyP' || e.code === 'Escape') pause();
    if ((e.code === 'Enter' || e.code === 'Space') && !over.hidden) { const b = over.querySelector('[data-go]'); if (b && document.activeElement !== b) b.click(); }
  });
  window.addEventListener('keyup', e => { keys[e.code] = false; });
  window.addEventListener('blur', () => { Object.keys(keys).forEach(k => { keys[k] = false; }); pause(true); });
  // phone and mouse: drag sideways to go round the tube; tap a lane to jump to it
  let touch = null;
  cv.addEventListener('pointerdown', e => {
    if (!S || S.over) return;
    touch = { id: e.pointerId, x: e.clientX, acc: 0, steps: 0, moved: false, t: performance.now() };
    cv.setPointerCapture(e.pointerId);
    if (e.pointerType === 'mouse') autoFire = true;
  });
  cv.addEventListener('pointermove', e => {
    if (!touch || e.pointerId !== touch.id) return;
    const step = Math.max(26, W / 28);
    touch.acc += e.clientX - touch.x; touch.x = e.clientX;
    while (touch.acc > step) { touch.acc -= step; touch.steps++; touch.moved = true; }
    while (touch.acc < -step) { touch.acc += step; touch.steps--; touch.moved = true; }
  });
  const lift = e => {
    if (!touch || e.pointerId !== touch.id) return;
    if (!touch.moved && performance.now() - touch.t < 300 && S && !S.warp) {   // a tap: go to the nearest lane
      const r = cv.getBoundingClientRect(), x = e.clientX - r.left, y = e.clientY - r.top; let best = 0, bd = 1e9;
      for (let i = 0; i < S.V.length; i++) { const p = lanePt(S.V, i, 0.5, 0), d = (p[0] - x) ** 2 + (p[1] - y) ** 2; if (d < bd) { bd = d; best = i; } }
      S.lane = best;
    }
    if (e.pointerType === 'mouse' && !matchMedia('(pointer: coarse)').matches) autoFire = false;
    touch = null;
  };
  cv.addEventListener('pointerup', lift); cv.addEventListener('pointercancel', lift);
  forceBtn.addEventListener('click', useForce);
  if (matchMedia('(pointer: coarse)').matches) { wrap.classList.add('coarse'); autoFire = true; }
  document.addEventListener('visibilitychange', () => { if (document.hidden) pause(true); });
  intro();
})();

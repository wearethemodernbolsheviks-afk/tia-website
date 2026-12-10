/* Cinema (with cine.css): the cut between pages, the film gate's dust, the beat, phosphor numbers counting up, the
   opening titles, the plate corridor, and the interface's sounds. Communist Palantir only; reduced motion turns off
   everything that moves. */
(function () {
  'use strict';
  var root = document.documentElement;
  if (root.getAttribute('data-theme') !== 'palantir') return;
  var STILL = matchMedia('(prefers-reduced-motion: reduce)').matches;
  var reading = !!document.querySelector('article.text');
  var MAP = null;
  function map() { return MAP || (MAP = fetch('/assets/plates/map.json').then(function (r) { return r.json(); }).catch(function () { return null; })); }

  // ---------------------------------------------------------------- sounds: tiny, under the music, only while it plays
  var lastTick = 0;
  function noise(ctx, secs) {
    var b = ctx.createBuffer(1, Math.max(1, ctx.sampleRate * secs | 0), ctx.sampleRate), d = b.getChannelData(0);
    for (var i = 0; i < d.length; i++) d[i] = Math.random() * 2 - 1;
    var s = ctx.createBufferSource(); s.buffer = b; return s;
  }
  function sfx(kind) {
    var M = window.TIAMusic, ctx = M && M.playing() && M.ctx(); if (!ctx) return;
    var now = ctx.currentTime, g = ctx.createGain(), f = ctx.createBiquadFilter(), n;
    if (kind === 'tick') {
      if (performance.now() - lastTick < 70) return; lastTick = performance.now();
      n = noise(ctx, 0.03); f.type = 'highpass'; f.frequency.value = 3200;
      g.gain.setValueAtTime(0.018, now); g.gain.exponentialRampToValueAtTime(0.0001, now + 0.028);
    } else {   // the whoosh of a cut
      n = noise(ctx, 0.5); f.type = 'bandpass'; f.Q.value = 1.4; f.frequency.setValueAtTime(380, now); f.frequency.exponentialRampToValueAtTime(2600, now + 0.38);
      g.gain.setValueAtTime(0.0001, now); g.gain.exponentialRampToValueAtTime(0.05, now + 0.12); g.gain.exponentialRampToValueAtTime(0.0001, now + 0.46);
    }
    n.connect(f); f.connect(g); g.connect(ctx.destination); n.start(now); n.stop(now + (kind === 'tick' ? 0.04 : 0.5));
  }
  var hov = null;
  document.addEventListener('pointerover', function (e) {
    var t = e.target.closest && e.target.closest('a, button, [role="button"], summary'); if (!t || t === hov) return; hov = t; sfx('tick');
  });

  // ---------------------------------------------------------------- the beat: the music's level as --beat and window.TIABeat
  var beat = 0;
  (function loop() {
    var M = window.TIAMusic, lv = M && M.playing() ? M.level() : 0;
    beat += (Math.min(1, lv * 1.6) - beat) * (lv > beat ? 0.35 : 0.08);
    if (beat < 0.002) beat = 0;
    window.TIABeat = beat; root.style.setProperty('--beat', beat.toFixed(3));
    setTimeout(function () { requestAnimationFrame(loop); }, beat ? 0 : 250);   // idle slowly when nothing plays
  })();

  // ---------------------------------------------------------------- the cut between pages
  var cut = document.querySelector('.cine-cut');
  if (root.hasAttribute('data-cut')) setTimeout(function () { root.removeAttribute('data-cut'); }, 900);
  addEventListener('pageshow', function (e) { if (e.persisted && cut) { cut.classList.remove('go'); root.removeAttribute('data-cut'); } });
  var pre = {};
  document.addEventListener('pointerover', function (e) {   // fetch the next page while the pointer is on its link
    var a = e.target.closest && e.target.closest('a[href]'); if (!a || a.origin !== location.origin || pre[a.pathname]) return;
    pre[a.pathname] = 1; var l = document.createElement('link'); l.rel = 'prefetch'; l.href = a.pathname; document.head.appendChild(l); map();
  }, { passive: true });
  document.addEventListener('click', function (e) {
    if (STILL || !cut || e.defaultPrevented || e.button !== 0 || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
    var a = e.target.closest && e.target.closest('a[href]'); if (!a) return;
    if (a.target && a.target !== '_self' || a.hasAttribute('download') || a.origin !== location.origin) return;
    if (a.pathname === location.pathname && a.search === location.search) return;   // an anchor on this page
    if (/\.(pdf|txt|epub|zip|png|jpe?g|webp|svg|mp3|m4a|json|xml)$/i.test(a.pathname)) return;
    e.preventDefault();
    var href = a.href;
    Promise.race([map(), new Promise(function (r) { setTimeout(r, 120); })]).then(function (m) {
      var key = m && m.paths && m.paths[a.pathname], keys = m && m.plates ? Object.keys(m.plates) : [];
      if (!key && keys.length) key = keys[Math.floor(Math.random() * keys.length)];
      var u = key ? '/assets/plates/graded/' + key + '.webp' : '', p = key && m && m.plates[key], l = p ? 'PL. ' + String(p[0]).padStart(2, '0') + ' · ' + p[1] : '';
      try { sessionStorage.setItem('tia-cut', JSON.stringify({ u: u, l: l })); } catch (x) {}
      if (u) cut.style.backgroundImage = 'url(' + u + ')';
      cut.querySelector('b').textContent = l; cut.classList.add('go'); sfx('whoosh');
      setTimeout(function () { location.href = href; }, 360);
    });
  });

  if (STILL) return;

  // ---------------------------------------------------------------- the film gate: dust and grain drawn once, moved by CSS
  if (!reading) {
    var tex = function (w, fn) { var c = document.createElement('canvas'); c.width = c.height = w; fn(c.getContext('2d'), w); return 'url(' + c.toDataURL('image/png') + ')'; };
    var dust = tex(512, function (g, w) {
      for (var i = 0; i < 26; i++) {
        var x = Math.random() * w, y = Math.random() * w, r = Math.random() * 1.6 + 0.3, a = Math.random() * 0.5 + 0.2;
        g.fillStyle = 'rgba(241,238,234,' + a + ')'; g.beginPath(); g.arc(x, y, r, 0, 7); g.fill();
        if (Math.random() < 0.3) { g.strokeStyle = 'rgba(241,238,234,' + a * 0.6 + ')'; g.lineWidth = 0.6; g.beginPath(); g.moveTo(x, y); g.quadraticCurveTo(x + Math.random() * 20 - 10, y + Math.random() * 20, x + Math.random() * 30 - 15, y + Math.random() * 30); g.stroke(); }
      }
      if (Math.random() < 0.8) { g.fillStyle = 'rgba(241,238,234,.12)'; g.fillRect(Math.random() * w, 0, 1, w); }   // a scratch down the film
    });
    var grain = tex(256, function (g, w) {
      var im = g.createImageData(w, w); for (var i = 0; i < im.data.length; i += 4) { var v = Math.random() * 255; im.data[i] = im.data[i + 1] = im.data[i + 2] = v; im.data[i + 3] = 255; }
      g.putImageData(im, 0, 0);
    });
    var gate = document.createElement('div'); gate.className = 'cine-gate'; gate.setAttribute('aria-hidden', 'true');
    gate.style.setProperty('--dust', dust); gate.style.setProperty('--grain', grain); document.body.appendChild(gate);
  }

  // ---------------------------------------------------------------- phosphor numbers count up when they come into view
  var nums = document.querySelectorAll('.s-big, .s-hm b');   // not the instruments' read-outs: those are live
  var io = new IntersectionObserver(function (es) {
    es.forEach(function (en) {
      if (!en.isIntersecting) return; io.unobserve(en.target);
      var tn = Array.prototype.filter.call(en.target.childNodes, function (n) { return n.nodeType === 3 && /\d/.test(n.nodeValue); })[0];   // the number itself, not its caption
      if (!tn) return;
      var el = { set textContent(v) { tn.nodeValue = v; } }, txt = tn.nodeValue, m = txt.match(/^(\s*\D*)([\d,]+(?:\.\d+)?)(.*)$/); if (!m) return;
      var pre = m[1], end = parseFloat(m[2].replace(/,/g, '')), post = m[3], dec = (m[2].split('.')[1] || '').length, comma = m[2].indexOf(',') >= 0;
      if (!isFinite(end) || end === 0 || (end > 1500 && end < 2100 && !comma && !pre)) return;   // years stay put
      var t0 = performance.now(), D = 1300;
      (function step(now) {
        var k = Math.min(1, (now - t0) / D), v = end * (1 - Math.pow(1 - k, 3));
        var s = dec ? v.toFixed(dec) : String(Math.round(v)); if (comma) s = Number(s).toLocaleString('en-GB', { minimumFractionDigits: dec, maximumFractionDigits: dec });
        el.textContent = pre + s + post; if (k < 1) requestAnimationFrame(step); else el.textContent = txt;
      })(t0);
    });
  }, { threshold: 0.6 });
  nums.forEach(function (n) { io.observe(n); });

  // ---------------------------------------------------------------- the opening titles: the first visit to the home page
  var seen = false; try { seen = localStorage.getItem('tia-intro') === '1'; } catch (e) {}
  if (!seen && location.pathname === '/' && !new URLSearchParams(location.search).has('nointro')) {
    try { localStorage.setItem('tia-intro', '1'); } catch (e) {}
    var o = document.createElement('div'); o.className = 'cine-intro'; o.setAttribute('role', 'presentation');
    o.innerHTML = '<div class="ci"><img src="/assets/emblem_globe.webp" alt=""><h2></h2><p>Technical Invariance Authority · click to enter</p></div>';
    document.body.appendChild(o);
    var h = o.querySelector('h2'), line = 'An Organization for World Revolution', i = 0, done = false;
    var type = setTimeout(function tick() {
      i++; var s = line.slice(0, i), at = s.indexOf('World');
      h.innerHTML = at < 0 ? s.replace(/&/g, '&amp;') : s.slice(0, at) + '<em>' + s.slice(at) + '</em>';
      if (i < line.length) type = setTimeout(tick, 34);
    }, 1500);
    var close = function () {
      if (done) return; done = true; clearTimeout(type); o.classList.add('out');
      setTimeout(function () { o.remove(); }, 600);
    };
    o.addEventListener('click', close); addEventListener('keydown', close, { once: true });
    setTimeout(close, 3900);
  }

  // ---------------------------------------------------------------- the plate corridor (the Plates page)
  var sheet = document.querySelector('.s-pcs');
  if (sheet && window.CSS && CSS.supports('transform-style', 'preserve-3d')) {
    var cells = Array.prototype.slice.call(sheet.querySelectorAll('.s-pc'));
    var tg = document.createElement('div'); tg.className = 's-pc-tg';
    tg.innerHTML = '<button type="button" aria-pressed="true" data-v="corr">Corridor</button><button type="button" aria-pressed="false" data-v="sheet">Contact sheet</button>';
    var corr = document.createElement('div'); corr.className = 's-corr'; corr.setAttribute('aria-label', 'Every plate, along a corridor. Drag or scroll to move; click a plate to open it.');
    var wrap = document.createElement('div'); wrap.className = 'cw'; corr.appendChild(wrap);
    corr.insertAdjacentHTML('beforeend', '<span class="hint">Drag or scroll to move · click a plate</span>');
    var cards = cells.map(function (c, i) {
      var d = document.createElement('div'); d.className = 'cc'; d.style.backgroundImage = 'url(' + c.querySelector('img').getAttribute('src') + ')';
      d.innerHTML = '<span>' + c.querySelector('span').innerHTML + '</span>';
      d.addEventListener('click', function () { if (!moved) c.click(); });
      wrap.appendChild(d); return d;
    });
    sheet.parentNode.insertBefore(tg, sheet); sheet.parentNode.insertBefore(corr, sheet); sheet.hidden = true;
    tg.addEventListener('click', function (e) {
      var b = e.target.closest('button'); if (!b) return; var c = b.getAttribute('data-v') === 'corr';
      tg.querySelectorAll('button').forEach(function (x) { x.setAttribute('aria-pressed', x === b ? 'true' : 'false'); });
      corr.hidden = !c; sheet.hidden = c;
    });
    var GAP = 340, L = cards.length * GAP, z = 0, vz = 0, drag = null, moved = false, vis = false;
    corr.addEventListener('wheel', function (e) { e.preventDefault(); vz += e.deltaY * 0.08; }, { passive: false });
    corr.addEventListener('pointerdown', function (e) { drag = { y: e.clientY, x: e.clientX }; moved = false; corr.setPointerCapture(e.pointerId); });
    corr.addEventListener('pointermove', function (e) { if (!drag) return; var dy = e.clientY - drag.y + (e.clientX - drag.x) * 0.5; if (Math.abs(dy) > 4) moved = true; vz -= dy * 0.25; drag.y = e.clientY; drag.x = e.clientX; });
    corr.addEventListener('pointerup', function () { drag = null; setTimeout(function () { moved = false; }, 0); });
    new IntersectionObserver(function (es) { vis = es[0].isIntersecting; if (vis) requestAnimationFrame(run); }).observe(corr);
    function run() {
      if (!vis) return;
      vz *= 0.92; z = ((z + 0.9 + vz) % L + L) % L;   // drifts forward on its own; the wheel and drag push it
      var M = window.TIABeat || 0;
      cards.forEach(function (d, i) {
        var dz = ((i * GAP - z) % L + L) % L;   // distance ahead of the viewer
        var side = i % 2 ? 1 : -1, depth = -dz + 300;
        var o = dz < 120 ? dz / 120 : Math.max(0, 1 - (dz - 4200) / 1800);
        d.style.opacity = o.toFixed(3);
        d.style.transform = 'translate3d(' + (side * 330) + 'px,' + (Math.sin(i * 1.7) * 30) + 'px,' + depth + 'px) rotateY(' + (-side * 62) + 'deg) scale(' + (1 + M * 0.04) + ')';
        d.style.visibility = o > 0.01 ? 'visible' : 'hidden';
      });
      requestAnimationFrame(run);
    }
  }
})();

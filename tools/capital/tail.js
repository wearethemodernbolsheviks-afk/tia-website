  /* ================ the engine again */
  function show(id) { if (!SC[id]) return; tick = null; over = null; var e = $('#s-' + id); if (id !== cur) { cur = id; key.innerHTML = JSON.parse(e.dataset.key).map(function (k) { return '<li><i style="--wk: ' + k[1] + '"></i>' + k[0] + '</li>'; }).join(''); } SC[id](); if (first || still) { X.set(TX); Y.set(TY); C.set(TC); S.set(TS); first = false; } moving = true; }
  function size() { var q = cv.getBoundingClientRect(); if (!q.width) return; dpr = Math.min(2, devicePixelRatio || 1); W = q.width; H = q.height; small = W < 620; cv.width = Math.round(W * dpr); cv.height = Math.round(H * dpr); img = g.createImageData(cv.width, cv.height); buf = new Uint32Array(img.data.buffer); first = first || !X[0]; if (cur) { show(cur); X.set(TX); Y.set(TY); C.set(TC); S.set(TS); } }
  function frame(t) {
    requestAnimationFrame(frame); var dt = Math.min(.05, last ? (t - last) / 1000 : .016); last = t; if (!cur || !buf || !seen || document.hidden) return; var live = tick ? tick(t) : false; if (!moving && !live) return;
    var far = 0, w = cv.width, h = cv.height; buf.fill(0);
    for (var i = 0; i < N; i++) {
      var k = 1 - Math.exp(-dt * K[i]), kc = 1 - Math.exp(-dt * (K[i] + 2)), dx = TX[i] - X[i], dy = TY[i] - Y[i], m = Math.abs(dx) + Math.abs(dy), b = i * 3; if (m > 26) { var z = Math.min(.55, m / 900); X[i] += (dx - dy * z * (P[i] - .3)) * k; Y[i] += (dy + dx * z * (P[i] - .3)) * k; } else { X[i] += dx * k; Y[i] += dy * k; }
      C[b] += (TC[b] - C[b]) * kc; C[b + 1] += (TC[b + 1] - C[b + 1]) * kc; C[b + 2] += (TC[b + 2] - C[b + 2]) * kc; S[i] += (TS[i] - S[i]) * kc; far = Math.max(far, m, Math.abs(TC[b] - C[b]) * .1, Math.abs(TS[i] - S[i]));
      var s = S[i] * dpr; if (s < .6) continue; var q = Math.max(1, Math.round(s)), px = Math.round(X[i] * dpr - q / 2), py = Math.round(Y[i] * dpr - q / 2), col = 0xff000000 | C[b + 2] << 16 | C[b + 1] << 8 | C[b]; if (px < 0 || py < 0 || px + q > w || py + q > h) continue; for (var y = 0; y < q; y++) { var o = (py + y) * w + px; for (var x = 0; x < q; x++) buf[o + x] = col; }
    }
    g.setTransform(1, 0, 0, 1, 0, 0); g.putImageData(img, 0, 0); g.setTransform(dpr, 0, 0, dpr, 0, 0); if (over) over(); moving = far > .12;
  }

  /* ---------- the text */
  var read = $('#read'), out = $('#wd-rows'), sel = $('#wd-sec'), T = null, asked = false;
  function para(l, u) { return l.map(function (p) { var e = document.createElement('p'); e.textContent = p[1]; return e; }); }
  function chapter(n) { out.textContent = ''; var s = T[n], h = document.createElement('h3'); h.textContent = (n + 1) + '. ' + s.en; out.append(h); s.rows.forEach(function (r) { var d = document.createElement('div'), a = document.createElement('div'), b = document.createElement('div'); d.className = 'wd-row'; b.lang = 'de'; a.append.apply(a, para(r[0])); b.append.apply(b, para(r[1])); d.append(a, b); out.append(d); }); if (n < T.length - 1) { var nx = document.createElement('button'); nx.type = 'button'; nx.textContent = 'Next: ' + T[n + 1].en + ' →'; nx.addEventListener('click', function () { sel.value = n + 1; chapter(n + 1); read.scrollIntoView({ behavior: still ? 'auto' : 'smooth' }); }); out.append(nx); } }
  function load() { if (asked) return; asked = true; fetch(read.dataset.src).then(function (r) { return r.json(); }).then(function (d) { T = d; chapter(+sel.value); }).catch(function () { asked = false; }); }
  sel.addEventListener('change', function () { if (T) chapter(+sel.value); else load(); }); $$('[data-lang]').forEach(function (b) { b.addEventListener('click', function () { out.className = 'wd-rows ' + (b.dataset.lang === 'both' ? '' : b.dataset.lang); $$('[data-lang]').forEach(function (x) { x.setAttribute('aria-pressed', x === b); }); }); });

  init(); size(); show($('.wd-step').dataset.s);
  var steps = $$('.wd-step'); function where() { var mid = innerHeight * (innerWidth <= 980 ? .66 : .5), id = steps[0].dataset.s; steps.forEach(function (s) { if (s.getBoundingClientRect().top < mid) id = s.dataset.s; }); if (id !== cur) show(id); }
  addEventListener('scroll', where, { passive: true }); where();
  if ('IntersectionObserver' in window) { new IntersectionObserver(function (e) { seen = e[0].isIntersecting; last = 0; moving = true; }).observe(cv); new IntersectionObserver(function (e) { if (e[0].isIntersecting) load(); }, { rootMargin: '900px' }).observe(read); } else load();
  if ('ResizeObserver' in window) new ResizeObserver(size).observe(cv); else addEventListener('resize', size); if (document.fonts) document.fonts.ready.then(function () { moving = true; });
  requestAnimationFrame(frame); window.WD = API; API.show = show; API.now = function () { return cur; };
})();

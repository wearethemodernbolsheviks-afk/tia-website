/* TIA atlas: a turning globe of red hexagon dots with the events, parties and people of the movement marked on it.
   Drag to turn it, tap a mark to read about it. Land: Natural Earth (public domain). */
(function () {
  'use strict';
  var boxes = document.querySelectorAll('[data-atlas]');
  if (!boxes.length) return;
  var reduce = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;
  var CAT = { event: { n: 'Events', c: '#F2C14E' }, party: { n: 'Parties', c: '#34CFB0' }, person: { n: 'People', c: '#FF2A2A' } };
  function esc(s) { return String(s == null ? '' : s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  Promise.all([fetch('/assets/atlas_land.json').then(function (r) { return r.json(); }), fetch('/archive/atlas.json').then(function (r) { return r.json(); })])
    .then(function (d) { Array.prototype.forEach.call(boxes, function (b) { make(b, d[0], d[1]); }); })
    .catch(function () { Array.prototype.forEach.call(boxes, function (b) { b.setAttribute('data-failed', ''); }); });

  function make(box, land, items) {
    var mini = box.hasAttribute('data-mini');
    var cv = document.createElement('canvas');
    cv.className = 'at-cv';
    cv.setAttribute('role', 'img');
    cv.setAttribute('aria-label', 'A turning globe marking ' + items.length + ' events, parties and people of the communist movement');
    box.querySelector('.at-globe').appendChild(cv);
    var ctx = cv.getContext('2d');
    var lam = -12, phi = 38, vel = reduce ? 0 : 0.06, drag = null, sel = null, hover = null;
    var show = { event: true, party: true, person: true }, until = 2030;
    var R = 0, W = 0, H = 0, dpr = 1, proj = [];
    var rad = Math.PI / 180;
    var LAND = land.map(function (p) { return [p[0] * rad, p[1] * rad]; });
    items.forEach(function (it) { it.L = it.lon * rad; it.P = it.lat * rad; });
    function size() {
      var r = box.querySelector('.at-globe').getBoundingClientRect();
      dpr = Math.min(2, window.devicePixelRatio || 1);
      W = r.width; H = r.width;
      cv.width = W * dpr; cv.height = H * dpr; cv.style.width = W + 'px'; cv.style.height = H + 'px';
      R = W / 2 - 6;
    }
    function hex(x, y, s) {
      ctx.beginPath();
      for (var k = 0; k < 6; k++) { var a = Math.PI / 3 * k + Math.PI / 6; ctx.lineTo(x + s * Math.cos(a), y + s * Math.sin(a)); }
      ctx.closePath(); ctx.fill();
    }
    function draw(t) {
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
      ctx.clearRect(0, 0, W, H);
      var cx = W / 2, cy = H / 2, l0 = lam * rad, p0 = phi * rad, sp0 = Math.sin(p0), cp0 = Math.cos(p0);
      var g = ctx.createRadialGradient(cx - R * 0.3, cy - R * 0.3, R * 0.1, cx, cy, R);
      g.addColorStop(0, 'rgba(255,42,42,0.10)'); g.addColorStop(1, 'rgba(255,42,42,0.02)');
      ctx.fillStyle = g; ctx.beginPath(); ctx.arc(cx, cy, R, 0, 7); ctx.fill();
      ctx.strokeStyle = 'rgba(255,42,42,0.55)'; ctx.lineWidth = 1.2; ctx.stroke();
      ctx.beginPath(); ctx.arc(cx, cy, R + 4, 0, 7); ctx.strokeStyle = 'rgba(255,42,42,0.25)'; ctx.stroke();
      var s = Math.max(1.1, R / 170);
      for (var i = 0; i < LAND.length; i++) {
        var L = LAND[i][0] - l0, P = LAND[i][1], cP = Math.cos(P);
        var cc = sp0 * Math.sin(P) + cp0 * cP * Math.cos(L);
        if (cc <= 0) continue;
        var x = cx + R * cP * Math.sin(L), y = cy - R * (cp0 * Math.sin(P) - sp0 * cP * Math.cos(L));
        ctx.fillStyle = 'rgba(255,42,42,' + (0.25 + 0.75 * cc).toFixed(2) + ')';
        hex(x, y, s * (0.75 + 0.35 * cc));
      }
      proj = [];
      var pulse = (Math.sin(t / 420) + 1) / 2;
      items.forEach(function (it) {
        if (!show[it.k] || it.y > until) return;
        var L = it.L - l0, P = it.P, cP = Math.cos(P);
        var cc = sp0 * Math.sin(P) + cp0 * cP * Math.cos(L);
        if (cc <= 0.02) return;
        var x = cx + R * cP * Math.sin(L), y = cy - R * (cp0 * Math.sin(P) - sp0 * cP * Math.cos(L));
        proj.push({ x: x, y: y, it: it });
        var col = it.c || CAT[it.k].c, on = sel && sel.indexOf(it) >= 0, hv = hover === it;
        ctx.globalAlpha = 0.35 + 0.65 * cc;
        if (it.k === 'event') { ctx.fillStyle = col; ctx.save(); ctx.translate(x, y); ctx.rotate(Math.PI / 4); var z = on || hv ? 6 : 4; ctx.fillRect(-z, -z, z * 2, z * 2); ctx.restore(); }
        else if (it.k === 'party') { ctx.strokeStyle = col; ctx.lineWidth = 2; ctx.strokeRect(x - 4.5, y - 4.5, 9, 9); }
        else { ctx.fillStyle = col; ctx.beginPath(); ctx.arc(x, y, on || hv ? 5 : 3.4, 0, 7); ctx.fill(); }
        if (on || (it.k === 'event' && !mini)) {
          ctx.strokeStyle = col; ctx.lineWidth = 1; ctx.beginPath(); ctx.arc(x, y, 8 + pulse * (on ? 10 : 5), 0, 7);
          ctx.globalAlpha = (0.35 + 0.65 * cc) * (1 - pulse * 0.8); ctx.stroke();
        }
        ctx.globalAlpha = 1;
      });
      if (hover && !mini) {
        var hp = proj.filter(function (p) { return p.it === hover; })[0];
        if (hp) {
          var label = hover.y + ' · ' + hover.t;
          ctx.font = '600 13px Rajdhani, sans-serif';
          var w = ctx.measureText(label).width + 16, lx = Math.min(W - w - 4, Math.max(4, hp.x + 12)), ly = Math.max(4, hp.y - 30);
          ctx.fillStyle = 'rgba(0,0,0,0.9)'; ctx.fillRect(lx, ly, w, 22);
          ctx.strokeStyle = hover.c || CAT[hover.k].c; ctx.strokeRect(lx + 0.5, ly + 0.5, w - 1, 21);
          ctx.fillStyle = '#FF2A2A'; ctx.fillText(label, lx + 8, ly + 15);
        }
      }
    }
    function near(x, y, r) {
      return proj.filter(function (p) { var dx = p.x - x, dy = p.y - y; return dx * dx + dy * dy < r * r; })
        .sort(function (a, b) { return (a.x - x) * (a.x - x) + (a.y - y) * (a.y - y) - ((b.x - x) * (b.x - x) + (b.y - y) * (b.y - y)); });
    }
    var panel = box.querySelector('.at-panel');
    function card(it) {
      var tag = it.k === 'person' ? (it.tg || 'Person') : CAT[it.k].n.replace(/s$/, '');
      return '<li style="--c: ' + (it.c || CAT[it.k].c) + '"><span class="at-y">' + esc(it.y) + '</span><div><b>' + (it.u ? '<a href="' + esc(it.u) + '">' + esc(it.t) + '</a>' : esc(it.t)) + '</b>' +
        '<small>' + esc(tag) + ' · ' + esc(it.p) + '</small>' + (it.d ? '<p>' + esc(it.d) + '</p>' : '') + '</div></li>';
    }
    function pick(list, place) {
      sel = list;
      if (!panel) { if (mini && list.length) location.href = '/atlas/#' + encodeURIComponent(list[0].id); return; }
      panel.innerHTML = '<p class="lb at-ph">' + esc(place) + ' · ' + list.length + '</p><ul class="at-list">' + list.map(card).join('') + '</ul>';
    }
    function goTo(it) {
      var tl = -it.lon, tp = Math.max(-60, Math.min(70, it.lat));
      var sl = lam, sp = phi, t0 = performance.now();
      var d = ((tl - sl + 540) % 360) - 180;
      vel = 0;
      (function step(n) {
        var k = Math.min(1, (n - t0) / 700), e = k < 0.5 ? 2 * k * k : 1 - Math.pow(-2 * k + 2, 2) / 2;
        lam = sl + d * e; phi = sp + (tp - sp) * e;
        if (k < 1) requestAnimationFrame(step);
      })(t0);
      var here = items.filter(function (x) { return Math.abs(x.lat - it.lat) < 0.8 && Math.abs(x.lon - it.lon) < 0.8 && show[x.k] && x.y <= until; });
      pick(here.length ? here : [it], it.p);
    }
    box.atlasGo = function (id) { var it = items.filter(function (x) { return x.id === id; })[0]; if (it) goTo(it); };
    cv.addEventListener('pointerdown', function (e) { drag = { x: e.clientX, y: e.clientY, l: lam, p: phi, moved: 0 }; cv.setPointerCapture(e.pointerId); vel = 0; });
    cv.addEventListener('pointermove', function (e) {
      var r = cv.getBoundingClientRect();
      if (drag) {
        var dx = e.clientX - drag.x, dy = e.clientY - drag.y;
        drag.moved = Math.max(drag.moved, Math.abs(dx) + Math.abs(dy));
        var nl = drag.l - dx * 0.35 * (180 / Math.PI) / R * 2.2;
        vel = (nl - lam) * 0.4; lam = nl;
        phi = Math.max(-70, Math.min(80, drag.p + dy * 0.35 * (180 / Math.PI) / R * 2.2));
      } else {
        var n = near(e.clientX - r.left, e.clientY - r.top, 10);
        hover = n.length ? n[0].it : null;
        cv.style.cursor = hover ? 'pointer' : 'grab';
      }
    });
    cv.addEventListener('pointerup', function (e) {
      var r = cv.getBoundingClientRect();
      if (drag && drag.moved < 6) {
        var n = near(e.clientX - r.left, e.clientY - r.top, 14);
        if (n.length) {
          var f = n[0].it, here = n.map(function (p) { return p.it; }).filter(function (it) { return Math.abs(it.lat - f.lat) < 1.2 && Math.abs(it.lon - f.lon) < 1.2; });
          pick(here, f.p);
        }
      }
      if (drag && reduce) vel = 0;
      drag = null;
    });
    cv.addEventListener('pointerleave', function () { hover = null; });
    // filters and the year
    Array.prototype.forEach.call(box.querySelectorAll('[data-k]'), function (b) {
      b.addEventListener('click', function () {
        var k = b.getAttribute('data-k'); show[k] = !show[k];
        b.setAttribute('aria-pressed', show[k] ? 'true' : 'false'); b.classList.toggle('on', show[k]);
      });
    });
    var yr = box.querySelector('.at-year input'), yout = box.querySelector('.at-year output');
    if (yr) yr.addEventListener('input', function () { until = +yr.value; yout.textContent = until >= 2026 ? 'Today' : String(until); });
    var list = box.querySelector('[data-at-list]');
    if (list) {
      list.innerHTML = items.filter(function (i) { return i.k !== 'person'; }).sort(function (a, b) { return a.y - b.y; }).map(function (it) {
        return '<li style="--c: ' + (it.c || CAT[it.k].c) + '"><button type="button" data-id="' + esc(it.id) + '"><span class="at-y">' + it.y + '</span><span>' + esc(it.t) + '</span><small>' + esc(it.p) + '</small></button></li>';
      }).join('');
      list.addEventListener('click', function (e) {
        var b = e.target.closest('[data-id]'); if (!b) return;
        box.atlasGo(b.getAttribute('data-id')); box.querySelector('.at-globe').scrollIntoView({ block: 'center', behavior: reduce ? 'auto' : 'smooth' });
      });
    }
    var vis = true;
    if ('IntersectionObserver' in window) new IntersectionObserver(function (en) { vis = en[0].isIntersecting; }).observe(box);
    function loop(t) {
      if (vis) {
        if (!drag) { lam += vel || 0; if (!reduce && Math.abs(vel) < 0.06) vel += (0.06 - vel) * 0.01; }
        draw(t);
      }
      requestAnimationFrame(loop);
    }
    size();
    addEventListener('resize', size);
    if (location.hash && !mini) { var id = decodeURIComponent(location.hash.slice(1)); setTimeout(function () { box.atlasGo(id); }, 100); }
    requestAnimationFrame(loop);
  }
})();

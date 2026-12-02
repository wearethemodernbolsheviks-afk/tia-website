/* Poster maker: draws the words onto a canvas in one of five layouts and downloads it as a PNG. */
(function () {
  'use strict';
  var cv = document.getElementById('mk-cv'); if (!cv) return;
  var $ = function (id) { return document.getElementById(id); };
  var q = $('mk-q'), at = $('mk-a'), lay = $('mk-l'), sz = $('mk-s'), up = $('mk-u');
  var SIZES = { a3: [2480, 3508], phone: [1179, 2556], desktop: [2560, 1440], square: [2160, 2160], story: [1080, 1920] };
  var RED = '#FF2A2A', IV = '#EDE6DC', FLAGRED = '#EC0A0A';
  var FLAG = [[-53, 253], [-47.5, 100], [-68, 104], [-98.5, 142], [-145, 111], [-15.5, 124], [17, 211], [47.5, 88], [58.3, 231], [57.6, 228], [95, 144], [129, 89], [163, 95], [175.5, 157], [178, 146]];
  var pulsar = new Image(), emblem = new Image(), ready = 0;
  pulsar.onload = emblem.onload = function () { ready++; draw(); };
  pulsar.src = '/assets/pulsar.svg'; emblem.src = '/assets/emblem_globe.webp';
  var fontsOk = (document.fonts ? Promise.all([document.fonts.load('80px Monogrid'), document.fonts.load('40px "Source Serif 4"')]) : Promise.resolve());

  function wrap(ctx, text, maxW) {
    var words = text.split(/\s+/).filter(Boolean), lines = [], line = '';
    words.forEach(function (w) {
      var t = line ? line + ' ' + w : w;
      if (ctx.measureText(t).width > maxW && line) { lines.push(line); line = w; } else line = t;
    });
    if (line) lines.push(line);
    return lines;
  }
  function fit(ctx, text, font, maxW, maxH, lh, hi) {
    var lo = 12, best = { s: lo, lines: [text] };
    while (lo <= hi) {
      var mid = (lo + hi) >> 1;
      ctx.font = font(mid);
      var lines = wrap(ctx, text, maxW), widest = Math.max.apply(null, lines.map(function (l) { return ctx.measureText(l).width; }));
      if (lines.length * mid * lh <= maxH && widest <= maxW) { best = { s: mid, lines: lines }; lo = mid + 1; } else hi = mid - 1;
    }
    return best;
  }
  function flag(ctx, W, H, hx, hy, k, colour) {
    ctx.strokeStyle = colour; ctx.lineWidth = Math.max(2, 446 * k * 0.0068); ctx.lineCap = 'round';
    ctx.beginPath(); ctx.moveTo(hx, hy); ctx.lineTo(W, hy);
    FLAG.forEach(function (l) { var r = l[0] * Math.PI / 180; ctx.moveTo(hx, hy); ctx.lineTo(hx + l[1] * k * Math.cos(r), hy + l[1] * k * Math.sin(r)); });
    ctx.stroke();
  }
  function draw() {
    var s = SIZES[sz.value], W = s[0], H = s[1], L = lay.value;
    cv.width = W; cv.height = H;
    var ctx = cv.getContext('2d'), m = Math.round(Math.min(W, H) * 0.08), text = q.value.trim() || ' ', by = at.value.trim();
    var caps = up.checked, bg = '#000000', fg = RED, sub = IV;
    if (L === 'banner' || L === 'flag') { bg = FLAGRED; fg = '#000000'; sub = '#000000'; }
    if (L === 'paper') { bg = '#F3EBDD'; fg = '#111111'; sub = '#7A1010'; }
    ctx.fillStyle = bg; ctx.fillRect(0, 0, W, H);
    var top = m, area = H - 2 * m;
    if (L === 'pulsar' && pulsar.complete) {
      ctx.globalAlpha = 0.33; var pw = Math.max(W, H) * 1.1; ctx.drawImage(pulsar, (W - pw) / 2, (H - pw / 2) / 2, pw, pw / 2); ctx.globalAlpha = 1; fg = IV; sub = RED;
    }
    if (L === 'flag') {
      var fh = W > H ? H : W * 0.6;
      flag(ctx, W, H, W * 0.29, W > H ? H * 0.5 : H - m - fh * 0.5, fh / 446 * 0.9, '#000000');
      if (W <= H) area = H - 2 * m - fh - m;
    }
    // corners cut in the house style
    ctx.fillStyle = L === 'banner' || L === 'flag' ? '#000000' : RED;
    var c = Math.round(Math.min(W, H) * 0.045);
    ctx.beginPath(); ctx.moveTo(0, 0); ctx.lineTo(c, 0); ctx.lineTo(0, c); ctx.fill();
    ctx.beginPath(); ctx.moveTo(W, H); ctx.lineTo(W - c, H); ctx.lineTo(W, H - c); ctx.fill();
    // the words
    var mono = L !== 'paper', t = caps ? text.toUpperCase() : text;
    var font = mono ? function (n) { return n + 'px Monogrid, ui-monospace, monospace'; } : function (n) { return '600 ' + n + 'px "Source Serif 4", Georgia, serif'; };
    var foot = Math.round(Math.min(W, H) * 0.12), maxH = area - foot - (by ? m * 0.6 : 0);
    var flagWide = L === 'flag' && W > H, maxW = flagWide ? W * 0.5 - m : W - 2 * m;
    var lh = mono ? 1.12 : 1.22, f = fit(ctx, t, font, maxW, maxH, lh, Math.round(Math.min(W, H) * 0.2));
    ctx.font = font(f.s); ctx.fillStyle = fg; ctx.textBaseline = 'top';
    var blockH = f.lines.length * f.s * lh, y0 = top + Math.max(0, (maxH - blockH) * (L === 'flag' && W > H ? 0.5 : 0.42));
    if (L === 'flag' && W > H) { ctx.textAlign = 'right'; }
    f.lines.forEach(function (l, i) {
      var x = ctx.textAlign === 'right' ? W - m : m;
      if (mono) { ctx.lineWidth = Math.max(1, f.s / 26); ctx.strokeStyle = fg; ctx.strokeText(l, x, y0 + i * f.s * lh); }
      ctx.fillText(l, x, y0 + i * f.s * lh);
    });
    ctx.textAlign = 'left';
    if (by) {
      var bs = Math.round(Math.min(W, H) * 0.032);
      ctx.font = 'italic ' + bs + 'px "Source Serif 4", Georgia, serif'; ctx.fillStyle = sub;
      var bl = wrap(ctx, '— ' + by, maxW);
      if (flagWide) ctx.textAlign = 'right';
      bl.forEach(function (l, i) { ctx.fillText(l, flagWide ? W - m : m, y0 + blockH + bs * 0.8 + i * bs * 1.3); });
      ctx.textAlign = 'left';
    }
    // the mark at the foot
    var fy = H - m - foot * 0.45, es = foot * 0.42;
    if (emblem.complete && emblem.naturalWidth) {
      var ew = es * emblem.naturalWidth / emblem.naturalHeight;
      if (L === 'banner' || L === 'flag' || L === 'paper') { ctx.save(); ctx.filter = 'grayscale(1) brightness(0)'; ctx.drawImage(emblem, m, fy, ew, es); ctx.restore(); }
      else ctx.drawImage(emblem, m, fy, ew, es);
      ctx.font = Math.round(es * 0.42) + 'px Monogrid, ui-monospace, monospace'; ctx.fillStyle = sub; ctx.textBaseline = 'middle';
      ctx.fillText('TECHNICAL INVARIANCE AUTHORITY', m + ew + es * 0.4, fy + es / 2);
      ctx.textAlign = 'right'; ctx.fillText('INVARIANCETECH.INFO', W - m, fy + es / 2); ctx.textAlign = 'left';
      if (ctx.measureText('TECHNICAL INVARIANCE AUTHORITY').width + ctx.measureText('INVARIANCETECH.INFO').width + ew + es > W - 2 * m) {
        ctx.fillStyle = bg; ctx.fillRect(W / 2, fy - 2, W / 2, es + 4);
        ctx.fillStyle = sub; ctx.textAlign = 'right'; ctx.fillText('INVARIANCETECH.INFO', W - m, fy - es * 0.6); ctx.textAlign = 'left';
      }
    }
  }
  (function () { var p = new URLSearchParams(location.search); if (p.get('q')) { q.value = p.get('q').slice(0, 420); at.value = (p.get('a') || '').slice(0, 90); } })();
  var t = 0;
  function later() { clearTimeout(t); t = setTimeout(draw, 120); }
  [q, at].forEach(function (el) { el.addEventListener('input', later); });
  [lay, sz, up].forEach(function (el) { el.addEventListener('change', draw); });
  fontsOk.then(draw, draw);
  draw();

  $('mk-dl').addEventListener('click', function () {
    cv.toBlob(function (b) {
      var a = document.createElement('a'); a.href = URL.createObjectURL(b);
      a.download = 'tia-' + lay.value + '-' + sz.value + '.png'; document.body.appendChild(a); a.click();
      setTimeout(function () { URL.revokeObjectURL(a.href); a.remove(); }, 1000);
    }, 'image/png');
  });
  $('mk-rand').addEventListener('click', function () {
    var mm = String(1 + Math.floor(Math.random() * 12)).padStart(2, '0');
    fetch('/archive/daily/' + mm + '.json').then(function (r) { return r.json(); }).then(function (d) {
      var ks = Object.keys(d), x = d[ks[Math.floor(Math.random() * ks.length)]];
      var s = x[0]; if (s.length > 260) { var cut = s.slice(0, 260).lastIndexOf('. '); s = cut > 80 ? s.slice(0, cut + 1) : s.slice(0, 257) + '…'; }
      q.value = s; at.value = x[2] + ', ' + x[1] + (x[4] ? ', ' + x[4] : ''); draw();
    });
  });
})();

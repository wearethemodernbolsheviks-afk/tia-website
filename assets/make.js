/* Poster maker: draws the words, and the maker's own picture if they add one, onto a canvas in one of five layouts, and downloads it as a PNG.
   Pictures never leave the device: they are read in the browser and drawn onto the canvas. */
(function () {
  'use strict';
  var cv = document.getElementById('mk-cv'); if (!cv) return;
  var $ = function (id) { return document.getElementById(id); };
  var q = $('mk-q'), at = $('mk-a'), lay = $('mk-l'), sz = $('mk-s'), up = $('mk-u'), sp = $('mk-sp'), mk = $('mk-mk');
  var pic = { img: null, mode: 'behind', fx: 'duo', zoom: 1, ox: 0, oy: 0, cache: null, key: '' };
  var SIZES = { a3: [2480, 3508], phone: [1179, 2556], desktop: [2560, 1440], square: [2160, 2160], story: [1080, 1920] };
  var RED = '#FF2A2A', IV = '#EDE6DC', FLAGRED = '#EC0A0A';
  var FLAG = [[-53, 253], [-47.5, 100], [-68, 104], [-98.5, 142], [-145, 111], [-15.5, 124], [17, 211], [47.5, 88], [58.3, 231], [57.6, 228], [95, 144], [129, 89], [163, 95], [175.5, 157], [178, 146]];
  var pulsar = new Image(), emblem = new Image(), ready = 0;
  pulsar.onload = emblem.onload = function () { ready++; draw(); };
  pulsar.src = '/assets/pulsar.svg'; emblem.src = '/assets/emblem_globe.webp';
  var fontsOk = (document.fonts ? Promise.all([document.fonts.load('80px Invariance Text'), document.fonts.load('40px "Source Serif 4"')]) : Promise.resolve());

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
  // the picture, cropped to cover a box, with zoom and a pan offset (in -1..1 of the overflow), then given its effect
  function picture(ctx, x, y, w, h, tint, bg) {
    var im = pic.img, key = [w, h, pic.zoom, pic.ox, pic.oy, pic.fx, tint, bg].join('|');
    if (pic.key !== key) {
      var c = document.createElement('canvas'); c.width = Math.round(w); c.height = Math.round(h);
      var g = c.getContext('2d'), sc = Math.max(w / im.naturalWidth, h / im.naturalHeight) * pic.zoom, iw = im.naturalWidth * sc, ih = im.naturalHeight * sc;
      g.drawImage(im, (w - iw) / 2 + pic.ox * (iw - w) / 2, (h - ih) / 2 + pic.oy * (ih - h) / 2, iw, ih);
      if (pic.fx !== 'orig') {
        var d = g.getImageData(0, 0, c.width, c.height), px = d.data, hi = hex(tint), lo = hex(bg);
        for (var i = 0; i < px.length; i += 4) {
          var v = (0.299 * px[i] + 0.587 * px[i + 1] + 0.114 * px[i + 2]) / 255;
          v = Math.min(1, Math.max(0, (v - 0.5) * 1.25 + 0.5));   // a little more contrast, like a print
          if (pic.fx === 'bw') { px[i] = px[i + 1] = px[i + 2] = v * 255; }
          else { px[i] = lo[0] + (hi[0] - lo[0]) * v; px[i + 1] = lo[1] + (hi[1] - lo[1]) * v; px[i + 2] = lo[2] + (hi[2] - lo[2]) * v; }
        }
        g.putImageData(d, 0, 0);
      }
      pic.cache = c; pic.key = key;
    }
    ctx.drawImage(pic.cache, x, y);
  }
  function hex(h) { h = h.replace('#', ''); return [parseInt(h.slice(0, 2), 16), parseInt(h.slice(2, 4), 16), parseInt(h.slice(4, 6), 16)]; }
  var box = null; // where the picture was drawn, for dragging
  function draw() {
    var s = SIZES[sz.value], W = s[0], H = s[1], L = lay.value;
    cv.width = W; cv.height = H;
    var ctx = cv.getContext('2d'), m = Math.round(Math.min(W, H) * 0.08), text = q.value.trim() || ' ', by = at.value.trim();
    var caps = up.checked, bg = '#000000', fg = RED, sub = IV;
    if (L === 'banner' || L === 'flag') { bg = FLAGRED; fg = '#000000'; sub = '#000000'; }
    if (L === 'paper') { bg = '#F3EBDD'; fg = '#111111'; sub = '#7A1010'; }
    ctx.fillStyle = bg; ctx.fillRect(0, 0, W, H);
    var top = m, area = H - 2 * m, small = sp.value.trim(), showMark = mk.checked;
    box = null;
    if (pic.img && pic.mode === 'behind') {
      var tint = L === 'paper' ? '#7A1010' : L === 'banner' || L === 'flag' ? FLAGRED : RED, dark = L === 'paper' ? '#F3EBDD' : '#000000';
      if (L === 'banner' || L === 'flag') dark = '#000000';
      picture(ctx, 0, 0, W, H, tint, dark); box = [0, 0, W, H];
      // a veil so the words stay readable
      ctx.globalAlpha = pic.fx === 'orig' ? 0.55 : 0.45; ctx.fillStyle = L === 'paper' ? '#F3EBDD' : '#000000'; ctx.fillRect(0, 0, W, H); ctx.globalAlpha = 1;
      if (L === 'banner' || L === 'flag') { fg = '#FFFFFF'; sub = IV; }
      if (L === 'mono') sub = IV;
    }
    if (pic.img && pic.mode === 'top') {
      var wide = W > H, pw0 = wide ? W * 0.5 - m * 1.5 : W - 2 * m, ph0 = wide ? H - 2 * m : (H - 2 * m) * 0.42;
      picture(ctx, m, m, pw0, ph0, L === 'paper' ? '#7A1010' : L === 'banner' || L === 'flag' ? '#FFFFFF' : RED, L === 'paper' ? '#F3EBDD' : '#000000'); box = [m, m, pw0, ph0];
      if (wide) { /* words go on the right */ } else { top = m + ph0 + m * 0.6; area = H - top - m; }
    }
    if (L === 'pulsar' && pulsar.complete && !(pic.img && pic.mode === 'behind')) {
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
    var font = mono ? function (n) { return n + 'px Invariance Text, ui-monospace, monospace'; } : function (n) { return '600 ' + n + 'px "Source Serif 4", Georgia, serif'; };
    var spS = Math.round(Math.min(W, H) * 0.034), spLines = 0;
    if (small) { ctx.font = spS + 'px Invariance Text, ui-monospace, monospace'; spLines = small.split('\n').reduce(function (n, l) { return n + Math.max(1, wrap(ctx, l, W - 2 * m).length); }, 0); }
    var foot = (showMark ? Math.round(Math.min(W, H) * 0.12) : m * 0.2) + (spLines ? spLines * spS * 1.35 + spS : 0), maxH = area - foot - (by ? m * 0.6 : 0);
    var picRight = pic.img && pic.mode === 'top' && W > H, flagWide = (L === 'flag' && W > H) || picRight, maxW = flagWide ? W * 0.5 - m : W - 2 * m;
    var lh = mono ? 1.12 : 1.22, f = fit(ctx, t, font, maxW, maxH, lh, Math.round(Math.min(W, H) * 0.2));
    ctx.font = font(f.s); ctx.fillStyle = fg; ctx.textBaseline = 'top';
    var blockH = f.lines.length * f.s * lh, y0 = top + Math.max(0, (maxH - blockH) * (flagWide ? 0.5 : 0.42));
    if (flagWide) { ctx.textAlign = 'right'; }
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
    // small print: dates, places, a call to action
    if (small) {
      var markH = showMark ? Math.round(Math.min(W, H) * 0.12) : 0, sy = H - m - markH - spLines * spS * 1.35;
      ctx.font = spS + 'px Invariance Text, ui-monospace, monospace'; ctx.fillStyle = sub; ctx.textBaseline = 'top';
      if (flagWide) ctx.textAlign = 'right';
      var li = 0; small.split('\n').forEach(function (para) { (wrap(ctx, caps ? para.toUpperCase() : para, flagWide ? maxW : W - 2 * m).concat(para.trim() ? [] : [''])).forEach(function (l) { ctx.fillText(l, flagWide ? W - m : m, sy + li * spS * 1.35); li++; }); });
      ctx.textAlign = 'left';
    }
    // the mark at the foot
    var es = Math.round(Math.min(W, H) * 0.12) * 0.42, fy = H - m - Math.round(Math.min(W, H) * 0.12) * 0.45;
    if (showMark && emblem.complete && emblem.naturalWidth) {
      var ew = es * emblem.naturalWidth / emblem.naturalHeight;
      if (L === 'banner' || L === 'flag' || L === 'paper') { ctx.save(); ctx.filter = 'grayscale(1) brightness(0)'; ctx.drawImage(emblem, m, fy, ew, es); ctx.restore(); }
      else ctx.drawImage(emblem, m, fy, ew, es);
      ctx.font = Math.round(es * 0.42) + 'px Invariance Text, ui-monospace, monospace'; ctx.fillStyle = sub; ctx.textBaseline = 'middle';
      ctx.fillText('TECHNICAL INVARIANCE AUTHORITY', m + ew + es * 0.4, fy + es / 2);
      ctx.textAlign = 'right'; ctx.fillText('INVARIANCETECH.INFO', W - m, fy + es / 2); ctx.textAlign = 'left';
      if (ctx.measureText('TECHNICAL INVARIANCE AUTHORITY').width + ctx.measureText('INVARIANCETECH.INFO').width + ew + es > W - 2 * m) {
        ctx.fillStyle = bg; ctx.fillRect(W / 2, fy - 2, W / 2, es + 4);
        ctx.fillStyle = sub; ctx.textAlign = 'right'; ctx.fillText('INVARIANCETECH.INFO', W - m, fy - es * 0.6); ctx.textAlign = 'left';
      }
    }
  }
  (function () { var p = new URLSearchParams(location.search); if (p.get('q')) { q.value = p.get('q').slice(0, 800); at.value = (p.get('a') || '').slice(0, 90); } })();
  var t = 0;
  function later() { clearTimeout(t); t = setTimeout(draw, 120); }
  [q, at, sp].forEach(function (el) { el.addEventListener('input', later); });
  [lay, sz, up, mk].forEach(function (el) { el.addEventListener('change', draw); });

  /* your own picture: choose, drop or paste; drag it on the preview to move it */
  var pf = $('mk-pf'), pm = $('mk-pm'), px = $('mk-px'), pz = $('mk-pz'), pr = $('mk-pr'), pctl = $('mk-pctl'), url = null;
  function take(file) {
    if (!file || !/^image\//.test(file.type)) return;
    if (url) URL.revokeObjectURL(url);
    url = URL.createObjectURL(file);
    var im = new Image();
    im.onload = function () { pic.img = im; pic.ox = pic.oy = 0; pic.zoom = 1; pz.value = 1; pic.key = ''; pctl.hidden = false; cv.classList.add('pan'); $('mk-pn').textContent = file.name || 'Pasted picture'; draw(); };
    im.onerror = function () { $('mk-pn').textContent = 'That picture could not be opened.'; };
    im.src = url;
  }
  pf.addEventListener('change', function () { take(pf.files[0]); });
  pm.addEventListener('change', function () { pic.mode = pm.value; pic.key = ''; draw(); });
  px.addEventListener('change', function () { pic.fx = px.value; pic.key = ''; draw(); });
  pz.addEventListener('input', function () { pic.zoom = +pz.value; later(); });
  pr.addEventListener('click', function () { pic.img = null; pic.cache = null; pic.key = ''; pctl.hidden = true; cv.classList.remove('pan'); pf.value = ''; $('mk-pn').textContent = ''; if (url) { URL.revokeObjectURL(url); url = null; } draw(); });
  var pv = cv.parentNode;
  ['dragenter', 'dragover'].forEach(function (ev) { pv.addEventListener(ev, function (e) { e.preventDefault(); pv.classList.add('drop'); }); });
  ['dragleave', 'drop'].forEach(function (ev) { pv.addEventListener(ev, function (e) { e.preventDefault(); pv.classList.remove('drop'); }); });
  pv.addEventListener('drop', function (e) { var f = e.dataTransfer && e.dataTransfer.files[0]; if (f) take(f); });
  document.addEventListener('paste', function (e) {
    var items = (e.clipboardData || {}).items || []; for (var i = 0; i < items.length; i++) if (items[i].type.indexOf('image/') === 0) { take(items[i].getAsFile()); e.preventDefault(); return; }
  });
  var drag = null;
  cv.addEventListener('pointerdown', function (e) {
    if (!pic.img || !box) return;
    var r = cv.getBoundingClientRect(), k = cv.width / r.width, x = (e.clientX - r.left) * k, y = (e.clientY - r.top) * k;
    if (x < box[0] || y < box[1] || x > box[0] + box[2] || y > box[1] + box[3]) return;
    drag = { x: e.clientX, y: e.clientY, ox: pic.ox, oy: pic.oy, k: k }; cv.setPointerCapture(e.pointerId); e.preventDefault();
  });
  cv.addEventListener('pointermove', function (e) {
    if (!drag) return;
    var im = pic.img, sc = Math.max(box[2] / im.naturalWidth, box[3] / im.naturalHeight) * pic.zoom, ow = im.naturalWidth * sc - box[2], oh = im.naturalHeight * sc - box[3];
    pic.ox = ow > 1 ? Math.max(-1, Math.min(1, drag.ox + (e.clientX - drag.x) * drag.k * 2 / ow)) : 0;
    pic.oy = oh > 1 ? Math.max(-1, Math.min(1, drag.oy + (e.clientY - drag.y) * drag.k * 2 / oh)) : 0;
    later();
  });
  cv.addEventListener('pointerup', function () { drag = null; });
  cv.addEventListener('pointercancel', function () { drag = null; });

  /* words from a text file */
  $('mk-tf').addEventListener('change', function (e) {
    var f = e.target.files[0]; if (!f) return;
    f.text().then(function (t) { q.value = t.replace(/\s+/g, ' ').trim().slice(0, 800); draw(); e.target.value = ''; });
  });
  fontsOk.then(draw, draw);
  draw();

  $('mk-dl').addEventListener('click', function () {
    cv.toBlob(function (b) {
      var a = document.createElement('a'); a.href = URL.createObjectURL(b);
      a.download = 'poster-' + lay.value + '-' + sz.value + '.png'; document.body.appendChild(a); a.click();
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

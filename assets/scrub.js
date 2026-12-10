/* Photo cleaner: strips the hidden data from a photo and covers faces, entirely inside this browser tab. Nothing is uploaded:
   this file makes no network requests. The cleaned copy is drawn fresh onto a canvas and encoded again, so it carries no
   metadata at all; boxes you draw are filled solid or pixelated with noise before encoding, at full resolution. */
(function () {
  'use strict';
  var $ = function (id) { return document.getElementById(id); };
  var box = $('sc-app'); if (!box) return;
  var drop = $('sc-drop'), inp = $('sc-file'), cv = $('sc-cv'), g = cv.getContext('2d'), found = $('sc-found'), out = $('sc-out'), tools = $('sc-tools');
  var img = null, W = 0, H = 0, rects = [], mode = 'pix', drag = null, scale = 1, srcName = '';

  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }

  // ---------------------------------------------------------------- reading what the file carries
  function readMeta(buf) {
    var d = new DataView(buf), u8 = new Uint8Array(buf), items = [], gps = null;
    function ascii(o, n) { var s = ''; for (var i = 0; i < n && o + i < u8.length; i++) { var c = u8[o + i]; if (!c) break; s += String.fromCharCode(c); } return s.trim(); }
    if (d.getUint16(0) === 0xFFD8) {   // JPEG: walk the segments before the image data
      var o = 2;
      while (o + 4 < d.byteLength) {
        if (u8[o] !== 0xFF) break; var mk = u8[o + 1], len = d.getUint16(o + 2); if (mk === 0xDA || mk === 0xD9) break;
        var seg = o + 4;
        if (mk === 0xE1 && ascii(seg, 4) === 'Exif') { var r = tiff(d, seg + 6, ascii); items = items.concat(r.items); gps = r.gps || gps; }
        else if (mk === 0xE1 && ascii(seg, 28).indexOf('http://ns.adobe.com/xap') === 0) items.push(['XMP block', 'editing history, sometimes location and names']);
        else if (mk === 0xED) items.push(['IPTC / Photoshop block', 'captions, names, places, copyright']);
        else if (mk === 0xE2 && ascii(seg, 11) === 'ICC_PROFILE') items.push(['Colour profile', 'harmless, but can hint at the device']);
        else if (mk === 0xFE) items.push(['Comment', ascii(seg, Math.min(len - 2, 80)) || '(empty)']);
        else if (mk >= 0xE3 && mk <= 0xEF) items.push(['Maker data block (APP' + (mk - 0xE0) + ')', 'camera-specific, may include serial numbers']);
        o += 2 + len;
      }
    } else if (d.getUint32(0) === 0x89504E47) {   // PNG: text chunks and embedded EXIF
      var p = 8;
      while (p + 8 < d.byteLength) { var ln = d.getUint32(p), ty = ascii(p + 4, 4);
        if (ty === 'tEXt' || ty === 'iTXt' || ty === 'zTXt') items.push(['Text chunk', ascii(p + 8, Math.min(ln, 60))]);
        if (ty === 'eXIf') { var r2 = tiff(d, p + 8, ascii); items = items.concat(r2.items); gps = r2.gps || gps; }
        if (ty === 'IEND') break; p += 12 + ln; }
    }
    return { items: items, gps: gps };
  }
  function tiff(d, base, ascii) {
    var items = [], gps = null, le = d.getUint16(base) === 0x4949;
    var u16 = function (o) { return d.getUint16(base + o, le); }, u32 = function (o) { return d.getUint32(base + o, le); };
    var NAMES = { 0x010F: 'Camera maker', 0x0110: 'Camera model', 0x0131: 'Software', 0x0132: 'Date changed', 0x013B: 'Artist', 0x8298: 'Copyright', 0x9003: 'Date taken', 0xA431: 'Camera serial number', 0xA434: 'Lens', 0xA430: 'Owner name', 0x9010: 'Time zone' };
    function val(o) { var ty = u16(o + 2), n = u32(o + 4), off = n * ([0, 1, 1, 2, 4, 8, 1, 1, 2, 4, 8][ty] || 1) > 4 ? u32(o + 8) : o + 8;
      if (ty === 2) return ascii(base + off, n); if (ty === 3) return u16(off); if (ty === 4) return u32(off);
      if (ty === 5) { var a = []; for (var i = 0; i < n; i++) a.push(u32(off + i * 8) / (u32(off + i * 8 + 4) || 1)); return a; } return null; }
    function ifd(o, cb) { if (!o || base + o + 2 > d.byteLength) return; var n = u16(o); for (var i = 0; i < n; i++) { var e = o + 2 + i * 12; if (base + e + 12 > d.byteLength) return; cb(u16(e), e); } }
    var exifPtr = 0, gpsPtr = 0;
    try {
      ifd(u32(4), function (tag, e) { if (tag === 0x8769) exifPtr = u32(e + 8); else if (tag === 0x8825) gpsPtr = u32(e + 8); else if (NAMES[tag]) { var v = val(e); if (v !== '' && v != null) items.push([NAMES[tag], String(v)]); } });
      ifd(exifPtr, function (tag, e) { if (NAMES[tag]) { var v = val(e); if (v !== '' && v != null) items.push([NAMES[tag], String(v)]); } });
      var G = {}; ifd(gpsPtr, function (tag, e) { G[tag] = val(e); });
      if (G[2] && G[4]) { var dms = function (a) { return a[0] + a[1] / 60 + a[2] / 3600; }, la = dms(G[2]) * (G[1] === 'S' ? -1 : 1), lo = dms(G[4]) * (G[3] === 'W' ? -1 : 1);
        if (isFinite(la) && isFinite(lo) && (la || lo)) { gps = [la, lo]; items.unshift(['Location', la.toFixed(5) + ', ' + lo.toFixed(5) + (G[6] ? ', ' + Math.round(G[6][0]) + ' m up' : '')]); } }
      else if (gpsPtr) items.unshift(['GPS block', 'present, without a full position']);
    } catch (err) { items.push(['EXIF block', 'present (could not read all of it)']); }
    if (!items.length) items.push(['EXIF block', 'present']);
    return { items: items, gps: gps };
  }

  // ---------------------------------------------------------------- loading
  function load(file) {
    if (!file) return; srcName = file.name || 'photo';
    if (/heic|heif/i.test(file.type) || /\.hei[cf]$/i.test(srcName)) { found.innerHTML = '<p class="sc-warn">This is a HEIC photo, which most browsers cannot open. On an iPhone, set Settings → Camera → Formats to “Most Compatible”, or share the photo as JPEG, then try again.</p>'; }
    file.arrayBuffer().then(function (buf) {
      var m = readMeta(buf);
      found.innerHTML = m.items.length
        ? '<p class="sc-h">' + (m.gps ? '<b class="sc-red">This photo says where it was taken.</b> ' : '') + 'Hidden in this file, and removed from the copy:</p><ul>' + m.items.map(function (it) { return '<li' + (it[0] === 'Location' ? ' class="sc-red"' : '') + '><span>' + esc(it[0]) + '</span>' + esc(it[1]) + '</li>'; }).join('') + '</ul>'
        : '<p class="sc-h">No hidden data found in this file. The copy will be re-encoded anyway, which removes anything this page cannot read.</p>';
      var blob = new Blob([buf], { type: file.type || 'image/jpeg' });
      var done = function (bmp) { img = bmp; W = bmp.width; H = bmp.height; rects = []; box.classList.add('sc-has'); fit(); draw(); autoBtn(); out.innerHTML = ''; };
      if (window.createImageBitmap) createImageBitmap(blob, { imageOrientation: 'from-image' }).then(done, function () { viaImg(blob, done); });
      else viaImg(blob, done);
    });
  }
  function viaImg(blob, done) { var u = URL.createObjectURL(blob), im = new Image(); im.onload = function () { done(im); URL.revokeObjectURL(u); }; im.onerror = function () { found.innerHTML += '<p class="sc-warn">This browser could not open the picture.</p>'; }; im.src = u; }
  inp.addEventListener('change', function () { load(inp.files[0]); });
  ['dragover', 'dragenter'].forEach(function (e) { drop.addEventListener(e, function (ev) { ev.preventDefault(); drop.classList.add('on'); }); });
  ['dragleave', 'drop'].forEach(function (e) { drop.addEventListener(e, function (ev) { ev.preventDefault(); drop.classList.remove('on'); }); });
  drop.addEventListener('drop', function (ev) { var f = ev.dataTransfer.files[0]; if (f) load(f); });
  addEventListener('paste', function (ev) { var f = [].slice.call(ev.clipboardData.files || [])[0]; if (f && /^image\//.test(f.type)) load(f); });

  // ---------------------------------------------------------------- covering faces
  function fit() { var mw = cv.parentNode.clientWidth, mh = Math.min(innerHeight * 0.7, 720); scale = Math.min(mw / W, mh / H, 1); var d = devicePixelRatio || 1; cv.width = W * scale * d; cv.height = H * scale * d; cv.style.width = W * scale + 'px'; cv.style.height = H * scale + 'px'; g.setTransform(scale * d, 0, 0, scale * d, 0, 0); }
  addEventListener('resize', function () { if (img) { fit(); draw(); } });
  function cover(ctx, r, m, sc) {   // fill one box: solid, or pixelated with noise so it cannot be sharpened back
    var x = Math.round(r.x), y = Math.round(r.y), w = Math.round(r.w), h = Math.round(r.h); if (w < 2 || h < 2) return;
    if (m === 'black') { ctx.fillStyle = '#000'; ctx.fillRect(x, y, w, h); return; }
    var bs = Math.max(10 / (sc || 1), Math.min(w, h) / 7);
    var t = document.createElement('canvas'), nx = Math.max(1, Math.ceil(w / bs)), ny = Math.max(1, Math.ceil(h / bs)); t.width = nx; t.height = ny;
    var tg = t.getContext('2d'); tg.imageSmoothingEnabled = true; tg.drawImage(ctx.canvas, x * (sc || 1), y * (sc || 1), w * (sc || 1), h * (sc || 1), 0, 0, nx, ny);
    var px = tg.getImageData(0, 0, nx, ny); for (var i = 0; i < px.data.length; i += 4) { var n = (Math.random() - 0.5) * 70; px.data[i] = clamp(px.data[i] + n); px.data[i + 1] = clamp(px.data[i + 1] + n); px.data[i + 2] = clamp(px.data[i + 2] + n); }
    tg.putImageData(px, 0, 0); ctx.save(); ctx.imageSmoothingEnabled = false; ctx.drawImage(t, 0, 0, nx, ny, x, y, w, h); ctx.restore();
  }
  function clamp(v) { return v < 0 ? 0 : v > 255 ? 255 : v; }
  function draw() {
    if (!img) return; var d = devicePixelRatio || 1; g.drawImage(img, 0, 0, W, H);
    rects.forEach(function (r) { cover(g, r, r.m, scale * d); });
    rects.forEach(function (r) { g.strokeStyle = '#FF2A2A'; g.lineWidth = 2 / scale; g.strokeRect(r.x, r.y, r.w, r.h); });
    if (drag && drag.r) { g.strokeStyle = '#FF2A2A'; g.setLineDash([6 / scale, 4 / scale]); g.lineWidth = 2 / scale; g.strokeRect(drag.r.x, drag.r.y, drag.r.w, drag.r.h); g.setLineDash([]); }
    $('sc-n').textContent = rects.length ? rects.length + (rects.length === 1 ? ' area covered' : ' areas covered') : 'Drag over each face, tattoo, name or sign';
  }
  function at(e) { var b = cv.getBoundingClientRect(); return [(e.clientX - b.left) / scale, (e.clientY - b.top) / scale]; }
  cv.addEventListener('pointerdown', function (e) { if (!img) return; var p = at(e); cv.setPointerCapture(e.pointerId); drag = { x: p[0], y: p[1], r: null }; });
  cv.addEventListener('pointermove', function (e) { if (!drag) return; var p = at(e); drag.r = { x: Math.min(drag.x, p[0]), y: Math.min(drag.y, p[1]), w: Math.abs(p[0] - drag.x), h: Math.abs(p[1] - drag.y), m: mode }; draw(); });
  cv.addEventListener('pointerup', function (e) {
    if (!drag) return; var p = at(e);
    if (drag.r && drag.r.w > 6 && drag.r.h > 6) rects.push(drag.r);
    else { for (var i = rects.length - 1; i >= 0; i--) { var r = rects[i]; if (p[0] >= r.x && p[0] <= r.x + r.w && p[1] >= r.y && p[1] <= r.y + r.h) { rects.splice(i, 1); break; } } }   // a click on a box takes it away
    drag = null; draw(); out.innerHTML = '';
  });
  tools.addEventListener('click', function (e) {
    var b = e.target.closest('button'); if (!b) return; var a = b.getAttribute('data-a');
    if (a === 'pix' || a === 'black') { mode = a; tools.querySelectorAll('[data-a=pix],[data-a=black]').forEach(function (x) { x.setAttribute('aria-pressed', x === b); }); rects.forEach(function (r) { r.m = mode; }); draw(); }
    if (a === 'undo') { rects.pop(); draw(); }
    if (a === 'auto') detect();
    if (a === 'save') save();
  });
  function autoBtn() { var b = tools.querySelector('[data-a=auto]'); if (b) b.hidden = !('FaceDetector' in window); }
  function detect() {   // only where the browser has its own face detector built in; nothing is downloaded
    try { new window.FaceDetector({ fastMode: false, maxDetectedFaces: 50 }).detect(img).then(function (fs) {
      fs.forEach(function (f) { var bb = f.boundingBox, px = bb.width * 0.3, py = bb.height * 0.35; rects.push({ x: Math.max(0, bb.x - px), y: Math.max(0, bb.y - py), w: Math.min(W, bb.width + 2 * px), h: Math.min(H, bb.height + 2 * py), m: mode }); });
      draw(); $('sc-n').textContent = fs.length + ' faces found. Check every one, and cover any it missed.'; }); } catch (err) {}
  }

  // ---------------------------------------------------------------- the clean copy
  function save() {
    if (!img) return;
    var big = $('sc-small').checked ? Math.min(1, 2048 / Math.max(W, H)) : 1, c = document.createElement('canvas'); c.width = Math.round(W * big); c.height = Math.round(H * big);
    var x = c.getContext('2d'); x.drawImage(img, 0, 0, c.width, c.height);
    rects.forEach(function (r) { cover(x, { x: r.x * big, y: r.y * big, w: r.w * big, h: r.h * big }, r.m, 1); });
    c.toBlob(function (blob) {
      blob.arrayBuffer().then(function (buf) {
        var left = readMeta(buf).items.filter(function (it) { return it[0] !== 'Colour profile'; }), u = URL.createObjectURL(blob);   // browsers add a standard sRGB profile: it says nothing about you
        out.innerHTML = '<a class="dk-btn" download="photo-cleaned.jpg" href="' + u + '">Save the clean copy</a> <span class="sc-ok">' + (left.length ? 'Warning: something was left in.' : 'Checked: the copy carries no hidden data. ' + c.width + ' × ' + c.height + ', ' + Math.round(blob.size / 1024) + ' KB.') + '</span>';
      });
    }, 'image/jpeg', 0.9);
  }
})();

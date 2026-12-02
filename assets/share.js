/* Pass it on: send a text as a looping stream of QR codes; receive it with the camera. No network needed once the page is loaded.
   Frame: 'T' 'I' flag id(2) index(2) count(2) payload — flag 1 means the payload is deflate-compressed. */
(function () {
  'use strict';
  var $ = function (id) { return document.getElementById(id); };
  if (!$('sh-go')) return;
  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  var CHUNK = 600;

  /* ---------- tabs ---------- */
  function tab(t) {
    Array.prototype.forEach.call(document.querySelectorAll('[data-tab]'), function (b) { b.setAttribute('aria-selected', b.getAttribute('data-tab') === t ? 'true' : 'false'); });
    Array.prototype.forEach.call(document.querySelectorAll('.sh2-p'), function (p) { p.hidden = p.getAttribute('data-p') !== t; });
    if (t === 'kept') listKept();
    if (t !== 'send') stopSend();
    if (t !== 'get') stopCam();
  }
  Array.prototype.forEach.call(document.querySelectorAll('[data-tab]'), function (b) { b.addEventListener('click', function () { tab(b.getAttribute('data-tab')); }); });

  /* ---------- storage of received texts ---------- */
  function db() { return new Promise(function (ok, no) { var r = indexedDB.open('tia-share', 1); r.onupgradeneeded = function () { r.result.createObjectStore('texts', { keyPath: 'k' }); }; r.onsuccess = function () { ok(r.result); }; r.onerror = no; }); }
  function put(o) { return db().then(function (d) { return new Promise(function (ok) { var tx = d.transaction('texts', 'readwrite'); tx.objectStore('texts').put(o); tx.oncomplete = ok; }); }); }
  function all() { return db().then(function (d) { return new Promise(function (ok) { var r = d.transaction('texts').objectStore('texts').getAll(); r.onsuccess = function () { ok(r.result || []); }; }); }); }
  function listKept() {
    all().then(function (l) {
      $('kp-list').innerHTML = l.length ? '<ul>' + l.sort(function (a, b) { return b.at - a.at; }).map(function (o, i) { return '<li><button type="button" data-i="' + esc(o.k) + '">' + esc(o.t) + (o.s ? ' · ' + esc(o.s) : '') + '</button><small>' + esc(o.b || '') + ' · ' + new Date(o.at).toLocaleDateString() + '</small></li>'; }).join('') + '</ul>' : '<p class="tl2-n">Nothing received yet. Texts you receive stay on this device.</p>';
      Array.prototype.forEach.call($('kp-list').querySelectorAll('[data-i]'), function (b) { b.addEventListener('click', function () { var o = l.filter(function (x) { return x.k === b.getAttribute('data-i'); })[0]; if (o) read(o); }); });
    }).catch(function () { $('kp-list').innerHTML = '<p class="tl2-n">This browser cannot keep texts.</p>'; });
  }
  function read(o) {
    var a = $('kp-read'); a.hidden = false;
    a.innerHTML = '<h1>' + esc(o.t) + '</h1><p style="color:#ABA097">' + esc(o.b || '') + (o.s ? ' · ' + esc(o.s) : '') + '</p>' + o.x.map(function (b) { return b[0] === 'p' ? '<p>' + esc(b[1]) + '</p>' : '<' + b[0] + '>' + esc(b[1]) + '</' + b[0] + '>'; }).join('');
    a.scrollIntoView({ behavior: 'smooth' });
  }

  /* ---------- extracting a text ---------- */
  var src = { meta: null, blocks: [], heads: [] };
  function load(path) {
    $('sh-title').textContent = 'Loading…';
    return fetch(path).then(function (r) { return r.text(); }).then(function (h) {
      var doc = new DOMParser().parseFromString(h, 'text/html'), meta;
      try { meta = JSON.parse(doc.getElementById('rd-meta').textContent); } catch (e) { meta = { title: doc.title, by: '', url: path }; }
      var art = doc.querySelector('article.text');
      var blocks = Array.prototype.filter.call(art ? art.children : [], function (b) { return /^(P|H2|H3|BLOCKQUOTE)$/.test(b.tagName) && b.textContent.trim(); })
        .map(function (b) { b.querySelectorAll('a.pl, sup').forEach(function (x) { x.remove(); }); return [b.tagName === 'BLOCKQUOTE' ? 'p' : b.tagName.toLowerCase(), b.textContent.replace(/\s+/g, ' ').trim()]; });
      var heads = []; blocks.forEach(function (b, i) { if (b[0] === 'h2') heads.push([b[1].slice(0, 70), i]); });
      src = { meta: meta, blocks: blocks, heads: heads };
      var sel = $('sh-c'); sel.innerHTML = '<option value="all">The whole text</option>' + heads.map(function (hd, k) { return '<option value="' + k + '">' + esc(hd[0]) + '</option>'; }).join('');
      var size = blocks.reduce(function (a, b) { return a + b[1].length; }, 0);
      if (size > 160000 && heads.length) sel.value = '0';
      $('sh-title').textContent = meta.title + (meta.by ? ' · ' + meta.by : '');
      info();
    });
  }
  function part() {
    var v = $('sh-c').value, H = src.heads;
    if (v === 'all' || !H.length) return { x: src.blocks, s: '' };
    var k = +v; return { x: src.blocks.slice(H[k][1], H[k + 1] ? H[k + 1][1] : src.blocks.length), s: H[k][0] };
  }
  function info() {
    var p = part(), n = p.x.reduce(function (a, b) { return a + b[1].length; }, 0), est = Math.ceil(n * 0.38 / CHUNK);
    $('sh-info').textContent = Math.round(n / 1000) + ',000 characters: about ' + est + ' codes, ' + Math.ceil(est / 5) + ' seconds a loop.' + (est > 400 ? ' That is long: choose one part.' : '');
  }
  $('sh-c').addEventListener('change', info);
  fetch('/assets/texts.json').then(function (r) { return r.json(); }).then(function (l) {
    var sel = $('sh-t'), want = new URLSearchParams(location.search).get('t');
    sel.innerHTML = '<option value="">Choose a text…</option>' + l.map(function (r) { return '<option value="' + esc(r[1]) + '">' + esc(r[0]) + '</option>'; }).join('');
    if (want && /^\/archive\/[a-z0-9\-\/]+\/$/.test(want)) { if (!l.some(function (r) { return r[1] === want; })) sel.insertAdjacentHTML('afterbegin', '<option value="' + esc(want) + '">' + esc(want) + '</option>'); sel.value = want; load(want); }
    sel.addEventListener('change', function () { if (sel.value) load(sel.value); });
  }).catch(function () {});

  /* ---------- sending ---------- */
  var sendT = 0;
  function compress(bytes) {
    if (!window.CompressionStream) return Promise.resolve({ b: bytes, f: 0 });
    var cs = new Blob([bytes]).stream().pipeThrough(new CompressionStream('deflate-raw'));
    return new Response(cs).arrayBuffer().then(function (a) { return { b: new Uint8Array(a), f: 1 }; });
  }
  function draw(bytes) {
    var q = qrcodegen.QrCode.encodeBinary(Array.prototype.slice.call(bytes), qrcodegen.QrCode.Ecc.LOW), cv = $('sh-cv'), g = cv.getContext('2d');
    var s = q.size + 8, px = Math.floor(600 / s); cv.width = cv.height = s * px;
    g.fillStyle = '#FFFFFF'; g.fillRect(0, 0, cv.width, cv.height); g.fillStyle = '#000000';
    for (var y = 0; y < q.size; y++) for (var x = 0; x < q.size; x++) if (q.getModule(x, y)) g.fillRect((x + 4) * px, (y + 4) * px, px, px);
  }
  $('sh-go').addEventListener('click', function () {
    if (!src.meta) { $('sh-info').textContent = 'Choose a text first.'; return; }
    var p = part(), obj = { t: src.meta.title, b: src.meta.by || '', u: src.meta.url || '', s: p.s, x: p.x };
    compress(new TextEncoder().encode(JSON.stringify(obj))).then(function (c) {
      var n = Math.ceil(c.b.length / CHUNK), id = Math.floor(Math.random() * 65535), frames = [];
      if (n > 1200) { $('sh-info').textContent = 'Too long to send in one go: choose one part.'; return; }
      for (var i = 0; i < n; i++) {
        var chunk = c.b.subarray(i * CHUNK, (i + 1) * CHUNK), f = new Uint8Array(9 + chunk.length);
        f.set([84, 73, c.f, id >> 8, id & 255, i >> 8, i & 255, n >> 8, n & 255]); f.set(chunk, 9); frames.push(f);
      }
      $('sh-qr').hidden = false; var k = 0, loops = 0;
      clearInterval(sendT);
      var tick = function () { draw(frames[k]); $('sh-n').textContent = 'Code ' + (k + 1) + ' of ' + n + (loops ? ' · loop ' + (loops + 1) : '') + '. Keep this screen bright and still.'; k++; if (k >= n) { k = 0; loops++; } };
      tick(); sendT = setInterval(tick, 220);
      $('sh-qr').scrollIntoView({ behavior: 'smooth', block: 'center' });
      try { if (navigator.wakeLock) navigator.wakeLock.request('screen').catch(function () {}); } catch (e) {}
    });
  });
  function stopSend() { clearInterval(sendT); sendT = 0; if ($('sh-qr')) $('sh-qr').hidden = true; }
  $('sh-stop').addEventListener('click', stopSend);

  /* ---------- receiving ---------- */
  var stream = null, raf = 0, got = null;
  function stopCam() { if (stream) stream.getTracks().forEach(function (t) { t.stop(); }); stream = null; cancelAnimationFrame(raf); if ($('rc-cam')) $('rc-cam').hidden = true; }
  $('rc-stop').addEventListener('click', stopCam);
  $('rc-go').addEventListener('click', function () {
    if (!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia) { $('rc-msg').textContent = 'This browser cannot use the camera.'; return; }
    navigator.mediaDevices.getUserMedia({ video: { facingMode: 'environment', width: { ideal: 1280 } }, audio: false }).then(function (s) {
      stream = s; var v = $('rc-v'); v.srcObject = s; v.play(); $('rc-cam').hidden = false; $('rc-msg').textContent = '';
      var cv = document.createElement('canvas'), g = cv.getContext('2d', { willReadFrequently: true }), last = 0;
      var scan = function (t) {
        raf = requestAnimationFrame(scan);
        if (t - last < 90 || v.readyState < 2) return; last = t;
        var w = Math.min(960, v.videoWidth), h = Math.round(v.videoHeight * w / v.videoWidth); if (!w) return;
        cv.width = w; cv.height = h; g.drawImage(v, 0, 0, w, h);
        var code = jsQR(g.getImageData(0, 0, w, h).data, w, h, { inversionAttempts: 'dontInvert' });
        if (code && code.binaryData && code.binaryData.length > 9 && code.binaryData[0] === 84 && code.binaryData[1] === 73) take(code.binaryData);
      };
      raf = requestAnimationFrame(scan);
    }).catch(function () { $('rc-msg').textContent = 'The camera was not allowed. Allow it in the browser settings and try again.'; });
  });
  function take(d) {
    var flag = d[2], id = (d[3] << 8) | d[4], i = (d[5] << 8) | d[6], n = (d[7] << 8) | d[8];
    if (!got || got.id !== id) { got = { id: id, n: n, f: flag, parts: new Array(n), have: 0 }; $('rc-grid').innerHTML = new Array(n + 1).join('<i></i>'); }
    if (i >= n || got.parts[i]) return;
    got.parts[i] = new Uint8Array(d.slice(9)); got.have++;
    var cell = $('rc-grid').children[i]; if (cell) cell.className = 'on';
    $('rc-n').textContent = got.have + ' of ' + n + ' codes read';
    if (navigator.vibrate) navigator.vibrate(8);
    if (got.have === n) finish();
  }
  function finish() {
    stopCam();
    var len = got.parts.reduce(function (a, p) { return a + p.length; }, 0), all8 = new Uint8Array(len), o = 0;
    got.parts.forEach(function (p) { all8.set(p, o); o += p.length; });
    var dec = got.f && window.DecompressionStream ? new Response(new Blob([all8]).stream().pipeThrough(new DecompressionStream('deflate-raw'))).arrayBuffer().then(function (a) { return new Uint8Array(a); }) : Promise.resolve(all8);
    dec.then(function (b) {
      var obj = JSON.parse(new TextDecoder().decode(b)); obj.k = (obj.u || obj.t) + '|' + (obj.s || ''); obj.at = Date.now();
      return put(obj).then(function () { $('rc-msg').textContent = 'Received: ' + obj.t + '. It is kept on this device.'; tab('kept'); read(obj); });
    }).catch(function () { $('rc-msg').textContent = 'The text could not be put back together. Try again.'; got = null; });
  }
  if (location.hash === '#receive') tab('get');
  if (location.hash === '#kept') tab('kept');
})();

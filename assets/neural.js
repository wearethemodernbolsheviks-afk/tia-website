/* Natural voice for read-aloud: the Kokoro speech model (82M parameters, Apache 2.0) running in the browser.
   Off by default. Turning it on downloads the model (about 90 MB, once, then cached by the browser) from Hugging Face;
   after that every word is spoken on this device. Any failure falls back to the device's own voices. */
(function () {
  'use strict';
  var KEY = 'tia-neural-v1';
  var LIBS = ['https://cdn.jsdelivr.net/npm/kokoro-js@1.2.1/+esm', 'https://cdn.jsdelivr.net/npm/kokoro-js@1.2.0/+esm', 'https://cdn.jsdelivr.net/npm/kokoro-js@1.2.0/dist/kokoro.web.js'];
  var MODEL = 'onnx-community/Kokoro-82M-v1.0-ONNX';
  var VOICES = [['af_heart', 'Heart · American'], ['af_bella', 'Bella · American'], ['am_michael', 'Michael · American'], ['bf_emma', 'Emma · British'], ['bm_george', 'George · British']];
  var pref = { on: false, voice: 'af_heart' };
  try { var s = JSON.parse(localStorage.getItem(KEY) || '{}'); if (s.voice) pref.voice = s.voice; pref.on = !!s.on; } catch (e) {}
  function save() { try { localStorage.setItem(KEY, JSON.stringify(pref)); } catch (e) {} }

  var tts = null, ready = null, failed = false, ctx = null, src = null, cache = {}, order = [], status = null, box = null, endFn = null;
  function setStatus(t) { if (status) status.textContent = t || ''; }
  function importFirst(i) {
    if (i >= LIBS.length) return Promise.reject(new Error('Could not load the speech library'));
    return import(LIBS[i]).catch(function () { return importFirst(i + 1); });
  }
  function load() {
    if (ready) return ready;
    var webgpu = !!navigator.gpu;
    setStatus('Loading the natural voice…');
    ready = importFirst(0).then(function (m) {
      var K = m.KokoroTTS || (m.default && m.default.KokoroTTS);
      if (!K) throw new Error('No KokoroTTS in the library');
      var seen = {};
      var opts = { dtype: webgpu ? 'fp32' : 'q8', device: webgpu ? 'webgpu' : 'wasm', progress_callback: function (p) {
        if (p && p.status === 'progress' && p.total) { seen[p.file] = [p.loaded, p.total]; var a = 0, b = 0; for (var f in seen) { a += seen[f][0]; b += seen[f][1]; } setStatus('Downloading the voice… ' + Math.round(a / b * 100) + '% of ' + Math.round(b / 1048576) + ' MB'); }
      } };
      return K.from_pretrained(MODEL, opts).catch(function (e) {
        if (!webgpu) throw e;
        opts.dtype = 'q8'; opts.device = 'wasm'; return K.from_pretrained(MODEL, opts);
      });
    }).then(function (t) { tts = t; setStatus('Natural voice ready. It runs on this device.'); return t; })
      .catch(function (e) { failed = true; ready = null; pref.on = false; save(); sync(); setStatus('The natural voice could not load here (' + (e && e.message || 'error') + '). Using the device voice.'); throw e; });
    return ready;
  }
  function audioCtx() {
    if (!ctx) { var A = window.AudioContext || window.webkitAudioContext; if (!A) throw new Error('No Web Audio'); ctx = new A(); }
    if (ctx.state === 'suspended') ctx.resume();
    return ctx;
  }
  function gen(text, rate) {
    var k = pref.voice + '|' + rate + '|' + text;
    if (!cache[k]) {
      cache[k] = load().then(function (t) { return t.generate(text, { voice: pref.voice, speed: rate }); });
      cache[k].catch(function () { delete cache[k]; });
      order.push(k); if (order.length > 6) delete cache[order.shift()];
    }
    return cache[k];
  }
  function cancel() {
    if (src) { try { src.onended = null; src.stop(); } catch (e) {} src = null; }
    if (endFn) { var f = endFn; endFn = null; f(true); }
  }
  // speak one sentence; resolves when it has finished playing, rejects {cancelled:true} if cut off
  function speak(text, o) {
    o = o || {};
    cancel();
    var rate = Math.max(0.5, Math.min(2, o.rate || 1));
    try { audioCtx(); } catch (e) { return Promise.reject(e); }
    var mine = {};
    var p = new Promise(function (res, rej) {
      endFn = function (cut) { if (cut) rej({ cancelled: true }); };
      mine.end = endFn;
      gen(text, rate).then(function (a) {
        if (endFn !== mine.end) return;
        if (o.next) gen(o.next, rate);
        var data = a.audio || a.data, sr = a.sampling_rate || a.sampleRate || 24000;
        var c = audioCtx(), buf = c.createBuffer(1, data.length, sr);
        buf.copyToChannel(data instanceof Float32Array ? data : Float32Array.from(data), 0);
        src = c.createBufferSource(); src.buffer = buf; src.connect(c.destination);
        src.onended = function () { src = null; endFn = null; res(); };
        src.start();
      }).catch(function (e) { if (endFn === mine.end) { endFn = null; rej(e); } });
    });
    return p;
  }

  // the switch, inside the reader's voice menu
  function sync() {
    if (!box) return;
    box.querySelector('#rd-nn').checked = pref.on;
    box.querySelector('#rd-nv').disabled = !pref.on;
    box.querySelector('#rd-nv').value = pref.voice;
    var dev = document.getElementById('rd-voice'); if (dev) dev.disabled = pref.on;
  }
  function ui() {
    var vp = document.getElementById('rd-vpop'); if (!vp) return;
    box = document.createElement('span'); box.className = 'rd-nn';
    box.innerHTML = '<label class="rd-auto"><input type="checkbox" id="rd-nn"> Natural AI voice <small>English only. Downloads about 90 MB once, from Hugging Face, then runs on this device.</small></label>' +
      '<label for="rd-nv" class="vh-nn">Natural voice</label><select id="rd-nv">' + VOICES.map(function (v) { return '<option value="' + v[0] + '">' + v[1] + '</option>'; }).join('') + '</select><small id="rd-ns" aria-live="polite"></small>';
    vp.insertBefore(box, vp.querySelector('.rd-auto'));
    status = box.querySelector('#rd-ns');
    box.querySelector('#rd-nn').addEventListener('change', function (e) {
      pref.on = e.target.checked; failed = false; save(); sync();
      if (pref.on) { try { audioCtx(); } catch (x) {} load().catch(function () {}); } else setStatus('');
      if (api.onchange) api.onchange();
    });
    box.querySelector('#rd-nv').addEventListener('change', function (e) { pref.voice = e.target.value; save(); if (api.onchange) api.onchange(); });
    sync();
    if (pref.on) setStatus('Natural voice on. It loads when you press play.');
  }
  var api = {
    active: function () { return pref.on && !failed && typeof import_ok !== 'undefined'; },
    speak: speak, cancel: cancel, load: load, onchange: null,
    fail: function (msg) { failed = true; pref.on = false; save(); sync(); setStatus(msg || 'The natural voice failed. Using the device voice.'); }
  };
  // dynamic import() needs a modern browser; check without running it
  var import_ok; try { new Function('return import("data:text/javascript,")'); import_ok = true; } catch (e) { import_ok = undefined; }
  window.TIANeural = api;
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', ui); else ui();
})();

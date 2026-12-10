/* The archive librarian. A question is answered in three steps, all in the reader's own browser:
   1. find: the archive's word index (librarian/data, built by tools/build_librarian.py) ranks every passage with BM25;
      the best are re-ranked for the question's phrases and kept to two per work;
   2. read: those passages, numbered, go to a language model with the instruction to answer only from them and to cite them;
   3. show: the answer streams in, every [n] a link to the paragraph it came from, and the passages are listed under it.
   The model is one of three: Qwen3 running on this device's graphics chip through WebLLM (downloaded once from the
   model host and kept by the browser), a model already running on this computer (Ollama, LM Studio, llamafile:
   anything that speaks the OpenAI chat API), or none, in which case the passages alone are shown.
   Nothing typed here is sent anywhere except to the model the reader chose. */
(function () {
  'use strict';
  var root = document.querySelector('[data-librarian]'); if (!root) return;
  var D = '/librarian/data/';
  var WEBLLM = 'https://cdn.jsdelivr.net/npm/@mlc-ai/web-llm@0.2.85/+esm';
  var $ = function (s) { return root.querySelector(s); };
  var esc = function (s) { return String(s).replace(/[&<>"']/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]; }); };

  // ---------------------------------------------------------------- the index
  var meta = null, works = null, stop = null, shardCache = {}, groupCache = {};
  function gunzipJSON(url) {
    return fetch(url).then(function (r) { if (!r.ok) throw new Error(r.status + ' ' + url); return r.arrayBuffer(); }).then(function (buf) {
      var b = new Uint8Array(buf);
      if (b[0] !== 0x1f || b[1] !== 0x8b) return JSON.parse(new TextDecoder().decode(b));   // the host already unpacked it
      var s = new Blob([b]).stream().pipeThrough(new DecompressionStream('gzip'));
      return new Response(s).text().then(JSON.parse);
    });
  }
  function ready() {
    if (meta) return Promise.resolve();
    return Promise.all([fetch(D + 'meta.json').then(function (r) { return r.json(); }), fetch(D + 'works.json').then(function (r) { return r.json(); })])
      .then(function (x) { meta = x[0]; works = x[1]; stop = new Set(meta.stop); });
  }
  var WORD = /[\p{L}]+(?:['’][\p{L}]+)?/gu;
  function words(t) { return (t.toLowerCase().match(WORD) || []).map(function (w) { return w.replace(/’/g, "'"); }); }
  function fnv(s) {   // 32-bit FNV-1a over UTF-8, as the builder computes it
    var b = new TextEncoder().encode(s), h = 0x811c9dc5;
    for (var i = 0; i < b.length; i++) { h ^= b[i]; h = Math.imul(h, 0x01000193) >>> 0; }
    return h >>> 0;
  }
  function shard(n) {
    var k = String(n).padStart(4, '0');
    return shardCache[k] || (shardCache[k] = gunzipJSON(D + 'i/' + k + '.gz'));
  }
  function group(n) {
    var k = String(n).padStart(3, '0');
    return groupCache[k] || (groupCache[k] = gunzipJSON(D + 'c/' + k + '.gz'));
  }
  function passage(ci) { return group(Math.floor(ci / meta.group)).then(function (g) { return g[ci % meta.group]; }); }
  function variants(t) {   // the index is not stemmed: look for the plain plural and singular too
    var v = [t];
    if (t.length > 3) { if (/s$/.test(t) && !/ss$/.test(t)) v.push(t.slice(0, -1)); else v.push(t + 's'); }
    if (/ies$/.test(t)) v.push(t.slice(0, -3) + 'y'); else if (/y$/.test(t) && t.length > 3) v.push(t.slice(0, -1) + 'ies');
    return v;
  }
  function search(q, k) {
    return ready().then(function () {
      var terms = Array.from(new Set(words(q).filter(function (w) { return w.length > 1 && !stop.has(w); })));
      if (!terms.length) return [];
      var look = [];
      terms.forEach(function (t) { variants(t).forEach(function (v, i) { look.push({ t: t, v: v, w: i ? 0.6 : 1 }); }); });
      return Promise.all(look.map(function (l) { return shard(fnv(l.v) % meta.shards).then(function (s) { l.p = s[l.v]; }); })).then(function () {
        var sc = new Map(), hits = new Map(), N = meta.n, avg = meta.avg, lens = meta.lens;
        look.forEach(function (l) {
          var p = l.p; if (!p) return;
          var df = p[0], idf = Math.log(1 + (N - df + 0.5) / (df + 0.5));
          for (var i = 1; i < p.length; i += 2) {
            var ci = p[i], tf = p[i + 1];
            sc.set(ci, (sc.get(ci) || 0) + l.w * idf * tf * 2.2 / (tf + 1.2 * (0.25 + 0.75 * lens[ci] / avg)));
            var h = hits.get(ci) || new Set(); h.add(l.t); hits.set(ci, h);
          }
        });
        // a passage with more of the question's words beats one that repeats a single word
        sc.forEach(function (v, ci) { sc.set(ci, v * (0.55 + 0.45 * hits.get(ci).size / terms.length)); });
        var top = Array.from(sc.keys()).sort(function (a, b) { return sc.get(b) - sc.get(a); }).slice(0, 18);
        return Promise.all(top.map(passage)).then(function (ps) {
          var phr = [];   // the question's word pairs, to reward passages that use its phrases
          var qw = words(q); for (var i = 0; i + 1 < qw.length; i++) if (!(stop.has(qw[i]) && stop.has(qw[i + 1]))) phr.push(qw[i] + ' ' + qw[i + 1]);
          var res = ps.map(function (p, i) {
            var low = ' ' + words(p[3]).join(' ') + ' ', bonus = 0;
            phr.forEach(function (f) { if (low.indexOf(' ' + f + ' ') >= 0) bonus += 1.5; });
            return { ci: top[i], s: sc.get(top[i]) + bonus, w: works[p[0]], a: p[1], h: p[2], t: p[3] };
          }).sort(function (a, b) { return b.s - a.s; });
          var per = {}, out = [];
          res.forEach(function (r) { per[r.w.id] = (per[r.w.id] || 0) + 1; if (per[r.w.id] <= 2 && out.length < k) out.push(r); });
          return out;
        });
      });
    });
  }

  // ---------------------------------------------------------------- the models
  var QWEN = [
    { id: 'Qwen3-0.6B-q4f16_1-MLC', name: 'Qwen3 0.6B', size: 'about 0.4 GB', note: 'Phones and older laptops. Quick, but loose with detail.' },
    { id: 'Qwen3-1.7B-q4f16_1-MLC', name: 'Qwen3 1.7B', size: 'about 1 GB', note: 'Most laptops. The best balance for short answers.', def: true },
    { id: 'Qwen3-4B-q4f16_1-MLC', name: 'Qwen3 4B', size: 'about 2.3 GB', note: 'Laptops with a decent graphics chip. Noticeably better reading.' },
    { id: 'Qwen3-8B-q4f16_1-MLC', name: 'Qwen3 8B', size: 'about 4.7 GB', note: 'Desktops and gaming laptops. The strongest that runs in a browser.' }
  ];
  var hasGPU = !!navigator.gpu;
  var engine = null, engineId = null, webllm = null, busy = false;
  var mode = function () { var r = root.querySelector('input[name="lb-mode"]:checked'); return r ? r.value : 'search'; };

  function status(t, cls) { var s = $('[data-status]'); s.textContent = t; s.className = 'lb-status' + (cls ? ' ' + cls : ''); }

  function loadQwen(id) {
    if (engine && engineId === id) return Promise.resolve(engine);
    if (!hasGPU) return Promise.reject(new Error('This browser has no WebGPU. Use Chrome or Edge on a computer, or choose “a model on this computer”.'));
    status('Fetching the engine…');
    return (webllm ? Promise.resolve(webllm) : import(WEBLLM).then(function (m) { webllm = m; return m; })).then(function (m) {
      var list = m.prebuiltAppConfig.model_list.map(function (x) { return x.model_id; });
      if (list.indexOf(id) < 0) {   // a newer build may have renamed it: take the nearest Qwen3 of the same size
        var size = id.split('-')[1], alt = list.filter(function (x) { return x.indexOf('Qwen3-' + size) === 0; })[0];
        if (!alt) throw new Error(id + ' is not in this version of the engine.');
        id = alt;
      }
      var go = function () {
        return m.CreateMLCEngine(id, { initProgressCallback: function (p) {
          var pc = Math.round((p.progress || 0) * 100);
          status((pc < 100 ? 'Loading ' + id.split('-q')[0].replace('-', ' ') + ': ' + pc + '%' : 'Starting the model…') + (p.text && /cache/i.test(p.text) ? ' (from this browser’s store)' : ''));
          var bar = $('[data-bar]'); if (bar) bar.style.width = pc + '%';
        } });
      };
      return (engine ? engine.unload() : Promise.resolve()).then(go).then(function (e) { engine = e; engineId = id; status('Ready: ' + id.split('-q')[0].replace('-', ' ') + ', running on this device.', 'ok'); return e; });
    });
  }

  var SYS = 'You are the librarian of the Technical Invariance Authority, an archive of Marx, Engels, Lenin and the communist left. ' +
    'Answer the question using only the numbered passages from the archive given below. After each claim, cite the passage it comes from like [1] or [2][4]. ' +
    'Quote only words that appear in a passage, exactly, in quotation marks. Never invent a quotation, a date or a title. ' +
    'If the passages do not answer the question, say plainly that the passages found do not answer it and suggest a better search. ' +
    'Do not add facts from outside the passages. Say which writer holds which view. Answer in the language of the question, in four to eight sentences.';

  function prompt(q, ps) {
    var ctx = ps.map(function (p, i) {
      var t = p.t.split(/\s+/).slice(0, 230).join(' ');
      return '[' + (i + 1) + '] ' + p.w.author + ', ' + p.w.title + (p.w.year ? ' (' + p.w.year + ')' : '') + (p.h ? ', ' + p.h : '') + ':\n' + t;
    }).join('\n\n');
    return [{ role: 'system', content: SYS }, { role: 'user', content: 'Passages:\n\n' + ctx + '\n\nQuestion: ' + q + ' /no_think' }];
  }

  // stream from whichever model was chosen; onText gets the whole answer so far
  function ask(msgs, onText) {
    var m = mode();
    if (m === 'qwen') {
      var id = (root.querySelector('input[name="lb-qwen"]:checked') || {}).value;
      return loadQwen(id).then(function (e) {
        status('Reading the passages…');
        return e.chat.completions.create({ messages: msgs, stream: true, temperature: 0.3, max_tokens: 700, extra_body: { enable_thinking: false } }).then(function (it) {
          var out = '', iter = it[Symbol.asyncIterator]();
          var step = function () { return iter.next().then(function (r) { if (r.done) return out; var d = r.value.choices[0] && r.value.choices[0].delta.content; if (d) { out += d; onText(out); } return step(); }); };
          return step();
        });
      });
    }
    if (m === 'local') {
      var base = ($('[data-base]').value || 'http://localhost:11434').replace(/\/+$/, '').replace(/\/v1$/, '');
      var model = $('[data-model]').value || 'qwen3:8b';
      status('Asking ' + model + ' on this computer…');
      return fetch(base + '/v1/chat/completions', { method: 'POST', headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ model: model, messages: msgs, stream: true, temperature: 0.3, max_tokens: 900 }) }).then(function (r) {
        if (!r.ok) throw new Error('The model answered ' + r.status + '. Check the model name.');
        var rd = r.body.getReader(), dec = new TextDecoder(), buf = '', out = '';
        var pump = function () {
          return rd.read().then(function (x) {
            if (x.done) return out;
            buf += dec.decode(x.value, { stream: true });
            var lines = buf.split('\n'); buf = lines.pop();
            lines.forEach(function (l) {
              l = l.trim(); if (!l.startsWith('data:')) return; var d = l.slice(5).trim(); if (d === '[DONE]') return;
              try { var j = JSON.parse(d), c = j.choices && j.choices[0] && j.choices[0].delta && j.choices[0].delta.content; if (c) { out += c; onText(out); } } catch (e) {}
            });
            return pump();
          });
        };
        return pump();
      }, function () {
        throw new Error('Could not reach a model at ' + base + '. Is it running, and does it allow this site? (See “Using a model on this computer”.)');
      });
    }
    return Promise.resolve(null);
  }

  // ---------------------------------------------------------------- the page
  function cleanAnswer(t) { return t.replace(/<think>[\s\S]*?(<\/think>|$)/g, '').replace(/^\s+/, ''); }
  function render(t, ps) {
    var h = esc(cleanAnswer(t)).replace(/\*\*(.+?)\*\*/g, '<b>$1</b>');
    h = h.replace(/\[(\d+)\]/g, function (m, n) {
      var p = ps[n - 1]; if (!p) return m;
      return '<a class="lb-cite" href="' + esc(p.w.path) + '#' + esc(p.a) + '" title="' + esc(p.w.author + ', ' + p.w.title) + '">' + n + '</a>';
    });
    return h.split(/\n{2,}/).map(function (para) { return '<p>' + para.replace(/\n/g, '<br>') + '</p>'; }).join('');
  }
  function name(a) { return /^[A-Z .'-]+$/.test(a) ? a.toLowerCase().replace(/(^|[\s.'-])([a-z])/g, function (m, s, c) { return s + c.toUpperCase(); }) : a; }
  function sources(ps, q) {
    var qw = new Set(words(q).filter(function (w) { return !stop.has(w) && w.length > 2; }));
    return ps.map(function (p, i) {
      var t = esc(p.t.split(/\s+/).slice(0, 90).join(' ') + (p.t.split(/\s+/).length > 90 ? ' …' : ''));
      t = t.replace(/[\p{L}']+/gu, function (w) { return qw.has(w.toLowerCase()) ? '<mark>' + w + '</mark>' : w; });
      return '<li id="lb-s' + (i + 1) + '"><a href="' + esc(p.w.path) + '#' + esc(p.a) + '"><span class="lb-n">' + (i + 1) + '</span>' +
        '<span class="lb-src"><b>' + esc(name(p.w.author)) + '</b> · ' + esc(p.w.title) + (p.w.year ? ' · ' + esc(p.w.year) : '') + (p.h ? '<small>' + esc(p.h) + '</small>' : '') + '</span>' +
        '<span class="lb-x">' + t + '</span></a></li>';
    }).join('');
  }

  function run(e) {
    if (e) e.preventDefault();
    var q = $('[data-q]').value.trim(); if (!q || busy) return;
    busy = true; root.classList.add('lb-busy');
    var ans = $('[data-answer]'), src = $('[data-sources]');
    ans.innerHTML = ''; src.innerHTML = ''; $('[data-out]').hidden = false;
    status('Searching ' + (meta ? meta.n.toLocaleString() : '') + ' passages…');
    search(q, mode() === 'search' ? 10 : 6).then(function (ps) {
      if (!ps.length) { status('Nothing in the archive matches those words. Try other words, or a writer’s name.', 'warn'); return; }
      src.innerHTML = sources(ps, q);
      $('[data-srch]').textContent = mode() === 'search' ? 'Passages' : 'The passages the answer may use';
      if (mode() === 'search') { status(ps.length + ' passages, best first.', 'ok'); ans.hidden = true; return; }
      ans.hidden = false; ans.innerHTML = '<p class="lb-wait">…</p>';
      return ask(prompt(q, ps), function (t) { ans.innerHTML = render(t, ps); }).then(function (t) {
        if (t != null) { ans.innerHTML = render(t, ps) + '<p class="lb-check">Check what matters against the passages: a model can misread them.</p>'; status('Done.', 'ok'); }
      });
    }).catch(function (err) { status(err.message || String(err), 'warn'); }).then(function () { busy = false; root.classList.remove('lb-busy'); });
  }

  // build the model picker
  var pick = $('[data-qwen]');
  pick.innerHTML = QWEN.map(function (m) {
    return '<label class="lb-mdl"><input type="radio" name="lb-qwen" value="' + m.id + '"' + (m.def ? ' checked' : '') + '><span><b>' + m.name + '</b><i>' + m.size + '</i><small>' + m.note + '</small></span></label>';
  }).join('');
  function noGPU() {
    hasGPU = false;
    var w = $('[data-nogpu]'); if (w) w.hidden = false;
    var r = root.querySelector('input[name="lb-mode"][value="qwen"]'); if (r) { r.disabled = true; if (r.checked) { var s = root.querySelector('input[name="lb-mode"][value="search"]'); if (s) s.checked = true; } }
    sync();
  }
  // a browser can have navigator.gpu and still no usable adapter (headless, blocklisted drivers): ask for one
  if (!hasGPU) setTimeout(noGPU, 0);
  else navigator.gpu.requestAdapter().then(function (a) { if (!a) noGPU(); }, noGPU);
  try { var saved = JSON.parse(localStorage.getItem('tia-librarian') || '{}');
    if (saved.base) $('[data-base]').value = saved.base; if (saved.model) $('[data-model]').value = saved.model;
    if (saved.mode) { var el = root.querySelector('input[name="lb-mode"][value="' + saved.mode + '"]'); if (el && !el.disabled) el.checked = true; }
    if (saved.qwen) { var q2 = root.querySelector('input[name="lb-qwen"][value="' + saved.qwen + '"]'); if (q2) q2.checked = true; }
  } catch (e) {}
  function sync() {
    root.setAttribute('data-mode', mode());
    try { localStorage.setItem('tia-librarian', JSON.stringify({ mode: mode(), base: $('[data-base]').value, model: $('[data-model]').value, qwen: (root.querySelector('input[name="lb-qwen"]:checked') || {}).value })); } catch (e) {}
    $('[data-go]').textContent = mode() === 'search' ? 'Search' : 'Ask';
  }
  root.addEventListener('change', sync); sync();
  $('[data-form]').addEventListener('submit', run);
  root.querySelectorAll('[data-try]').forEach(function (b) { b.addEventListener('click', function () { $('[data-q]').value = b.textContent; run(); }); });
  var forget = $('[data-forget]');
  if (forget) forget.addEventListener('click', function () {
    var id = (root.querySelector('input[name="lb-qwen"]:checked') || {}).value;
    (webllm ? Promise.resolve(webllm) : import(WEBLLM).then(function (m) { webllm = m; return m; })).then(function (m) { return m.deleteModelAllInfoInCache(id); })
      .then(function () { status('Removed ' + id.split('-q')[0].replace('-', ' ') + ' from this browser.', 'ok'); if (engineId === id) { engine = null; engineId = null; } })
      .catch(function (e) { status(e.message || String(e), 'warn'); });
  });
  root.querySelectorAll('[data-origin]').forEach(function (o) { o.textContent = location.origin; });
  var p = new URLSearchParams(location.search).get('q'); if (p) { $('[data-q]').value = p; run(); }
  ready().then(function () { var c = $('[data-count]'); if (c) c.textContent = meta.n.toLocaleString() + ' passages from ' + works.length + ' works'; }).catch(function () {});
})();

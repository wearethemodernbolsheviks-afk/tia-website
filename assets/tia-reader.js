/* TIA reader: the progression timeline of a text, read-aloud tied to it, bookmarks, search inside the text,
   reading colours and size, paragraph links, and the progress that "Continue reading" picks up.
   Read-aloud uses the browser's own speech engine (Web Speech API). Everything is kept on this device. */
(function () {
  'use strict';
  var article = document.querySelector('article.text[data-id]');
  var panel = document.getElementById('rd-panel');
  if (!article || !panel) return;
  var meta = {};
  try { meta = JSON.parse(document.getElementById('rd-meta').textContent); } catch (e) { /* no metadata */ }
  var ID = article.getAttribute('data-id');
  var WPM = 160;
  var PAL = ['#FF2A2A', '#FF6B3D', '#F2C14E', '#FF4FA3', '#B48CFF', '#34CFB0', '#4DA3FF'];
  var IVORY = '#F2ECE4';
  var root = document.documentElement;
  var reduce = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;
  var store = {
    get: function (k, d) { try { var v = localStorage.getItem(k); return v ? JSON.parse(v) : d; } catch (e) { return d; } },
    set: function (k, v) { try { localStorage.setItem(k, JSON.stringify(v)); } catch (e) { /* private mode */ } },
    raw: function (k) { try { return localStorage.getItem(k); } catch (e) { return null; } },
    put: function (k, v) { try { localStorage.setItem(k, v); } catch (e) { /* private mode */ } }
  };
  function $(s, r) { return (r || document).querySelector(s); }
  function $$(s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); }
  function el(tag, cls, html) { var e = document.createElement(tag); if (cls) e.className = cls; if (html != null) e.innerHTML = html; return e; }
  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  function clamp(x, a, b) { return Math.max(a, Math.min(b, x)); }
  function fold(s) {
    var out = '';
    for (var i = 0; i < s.length; i++) {
      var c = s[i], code = c.charCodeAt(0);
      if (code >= 0xD800 && code <= 0xDFFF) { out += c; continue; }
      if (c === '’' || c === '‘') { out += "'"; continue; }
      if (c === '“' || c === '”' || c === '»' || c === '«') { out += '"'; continue; }
      if (code > 127) { var b = c.normalize('NFD')[0].toLowerCase(); out += b.length === 1 ? b : c; } else out += c.toLowerCase();
    }
    return out;
  }
  var ICON = {
    pch: 'M5 4h2.5v16H5zM20 4v16L9 12z', prev: 'M18 5v14L8 12zM6 5h2v14H6z', play: 'M7 4v16l13-8z',
    pause: 'M6 4h4.5v16H6zM13.5 4H18v16h-4.5z', next: 'M6 5v14l10-7zM16 5h2v14h-2z', nch: 'M4 4v16l11-8zM16.5 4H19v16h-2.5z'
  };
  function svg(d) { return '<svg aria-hidden="true" viewBox="0 0 24 24"><path d="' + d + '"/></svg>'; }

  /* ------------------------------------------------------------ preferences */
  var pref = Object.assign({ rate: 1, voice: {} }, store.get('tia-tts-v1', {}));
  var SIZES = [16, 17, 18, 19, 21, 23, 25, 28];
  function sizeNow() { var z = parseInt(store.raw('tia-size'), 10); return SIZES.indexOf(z) >= 0 ? z : 21; }

  /* ------------------------------------------------------------ the text as blocks */
  var blocks = Array.prototype.filter.call(article.children, function (b) { return /^p\d+$/.test(b.id || ''); });
  if (!blocks.length) return;
  var words = blocks.map(function (b) { var t = b.textContent.trim(); return t ? t.split(/\s+/).length : 0; });
  var start = [], tot = 0;
  words.forEach(function (n) { start.push(tot); tot += n; });
  if (!tot) return;
  var byId = {};
  blocks.forEach(function (b, i) { byId[b.id] = i; });
  function pctOf(i, f) { return (start[i] + (f || 0) * words[i]) / tot * 100; }
  function blockAt(p) {
    var w = p / 100 * tot, lo = 0, hi = blocks.length - 1;
    while (lo < hi) { var mid = (lo + hi + 1) >> 1; if (start[mid] <= w) lo = mid; else hi = mid - 1; }
    return lo;
  }
  var rateV = function () { return pref.rate || 1; };
  function clock(w) {
    var s = Math.round(w / WPM * 60 / rateV()), h = Math.floor(s / 3600), m = Math.floor(s % 3600 / 60);
    return (h ? h + ':' + String(m).padStart(2, '0') : m) + ':' + String(s % 60).padStart(2, '0');
  }

  /* chapters (h2), sections (h3), notes, passages */
  var chapters = [];
  var heads = [];
  blocks.forEach(function (b, i) { if (b.tagName === 'H2') heads.push(i); });
  function clean(t) { return t.replace(/\s*\[\d{1,3}\]/g, '').replace(/\s+/g, ' ').trim(); }
  function headText(b) {
    var c = b.cloneNode(true);
    Array.prototype.forEach.call(c.querySelectorAll('br'), function (br) { br.parentNode.replaceChild(document.createTextNode(' · '), br); });
    Array.prototype.forEach.call(c.querySelectorAll('sup, .pl'), function (x) { x.parentNode.removeChild(x); });
    return clean(c.textContent);
  }
  if (!heads.length || pctOf(heads[0]) > 0.6) chapters.push({ i: 0, title: heads.length ? 'Opening' : (meta.title || 'The text'), num: '·', c: IVORY });
  heads.forEach(function (i, k) {
    var t = headText(blocks[i]);
    var m = t.match(/^(?:(?:chapter|part|book|lecture|letter|section|kapitel|teil)\s+)?([IVXLC]+|\d{1,3})\b[.:]?/i);
    chapters.push({ i: i, title: t, num: m ? m[1].toUpperCase() : String(k + 1), c: PAL[k % PAL.length] });
  });
  chapters.forEach(function (c, k) {
    c.end = k + 1 < chapters.length ? chapters[k + 1].i : blocks.length;
    c.l = pctOf(c.i);
    c.w = (c.end < blocks.length ? pctOf(c.end) : 100) - c.l;
    if (blocks[c.i].tagName === 'H2') blocks[c.i].style.setProperty('--hc', c.c);
  });
  function chapterOf(i) { var k = 0; for (var j = 0; j < chapters.length; j++) if (chapters[j].i <= i) k = j; return k; }
  var sections = [];
  blocks.forEach(function (b, i) { if (b.tagName === 'H3') { var k = chapterOf(i); var own = headText(b).match(/^([A-Z]|\d{1,2})[.:]\s/); var n = own ? own[1] : String(sections.filter(function (s) { return s.k === k; }).length + 1); sections.push({ i: i, k: k, n: n }); b.style.setProperty('--hc', chapters[k].c); } });
  var notes = [];
  blocks.forEach(function (b, i) { if (b.classList.contains('fn')) notes.push(i); });
  var passages = (meta.passages || []).map(function (p) { return { i: byId[p[0]], label: p[1] }; }).filter(function (p) { return p.i != null; });

  // contents: colours and times
  var tocLinks = $$('.toc a[href^="#p"]').map(function (a) { return { a: a, i: byId[a.getAttribute('href').slice(1)] }; }).filter(function (x) { return x.i != null; }), tocOn = null;
  $$('.toc a[href^="#p"], .toc-m a[href^="#p"]').forEach(function (a) {
    var i = byId[a.getAttribute('href').slice(1)];
    if (i == null) return;
    a.style.setProperty('--c', chapters[chapterOf(i)].c);
    var t = a.querySelector('.t');
    if (t) t.textContent = clock(start[i]);
  });

  /* ------------------------------------------------------------ position and saving */
  var cur = 0, frac = 0, touched = false;
  var bms = (store.get('tia-bm-v1', {})[ID] || []).filter(function (id) { return byId[id] != null; });
  function P() { return pctOf(cur, frac); }
  var saveT = 0;
  function save() {
    if (!touched) return;
    clearTimeout(saveT);
    saveT = setTimeout(function () {
      var all = store.get('tia-prog-v1', {});
      var p = P() >= 99 ? 100 : Math.round(P() * 10) / 10;
      all[ID] = { p: blocks[cur].id, pct: p, t: Date.now(), title: meta.title, by: meta.by, url: meta.url, c: meta.c,
                  ch: chapters.slice(1).map(function (c) { return Math.round(c.l * 10) / 10; }).slice(0, 60), cht: chapters[chapterOf(cur)].title };
      var keys = Object.keys(all).sort(function (a, b) { return all[b].t - all[a].t; });
      keys.slice(24).forEach(function (k) { delete all[k]; });
      store.set('tia-prog-v1', all);
    }, 700);
  }

  /* ------------------------------------------------------------ build the panel */
  var tl = $('#rd-tl');
  tl.innerHTML = '<div class="rd-labels"></div><div class="rd-bar" role="slider" tabindex="0" aria-label="Position in the text" aria-valuemin="0" aria-valuemax="100"></div>' +
    '<div class="rd-notes" aria-hidden="true"></div><div class="rd-marks"></div><ul class="rd-mlist" aria-label="Known passages"></ul><div class="rd-scale" aria-hidden="true"></div>';
  var labelsBox = $('.rd-labels', tl), bar = $('.rd-bar', tl), notesBox = $('.rd-notes', tl), marksBox = $('.rd-marks', tl), mlist = $('.rd-mlist', tl), scale = $('.rd-scale', tl);
  if (!notes.length) notesBox.style.display = 'none';
  var segs = chapters.map(function (c) {
    var s = el('div', 'rd-seg');
    s.style.cssText = 'left: ' + c.l + '%; width: calc(' + c.w + '% - ' + (c.w > 0.4 ? 3 : 0) + 'px); --c: ' + c.c;
    var f = el('i'); s.appendChild(f); bar.appendChild(s);
    return f;
  });
  sections.forEach(function (s) {
    var x = pctOf(s.i);
    var t = el('span', 'rd-subt'); t.style.left = x + '%'; bar.appendChild(t);
    var n = el('span', 'rd-subn', String(s.n)); n.style.left = x + '%'; n.style.color = chapters[s.k].c; bar.appendChild(n);
  });
  var bmBox = el('div'); bar.appendChild(bmBox);
  var hitBox = el('div'); bar.appendChild(hitBox);
  var phL = el('span', 'rd-ph-l'), phD = el('span', 'rd-ph-d');
  bar.appendChild(phL); bar.appendChild(phD);
  if (notes.length) {
    var step = Math.max(1, Math.ceil(notes.length / 500));
    var nh = '';
    for (var q = 0; q < notes.length; q += step) nh += '<i style="left: ' + pctOf(notes[q]).toFixed(2) + '%"></i>';
    notesBox.innerHTML = nh;
  }
  mlist.innerHTML = passages.map(function (p) { return '<li><a href="#' + blocks[p.i].id + '" data-go="' + p.i + '">' + esc(p.label) + '</a></li>'; }).join('');
  if (!passages.length) mlist.remove();

  function layout() {
    var W = bar.clientWidth || 1;
    labelsBox.innerHTML = chapters.map(function (c) {
      var px = c.w / 100 * W;
      if (px < 26) return '';
      var txt = px >= 120 ? (c.num !== '·' && !/^[IVXLC\d]/.test(c.title) && !/^(chapter|part|book|lecture|section|kapitel|teil)\b/i.test(c.title) ? c.num + ' · ' : '') + c.title : (c.num === '·' ? '·' : c.num);
      return '<a href="#' + blocks[c.i].id + '" data-go="' + c.i + '" style="left: ' + c.l + '%; width: ' + c.w + '%; --c: ' + c.c + '" title="' + esc(c.title) + '">' + esc(txt) + '</a>';
    }).join('');
    // the known passages, in as many staggered rows as they need
    var rows = [], h = '';
    passages.slice().sort(function (a, b) { return a.i - b.i; }).forEach(function (p) {
      var x = pctOf(p.i) / 100 * W, lw = p.label.length * 7.7 + 22, l, anchor;
      if (x < lw / 2) { l = x; anchor = 'left: 0'; } else if (x > W - lw / 2) { l = x - lw; anchor = 'right: 0'; } else { l = x - lw / 2; anchor = 'left: 50%; transform: translateX(-50%)'; }
      var r = 0;
      while (r < rows.length && l < rows[r] + 14) r++;
      rows[r] = l + lw;
      h += '<a href="#' + blocks[p.i].id + '" data-go="' + p.i + '" style="left: ' + (x / W * 100).toFixed(3) + '%; height: ' + (30 + r * 28) + 'px"><span style="' + anchor + '">“' + esc(p.label) + '”</span></a>';
    });
    marksBox.innerHTML = h;
    marksBox.style.height = passages.length ? (rows.length * 28 + 34) + 'px' : '0';
    // a minutes scale at the current speed
    var mins = tot / WPM / rateV(), steps = [1, 2, 5, 10, 15, 20, 30, 60, 90, 120, 180, 300, 600, 900, 1200];
    var st = steps.filter(function (s) { return mins / s <= Math.max(3, Math.floor(W / 120)); })[0] || 1200;
    var sh = '';
    for (var m = 0; m <= mins; m += st) {
      var x = m / mins * 100, lab = m >= 60 ? Math.floor(m / 60) + ' h' + (m % 60 ? ' ' + m % 60 : '') : m + ' min';
      var tr = x < 4 ? '' : x > 92 ? 'transform: translateX(-100%)' : 'transform: translateX(-50%)';
      sh += '<i style="left: ' + x + '%"></i><span style="left: ' + x + '%; ' + tr + '">' + lab + '</span>';
    }
    scale.innerHTML = sh;
    drawMarks();
    draw();
  }
  function drawMarks() {
    bmBox.innerHTML = bms.map(function (id) { var i = byId[id]; return '<button type="button" class="rd-bm" data-go="' + i + '" style="left: ' + pctOf(i).toFixed(3) + '%" aria-label="Your bookmark, paragraph ' + (i + 1) + '" title="Your bookmark, ¶ ' + (i + 1) + '"></button>'; }).join('');
    hitBox.innerHTML = hits.map(function (i) { return '<i class="rd-hit" style="left: ' + pctOf(i).toFixed(3) + '%"></i>'; }).join('');
    blocks.forEach(function (b) { b.classList.remove('rd-bmk'); });
    bms.forEach(function (id) { blocks[byId[id]].classList.add('rd-bmk'); });
    var bb = $('#rd-mini [data-a="bm"]');
    if (bb) bb.setAttribute('aria-pressed', bms.indexOf(blocks[cur].id) >= 0 ? 'true' : 'false');
  }

  /* status line, fills, playhead, mini bar */
  var here = $('#rd-here'), pctBox = $('#rd-pct'), timeBox = $('#rd-time');
  var mini = $('#rd-mini'), miniBar = mini && $('.rd-mini-bar', mini), miniL = mini && $('.rd-mini-l', mini), miniP = mini && $('.rd-mini-p', mini), miniPh = null, miniFill = [];
  if (miniBar) {
    miniFill = chapters.map(function (c) {
      var s = el('div', 'rd-seg'); s.style.cssText = 'left: ' + c.l + '%; width: calc(' + c.w + '% - ' + (c.w > 0.6 ? 2 : 0) + 'px); --c: ' + c.c;
      var f = el('i'); s.appendChild(f); miniBar.appendChild(s); return f;
    });
    miniPh = el('span', 'rd-ph-d'); miniBar.appendChild(miniPh);
  }
  var drawQ = 0;
  function drawSoon() { if (!drawQ) drawQ = requestAnimationFrame(function () { drawQ = 0; draw(); }); }
  function draw() {
    var p = P(), k = chapterOf(cur), ch = chapters[k];
    chapters.forEach(function (c, j) {
      var f = clamp((p - c.l) / (c.w || 1) * 100, 0, 100) + '%';
      segs[j].style.width = f;
      if (miniFill[j]) miniFill[j].style.width = f;
    });
    phL.style.left = phD.style.left = p + '%';
    if (miniPh) miniPh.style.left = p + '%';
    here.textContent = Math.floor(p) + '% read';
    pctBox.textContent = '¶ ' + (cur + 1) + ' of ' + blocks.length;
    var on = null;
    tocLinks.forEach(function (x) { if (x.i <= cur) on = x.a; });
    if (on !== tocOn) { if (tocOn) tocOn.classList.remove('on'); if (on) { on.classList.add('on'); var sd = on.closest('.rd-side'); if (sd && sd.scrollHeight > sd.clientHeight) { var r = on.getBoundingClientRect(), s = sd.getBoundingClientRect(); if (r.top < s.top + 40 || r.bottom > s.bottom - 20) sd.scrollTop += r.top - s.top - s.height / 2; } } tocOn = on; }
    timeBox.innerHTML = clock(p / 100 * tot) + ' <span>/ ' + clock(tot) + '</span>';
    bar.setAttribute('aria-valuenow', String(Math.round(p)));
    bar.setAttribute('aria-valuetext', 'Paragraph ' + (cur + 1) + ' of ' + blocks.length + ', ' + ch.title + ', ' + Math.round(p) + ' per cent');
    if (miniL) miniL.textContent = ch.title;
    if (miniP) miniP.textContent = Math.floor(p) + '%';
    var bb = $('#rd-mini [data-a="bm"]');
    if (bb) bb.setAttribute('aria-pressed', bms.indexOf(blocks[cur].id) >= 0 ? 'true' : 'false');
  }

  /* ------------------------------------------------------------ moving about */
  var flashT = 0;
  function go(i, how) {
    i = clamp(i, 0, blocks.length - 1);
    touched = true;
    cur = i; frac = 0;
    var b = blocks[i];
    b.scrollIntoView({ block: how === 'center' ? 'center' : 'start', behavior: reduce ? 'auto' : 'smooth' });
    b.classList.remove('flash'); void b.offsetWidth; b.classList.add('flash');
    clearTimeout(flashT); flashT = setTimeout(function () { b.classList.remove('flash'); }, 3000);
    lockScroll();
    draw(); save();
    if (speaking) startAt(i);
  }
  var lockUntil = 0;
  function lockScroll() { lockUntil = Date.now() + 900; }
  function onScroll() {
    if (speaking || Date.now() < lockUntil) return;
    var line = innerHeight * 0.3, lo = 0, hi = blocks.length - 1;
    while (lo < hi) { var mid = (lo + hi) >> 1; if (blocks[mid].getBoundingClientRect().bottom < line) lo = mid + 1; else hi = mid; }
    var r = blocks[lo].getBoundingClientRect();
    var top0 = article.getBoundingClientRect().top;
    if (top0 > line) { cur = 0; frac = 0; } else { cur = lo; frac = clamp((line - r.top) / (r.height || 1), 0, 1); touched = true; }
    drawSoon(); save();
  }
  var scrollQ = 0;
  addEventListener('scroll', function () { if (!scrollQ) scrollQ = requestAnimationFrame(function () { scrollQ = 0; onScroll(); }); }, { passive: true });

  function pctFromX(x, box) { var r = box.getBoundingClientRect(); return clamp((x - r.left) / (r.width || 1) * 100, 0, 100); }
  function dragOn(box) {
    var down = false;
    box.addEventListener('pointerdown', function (e) {
      if (e.target.closest('[data-go]')) return;
      down = true; box.setPointerCapture && box.setPointerCapture(e.pointerId);
      cur = blockAt(pctFromX(e.clientX, box)); frac = 0; draw();
    });
    box.addEventListener('pointermove', function (e) { if (!down) return; cur = blockAt(pctFromX(e.clientX, box)); frac = 0; draw(); });
    box.addEventListener('pointerup', function (e) { if (!down) return; down = false; go(blockAt(pctFromX(e.clientX, box))); });
    box.addEventListener('pointercancel', function () { down = false; });
  }
  dragOn(bar);
  if (miniBar) dragOn(miniBar);
  bar.addEventListener('keydown', function (e) {
    var k = chapterOf(cur), n = null;
    if (e.key === 'ArrowRight' || e.key === 'ArrowUp') n = cur + 1;
    else if (e.key === 'ArrowLeft' || e.key === 'ArrowDown') n = cur - 1;
    else if (e.key === 'PageDown') n = k + 1 < chapters.length ? chapters[k + 1].i : blocks.length - 1;
    else if (e.key === 'PageUp') n = cur > chapters[k].i ? chapters[k].i : chapters[Math.max(0, k - 1)].i;
    else if (e.key === 'Home') n = 0;
    else if (e.key === 'End') n = blocks.length - 1;
    if (n != null) { e.preventDefault(); go(n); }
  });
  document.addEventListener('click', function (e) {
    var a = e.target.closest && e.target.closest('[data-go]');
    if (!a || !(panel.contains(a) || (mini && mini.contains(a)))) return;
    e.preventDefault();
    go(+a.getAttribute('data-go'), 'center');
  });

  /* ------------------------------------------------------------ paragraph links */
  var msg = el('div', 'rd-msg'); msg.hidden = true; msg.setAttribute('role', 'status'); document.body.appendChild(msg);
  var msgT = 0;
  function say(t) { msg.textContent = t; msg.hidden = false; clearTimeout(msgT); msgT = setTimeout(function () { msg.hidden = true; }, 2400); }
  blocks.forEach(function (b, i) {
    var a = el('a', 'pl');
    a.href = '#' + b.id;
    a.setAttribute('data-n', String(i + 1));
    a.setAttribute('aria-label', 'Link to paragraph ' + (i + 1));
    a.addEventListener('click', function (e) {
      e.preventDefault();
      var url = location.origin + location.pathname + '#' + b.id;
      try { history.replaceState(null, '', '#' + b.id); } catch (err) { /* file:// */ }
      cur = i; frac = 0; touched = true; draw(); save();
      var done = function () { say('Link to ¶ ' + (i + 1) + ' copied'); };
      if (navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(url).then(done, function () { say('¶ ' + (i + 1) + ': ' + url); });
      else say('¶ ' + (i + 1) + ': ' + url);
    });
    b.insertBefore(a, b.firstChild);
  });

  /* ------------------------------------------------------------ read aloud */
  var synth = window.speechSynthesis;
  var canSpeak = !!synth && typeof window.SpeechSynthesisUtterance === 'function';
  var lang = (article.getAttribute('lang') || 'en').toLowerCase();
  var speaking = false, gen = 0, sents = [], si = 0, spoken = '', voices = [], fails = 0;
  var voiceSel = $('#rd-voice'), playBtns = $$('[data-a="play"]');
  var hl = window.CSS && CSS.highlights && typeof window.Highlight === 'function';
  function readable(i) { var b = blocks[i]; return b && !b.classList.contains('fn') && b.tagName !== 'PRE' && words[i] > 0; }
  function split(t) {
    var out = [], re = /[^.!?;:]+(?:[.!?;:]+["'”’)\]]*|$)/g, m;
    while ((m = re.exec(t))) {
      if (!m[0]) { re.lastIndex++; continue; }
      var s = m.index, e = s + m[0].length;
      while (s < e && /\s/.test(t[s])) s++;
      while (e - s > 220) {
        var cut = t.lastIndexOf(',', s + 200);
        if (cut < s + 60) cut = t.lastIndexOf(' ', s + 200);
        if (cut <= s) cut = s + 200;
        out.push({ s: s, e: cut + 1 }); s = cut + 1;
        while (s < e && /\s/.test(t[s])) s++;
      }
      if (e > s && t.slice(s, e).trim()) out.push({ s: s, e: e });
      if (re.lastIndex >= t.length) break;
    }
    return out;
  }
  function rangeAt(b, a, z) {
    var w = document.createTreeWalker(b, NodeFilter.SHOW_TEXT), n, pos = 0, r = document.createRange(), set = false;
    while ((n = w.nextNode())) {
      var L = n.nodeValue.length;
      if (!set && a < pos + L) { r.setStart(n, a - pos); set = true; }
      if (set && z <= pos + L) { r.setEnd(n, z - pos); return r; }
      pos += L;
    }
    return null;
  }
  function hiWord(b, a, z) { if (!hl) return; var r = rangeAt(b, a, z); if (r) CSS.highlights.set('tts-word', new Highlight(r)); }
  function unWord() { if (hl) CSS.highlights.delete('tts-word'); }
  function pickVoices() {
    if (!canSpeak || !voiceSel) return;
    voices = synth.getVoices();
    var mine = voices.filter(function (v) { return v.lang.toLowerCase().indexOf(lang.slice(0, 2)) === 0; });
    var list = mine.length ? mine : voices;
    voiceSel.innerHTML = list.map(function (v) { return '<option value="' + esc(v.voiceURI) + '">' + esc(v.name.replace(/Microsoft |Google /, '')) + ' · ' + esc(v.lang) + '</option>'; }).join('') || '<option>Device voice</option>';
    var want = pref.voice[lang];
    var best = list.filter(function (v) { return v.voiceURI === want; })[0] || list.filter(function (v) { return /natural|neural|premium|enhanced/i.test(v.name); })[0] ||
      list.filter(function (v) { return /google/i.test(v.name); })[0] || list.filter(function (v) { return v.default; })[0] || list[0];
    if (best) voiceSel.value = best.voiceURI;
  }
  function neural() { return !!(window.TIANeural && TIANeural.active() && lang.indexOf('en') === 0); }
  function hush() { if (synth) synth.cancel(); if (window.TIANeural) TIANeural.cancel(); }
  function setPlay(on) {
    try { document.dispatchEvent(new CustomEvent('tia:play', { detail: { on: on } })); } catch (e) {}
    playBtns.forEach(function (b) { b.innerHTML = svg(on ? ICON.pause : ICON.play); b.setAttribute('aria-label', on ? 'Pause' : 'Read aloud'); });
  }
  function markCur() {
    $$('.tts-cur', article).forEach(function (b) { b.classList.remove('tts-cur'); });
    if (speaking || paused) blocks[cur].classList.add('tts-cur');
  }
  function follow() {
    if (root.classList.contains('rd-pages')) { blocks[cur].scrollIntoView({ block: 'nearest', inline: 'start' }); return; }
    var r = blocks[cur].getBoundingClientRect();
    if (r.top < 90 || r.bottom > innerHeight - 60) { lockScroll(); blocks[cur].scrollIntoView({ block: 'center', behavior: reduce ? 'auto' : 'smooth' }); }
  }
  function load(i) {
    cur = i; frac = 0; si = 0;
    spoken = blocks[i].textContent.replace(/\[\d{1,3}\]/g, function (m) { return new Array(m.length + 1).join(' '); });
    sents = split(spoken);
    markCur(); draw(); save(); follow();
    try { document.dispatchEvent(new CustomEvent('tia:para', { detail: { i: i, id: blocks[i].id } })); } catch (e) {}
  }
  var paused = false;
  function speakNext(g) {
    if (g !== gen || !speaking) return;
    if (si >= sents.length) {
      var n = cur + 1;
      while (n < blocks.length && !readable(n)) n++;
      if (n >= blocks.length) { stop(); say('End of the text'); try { document.dispatchEvent(new CustomEvent('tia:end')); } catch (e) {} return; }
      load(n);
      if (!sents.length) { speakNext(g); return; }
    }
    var b = blocks[cur], s = sents[si];
    if (neural()) {
      var nx = sents[si + 1] || null;
      hiWord(b, s.s, s.e);
      TIANeural.speak(spoken.slice(s.s, s.e), { rate: rateV(), next: nx ? spoken.slice(nx.s, nx.e) : null }).then(function () {
        if (g !== gen) return;
        si += 1; frac = sents[si] ? sents[si].s / (spoken.length || 1) : 1; drawSoon();
        setTimeout(function () { speakNext(g); }, /^H[23]$/.test(b.tagName) && si >= sents.length ? 350 : 0);
      }, function (e) {
        if (g !== gen || (e && e.cancelled)) return;
        TIANeural.fail(); say('Natural voice failed, using the device voice');
        if (canSpeak) speakNext(g); else pause();
      });
      return;
    }
    var u = new SpeechSynthesisUtterance(spoken.slice(s.s, s.e));
    var v = voices.filter(function (x) { return voiceSel && x.voiceURI === voiceSel.value; })[0];
    if (v) { u.voice = v; u.lang = v.lang; } else u.lang = lang;
    u.rate = rateV();
    u.onboundary = function (e) {
      if (g !== gen || (e.name && e.name !== 'word')) return;
      var a = s.s + e.charIndex, len = e.charLength || ((spoken.slice(a).match(/^\S+/) || [''])[0].length);
      hiWord(b, a, a + len);
      frac = clamp(a / (spoken.length || 1), 0, 1); drawSoon();
    };
    u.onend = function () {
      if (g !== gen) return;
      fails = 0; si += 1;
      frac = sents[si] ? sents[si].s / (spoken.length || 1) : 1; drawSoon();
      setTimeout(function () { speakNext(g); }, /^H[23]$/.test(b.tagName) && si >= sents.length ? 350 : 0);
    };
    u.onerror = function (e) {
      if (g !== gen || e.error === 'interrupted' || e.error === 'canceled') return;
      fails += 1;
      if (fails >= 3) { pause(); say('No voice for this language on this device'); return; }
      si += 1; speakNext(g);
    };
    synth.speak(u);
  }
  function startAt(i) {
    if (!canSpeak && !neural()) { say('Read-aloud needs a browser with speech'); return; }
    gen += 1; hush(); unWord();
    while (i < blocks.length - 1 && !readable(i)) i++;
    speaking = true; paused = false; touched = true;
    setPlay(true);
    load(i);
    var g = gen;
    setTimeout(function () { speakNext(g); }, 60);
  }
  function pause() { if (!speaking) return; speaking = false; paused = true; gen += 1; hush(); unWord(); setPlay(false); }
  function resume() { if (!canSpeak && !neural()) return; if (!paused) { startAt(cur); return; } speaking = true; paused = false; setPlay(true); markCur(); var g = ++gen; speakNext(g); }
  function stop() { speaking = false; paused = false; gen += 1; hush(); unWord(); setPlay(false); markCur(); }
  function toggle() { if (speaking) pause(); else if (paused) resume(); else startAt(cur); }
  if (canSpeak) {
    pickVoices();
    if (synth.onvoiceschanged !== undefined) synth.addEventListener('voiceschanged', pickVoices);
    addEventListener('pagehide', function () { synth.cancel(); });
  } else {
    $$('#rd-mini .tts-only').forEach(function (x) { x.style.display = 'none'; });
    if (mini) mini.setAttribute('aria-label', 'Reading position');
  }
  setPlay(false);
  if (window.TIANeural) TIANeural.onchange = function () { if (speaking) startAt(cur); };

  /* speed */
  var rateBox = $('#rd-rate');
  var RATES = [0.75, 1, 1.25, 1.5, 2];
  if (RATES.indexOf(pref.rate) < 0) pref.rate = 1;
  function rateBtn() { rateBox.innerHTML = '<button type="button" class="rd-chip" aria-label="Speed ' + pref.rate + ' times, tap to change">' + pref.rate + '×</button>'; }
  rateBtn();
  rateBox.addEventListener('click', function (e) {
    if (!e.target.closest('button')) return;
    pref.rate = RATES[(RATES.indexOf(pref.rate) + 1) % RATES.length]; store.set('tia-tts-v1', pref);
    rateBtn();
    layout();
    $$('.toc a[href^="#p"], .toc-m a[href^="#p"]').forEach(function (a) { var i = byId[a.getAttribute('href').slice(1)], t = a.querySelector('.t'); if (t && i != null) t.textContent = clock(start[i]); });
    if (speaking) startAt(cur);
  });
  if (voiceSel) voiceSel.addEventListener('change', function () { pref.voice[lang] = voiceSel.value; store.set('tia-tts-v1', pref); if (speaking) startAt(cur); });

  /* voice menu */
  var vp = $('#rd-vpop'), vb = $('#rd-mini [data-a="voice"]');
  function vpop(on) { if (!vp) return; vp.hidden = !on; if (vb) vb.setAttribute('aria-expanded', on ? 'true' : 'false'); if (on && voiceSel) voiceSel.focus(); }
  document.addEventListener('click', function (e) { if (vp && !vp.hidden && !e.target.closest('.rd-vw')) vpop(false); });
  document.addEventListener('keydown', function (e) { if (e.key === 'Escape' && vp && !vp.hidden) { vpop(false); if (vb) vb.focus(); } });
  if (voiceSel) voiceSel.addEventListener('change', function () { vpop(false); });

  /* the buttons */
  function prevReadable(i) { i -= 1; while (i > 0 && !readable(i)) i--; return Math.max(0, i); }
  function nextReadable(i) { i += 1; while (i < blocks.length - 1 && !readable(i)) i++; return Math.min(blocks.length - 1, i); }
  function act(a) {
    var k = chapterOf(cur);
    if (a === 'play') toggle();
    else if (a === 'prev') go(prevReadable(cur), 'center');
    else if (a === 'next') go(nextReadable(cur), 'center');
    else if (a === 'pch') go(cur > chapters[k].i + 1 ? chapters[k].i : chapters[Math.max(0, k - 1)].i);
    else if (a === 'nch') { if (k + 1 < chapters.length) go(chapters[k + 1].i); }
    else if (a === 'here') startAt(cur);
    else if (a === 'voice') vpop(!vp || vp.hidden);
    else if (a === 'bm') {
      var id = blocks[cur].id, j = bms.indexOf(id);
      if (j >= 0) { bms.splice(j, 1); say('Bookmark removed'); } else { bms.push(id); bms.sort(function (x, y) { return byId[x] - byId[y]; }); say('Bookmark at ¶ ' + (cur + 1)); }
      var all = store.get('tia-bm-v1', {}); all[ID] = bms; store.set('tia-bm-v1', all);
      drawMarks();
    }
    else if (a === 'fprev' || a === 'fnext') stepHit(a === 'fnext' ? 1 : -1);
    else if (a === 'smaller' || a === 'bigger') {
      var z = sizeNow(), ix = SIZES.indexOf(z) + (a === 'bigger' ? 1 : -1);
      if (ix < 0 || ix >= SIZES.length) return;
      store.put('tia-size', String(SIZES[ix]));
      root.style.setProperty('--rd-size', SIZES[ix] + 'px');
      lockScroll(); blocks[cur].scrollIntoView({ block: 'start' });
      say('Text size ' + SIZES[ix]);
    }
  }
  document.addEventListener('click', function (e) {
    var b = e.target.closest && e.target.closest('[data-a]');
    if (!b) return;
    if (!(panel.contains(b) || (mini && mini.contains(b)))) return;
    act(b.getAttribute('data-a'));
  });
  $$('[data-rd-listen]').forEach(function (b) {
    b.addEventListener('click', function () {
      var top = article.getBoundingClientRect().top;
      startAt(top > innerHeight * 0.3 ? (saved && saved.pct > 0 && saved.pct < 99 ? byId[saved.p] || 0 : 0) : cur);
    });
  });
  $$('[data-rd-print]').forEach(function (b) { b.addEventListener('click', function () { window.print(); }); });

  /* reading colours */
  var modeBox = $('#rd-mode');
  function mode(m) {
    if (m === 'ivory' || m === 'paper') root.setAttribute('data-read', m); else root.removeAttribute('data-read');
    $$('[data-m]', modeBox).forEach(function (b) { b.setAttribute('aria-pressed', b.getAttribute('data-m') === (m || 'red') ? 'true' : 'false'); });
  }
  mode(root.getAttribute('data-read') || 'red');
  modeBox.addEventListener('click', function (e) {
    var b = e.target.closest('[data-m]'); if (!b) return;
    var m = b.getAttribute('data-m'); mode(m); store.put('tia-read', m);
  });

  /* ------------------------------------------------------------ search inside the text */
  var fin = $('#rd-q'), fcount = $('#rd-n'), hits = [], hk = -1, ftexts = null, needle = '', findT = 0;
  function markFind(i) {
    if (!hl) return;
    CSS.highlights.delete('rd-find');
    if (i == null || !needle) return;
    var b = blocks[i], t = fold(b.textContent), rs = [], j = 0, at;
    while ((at = t.indexOf(needle, j)) !== -1 && rs.length < 200) { var r = rangeAt(b, at, at + needle.length); if (r) rs.push(r); j = at + needle.length; }
    if (rs.length) CSS.highlights.set('rd-find', new (Function.prototype.bind.apply(Highlight, [null].concat(rs)))());
  }
  function find(q) {
    needle = fold(q.trim()).replace(/\s+/g, ' ');
    hits = []; hk = -1;
    if (needle.length >= 2) {
      ftexts = ftexts || blocks.map(function (b) { return fold(b.textContent).replace(/\s+/g, ' '); });
      for (var i = 0; i < blocks.length; i++) if (ftexts[i].indexOf(needle) !== -1) hits.push(i);
    }
    fcount.textContent = needle.length < 2 ? '' : hits.length ? hits.length + ' ¶ found' : 'Not found';
    listHits();
    drawMarks();
    if (!hits.length) markFind(null);
  }
  var hitList = $('#rd-hits');
  function listHits() {
    if (!hitList) return;
    if (!hits.length) { hitList.innerHTML = ''; hitList.hidden = true; return; }
    var MAX = 60;
    hitList.innerHTML = hits.slice(0, MAX).map(function (i, k) {
      var orig = blocks[i].textContent.replace(/\s+/g, ' '), at = ftexts[i].indexOf(needle), a = Math.max(0, at - 48), z = Math.min(orig.length, at + needle.length + 72);
      var snip = (a > 0 ? '…' : '') + esc(orig.slice(a, at)) + '<mark>' + esc(orig.slice(at, at + needle.length)) + '</mark>' + esc(orig.slice(at + needle.length, z)) + (z < orig.length ? '…' : '');
      var ch = chapters[chapterOf(i)];
      return '<li><button type="button" data-hit="' + k + '" style="--c: ' + ch.c + '"><small>¶ ' + (i + 1) + (chapters.length > 1 ? ' · ' + esc(ch.title.length > 34 ? ch.title.slice(0, 32) + '…' : ch.title) : '') + '</small><span>' + snip + '</span></button></li>';
    }).join('') + (hits.length > MAX ? '<li class="more">and ' + (hits.length - MAX) + ' more: use the arrows to step through them</li>' : '');
    hitList.hidden = false;
  }
  if (hitList) hitList.addEventListener('click', function (e) {
    var b = e.target.closest('[data-hit]'); if (!b) return;
    hk = +b.getAttribute('data-hit');
    $$('[data-hit]', hitList).forEach(function (x) { x.classList.toggle('on', x === b); });
    fcount.textContent = (hk + 1) + ' of ' + hits.length + ' ¶';
    go(hits[hk], 'center'); markFind(hits[hk]);
  });
  function stepHit(d) {
    if (!hits.length) { if (fin.value.trim().length >= 2) find(fin.value); if (!hits.length) return; }
    if (hk < 0) { hk = 0; while (hk < hits.length && hits[hk] < cur) hk++; if (d < 0) hk -= 1; if (hk >= hits.length || hk < 0) hk = d > 0 ? 0 : hits.length - 1; }
    else hk = (hk + d + hits.length) % hits.length;
    fcount.textContent = (hk + 1) + ' of ' + hits.length + ' ¶';
    go(hits[hk], 'center');
    markFind(hits[hk]);
    if (hitList) $$('[data-hit]', hitList).forEach(function (x) { var on = +x.getAttribute('data-hit') === hk; x.classList.toggle('on', on); if (on) x.scrollIntoView({ block: 'nearest' }); });
  }
  fin.addEventListener('input', function () { clearTimeout(findT); findT = setTimeout(function () { find(fin.value); }, 220); });
  fin.addEventListener('keydown', function (e) {
    if (e.key === 'Enter') { e.preventDefault(); clearTimeout(findT); if (fold(fin.value.trim()).replace(/\s+/g, ' ') !== needle) find(fin.value); stepHit(e.shiftKey ? -1 : 1); }
    else if (e.key === 'Escape') { fin.value = ''; find(''); fin.blur(); }
  });

  /* ------------------------------------------------------------ keyboard */
  document.addEventListener('keydown', function (e) {
    if (e.defaultPrevented || e.altKey || e.ctrlKey || e.metaKey) return;
    var t = e.target, tag = t && t.tagName;
    if (tag === 'INPUT' || tag === 'TEXTAREA' || tag === 'SELECT' || (t && t.isContentEditable)) return;
    if (e.key === '/' ) { e.preventDefault(); fin.focus(); panel.scrollIntoView({ block: 'center' }); return; }
    if (tag === 'BUTTON' || tag === 'A' || (t && t.getAttribute && t.getAttribute('role') === 'slider')) return;
    if (e.key === ' ' || e.key === 'Spacebar') { e.preventDefault(); toggle(); }
    else if (e.key === 'ArrowRight' && !e.shiftKey) { e.preventDefault(); go(nextReadable(cur), 'center'); }
    else if (e.key === 'ArrowLeft' && !e.shiftKey) { e.preventDefault(); go(prevReadable(cur), 'center'); }
  });

  /* ------------------------------------------------------------ legend, mini bar, saved progress */
  var legend = $('#rd-legend');
  var lg = ['<span><i class="k1" style="background: linear-gradient(90deg, ' + chapters.slice(0, 5).map(function (c, k, a) { return c.c + ' ' + (k / a.length * 100) + '% ' + ((k + 1) / a.length * 100) + '%'; }).join(', ') + ')"></i>Chapters</span>',
            '<span><i class="k2"></i>Not yet read</span>'];
  if (sections.length) lg.push('<span><i class="k5" style="background: none; width: auto; color: ' + chapters[sections[0].k].c + '">1 2 3</i>Sections</span>');
  if (passages.length) lg.push('<span><i class="k3"></i>Known passages</span>');
  if (notes.length) lg.push('<span><i class="k6"></i>Notes · ' + notes.length.toLocaleString('en') + '</span>');
  lg.push('<span><i class="k4"></i>Your bookmarks</span>', '<span><i class="k5"></i>Search matches</span>', '<span>Tap the bar or a mark to go there · Space plays · ← → move</span>');
  legend.innerHTML = lg.join('');

  if (mini) root.classList.add('has-player');

  var saved = (store.get('tia-prog-v1', {}) || {})[ID];
  var startBtn = $('[data-rd-start]');
  if (startBtn && saved && saved.pct > 0.5 && saved.pct < 99 && byId[saved.p] != null) {
    startBtn.textContent = 'Continue · ¶ ' + (byId[saved.p] + 1) + ' · ' + Math.floor(saved.pct) + '%';
    startBtn.setAttribute('href', '#' + saved.p);
    startBtn.addEventListener('click', function (e) { e.preventDefault(); go(byId[saved.p]); });
  }
  // the reader's other texts, newest first
  var mine = $('#rd-mine');
  if (mine) {
    var all = store.get('tia-prog-v1', {}), keys = Object.keys(all).filter(function (k) { return k !== ID && all[k] && all[k].url; })
      .sort(function (a, b) { return all[b].t - all[a].t; }).slice(0, 5);
    if (keys.length) {
      var keepHtml = keys.map(function (k) {
        var x = all[k], ticks = (x.ch || []).map(function (c) { return '<u style="left: ' + c + '%"></u>'; }).join('');
        var state = x.pct >= 99 ? 'Finished' : Math.floor(x.pct) + '% read';
        return '<li><a href="' + esc(x.url) + (x.pct < 99 && x.p ? '#' + esc(x.p) : '') + '" style="--c: ' + esc(x.c || '#FF2A2A') + '"><b>' + esc(x.title || k) + '</b><small>' + esc(x.by || '') + '</small>' +
          '<span class="mini-bar" aria-hidden="true"><i style="width: ' + Math.min(100, x.pct) + '%"></i>' + ticks + '</span><em>' + state + '</em></a></li>';
      }).join('');
      mine.querySelector('ul').innerHTML = keepHtml;
      mine.hidden = false;
      var keep = $('#rd-keep');
      if (keep) { keep.querySelector('ul').innerHTML = keepHtml; keep.hidden = false; }
    }
  }

  /* go */
  panel.hidden = false;
  var h0 = location.hash ? byId[location.hash.slice(1)] : null;
  if (h0 != null) { cur = h0; touched = true; }
  layout();
  onScroll();
  var rz = 0;
  addEventListener('resize', function () { clearTimeout(rz); rz = setTimeout(layout, 150); });
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(layout);
  window.TIAReader = {
    go: go, startAt: startAt, pause: pause, resume: resume, stop: stop, toggle: toggle,
    setCur: function (i) { if (speaking) return; cur = clamp(i, 0, blocks.length - 1); frac = 0; touched = true; drawSoon(); save(); },
    state: function () { return { cur: cur, speaking: speaking, paused: paused, chapters: chapters, blocks: blocks, words: words, pct: P() }; },
    next: function () { if (speaking) startAt(nextReadable(cur)); },
    prev: function () { if (speaking) startAt(prevReadable(cur)); }
  };
  try { document.dispatchEvent(new CustomEvent('tia:ready')); } catch (e) {}
})();

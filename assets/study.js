/* TIA study tools: highlights and notes, quote cards, focus and page modes, the glossary, chapter
   summaries, reading time and streaks, the sleep timer, continuous listening and lock-screen controls,
   the daily reading and the app page's lists. Everything is kept on this device. */
(function () {
  'use strict';
  var store = {
    get: function (k, d) { try { var v = localStorage.getItem(k); return v ? JSON.parse(v) : d; } catch (e) { return d; } },
    set: function (k, v) { try { localStorage.setItem(k, JSON.stringify(v)); } catch (e) {} }
  };
  function $(s, r) { return (r || document).querySelector(s); }
  function $$(s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); }
  function esc(s) { return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]; }); }
  function dayKey(d) { d = d || new Date(); return d.getFullYear() + '-' + String(d.getMonth() + 1).padStart(2, '0') + '-' + String(d.getDate()).padStart(2, '0'); }
  var root = document.documentElement;
  var reduce = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;
  var COLORS = { r: '#FF2A2A', y: '#F2C14E', b: '#4DA3FF' };

  /* ------------------------------------------------------------ toast */
  var toastEl = null, toastT = 0;
  function toast(t) {
    if (!toastEl) { toastEl = document.createElement('div'); toastEl.className = 'st-toast'; toastEl.setAttribute('role', 'status'); document.body.appendChild(toastEl); }
    toastEl.textContent = t; toastEl.classList.add('on');
    clearTimeout(toastT); toastT = setTimeout(function () { toastEl.classList.remove('on'); }, 2600);
  }

  /* ------------------------------------------------------------ reading time and streaks */
  function days() { return store.get('tia-days-v1', {}); }
  function streak(d) {
    var n = 0, t = new Date();
    if (!d[dayKey(t)]) t.setDate(t.getDate() - 1);
    while (d[dayKey(t)] >= 60) { n++; t.setDate(t.getDate() - 1); }
    return n;
  }
  function weekHtml() {
    var d = days(), out = '', max = 1, cells = [], t = new Date();
    t.setDate(t.getDate() - 6);
    for (var i = 0; i < 7; i++) { var k = dayKey(t); cells.push([k, d[k] || 0, 'MTWTFSS'.charAt((t.getDay() + 6) % 7)]); max = Math.max(max, d[k] || 0); t.setDate(t.getDate() + 1); }
    var total = cells.reduce(function (a, c) { return a + c[1]; }, 0), s = streak(d);
    out += '<div class="st-week-bars" aria-hidden="true">' + cells.map(function (c, i) {
      return '<span class="' + (i === 6 ? 'today' : '') + '"><i style="height: ' + Math.max(c[1] ? 8 : 2, Math.round(c[1] / max * 100)) + '%"></i><b>' + c[2] + '</b></span>';
    }).join('') + '</div>';
    out += '<p class="st-week-t"><b>' + Math.round(total / 60) + ' min</b> this week · <b>' + s + '</b> day' + (s === 1 ? '' : 's') + ' in a row</p>';
    return out;
  }
  function renderWeeks() { $$('[data-week]').forEach(function (el) { el.innerHTML = weekHtml(); }); }

  var article = $('article.text[data-id]');
  var meta = {};
  try { meta = JSON.parse(($('#rd-meta') || {}).textContent || '{}'); } catch (e) {}
  var R = function () { return window.TIAReader; };

  if (article) {
    var TID = article.getAttribute('data-id');
    // remember the cover for the shelf
    var cov = $('.rd-cover img');
    if (cov) { var cm = store.get('tia-covers', {}); cm[TID] = cov.getAttribute('src'); store.set('tia-covers', cm); }
    var lastAct = Date.now();
    ['scroll', 'keydown', 'pointerdown', 'touchstart'].forEach(function (ev) { addEventListener(ev, function () { lastAct = Date.now(); }, { passive: true }); });
    setInterval(function () {
      if (document.hidden) return;
      var st = R() && R().state();
      if (Date.now() - lastAct > 90000 && !(st && st.speaking)) return;
      var d = days(), k = dayKey();
      d[k] = (d[k] || 0) + 15;
      var keys = Object.keys(d).sort(); keys.slice(0, Math.max(0, keys.length - 400)).forEach(function (x) { delete d[x]; });
      store.set('tia-days-v1', d);
    }, 15000);
  }

  /* ------------------------------------------------------------ highlights and notes */
  var HL = 'tia-hl-v1';
  function hlAll() { return store.get(HL, {}); }
  function hlSave(list) {
    var all = hlAll();
    if (list.length) all[TID] = list; else delete all[TID];
    store.set(HL, all);
    var m = store.get('tia-hl-meta', {});
    m[TID] = { title: meta.title, by: meta.by, url: meta.url, year: meta.year, c: meta.c };
    store.set('tia-hl-meta', m);
  }
  function offsetIn(p, node, off) { var r = document.createRange(); r.setStart(p, 0); r.setEnd(node, off); return r.toString().length; }
  function wrap(p, s, e, h) {
    var w = document.createTreeWalker(p, NodeFilter.SHOW_TEXT), n, pos = 0, todo = [];
    while ((n = w.nextNode())) {
      var L = n.nodeValue.length, a = Math.max(s, pos), z = Math.min(e, pos + L);
      if (z > a) todo.push([n, a - pos, z - pos]);
      pos += L;
      if (pos >= e) break;
    }
    todo.forEach(function (t) {
      var node = t[0];
      if (t[2] < node.nodeValue.length) node.splitText(t[2]);
      if (t[1] > 0) node = node.splitText(t[1]);
      var m = document.createElement('mark');
      m.className = 'hl hl-' + h.c + (h.n ? ' has-note' : '');
      m.setAttribute('data-hl', h.id);
      if (h.n) m.title = h.n;
      node.parentNode.insertBefore(m, node); m.appendChild(node);
    });
  }
  function unwrap(id) {
    $$('mark[data-hl="' + id + '"]').forEach(function (m) { var p = m.parentNode; while (m.firstChild) p.insertBefore(m.firstChild, m); p.removeChild(m); p.normalize(); });
  }
  function restyle(h) { $$('mark[data-hl="' + h.id + '"]').forEach(function (m) { m.className = 'hl hl-' + h.c + (h.n ? ' has-note' : ''); m.title = h.n || ''; }); }

  /* ------------------------------------------------------------ asking about a line: Pluribus, in a panel next to the page.
     The page and the panel are both on this device, and the line isn't sent anywhere */
  var canAsk = !!(article && !/^de/.test(article.getAttribute('lang') || '') && !/^\/archive\/werke\//.test(location.pathname)), askBox = null, askUp = false, askNext = null;
  function askAbout(c) {
    if (!c) return; var spot = null;
    var segs = c.segs, d = { text: c.text.slice(0, 1400), para: segs.map(function (s) { return document.getElementById(s.p).textContent; }).join(' ').slice(0, 3000), pids: segs.map(function (s) { return s.p; }), path: meta.url || location.pathname, by: meta.by || '', title: meta.title || '' };
    if (window.CSS && CSS.highlights && window.Highlight) { try { var rs = segs.map(function (s) { var p = document.getElementById(s.p), r = document.createRange(), w = document.createTreeWalker(p, 4), n, at = 0, on = false; while ((n = w.nextNode())) { var l = n.nodeValue.length; if (!on && s.s <= at + l) { r.setStart(n, Math.max(0, s.s - at)); on = true; } if (on && s.e <= at + l) { r.setEnd(n, s.e - at); break; } at += l; } return r; }); spot = rs[0].getBoundingClientRect().top; CSS.highlights.set('asked', new (Function.prototype.bind.apply(Highlight, [null].concat(rs)))()); } catch (e) {} }
    getSelection().removeAllRanges(); hideBar();
    if (!askBox) {
      askBox = document.createElement('aside'); askBox.className = 'st-ask'; askBox.setAttribute('aria-label', 'Ask about a line');
      askBox.innerHTML = '<div class="st-ask-top"><b>Pluribus</b><button type="button">Close</button></div><iframe title="Pluribus, about the line you picked" src="/librarian/?beside"></iframe>'; document.body.appendChild(askBox);
      $('button', askBox).addEventListener('click', askShut);
      addEventListener('message', function (e) { var f = $('iframe', askBox); if (e.origin !== location.origin || e.source !== f.contentWindow || !e.data || e.data.pluribus !== 'ready') return; askUp = true; if (askNext) f.contentWindow.postMessage({ ask: askNext }, location.origin); askNext = null; });
      document.addEventListener('keydown', function (e) { if (e.key === 'Escape' && !askBox.hidden) askShut(); });
    }
    askBox.hidden = false; document.documentElement.classList.add('st-asking');
    if (askUp) $('iframe', askBox).contentWindow.postMessage({ ask: d }, location.origin); else askNext = d;
    if (spot === null) spot = document.getElementById(segs[0].p).getBoundingClientRect().top; var phone = innerWidth < 1100; if (spot > innerHeight * (phone ? .26 : .8) || spot < 90) scrollTo({ top: scrollY + spot - (phone ? innerHeight * .13 : 200), behavior: 'smooth' });
    store.set('tia-asked', 1);
  }
  function askShut() { askBox.hidden = true; document.documentElement.classList.remove('st-asking'); if (window.CSS && CSS.highlights) CSS.highlights.delete('asked'); }
  function askHint() {
    var at = $('.rd-act'); if (!canAsk || !at || !$('#p1')) return; var h = document.createElement('p'); h.className = 'st-hint'; h.innerHTML = 'Stuck on a line? Select it, and Pluribus will tell you what it means, where else he says it and who argued with him. <button type="button">Show me</button>';
    if (!/^(Karl Marx|Friedrich Engels|V\. I\. Lenin|Karl Marx and Friedrich Engels|Amadeo Bordiga|Leon Trotsky|Joseph Stalin|Mao Zedong)$/.test(meta.by || '')) h.firstChild.nodeValue = 'Stuck on a line? Select it, and Pluribus will tell you what it means, where else it comes up and who argued with it. ';
    at.after(h); $('button', h).addEventListener('click', function () { var ps = $$('p[id^="p"]', article).filter(function (p) { return p.textContent.split(/\s+/).length > 11; }), p = ps[0]; if (!p) return; var t = p.textContent, e = t.search(/[.!?][”"’)]?\s/); e = e > 40 ? e + 1 : t.length; p.scrollIntoView({ block: 'center', behavior: 'smooth' }); setTimeout(function () { askAbout({ text: t.slice(0, e).trim(), segs: [{ p: p.id, s: 0, e: e, x: t.slice(0, e) }] }); }, 500); });
  }

  var bar = null, noteBox = null, current = null;
  function blockOf(node) {
    var el = node.nodeType === 1 ? node : node.parentNode;
    while (el && el !== article) { if (el.parentNode === article && /^p\d+$/.test(el.id || '')) return el; el = el.parentNode; }
    return null;
  }
  function makeBar() {
    bar = document.createElement('div');
    bar.className = 'st-bar'; bar.hidden = true; bar.setAttribute('role', 'toolbar'); bar.setAttribute('aria-label', 'Highlight');
    bar.innerHTML = (canAsk ? '<button type="button" data-do="ask" class="ask">Ask about this</button>' : '') + '<button type="button" data-c="r" aria-label="Highlight red"><i style="background: #FF2A2A"></i></button>' +
      '<button type="button" data-c="y" aria-label="Highlight yellow"><i style="background: #F2C14E"></i></button>' +
      '<button type="button" data-c="b" aria-label="Highlight blue"><i style="background: #4DA3FF"></i></button>' +
      '<button type="button" data-do="note">Note</button><button type="button" data-do="card">Quote card</button>' +
      '<button type="button" data-do="copy">Copy</button><button type="button" data-do="del" hidden>Remove</button>';
    document.body.appendChild(bar);
    bar.addEventListener('mousedown', function (e) { e.preventDefault(); });
    bar.addEventListener('click', function (e) {
      var b = e.target.closest('button'); if (!b) return;
      if (b.dataset.c) return colour(b.dataset.c);
      var d = b.dataset.do;
      if (d === 'ask') return askAbout(current);
      if (d === 'note') return note();
      if (d === 'card') return card(current && current.text);
      if (d === 'copy') return copy(current && current.text);
      if (d === 'del') return removeCur();
    });
  }
  function place(rect) {
    bar.hidden = false;
    var touch = matchMedia('(pointer: coarse)').matches;
    var w = bar.offsetWidth, h = bar.offsetHeight;
    var x = Math.max(8, Math.min(innerWidth - w - 8, rect.left + rect.width / 2 - w / 2));
    var y = touch ? rect.bottom + 12 : rect.top - h - 10;
    if (y < 70) y = rect.bottom + 12;
    if (y + h > innerHeight - 96) y = Math.max(70, rect.top - h - 10);
    y = Math.max(8, Math.min(innerHeight - h - 96, y));
    bar.style.left = x + 'px'; bar.style.top = y + 'px';
  }
  function hideBar() { if (bar) bar.hidden = true; current = null; }
  function selInfo() {
    var sel = getSelection();
    if (!sel || sel.isCollapsed || !sel.rangeCount) return null;
    var r = sel.getRangeAt(0);
    if (!article.contains(r.commonAncestorContainer)) return null;
    var a = blockOf(r.startContainer), z = blockOf(r.endContainer);
    if (!a || !z) return null;
    var text = sel.toString().replace(/\s+/g, ' ').trim();
    if (text.length < 2) return null;
    var segs = [], kids = Array.prototype.slice.call(article.children), i0 = kids.indexOf(a), i1 = kids.indexOf(z);
    for (var i = i0; i <= i1; i++) {
      var p = kids[i]; if (!/^p\d+$/.test(p.id || '')) continue;
      var s = p === a ? offsetIn(p, r.startContainer, r.startOffset) : 0;
      var e = p === z ? offsetIn(p, r.endContainer, r.endOffset) : p.textContent.length;
      if (e > s) segs.push({ p: p.id, s: s, e: e, x: p.textContent.slice(s, e) });
    }
    return segs.length ? { segs: segs, text: text, rect: r.getBoundingClientRect(), pid: a.id } : null;
  }
  function colour(c) {
    var list = store.get(HL, {})[TID] || [];
    if (current && current.id) {
      var h = list.filter(function (x) { return x.id === current.id; })[0];
      if (h) { h.c = c; hlSave(list); restyle(h); }
      hideBar(); return;
    }
    if (!current) return;
    var gid = 'h' + Date.now().toString(36);
    current.segs.forEach(function (sg, i) {
      var h = { id: gid + (i ? '-' + i : ''), p: sg.p, s: sg.s, e: sg.e, x: sg.x, c: c, n: '', t: Date.now() };
      list.push(h); wrap(document.getElementById(sg.p), sg.s, sg.e, h);
    });
    hlSave(list);
    getSelection().removeAllRanges();
    hideBar();
    toast('Highlighted. Your highlights are on the app page.');
  }
  function removeCur() {
    if (!current || !current.id) return;
    var list = (store.get(HL, {})[TID] || []).filter(function (x) { return x.id !== current.id; });
    unwrap(current.id); hlSave(list); hideBar(); toast('Highlight removed.');
  }
  function note() {
    var list = store.get(HL, {})[TID] || [], h = null;
    if (current && current.id) h = list.filter(function (x) { return x.id === current.id; })[0];
    if (!h && current && current.segs) {
      colour('y'); list = store.get(HL, {})[TID] || []; h = list[list.length - 1];
    }
    if (!h) return;
    hideBar();
    if (!noteBox) {
      noteBox = document.createElement('div');
      noteBox.className = 'st-note'; noteBox.setAttribute('role', 'dialog'); noteBox.setAttribute('aria-label', 'Note');
      noteBox.innerHTML = '<p class="st-note-q"></p><label class="sr" for="st-note-t">Your note</label><textarea id="st-note-t" rows="4" placeholder="Write a note"></textarea>' +
        '<div class="st-note-a"><button type="button" class="dk-btn" data-save>Save note</button><button type="button" class="dk-btn alt" data-cancel>Cancel</button></div>';
      document.body.appendChild(noteBox);
    }
    $('.st-note-q', noteBox).textContent = '“' + (h.x.length > 160 ? h.x.slice(0, 157) + '…' : h.x) + '”';
    var ta = $('textarea', noteBox); ta.value = h.n || '';
    noteBox.hidden = false; ta.focus();
    $('[data-save]', noteBox).onclick = function () {
      var l2 = store.get(HL, {})[TID] || [], hh = l2.filter(function (x) { return x.id === h.id; })[0];
      if (hh) { hh.n = ta.value.trim(); hlSave(l2); restyle(hh); }
      noteBox.hidden = true; toast(ta.value.trim() ? 'Note saved.' : 'Note cleared.');
    };
    $('[data-cancel]', noteBox).onclick = function () { noteBox.hidden = true; };
  }
  function cite(text, pid) {
    return '“' + text + '”\n— ' + (meta.by || '') + ', ' + (meta.title || '') + (meta.year ? ' (' + meta.year + ')' : '') + '\n' + location.origin + (meta.url || location.pathname) + (pid ? '#' + pid : '');
  }
  function copy(text) {
    if (!text) return;
    var t = cite(text, current && current.pid);
    hideBar();
    (navigator.clipboard ? navigator.clipboard.writeText(t) : Promise.reject()).then(function () { toast('Copied with the source.'); }, function () { toast('Copying is not allowed here.'); });
  }

  /* ------------------------------------------------------------ quote cards */
  function loadImg(src) { return new Promise(function (ok) { var i = new Image(); i.onload = function () { ok(i); }; i.onerror = function () { ok(null); }; i.src = src; }); }
  function lines(ctx, text, width) {
    var words = text.split(/\s+/), out = [], cur = '';
    words.forEach(function (w) { var t = cur ? cur + ' ' + w : w; if (ctx.measureText(t).width > width && cur) { out.push(cur); cur = w; } else cur = t; });
    if (cur) out.push(cur);
    return out;
  }
  function card(text) {
    if (!text) return;
    hideBar();
    if (text.length > 420) { text = text.slice(0, 417).replace(/\s+\S*$/, '') + '…'; toast('Long passage: the card shows the first part.'); }
    var W = 1080, H = 1350, c = document.createElement('canvas'); c.width = W; c.height = H;
    var ctx = c.getContext('2d');
    var col = meta.c || '#FF2A2A';
    var fonts = document.fonts ? Promise.all([document.fonts.load('400 48px "Source Serif 4"'), document.fonts.load('400 40px "Invariance Text"'), document.fonts.load('italic 400 30px "Source Serif 4"')]) : Promise.resolve();
    Promise.all([fonts, loadImg('/assets/pulsar.svg')]).then(function (res) {
      var pulsar = res[1];
      ctx.fillStyle = '#000000'; ctx.fillRect(0, 0, W, H);
      if (pulsar) { ctx.globalAlpha = 0.22; ctx.drawImage(pulsar, W - 560, H - 600, 640, 640); ctx.globalAlpha = 1; }
      ctx.fillStyle = col; ctx.beginPath(); ctx.moveTo(80, 96); ctx.lineTo(260, 96); ctx.lineTo(246, 112); ctx.lineTo(80, 112); ctx.closePath(); ctx.fill();
      ctx.fillStyle = '#FFFFFF'; ctx.fillRect(260, 98, W - 340, 3);
      ctx.fillStyle = col; ctx.font = '400 30px Invariance Text, monospace'; ctx.fillText('TIA ARCHIVE', 80, 170);
      var size = 64, ls;
      for (; size >= 34; size -= 2) {
        ctx.font = '400 ' + size + 'px "Source Serif 4", Georgia, serif';
        ls = lines(ctx, '“' + text + '”', W - 160);
        if (ls.length * size * 1.32 <= H - 600) break;
      }
      ctx.fillStyle = '#F2ECE4';
      var y = 260 + size;
      ls.forEach(function (l) { ctx.fillText(l, 80, y); y += size * 1.32; });
      var by = (meta.by || '').toUpperCase();
      ctx.fillStyle = '#FFFFFF'; ctx.font = '400 40px Invariance Text, monospace'; ctx.fillText(by, 80, H - 210);
      ctx.fillStyle = '#ABA097'; ctx.font = 'italic 400 30px "Source Serif 4", Georgia, serif';
      var tt = (meta.title || '') + (meta.year ? ', ' + meta.year : '');
      lines(ctx, tt, W - 160).slice(0, 2).forEach(function (l, i) { ctx.fillText(l, 80, H - 160 + i * 38); });
      ctx.fillStyle = col; ctx.font = '400 28px Invariance Text, monospace'; ctx.fillText('INVARIANCETECH.INFO', 80, H - 64);
      c.toBlob(function (blob) { if (blob) showCard(blob); }, 'image/png');
    });
  }
  function showCard(blob) {
    var url = URL.createObjectURL(blob);
    var box = document.createElement('div');
    box.className = 'st-card'; box.setAttribute('role', 'dialog'); box.setAttribute('aria-label', 'Quote card');
    var name = 'tia-quote-' + (TID || 'card') + '.png';
    var file = null; try { file = new File([blob], name, { type: 'image/png' }); } catch (e) {}
    var canShare = file && navigator.canShare && navigator.canShare({ files: [file] });
    box.innerHTML = '<div class="st-card-in"><img alt="Quote card" src="' + url + '"><div class="st-card-a">' +
      (canShare ? '<button type="button" class="dk-btn" data-share>Share</button>' : '') +
      '<a class="dk-btn' + (canShare ? ' alt' : '') + '" href="' + url + '" download="' + name + '">Download</a><button type="button" class="dk-btn alt" data-close>Close</button></div></div>';
    document.body.appendChild(box);
    function close() { box.remove(); URL.revokeObjectURL(url); }
    box.addEventListener('click', function (e) { if (e.target === box || e.target.closest('[data-close]')) close(); });
    var sh = $('[data-share]', box);
    if (sh) sh.addEventListener('click', function () {
      navigator.share({ files: [file], title: meta.title, text: (meta.by || '') + ' · ' + location.origin + (meta.url || '') }).catch(function () {});
    });
    document.addEventListener('keydown', function k(e) { if (e.key === 'Escape') { close(); document.removeEventListener('keydown', k); } });
  }

  if (article) {
    makeBar(); askHint();
    (store.get(HL, {})[TID] || []).slice().sort(function (a, b) { return a.p === b.p ? b.s - a.s : 0; }).forEach(function (h) {
      var p = document.getElementById(h.p);
      if (p && h.e <= p.textContent.length) wrap(p, h.s, h.e, h);
    });
    var selT = 0;
    function onSel() {
      clearTimeout(selT);
      selT = setTimeout(function () {
        var info = selInfo();
        if (!info) { if (current && !current.id) hideBar(); return; }
        current = info;
        $('[data-do="del"]', bar).hidden = true;
        place(info.rect);
      }, 220);
    }
    document.addEventListener('selectionchange', onSel);
    addEventListener('scroll', function () { if (bar && !bar.hidden && current && !current.id) { var i = selInfo(); if (i) place(i.rect); } }, { passive: true });
    article.addEventListener('click', function (e) {
      var m = e.target.closest('mark.hl'); if (!m || !getSelection().isCollapsed) return;
      var id = m.getAttribute('data-hl'), h = (store.get(HL, {})[TID] || []).filter(function (x) { return x.id === id; })[0];
      if (!h) return;
      current = { id: id, text: h.x, pid: h.p };
      $('[data-do="del"]', bar).hidden = false;
      place(m.getBoundingClientRect());
      if (h.n) toast('Note: ' + h.n);
    });
    document.addEventListener('pointerdown', function (e) { if (bar && !bar.hidden && !bar.contains(e.target) && !e.target.closest('mark.hl')) setTimeout(function () { if (!selInfo()) hideBar(); }, 10); });
    addEventListener('scroll', function () { if (bar && !bar.hidden && current && current.id) hideBar(); }, { passive: true });
  }

  /* ------------------------------------------------------------ focus, pages, justify */
  var view = store.get('tia-view', {});
  var viewBox = $('#rd-view');
  function setView(k, on) {
    if (k === 'focus') root.classList.toggle('rd-focus', on);
    if (k === 'justify') { root.classList.toggle('rd-justify', on); view.justify = on; store.set('tia-view', view); }
    if (k === 'pages') { pages(on); view.pages = on; store.set('tia-view', view); }
    if (viewBox) $$('[data-v="' + k + '"]', viewBox).forEach(function (b) { b.setAttribute('aria-pressed', on ? 'true' : 'false'); });
    var x = $('.st-focus-x'); if (x) x.hidden = !root.classList.contains('rd-focus');
    if (k === 'focus' && on) { markFocus(); toast('Focus mode. Press F or Esc to leave.'); }
    setTimeout(function () { dispatchEvent(new Event('resize')); }, 50);
  }
  var fxQ = 0;
  function markFocus(i) {
    if (!root.classList.contains('rd-focus') || !article) return;
    var blocks = Array.prototype.filter.call(article.children, function (b) { return /^p\d+$/.test(b.id || ''); });
    if (i == null) {
      var line = innerHeight * 0.42; i = 0;
      for (var k = 0; k < blocks.length; k++) { var r = blocks[k].getBoundingClientRect(); if (r.bottom >= line) { i = k; break; } }
    }
    $$('.fx-on', article).forEach(function (b) { b.classList.remove('fx-on'); });
    if (blocks[i]) blocks[i].classList.add('fx-on');
  }
  if (article) {
    addEventListener('scroll', function () { if (!fxQ && root.classList.contains('rd-focus')) fxQ = requestAnimationFrame(function () { fxQ = 0; markFocus(); }); }, { passive: true });
    document.addEventListener('tia:para', function (e) { if (root.classList.contains('rd-focus')) markFocus(e.detail.i); });
    var fx = document.createElement('button');
    fx.type = 'button'; fx.className = 'st-focus-x'; fx.hidden = true; fx.textContent = 'Leave focus';
    fx.addEventListener('click', function () { setView('focus', false); });
    document.body.appendChild(fx);
    document.addEventListener('keydown', function (e) {
      var t = e.target; if (t && (t.tagName === 'INPUT' || t.tagName === 'TEXTAREA' || t.isContentEditable)) return;
      if ((e.key === 'f' || e.key === 'F') && !e.ctrlKey && !e.metaKey && !e.altKey) setView('focus', !root.classList.contains('rd-focus'));
      else if (e.key === 'Escape' && root.classList.contains('rd-focus')) setView('focus', false);
      else if (root.classList.contains('rd-pages') && (e.key === 'PageDown' || e.key === 'PageUp')) { e.preventDefault(); turn(e.key === 'PageDown' ? 1 : -1); }
    });
  }

  /* page-turn mode: the text set in columns one screen wide, turned by swipe or by tapping the edges */
  var pg = { on: false, w: 0, gap: 48 };
  function pageSize() {
    var top = article.getBoundingClientRect().top;
    var h = innerHeight - Math.max(0, top) - 96;
    pg.w = article.clientWidth;
    article.style.height = Math.max(320, h) + 'px';
    article.style.columnWidth = pg.w + 'px';
    article.style.columnGap = pg.gap + 'px';
    pageNum();
  }
  function pageNum() {
    var n = $('.st-pgn'); if (!n) return;
    var step = pg.w + pg.gap, total = Math.max(1, Math.round((article.scrollWidth + pg.gap) / step)), now = Math.min(total, Math.round(article.scrollLeft / step) + 1);
    n.textContent = 'Page ' + now + ' of ' + total;
  }
  function turn(d) { article.scrollBy({ left: d * (pg.w + pg.gap), behavior: reduce ? 'auto' : 'smooth' }); }
  var snapT = 0;
  function onPageScroll() {
    clearTimeout(snapT);
    snapT = setTimeout(function () {
      var step = pg.w + pg.gap, target = Math.round(article.scrollLeft / step) * step;
      if (Math.abs(target - article.scrollLeft) > 2) article.scrollTo({ left: target, behavior: reduce ? 'auto' : 'smooth' });
      pageNum();
      var blocks = Array.prototype.filter.call(article.children, function (b) { return /^p\d+$/.test(b.id || ''); });
      var L = article.getBoundingClientRect().left;
      for (var i = 0; i < blocks.length; i++) { var r = blocks[i].getBoundingClientRect(); if (r.right > L + 4) { if (R()) R().setCur(i); break; } }
    }, 140);
  }
  function pages(on) {
    if (!article || on === pg.on) return;
    pg.on = on;
    var st = R() && R().state(), keep = st ? st.blocks[st.cur] : null;
    root.classList.toggle('rd-pages', on);
    var n = $('.st-pgn');
    if (on) {
      if (!n) { n = document.createElement('div'); n.className = 'st-pgn'; n.setAttribute('aria-live', 'polite'); document.body.appendChild(n); }
      n.hidden = false;
      scrollTo(0, scrollY + article.getBoundingClientRect().top - 72);
      pageSize();
      if (keep) keep.scrollIntoView({ block: 'nearest', inline: 'start' });
      article.addEventListener('scroll', onPageScroll, { passive: true });
      addEventListener('resize', pageSize);
      toast('Pages: swipe, or tap the left and right edges.');
    } else {
      if (n) n.hidden = true;
      article.removeEventListener('scroll', onPageScroll);
      removeEventListener('resize', pageSize);
      article.style.height = ''; article.style.columnWidth = ''; article.style.columnGap = '';
      if (keep) keep.scrollIntoView({ block: 'start' });
    }
  }
  if (article) {
    document.addEventListener('click', function (e) {
      if (!pg.on || e.target.closest('a, button, mark, .gl, input, select, .rd-mini, .st-bar') || !getSelection().isCollapsed) return;
      var r = article.getBoundingClientRect();
      if (e.clientY < r.top || e.clientY > r.bottom) return;
      if (e.clientX < innerWidth * 0.3) turn(-1); else if (e.clientX > innerWidth * 0.7) turn(1);
    });
    if (viewBox) viewBox.addEventListener('click', function (e) {
      var b = e.target.closest('[data-v]'); if (!b) return;
      setView(b.dataset.v, b.getAttribute('aria-pressed') !== 'true');
    });
    if (view.justify) setView('justify', true);
    if (view.pages && matchMedia('(max-width: 900px)').matches) setTimeout(function () { setView('pages', true); }, 400);
  }

  /* ------------------------------------------------------------ chapter times and summaries */
  if (article) {
    var sums = {};
    try { sums = JSON.parse(($('#rd-sum') || {}).textContent || '{}'); } catch (e) {}
    var kids = Array.prototype.slice.call(article.children), heads = kids.filter(function (b) { return b.tagName === 'H2' && /^p\d+$/.test(b.id || ''); });
    heads.forEach(function (h, k) {
      var w = 0, el = h.nextElementSibling, stop = heads[k + 1];
      while (el && el !== stop) { if (/^p\d+$/.test(el.id || '')) w += (el.textContent.match(/\S+/g) || []).length; el = el.nextElementSibling; }
      var min = Math.max(1, Math.round(w / 230));
      var box = document.createElement('div');
      box.className = 'ch-intro';
      box.innerHTML = '<span class="ch-t">' + min + ' min read</span>' + (sums[h.id] ? '<p class="ch-sum"><b>In this chapter</b>' + esc(sums[h.id]) + '</p>' : '');
      h.parentNode.insertBefore(box, h.nextSibling);
      // a drop cap on the first paragraph of the chapter
      var f = box.nextElementSibling;
      while (f && !(f.tagName === 'P' && /^p\d+$/.test(f.id || '') && f.textContent.trim().length > 120)) { if (f.tagName === 'H2') { f = null; break; } f = f.nextElementSibling; }
      if (f) f.classList.add('dc');
    });
    if (heads.length) setTimeout(function () { dispatchEvent(new Event('resize')); }, 30);
  }

  /* ------------------------------------------------------------ glossary */
  if (article && (article.getAttribute('lang') || 'en').indexOf('en') === 0) {
    var gpop = null;
    fetch('/assets/glossary.json').then(function (r) { return r.ok ? r.json() : []; }).then(function (G) {
      if (!G.length) return;
      var alias = [];
      G.forEach(function (g, i) { g[1].forEach(function (a) { alias.push([a, i]); }); });
      alias.sort(function (a, b) { return b[0].length - a[0].length; });
      var map = {}; alias.forEach(function (a) { map[a[0].toLowerCase()] = a[1]; });
      var re = new RegExp('\\b(' + alias.map(function (a) { return a[0].replace(/[.*+?^${}()|[\]\\]/g, '\\$&').replace(/ /g, '\\s+'); }).join('|') + ')\\b', 'i');
      var found = {}, left = G.length;
      var blocks = Array.prototype.filter.call(article.children, function (b) { return /^p\d+$/.test(b.id || '') && b.tagName === 'P'; });
      for (var k = 0; k < blocks.length && left > 0; k++) {
        var w = document.createTreeWalker(blocks[k], NodeFilter.SHOW_TEXT, { acceptNode: function (n) { return n.parentNode.closest('a, mark, sup, button, .fn') ? NodeFilter.FILTER_REJECT : NodeFilter.FILTER_ACCEPT; } });
        var nodes = [], n; while ((n = w.nextNode())) nodes.push(n);
        nodes.forEach(function (node) {
          var txt = node.nodeValue, m, off = 0;
          var rx = new RegExp(re.source, 'gi');
          var hits = [];
          while ((m = rx.exec(txt))) { var gi = map[m[0].toLowerCase().replace(/\s+/g, ' ')]; if (gi != null && !found[gi]) { found[gi] = 1; left--; hits.push([m.index, m[0].length, gi]); } }
          for (var h = hits.length - 1; h >= 0; h--) {
            var t = hits[h], rest = node.splitText(t[0]); rest.splitText(t[1]);
            var b = document.createElement('button'); b.type = 'button'; b.className = 'gl'; b.setAttribute('data-g', t[2]); b.setAttribute('aria-label', rest.nodeValue + ': glossary');
            rest.parentNode.insertBefore(b, rest); b.appendChild(rest);
          }
        });
      }
      article.addEventListener('click', function (e) {
        var b = e.target.closest('.gl'); if (!b) return;
        e.preventDefault();
        var g = G[+b.getAttribute('data-g')];
        if (!gpop) { gpop = document.createElement('div'); gpop.className = 'st-gl'; gpop.setAttribute('role', 'dialog'); document.body.appendChild(gpop); }
        gpop.innerHTML = '<b>' + esc(g[0]) + '</b><p>' + esc(g[2]) + '</p>';
        gpop.hidden = false;
        var r = b.getBoundingClientRect(), w = Math.min(340, innerWidth - 24);
        gpop.style.width = w + 'px';
        gpop.style.left = Math.max(12, Math.min(innerWidth - w - 12, r.left + r.width / 2 - w / 2)) + 'px';
        var y = r.bottom + 10; if (y + gpop.offsetHeight > innerHeight - 96) y = r.top - gpop.offsetHeight - 10;
        gpop.style.top = y + 'px';
      });
      document.addEventListener('pointerdown', function (e) { if (gpop && !gpop.hidden && !gpop.contains(e.target) && !e.target.closest('.gl')) gpop.hidden = true; });
      addEventListener('scroll', function () { if (gpop) gpop.hidden = true; }, { passive: true });
    }).catch(function () {});
  }

  /* ------------------------------------------------------------ listening: sleep timer, continuous play, lock screen */
  if (article) {
    var sleepBtn = $('[data-sleep]'), SLEEP = [0, 15, 30, 60, 'ch'], si = 0, sleepT = 0, sleepCh = -1;
    function chapterNow() { var st = R() && R().state(); if (!st) return -1; var k = -1; st.chapters.forEach(function (c, j) { if (c.i <= st.cur) k = j; }); return k; }
    function setSleep(i) {
      si = i; clearTimeout(sleepT); sleepCh = -1;
      var v = SLEEP[i];
      if (sleepBtn) { sleepBtn.textContent = v === 0 ? 'Sleep' : v === 'ch' ? 'End of chapter' : v + ' min'; sleepBtn.setAttribute('aria-pressed', v ? 'true' : 'false'); }
      if (typeof v === 'number' && v > 0) sleepT = setTimeout(function () { if (R()) R().pause(); setSleep(0); toast('Sleep timer: reading paused.'); }, v * 60000);
      if (v === 'ch') sleepCh = chapterNow();
    }
    if (sleepBtn) sleepBtn.addEventListener('click', function () { setSleep((si + 1) % SLEEP.length); var v = SLEEP[si]; toast(v === 0 ? 'Sleep timer off.' : v === 'ch' ? 'Reading will stop at the end of this chapter.' : 'Reading will stop in ' + v + ' minutes.'); });
    document.addEventListener('tia:para', function () {
      if (SLEEP[si] === 'ch' && sleepCh >= 0 && chapterNow() !== sleepCh) { if (R()) R().pause(); setSleep(0); toast('End of the chapter: reading paused.'); }
    });

    var auto = $('#rd-auto');
    if (auto) { auto.checked = !!store.get('tia-auto', false); auto.addEventListener('change', function () { store.set('tia-auto', auto.checked); }); }
    var nextA = $$('.pn a').filter(function (a) { return /→\s*$/.test(a.textContent); })[0];
    document.addEventListener('tia:end', function () {
      if (!auto || !auto.checked || !nextA) return;
      toast('Next: ' + nextA.textContent.replace(/\s*→\s*$/, '') + '. Starting in 5 seconds.');
      setTimeout(function () { location.href = nextA.getAttribute('href') + '?listen=1'; }, 5000);
    });
    if (/[?&]listen=1/.test(location.search)) {
      setTimeout(function () {
        var st = R() && R().state(); if (!st) return;
        try { R().startAt(0); } catch (e) {}
        setTimeout(function () {
          var s2 = R().state(); if (s2.speaking) return;
          var go = document.createElement('button');
          go.type = 'button'; go.className = 'st-continue'; go.textContent = '▶ Continue listening: ' + (meta.title || 'next text');
          go.addEventListener('click', function () { go.remove(); R().startAt(0); });
          document.body.appendChild(go);
        }, 1500);
      }, 800);
    }

    // lock-screen and headset controls: a silent loop keeps the media session alive while the voice reads
    var silent = null;
    function silentSrc() {
      var n = 8000, h = 'RIFF' + u32(36 + n) + 'WAVEfmt ' + u32(16) + u16(1) + u16(1) + u32(8000) + u32(8000) + u16(1) + u16(8) + 'data' + u32(n);
      function u32(v) { return String.fromCharCode(v & 255, (v >> 8) & 255, (v >> 16) & 255, (v >> 24) & 255); }
      function u16(v) { return String.fromCharCode(v & 255, (v >> 8) & 255); }
      return 'data:audio/wav;base64,' + btoa(h + new Array(n + 1).join(String.fromCharCode(128)));
    }
    document.addEventListener('tia:play', function (e) {
      var on = e.detail.on;
      if ('mediaSession' in navigator) {
        try {
          var st = R() && R().state(), ch = st && st.chapters[chapterNow()];
          navigator.mediaSession.metadata = new MediaMetadata({ title: (ch && ch.title) || meta.title || '', artist: meta.by || '', album: meta.title || '',
            artwork: cov ? [{ src: cov.src, sizes: '480x720', type: 'image/webp' }] : [] });
          navigator.mediaSession.playbackState = on ? 'playing' : 'paused';
          navigator.mediaSession.setActionHandler('play', function () { R().resume(); });
          navigator.mediaSession.setActionHandler('pause', function () { R().pause(); });
          navigator.mediaSession.setActionHandler('nexttrack', function () { R().next(); });
          navigator.mediaSession.setActionHandler('previoustrack', function () { R().prev(); });
        } catch (er) {}
      }
      try {
        if (on) { if (!silent) { silent = new Audio(silentSrc()); silent.loop = true; silent.volume = 0.01; } silent.play().catch(function () {}); }
        else if (silent) silent.pause();
      } catch (er) {}
    });
  }

  /* ------------------------------------------------------------ the app page: reading, shelf, highlights */
  renderWeeks();
  var shelf = $('#app-shelf');
  if (shelf) {
    var prog = store.get('tia-prog-v1', {}), covers = store.get('tia-covers', {});
    var done = Object.keys(prog).filter(function (k) { return prog[k] && prog[k].pct >= 99; }).sort(function (a, b) { return prog[b].t - prog[a].t; });
    var going = Object.keys(prog).filter(function (k) { return prog[k] && prog[k].pct < 99 && prog[k].pct > 0.5; }).sort(function (a, b) { return prog[b].t - prog[a].t; });
    function tile(k, d) {
      var x = prog[k], src = covers[k];
      return '<a class="sh-b" href="' + esc(x.url) + (d ? '' : '#' + esc(x.p || '')) + '" style="--c: ' + esc(x.c || '#FF2A2A') + '">' +
        (src ? '<img src="' + esc(src) + '" alt="" loading="lazy" width="96" height="144">' : '<span class="sh-ph"></span>') +
        '<b>' + esc(x.title || k) + '</b><small>' + (d ? 'Finished' : Math.floor(x.pct) + '% read') + '</small></a>';
    }
    shelf.innerHTML = (going.length ? '<h3>Reading now</h3><div class="sh-row">' + going.map(function (k) { return tile(k, false); }).join('') + '</div>' : '') +
      (done.length ? '<h3>Finished</h3><div class="sh-row">' + done.map(function (k) { return tile(k, true); }).join('') + '</div>' : '') ||
      '<p class="sh-empty">Texts you read appear here, with the ones you finish on their own shelf.</p>';
  }
  var hlBox = $('#app-hl');
  if (hlBox) {
    var renderHl = function () {
      var all = hlAll(), m = store.get('tia-hl-meta', {}), ids = Object.keys(all).filter(function (k) { return all[k] && all[k].length; });
      ids.sort(function (a, b) { return Math.max.apply(null, all[b].map(function (h) { return h.t; })) - Math.max.apply(null, all[a].map(function (h) { return h.t; })); });
      var list = $('[data-list]', hlBox), empty = $('[data-empty]', hlBox), acts = $('[data-acts]', hlBox);
      list.innerHTML = ids.map(function (k) {
        var mm = m[k] || {};
        return '<section class="hl-text" style="--c: ' + esc(mm.c || '#FF2A2A') + '"><h3><a href="' + esc(mm.url || '#') + '">' + esc(mm.title || k) + '</a><small>' + esc(mm.by || '') + '</small></h3><ul>' +
          all[k].map(function (h) { return '<li class="hl-' + esc(h.c) + '"><a href="' + esc(mm.url || '') + '#' + esc(h.p) + '">' + esc(h.x) + '</a>' + (h.n ? '<p class="hl-n">' + esc(h.n) + '</p>' : '') + '</li>'; }).join('') + '</ul></section>';
      }).join('');
      empty.hidden = ids.length > 0; acts.hidden = !ids.length;
    };
    renderHl();
    function exportText(md) {
      var all = hlAll(), m = store.get('tia-hl-meta', {}), out = md ? '# My highlights\n\n' : 'MY HIGHLIGHTS\n\n';
      Object.keys(all).forEach(function (k) {
        var mm = m[k] || {};
        out += (md ? '## ' : '') + (mm.title || k) + (mm.by ? ' — ' + mm.by : '') + '\n' + location.origin + (mm.url || '') + '\n\n';
        all[k].forEach(function (h) { out += (md ? '> ' : '“') + h.x + (md ? '' : '”') + '\n' + (h.n ? (md ? '\n' : '') + 'Note: ' + h.n + '\n' : '') + '\n'; });
      });
      return out;
    }
    hlBox.addEventListener('click', function (e) {
      var b = e.target.closest('[data-export]'); if (!b) return;
      var md = b.getAttribute('data-export') === 'md';
      var blob = new Blob([exportText(md)], { type: 'text/plain' }), a = document.createElement('a');
      a.href = URL.createObjectURL(blob); a.download = 'tia-highlights.' + (md ? 'md' : 'txt'); document.body.appendChild(a); a.click(); a.remove();
    });
  }

  /* ------------------------------------------------------------ the daily reading */
  $$('[data-daily]').forEach(function (box) {
    var d = new Date(), mm = String(d.getMonth() + 1).padStart(2, '0'), dd = String(d.getDate()).padStart(2, '0');
    fetch('/archive/daily/' + mm + '.json').then(function (r) { if (!r.ok) throw 0; return r.json(); }).then(function (m) {
      var it = m[dd]; if (!it) return;
      box.style.setProperty('--c', it[5] || '#FF2A2A');
      $('[data-q]', box).textContent = it[0];
      $('[data-src]', box).innerHTML = '<b>' + esc(it[2]) + '</b> · ' + esc(it[1]) + (it[4] ? ', ' + esc(it[4]) : '');
      var a = $('[data-go]', box); a.href = it[3];
      box.hidden = false;
    }).catch(function () {});
  });
})();

/* Test yourself: five questions on the text, from /assets/quiz/<id>.json */
(function () {
  'use strict';
  var btn = document.querySelector('[data-quiz]'); if (!btn) return;
  var id = btn.getAttribute('data-quiz'), Q = null, box = null, k = 0, score = 0;
  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  fetch('/assets/quiz/' + id + '.json').then(function (r) { if (!r.ok) throw 0; return r.json(); }).then(function (d) { Q = d; }).catch(function () { btn.hidden = true; });
  function show() {
    var q = Q.q[k];
    box.querySelector('.qz-in').innerHTML = '<p class="qz-n">Question ' + (k + 1) + ' of ' + Q.q.length + '</p><h2>' + esc(q.q) + '</h2>' + (q.x ? '<blockquote>' + esc(q.x) + '</blockquote>' : '') +
      '<div class="qz-o">' + q.o.map(function (o, i) { return '<button type="button" data-o="' + i + '">' + esc(o) + '</button>'; }).join('') + '</div><p class="qz-f" aria-live="polite"></p>';
  }
  function end() {
    var best = 0; try { best = JSON.parse(localStorage.getItem('tia-quiz-v1') || '{}')[id] || 0; } catch (e) {}
    try { var all = JSON.parse(localStorage.getItem('tia-quiz-v1') || '{}'); all[id] = Math.max(best, score); localStorage.setItem('tia-quiz-v1', JSON.stringify(all)); } catch (e) {}
    box.querySelector('.qz-in').innerHTML = '<p class="qz-n">' + esc(Q.t) + '</p><h2>' + score + ' out of ' + Q.q.length + '</h2><p class="qz-f">' +
      (score === Q.q.length ? 'Every one right.' : score >= 3 ? 'Well read.' : 'Worth another look at the text.') + (best ? ' Your best before: ' + best + '.' : '') + '</p><div class="qz-a"><button type="button" class="dk-btn" data-again>Try again</button><button type="button" class="dk-btn alt" data-close>Back to the text</button></div>';
  }
  function open() {
    if (!Q) return;
    if (!box) {
      box = document.createElement('div'); box.className = 'qz'; box.setAttribute('role', 'dialog'); box.setAttribute('aria-modal', 'true'); box.setAttribute('aria-label', 'Test yourself');
      box.innerHTML = '<div class="qz-box"><button type="button" class="qz-x" data-close aria-label="Close">×</button><div class="qz-in"></div></div>';
      document.body.appendChild(box);
      box.addEventListener('click', function (e) {
        if (e.target === box || e.target.closest('[data-close]')) { box.hidden = true; btn.focus(); return; }
        if (e.target.closest('[data-again]')) { k = 0; score = 0; show(); return; }
        var o = e.target.closest('[data-o]'); if (!o || box.querySelector('.qz-o.done')) return;
        var q = Q.q[k], i = +o.getAttribute('data-o'), all = box.querySelectorAll('[data-o]');
        box.querySelector('.qz-o').classList.add('done');
        all[q.a].classList.add('ok'); if (i !== q.a) o.classList.add('no'); else score++;
        box.querySelector('.qz-f').textContent = i === q.a ? 'Right.' : 'Not quite.';
        setTimeout(function () { k++; if (k < Q.q.length) show(); else end(); }, 1300);
      });
      document.addEventListener('keydown', function (e) { if (e.key === 'Escape' && box && !box.hidden) box.hidden = true; });
    }
    k = 0; score = 0; show(); box.hidden = false; box.querySelector('.qz-x').focus();
  }
  btn.addEventListener('click', open);
  document.addEventListener('tia:end', function () { if (Q) btn.classList.add('qz-pulse'); });
})();

/* pictures set as backgrounds load as they come near the screen: data-lbg="/path.webp" */
(function () {
  var els = document.querySelectorAll('[data-lbg]'); if (!els.length) return;
  function set(e) { e.style.backgroundImage = 'url(' + e.getAttribute('data-lbg') + ')'; e.removeAttribute('data-lbg'); }
  if (!('IntersectionObserver' in window)) { Array.prototype.forEach.call(els, set); return; }
  var io = new IntersectionObserver(function (es) { es.forEach(function (x) { if (x.isIntersecting) { set(x.target); io.unobserve(x.target); } }); }, { rootMargin: '400px' });
  Array.prototype.forEach.call(els, function (e) { io.observe(e); });
})();

/* reading-room menus: one open at a time, closed by a click elsewhere or Escape */
(function () {
  function closeAll(except) { document.querySelectorAll('details.rd-menu[open]').forEach(function (d) { if (d !== except) d.removeAttribute('open'); }); }
  document.addEventListener('click', function (e) { var d = e.target.closest && e.target.closest('details.rd-menu'); closeAll(d); if (d && e.target.closest('.rd-menu-l')) setTimeout(function () { d.removeAttribute('open'); }, 0); });
  document.addEventListener('keydown', function (e) { if (e.key === 'Escape') closeAll(null); });
})();

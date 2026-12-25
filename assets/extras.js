/* Site-wide settings: theme (dark, light, paper, high contrast), interface language, keyboard shortcuts.
   Settings stay in this browser. Only menus and buttons are translated; the texts stay in their own language. */
(function () {
  'use strict';
  var root = document.documentElement, KEY = 'tia-ui';
  /* settings are kept twice: in this browser's storage, and in a cookie shared by every address of the site
     (with and without www, the installed app), so a new tab or another address finds them too */
  var DOM = /(^|\.)invariancetech\.info$/.test(location.hostname) ? '; domain=.invariancetech.info' : '';
  function fromCookie() { var m = document.cookie.match(/(?:^|; )tia-ui=([^;]*)/); try { return m ? JSON.parse(decodeURIComponent(m[1])) : {}; } catch (e) { return {}; } }
  function get() {
    var a = {}, c = fromCookie();
    try { a = JSON.parse(localStorage.getItem(KEY) || '{}') || {}; } catch (e) {}
    var u = {}; [c, a].forEach(function (o) { for (var k in o) u[k] = o[k]; });
    var f = (c.found || []).concat(a.found || []).filter(function (x, i, l) { return l.indexOf(x) === i; });
    if (f.length) u.found = f;
    return u;
  }
  function put(k, v) {
    var u = get(); u[k] = v; var s = JSON.stringify(u);
    try { localStorage.setItem(KEY, s); } catch (e) {}
    document.cookie = 'tia-ui=' + encodeURIComponent(s) + '; max-age=34560000; path=/; samesite=lax' + DOM + (location.protocol === 'https:' ? '; secure' : '');
  }
  /* eight themes; a reader who had one of the retired ones gets the nearest that is left */
  var THEMES = [['one', 'Invariance'], ['palantir', 'Communist Palantir'], ['corridor', 'Red corridor'], ['masses', 'Masses'], ['light', 'Light'], ['commune', 'Paris Commune'], ['digger', 'Digger'], ['contrast', 'High contrast']];
  function known(t) { return THEMES.some(function (x) { return x[0] === t; }) ? t : t === 'apocalypse' ? 'corridor' : t === 'paper' ? 'commune' : t === 'full' || t === 'late' ? 'light' : 'one'; }
  (function () { var u = get(); if (!u.found && (!u.theme || known(u.theme) === u.theme)) return;
    delete u.found; if (u.theme) u.theme = known(u.theme); var s = JSON.stringify(u);
    try { localStorage.setItem(KEY, s); } catch (e) {}
    document.cookie = 'tia-ui=' + encodeURIComponent(s) + '; max-age=34560000; path=/; samesite=lax' + DOM + (location.protocol === 'https:' ? '; secure' : ''); })();
  (function () { var u = get(); if (Object.keys(u).length) { try { localStorage.setItem(KEY, JSON.stringify(u)); } catch (e) {} } })();
  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  var ui = get();

  /* ---------- theme ---------- */
  function theme(t) {
    t = known(t);
    var was = root.hasAttribute('data-mass') ? 'masses' : root.hasAttribute('data-sig') ? 'corridor' : root.hasAttribute('data-one') ? 'one' : ''; if (was !== t && (was || t === 'masses' || t === 'corridor' || t === 'one')) { put('theme', t); location.reload(); return; }   // Masses and Red corridor each bring their own engine and layout, so moving in or out of them starts the page afresh
    if (t === 'masses' || t === 'corridor' || t === 'one') { syncDlg(); put('theme', t); return; }
    root.setAttribute('data-theme', t);
    put('theme', t);
    var m = document.querySelector('meta[name="theme-color"]');
    if (m) m.setAttribute('content', t === 'light' ? '#FFFFFF' : t === 'commune' ? '#EFE6D2' : t === 'digger' ? '#EA6C12' : '#000000');
    syncDlg();
  }
  function font(f) { if (f === 'plain') root.setAttribute('data-font', 'plain'); else root.removeAttribute('data-font'); var all = document.getElementById('mg-all'); var pl = document.getElementById('mg-plain'); if (all) all.disabled = f === 'plain'; if (pl) pl.disabled = f !== 'plain'; put('font', f || 'grid'); syncDlg(); }

  /* ---------- language ---------- */
  var dict = null, LANGS = { en: 'English', es: 'Español', fr: 'Français', de: 'Deutsch', pt: 'Português', hi: 'हिन्दी' };
  var lang = ui.lang || 'en', orig = new WeakMap(), SEL = 'nav a, nav button, .dk-foot a, .dk-foot button, .dk-foot p, button, label, summary, .dk-btn, .sh-h, .lab, .chip, .dk-get, .hm-links a, .skip, a.go';
  function load() { return dict ? Promise.resolve(dict) : fetch('/assets/i18n.json').then(function (r) { return r.json(); }).then(function (d) { dict = d; return d; }); }
  function tr(s) {
    var k = s.trim(); if (!k) return null;
    var e = dict[k]; if (e && e[lang]) return s.replace(k, e[lang]);
    var m = /^(.*?)(\s*[·:]\s*\d+|\s+\d+)$/.exec(k);   // "Contents · 7", "Wars 27"
    if (m && dict[m[1]] && dict[m[1]][lang]) return s.replace(m[1], dict[m[1]][lang]);
    return null;
  }
  function walk(scope) {
    if (!dict) return;
    var els = (scope && scope.matches && scope.matches(SEL)) ? [scope] : [];
    els = els.concat(Array.prototype.slice.call((scope || document).querySelectorAll(SEL)));
    els.forEach(function (el) {
      if (el.closest('article.text, .text, [data-no-tr]')) return;
      var tw = document.createTreeWalker(el, NodeFilter.SHOW_TEXT), nodes = [], x;
      while ((x = tw.nextNode())) nodes.push(x);
      nodes.forEach(function (n) {
        if (!orig.has(n)) orig.set(n, n.nodeValue);
        var o = orig.get(n);
        if (lang === 'en') { if (n.nodeValue !== o) n.nodeValue = o; return; }
        var t = tr(o); if (t && n.nodeValue !== t) n.nodeValue = t;
      });
    });
    Array.prototype.forEach.call((scope || document).querySelectorAll('input[placeholder]'), function (i) {
      if (!i.hasAttribute('data-ph')) i.setAttribute('data-ph', i.placeholder);
      var o = i.getAttribute('data-ph'), t = lang === 'en' ? null : tr(o);
      i.placeholder = t || o;
    });
  }
  var mo = null, moT = 0;
  function language(l) {
    lang = LANGS[l] ? l : 'en'; put('lang', lang);
    root.setAttribute('data-ui-lang', lang);
    load().then(function () {
      walk(document);
      if (!mo && lang !== 'en' && 'MutationObserver' in window) {
        mo = new MutationObserver(function (ms) {
          clearTimeout(moT);
          moT = setTimeout(function () { mo.disconnect(); ms.forEach(function (m) { if (m.target.nodeType === 1) walk(m.target); }); observe(); }, 80);
        });
        observe();
      }
      syncDlg();
    });
  }
  function observe() { mo.observe(document.body, { childList: true, subtree: true }); }
  if (lang !== 'en') language(lang);

  /* ---------- the settings dialog ---------- */
  var dlg = null;
  function makeDlg() {
    dlg = document.createElement('div');
    dlg.className = 'ex-dlg'; dlg.hidden = true; dlg.setAttribute('role', 'dialog'); dlg.setAttribute('aria-modal', 'true'); dlg.setAttribute('aria-label', 'Display and language');
    dlg.innerHTML = '<div class="ex-box"><div class="ex-hd"><b>Display and language</b><button type="button" class="ex-x" aria-label="Close">×</button></div>' +
      '<p class="ex-l">Theme</p><div class="ex-row" data-g="theme">' + THEMES.map(function (t) { return '<button type="button" data-v="' + t[0] + '">' + t[1] + '</button>'; }).join('') + '</div>' +
      '<p class="ex-l">Font</p><div class="ex-row" data-g="font"><button type="button" data-v="grid">Monogrid</button><button type="button" data-v="plain" class="ex-plain">Plain</button></div>' +
      '<p class="ex-l">Language</p><div class="ex-row" data-g="lang">' + Object.keys(LANGS).map(function (k) { return '<button type="button" data-v="' + k + '" lang="' + k + '" data-no-tr>' + LANGS[k] + '</button>'; }).join('') + '</div>' +
      '<p class="ex-note">Menus and buttons change language; the texts stay as they are.</p>' +
      '<p class="ex-l">Keyboard shortcuts</p><dl class="ex-keys">' + KEYS.map(function (k) { return '<dt><kbd>' + k[0].split(' ').join('</kbd> <kbd>') + '</kbd></dt><dd>' + esc(k[1]) + '</dd>'; }).join('') + '</dl></div>';
    document.body.appendChild(dlg);
    dlg.addEventListener('click', function (e) {
      if (e.target === dlg || e.target.closest('.ex-x')) return close();
      var b = e.target.closest('[data-v]'); if (!b) return;
      var g = b.parentNode.getAttribute('data-g');
      if (g === 'theme') theme(b.getAttribute('data-v')); else if (g === 'font') font(b.getAttribute('data-v')); else language(b.getAttribute('data-v'));
    });
    syncDlg();
  }
  function syncDlg() {
    if (!dlg) return;
    var u = get();
    Array.prototype.forEach.call(dlg.querySelectorAll('[data-g] button'), function (b) {
      var g = b.parentNode.getAttribute('data-g'), on = (g === 'theme' ? known(u.theme) : g === 'font' ? (u.font || 'grid') : (u.lang || 'en')) === b.getAttribute('data-v');
      b.setAttribute('aria-pressed', on ? 'true' : 'false');
    });
    if (dict && lang !== 'en') walk(dlg);
  }
  var last = null;
  function open() { if (!dlg) makeDlg(); last = document.activeElement; dlg.hidden = false; var b = dlg.querySelector('[aria-pressed=true]') || dlg.querySelector('button'); b.focus(); }
  function close() { if (dlg) dlg.hidden = true; if (last && last.focus) last.focus(); }

  /* ---------- keyboard shortcuts ---------- */
  var GO = { h: '/', a: '/archive/', t: '/atlas/', w: '/dispatches/#video', d: '/dispatches/', r: '/analysis/', l: '/lab/', c: '/calculators/', p: '/app/', f: '/archive/#trends', b: '/about/' };
  var KEYS = [['/', 'Search everything'], ['?', 'This panel'], ['g h', 'Home'], ['g a', 'Archive'], ['g t', 'Atlas'], ['g d', 'Dispatches and films'], ['g r', 'Analysis'], ['g l', 'Lab'], ['g f', 'Word trends'],
    ['g c', 'Calculators'], ['g p', 'The app'], ['g b', 'About'], ['f', 'Focus mode, in a text'], ['Esc', 'Close']];
  var pend = 0;
  document.addEventListener('keydown', function (e) {
    var t = e.target, typing = t && (t.isContentEditable || /^(INPUT|TEXTAREA|SELECT)$/.test(t.tagName));
    if (e.key === 'Escape' && dlg && !dlg.hidden) { close(); return; }
    if (typing || e.metaKey || e.ctrlKey || e.altKey) return;
    var pal = document.getElementById('dk-pal'); if (pal && !pal.hidden) return;
    if (pend && GO[e.key]) { e.preventDefault(); pend = 0; location.href = GO[e.key]; return; }
    pend = 0;
    if (e.key === 'g') { pend = setTimeout(function () { pend = 0; }, 1200); return; }
    if (e.key === '?') { e.preventDefault(); if (dlg && !dlg.hidden) close(); else open(); }
  });

  /* ---------- buttons and palette actions ---------- */
  document.addEventListener('click', function (e) {
    var cp = e.target.closest('[data-copy]');
    if (cp) { var src = document.querySelector(cp.getAttribute('data-copy')); if (src && navigator.clipboard) navigator.clipboard.writeText(src.value || src.textContent).then(function () { var o = cp.textContent; cp.textContent = 'Copied'; setTimeout(function () { cp.textContent = o; }, 1800); }); return; }
    var s = e.target.closest('[data-settings]');
    if (s) { e.preventDefault(); open(); return; }
    var a = e.target.closest('a[href^="#do-"]');
    if (!a) return;
    e.preventDefault();
    var v = a.getAttribute('href').slice(4).split('-'), pal = document.getElementById('dk-pal');
    if (pal) { pal.hidden = true; root.style.overflow = ''; }
    if (v[0] === 'theme') theme(v[1]); else if (v[0] === 'lang') language(v[1]); else if (v[0] === 'settings') open();
  });
  if (ui.font === 'plain') root.setAttribute('data-font', 'plain');

  window.TIAUI = { theme: theme, language: language, open: open, font: font };
})();

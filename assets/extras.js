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
  (function () { var u = get(); if (u.found && u.found.indexOf('barbenheimer') >= 0) { u.found = u.found.filter(function (x) { return x !== 'barbenheimer'; }).concat(['oppie']); } if (u.theme === 'barbenheimer') u.theme = 'oppie';
    if (u.found || u.theme) { var s = JSON.stringify(u); try { localStorage.setItem(KEY, s); } catch (e) {} document.cookie = 'tia-ui=' + encodeURIComponent(s) + '; max-age=34560000; path=/; samesite=lax' + DOM + (location.protocol === 'https:' ? '; secure' : ''); } })();
  (function () { var u = get(); if (Object.keys(u).length) { try { localStorage.setItem(KEY, JSON.stringify(u)); } catch (e) {} } })();
  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  var ui = get();

  /* ---------- theme ---------- */
  var THEMES = [['dark', 'Dark'], ['light', 'Light'], ['paper', 'Paper'], ['contrast', 'High contrast']];
  /* hidden themes: [id, name, secret, hint, Google font, bar colour] */
  var EGGS = [
    ['red', 'Red Revolutionary', 'konami', 'The oldest cheat code in the arcade.', 'Russo+One', '#CC0000'],
    ['hyper', 'Hyper-Industrialized Cocaine Capitalism', 'money', 'Type what never sleeps on Wall Street.', 'Audiowide', '#1B0035'],
    ['barbie', 'Barbie', 'pink', 'Type her favourite colour.', 'Pacifico', '#B3165A'],
    ['oppie', 'Oppenheimer', 'atom', 'Type what he split. Someone is taking notes.', 'Courier+Prime:wght@400;700', '#E6D6A4'],
    ['digger', 'Digger', 'dig', 'The earth, a common treasury. Start to…', 'Special+Elite', '#EA6C12'],
    ['disco', 'Disco Elysian', 'disco', 'Type what the amnesiac detective forgot how to do.', 'Libre+Baskerville:ital,wght@0,400;0,700;1,400', '#E8C9A0'],
    ['y68', '1968', 'beach', 'Under the paving stones, the…', 'Allerta+Stencil', '#F4EFE3'],
    ['sputnik', 'Sputnik', 'beep', 'What did the first satellite say?', 'Orbitron:wght@500;800', '#0B1A3A'],
    ['pioneer', 'Pioneer Plaque', 'pulsar', 'Type what the map on the plaque is made of.', 'Michroma', '#C9A24B'],
    ['late', 'Late Stage', 'synergy', 'Type the favourite word of every management consultant.', 'Nunito:wght@400;700;900', '#FFE3F1'],
    ['metropolis', 'Metropolis', 'moloch', 'Type the name of the machine that eats the workers in 1927.', 'Limelight', '#000000'],
    ['commune', 'Paris Commune', 'barricade', 'Out each spring, 18 March to 28 May. Or type what went up in the streets of Paris.', 'Abril+Fatface', '#EFE6D2'],
    ['october', 'October', 'aurora', 'Out each November. Or type the name of the cruiser that fired the shot.', 'Oswald:wght@500;700', '#14070A'],
    ['mayday', 'May Day', 'solidarity', 'Out on 1 May. Or type what forever is.', 'Bebas+Neue', '#FFF8F0'],
    ['primetime', 'Primetime', 'primetime', 'Type the hour when the most people are watching.', 'Anton', '#1A4FD0'],
    ['full', 'Full Communism', null, 'Find every other hidden theme.', 'Cinzel:wght@600;800', '#FFFDF7']];
  var EGG = {}; EGGS.forEach(function (e) { EGG[e[0]] = e; });
  function eggFont(t) {
    var e = EGG[t]; if (!e || document.getElementById('ex-font-' + t)) return;
    var l = document.createElement('link'); l.id = 'ex-font-' + t; l.rel = 'stylesheet';
    l.href = 'https://fonts.googleapis.com/css2?family=' + e[4] + '&display=swap'; document.head.appendChild(l);
  }
  function theme(t) {
    if (!t || t === 'dark') root.removeAttribute('data-theme'); else root.setAttribute('data-theme', t);
    extrasFor(t);
    put('theme', t || 'dark');
    eggFont(t);
    var m = document.querySelector('meta[name="theme-color"]');
    if (m) m.setAttribute('content', t === 'light' ? '#FFFFFF' : t === 'paper' ? '#F3EBDD' : EGG[t] ? EGG[t][5] : '#000000');
    syncDlg();
  }
  if (ui.theme && EGG[ui.theme]) eggFont(ui.theme);
  function font(f) { if (f === 'plain') root.setAttribute('data-font', 'plain'); else root.removeAttribute('data-font'); put('font', f || 'grid'); syncDlg(); }
  function found() { return get().found || []; }
  function unlock(id, quiet) {
    var f = found(); var first = f.indexOf(id) < 0;
    if (first) { f.push(id); put('found', f); }
    if (!quiet) theme(id);
    if (id !== 'full' && f.indexOf('full') < 0 && EGGS.every(function (e) { return e[0] === 'full' || f.indexOf(e[0]) >= 0; })) {
      setTimeout(function () { unlock('full'); }, 4300);
    }
    if (quiet) {
      var q = document.createElement('div'); q.className = 'ex-toast'; q.setAttribute('role', 'status');
      q.innerHTML = '<b>A seasonal theme is out</b>' + esc(EGG[id][1]) + '<small><button type="button" class="ex-try">Try it</button></small>';
      document.body.appendChild(q);
      q.querySelector('.ex-try').addEventListener('click', function () { theme(id); q.remove(); });
      setTimeout(function () { q.classList.add('out'); }, 7000); setTimeout(function () { q.remove(); }, 7600);
      return;
    }
    var t = document.createElement('div'); t.className = 'ex-toast'; t.setAttribute('role', 'status');
    t.innerHTML = '<b>' + (first ? 'Hidden theme found' : 'Theme') + '</b>' + esc(EGG[id][1]) + (first ? ' · ' + f.length + ' of ' + EGGS.length : '') + '<small>Change it back under Display and language.</small>';
    document.body.appendChild(t); setTimeout(function () { t.classList.add('out'); }, 3600); setTimeout(function () { t.remove(); }, 4200);
    if (dlg) { dlg.remove(); dlg = null; }
  }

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
      '<p class="ex-l">Hidden themes · ' + found().length + ' of ' + EGGS.length + ' found</p><div class="ex-row" data-g="theme">' + EGGS.map(function (e) {
        return found().indexOf(e[0]) >= 0 ? '<button type="button" data-v="' + e[0] + '" class="ex-egg ex-egg-' + e[0] + '" data-no-tr>' + esc(e[1]) + '</button>' : '<span class="ex-lock" title="' + esc(e[3]) + '">?</span>';
      }).join('') + '</div><ul class="ex-hints">' + EGGS.filter(function (e) { return found().indexOf(e[0]) < 0; }).map(function (e) { return '<li>' + esc(e[3]) + '</li>'; }).join('') + '</ul>' +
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
      var g = b.parentNode.getAttribute('data-g'), on = (g === 'theme' ? (u.theme || 'dark') : g === 'font' ? (u.font || 'grid') : (u.lang || 'en')) === b.getAttribute('data-v');
      b.setAttribute('aria-pressed', on ? 'true' : 'false');
    });
    if (dict && lang !== 'en') walk(dlg);
  }
  var last = null;
  function open() { if (!dlg) makeDlg(); last = document.activeElement; dlg.hidden = false; var b = dlg.querySelector('[aria-pressed=true]') || dlg.querySelector('button'); b.focus(); }
  function close() { if (dlg) dlg.hidden = true; if (last && last.focus) last.focus(); }

  /* ---------- keyboard shortcuts ---------- */
  var GO = { h: '/', a: '/archive/', t: '/atlas/', w: '/watch/', d: '/dispatches/', r: '/arcade/', s: '/shop/', l: '/timeline/', c: '/circle/', m: '/make/', p: '/app/', n: '/archive/network/', f: '/archive/trends/', b: '/about/' };
  var KEYS = [['/', 'Search everything'], ['?', 'This panel'], ['g h', 'Home'], ['g a', 'Archive'], ['g t', 'Atlas'], ['g l', 'Timeline'], ['g n', 'Influence map'], ['g f', 'Word trends'],
    ['g r', 'Arcade'], ['g m', 'Make a poster'], ['g c', 'Reading circles'], ['g s', 'Shop'], ['g p', 'The app'], ['g b', 'About'], ['f', 'Focus mode, in a text'], ['Esc', 'Close']];
  var pend = 0, buf = '', KON = ['ArrowUp', 'ArrowUp', 'ArrowDown', 'ArrowDown', 'ArrowLeft', 'ArrowRight', 'ArrowLeft', 'ArrowRight', 'b', 'a'], kon = 0;
  function secret(s) { var hit = null; EGGS.forEach(function (e) { if (e[2] && e[2] !== 'konami' && s.slice(-e[2].length) === e[2]) hit = e[0]; }); return hit; }
  document.addEventListener('keydown', function (e) {
    var t = e.target, typing = t && (t.isContentEditable || /^(INPUT|TEXTAREA|SELECT)$/.test(t.tagName));
    if (e.key === 'Escape' && dlg && !dlg.hidden) { close(); return; }
    if (!typing) {
      kon = e.key === KON[kon] || e.key.toLowerCase() === KON[kon] ? kon + 1 : (e.key === KON[0] ? 1 : 0);
      if (kon === KON.length) { kon = 0; unlock('red'); return; }
      if (e.key.length === 1) { buf = (buf + e.key.toLowerCase()).slice(-12); var s = secret(buf); if (s) { buf = ''; pend = 0; unlock(s); return; } }
    }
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
  document.addEventListener('input', function (e) {
    if (!e.target.closest || !e.target.closest('#dk-pal')) return;
    var v = e.target.value.trim().toLowerCase(), s = v === 'konami' ? 'red' : EGGS.filter(function (x) { return x[2] === v; }).map(function (x) { return x[0]; })[0];
    if (s) { var pal = document.getElementById('dk-pal'); pal.hidden = true; root.style.overflow = ''; unlock(s); }
  });
  if (ui.font === 'plain') root.setAttribute('data-font', 'plain');

  /* seasonal themes: 1968 in May, Sputnik on the week of 4 October */
  (function () {
    var d = new Date(), f = found();
    var m = d.getMonth(), dd = d.getDate(), due = [];
    if (m === 4 && dd === 1) due.push('mayday');
    if ((m === 2 && dd >= 18) || m === 3 || (m === 4 && dd <= 28)) due.push('commune');
    if (m === 4 && dd > 1) due.push('y68');
    if (m === 9 && dd >= 4 && dd <= 10) due.push('sputnik');
    if (m === 10 && dd <= 10) due.push('october');
    var next = due.filter(function (x) { return f.indexOf(x) < 0; })[0];   // one announcement a visit
    if (next) setTimeout(function () { unlock(next, true); }, 2500);
  })();

  /* what some themes add to the page */
  var ADS = ['Sponsored · Tired of being alienated from your labour? Try Alienation Pro: now with dark mode.',
    'Sponsored · Your labour power, now as a monthly subscription. Cancel any time*. *You cannot cancel.',
    'Sponsored · Limited offer: 0% interest on borrowing against your own future.',
    'Sponsored · This chapter is brought to you by a brand that loves the working class (as a demographic).',
    'Sponsored · Rent-seeking, but make it a lifestyle. Download the app.',
    'Sponsored · Why own the means of production when you can lease them?',
    'Sponsored · Hustle harder. The surplus value won\'t extract itself.',
    'Sponsored · Meet the new gig: five jobs, zero employers.',
    'Sponsored · Premium Proletarian: skip the queue at the food bank.',
    'Sponsored · We disrupted the eight-hour day. It is now a twelve-hour day.'];
  var adT = 0;
  function extrasFor(t) {
    clearInterval(adT);
    Array.prototype.forEach.call(document.querySelectorAll('.ex-ad, .ex-cookie'), function (x) { x.remove(); });
    Array.prototype.forEach.call(document.querySelectorAll('[data-ex-orig]'), function (x) { x.textContent = x.getAttribute('data-ex-orig'); x.removeAttribute('data-ex-orig'); });
    if (t === 'y68') {
      var inks = ['#D7261E', '#1F4FA8', '#1E7A3C', '#D7261E', '#111111'], h = 0, p = location.pathname;
      for (var i = 0; i < p.length; i++) h = (h * 31 + p.charCodeAt(i)) >>> 0;
      root.style.setProperty('--ink68', inks[h % inks.length]);
    }
    Array.prototype.forEach.call(document.querySelectorAll('.ex-redact'), function (x) { x.replaceWith(document.createTextNode(x.textContent)); });
    if (t === 'oppie') {
      Array.prototype.forEach.call(document.querySelectorAll('main .dk-lede, main .au-role, main .rd-ed'), function (p) {
        var tw = document.createTreeWalker(p, NodeFilter.SHOW_TEXT), ns = [], x, k = 0;
        while ((x = tw.nextNode())) ns.push(x);
        ns.forEach(function (n) {
          var parts = n.nodeValue.split(/(\s+)/), frag = document.createDocumentFragment();
          parts.forEach(function (w) {
            if (/\S{4,}/.test(w) && (++k % 6 === 0)) { var s = document.createElement('span'); s.className = 'ex-redact'; s.textContent = w; s.title = 'Redacted. Hover or tap to read.'; s.addEventListener('click', function () { s.classList.toggle('on'); }); frag.appendChild(s); }
            else frag.appendChild(document.createTextNode(w));
          });
          n.parentNode.replaceChild(frag, n);
        });
      });
    }
    if (t === 'full') {
      Array.prototype.forEach.call(document.querySelectorAll('.prod .pr, .cart-total, .cart-note'), function (x) {
        x.setAttribute('data-ex-orig', x.textContent); x.textContent = 'From each according to ability, to each according to need.';
      });
    }
    if (t === 'late') {
      var hs = Array.prototype.slice.call(document.querySelectorAll('main h2, main .dk-sh, main h3')).filter(function (h) { return !h.closest('.ex-box, .qz, header'); }), k = 0;
      var add = function () {
        if (k >= hs.length) { clearInterval(adT); return; }
        var a = document.createElement('aside'); a.className = 'ex-ad'; a.setAttribute('aria-label', 'Parody advertisement');
        a.innerHTML = '<span>' + esc(ADS[(k + location.pathname.length) % ADS.length]) + '</span><button type="button" aria-label="Close the advert">×</button>';
        a.querySelector('button').addEventListener('click', function () { a.remove(); });
        hs[k].parentNode.insertBefore(a, hs[k].nextSibling); k++;
      };
      add(); add(); adT = setInterval(add, 12000);
      var c = document.createElement('div'); c.className = 'ex-cookie';
      c.innerHTML = '<p>We use cookies to extract surplus value from your attention.</p><button type="button">Accept the inevitable</button><button type="button">Also accept</button>';
      Array.prototype.forEach.call(c.querySelectorAll('button'), function (b) { b.addEventListener('click', function () { c.remove(); }); });
      document.body.appendChild(c);
    }
  }
  if (ui.theme) extrasFor(ui.theme);
  window.TIAUI = { theme: theme, language: language, open: open, font: font, unlock: unlock };
})();

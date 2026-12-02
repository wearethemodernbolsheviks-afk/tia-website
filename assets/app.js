/* TIA app: register the offline worker, offer installation, save texts for offline reading. */
(function () {
  'use strict';
  var SAVED = 'tia-saved-v1', KEY = 'tia-saved-list';
  var standalone = (window.matchMedia && matchMedia('(display-mode: standalone)').matches) || navigator.standalone === true;
  if (standalone) document.documentElement.classList.add('is-app');
  if ('serviceWorker' in navigator) {
    window.addEventListener('load', function () { navigator.serviceWorker.register('/sw.js').catch(function () {}); });
  }

  /* install */
  var deferred = null;
  function showInstall(on) { document.querySelectorAll('[data-install]').forEach(function (b) { b.hidden = !on; }); }
  window.addEventListener('beforeinstallprompt', function (e) { e.preventDefault(); deferred = e; if (!standalone) showInstall(true); });
  window.addEventListener('appinstalled', function () { deferred = null; showInstall(false); note('The TIA app is installed.'); });
  document.addEventListener('click', function (e) {
    var b = e.target.closest('[data-install]'); if (!b || !deferred) return;
    deferred.prompt();
    deferred.userChoice.finally(function () { deferred = null; showInstall(false); });
  });
  var ios = /iphone|ipad|ipod/i.test(navigator.userAgent) || (navigator.platform === 'MacIntel' && navigator.maxTouchPoints > 1);
  document.querySelectorAll('[data-ios-only]').forEach(function (el) { el.hidden = !ios || standalone; });
  document.querySelectorAll('[data-installed-only]').forEach(function (el) { el.hidden = !standalone; });

  function note(t) {
    var n = document.getElementById('app-note'); if (!n) return;
    n.textContent = t; n.hidden = false; clearTimeout(note.t); note.t = setTimeout(function () { n.hidden = true; }, 4000);
  }
  function list() { try { return JSON.parse(localStorage.getItem(KEY) || '{}'); } catch (e) { return {}; } }
  function setList(o) { try { localStorage.setItem(KEY, JSON.stringify(o)); } catch (e) {} }

  /* save a text for offline reading */
  var sb = document.querySelector('[data-save-offline]');
  if (sb && 'caches' in window) {
    var path = location.pathname, title = sb.getAttribute('data-title') || document.title;
    var extra = [];
    document.querySelectorAll('a[download][href$=".txt"], .rd-cover img').forEach(function (x) {
      var u = x.getAttribute('href') || x.getAttribute('src'); if (u) extra.push(new URL(u, location.href).pathname + (new URL(u, location.href).search || ''));
    });
    function mark(saved) { sb.textContent = saved ? 'Saved offline ✓' : 'Save offline'; sb.setAttribute('aria-pressed', saved ? 'true' : 'false'); }
    sb.hidden = false;
    caches.open(SAVED).then(function (c) { return c.match(path); }).then(function (hit) { mark(!!hit); }).catch(function () {});
    sb.addEventListener('click', function () {
      caches.open(SAVED).then(function (c) {
        return c.match(path).then(function (hit) {
          var l = list();
          if (hit) {
            return Promise.all([path].concat(extra).map(function (u) { return c.delete(u); })).then(function () { delete l[path]; setList(l); mark(false); note('Removed from offline reading.'); });
          }
          sb.textContent = 'Saving…';
          var assets = Array.prototype.map.call(document.querySelectorAll('link[rel="stylesheet"][href^="/"], script[src^="/"]'), function (x) { return x.getAttribute('href') || x.getAttribute('src'); });
          return c.addAll([path].concat(extra)).then(function () {
            assets.forEach(function (u) { c.add(u).catch(function () {}); });
            l[path] = { t: title, at: Date.now() }; setList(l); mark(true); note('Saved. You can read this text without a connection.');
          });
        });
      }).catch(function () { mark(false); note('This text could not be saved on this device.'); });
    });
  }

  /* the list of saved texts on the app page */
  var box = document.getElementById('app-saved');
  if (box) {
    var render = function () {
      var l = list(), keys = Object.keys(l).sort(function (a, b) { return l[b].at - l[a].at; });
      var ul = box.querySelector('ul'), empty = box.querySelector('[data-empty]');
      ul.innerHTML = '';
      keys.forEach(function (k) {
        var li = document.createElement('li'), a = document.createElement('a'), x = document.createElement('button');
        a.href = k; a.textContent = l[k].t || k;
        x.type = 'button'; x.className = 'x'; x.textContent = 'Remove'; x.setAttribute('aria-label', 'Remove ' + (l[k].t || k) + ' from offline reading');
        x.addEventListener('click', function () {
          caches.open(SAVED).then(function (c) { return c.delete(k); }).finally(function () { var m = list(); delete m[k]; setList(m); render(); });
        });
        li.appendChild(a); li.appendChild(x); ul.appendChild(li);
      });
      empty.hidden = keys.length > 0;
    };
    render();
  }
})();

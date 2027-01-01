/* TIA app: keeps the site working offline. Pages are fetched fresh when there is a connection and
   kept for later; styles, scripts, fonts and images are served from the cache and refreshed in the
   background; texts the reader saves stay until they remove them. */
var VERSION = '014c8a28e8';
var SHELL = 'tia-shell-' + VERSION, PAGES = 'tia-pages-v1', ASSETS = 'tia-assets-v1', SAVED = 'tia-saved-v1';
var PRECACHE = ["/", "/archive/", "/about/", "/app/", "/offline/", "/manifest.webmanifest", "/assets/deco.css?v=2fd9b7ca", "/assets/deco.js?v=aa4e567d", "/assets/reader.css?v=5dbdeb1c", "/assets/tia-reader.js?v=2c7d1dfd", "/assets/app.js?v=da62e346", "/assets/fonts/InvarianceText-latin.woff2?v=1", "/share/", "/assets/vendor/qrcodegen.js?v=1", "/assets/vendor/jsQR.js?v=1", "/assets/share.js?v=15e20eb5", "/assets/texts.json", "/assets/emblem_globe.webp", "/assets/app/icon-192.png", "/assets/favicon_32.png?v=3"];
var MEDIA = /\.(mp4|webm|mov|mp3|m4a|ogg|wav|zip|epub|pdf)$/i;

self.addEventListener('install', function (e) {
  e.waitUntil(caches.open(SHELL).then(function (c) { return c.addAll(PRECACHE); }).then(function () { return self.skipWaiting(); }));
});
self.addEventListener('activate', function (e) {
  e.waitUntil(caches.keys().then(function (ks) {
    return Promise.all(ks.filter(function (k) { return k.indexOf('tia-shell-') === 0 && k !== SHELL; }).map(function (k) { return caches.delete(k); }));
  }).then(function () { return self.clients.claim(); }));
});

function trim(name, max) {
  caches.open(name).then(function (c) { c.keys().then(function (ks) { if (ks.length > max) c.delete(ks[0]).then(function () { trim(name, max); }); }); });
}
function fromCache(req) { return caches.match(req, { ignoreSearch: req.mode === 'navigate' }); }

self.addEventListener('fetch', function (e) {
  var req = e.request, url = new URL(req.url);
  if (req.method !== 'GET' || url.origin !== location.origin) return;
  if (url.pathname.indexOf('/api/') === 0 || url.pathname === '/stats' || url.pathname === '/sw.js') return;
  if (req.mode === 'navigate') {
    e.respondWith(fetch(req).then(function (res) {
      if (res.ok) { var copy = res.clone(); caches.open(PAGES).then(function (c) { c.put(/^\/(rooms|mass)\//.test(url.pathname) ? url.pathname : req, copy); trim(PAGES, 80); }); }
      return res;
    }).catch(function () {
      return fromCache(req).then(function (hit) { return hit || caches.match('/offline/'); });
    }));
    return;
  }
  if (MEDIA.test(url.pathname)) {
    e.respondWith(caches.match(req).then(function (hit) { return hit || fetch(req); }));
    return;
  }
  e.respondWith(caches.match(req).then(function (hit) {
    var net = fetch(req).then(function (res) {
      if (res.ok && res.type === 'basic') { var copy = res.clone(); caches.open(ASSETS).then(function (c) { c.put(req, copy); trim(ASSETS, 400); }); }
      return res;
    }).catch(function () { return hit; });
    return hit || net;
  }));
});
